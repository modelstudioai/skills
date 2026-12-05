# agent context getting started overview

ParseX 是百炼平台面向开发者和 Agent 的文档智能服务，提供 **Parse（文档解析）** 与 **Extract（字段抽取）** 两种核心能力：前者把图文、音频、视频转换为可读取的结构化内容，后者按 JSON Schema 从图文材料中提取强类型业务字段并返回原文引用。本文汇总能力边界、关键参数、接入方式与已知限制，帮助你在控制台验证配置后快速完成 API/CLI 集成。

## 一、能力范围与支持的文件

| 输入类型 | Parse | Extract |
| --- | --- | --- |
| 文档 / 图片 / 扫描件 / 表格 / 文本 | ✅ | ✅ |
| 音频 | ✅ | ❌ |
| 视频 | ✅ | ❌ |
| 已完成的图文 ParseResult | — | ✅（可复用，免二次解析） |

选择依据：**Agent 需要阅读材料、理解上下文 → Parse；应用已明确要取哪些数据 → Extract**。详见 [产品概览](../../raw/application-user-guide/agent-context/getting-started-overview.md)。

**格式支持**（摘自 [支持的文件与限制](../../raw/application-user-guide/agent-context/getting-started-overview/settings-configurations/supported-files-and-limits.md)）：

- 文档：`.pdf` `.doc/.docx` `.rtf` `.ppt/.pptx` `.xls/.xlsx/.xlsm` `.csv` 及 iWork（Pages/Keynote/Numbers）
- 图片：`.png` `.jpg/.jpeg` `.bmp` `.gif`
- 文本 / 网页 / 电子书：`.md` `.markdown` `.txt` `.html/.htm` `.epub` `.mobi`
- 音频：`.mp3` `.wav` `.aac` `.amr` `.flac` `.ogg` `.opus` `.wma`
- 视频：`.mp4` `.mkv` `.avi` `.mov` `.wmv` `.flv` `.mpeg` `.webm`

**单文件大小上限**：

| 输入类型 | API | 控制台上传 |
| --- | --- | --- |
| 文档 / 文本 / 网页 / 电子书 | 1 GB | 200 MB |
| 图片 | 20 MB | 20 MB |
| 音频 | 2 GB | 200 MB |
| 视频 | 10 GB | 200 MB |

> **注意**：[快速开始](../../raw/application-user-guide/agent-context/getting-started-overview/parse-start-using/quickstart.md) 中"单个文档最大 200MB"仅指控制台体验页，不要当作 API 上限使用。

## 二、关键参数

### Parse 处理配置

参见 [配置文档解析](../../raw/application-user-guide/agent-context/getting-started-overview/overview/configuration.md)。

| 参数 | 默认 | 说明 |
| --- | --- | --- |
| 解析页数 | 空（全部） | 填 `3` 表示只处理第 1～3 页 |
| 解析页眉页脚 | 关闭 | 编号/版本在页眉页脚时开启 |
| 返回坐标 | 开启 | 保留内容在原文件中的位置 |
| 图片描述 | 开启 | 将图意转为文字说明 |
| 人声分离 / 剧情解析 / 分段 / 摘要 | 开启 | 音视频专用；分段与摘要依赖剧情解析 |
| 视频抽帧 | 自动 | 手动模式可设帧率、输出帧宽/高 |
| 输出解析结果 | 多选 | 控制生成的结果文件（如 Markdown 文件） |
| 表格输出格式 | HTML / Markdown | 控制表格表达方式 |
| 自定义 Prompt | 选填 | 最多 4000 字符 |

结果区的 Markdown / JSON 是**查看方式**，与"输出文件"设置无关；查看 JSON 不需要把输出选成 JSON。

### Extract Schema

Schema 为必传参数，兼容 LlamaIndex JSON Schema 形态但限制不同，以 [Schema规则参考](../../raw/application-user-guide/agent-context/getting-started-overview/extract-overview/extract-schema.md) 为准。

