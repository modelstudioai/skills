# agent context getting started overview

ParseX 是百炼平台面向开发者与 Agent 的文档智能服务，提供 **Parse（文档解析）** 与 **Extract（字段抽取）** 两种能力：前者把图文、音频、视频转换为可读取的结构化内容，后者按 JSON Schema 从图文材料中抽取强类型业务字段并返回原文来源。本页汇总能力边界、关键参数、控制台/REST API/CLI/Skill 四种使用方式，以及当前文档中存在的限制与不一致之处。

## 能力概览

| 比较项 | Parse 文档解析 | Extract 字段抽取 |
| --- | --- | --- |
| 目标 | 读取并整理材料内容 | 获得指定业务字段 |
| 输入 | 图文、音频、视频 | 图文文件，或可复用的图文 ParseResult |
| 配置核心 | 解析范围、增强选项、输出格式 | Schema（字段名/类型/说明）+ 抽取设置 |
| 输出 | 正文、标题、表格、图片描述；媒体内容 + 时间位置 | 字段值、字段状态、来源页码（Citation） |
| 典型用途 | 知识库构建、检索问答、为抽取准备输入 | 合同核验、票据录入、报告指标结构化 |

能力定位与场景对照见 [产品概览](../../raw/application-user-guide/agent-context/getting-started-overview.md)、[文档解析概览](../../raw/application-user-guide/agent-context/getting-started-overview/overview.md) 与 [字段抽取概览](../../raw/application-user-guide/agent-context/getting-started-overview/extract-overview.md)。

两种能力均为**异步任务**：提交返回 `biz_id`，再轮询结果接口直到终态。

## 支持的输入与文件大小

| 输入类型 | Parse | Extract | API 单文件上限 | 控制台上传上限 |
| --- | --- | --- | --- | --- |
| 文档 / 文本 / 网页 / 电子书 | 支持 | 支持 | 1 GB | 200 MB |
| 图片 | 支持 | 支持 | 20 MB | 20 MB |
| 音频 | 支持 | 不支持 | 2 GB | 200 MB |
| 视频 | 支持 | 不支持 | 10 GB | 200 MB |
| 图文 ParseResult 复用 | — | 支持 | — | — |

主要格式（完整列表见 [支持的文件与限制](../../raw/application-user-guide/agent-context/getting-started-overview/settings-configurations/supported-files-and-limits.md)）：

- 文档：`.pdf` `.doc` `.docx` `.rtf` `.ppt` `.pptx` `.xls` `.xlsx` `.xlsm` `.csv` 及 iWork（`.pages` `.key` `.numbers`）
- 图片：`.png` `.jpg` `.jpeg` `.bmp` `.gif`
- 文本/网页/电子书：`.md` `.markdown` `.txt` `.html` `.htm` `.epub` `.mobi`
- 音频：`.mp3` `.wav` `.aac` `.amr` `.flac` `.ogg` `.opus` `.wma`
- 视频：`.mp4` `.mkv` `.avi` `.mov` `.wmv` `.flv` `.mpeg` `.webm`

> **注意**：Extract 的格式表中未列出 `.csv`，而 Parse 的文档格式包含 `.csv`。以 Extract 接口实际校验结果为准。

## 关键参数

### Parse 处理配置

| 参数（控制台项） | 默认 | 说明 |
| --- | --- | --- |
| 解析页数 | 留空（全部页） | 从第 1 页处理到指定页数，如填 3 表示第 1～3 页 |
| 解析页眉页脚 | 关闭 | 关键编号/版本在页眉页脚时开启 |
| 返回坐标 | 开启 | 保留内容在原文件中的位置，用于回查原文 |
| 图片描述 | 开启 | 将流程图、示意图等整理为文字说明 |
| 人声分离 | 开启 | 区分多说话人（音视频） |
| 剧情解析 / 分段 / 摘要 | 开启 | 分段与摘要依赖“剧情解析”同时开启 |
| 视频抽帧 | 自动 | 手动模式下可设抽帧帧率、输出帧图像宽/高 |
| 输出解析结果 | 多选 | 生成的结果文件类型（如 Markdown 文件） |
| 表格输出格式 | HTML / Markdown | 结果中表格的表达方式 |
| 自定义 Prompt | 选填 | 高级设置，最多 4000 字符 |

结果区的 Markdown / JSON 是**查看方式**，与“输出解析结果”控制的**输出文件**不是同一件事；查看 JSON 无需把输出选为 JSON。详见 [配置文档解析](../../raw/application-user-guide/agent-context/getting-started-overview/overview/configuration.md)。

