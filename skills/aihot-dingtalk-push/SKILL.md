---
name: aihot-dingtalk-push
description: "部署「AIHOT 钉钉精选推送」机器人：使用钉钉 MCP 建立去重台账，使用 bl CLI 与 API 创建百炼托管 Agent 及三项定时部署，实现 AI 信息源精选后自动推送至钉钉群。适用于部署该机器人、创建托管 Agent 定时推送任务、以钉钉多维表作为去重状态存储、部署后巡检与文件续期、托管 Agent 排障。不适用于普通问答、写作、翻译，以及其它平台的推送服务。"
---

# 部署 AIHOT 钉钉精选推送机器人

本 Skill 用于把该机器人部署到目标百炼工作空间与钉钉群。执行者为 Agent，须按阶段顺序操作，不得跳过阶段 5 的验证。

## 百炼 CLI 依赖

- 首次使用百炼 CLI 前，运行 `bl --version`。
- 若未安装，按[官方安装指引](https://bailian.aliyun.com/cli/install.md)安装，再运行 `bl --version` 验证。

## 部署结果

完成后目标环境应存在三项定时部署，共用同一 Agent：

| 部署 | 定时表达式 | 作用 |
|---|---|---|
| 实时速递 | `0 8-22 * * *` | 每小时整点抓取新内容，精选 3 条推送 |
| 每日精选 | `30 8 * * *` | 每日 8:30 抓取全部信息源，精选 20 条推送 |
| 部署巡检 | `30 9 * * *` | 每日 9:30 检查部署状态，异常时告警 |

运行方式：平台按定时表达式创建沙箱容器，挂载程序与配置，指令 Agent 执行 `node aihot-bundle.js <模式>`，结果推送至钉钉群。容器不保留状态，去重状态存储于钉钉多维表。

## 硬性约束

1. 不得编造 workspace_id、baseId、tableId、部署 id、Agent id、密钥等取值。缺失时向用户索取。
2. 不得跳过阶段 5。未经会话事件确认程序实际执行，不得宣告部署完成。
3. 不得把 `.env`、`dist/`、`managed-agent/` 提交或外发。三者包含密钥。
4. 部署的 `resources` 必须通过 API 提交。命令行工具要求挂载路径以 `/mnt/` 开头，与服务端要求的 `/uploads/` 冲突。
5. 修改任何部署字段时，请求体须显式包含 `agent:{id,version}`，否则 Agent 版本会自动升级。

## 阶段 0　收集前置值

以下取值无法自行获取，须向用户索取或指示用户在对应控制台操作。

| 取值 | 获取方式 |
|---|---|
| `workspace_id` | 百炼控制台。也可由 `bl config show` 读取 |
| `DASHSCOPE_API_KEY` | 百炼控制台 |
| 钉钉群机器人 webhook 与加签密钥 | 指示用户在群设置中添加自定义机器人，安全设置选择加签 |
| 钉钉 MCP URL | 指示用户打开 `https://mcp.dingtalk.com/#/detail?mcpId=9555&detailType=marketMcpDetail`，点击右侧「获取 MCP Server 配置」，复制 Streamable HTTP URL |

取得后写入环境变量文件，执行后续阶段前先验证连通性：

```bash
export BASE="https://<workspace_id>.cn-beijing.maas.aliyuncs.com/api/v1/agentstudio"
curl -s -H "Authorization: Bearer $KEY" "$BASE/deployments" | head -c 200
```

返回 404 表示基础地址错误，返回 401 表示密钥错误。完整说明见 `references/bl-managed-agent.md` B1。

## 阶段 1　建立去重台账

在钉钉多维表建立一张表，用于保存已推送内容的指纹。

先安装命令行工具并校验 schema 版本：

```bash
npm install -g mcporter
mcporter --version                                  # 建议 0.8.1 及以上
mcporter config add dingtalk-ai-table --url "<Streamable_HTTP_URL>"
mcporter list dingtalk-ai-table --schema            # 须出现 list_bases、create_records 等工具
```

若 schema 为旧版，表示 MCP 地址取自旧版服务，须按阶段 0 的链接重新获取。详细说明见 `references/dingtalk-mcp.md` A1。

### 字段契约

程序按字段名称解析字段 id，七个字段的**名称、类型、取值**均固定，任一不符将导致去重失效。

| 字段名 | 类型 | 写入取值 | 作用 |
|---|---|---|---|
| 标题 | 单行文本 | 标题正文 | 主字段，兼作语义排除清单 |
| URL指纹 | 单行文本 | 归一化后的 URL | URL 层去重 |
| 标题指纹 | 单行文本 | 小写去标点的标题 | 标题层去重 |
| 来源 | 单行文本 | 源名称 | 追溯 |
| 通道 | 单行文本或单选 | 固定为 `日报` 或 `实时` | 每小时配额按此值分类计数 |
| 日期 | **单行文本** | `YYYY-MM-DD`，北京时间 | 台账按日期范围检索 |
| 记录时间 | 单行文本 | ISO 时间戳 | 追溯 |

三条须严格遵守的约束：

1. 字段名须逐字一致。多空格、简写、别名均会使程序在读取台账时抛出 `台账缺少字段：<名称>`，本轮跳过不推送。
2. `日期` 必须建成单行文本，不得建成日期类型。程序以字符串相等匹配日期，日期类型字段将匹配不到任何行，结果是历史指纹全空、每轮全部判为新增。此为静默失效，日志仍会显示已载入条数。
3. `通道` 的取值须恰为 `日报` / `实时`。程序按 `实时` 汇总当日实时条数，取值不同则每小时配额不生效。

字段名不符时，也可通过 `DINGTABLE_FIELDS_JSON` 显式指定字段 id，见 `references/env-vars.md`。

`标题` 为建立 base 时自动生成的主字段，不需重复创建；其余六个须手动建立。

### 验证

建立后列出字段，逐项核对名称与类型：

```bash
mcporter call "$MCP" get_fields --args '{"baseId":"<baseId>","tableId":"<tableId>"}'
```

首次运行后，日志须出现 `台账已载入 N 条历史指纹` 且 N 大于零。若 N 为 0，按 `references/gotchas.md` C7 排查。

执行方式与限制条件见 `references/dingtalk-mcp.md` A3。要点：批量建字段时若存在不合法项会导致整批不落，单批不超过 3 个；新建字段与新建记录均存在最终一致性延迟。

完成后取得 baseId 与 tableId。

## 阶段 2　配置

由 `templates/env.example` 复制为 `.env`，填入阶段 0 与阶段 1 取得的取值。变量清单见 `references/env-vars.md`，其中必配项为：

```
DING_WEBHOOK_URL / DING_SECRET / DASHSCOPE_API_KEY
DINGTABLE_MCP_URL / DINGTABLE_BASE_ID / DINGTABLE_TABLE_ID
STATE_BACKEND=table
```

`.env` 可置于本目录之外，通过 `ENV_FILE` 指定路径。

## 阶段 3　打包与生成工程

```bash
node scripts/build-bundle.js            # 生成 dist/aihot-bundle.js
node scripts/init-managed-project.js    # 由 templates 生成 managed-agent/
bl managed-agent project validate --project managed-agent
bl managed-agent project build --project managed-agent
```

`validate` 须输出 `Project is valid`。若不符，按报错定位字段，修改 templates 后重新生成。

## 阶段 4　创建 Agent 与部署

本阶段使用两种工具，职责划分如下。

| 资源 | 工具 | 原因 |
|---|---|---|
| Agent、Environment、Skill、文件资源 | `bl managed-agent apply --file` | 命令行工具提供离线校验，并在 apply 时完成 YAML 到接口的转换 |
| 部署（Deployment） | API | 命令行工具的挂载路径校验规则与服务端冲突，无法提交 `/uploads/` 路径 |

不得尝试用命令行工具创建或更新部署，该路径不可用。命令行工具写入的部署声明可能出现在构建产物中，但无法通过 apply 提交。

```bash
bl managed-agent apply --file managed-agent/.openagentpack/build/agents.yaml --yes
node scripts/deploy-managed.js
```

第一条命令创建 Agent、Environment、Skill 与文件资源。资源已存在时 apply 会跳过，可重复执行。第二条命令上传程序与配置，创建或更新三项部署。

需沿用已有部署的名称时，通过 `REALTIME_NAME`、`DAILY_NAME`、`MONITOR_NAME` 指定，否则将新建部署。

部署完成后三项部署状态须为 `active`，且 `schedule.next_run_at` 为未来时间。

## 阶段 5　验证

手动触发一轮，并检查会话事件：

```bash
curl -s -X POST "$BASE/deployments/<deploy_id>/run" -H "Authorization: Bearer $KEY"
curl -s -H "Authorization: Bearer $KEY" "$BASE/deployments/<deploy_id>/runs"
curl -s -H "Authorization: Bearer $KEY" "$BASE/sessions/<session_id>/events?order=asc&limit=100"
```

事件中须出现以下内容，缺一即视为未通过：

| 应出现的内容 | 含义 |
|---|---|
| `已从挂载文件载入配置项: N` | 文件挂载成功且配置已读取 |
| `[bundle] 启动模式: <模式>` | Agent 正确执行程序 |
| `candidates N → fresh M` | 抓取与去重生效 |
| `[bundle] 结果: {"ok":true,...,"sent":"sent"}` | 推送成功 |

未通过时按以下顺序排查：

1. 仅加载技能而未执行程序：文件资源挂载于 Agent 而非 Deployment
2. 程序执行但提示未配置 DASHSCOPE_API_KEY：沙箱将该变量预定义为空字符串，密钥未生效
3. 运行失败且 session_id 为空：挂载路径填写为 `/mnt/...`

## 阶段 6　交付

向用户说明以下三项：

1. 推送节奏：实时每小时的运行区间，日报与巡检的执行时间，可通过修改部署的定时表达式调整
2. 巡检告警：巡检部署在正常时不发送消息，异常时发送钉钉告警。部署被平台自动暂停时无其他通知渠道
3. 文件有效期：百炼 File 资源保存 30 天，须约每 25 天执行续期

```bash
node scripts/ops-renew-files.js --check    # 检查剩余天数
node scripts/ops-renew-files.js            # 到达阈值时执行续期
node scripts/ops-healthcheck.js            # 立即巡检一次
```

## 参考资料

| 文件 | 内容 |
|---|---|
| `references/bl-managed-agent.md` | bl CLI 与 API 的校验规则、错误原文与处置 |
| `references/dingtalk-mcp.md` | MCP 调用方式、字段定义、读写限制 |
| `references/dingtalk-robot.md` | 机器人安全设置、加签算法、错误码 |
| `references/dedup-design.md` | 四层去重、补位机制、时效窗口 |
| `references/gotchas.md` | 问题索引，按症状检索 |
| `references/env-vars.md` | 50 个环境变量说明 |
| `references/deploy-flow.md` | 各阶段的命令与成功判定汇总 |

## 目录内容

```
runtime/          机器人源码，19 个零依赖 Node 模块（用于重新构建 bundle）
scripts/          打包、部署、巡检、续期、隐私检查
templates/        工程模板，全部为占位符
references/       参考资料，按需查阅
```

部署前须先执行阶段 3 生成 `dist/aihot-bundle.js`。修改 `runtime/` 下代码后须重新执行阶段 3 与阶段 4 使改动生效。