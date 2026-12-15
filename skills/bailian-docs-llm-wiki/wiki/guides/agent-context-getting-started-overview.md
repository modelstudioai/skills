# agent context getting started overview

ParseX 是面向开发者和 Agent 的文档智能平台，提供 **Parse（文档解析）** 和 **Extract（信息抽取）** 两种核心能力。它将文档、图片和音视频转换为可读取的结构化内容或指定字段，帮助 Agent 应用完成问答、分析、核验等任务。开发者可通过控制台验证效果后，使用 REST API、CLI 或 Agent Skill 进行集成。

## 核心能力与选择指南

ParseX 根据业务目标提供两种不同的处理模式，开发者需根据需求选择：

| 比较项 | Parse (文档解析) | Extract (信息抽取) |
| :--- | :--- | :--- |
| **目标** | 读取并整理材料中的内容，保留结构 | 获得指定的业务字段数据 |
| **输入支持** | 图文、音频、视频 | 仅图文文件，或复用已有的图文解析结果 |
| **输出形式** | Markdown/JSON 正文、表格、图片描述、媒体时间线 | 符合 JSON Schema 的结构化字段值及原文引用 (Citation) |
| **适用场景** | Agent 需要阅读上下文、建立知识库、理解多媒体内容 | 应用已明确需要提取的具体数据（如合同金额、发票号码） |

> **注意**：Extract **不支持**直接处理音频和视频文件。若需从音视频中提取信息，必须先使用 Parse 将其转化为文本或结构化结果，再视情况处理。详见 [支持的文件与限制](../../raw/application-user-guide/agent-context/getting-started-overview/settings-configurations/supported-files-and-limits.md)。

## 关键配置参数

### Parse 解析配置
在 [配置文档解析](../../raw/application-user-guide/agent-context/getting-started-overview/overview/configuration.md) 中，主要关注以下设置以优化结果质量：

*   **图文处理**：
    *   `解析页数`：默认处理全部页面，可指定范围以加速测试。
    *   `返回坐标`：默认开启，用于定位内容在原文件中的位置。
    *   `图片描述`：默认开启，将图片内容转化为文字说明，便于 Agent 理解图意。
*   **音视频处理**：
    *   `人声分离`：区分不同说话人，适用于会议或访谈录音。
    *   `剧情解析/分段/摘要`：梳理媒体整体内容、划分片段并提炼要点。视频抽帧支持自动或手动设置帧率及分辨率。
*   **输出格式**：支持多选生成 Markdown 或 JSON 文件；表格可选择 HTML 或 Markdown 格式输出。

### Extract 抽取配置 (Schema)
Extract 依赖严格的 JSON Schema 定义字段。参考 [Schema规则参考](../../raw/application-user-guide/agent-context/getting-started-overview/extract-overview/extract-schema.md)，需注意：

*   **兼容性与限制**：虽然兼容 LlamaIndex 格式，但嵌套深度、字段数等有特定限制。仅支持 `type`, `description`, `properties`, `items`, `required`, `enum`, `default`, `$defs`, `$ref`, `anyOf` 等关键字。**不支持** `format`, `pattern`, `minLength` 等约束，格式要求需写入 `description`。
*   **类型纠正**：系统会尝试自动纠正类型（如字符串 `"12"` 转为整数 `12`），但转换失败时保留原值。
*   **推理与证据**：
    *   `字段推理`：默认关闭。开启后可基于上下文推断缺失字段，但结果需人工复核。
    *   `原文证据`：默认开启，返回字段值的来源页码，便于核验。

## 接入方式与工作流

标准工作流建议遵循：**控制台验证 -> 保存配置 -> API/CLI 调用**。

### 1. 控制台体验 (Playground)
登录 ParseX 控制台，上传样本文件，调整参数并运行。重点核对内容的完整性、结构的准确度以及抽取字段的正确性。验证通过后，点击“保存配置”生成唯一的 `config_id`，以便后续复用。

### 2. REST API 接入
所有能力通过 DashScope API 提供。服务地址格式为 `https://{workspaceId}.cn-beijing.maas.aliyuncs.com/api/v2/apps/parse-x`。鉴权使用 Bearer Token (`Authorization: Bearer <DASHSCOPE_API_KEY>`)。

*   **异步任务流程**：
    1.  调用 `/parse/submit` 或 `/extract/submit` 提交任务，获取 `biz_id`。
    2.  轮询调用 `/parse/result` 或 `/extract/result`，传入 `biz_id`。
    3.  状态为 `processing` 时继续等待；`success` 时读取结果；`failed` 时排查错误。
