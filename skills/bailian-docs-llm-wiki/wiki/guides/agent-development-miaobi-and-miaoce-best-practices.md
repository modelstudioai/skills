# agent development miaobi and miaoce best practices

全妙（AiMiaoBi）系列 API 提供妙笔写作、妙策选题聚合、妙搜搜索生成、妙读文档理解、智能审校、视频混剪与 PPT 生成等能力，统一通过 `alibabacloud-aimiaobi20230801` SDK 调用。本文汇总各链路的接入前提、关键参数、调用顺序与限制，便于开发者快速集成到自己的业务应用中。完整入口见 [最佳实践](../../raw/_short/miaobi-and-miaoce-best-practices-18dbf6dd3625e3f2.md)。

## 通用接入前提

所有链路共用同一套服务与鉴权体系：

| 项目 | 说明 |
| --- | --- |
| Endpoint | `aimiaobi.cn-beijing.aliyuncs.com`（固定），Region `cn-beijing` |
| 协议 / 签名 | HTTPS + `SignatureVersion.V3` |
| API 版本 | `2023-08-01` |
| AccessKey ID / Secret | 建议通过环境变量注入，生产环境优先使用 STS |
| WorkspaceId | 百炼业务空间 ID，形如 `llm-xxxxxx`，绝大多数接口必填 |
| AgentKey | 部分接口（如妙策聚类）使用 AgentKey 而非 WorkspaceId |
| SDK | Maven `com.aliyun:alibabacloud-aimiaobi20230801`；Python `alibabacloud-tea-openapi-sse`；JS `@alicloud/openapi-core` |

开通方式按子产品区分：妙笔、PPT 生成有独立下单页；智能审校需单独开通「政务公文配套工具」；妙搜可在控制台配置数据源与信源。

> **注意**：各篇文档给出的 SDK 版本号不一致（妙笔 `1.0.103`、PPT `1.0.104`、妙读 `1.0.86`、妙策 `1.0.81`、视频混剪 `1.0.68`、妙搜 `1.0.30`）。这些是文档撰写时的快照版本，请以阿里云 OpenAPI 门户的最新版本为准，低版本可能缺少新接口（如 `RunWritingV2`、`RunPptOutlineGeneration`）。

> **注意**：环境变量命名在不同文档中不统一——妙笔/智能审校使用 `ALIBABA_CLOUD_ACCESS_KEY_ID`、`ALIBABA_CLOUD_ACCESS_KEY_SECRET`、`WORKSPACE_ID`，而妙策/PPT Python 示例使用 `accessKeyId`、`accessKeySecret`、`AgentKey`。移植示例代码时需统一，否则会读到空值导致鉴权失败。

## 妙笔：文章生成

核心接口 `RunWritingV2`，以 SSE 流式返回。两种典型用法：直接写作（仅给 [prompt](prompt.md)）和模板写作（传入模板与变量映射）。

关键参数：

- `WorkspaceId`：必填。
- `Prompt`：写作指令，例如「写一个关于机器学习的文章」。
- `UseSearch`：是否启用联网检索补充素材。
- `SourceTraceMethod`：设为 `modelSourceTrace` 时开启模型级溯源，结果中返回实际引用的文章列表。

流式事件处理要点：

- 逐条读取响应，先检查 `header.errorMessage`，非空即中断并报错。
- 正文增量在 `header.event == "task-progress-start-generating"` 的事件中，取 `payload.output.text`。
- 引用来源在 `payload.output.generateTraceability.news`，需在流结束后统一读取（后续事件会覆盖该字段，取最后一次非空值）。

Java 使用 `runWritingV2WithResponseIterable`；Python 使用 `call_sse_api_async`，`body_type='sse'`、`req_body_type='formData'`，读超时建议设为 100 秒。完整示例见 [妙笔API最佳实践](../../raw/_short/best-practices-for-miaobi-api-c21821e26400df38.md)。

## 妙策：新闻话题聚合

给定一批文档，按语义聚合为主题。采用「提交任务 + 轮询」异步模式：

1. `SubmitDocClusterTask`：传入 `AgentKey` 与 `Documents` 列表，返回 `TaskId`。
2. `GetDocClusterTask`：按 `TaskId` 轮询，状态为 `RUNNING` / `PENDING` 时继续等待（示例间隔 1 秒）。
3. 状态终止且 HTTP 200 时，从 `data.topics` 读取聚类主题结果。