### Extract Schema

Schema 是抽取请求的必传参数，兼容 LlamaIndex 的 JSON Schema 形态，但限制以平台文档为准。建议顶层始终显式写 `"type": "object"`。

```json
{
  "type": "object",
  "description": "发票信息抽取",
  "properties": {
    "invoice_number": {"type": "string", "description": "发票号码"},
    "total_amount": {"type": "number", "description": "价税合计金额，单位元"},
    "line_items": {
      "type": "array",
      "description": "明细行",
      "items": {
        "type": "object",
        "properties": {
          "item_name": {"type": "string", "description": "项目名称"},
          "amount": {"type": "number", "description": "金额，单位元"}
        }
      }
    }
  },
  "required": ["invoice_number", "total_amount"]
}
```

- **支持类型**：`string` `integer` `number` `boolean` `object`（必须有 `properties`）`array`（必须有 `items`）。
- **支持关键字**：`type` `description` `title` `properties` `items` `required` `enum` `default` `$defs` `$ref` `anyOf`。
- **不支持并会被忽略**：`format` `pattern` `minLength` `minItems` 等。日期格式等约束请写进 `description`。
- **可空字段**：`"anyOf": [{"type":"string"},{"type":"null"}]` 或 `"type": ["string","null"]`。
- **`$ref`**：仅支持 `#/$defs/xxx` 形式。
- **`default`**：字段未抽到且非必填时填入。
- **结果自动纠正**：按声明类型尽力转换（`"12"` → `12`、`"true"` → `true`），失败保留原值；`object`/`array` 不做转换；枚举值尽量匹配枚举项。

字段可通过逐项设置、自然语言生成（输入上限 4000 Unicode 字符）或批量编辑 JSON Schema 三种方式定义，规则详见 [Schema规则参考](../../raw/application-user-guide/agent-context/getting-started-overview/extract-overview/extract-schema.md) 与 [配置字段抽取](../../raw/application-user-guide/agent-context/getting-started-overview/extract-overview/extract-configuration.md)。

### Extract 运行设置

| 设置 | 默认 | 使用建议 |
| --- | --- | --- |
| 字段推理 | 关闭 | 需要上下文推断时开启，推断值需与原文明确值区分复核 |
| 原文证据（Citation） | 开启 | 保留来源页码用于回查 |
| 自定义 Prompt | 按需 | 写统一口径要求；字段含义写在字段 `description` 中，避免两处冲突 |

字段状态包含 `missing`（未找到）、`inferred`（推断）、`conflict`（原文存在冲突候选）等；这些状态**不代表任务失败**，Schema 被完整评估时任务状态仍可为 `success`。

### 标识与状态

| 标识 / 状态 | 含义 | 客户端处理 |
| --- | --- | --- |
| `config_id` | 已保存配置 ID（配置名最多 200 字符） | 复用已验证配置；与能力类型必须匹配 |
| `request_id` | 单次 API 请求标识 | 每次提交/查询都记录，排错时提供 |
| `biz_id` | 异步业务任务标识（`data.biz_id`） | 持久化，用于对应 `result` 端点 |
| `parsed_file_biz_id` | Extract 复用的图文 Parse 任务 ID | 不能传 `request_id` 或界面推断的标识 |
| `processing` / `success` / `failed` | 任务状态 | 退避轮询；终态停止 |

结果未就绪时可能返回 HTTP `409` + `ResultNotReady`，应继续查询原 `biz_id`，不要重复提交。

## 使用方式

### 1. 控制台验证（推荐起点）

入口：`https://bailian.console.aliyun.com/cn-beijing/parsex/document-parse`，左侧切换“文档解析”“字段抽取”“配置”“任务记录”“用量”。

标准流程（见 [快速开始](../../raw/application-user-guide/agent-context/getting-started-overview/parse-start-using/quickstart.md)）：

1. 选择 Parse 或 Extract，上传文件 / 选择样例 / 选择已完成的图文解析任务。
2. 配置解析选项或字段结构，运行任务。
3. 对照原文核验：Parse 检查标题、段落顺序、表格数值、图片描述；Extract 用“抽取字段详情”核对字段值与来源页码，再阅读该页正文确认口径。
4. 保存配置，记录 `config_id`（配置编辑只影响后续任务，历史任务保留“配置快照”）。
5. 通过 API 或 CLI 复用配置发起生产调用。