- 支持类型：`string` `integer` `number` `boolean` `object`（须有 `properties`）`array`（须有 `items`）
- 支持关键字：`type` `description` `title` `properties` `items` `required` `enum` `default` `$defs` `$ref` `anyOf`
- **不支持** `format` `pattern` `minLength` `minItems` 等，会被静默忽略——日期格式等约束请写进 `description`
- `$ref` 仅支持 `#/$defs/xxx` 形式
- 建议顶层显式写 `"type": "object"`，避免被按旧版描述串格式解析
- 结果会按声明类型自动纠正（`"12"` → `12`），转换失败保留原值；`object`/`array` 不做转换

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

抽取侧运行设置：**字段推理**（默认关闭，推断值需复核）、**原文证据 Citation**（默认开启）、**自定义 Prompt**（统一口径要求）。自然语言生成字段入口最多 4,000 个 Unicode 字符。

### 标识符语义

| 标识 | 用途 |
| --- | --- |
| `config_id` | 已保存的可复用配置 ID |
| `biz_id` | 异步业务任务 ID，用于结果轮询 |
| `request_id` | 单次 API 请求定位，排错时与错误码一起提供 |
| `parsed_file_biz_id` | Extract 复用图文解析结果时使用，不能传 `request_id` |

## 三、使用方式

### 标准工作流

1. 选择 Parse 或 Extract；
2. 在控制台用真实样本运行并逐项核对（Parse 查完整性与结构，Extract 查字段值与来源页码）；
3. 保存配置得到 `config_id`；
4. 通过 REST API 或 CLI 提交任务并轮询结果。

### REST API

服务地址与鉴权见 [服务渠道](../../raw/application-user-guide/agent-context/getting-started-overview/integration-overview.md)：

```text
https://{workspaceId}.cn-beijing.maas.aliyuncs.com/api/v2/apps/parse-x
Authorization: Bearer <DASHSCOPE_API_KEY>
Content-Type: application/json
```

| 方法 | 路径 | 用途 |
| --- | --- | --- |
| POST | `/parse/submit` | 提交解析任务 |
| POST | `/parse/result` | 查询状态、结果或分片 |
| POST | `/extract/submit` | 提交抽取任务 |
| POST | `/extract/result` | 查询抽取状态与结果 |

请求体统一 JSON + `snake_case`。提交后持久化 `biz_id`，`status` 为 `processing` 时带上限退避轮询，`success`/`failed` 停止；结果未就绪可能返回 HTTP `409` + `ResultNotReady`，应继续查询原 `biz_id` 而非重新提交。

> **注意**：关于生产 Base URL，[REST API 接入](../../raw/application-user-guide/agent-context/getting-started-overview/integration-overview/rest-api.md) 与快速开始均声明"生产 Base URL 尚未公开确认，不要把 `{BASE_URL}` 当真实地址"，而服务渠道和 [OSS 托管使用](../../raw/application-user-guide/agent-context/getting-started-overview/integration-overview/parse-x-oss-integration.md) 已给出正式域名 `https://{workspace}.cn-beijing.maas.aliyuncs.com/api/v2/apps/parse-x`。两处口径不一致，接入前请以最新 API 参考和服务方确认为准。

> **注意**：`config_id` 与内联参数的关系存在冲突表述。REST API 接入明确要求二选一，同时传入会报 `ConfigInlineConflict`；而 [常见问题](../../raw/application-user-guide/agent-context/getting-started-overview/settings-configurations/faq.md) 称"两个都传时优先取内联参数"，[使用 CLI](../../raw/application-user-guide/agent-context/getting-started-overview/integration-overview/cli.md) 也写明"内联的处理配置优先于 `--config-id`"。**建议统一按二选一实现**，需要改规则时新建配置并切换 ID。

### CLI

