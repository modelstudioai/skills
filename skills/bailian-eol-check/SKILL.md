---
name: bailian-eol-check
description: 百炼下线预警。用于核查账号在用模型是否存在官方下线风险；实时获取最新下线公告，与近期实际调用模型比对，列出命中模型、下线时间、推荐替换模型及迁移建议。
metadata:
  version: "2.2.0"
---

# 百炼下线预警

## 一句话说明

核查账号近期实际调用的百炼模型是否命中最新官方下线公告，输出受影响模型、下线时间、推荐替换模型、公告来源与迁移建议。脚本完全自包含（`SKILL.md` + `scripts/check_model_deprecation.mjs`），不依赖宿主应用代码，**不内置任何下线模型清单**；每次执行实时获取最新公告并进行比对：

1. 打开百炼文档页 `https://docs.bailian.console.aliyun.com/zh/model-studio/model-depreciation`，在「下线模型列表」里找到最新的「x年x月x日将下线」小节；
2. 解析该小节指向的阿里云公告链接（形如 `https://www.aliyun.com/notice/118728`），进公告取正文；
3. 从公告正文的表格里解析出「模型名称 / 推荐替换模型」以及影响时间、停止新购时间；
4. 用 `bl monitor models` 拉当前账号最近实际调用的模型，两者比对，命中即给出预警与替换建议。

## 百炼 CLI 依赖

仅在运行本地脚本时检查。若宿主已提供 CLI，按「前置条件」中的实际路径执行以下命令。