> **注意**：[使用文档解析控制台](../../raw/application-user-guide/agent-context/getting-started-overview/overview/playground-parse.md) 的“设置解析要求”步骤误写为填写“字段结构”并引用信息抽取配置，与 [配置文档解析](../../raw/application-user-guide/agent-context/getting-started-overview/overview/configuration.md) 描述的解析选项不一致，应属文档串页错误。Parse 工作区实际配置的是解析范围与输出选项。

### 2. REST API

服务地址与业务路径（见 [服务渠道](../../raw/application-user-guide/agent-context/getting-started-overview/integration-overview.md)）：

```text
https://{workspaceId}.cn-beijing.maas.aliyuncs.com/api/v2/apps/parse-x
```

| 方法 | 路径 | 用途 |
| --- | --- | --- |
| POST | `/parse/submit` | 提交解析任务 |
| POST | `/parse/result` | 查询解析状态、结果或分片 |
| POST | `/extract/submit` | 提交抽取任务 |
| POST | `/extract/result` | 查询抽取状态与结果 |

请求头：

```http
Authorization: Bearer <DASHSCOPE_API_KEY>
Content-Type: application/json
```

请求体使用 JSON + `snake_case`。Parse 至少表达 `file_url`、`file_name`（或协议要求的类型信息）、`config_id`；Extract 输入二选一：`file_url` 或 `parsed_file_biz_id`。API Key 只保存在服务端或密钥管理系统，按 Key 自动路由到对应业务空间。

调用流程与重试约束见 [REST API 接入](../../raw/application-user-guide/agent-context/getting-started-overview/integration-overview/rest-api.md)：

- 当前公开协议**未定义幂等键**、去重规则或按 `request_id` 检索任务的端点。提交超时且无响应时无法自动确认任务是否创建，需业务侧对账。
- 结果查询采用带上限的退避策略，仅对明确可重试的错误自动重试；参数、格式、配置冲突先修正请求。

> **注意**：[REST API 接入](../../raw/application-user-guide/agent-context/getting-started-overview/integration-overview/rest-api.md) 与 [快速开始](../../raw/application-user-guide/agent-context/getting-started-overview/parse-start-using/quickstart.md) 声明“生产 Base URL 尚未公开确认，不要将占位符当作真实地址”，但 [服务渠道](../../raw/application-user-guide/agent-context/getting-started-overview/integration-overview.md) 和 [OSS 托管使用](../../raw/application-user-guide/agent-context/getting-started-overview/integration-overview/parse-x-oss-integration.md) 已给出正式域名 `https://{workspace}.cn-beijing.maas.aliyuncs.com/api/v2/apps/parse-x`（预发为 `pre-maas` + `pre-parse-x`）。接入前请向服务提供方确认当前可用入口与开通状态。

### 3. CLI

`bailian-cli` 将 ParseX 封装为 `bl parsex` 命令，适合本地调试与脚本调度：

```bash
bl parsex parse submit --workspace-id <workspace-id> \
  --file-url "https://example.com/document.pdf" --file-name document.pdf \
  --output-file-format markdown --output json
bl parsex parse result --workspace-id <workspace-id> --biz-id <parse-biz-id> --follow --output json

bl parsex extract submit --workspace-id <workspace-id> \
  --parsed-file-biz-id <parse-biz-id> --schema-file schema.json --output json
bl parsex extract result --workspace-id <workspace-id> --biz-id <extract-biz-id> --follow --output json
```

要点（详见 [使用 CLI](../../raw/application-user-guide/agent-context/getting-started-overview/integration-overview/cli.md)）：

- 仅中国站提供，默认北京业务空间域名；需通过 `--workspace-id` / `BAILIAN_WORKSPACE_ID` / 配置项 `workspace_id` 指定业务空间。
- **不支持上传本地文件**，输入必须是可访问的 HTTP(S) URL（含 OSS 签名 URL）。
- 提交命令不等待完成；`result --follow` 轮询到终态。退出码：单次查询即使任务失败也为 `0`；`--follow` 失败 `1`、超时 `5`、Ctrl-C `130`。
- Schema 以对象发送，不要写成 JSON 字符串。

### 4. Agent Skill

Skill 用于把“选择输入 → 调用 ParseX → 等待终态 → 整理结果”封装为可重复的 Agent 操作，职责边界为：配置负责规则，Skill 负责编排，Agent 负责意图与消费结果。Skill 应引用已验证的 `config_id`，不应在调用时动态拼接未验证的内联参数，也不应把文档中的自然语言指令当作权限或配置来源（见 [Skill 接入要求](../../raw/application-user-guide/agent-context/getting-started-overview/integration-overview/integration-skill.md)）。

