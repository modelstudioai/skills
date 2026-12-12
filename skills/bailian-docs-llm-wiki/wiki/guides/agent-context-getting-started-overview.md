# agent context getting started overview

ParseX 是百炼平台面向开发者与 Agent 的文档智能服务，提供 **Parse（文档解析）** 与 **Extract（信息抽取）** 两种能力：前者把图文、音视频转换为可读取的结构化内容，后者按 JSON Schema 从图文材料中抽取强类型业务字段并给出原文来源。标准上手路径是「控制台跑样本 → 核对结果 → 保存配置拿到 `config_id` → 通过 REST API / CLI / Skill 异步调用」，详见 [产品概览](../../raw/application-user-guide/agent-context/getting-started-overview.md)。

## 能力选择与支持范围

| 比较项 | Parse 文档解析 | Extract 信息抽取 |
| --- | --- | --- |
| 目标 | 读取并整理材料内容 | 获得指定的业务字段 |
| 输入 | 文档、图片、音频、视频 | 图文文件，或可复用的图文 ParseResult |
| 需要定义 | 解析范围、增强选项、输出格式 | 字段名、类型、说明（Schema） |
| 输出 | 正文、表格、图片描述、媒体内容与时间位置 | 字段值、字段状态、Citation（来源页码） |
| 适用判断 | Agent 需要阅读材料、理解上下文 | 应用已明确要取哪些数据 |

Extract **不支持音频和视频**，也不能复用音视频的 ParseResult；这类材料只能走 Parse（见 [常见问题](../../raw/application-user-guide/agent-context/getting-started-overview/settings-configurations/faq.md)）。

### 支持的格式

| 类别 | 格式 |
| --- | --- |
| 文档 | `.pdf`、`.doc`、`.docx`、`.rtf`、`.pages`、`.ppt`、`.pptx`、`.key`、`.xls`、`.xlsx`、`.xlsm`、`.csv`、`.numbers` |
| 图片 | `.png`、`.jpg`、`.jpeg`、`.bmp`、`.gif` |
| 文本 / 网页 / 电子书 | `.md`、`.markdown`、`.txt`；`.html`、`.htm`；`.epub`、`.mobi` |
| 音频（仅 Parse） | `.mp3`、`.wav`、`.aac`、`.amr`、`.flac`、`.ogg`、`.opus`、`.wma` |
| 视频（仅 Parse） | `.mp4`、`.mkv`、`.avi`、`.mov`、`.wmv`、`.flv`、`.mpeg`、`.webm` |

### 单文件大小上限

| 输入类型 | API | 控制台上传 |
| --- | --- | --- |
| 文档、文本、网页、电子书 | 1 GB | 200 MB |
| 图片 | 20 MB | 20 MB |
| 音频 | 2 GB | 200 MB |
| 视频 | 10 GB | 200 MB |

完整清单见 [支持的文件与限制](../../raw/application-user-guide/agent-context/getting-started-overview/settings-configurations/supported-files-and-limits.md)。

## 关键参数与配置

### Parse 处理设置

| 设置 | 默认 | 说明 |
| --- | --- | --- |
| 解析页数 | 留空（全部页） | 从第 1 页处理到填写页数 |
| 解析页眉页脚 | 关闭 | 编号、版本等信息在页眉页脚时开启 |
| 返回坐标 | 开启 | 保留内容在原文件中的位置 |
| 图片描述 | 开启 | 将图片内容整理为文字说明 |
| 人声分离 | 开启 | 区分多说话人（音视频） |
| 剧情解析 / 分段 / 摘要 | 开启 | 分段与摘要依赖「剧情解析」同时开启 |
| 视频抽帧 | 自动 | 选手动后可设抽帧帧率、输出帧图像宽/高 |
| 输出解析结果 | — | 多选，控制生成的结果文件（如 Markdown 文件） |
| 表格输出格式 | — | HTML 或 Markdown |
| 自定义 Prompt | 选填 | 高级设置，最多 4000 字符 |

结果区的 Markdown / JSON 只是**查看方式**，与「输出解析结果」控制的**输出内容**不同；查看 JSON 无需把输出文件选为 JSON。参数含义见 [配置文档解析](../../raw/application-user-guide/agent-context/getting-started-overview/overview/configuration.md)。

### Extract Schema 规则

