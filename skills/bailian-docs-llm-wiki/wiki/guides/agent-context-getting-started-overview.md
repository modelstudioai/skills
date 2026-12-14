# agent context getting started overview

ParseX 平台为 Agent 应用提供文档智能处理能力，核心包含 **Parse（文档解析）** 和 **Extract（信息抽取）** 两种能力。开发者可通过控制台验证效果后，利用 REST API、CLI 或 Agent Skill 将非结构化材料（图文、音视频）转换为可读取的结构化内容或指定业务字段，从而支持问答、分析、核验等下游任务。

## 核心能力与选择指南

根据业务目标的不同，开发者需在 Parse 和 Extract 之间做出选择。两者在输入范围、处理逻辑及输出形式上存在显著差异：

| 比较项 | Parse (文档解析) | Extract (信息抽取) |
| :--- | :--- | :--- |
| **主要目标** | 还原文档结构，提供便于阅读、检索的完整内容 | 根据预定义 Schema，提取特定的业务字段值 |
| **支持输入** | 图文、音频、视频 | **仅支持图文**（文档、图片、扫描件等），不支持音视频 |
| **典型场景** | 建立知识库、全文搜索、媒体内容浏览 | 合同金额核验、发票信息录入、报告关键指标提取 |
| **输出形式** | Markdown/JSON 正文、表格、图片描述、时间轴片段 | 结构化 JSON 数据、字段状态（缺失/冲突）、原文引用 (Citation) |

> **注意**：Extract 功能严格限制于图文材料。若需处理音频或视频中的特定信息，必须先使用 Parse 将其转换为文本或结构化结果，再视情况对文本部分进行后续处理，但 Extract 本身无法直接接收音视频文件作为输入 [原文标题](../../raw/application-user-guide/agent-context/getting-started-overview/settings-configurations/supported-files-and-limits.md)。

## 关键配置参数

### Parse 解析配置
在提交解析任务前，需根据材料类型调整以下关键参数以优化结果质量：

*   **图文处理**：
    *   `解析页数`：默认处理全部页面，可指定范围以加速测试。
    *   `返回坐标`：建议保持开启，以便 Agent 定位原文位置。
    *   `图片描述`：开启后可将流程图、照片转化为文字说明，增强多模态理解能力。
*   **音视频处理**：
    *   `人声分离`：区分不同说话人，适用于会议或访谈记录。
    *   `剧情解析/分段/摘要`：梳理媒体整体内容并划分片段，便于快速浏览和定位关键时间点。
    *   `视频抽帧`：支持自动或手动设置帧率及分辨率，用于提取画面细节。

### Extract 抽取配置 (Schema)
Extract 的核心在于定义清晰的 JSON Schema。该 Schema 兼容 LlamaIndex 格式，但存在特定限制：

*   **支持的类型**：`string`, `integer`, `number`, `boolean`, `object`, `array`。
*   **关键字段**：必须包含 `type`, `description`, `properties`, `required`。
*   **特殊功能**：
    *   **枚举 (`enum`)**：约束输出值必须在指定列表中。
    *   **默认值 (`default`)**：当字段未抽取到时填入预设值。
    *   **引用 (`$ref`)**：支持复用字段定义，仅限 `#/$defs/xxx` 形式。
*   **不支持的关键字**：如 `format`, `pattern`, `minLength` 等会被忽略。如需格式约束（如日期格式），请写入 `description` 中由模型理解 [原文标题](../../raw/application-user-guide/agent-context/getting-started-overview/extract-overview/extract-schema.md)。

> **注意**：Schema 中的 `description` 至关重要，它指导模型如何从上下文中识别目标字段。例如，“营业收入”应明确为“报告期间的营业收入，保留原文金额和单位”，以减少歧义。

## 使用方式与工作流

推荐遵循“控制台验证 -> 保存配置 -> API/CLI 集成”的标准工作流，以确保生产环境的稳定性。

1.  **控制台体验与验证**
    *   登录 ParseX 控制台，上传样本文件。
    *   **Parse**：核对 Markdown/JSON 视图中的标题、表格、图片描述是否完整准确。
    *   **Extract**：检查“抽取字段详情”，确认字段值、来源页码及状态（成功/缺失/冲突）。
    *   调整配置直至结果符合预期。

2.  **保存配置 (Config ID)**
    *   将验证通过的解析或抽取设置保存为配置，生成唯一的 `config_id`。
    *   配置是版本化的，历史任务保留当时的配置快照，编辑当前配置不影响已执行的任务 [原文标题](../../raw/application-user-guide/agent-context/getting-started-overview/settings-configurations.md)。

3.  **程序化调用**
    *   **REST API**：通过 DashScope HTTP 接口提交异步任务。请求头需携带 `Authorization: Bearer <API_KEY>`。
        *   提交端点：`/parse/submit` 或 `/extract/submit`。
        *   查询端点：`/parse/result` 或 `/extract/result`。
        *   **重要**：`config_id` 与内联参数（Inline Parameters）通常二选一。若同时传入，行为可能因具体实现而异，建议优先使用已验证的 `config_id` 以保证一致性。
    *   **CLI**：使用阿里云百炼 CLI (`bailian-cli`) 进行本地调试或脚本自动化。
        ```bash
        # 提交解析任务
        bl parsex parse submit --workspace-id <id> --file-url "https://..." --config-id <cid>
        # 轮询获取结果
        bl parsex parse result --biz-id <bid> --follow
        ```
    *   **Agent Skill**：针对 Qoder、Claude Code 等 AI 编码工具，可通过安装官方 Skill 包实现自然语言驱动的文档处理。Skill 应绑定固定的 `config_id`，避免动态拼接未验证的参数 [原文标题](../../raw/application-user-guide/agent-context/getting-started-overview/integration-overview/integration-skill.md)。