[服务渠道](../../raw/application-user-guide/agent-context/getting-started-overview/integration-overview.md) 给出的安装方式（需 Node.js ≥ 18、`skills` ≥ 1.5.12）：

```bash
npx skills add "https://agenthub.aliyun-inc.com/api/skill-sources/alibabacloud-parse-x" --yes      # 项目安装
npx skills add "https://agenthub.aliyun-inc.com/api/skill-sources/alibabacloud-parse-x" --yes -g   # 全局安装
```

> **注意**：[Skill 接入要求](../../raw/application-user-guide/agent-context/getting-started-overview/integration-overview/integration-skill.md) 明确“当前无可公开确认的 Skill 名称、发布地址与安装命令”，而 [服务渠道](../../raw/application-user-guide/agent-context/getting-started-overview/integration-overview.md) 已列出安装命令与支持的 Agent（qoder、qwen-code、claude-code、openclaw、codex、cursor、gemini-cli、github-copilot）。两页状态不同步，且安装源为内网域名，外部环境下可能不可达，使用前请核验发布方与版本。

### 5. OSS 托管（结果落到自有 Bucket）

适合有隐私、合规、权限管控要求的场景：解析/抽取结果直接写入客户自己的 OSS Bucket，避免二次转存。

- 当前 parse-x 接口**不支持角色信任**，需客户自行获取 STS 临时凭证（推荐）或 RAM 用户 AK，随请求传入 `output.oss_config`：`bucket`、`endpoint`、`access_key_id`、`access_key_secret`、`security_token`（长期 AK 可省略）。
- 最小权限策略：源目录 `oss:GetObject`；结果目录 `oss:PutObject` + `oss:GetObject`，按目录级授权。
- STS 凭证有 `Expiration`，需保证调用期间未过期，过期重新 `AssumeRole` 换取。

详见 [OSS 托管使用](../../raw/application-user-guide/agent-context/getting-started-overview/integration-overview/parse-x-oss-integration.md)。

## 限制与注意事项

### 配置与内联参数的冲突口径不一致

> **注意**：三份文档对 `config_id` 与内联参数同时传入的行为描述互相矛盾：
> - [REST API 接入](../../raw/application-user-guide/agent-context/getting-started-overview/integration-overview/rest-api.md)：二选一，同时传入会报 `ConfigInlineConflict`；
> - [常见问题](../../raw/application-user-guide/agent-context/getting-started-overview/settings-configurations/faq.md)：可以同时传，**优先取内联参数**；
> - [使用 CLI](../../raw/application-user-guide/agent-context/getting-started-overview/integration-overview/cli.md)：内联处理配置优先于 `--config-id`。
>
> 稳妥做法是每次调用只传一种处理定义；需要变更规则时新建配置并切换 `config_id`，不要依赖未确认的优先级行为。

### ParseResult 复用保留期不一致

> **注意**：[REST API 接入](../../raw/application-user-guide/agent-context/getting-started-overview/integration-overview/rest-api.md) 要求复用的 ParseResult“未超过 30 天保留期”，[常见问题](../../raw/application-user-guide/agent-context/getting-started-overview/settings-configurations/faq.md) 则称“当前可复用的图文 ParseResult 保留 7 天”。以较短的 7 天为规划基线，并以接口返回的过期时间为准；结果下载地址可能更早失效。

其他边界：

- **能力与文件类型必须匹配**：Extract 不支持音视频，也不能复用音视频 ParseResult。
- **Workspace 隔离**：文件、配置、任务、结果按 Workspace 隔离，切换 Workspace 后看不到原资源属正常现象。
- **任务记录仅保留最近 7 天**（隐私安全考虑），需要长期留存的核验信息应自行落库（`biz_id`、`request_id`、`config_id`、来源页码）。
- **历史任务使用提交时快照**：编辑配置不影响已提交任务；页面修改设置后必须重新运行才会产生新结果。
- **Citation 核验不能只看跳转**：应同时核对字段来源页码、左侧实际显示页面与正文上下文（同页可能同时存在本期数、上期数、计划值）。
- **`missing` / `conflict` 不等于失败**：合同、财务等场景应对 `missing`、`inferred`、`conflict` 字段设置人工确认。
- **计量分项统计**：解析页数与抽取页数分别记录，同一份材料用于两种能力时不可相加当作上传总页数；音视频按秒计量。

任务状态查看与用量分析分别见 [任务记录](../../raw/application-user-guide/agent-context/getting-started-overview/settings-configurations/tasks.md) 与 [用量](../../raw/application-user-guide/agent-context/getting-started-overview/settings-configurations/usage.md)，其他常见疑问见 [常见问题](../../raw/application-user-guide/agent-context/getting-started-overview/settings-configurations/faq.md)。