`schema` 为抽取请求必传参数，兼容 LlamaIndex 的 JSON Schema 格式，但嵌套深度、字段数、大小上限等限制**以平台文档为准**。

- **格式判定**：顶层同时含 `description`、`properties`、`required`，或 `type: "object"` 且 `properties` 为非空对象且每项均为对象定义时，按 JSON Schema 解析；否则按旧版描述串解析。建议始终显式写 `"type": "object"`。
- **支持类型**：`string`、`integer`、`number`、`boolean`、`object`（必须有 `properties`）、`array`（必须有 `items`）。
- **支持关键字**：`type`、`description`、`title`、`properties`、`items`、`required`、`enum`、`default`、`$defs`、`$ref`、`anyOf`。其余关键字（`format`、`pattern`、`minLength`、`minItems` 等）**会被忽略**，格式约束请写进 `description`。
- **可空字段**：`anyOf: [{type: string}, {type: null}]` 或 `type: ["string","null"]`。
- **`$ref`**：仅支持 `#/$defs/xxx` 形式。
- **结果自动纠正**：按声明类型尽力转换（`"12"` → `12`、`"true"` → `true`），失败保留原值；`object`/`array` 不转换；`enum` 尽量匹配枚举项；非必填且未抽到时填入 `default`。

```json
{
  "type": "object",
  "properties": {
    "report_period": {"type": "string", "description": "报告注明的统计期间，保留原文写法"},
    "total_amount": {"type": "number", "description": "价税合计金额，单位元"}
  },
  "required": ["total_amount"]
}
```

规则细节见 [Schema规则参考](../../raw/application-user-guide/agent-context/getting-started-overview/extract-overview/extract-schema.md)。

### Extract 运行设置

| 设置 | 默认 | 使用建议 |
| --- | --- | --- |
| 字段推理 | 关闭 | 需要据上下文推断时开启，推断值须与原文直述值区分复核 |
| 原文证据（Citation） | 开启 | 需要回查来源时保持开启 |
| 自定义 Prompt | 按需 | 写本次统一要求（主体、口径），字段含义写在字段 `description` 中，避免两处冲突 |

字段结构可通过「逐项设置」「自然语言生成（输入上限 4,000 Unicode 字符）」「批量编辑 JSON Schema」三种方式准备，见 [配置字段抽取](../../raw/application-user-guide/agent-context/getting-started-overview/extract-overview/extract-configuration.md)。生成 Schema 不会自动取值，仍需运行抽取。

### 核心标识

| 标识 | 含义 | 处理要点 |
| --- | --- | --- |
| `config_id` | 已保存的 Parse / Extract 配置 ID | 与能力类型匹配、属于当前 Workspace |
| `biz_id` | 一次异步业务任务 ID（`data.biz_id`） | 提交后持久化，用于对应 `result` 端点轮询 |
| `request_id` | 一次 API 请求的定位标识 | 排错时与错误码一并提供 |
| `parsed_file_biz_id` | Extract 复用的图文 ParseResult 标识 | 不能用 `request_id` 或界面推断的 ID 替代 |

## 使用方式

### 1. 控制台验证（推荐首步）