注意此链路以 `AgentKey` 作为身份标识，与妙笔的 `WorkspaceId` 不同，两者都需要提前获取。详见 [妙策API最佳实践](../../raw/_short/best-practices-for-miaoce-api-0c799d74212f1c13.md)。

## 妙搜：搜索生成与数据源管理

妙搜内置互联网搜索，同时支持企业自有知识接入。三类数据源：

- **系统内置**：互联网搜索，不可修改。
- **API 引入**：企业提供搜索 API，由妙搜整合大模型能力；目前需联系后台维护，尚未开放自助配置。
- **文件上传**：通过数据集 API 维护索引与文档。

对接分三层：

1. **数据源管理**：`CreateDataset` / `GetDataset` / `UpdateDataset` / `ListDatasets` / `DeleteDataset`，以及文档级 `AddDatasetDocument`、`GetDatasetDocument`、`UpdateDatasetDocument`、`ListDatasetDocuments`、`SearchDatasetDocuments`、`DeleteDatasetDocument`。
2. **信源配置**：`SaveDataSourceOrderConfig` / `GetDataSourceOrderConfig`，控制信源启用、权重、召回文章数与 chunk 条数，也可在控制台配置。
3. **智能搜索**：`RunSearchGeneration` 端到端搜索生成；`chatConfig.SearchSource` 指定使用的数据源。历史查询用 `ListSearchTasks`、`ListSearchTaskDialogues`、`ListSearchTaskDialogueDatas`。

### 三方搜索 API 规范

若以 API 方式提供数据源，需实现如下契约（HTTP(S) POST，`Content-Type: application/json`，鉴权走 `Authorization: Basic/Bearer ${Token}`）：

请求字段：`query`（必填）、`current`（默认 1）、`size`（默认 20）、`includeContent`（默认 true）。

响应外层：`success`、`code`、`message`、`data`、`current`、`size`、`total`。`data` 中每个 Article 必须包含 `source`、`title`、`content`、`url`、`pubTime`（格式 `yyyy-MM-dd HH:mm:ss`），`summary` 可选；`includeContent=false` 时 `content` 可返回空串。字段定义见 [三方搜索API模板](../../raw/_short/third-party-search-api-template-d17eed946ef83ed7.md)，整体方案见 [妙搜API最佳实践](../../raw/_short/best-practices-for-miaosou-api-a3ea91ad17194cbd.md)。

## 妙读：文档辅助阅读

三步流程：

1. `UploadDoc`：传入 `docs` 列表（`docName` + 可公网访问的 `fileUrl`，如 OSS 地址）。
2. `GetDocInfo`：按 `docId` 确认解析完成后再进行下一步。
3. 辅助阅读能力：`RunDocIntroduction`（导读，含全文总结、关键要点、章节速览，SSE 流式，需传 `sessionId`、`docId`）、全文脑图、文档问答。仅需全文总结时用更轻量的 `RunDocSummary`。

支持多语言输入输出，输入可为文章、视频或 URL。参考 [妙读最佳实践](../../raw/_short/miaodu-best-practices-65d5a7e85423aa75.md)。

## 智能审校

异步任务模式，主要接口：`SubmitSmartAudit` → `GetSmartAuditResult` → `ExportAuditContentResult`。规则库链路为 `SubmitAuditNote` → `GetAuditNoteProcessingStatus` → `ConfirmAndPostProcessAuditNote` → `GetAuditNotePostProcessingStatus`（语义化索引）。

支持场景：基础文章审校、图片审校、联网事实性审校、自定义规则库审校。

轮询与结果处理：

- 状态 `RUNNING` / `PENDING` 继续轮询，`FAILED` 终止；示例每 5 秒一次、最多 300 次（约 25 分钟）后抛超时异常。
- 每条 `errorItemDetails` 包含主/子维度编码与描述、`errorLevel`、`context`、`errorWord`、`contextOffset`、`offset`、`reason`、`rightWord`，可据此在原文精确定位并替换。
- 导出报告下载到系统临时目录，可能被 OS 清理，应立即下载后转存。

依赖除 SDK 外还需 `httpclient5`（示例 5.2.1）用于文件上传下载。详见 [智能审校最佳实践](../../raw/_short/best-practices-for-smart-audit-fbc5e690b412918f.md)。

## 视频混剪

面向营销广告场景，支持三种模式：单长视频 + 脚本主题、多素材视频 + 脚本主题、样本视频学习风格 + 新素材。