## 限制与注意事项

*   **文件大小限制**：
    *   **控制台上传**：单文档最大 200MB，单图片最大 20MB。
    *   **API 调用**：文档/网页/电子书最大 1GB，图片最大 20MB，音频最大 2GB，视频最大 10GB。具体限制请以最新 API 文档为准。
*   **异步任务机制**：
    *   Parse 和 Extract 均为异步操作。提交后返回 `biz_id`，需轮询查询状态。
    *   状态包括 `processing`（处理中）、`success`（成功）、`failed`（失败）。
    *   遇到 `ResultNotReady` (HTTP 409) 时，应继续轮询原 `biz_id`，而非重新提交任务。
*   **数据隔离与生命周期**：
    *   所有资源（文件、配置、任务）按 Workspace 隔离。切换 Workspace 后无法访问原有资源。
    *   控制台任务记录仅保留最近 7 天。
    *   可复用的图文 ParseResult 有效期通常为 7 天，过期后需重新解析。
*   **错误处理**：
    *   Extract 返回 `missing`（未找到）或 `conflict`（冲突）不代表任务失败，只要系统完成了评估，任务状态仍可为 `success`。开发者需根据字段状态决定是否需要人工复核。
    *   严禁在 Prompt 或日志中明文存储 API Key。凭证应由运行环境安全管理。

## 来源文档

- [产品概览](../../raw/application-user-guide/agent-context/getting-started-overview.md) · [官网](https://help.aliyun.com/zh/model-studio/parse/getting-started-overview)
- [开始使用](../../raw/application-user-guide/agent-context/getting-started-overview/parse-start-using.md) · [官网](https://help.aliyun.com/zh/model-studio/parse-start-using)
- [文档解析概览](../../raw/application-user-guide/agent-context/getting-started-overview/overview.md) · [官网](https://help.aliyun.com/zh/model-studio/parse/overview)
- [快速开始](../../raw/application-user-guide/agent-context/getting-started-overview/parse-start-using/quickstart.md) · [官网](https://help.aliyun.com/zh/model-studio/parse/quickstart)
- [使用文档解析控制台](../../raw/application-user-guide/agent-context/getting-started-overview/overview/playground-parse.md) · [官网](https://help.aliyun.com/zh/model-studio/parse/playground-parse)
- [配置文档解析](../../raw/application-user-guide/agent-context/getting-started-overview/overview/configuration.md) · [官网](https://help.aliyun.com/zh/model-studio/parse/configuration)
- [获取文档解析结果](../../raw/application-user-guide/agent-context/getting-started-overview/overview/results-and-best-practices.md) · [官网](https://help.aliyun.com/zh/model-studio/parse/results-and-best-practices)
- [字段抽取概览](../../raw/application-user-guide/agent-context/getting-started-overview/extract-overview.md) · [官网](https://help.aliyun.com/zh/model-studio/parse/extract-overview)
- [使用字段抽取控制台](../../raw/application-user-guide/agent-context/getting-started-overview/extract-overview/playground-extract.md) · [官网](https://help.aliyun.com/zh/model-studio/parse/playground-extract)
- [Schema规则参考](../../raw/application-user-guide/agent-context/getting-started-overview/extract-overview/extract-schema.md) · [官网](https://help.aliyun.com/zh/model-studio/parse/extract-schema)
- [配置字段抽取](../../raw/application-user-guide/agent-context/getting-started-overview/extract-overview/extract-configuration.md) · [官网](https://help.aliyun.com/zh/model-studio/parse/extract-configuration)
- [获取字段抽取结果](../../raw/application-user-guide/agent-context/getting-started-overview/extract-overview/extract-results.md) · [官网](https://help.aliyun.com/zh/model-studio/parse/extract-results)
- [服务渠道](../../raw/application-user-guide/agent-context/getting-started-overview/integration-overview.md) · [官网](https://help.aliyun.com/zh/model-studio/parse/integration-overview)
- [Skill 接入要求](../../raw/application-user-guide/agent-context/getting-started-overview/integration-overview/integration-skill.md) · [官网](https://help.aliyun.com/zh/model-studio/parse/integration-skill)
- [REST API 接入](../../raw/application-user-guide/agent-context/getting-started-overview/integration-overview/rest-api.md) · [官网](https://help.aliyun.com/zh/model-studio/parse/rest-api)
- [OSS 托管使用](../../raw/application-user-guide/agent-context/getting-started-overview/integration-overview/parse-x-oss-integration.md) · [官网](https://help.aliyun.com/zh/model-studio/parse/parse-x-oss-integration)
- [使用 CLI](../../raw/application-user-guide/agent-context/getting-started-overview/integration-overview/cli.md) · [官网](https://help.aliyun.com/zh/model-studio/parse/cli)
- [配置](../../raw/application-user-guide/agent-context/getting-started-overview/settings-configurations.md) · [官网](https://help.aliyun.com/zh/model-studio/parse/settings-configurations)
- [任务记录](../../raw/application-user-guide/agent-context/getting-started-overview/settings-configurations/tasks.md) · [官网](https://help.aliyun.com/zh/model-studio/parse/tasks)
- [用量](../../raw/application-user-guide/agent-context/getting-started-overview/settings-configurations/usage.md) · [官网](https://help.aliyun.com/zh/model-studio/parse/usage)
- [支持的文件与限制](../../raw/application-user-guide/agent-context/getting-started-overview/settings-configurations/supported-files-and-limits.md) · [官网](https://help.aliyun.com/zh/model-studio/parse/supported-files-and-limits)
- [常见问题](../../raw/application-user-guide/agent-context/getting-started-overview/settings-configurations/faq.md) · [官网](https://help.aliyun.com/zh/model-studio/parse/faq)