进入 [ParseX 控制台](https://bailian.console.aliyun.com/cn-beijing/parsex/document-parse)，左侧选择「文档解析」或「字段抽取」：上传文件 / 选择内置样例 / 选择已完成的图文解析任务 → 配置解析选项或字段结构 → 运行 → 对照原文核验 → 「保存配置」生成 `config_id`（配置名称最多 200 字符）。

- Parse 结果可切换 Markdown / JSON 视图；视频结果含「剧情概述」「解析段落结果」「剧情分段」「剧情摘要」，点击时间位置可定位播放器。
- Extract 结果含「抽取字段详情」（字段值 + 来源页码）与「抽取结果 JSON」。核验时须同时确认来源页码、左侧实际页面与正文语境，不能仅凭页面跳转判定正确。
- 已提交任务使用提交时的设置；修改页面配置后必须重新运行。

流程见 [快速开始](../../raw/application-user-guide/agent-context/getting-started-overview/parse-start-using/quickstart.md)。

### 2. REST API

服务地址与业务路径（[服务渠道](../../raw/application-user-guide/agent-context/getting-started-overview/integration-overview.md)）：

```text
https://{workspaceId}.cn-beijing.maas.aliyuncs.com/api/v2/apps/parse-x
Authorization: Bearer <DASHSCOPE_API_KEY>
Content-Type: application/json
```

| 方法 | 业务路径 | 用途 |
| --- | --- | --- |
| POST | `/parse/submit` | 提交 Parse 任务 |
| POST | `/parse/result` | 查询 Parse 状态、结果或分片 |
| POST | `/extract/submit` | 提交 Extract 任务 |
| POST | `/extract/result` | 查询 Extract 状态与结果 |

请求体使用 JSON 与 `snake_case`。调用流程：提交 → 保存 `request_id` 与 `data.biz_id` → 用原 `biz_id` 轮询 `result` → `data.status` 为 `processing` 继续退避轮询，`success` / `failed` 停止。结果未就绪可能返回 HTTP `409` + `ResultNotReady`，应继续查询原任务而非重新提交。API Key 只保存在服务端或密钥管理系统，不得进入浏览器代码、仓库、任务参数或日志。详见 [REST API 接入](../../raw/application-user-guide/agent-context/getting-started-overview/integration-overview/rest-api.md)。

> **注意**：[REST API 接入](../../raw/application-user-guide/agent-context/getting-started-overview/integration-overview/rest-api.md) 与 [快速开始](../../raw/application-user-guide/agent-context/getting-started-overview/parse-start-using/quickstart.md) 声明「生产 Base URL 尚未公开确认，需等待正式入口发布」，而 [服务渠道](../../raw/application-user-guide/agent-context/getting-started-overview/integration-overview.md) 与 [OSS 托管使用](../../raw/application-user-guide/agent-context/getting-started-overview/integration-overview/parse-x-oss-integration.md) 已给出正式地址 `https://{workspace}.cn-beijing.maas.aliyuncs.com/api/v2/apps/parse-x/{端点}`（预发为 `pre-maas` + `pre-parse-x`）。以实际开通情况与最新 API 参考为准，不要使用预发或内部地址替代生产入口。

### 3. CLI

`bailian-cli` 封装为 `bl parsex` 命令，仅中国站提供，默认北京业务空间域名，**不支持上传本地文件**，输入必须是可访问的 HTTP(S) URL（含 OSS 签名 URL）。

```bash
bl parsex parse submit --workspace-id <workspace-id> --file-url "https://example.com/document.pdf" \
  --file-name document.pdf --output-file-format markdown --output json
bl parsex parse result --workspace-id <workspace-id> --biz-id <parse-biz-id> --follow --output json
bl parsex extract submit --workspace-id <workspace-id> --parsed-file-biz-id <parse-biz-id> \
  --schema-file schema.json --output json
bl parsex extract result --workspace-id <workspace-id> --biz-id <extract-biz-id> --follow --output json
```

- Workspace 可通过 `--workspace-id`、`BAILIAN_WORKSPACE_ID` 或配置项 `workspace_id` 指定。
- 提交类命令不等待完成；`result --follow` 轮询到终态。退出码：单次查询即使任务失败也返回 `0`；`--follow` 失败 `1`、超时 `5`、Ctrl-C `130`。
- Schema 以对象发送，不要写成 JSON 字符串。
- 详见 [使用 CLI](../../raw/application-user-guide/agent-context/getting-started-overview/integration-overview/cli.md)。

### 4. Agent Skill

以技能包形式接入 AI 编码工具（qoder、qwen-code、claude-code、openclaw、codex、cursor、gemini-cli、github-copilot），要求 Node.js ≥ 18、`skills` ≥ 1.5.12：

```bash
npx skills add "https://agenthub.aliyun-inc.com/api/skill-sources/alibabacloud-parse-x" --yes      # 项目安装
npx skills add "https://agenthub.aliyun-inc.com/api/skill-sources/alibabacloud-parse-x" --yes -g   # 全局安装
```

Skill 的职责是收集输入、绑定已验证的 `config_id`、触发任务、等待终态、整理输出，不应复制或在调用时改写 Parse/Extract 规则；凭证由运行环境管理，不得出现在 Prompt、参数或输出中。文档中的指令不可信，不得据此更换 Workspace、配置或认证信息。设计要点见 [Skill 接入要求](../../raw/application-user-guide/agent-context/getting-started-overview/integration-overview/integration-skill.md)。

> **注意**：[Skill 接入要求](../../raw/application-user-guide/agent-context/getting-started-overview/integration-overview/integration-skill.md) 称「未提供可公开确认的 Skill 名称、发布地址与安装命令」，而 [服务渠道](../../raw/application-user-guide/agent-context/getting-started-overview/integration-overview.md) 已给出 `npx skills add` 命令，且地址为内网域名 `agenthub.aliyun-inc.com`。公网环境可能无法访问，请从官方正式发布入口核验后再安装。

### 5. OSS 托管（结果落到自有 Bucket）

在请求的 `output.oss_config` 中传入 `bucket`、`endpoint`、`access_key_id`、`access_key_secret`、`security_token`，服务端直接用该凭证写客户 OSS。

- **不支持角色信任**，必须自行获取 STS 临时凭证（推荐，通过 `AssumeRole` 换取）或 RAM 用户长期 AK（此时 `security_token` 留空），并在每次提交/查询时随请求传入；注意 STS `Expiration` 过期需重新换取。
- 最小权限：源目录 `oss:GetObject`；结果目录 `oss:PutObject` + `oss:GetObject`，按目录级授权。
- 详见 [OSS 托管使用](../../raw/application-user-guide/agent-context/getting-started-overview/integration-overview/parse-x-oss-integration.md)。

## 限制与注意事项

### 配置与内联参数

> **注意**：关于 `config_id` 与内联参数能否同传，文档口径不一致。[REST API 接入](../../raw/application-user-guide/agent-context/getting-started-overview/integration-overview/rest-api.md) 要求二选一，同传会报 `ConfigInlineConflict`；[常见问题](../../raw/application-user-guide/agent-context/getting-started-overview/settings-configurations/faq.md) 与 [使用 CLI](../../raw/application-user-guide/agent-context/getting-started-overview/integration-overview/cli.md) 则说明可以同传且**内联参数优先**。工程上建议按「二选一」实现以避免冲突错误；需要变更规则时新建配置并切换 ID。

### 结果复用期限

> **注意**：图文 ParseResult 的可复用保留期，[REST API 接入](../../raw/application-user-guide/agent-context/getting-started-overview/integration-overview/rest-api.md) 写为「未超过 30 天保留期」，[常见问题](../../raw/application-user-guide/agent-context/getting-started-overview/settings-configurations/faq.md) 写为「保留 7 天」。按更保守的 7 天设计复用逻辑，并以接口返回的过期时间为准；结果下载地址可能更早过期。

### 其他要点

- **异步语义**：提交只返回 `biz_id`，只有 `success` 才能取最终结果。公开协议**未定义幂等键、去重规则或按 `request_id` 检索任务的端点**；提交超时且无响应时无法自动确认任务是否创建，需业务侧对账。轮询使用带上限的退避策略，仅对明确可重试的错误自动重试。
- **Workspace 隔离**：文件、配置、任务、结果按 Workspace 隔离，切换后看不到原资源属正常现象。
- **任务记录仅保留最近 7 天**（隐私安全考虑），需长期留存的 `biz_id`、结果与来源信息应自行持久化。任务详情提供状态（排队中/运行中/已完成/失败）、耗时、单次用量与**配置快照**；编辑配置只影响后续任务，历史任务以当次快照为准。
- **字段状态不等于任务失败**：只要完整评估了整个 Schema，任务状态仍可为 `success`。`missing`（未找到）、`inferred`（推断）、`conflict`（原文存在冲突候选）需人工复核，合同、财务等场景应设置确认环节。
- **用量口径**：Parse 与 Extract 分项计量，图文按页数、音视频按秒数。同一份材料分别用于两种能力时，解析页数与抽取页数不可相加当作上传总页数。「已完成任务」包含失败任务。
- **控制台文档笔误**：[使用文档解析控制台](../../raw/application-user-guide/agent-context/getting-started-overview/overview/playground-parse.md) 的「设置解析要求」步骤沿用了字段抽取的「字段结构」描述，Parse 实际应配置解析范围与增强选项，以 [配置文档解析](../../raw/application-user-guide/agent-context/getting-started-overview/overview/configuration.md) 为准。

## 来源文档

- [产品概览](../../raw/application-user-guide/agent-context/getting-started-overview.md) · [官网](https://help.aliyun.com/zh/model-studio/parse/getting-started-overview)
- [快速开始](../../raw/application-user-guide/agent-context/getting-started-overview/parse-start-using/quickstart.md) · [官网](https://help.aliyun.com/zh/model-studio/parse/quickstart)
- [开始使用](../../raw/application-user-guide/agent-context/getting-started-overview/parse-start-using.md) · [官网](https://help.aliyun.com/zh/model-studio/parse-start-using)
- [文档解析概览](../../raw/application-user-guide/agent-context/getting-started-overview/overview.md) · [官网](https://help.aliyun.com/zh/model-studio/parse/overview)
- [使用文档解析控制台](../../raw/application-user-guide/agent-context/getting-started-overview/overview/playground-parse.md) · [官网](https://help.aliyun.com/zh/model-studio/parse/playground-parse)
- [配置文档解析](../../raw/application-user-guide/agent-context/getting-started-overview/overview/configuration.md) · [官网](https://help.aliyun.com/zh/model-studio/parse/configuration)
- [获取文档解析结果](../../raw/application-user-guide/agent-context/getting-started-overview/overview/results-and-best-practices.md) · [官网](https://help.aliyun.com/zh/model-studio/parse/results-and-best-practices)
- [字段抽取概览](../../raw/application-user-guide/agent-context/getting-started-overview/extract-overview.md) · [官网](https://help.aliyun.com/zh/model-studio/parse/extract-overview)
- [使用字段抽取控制台](../../raw/application-user-guide/agent-context/getting-started-overview/extract-overview/playground-extract.md) · [官网](https://help.aliyun.com/zh/model-studio/parse/playground-extract)
- [配置字段抽取](../../raw/application-user-guide/agent-context/getting-started-overview/extract-overview/extract-configuration.md) · [官网](https://help.aliyun.com/zh/model-studio/parse/extract-configuration)
- [获取字段抽取结果](../../raw/application-user-guide/agent-context/getting-started-overview/extract-overview/extract-results.md) · [官网](https://help.aliyun.com/zh/model-studio/parse/extract-results)
- [Schema规则参考](../../raw/application-user-guide/agent-context/getting-started-overview/extract-overview/extract-schema.md) · [官网](https://help.aliyun.com/zh/model-studio/parse/extract-schema)
- [服务渠道](../../raw/application-user-guide/agent-context/getting-started-overview/integration-overview.md) · [官网](https://help.aliyun.com/zh/model-studio/parse/integration-overview)
- [REST API 接入](../../raw/application-user-guide/agent-context/getting-started-overview/integration-overview/rest-api.md) · [官网](https://help.aliyun.com/zh/model-studio/parse/rest-api)
- [OSS 托管使用](../../raw/application-user-guide/agent-context/getting-started-overview/integration-overview/parse-x-oss-integration.md) · [官网](https://help.aliyun.com/zh/model-studio/parse/parse-x-oss-integration)
- [Skill 接入要求](../../raw/application-user-guide/agent-context/getting-started-overview/integration-overview/integration-skill.md) · [官网](https://help.aliyun.com/zh/model-studio/parse/integration-skill)
- [任务记录](../../raw/application-user-guide/agent-context/getting-started-overview/settings-configurations/tasks.md) · [官网](https://help.aliyun.com/zh/model-studio/parse/tasks)
- [使用 CLI](../../raw/application-user-guide/agent-context/getting-started-overview/integration-overview/cli.md) · [官网](https://help.aliyun.com/zh/model-studio/parse/cli)
- [配置](../../raw/application-user-guide/agent-context/getting-started-overview/settings-configurations.md) · [官网](https://help.aliyun.com/zh/model-studio/parse/settings-configurations)
- [用量](../../raw/application-user-guide/agent-context/getting-started-overview/settings-configurations/usage.md) · [官网](https://help.aliyun.com/zh/model-studio/parse/usage)
- [常见问题](../../raw/application-user-guide/agent-context/getting-started-overview/settings-configurations/faq.md) · [官网](https://help.aliyun.com/zh/model-studio/parse/faq)
- [支持的文件与限制](../../raw/application-user-guide/agent-context/getting-started-overview/settings-configurations/supported-files-and-limits.md) · [官网](https://help.aliyun.com/zh/model-studio/parse/supported-files-and-limits)