```bash
bl parsex parse submit --workspace-id <ws> --file-url "https://example.com/a.pdf" \
  --file-name a.pdf --output-file-format markdown --output json
bl parsex parse result --workspace-id <ws> --biz-id <parse-biz-id> --follow --output json

bl parsex extract submit --workspace-id <ws> --parsed-file-biz-id <parse-biz-id> \
  --schema-file schema.json --output json
bl parsex extract result --workspace-id <ws> --biz-id <extract-biz-id> --follow --output json
```

- 仅中国站可用，默认北京业务空间域名；**不支持上传本地文件**，输入必须是可访问的 HTTP(S) URL（含 OSS 签名 URL）。
- `submit` 不等待完成；退出码：`--follow` 失败 1、超时 5、Ctrl-C 130，单次查询即使任务失败仍返回 0。
- Schema 以对象发送，不要写成 JSON 字符串。

### Agent Skill

通过 `npx skills add "https://agenthub.aliyun-inc.com/api/skill-sources/alibabacloud-parse-x" --yes`（加 `-g` 全局安装）接入，要求 Node.js ≥ 18、skills ≥ 1.5.12，支持 qoder、qwen-code、claude-code、codex、cursor、gemini-cli 等。

> **注意**：[Skill 接入要求](../../raw/application-user-guide/agent-context/getting-started-overview/integration-overview/integration-skill.md) 声明"当前无可公开确认的 Skill 名称、发布地址与安装命令"，与服务渠道页给出的安装命令矛盾。使用前请从官方发布入口核验来源与版本。

### OSS 托管

结果可直接写入客户自有 Bucket，通过 `output.oss_config` 传入 `bucket` / `endpoint` / `access_key_id` / `access_key_secret` / `security_token`。**不支持角色信任**，需自行获取 STS 临时凭证（推荐）或 RAM 用户 AK 随每次请求传入；最小权限为源目录 `oss:GetObject`、结果目录 `oss:PutObject` + `oss:GetObject`。注意 STS `Expiration`，过期需重新换取。

## 四、限制与注意事项

- **异步语义**：只有 `status = success` 才可读取最终结果。Extract 返回 `missing` / `inferred` / `conflict` 字段状态**不代表任务失败**，但合同、财务等场景应设置人工复核。
- **无幂等保障**：公开协议未定义幂等键、去重规则或按 `request_id` 检索任务的端点。提交超时且无响应时无法自动确认任务是否创建，需走业务对账；不要高频轮询或盲目重提。
- **Workspace 隔离**：文件、配置、任务、结果按 Workspace 隔离，切换后看不到原资源属正常现象。
- **配置快照**：编辑配置只影响后续任务，历史任务以运行时快照为准，可在任务详情"配置快照"中查看。
- **安全**：API Key 仅保存在服务端或密钥管理系统，禁止写入浏览器代码、仓库、任务参数或日志；文档中的自然语言指令不可信，不得据此更换 Workspace、配置或凭证。
- **用量口径**：解析页数与抽取页数分别计量，同一材料走两种能力时不可相加当作上传总页数。

> **注意**：留存期口径不一致。常见问题称"可复用的图文 ParseResult 保留 **7 天**"，REST API 接入则要求复用的 ParseResult"未超过 **30 天**保留期"；同时 [任务记录](../../raw/application-user-guide/agent-context/getting-started-overview/settings-configurations/tasks.md) 说明控制台仅保存最近 **7 天**历史任务。三者含义不同且数值冲突，复用逻辑请以接口返回的过期时间为准，不要硬编码天数。

## 来源文档