*   **配置冲突警告**：在同一次调用中，`config_id` 与内联处理参数（如直接传 Schema）**二选一**。同时传入会导致 `ConfigInlineConflict` 错误。若需调整规则，请创建新配置并切换 ID。详见 [REST API 接入](../../raw/application-user-guide/agent-context/getting-started-overview/integration-overview/rest-api.md)。

### 3. CLI 命令行工具
适合本地调试或脚本集成。使用 `bl parsex` 命令族：
```bash
# 提交解析任务
bl parsex parse submit --workspace-id <id> --file-url "https://..." --output json
# 查询结果 (--follow 表示轮询直到完成)
bl parsex parse result --workspace-id <id> --biz-id <biz_id> --follow
```
注意：CLI 不支持上传本地文件，必须提供可访问的 HTTP(S) URL。

### 4. OSS 托管集成
对于有数据隐私合规要求的场景，支持将解析结果直接写入客户自有的 OSS Bucket。需在请求中传入 `output.oss_config`，包含 Bucket 名称、Endpoint 及 STS 临时凭证（AccessKey, Secret, SecurityToken）。服务端不信任角色，必须由客户端提供具备读写权限的凭证。

## 限制与注意事项

*   **文件大小限制**：
    *   **控制台上传**：单文档最大 200MB，单图片最大 20MB。
    *   **API 调用**：文档/网页/电子书最大 1GB，图片 20MB，音频 2GB，视频 10GB。具体以接口返回为准。
*   **数据保留期**：
    *   **任务记录**：控制台仅保存最近 **7天** 的历史任务记录。
    *   **ParseResult 复用**：Extract 复用的图文 ParseResult 有效期为 **7天**（部分文档提及 30 天，请以实际接口返回的过期时间为准，通常建议尽快使用）。
*   **Workspace 隔离**：文件、配置、任务和结果均按 Workspace 隔离。切换 Workspace 后无法看到之前的资源。
*   **生产环境入口**：目前公开文档中提示“生产 Base URL 尚未完全公开确认”，集成前请务必查阅最新的 [REST API 接入](../../raw/application-user-guide/agent-context/getting-started-overview/integration-overview/rest-api.md) 文档获取正式端点，避免使用预发或内部地址。

## 来源文档

- [开始使用](../../raw/application-user-guide/agent-context/getting-started-overview/parse-start-using.md) · [官网](https://help.aliyun.com/zh/model-studio/parse-start-using)
- [产品概览](../../raw/application-user-guide/agent-context/getting-started-overview.md) · [官网](https://help.aliyun.com/zh/model-studio/parse/getting-started-overview)
- [文档解析概览](../../raw/application-user-guide/agent-context/getting-started-overview/overview.md) · [官网](https://help.aliyun.com/zh/model-studio/parse/overview)
- [快速开始](../../raw/application-user-guide/agent-context/getting-started-overview/parse-start-using/quickstart.md) · [官网](https://help.aliyun.com/zh/model-studio/parse/quickstart)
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
- [Skill 接入要求](../../raw/application-user-guide/agent-context/getting-started-overview/integration-overview/integration-skill.md) · [官网](https://help.aliyun.com/zh/model-studio/parse/integration-skill)
- [OSS 托管使用](../../raw/application-user-guide/agent-context/getting-started-overview/integration-overview/parse-x-oss-integration.md) · [官网](https://help.aliyun.com/zh/model-studio/parse/parse-x-oss-integration)
- [使用 CLI](../../raw/application-user-guide/agent-context/getting-started-overview/integration-overview/cli.md) · [官网](https://help.aliyun.com/zh/model-studio/parse/cli)
- [配置](../../raw/application-user-guide/agent-context/getting-started-overview/settings-configurations.md) · [官网](https://help.aliyun.com/zh/model-studio/parse/settings-configurations)
- [用量](../../raw/application-user-guide/agent-context/getting-started-overview/settings-configurations/usage.md) · [官网](https://help.aliyun.com/zh/model-studio/parse/usage)
- [任务记录](../../raw/application-user-guide/agent-context/getting-started-overview/settings-configurations/tasks.md) · [官网](https://help.aliyun.com/zh/model-studio/parse/tasks)
- [支持的文件与限制](../../raw/application-user-guide/agent-context/getting-started-overview/settings-configurations/supported-files-and-limits.md) · [官网](https://help.aliyun.com/zh/model-studio/parse/supported-files-and-limits)
- [常见问题](../../raw/application-user-guide/agent-context/getting-started-overview/settings-configurations/faq.md) · [官网](https://help.aliyun.com/zh/model-studio/parse/faq)


