---
name: dingtalk-table-to-managed-agent
description: Use when the user wants to turn rows of a DingTalk AI table (多维表) into Bailian / 百炼 Managed Agents and write the results back into a publishing table — e.g. "把任务表里的 skill 都建成 agent 并回填上架表", "识别钉钉表格内容 → 创建 managed agent → 回填", "表格里的 agent_id / 成本 / 验证结果要回填". Also use when continuing such a batch run (resume, recover interrupted run, correct costs, clean up duplicate skills/agents).
metadata:
  version: "1.0.0"
  requires:
    bins: ["node", "npm", "mcporter", "bl", "curl", "unzip"]
---

# 钉钉 AI 表格 → 百炼 Managed Agent → 回填上架表

> 写作约定：不复述原因与历史，不写旁白；括号只放取值、字段类型、单位这类必要信息。

把钉钉 AI 表格里的 Skill 任务批量变成百炼上可用的 Managed Agent，跑通测试后把真实结果回填上架表。

## 百炼 CLI 依赖

- 首次使用百炼 CLI 前，运行 `bl --version`。
- 若未安装，按[官方安装指引](https://bailian.aliyun.com/cli/install.md)安装，再运行 `bl --version` 验证。

## 核心原则

1. **不编造**：uid、workspace、agent_id、成本只能来自平台真实数据或表内已有行。
2. **先试点再放量**：先执行 3 条核对，再分批执行，每批 3~5 条。
3. **同名 skill 不重复上传**：远端已存在则绑定（官方优先），不存在时再上传。
4. **成本先说清**：单条会话 ¥0.2~30，跑批前告知预估并确认。
5. **`--yes` / `apply` / 删除类操作先给预览再确认。**
6. **示例提问规范**：「Quick Start（快速开始案例）」「快速开始ability_prompts」须填 3~5 条示例提问。每条应为具体、可直接发送的提问（含明确对象与诉求），场景互不重叠，且不超出该 Skill 的能力边界。示例来源不限：Skill 自带用例可直接引用，亦可依据能力描述拟定。禁用泛化分类式条目（如"典型任务""流程说明""质量检查"）。
7. **文案语言与长度**：上述两列及「描述description」一律使用中文（英文术语转等义中文，链接保留原样）；描述 ≤50 字、单行。

---

## 0. 前置条件

| 依赖 | 安装 |
|---|---|
| Node.js ≥ 18.17 | — |
| mcporter | `npm install -g mcporter` |
| 钉钉 AI 表格 MCP | `mcporter config add dingtalk-ai-table --url "<Streamable HTTP URL>"`，URL 从 <https://mcp.dingtalk.com/#/detail?mcpId=9555&detailType=marketMcpDetail> 复制 |
| 配套 Skills | 缺少时执行 `bl skill init` |
| 百炼鉴权 | `bl auth login --api-key <key>` |

检查：`node scripts/check_env.js`，加 `--install` 自动装 CLI。

开工前比对上面查到的 CLI 版本与 `npm view bailian-cli version`；本地旧则**问用户**是否 `bl update`。

安装与排错见 [references/dingtalk-mcp-setup.md](references/dingtalk-mcp-setup.md)、[references/bailian-cli-setup.md](references/bailian-cli-setup.md)。

## 1. 配置

```bash
cp config.example.json pipeline.config.json
```

```jsonc
{
  "workDir": "./agent-pipeline-work",
  "dingtalk": {
    "server": "dingtalk-ai-table",
    "baseId": "",                      // 建议直接写 baseId
    "taskTable": "任务表",
    "publishTable": "上架表示例"        // 换表只改这里
  },
  "bailian": {
    "workspaceId": "llm-example",   // 或写 baseUrl
    "region": "cn-beijing",
    "model": "performance",
    "tools": ["bash","read","write","edit","glob","grep"]
  },
  "publish": { "accountUid": "", "consoleWorkspace": "" }   // 留空则从上架表已有行读取
}
```

默认按「上架表示例」字段格式。换表只改 `publishTable`，脚本按列名适配，匹配不到的列跳过并在日志提示。

字段语义见 [references/field-mapping.md](references/field-mapping.md)。

## 2. 读取表格 → 归组 → 准备素材

```bash
node scripts/discover.js      # 定位 Base/表/字段、拉任务行与远端 skill 清单
node scripts/group_tasks.js   # 任务行归组成「Agent 任务」
node scripts/prepare.js       # 准备 skill 素材、生成 instructions 与"快速开始"
```

### 2.1 任务 → Agent 映射

一个 Agent 可以挂多个 Skill。归组优先级：

| 规则 | 配置 |
|---|---|
| ① 显式指定 | `task.groups = { "<Agent 名>": ["slug1","slug2"] }` |
| ② 按列归组 | `task.groupField = "<任务表列名>"`，同值归一个 Agent |
| ③ 按标题归组 | `task.groupByTitle = true` |
| ④ 默认 | 一行 = 一个 Agent |

归组后多个 Skill 挂在同一个 Agent 上，`关联Skill` 列写多个值。

先以小样本试跑：

```bash
node scripts/group_tasks.js                            # 看归组结果
node scripts/prepare.js --only <组key 或 slug1,slug2>    # 挑 3 组试点
node scripts/pipeline.js cells --only <组key> --full     # 预览将写入的单元格
node scripts/pipeline.js argv                            # 预览将执行的 bl 命令（只读）
```

`prepare.js` 对未匹配到远端的行会按 SKILL.md frontmatter name 复核，然后判定：

- 远端有官方同名 skill → `official` 绑定
- 远端有自定义同名 skill → `custom` 绑定
- 都没有 → 复制干净目录准备上传

## 3. 建 Agent + 测试 + 回填

### 3.0 列的默认策略

| 列 | 默认行为 | 问用户 |
|---|---|---|
| 效果演示 | 回填真实会话报告 md | 否 |
| 介绍轮播图1/2/3**效果**列 | 生成 3 张并回填 | 否 |
| **头像**列 | 生成 1 张方图并回填；形象贴合该 Agent，图内不出文字 | 否 |
| 轮播图1/2/3**描述**列 | 随图写入 | 否 |
| **描述description** 列 | 生成时按 `publish.descMaxChars`（默认 50）自动精简，保证 ≤50 字单行中文 | 否 |
| **Quick Start（快速开始案例）**、**快速开始ability_prompts** 列 | **3~5 条示例提问**（具体、可直接发送、场景不重叠、不越能力边界；Skill 用例优先，不足则依能力描述拟定；禁用泛化分类式条目。`publish.quickExamples.auto` 默认开）；**须为中文**（`publish.zhText.enabled` 默认开）；链接原样保留 | 否 |
| 图片**素材**列：选中/半选中/未选中卡图、介绍轮播图**url 列**、**轮播图intros** | 不回填，上架备注写"待补"（intros 要永久 URL，附件 URL 2h 就过期） | **是，写表前问一次** |

```jsonc
"publish": {
  "effectDemo": { "mode": "report", "formats": ["md"], "field": "效果演示" },
  "carousel": { "enabled": true, "auto": true, "mode": "attachment", "slides": 3, "parallel": 3,
                "stylePreset": "auto" },      // auto=按 agent 类型选风格，找不到合适的用 3d-clay；也可写死某个预设名统一全表
  "avatar": { "enabled": true, "auto": true, "mode": "attachment", "column": "", "size": "1:1" },   // column 留空=按列名「头像」自动定位；表里没有就跳过
  "imageFieldsAsked": false,     // 未置 true 时 run 拒绝回填
  "imageFields": "user"          // user | agent | skip
}
```

问一次即可，换表或数量级变化时再问：

> 上架表的图片**素材**列（选中/半选中/未选中卡图 / 介绍轮播图 **url 列** / 轮播图intros）怎么处理？
> A 你们自己上传（默认，我在「上架备注」标待补） B 我按每个 Agent 的能力生成 C 这些列都不填
>
> 效果演示列会默认回填真实会话报告；介绍轮播图的**效果附件列**与**头像列**默认生成并回填，**url 列**需要你们提供稳定图床。

### 3.1 执行

```bash
node scripts/pipeline.js run --limit 15 --dry-run   # 干跑看计划
node scripts/pipeline.js run --limit 15             # 建 → 测 → 回填
node scripts/pipeline.js status                     # 进度 / 累计成本 / 待处理
```

每条记录：

1. **建 Agent**：幂等，`agents.state.json` 已有同名就复用
   - official → `--skill <官方id> --type official`
   - custom → `--skill <skill_id>`
   - upload → API 直传后 `--skill <新id>`
   - 多 Skill：`--type` 作用于该命令所有 `--skill`；官方+自定义混合时，自定义改用 `--skill-dir`（脚本自动选路）
2. **跑测试会话**：`bl managed-agent session run --agent <key> --environment <env名> --prompt <典型任务> --no-stream --output json`
3. **按证据判定**：`status=idle` && `stop_reason.type=end_turn` && `output_tokens>0`，且事件有 `tool_call` 命中 `skills/`
4. **回填一行**：`关联Skill` 写 `<名字>@<版本>`，版本与「版本」列取 `agent get` 的真实值
   - 「描述description」列**限长**（上架平台限制，实测 ≤50 字）：`publish.descMaxChars`（默认 50）超长时自动精简为「做什么+输出什么」的单行中文
   - 「Quick Start（快速开始案例）」与「快速开始ability_prompts」：**3~5 条示例提问**（硬性规则，见核心原则 6）。`buildPrompts` 逻辑：Skill 用例 ≥3 条直接引用**原文**；不足 3 条且 `publish.quickExamples.auto=true`（默认）时依能力描述**拟定**，拟定失败则退化为"仅使用已有用例"并在备注标注；不再生成通用占位模板，`BAD_LABEL` 会滤除泛化分类式条目
   - 上述两列**须为中文**：Skill 用例多为英文，回填前检测到英文会**自动等义中文化**（链接保留；专有名词转中文译名，如 SolidWorks→三维建模软件、Nature→《自然》期刊）。默认开启（`publish.zhText.enabled=true`；置 false 仅告警不翻译）；存量数据用 `node scripts/zh_text.js scan` / `fix --commit` 修

`run` 在创建首个 Agent 前先打一次不带 `--yes` 的 scoped plan 预览；`run.previewFirst=false` 可关。

已建已测记 `work/run_state.json`，已回填记 `work/written.json`，重跑不重复建/写。

命令细节与安全闸门以 `bailian-managed-agent` skill 为准，速查见 [references/managed-agent-commands.md](references/managed-agent-commands.md)。

### 3.1.1 系统提示词（每个 Agent 的 instructions）

每个 Agent 的系统提示词按 **8 段式**写，细节见 [references/system-prompt-guide.md](references/system-prompt-guide.md)：
①角色与使命 ②范围与非目标 ③行为准则（must/never 直陈式，prefer/consider 建议式）④工作流清单 ⑤工具使用策略 ⑥输出契约（标题/字段/证据/篇幅上限）⑦不确定与升级 ⑧示例（可选，最有代表性的放最后）。

**按实际情况取舍**：没有内容的段落直接删，不留空壳；**不复述** SKILL.md 的流程细节（只写"必须读 Skill 并按它执行"），否则提示词会随 Skill 更新而失效。篇幅 300~1000 字。

`prepare.js` 的 `instructionTemplate()` 已按此结构生成骨架（落到 `work/agents-project/instructions/<key>.md`）；要更贴合某个 Skill，用指南末尾的 LLM 提示词精修。

### 3.2 效果演示列（自动）

`run` 写完行后自动执行：

```bash
node scripts/session_report.js build  --only <slug>            # 导出 reports/<slug>.md
node scripts/session_report.js attach --only <slug> --commit   # 上传到「效果演示」列
```

`mode=screenshot` 时需截图能力，用 `attach --file <png> --commit`；无截图条件则改用 md 报告。
手工单独 `attach` 前先看 dry-run。

### 3.3 介绍轮播图

`run` 写完行后自动执行 `design` → `gen` → `attach --commit`。手工跑：

```bash
node scripts/carousel.js design --only <slug> [--force]   # 按能力写提示词
node scripts/carousel.js plan   --only <slug>             # 复核
node scripts/carousel.js gen    --only <slug> [--slide N] # 出图，一条 3 张并行
node scripts/carousel.js attach --only <slug> --commit    # 回填附件列
```

- 关闭：`publish.carousel.enabled=false`，或本次加 `--no-carousel`；`auto=false` 则不在 `run` 里自动跑。
- 并行度 `publish.carousel.parallel=3`，`--parallel N` 上限 8。限流按账号+工作空间+模型算，与进程数无关；脚本自动退避重试 20s/45s，仍失败就降到 `--parallel 2`。
- 每张落盘记状态，重跑只补没出的。
- 只写附件列 `介绍轮播图N效果` 与文本列 `轮播图N描述`。url 列与 `轮播图intros` 不写：生图只给 48h 临时 URL。

提示词规范，固化在 `scripts/design_prompts.js`：**先提炼 3 个核心功能点 → 定统一风格设定 → 每张一条英文提示词**（含风格词），最后打印出图命令。
**风格按 agent 类型自动选**，内置类型→风格映射，兜底 `3d-clay`；见 [references/carousel-prompt-guide.md](references/carousel-prompt-guide.md) 风格指南）。
**同一条目 3 张共用一套风格/配色/背景/固定角色**，由代码拼统一前缀，差异只靠构图、动作、道具、卡片形态；**条目之间**才换配色与角色。
画面：左人物 + 右功能卡片；3D 卡通黏土/皮克斯风；严禁每张都拿平板；图内只保留一个中文主标题（标签纯中文，中英混排会乱码）。

完整写法与样例见 [references/carousel-prompt-guide.md](references/carousel-prompt-guide.md)。

### 3.4 头像

`run` 写完行后自动执行 `design` → `gen` → `attach --commit`。手工跑：

```bash
node scripts/avatar.js design --only <slug> [--force]   # 按能力写头像提示词
node scripts/avatar.js gen    --only <slug> [--force]   # 出图：1:1 方图，单张 1~2 分钟
node scripts/avatar.js attach --only <slug> --commit    # 回填「头像」列
node scripts/avatar.js list                             # 状态一览
```

- 模板为**电影感写实人像**：背面转 1/3 侧脸、轮廓光、渐变底、右侧水平动感模糊。模型只填 7 个占位符，内容贴合该 Agent 能力。
- **图内不出现文字**：代码补无文字约束，负向词带 `文字/乱码/卡通/3D渲染`。
- 参考图：`publish.avatar.refImage` 填 URL 或本地路径，`refMode` 选 `prompt`（默认，仅作风格标杆）或 `edit`（img2img 底图）。
- 列定位：默认按列名「头像」匹配；`publish.avatar.column` 可指定其他列名。
  **表里没有该列、或该列不是 attachment 类型 → 跳过并提示，不报错**。url 列需永久图床。
- 关闭：`publish.avatar.enabled=false`，或本次加 `--no-avatar`。

## 4. 中断恢复与成本校正

```bash
node scripts/pipeline.js recover    # 从 API 捞回已完成会话的证据，不重跑
node scripts/pipeline.js costs      # 用会话最终用量校正「成本测算（元）」
```

中途快照会低估成本，须等 `idle` 或跑 `costs`。

## 5. 清理

```bash
node scripts/cleanup.js    # 清掉 agents.yaml 未落地的 -2/-3 声明，只改本地 YAML
```

远端清理：`POST /agents/{id}/archive`、`DELETE /skills/{id}`；无 DELETE 接口，删前确认。幽灵占名只能控制台删：API 报"不存在"但列表仍显示。

## 6. 可选：写回任务表

任务表的 `验证通过` 写 `是`、`已上线` 写 `是`，需两列存在。`已上线` 指 agent 已在百炼跑起来，与上架表 `上架状态` 不冲突。人员类列，如 `内容负责人`、`验证人`没指定就留空。

## 7. 汇报模板

每批结束汇报：完成条数 / 新建 agent 数 / 测试证据（是否读到 skill 文件）/ 回填行数 / **本批真实成本** / 异常与待人工处理项。

## 8. 隐私与密钥

不要把真实值写进任何会分享的文件：skill、脚本、示例、截图、Git。

| 数据 | 处理 |
|---|---|
| 钉钉 MCP URL | 内含 access token，只放本地 mcporter 配置 |
| 百炼 API Key | 只走 `DASHSCOPE_API_KEY` 或 `~/.bailian/config.json`，不打印不落盘 |
| 管控账号 uid / 工作空间 ID / console workspace | 从表内已有行读或写本地 `pipeline.config.json` |
| 钉钉 corpId / userId | 人员列没指定就留空 |
| 表格行内容 | `workDir` 含表数据快照，不要提交公共仓库 |

```bash
echo 'pipeline.config.json' >> .gitignore
echo 'agent-pipeline-work/'  >> .gitignore
```

分享本 skill 前确认 `references/` 无真实 uid、workspace id、Base/表 id、agent/skill id。

---

## 脚本清单

| 脚本 | 作用 |
|---|---|
| `check_env.js` | 前置检查 + 钉钉 schema 守门 + CLI 版本比对；`--install` 自动装 |
| `lib.js` | 配置、mcporter/bl 调用、字段解析、zip/SKILL.md 处理、REST 直连、环境认领 |
| `discover.js` | 读 Base/表/字段/记录、远端 skill 清单、上架表模板真实值 |
| `group_tasks.js` | 任务 → Agent 归组 |
| `prepare.js` | skill 归属判定、素材准备、生成 instructions，产出 manifest |
| `pipeline.js` | `run` / `argv` / `recover` / `costs` / `cells` / `status` / `cleanup` |
| `session_report.js` | `build` 导出会话报告 / `attach` 上传附件 |
| `carousel.js` | `design` / `plan` / `gen` / `attach` / `list` 轮播图 |
| `design_prompts.js` | 轮播图提示词生成与差异化自检；头像提示词（沿用同一条目角色） |
| `avatar.js` | `design` / `plan` / `gen` / `attach` / `list` 头像（1:1、图内无文字） |
| `upload_skill_api.js` | 上传自定义 skill；同名且 active 时复用 |
| `zh_text.js` | 「快速开始案例必须中文」的执行器：`scan` 查哪些行含英文；`fix --commit` 用等义中文重写（链接保留）。生成时由 `publish.zhText` 自动调用 |
| `cleanup.js` | 清理 agents.yaml 未落地声明 |

## 参考文档

- [references/dingtalk-mcp-setup.md](references/dingtalk-mcp-setup.md) — MCP 安装、schema 守门、附件过期
- [references/bailian-cli-setup.md](references/bailian-cli-setup.md) — bl 安装/鉴权/版本预检/专属端点
- [references/managed-agent-commands.md](references/managed-agent-commands.md) — 命令速查、agents.yaml 形态、REST 表
- [references/field-mapping.md](references/field-mapping.md) — 字段映射与取值口径
- [references/system-prompt-guide.md](references/system-prompt-guide.md) — Agent 系统提示词的 8 段式结构与取舍、自检清单
- [references/pitfalls.md](references/pitfalls.md) — 实测问题与排错
- [references/worked-example.md](references/worked-example.md) — 64 条真实跑批数据与恢复过程
- [references/carousel-prompt-guide.md](references/carousel-prompt-guide.md) — 轮播图提示词指南

### 外部 skill：`bl skill init` 自带

| Skill | 用途 |
|---|---|
| `bailian-managed-agent` | **建/测 Agent 的权威参考**：`bl managed-agent` 全量命令、agents.yaml、Safety guardrail。与本 skill 冲突时以它为准 |
| `bailian-cli` | `bl` 通用用法：app / memory / knowledge / usage / mcp |
| `bailian-protocol` | 共享协议：consent、版本预检、鉴权、错误上报 |

缺失时执行 `bl skill init`。`check_env.js` 会校验。

## 高压场景对照

| 念头 | 现实 |
|---|---|
| "图片列无素材，跳过" | 图片素材列：卡图 / 轮播图 url 列 / intros 须先询问用户；`imageFieldsAsked=false` 时脚本拒绝回填。轮播图**效果附件列**与**头像列**不属此类，默认生成 |
| "轮播图等用户提" | 轮播图与效果演示默认自动，不问；只有"图片素材列由谁提供"要问一次 |
| "一行任务 = 一个 Agent" | 一个 Agent 可挂多个 Skill，须先执行 `group_tasks.js` |
| "plan 无报错即无问题" | plan 不校验 skill 的类型与存在性，类型错误延至 apply 阶段才暴露；混合类型须改用 `--skill-dir` 形式 |
| "catalog 显示 1.3 就写 1.3" | 实际绑的是最新 active 版本，可能不同；回填用 `agent get` 真值 |
| "效果演示先空着 / 用示意图充数" | 该列默认回填真实会话报告，带 session_id 与数据来源 |
| "同名 skill 覆盖上传" | 会被拒绝；必须绑定已有的（官方优先） |
| "CLI 报错就是失败" | 会话可能只是 600s 客户端超时；`Create-only cannot adopt...` 是设计行为而非 bug |
| "成本按中途 usage 记" | 会低估，须等 `idle` 或跑 `costs` |
| "--instructions 传绝对路径" | Windows 绝对路径会变成字面文本，必须 `./相对路径` |
| "中断后整体重跑" | 先执行 `recover`，再补齐缺失条目 |
| "凭习惯填写人员列" | 未指定则留空 |