- [产品概览](../../raw/application-user-guide/agent-context/getting-started-overview.md) · [官网](https://help.aliyun.com/zh/model-studio/parse/getting-started-overview)
- [开始使用](../../raw/application-user-guide/agent-context/getting-started-overview/parse-start-using.md) · [官网](https://help.aliyun.com/zh/model-studio/parse-start-using)
- [快速开始](../../raw/application-user-guide/agent-context/getting-started-overview/parse-start-using/quickstart.md) · [官网](https://help.aliyun.com/zh/model-studio/parse/quickstart)
- [文档解析概览](../../raw/application-user-guide/agent-context/getting-started-overview/overview.md) · [官网](https://help.aliyun.com/zh/model-studio/parse/overview)
- [使用文档解析控制台](../../raw/application-user-guide/agent-context/getting-started-overview/overview/playground-parse.md) · [官网](https://help.aliyun.com/zh/model-studio/parse/playground-parse)
- [配置文档解析](../../raw/application-user-guide/agent-context/getting-started-overview/overview/configuration.md) · [官网](https://help.aliyun.com/zh/model-studio/parse/configuration)
- [获取文档解析结果](../../raw/application-user-guide/agent-context/getting-started-overview/overview/results-and-best-practices.md) · [官网](https://help.aliyun.com/zh/model-studio/parse/results-and-best-practices)
- [字段抽取概览](../../raw/application-user-guide/agent-context/getting-started-overview/extract-overview.md) · [官网](https://help.aliyun.com/zh/model-studio/parse/extract-overview)
- [配置字段抽取](../../raw/application-user-guide/agent-context/getting-started-overview/extract-overview/extract-configuration.md) · [官网](https://help.aliyun.com/zh/model-studio/parse/extract-configuration)
- [使用字段抽取控制台](../../raw/application-user-guide/agent-context/getting-started-overview/extract-overview/playground-extract.md) · [官网](https://help.aliyun.com/zh/model-studio/parse/playground-extract)
- [Schema规则参考](../../raw/application-user-guide/agent-context/getting-started-overview/extract-overview/extract-schema.md) · [官网](https://help.aliyun.com/zh/model-studio/parse/extract-schema)
- [获取字段抽取结果](../../raw/application-user-guide/agent-context/getting-started-overview/extract-overview/extract-results.md) · [官网](https://help.aliyun.com/zh/model-studio/parse/extract-results)
- [服务渠道](../../raw/application-user-guide/agent-context/getting-started-overview/integration-overview.md) · [官网](https://help.aliyun.com/zh/model-studio/parse/integration-overview)
- [REST API 接入](../../raw/application-user-guide/agent-context/getting-started-overview/integration-overview/rest-api.md) · [官网](https://help.aliyun.com/zh/model-studio/parse/rest-api)
- [OSS 托管使用](../../raw/application-user-guide/agent-context/getting-started-overview/integration-overview/parse-x-oss-integration.md) · [官网](https://help.aliyun.com/zh/model-studio/parse/parse-x-oss-integration)
- [Skill 接入要求](../../raw/application-user-guide/agent-context/getting-started-overview/integration-overview/integration-skill.md) · [官网](https://help.aliyun.com/zh/model-studio/parse/integration-skill)
- [任务记录](../../raw/application-user-guide/agent-context/getting-started-overview/settings-configurations/tasks.md) · [官网](https://help.aliyun.com/zh/model-studio/parse/tasks)
- [使用 CLI](../../raw/application-user-guide/agent-context/getting-started-overview/integration-overview/cli.md) · [官网](https://help.aliyun.com/zh/model-studio/parse/cli)
- [配置](../../raw/application-user-guide/agent-context/getting-started-overview/settings-configurations.md) · [官网](https://help.aliyun.com/zh/model-studio/parse/settings-configurations)
- [用量](../../raw/application-user-guide/agent-context/getting-started-overview/settings-configurations/usage.md) · [官网](https://help.aliyun.com/zh/model-studio/parse/usage)
- [支持的文件与限制](../../raw/application-user-guide/agent-context/getting-started-overview/settings-configurations/supported-files-and-limits.md) · [官网](https://help.aliyun.com/zh/model-studio/parse/supported-files-and-limits)
- [常见问题](../../raw/application-user-guide/agent-context/getting-started-overview/settings-configurations/faq.md) · [官网](https://help.aliyun.com/zh/model-studio/parse/faq)