- 首次使用百炼 CLI 前，运行 `bl --version`。
- 若未安装，按[官方安装指引](https://bailian.aliyun.com/cli/install.md)安装，再运行 `bl --version` 验证。

## 何时使用

用户提到以下意图时触发：

- 我调用的模型有没有要下线的 / 下线风险
- 百炼模型下线公告 / 模型下线清单
- 当前模型还能用多久 / 什么时候停止服务
- 某模型要被替换成什么 / 迁移建议
- 账号里在用的模型是否需要迁移

## 前置条件

| 依赖 | 要求 |
| --- | --- |
| `bl`（bailian-cli） | 已在 PATH 中，或用环境变量 `BAILIAN_BIN` 指向它。指向 `bailian.mjs` 这类 node 脚本时脚本会用 `BAILIAN_NODE`（默认 PATH 里的 `node`）启动 |
| Node | 22.13 及以上，仅用内置模块，无需 npm install（宿主自带 Node 直接运行） |
| bl 登录态 | `BAILIAN_CONFIG_DIR` 下的 `config.json` 里有有效的 `access_token`（见「凭证来源」），脚本不登录、不读 AK/SK |
| 网络 | 能访问 `docs.bailian.console.aliyun.com`、`t.aliyun.com`、`www.aliyun.com` |
| `curl` | 可选兜底：本机有 TLS 中间代理导致 Node fetch 证书校验失败时自动改用系统 curl |

## 公告是怎么找到的（两步，全部实时）

### 第一步：文档页 → 最新公告链接

文档页是服务端渲染的静态 HTML，脚本直接 HTTP 抓取后用正则定位：

- 小节标题：`(\d{4})年(\d{1,2})月(\d{1,2})日(将下线|已下线)`
- 紧接着标题的小节内容里取第一个公告链接：`www.aliyun.com/notice/(\d+)`

同一小节在页面里会重复出现（RSC 数据、正文、目录各一份），脚本按 `(日期, 状态, 公告号)` 去重，并按日期倒序排序，**优先取最新的「将下线」**；只有当页面里没有「将下线」小节时，才退回最新一条「已下线」，并在 `warnings` 里说明。

### 第二步：公告链接 → 下线清单

公告页正文是前端渲染的，直接抓 HTML 拿不到内容，所以走公告详情接口：

```
GET https://t.aliyun.com/abs/bulletin/bulletinDetail?id=<公告号>&language=zh&website=cn
    Origin: https://www.aliyun.com
    Referer: https://www.aliyun.com/notice/<公告号>
```

> 该接口只认 `www.aliyun.com` 的 `Origin`/`Referer`，缺了会返回 `illegal origin`。

返回 `data.info.detailList[]`，取 `language` 为 `zh` 的那条，用它的 `contentHtml` 解析表格，用 `content` 纯文本兜底：

- 表头里包含「模型名称」的列 → 下线模型名；
- 表头里包含「替换」或「推荐模型」的列 → 推荐替换模型；
- 正文「影响时间」→ 正式下线时间；「…（停止新购 EOM）」→ 停止新购时间。

公告换版式时脚本会退回「`X 替换为 Y`」这类句式解析；都解析不到时 `warnings` 里明确写「需人工阅读公告确认清单」，不会编造清单。

## 执行方式

### 在 QwenWork 应用内（首选）

应用已把本 Skill 包成 App Tool **`model_deprecation_insight`**，它负责用随包 vendor 的 `bailian-cli`
（node 启动 `bailian.mjs`）与应用私有登录态跑脚本，并自动落盘供首页回显。运行前会先调应用自己的
`ensureBlAuth` 把 `dataDir/bailian-config/config.json` 里的 console token 续期：

```json
{ "workspaceId": "可选，限定单个业务空间", "days": 7 }
```

拿到工具返回后**不要自己改写结论**：`headline` / `summary` 里的一句话结论、`notice` 里的公告信息、
`hits` 里的命中模型，以及 `recommendations` 里的建议条目都已经是最终结果。
用户要的是可执行结论时，直接按 `recommendations[].title / action / process / caution` 复述即可。

首页「重新分析」按钮走的就是这条链路（Agent 调工具 → 结果落盘 `model-deprecation-latest.json`），
与费用研判合并展示在「费用优化」建议区。

### 脱离应用直接跑脚本

```bash
node <skill 目录>/scripts/check_model_deprecation.mjs --days 7
```

旧的 `check_model_deprecation.py` 保留一个版本作应急兜底，新环境不再需要 Python。

可选参数：

| 参数 | 默认 | 说明 |
| --- | --- | --- |
| `--days <n>` | 7 | 采样账号最近 N 天的调用统计 |
| `--workspace-id <id>` | 全部空间 | 限定单个业务空间 |
| `--config-file <path>` | `$BAILIAN_CONFIG_DIR` 或 `~/.bailian` 下的 `config.json` | 复用哪份 bl 登录态 |
| `--doc-url <url>` | 百炼下线文档页 | 换文档页地址 |
| `--notice-url <url>` | 无 | 跳过文档页发现，直接指定某条公告 |
| `--notice-json <path>` | 无 | 离线模式：直接读一份公告详情接口返回的 JSON（调试/回归用） |

脚本内部固定流程：

1. 抓文档页 → 定位最新「将下线」公告 → 取公告正文 → 解析下线清单（见上）。
2. 读 `config.json` 校验 `access_token`，并取其 `console_region`；**不登录、不换 token、不读 AK/SK**。
3. `bl monitor models --days <n> --sort-by callCount --order DESC --max-results 50 --skip <k>` 翻页拉全量调用模型。
4. 模型名与清单比对：先精确匹配，再对 `-YYYY-MM-DD` 快照后缀做基础模型名匹配。
5. 输出结构化 JSON（见「输出」）。

## 凭证来源

只有一个来源：**已有的 bl 登录态**。与 `bailian-model-fit/scripts/advisor.mjs` 完全一致：

1. 定位配置文件：`--config-file` > `BAILIAN_CONFIG_DIR` > `~/.bailian`，取其中的 `config.json`；
2. 校验顶层有非空 `access_token`，缺失即 `state:unconfigured` 并提示如何登录；
3. 把 `BAILIAN_CONFIG_DIR` 设为该文件的父目录后调 `bl`，让所有子命令复用同一份登录态；
4. 读取 `console_region`，只对 `monitor` / `log` 系命令追加 `--console-region`。

| 运行场景 | 登录态从哪来 |
| --- | --- |
| QwenWork 应用内 | 应用维护在 `<dataDir>/bailian-config/config.json`，Service 跑脚本前会先 `ensureBlAuth` 续期 |
| 脱离应用 | 先执行 `bl auth login --open-api`（或 `bl auth login --console`）写入 `~/.bailian/config.json` |

脚本自身不登录、不写任何文件、不读 AK/SK，因此不含任何密钥；登录态过期时由宿主（应用）或用户重新登录。

## 输出

```json
{
  "ok": true,
  "state": "ready",
  "headline": "最近 7 天命中 2 个已宣布下线的模型：qwen3.5-plus、qwen3.5-plus-2026-04-20",
  "summary": "经与最新官方下线公告《【大模型服务平台百炼】部分Qwen3.5系列旧版本模型下线通知》比对，…",
  "notice": {
    "noticeId": "118728",
    "noticeUrl": "https://www.aliyun.com/notice/118728",
    "noticeTitle": "【大模型服务平台百炼】部分Qwen3.5系列旧版本模型下线通知",
    "status": "将下线",
    "offlineAt": "2027-01-19 10:00:00",
    "eomAt": "2026-11-18",
    "modelCount": 4,
    "models": [
      { "model": "qwen3.5-plus", "replacement": "qwen3.8-flash", "offlineAt": "2027-01-19 10:00:00" }
    ]
  },
  "offlineAt": "2027-01-19 10:00:00",
  "hits": [
    {
      "model": "qwen3.5-plus",
      "callCount": 1200,
      "callSuccessCount": 1180,
      "callFailedCount": 20,
      "offlineAt": "2027-01-19 10:00:00",
      "replacement": "qwen3.8-flash"
    }
  ],
  "recommendations": [
    {
      "priority": "orange",
      "title": "qwen3.5-plus 将于 2027-01-19 10:00:00 下线，需迁移到 qwen3.8-flash",
      "action": "把调用 qwen3.5-plus 的代码、环境变量与 API Key 绑定改为 qwen3.8-flash；近 7 天该模型共有 1200 次调用，先灰度小比例流量比对质量与成本，再全量切换。",
      "evidenceIds": [],
      "tags": ["MaaS", "模型下线"],
      "saving": "",
      "process": ["在代码仓库与配置中心检索 qwen3.5-plus，确认调用方与所属业务空间", "…"],
      "problem": "官方公告《…》已把 qwen3.5-plus 列入下线清单，近 7 天该模型仍有 1200 次调用。",
      "caution": "下线后模型将停止推理服务，仍在调用的应用会直接失败。"
    }
  ],
  "warnings": [],
  "generatedAt": "2026-11-01T21:01:39+08:00"
}
```

| 字段 | 说明 |
| --- | --- |
| `ok` | 是否成功产出可用结论 |
| `state` | `ready` / `error` / `unconfigured` |
| `headline` | 一句话结论 |
| `summary` | 简短解释 |
| `notice` | 本次实际比对的那条公告：链接、标题、状态、下线时间、停止新购时间、模型数、完整清单 |
| `notice.status` | `将下线` 或 `已下线`（后者表示文档页当前没有待下线小节，已退回最新已下线公告） |
| `offlineAt` | 命中的模型中最早的下线时间；无命中时取公告的下线时间 |
| `hits` | 命中下线清单且近期有调用的模型，按调用量降序 |
| `hits[].replacement` | 公告给出的推荐替换模型，公告未给时为空串 |
| `recommendations` | 与首页费用研判**同格式**的建议列表，每个命中模型一条；`priority` 按距下线天数给（≤30 天 red、≤90 天 orange、更远 yellow），`saving` 恒为空串（下线预警不是省钱建议） |
| `warnings` | 非致命问题：解析不到表格、无调用记录、退回「已下线」小节等 |

`ok:false` 时 `notice` 仍会带上已解析出的公告信息（便于在 `bl` 不可用时至少告知用户下线公告的内容），
`recommendations` 为空数组，保证成功与失败输出结构一致。

## 约束

- **不内置清单**：下线模型、替换模型、下线时间全部来自当次运行的公告抓取，禁止写死在脚本或文档里长期复用。
- **只取最新**：只看文档页最新的「将下线」小节；历史「已下线」小节仅在没有待下线公告时作为兜底。
- **只读**：不修改云资源，不切换模型，不删除日志。
- **登录态只读复用**：不登录、不换 token、不写 `config.json`；应用内复用私有登录态目录，脱离应用时默认读 `~/.bailian`。
- **不虚构**：解析不到表格就在 `warnings` 里说明并要求人工核对，绝不凭印象补全模型名或替换模型。

## 错误处理

| 场景 | 行为 |
| --- | --- |
| 文档页抓取失败 / 结构变更 | `ok:false, state:error`，提示文档页结构可能已变更，附抓取错误 |
| 文档页没有「将下线」小节 | 退回最新「已下线」公告，`notice.status` 标记并在 `warnings` 说明 |
| 公告详情接口非 JSON / 返回 `illegal origin` | `ok:false`，说明接口拒绝了请求（检查 Origin/Referer 是否被代理改写） |
| 公告正文解析不到模型表格 | 仍返回公告信息，`warnings` 提示需人工阅读公告 |
| `config.json` 不存在 / 没有 `access_token` / 令牌已过期 | `state:unconfigured`，说明如何登录以复用登录态，`notice` 照样返回 |
| `bl monitor models` 返回 Unauthorized（账号 IP 白名单/安全管控） | `state:unconfigured`，原样带出错误信息；需在阿里云侧放通来源 IP 后重跑 |
| 最近 N 天没有调用记录 | `ok:true`，`hits` 为空，`warnings` 说明无需预警 |
| 未找到 `bl` / `node` | `ok:false` 并提示安装 bailian-cli 与 Node 22.13+ |
| Node fetch 证书校验失败（企业 TLS 代理） | 自动改用系统 `curl` 重试；两者都失败才报错 |

## 目录结构

```
bailian-eol-check/
├── SKILL.md
└── scripts/
    └── check_model_deprecation.mjs   # 内置模块 only，Node 22.13+，无第三方依赖
```