严格串行的三阶段调用，每阶段须用 `GetAutoClipsTaskInfo` 确认完成后才能进入下一阶段：

`AsyncUploadVideo` → `AsyncCreateClipsTimeLine` → `AsyncCreateClipsTask`

关键参数与限制：

- `sourceVideos`：素材列表（`videoUrl` + `videoName`）；`referenceVideo` 为可选的风格样本视频。
- `splitInterval`：切片粒度。
- **单个视频不超过 200 MB，全部素材总时长不超过 20 分钟。**

参考 [视频混剪最佳实践](../../raw/_short/best-practices-for-video-mixing-and-cutting-bd28dc7a62dad338.md)。

## PPT 生成

分步调用，先 `RunPptOutlineGeneration` 生成大纲（SSE 流式，参数 `WorkspaceId` + `Prompt`），再基于大纲生成 PPT。前端渲染使用官方 JS 资源 `quanmiao-sdk/v2.0.1/index.js`，接口请求需支持 referer 属性。

> **注意**：PPT 流式接口必须从本地/自有服务端直连调用，不要经阿里云 OpenAPI 门户代理调试，否则流式响应无法正常返回。

> **注意**：PPT 文档中 Python 与 JavaScript 示例的 `pathname` 不一致（`/quanmiao/aimiaosou/runPptOutlineGeneration` vs `/quanmiao/miaosou/runPptOutlineGeneration`），且 Java SDK 走 RPC 无需 pathname。以实际 SDK 生成的请求为准，手写 HTTP 调用时请核对最新接口文档。

多语言依赖与完整示例见 [PPT生成最佳实践](../../raw/_short/ppt-generation-best-practices-019a3b75f1392a3a.md)。

## 通用注意事项

- **同步 vs 异步**：妙笔写作、妙读导读、PPT 大纲为 SSE 流式；妙策聚类、智能审校、视频混剪为「提交任务 + 轮询」。轮询务必设置最大次数与超时，避免死循环。
- **凭证安全**：不要硬编码 AccessKey，使用环境变量或 STS 临时凭证。
- **前置依赖顺序**：妙读需先确认文档解析完成，视频混剪需逐阶段确认，跳过状态检查会导致后续接口报错。
- **素材可达性**：`fileUrl` / `videoUrl` 必须是服务侧可访问的地址（如公共读或带签名的 OSS 链接）。

## 来源文档

- [最佳实践](../../raw/_short/miaobi-and-miaoce-best-practices-18dbf6dd3625e3f2.md) · [官网](https://help.aliyun.com/zh/model-studio/miaobi-and-miaoce-best-practices)
- [妙笔API最佳实践](../../raw/_short/best-practices-for-miaobi-api-c21821e26400df38.md) · [官网](https://help.aliyun.com/zh/model-studio/best-practices-for-miaobi-api)
- [智能审校最佳实践](../../raw/_short/best-practices-for-smart-audit-fbc5e690b412918f.md) · [官网](https://help.aliyun.com/zh/model-studio/best-practices-for-smart-audit)
- [妙策API最佳实践](../../raw/_short/best-practices-for-miaoce-api-0c799d74212f1c13.md) · [官网](https://help.aliyun.com/zh/model-studio/best-practices-for-miaoce-api)
- [妙搜API最佳实践](../../raw/_short/best-practices-for-miaosou-api-a3ea91ad17194cbd.md) · [官网](https://help.aliyun.com/zh/model-studio/best-practices-for-miaosou-api)
- [三方搜索API模板](../../raw/_short/third-party-search-api-template-d17eed946ef83ed7.md) · [官网](https://help.aliyun.com/zh/model-studio/third-party-search-api-template)
- [妙读最佳实践](../../raw/_short/miaodu-best-practices-65d5a7e85423aa75.md) · [官网](https://help.aliyun.com/zh/model-studio/miaodu-best-practices)
- [PPT生成最佳实践](../../raw/_short/ppt-generation-best-practices-019a3b75f1392a3a.md) · [官网](https://help.aliyun.com/zh/model-studio/ppt-generation-best-practices)
- [视频混剪最佳实践](../../raw/_short/best-practices-for-video-mixing-and-cutting-bd28dc7a62dad338.md) · [官网](https://help.aliyun.com/zh/model-studio/best-practices-for-video-mixing-and-cutting)