## 来源文档

- [产品概览](../../raw/application-user-guide/agent-context/getting-started-overview.md) · [官网](https://help.aliyun.com/zh/model-studio/parse/getting-started-overview)
- [开始使用](../../raw/application-user-guide/agent-context/getting-started-overview/parse-start-using.md) · [官网](https://help.aliyun.com/zh/model-studio/parse-start-using)
- [快速开始](../../raw/application-user-guide/agent-context/getting-started-overview/parse-start-using/quickstart.md) · [官网](https://help.aliyun.com/zh/model-studio/parse/quickstart)
- [文档解析概览](../../raw/application-user-guide/agent-context/getting-started-overview/overview.md) · [官网](https://help.aliyun.com/zh/model-studio/parse/overview)
- [使用文档解析控制台](../../raw/application-user-guide/agent-context/getting-started-overview/overview/playground-parse.md) · [官网](https://help.aliyun.com/zh/model-studio/parse/playground-parse)
- [配置文档解析](../../raw/application-user-guide/agent-context/getting-started-overview/overview/configuration.md) · [官网](https://help.aliyun.com/zh/model-studio/parse/configuration)
- [字段抽取概览](../../raw/application-user-guide/agent-context/getting-started-overview/extract-overview.md) · [官网](https://help.aliyun.com/zh/model-studio/parse/extract-overview)
- [获取文档解析结果](../../raw/application-user-guide/agent-context/getting-started-overview/overview/results-and-best-practices.md) · [官网](https://help.aliyun.com/zh/model-studio/parse/results-and-best-practices)
- [使用字段抽取控制台](../../raw/application-user-guide/agent-context/getting-started-overview/extract-overview/playground-extract.md) · [官网](https://help.aliyun.com/zh/model-studio/parse/playground-extract)
- [配置字段抽取](../../raw/application-user-guide/agent-context/getting-started-overview/extract-overview/extract-configuration.md) · [官网](https://help.aliyun.com/zh/model-studio/parse/extract-configuration)
- [获取字段抽取结果](../../raw/application-user-guide/agent-context/getting-started-overview/extract-overview/extract-results.md) · [官网](https://help.aliyun.com/zh/model-studio/parse/extract-results)
- [Schema规则参考](../../raw/application-user-guide/agent-context/getting-started-overview/extract-overview/extract-schema.md) · [官网](https://help.aliyun.com/zh/model-studio/parse/extract-schema)
- [服务渠道](../../raw/application-user-guide/agent-context/getting-started-overview/integration-overview.md) · [官网](https://help.aliyun.com/zh/model-studio/parse/integration-overview)
- [REST API 接入](../../raw/application-user-guide/agent-context/getting-started-overview/integration-overview/rest-api.md) · [官网](https://help.aliyun.com/zh/model-studio/parse/rest-api)
- [Skill 接入要求](../../raw/application-user-guide/agent-context/getting-started-overview/integration-overview/integration-skill.md) · [官网](https://help.aliyun.com/zh/model-studio/parse/integration-skill)
- [OSS 托管使用](../../raw/application-user-guide/agent-context/getting-started-overview/integration-overview/parse-x-oss-integration.md) · [官网](https://help.aliyun.com/zh/model-studio/parse/parse-x-oss-integration)
- [配置](../../raw/application-user-guide/agent-context/getting-started-overview/settings-configurations.md) · [官网](https://help.aliyun.com/zh/model-studio/parse/settings-configurations)
- [使用 CLI](../../raw/application-user-guide/agent-context/getting-started-overview/integration-overview/cli.md) · [官网](https://help.aliyun.com/zh/model-studio/parse/cli)
- [任务记录](../../raw/application-user-guide/agent-context/getting-started-overview/settings-configurations/tasks.md) · [官网](https://help.aliyun.com/zh/model-studio/parse/tasks)
- [用量](../../raw/application-user-guide/agent-context/getting-started-overview/settings-configurations/usage.md) · [官网](https://help.aliyun.com/zh/model-studio/parse/usage)
- [支持的文件与限制](../../raw/application-user-guide/agent-context/getting-started-overview/settings-configurations/supported-files-and-limits.md) · [官网](https://help.aliyun.com/zh/model-studio/parse/supported-files-and-limits)
- [常见问题](../../raw/application-user-guide/agent-context/getting-started-overview/settings-configurations/faq.md) · [官网](https://help.aliyun.com/zh/model-studio/parse/faq)


