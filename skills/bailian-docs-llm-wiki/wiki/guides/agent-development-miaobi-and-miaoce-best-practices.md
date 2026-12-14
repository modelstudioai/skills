# agent development miaobi and miaoce best practices

全妙（Quanmiao）解决方案为开发者提供了涵盖内容创作、智能审校、信息聚合及多媒体处理的全链路 API 能力。本文档汇总了妙笔、妙策、妙搜、妙读、视频混剪及 PPT 生成等核心模块的最佳实践，旨在帮助开发者快速集成 SDK、配置鉴权并实现业务场景的自动化闭环。

## 1. 通用前提与 SDK 配置

所有全妙系列 API 均基于阿里云百炼平台架构，调用前需完成以下基础准备：

*   **服务开通**：确保已在控制台开通对应产品（如妙笔、政务公文配套工具等）。
*   **身份凭证**：获取 `AccessKey ID`、`AccessKey Secret` 以及 `Workspace ID`。部分场景（如妙策、妙搜）还需获取 `AgentKey`。
*   **SDK 引入**：统一使用 Java/Python/JS SDK，包名为 `alibabacloud-aimiaobi20230801`。
    *   **注意**：不同功能模块推荐的 SDK 版本存在差异（从 1.0.30 到 1.0.104 不等），建议始终前往 [阿里云 OpenAPI 门户](https://api.aliyun.com/api-tools/sdk/AiMiaoBi?version=2023-08-01&language=java-async-tea&tab=primer-doc) 获取最新稳定版本，以避免兼容性问题。

> **注意**：在 [最佳实践](../../raw/_short/miaobi-and-miaoce-best-practices-18dbf6dd3625e3f2.md) 索引中提到的多个子模块，其底层依赖均为同一套 AiMiaoBi SDK，但具体接口路径和参数结构因业务场景而异。

## 2. 核心功能模块最佳实践

### 2.1 妙笔（Miaobi）：智能写作与生成

妙笔主要提供文章直接生成、模板化生成及联网溯源能力。

*   **关键接口**：`RunWritingV2`
*   **核心参数**：
    *   `Prompt`：用户输入的写作指令。
    *   `UseSearch`：布尔值，启用后支持联网搜索以增强事实性。
    *   `SourceTraceMethod`：设置为 `"modelSourceTrace"` 可开启溯源功能，返回模型引用的新闻列表。
*   **调用方式**：支持 SSE（Server-Sent Events）流式响应，便于前端实时展示生成进度。
*   **参考文档**：详细代码示例见 [妙笔API最佳实践](../../raw/_short/best-practices-for-miaobi-api-c21821e26400df38.md)。

### 2.2 智能审校（Smart Audit）：内容合规检查

针对政务公文及通用文本进行错别字、敏感词及事实性审核。

*   **工作流**：
    1.  `SubmitSmartAudit`：提交审核任务，获取 `TaskId`。
    2.  `GetSmartAuditResult`：轮询查询结果（状态包括 RUNNING, PENDING, FAILED, SUCCESS）。
    3.  `ExportAuditContentResult`：导出最终报告。
*   **规则库管理**：支持通过 `SubmitAuditNote` 上传自定义规则，需等待解析状态变为完成后方可生效。
*   **注意事项**：轮询机制建议设置最大重试次数（如 300 次，每次间隔 5 秒），防止任务卡死导致资源浪费。详见 [智能审校最佳实践](../../raw/_short/best-practices-for-smart-audit-fbc5e690b412918f.md)。

### 2.3 妙策（Miaoce）：新闻话题聚合

用于对大量非结构化文本进行语义聚类，提取热点主题。

*   **关键接口**：`SubmitDocClusterTask` -> `GetDocClusterTask`
*   **输入数据**：传入包含多篇长文本内容的 `Documents` 列表。
*   **输出结果**：返回按语义聚合后的 `Topics` 列表，每个 Topic 包含关联的文章集合。
*   **适用场景**：舆情监控、新闻摘要生成前的预处理。参见 [妙策API最佳实践](../../raw/_short/best-practices-for-miaoce-api-0c799d74212f1c13.md)。

### 2.4 妙搜（Miaosou）：多模态搜索与知识增强

妙搜不仅支持互联网搜索，还允许企业接入私有数据源。

*   **数据源类型**：
    1.  **系统内置**：默认互联网搜索。
    2.  **API 引入**：需联系后台配置，遵循特定的三方搜索 API 规范（POST 请求，JSON 格式，支持 Basic/Bearer 鉴权）。
    3.  **文件上传**：通过 `CreateDataset` 和 `AddDatasetDocument` 维护企业知识库。
*   **搜索生成**：调用 `RunSearchGeneration` 时，需在 `chatconfig.SearchSource` 字段指定启用的信源。
*   **参考文档**：对接细节见 [妙搜API最佳实践](../../raw/_short/best-practices-for-miaosou-api-a3ea91ad17194cbd.md) 及 [三方搜索API模板](../../raw/_short/third-party-search-api-template-d17eed946ef83ed7.md)。

### 2.5 妙读（Miaodu）：文档辅助阅读

针对 PDF、Word 等长文档提供导读、脑图生成及问答能力。

*   **操作流程**：
    1.  `UploadDoc`：上传文档至妙读文档库。
    2.  `GetDocInfo`：确认文档解析状态。
    3.  `RunDocIntroduction` / `RunDocSummary`：生成导读或摘要。
*   **特点**：支持多语言输入输出，能够自动识别章节结构并生成分段总结。详见 [妙读最佳实践](../../raw/_short/miaodu-best-practices-65d5a7e85423aa75.md)。

### 2.6 视频混剪（Video Mixing）

自动化视频剪辑，适用于营销广告场景。

*   **严格调用顺序**：
    1.  `AsyncUploadVideo`：上传素材（单视频 <200MB，总时长 <20分钟）。
    2.  `AsyncCreateClipsTimeLine`：生成剪辑时间线。
    3.  `AsyncCreateClipsTask`：合成最终视频。
*   **状态同步**：必须通过 `GetAutoClipsTaskInfo` 轮询每个阶段的状态，前一阶段成功后才能触发下一阶段。
*   **参考文档**：完整流程见 [视频混剪最佳实践](../../raw/_short/best-practices-for-video-mixing-and-cutting-bd28dc7a62dad338.md)。

### 2.7 PPT 生成

一键生成演示文稿大纲及内容。

*   **重要限制**：**必须通过本地环境直接调用流式接口**，严禁使用阿里云 OpenAPI 网关代理调用，否则可能导致流式中断或超时。
*   **前端集成**：需加载特定 JS SDK (`quanmiao-sdk/v2.0.1/index.js`) 并配置 `refer` 属性。
*   **后端接口**：`RunPptOutlineGeneration` 支持 Java、Python、JavaScript 多种语言 SDK。
*   **参考文档**：详见 [PPT生成最佳实践](../../raw/_short/ppt-generation-best-practices-019a3b75f1392a3a.md)。

## 3. 常见限制与注意事项

1.  **Endpoint 固定**：所有服务的 Endpoint 通常固定为 `aimiaobi.cn-beijing.aliyuncs.com`，请在环境变量中正确配置。
2.  **异步任务轮询**：涉及耗时操作（如审校、视频合成、文档解析）的接口均采用“提交-轮询”模式。开发者需实现健壮的重试机制和超时处理逻辑。
3.  **安全建议**：示例代码中直接使用 AccessKey 仅用于演示，生产环境强烈建议使用 STS 临时凭证或更安全的密钥管理服务。
4.  **版本一致性**：虽然各文档示例中的 Maven 版本号不同，但请确保项目中只引入一个版本的 `alibabacloud-aimiaobi20230801`，避免类冲突。

## 来源文档

- [最佳实践](../../raw/_short/miaobi-and-miaoce-best-practices-18dbf6dd3625e3f2.md) · [官网](https://help.aliyun.com/zh/model-studio/miaobi-and-miaoce-best-practices)
- [妙笔API最佳实践](../../raw/_short/best-practices-for-miaobi-api-c21821e26400df38.md) · [官网](https://help.aliyun.com/zh/model-studio/best-practices-for-miaobi-api)
- [智能审校最佳实践](../../raw/_short/best-practices-for-smart-audit-fbc5e690b412918f.md) · [官网](https://help.aliyun.com/zh/model-studio/best-practices-for-smart-audit)
- [妙策API最佳实践](../../raw/_short/best-practices-for-miaoce-api-0c799d74212f1c13.md) · [官网](https://help.aliyun.com/zh/model-studio/best-practices-for-miaoce-api)
- [妙搜API最佳实践](../../raw/_short/best-practices-for-miaosou-api-a3ea91ad17194cbd.md) · [官网](https://help.aliyun.com/zh/model-studio/best-practices-for-miaosou-api)
- [三方搜索API模板](../../raw/_short/third-party-search-api-template-d17eed946ef83ed7.md) · [官网](https://help.aliyun.com/zh/model-studio/third-party-search-api-template)
- [视频混剪最佳实践](../../raw/_short/best-practices-for-video-mixing-and-cutting-bd28dc7a62dad338.md) · [官网](https://help.aliyun.com/zh/model-studio/best-practices-for-video-mixing-and-cutting)
- [妙读最佳实践](../../raw/_short/miaodu-best-practices-65d5a7e85423aa75.md) · [官网](https://help.aliyun.com/zh/model-studio/miaodu-best-practices)
- [PPT生成最佳实践](../../raw/_short/ppt-generation-best-practices-019a3b75f1392a3a.md) · [官网](https://help.aliyun.com/zh/model-studio/ppt-generation-best-practices)


