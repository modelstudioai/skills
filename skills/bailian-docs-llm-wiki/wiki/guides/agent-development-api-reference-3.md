# agent development api reference 3

本文档汇总了通义点金（DianJin）在百炼平台上的 API 参考信息，主要涵盖文档库管理、智能体运行及实时对话等核心能力。开发者可通过 OpenAPI 或预置 SDK 调用这些接口，实现知识库构建、RAG 检索增强生成以及[多模态交互](../concepts/multimodal-interaction.md)等功能。所有接口均基于 ROA 签名风格，需配合有效的 AccessKey 和 Workspace ID 使用。

## 1. 接入准备与基础配置

### 服务接入点
目前通义点金 API 仅支持**华北2（北京）**地域。请根据网络环境选择公网或 VPC 接入地址：
*   **公网接入地址**：`dianjin.cn-beijing.aliyuncs.com`
*   **VPC 接入地址**：`dianjin-vpc.cn-beijing.aliyuncs.com`

详细的地域 ID 和接入域名列表请参考 [服务接入点](../../raw/_short/api-dianjin-2024-06-28-endpoint-bdaa6c8d899dc0c1.md)。

### 身份认证与安全
调用 API 前需获取 `workspaceId` 并配置阿里云 AccessKey。出于安全考虑，建议创建仅具备 API 访问权限的 RAM 用户，并遵循最小权限原则配置策略。具体的授权操作（Action）、资源类型及条件关键字定义，请参阅 [授权信息](../../raw/_short/api-dianjin-2024-06-28-ram-302673c899672f09.md)。

> **注意**：若现有 SDK 无法满足需求需进行自签名对接，由于签名机制复杂，官方强烈建议加入钉钉群（147535001692）获取专家指导，而非自行尝试，以免耗费大量调试时间。

## 2. 核心功能模块

通义点金的 API 主要分为“平台能力-文档库”和“平台能力-应用”两大类。完整的接口目录结构可参见 [API目录](../../raw/_short/api-dianjin-2024-06-28-dir-a0f55549fe1a0d87.md)。

### 2.1 文档库管理 (Document Library)
该模块用于构建和管理 RAG（检索增强生成）所需的知识库。

*   **库生命周期管理**：
    *   `CreateLibrary`：创建文档库，支持自定义向量索引和文本索引。建议按业务类别隔离数据。
    *   `GetLibraryList` / `GetLibrary`：分页查询或获取特定文档库详情。
    *   `UpdateLibrary` / `DeleteLibrary`：更新配置或删除库。**警告**：删除文档库将级联删除其下所有关联文档，且不可恢复。
*   **文档处理流程**：
    *   `UploadDocument`：上传文件（支持 pdf, doc, docx, markdown, ppt, pptx），系统自动执行解析、分块和索引构建。单文件大小限制为 100MB。
    *   `GetParseResult`：异步查询文档解析状态及结果。
    *   `ReIndex`：对指定文档重新触发解析和索引重建流程。
    *   `UpdateDocumentChunk`：直接修改已入库文档的块内容，适用于人工修正 OCR 错误或更新事实性信息。
*   **检索与召回**：
    *   `RecallDocument`：核心检索接口，支持自然语言提问，返回相关文档块。可设置 `topK`、元数据过滤条件及是否启用补全。
    *   `RunLibraryChatGeneration`：端到端的文档问答接口，结合检索与大模型生成，支持多轮对话增强。

### 2.2 智能体与应用 (Agent & Application)
该模块侧重于交互式应用和任务调度。

*   **智能体运行**：
    *   `RunAgent`：运行配置好的智能体 Bot。支持流式（stream=true）和非[流式输出](../concepts/streaming-output.md)。关键参数包括 `botId`（智能体 ID）、`userContent`（用户输入）和可选的 `modelId`（覆盖默认模型）。
*   **实时语音对话**：
    *   `EndToEndRealTimeDialog`：基于 WebSocket 协议的实时语音接口，集成 ASR（语音识别）、意图识别和 TTS（语音合成）。支持多种音频格式输入输出。
    *   `RealTimeDialog` / `RealtimeDialogAssist`：HTTP 接口的实时会话辅助，可返回多个意图标签和 SOP 流程，但不支持流式返回。
*   **外呼与会话分析**：
    *   `CreateDialog`：创建外呼会话，需指定剧本编码（playCode）和渠道。
    *   `CreateDialogAnalysisTask` / `GetDialogAnalysisResult`：提交并获取会话分析任务结果。支持批量查询，当 `useUrl=true` 时返回 OSS 链接（有效期 1 小时），适合大规模数据分析；否则直接返回 JSON 结果（限制单次最多 10 个会话）。

## 3. 关键参数说明

在使用上述 API 时，以下参数最为关键：

| 参数名 | 类型 | 必填 | 说明 |
| :--- | :--- | :--- | :--- |
| `workspaceId` | string | 是 | 业务空间 ID，格式通常为 `llm-xxxxx`。需在百炼控制台获取。 |
| `libraryId` | string | 视情况 | 文档库唯一标识。在文档增删改查及召回时必须提供。 |
| `docId` / `documentId` | string | 视情况 | 文档唯一标识。用于获取下载链接、预览、删除或重建索引。 |
| `chunkId` | string | 否 | 文档块 ID。仅在更新特定块内容 (`UpdateDocumentChunk`) 时需要。 |
| `botId` | string | 是 | 智能体 ID。仅在 `RunAgent` 中需要。 |
| `sessionId` | string | 是 | 会话 ID。用于维持上下文连续性及查询历史日志。 |

## 4. 限制与注意事项

1.  **文件上传限制**：通过 `UploadDocument` 上传的文件大小上限为 **100MB**。PDF 文件页数可能受额外限制，具体取决于解析服务的负载。
2.  **链接时效性**：`GetDocumentUrl` 和 `GetDialogAnalysisResult` (useUrl=true) 返回的下载链接或结果 URL 有效期均为 **1 小时**，过期后需重新请求。
3.  **并发与配额**：部分接口（如 `RecallDocument` 和 `RunAgent`）可能存在 QPS 限制，高并发场景下请注意重试机制的设计。
4.  **数据一致性**：调用 `UpdateDocumentChunk` 后，建议检查是否需要触发 `ReIndex` 以确保向量索引同步更新，具体行为取决于底层索引策略配置。
5.  **SDK 推荐**：尽管支持原生 HTTP 调用，但官方提供的 Java/Python/Go 等 SDK 已封装签名逻辑，能显著降低开发复杂度。

## 来源文档

- [API参考](../../raw/application-user-guide/agent-development/application-gallery/tongyi-dianjin/api-reference-3.md) · [官网](https://help.aliyun.com/zh/model-studio/api-reference-3)
- [API概览](../../raw/_short/api-dianjin-2024-06-28-overview-f10a51c692c81d9e.md) · [官网](https://help.aliyun.com/zh/model-studio/api-dianjin-2024-06-28-overview)
- [服务接入点](../../raw/_short/api-dianjin-2024-06-28-endpoint-bdaa6c8d899dc0c1.md) · [官网](https://help.aliyun.com/zh/model-studio/api-dianjin-2024-06-28-endpoint)
- [授权信息](../../raw/_short/api-dianjin-2024-06-28-ram-302673c899672f09.md) · [官网](https://help.aliyun.com/zh/model-studio/api-dianjin-2024-06-28-ram)
- [API目录](../../raw/_short/api-dianjin-2024-06-28-dir-a0f55549fe1a0d87.md) · [官网](https://help.aliyun.com/zh/model-studio/api-dianjin-2024-06-28-dir)
- [平台能力-文档库](../../raw/_short/api-dianjin-2024-06-28-dir-platform-capabilities-394f0efc3033bb07.md) · [官网](https://help.aliyun.com/zh/model-studio/api-dianjin-2024-06-28-dir-platform-capabilities-document-library)
- [UpdateDocumentChunk - 更新文档块内容](../../raw/_short/api-dianjin-2024-06-28-updatedocumentchunk-95f1a29a25b7c6b4.md) · [官网](https://help.aliyun.com/zh/model-studio/api-dianjin-2024-06-28-updatedocumentchunk)
- [GetAppConfig - 获取配置信息](../../raw/_short/api-dianjin-2024-06-28-getappconfig-f485996c5592f58d.md) · [官网](https://help.aliyun.com/zh/model-studio/api-dianjin-2024-06-28-getappconfig)
- [CreateLibrary - 创建文档库](../../raw/_short/api-dianjin-2024-06-28-createlibrary-fe96c03f278c21a9.md) · [官网](https://help.aliyun.com/zh/model-studio/api-dianjin-2024-06-28-createlibrary)
- [GetLibraryList - 获取文档库列表](../../raw/_short/api-dianjin-2024-06-28-getlibrarylist-d4c0f01c6da10135.md) · [官网](https://help.aliyun.com/zh/model-studio/api-dianjin-2024-06-28-getlibrarylist)
- [GetLibrary - 获取文档库详情](../../raw/_short/api-dianjin-2024-06-28-getlibrary-4e60718f81cf43ec.md) · [官网](https://help.aliyun.com/zh/model-studio/api-dianjin-2024-06-28-getlibrary)
- [UploadDocument - 上传文档](../../raw/_short/api-dianjin-2024-06-28-uploaddocument-748599774e1f9b34.md) · [官网](https://help.aliyun.com/zh/model-studio/api-dianjin-2024-06-28-uploaddocument)
- [GetDocumentUrl - 获取文档的下载链接](../../raw/_short/api-dianjin-2024-06-28-getdocumenturl-177de44f49163647.md) · [官网](https://help.aliyun.com/zh/model-studio/api-dianjin-2024-06-28-getdocumenturl)
- [PreviewDocument - 预览文档](../../raw/_short/api-dianjin-2024-06-28-previewdocument-7cc9b2e89958a89a.md) · [官网](https://help.aliyun.com/zh/model-studio/api-dianjin-2024-06-28-previewdocument)
- [GetDocumentList - 获取文档列表](../../raw/_short/api-dianjin-2024-06-28-getdocumentlist-97cc9f04612aafd3.md) · [官网](https://help.aliyun.com/zh/model-studio/api-dianjin-2024-06-28-getdocumentlist)
- [GetFilterDocumentList - 按元信息过滤查询文档列表](../../raw/_short/api-dianjin-2024-06-28-getfilterdocumentlist-10c5255d093607e7.md) · [官网](https://help.aliyun.com/zh/model-studio/api-dianjin-2024-06-28-getfilterdocumentlist)
- [DeleteDocument - 删除文档](../../raw/_short/api-dianjin-2024-06-28-deletedocument-1cac7eaaa8be4c82.md) · [官网](https://help.aliyun.com/zh/model-studio/api-dianjin-2024-06-28-deletedocument)
- [UpdateDocument - 更新文档](../../raw/_short/api-dianjin-2024-06-28-updatedocument-9b247eb074c12c6d.md) · [官网](https://help.aliyun.com/zh/model-studio/api-dianjin-2024-06-28-updatedocument)
- [CreatePredefinedDocument - 创建预定义文档](../../raw/_short/api-dianjin-2024-06-28-createpredefineddocument-87ec6835919ceb8a.md) · [官网](https://help.aliyun.com/zh/model-studio/api-dianjin-2024-06-28-createpredefineddocument)
- [RecallDocument - 文档召回](../../raw/_short/api-dianjin-2024-06-28-recalldocument-fad6fb7e42441a58.md) · [官网](https://help.aliyun.com/zh/model-studio/api-dianjin-2024-06-28-recalldocument)
- [GetDocumentChunkList - 获取文档块列表](../../raw/_short/api-dianjin-2024-06-28-getdocumentchunklist-fcc333a65326dc4b.md) · [官网](https://help.aliyun.com/zh/model-studio/api-dianjin-2024-06-28-getdocumentchunklist)
- [GetParseResult - 获取文档解析结果](../../raw/_short/api-dianjin-2024-06-28-getparseresult-bdc9de7bd8602bf1.md) · [官网](https://help.aliyun.com/zh/model-studio/api-dianjin-2024-06-28-getparseresult)
- [ReIndex - 重建索引](../../raw/_short/api-dianjin-2024-06-28-reindex-15ae475eaeb9f921.md) · [官网](https://help.aliyun.com/zh/model-studio/api-dianjin-2024-06-28-reindex)
- [UpdateLibrary - 更新文档库](../../raw/_short/api-dianjin-2024-06-28-updatelibrary-ca4fa6020b3343e7.md) · [官网](https://help.aliyun.com/zh/model-studio/api-dianjin-2024-06-28-updatelibrary)
- [RunLibraryChatGeneration - 文档库会话生成](../../raw/_short/api-dianjin-2024-06-28-runlibrarychatgeneration-aa6a43f9039346d0.md) · [官网](https://help.aliyun.com/zh/model-studio/api-dianjin-2024-06-28-runlibrarychatgeneration)
- [DeleteLibrary - 删除文档库](../../raw/_short/api-dianjin-2024-06-28-deletelibrary-5b704daaf5dc6eab.md) · [官网](https://help.aliyun.com/zh/model-studio/api-dianjin-2024-06-28-deletelibrary)
- [GetHistoryListByBizType - 根据业务类型获取对话历史记录](../../raw/_short/api-dianjin-2024-06-28-gethistorylistbybiztype-37e128c2a4d84a3d.md) · [官网](https://help.aliyun.com/zh/model-studio/api-dianjin-2024-06-28-gethistorylistbybiztype)
- [InvokePlugin - 调用插件](../../raw/_short/api-dianjin-2024-06-28-invokeplugin-0b57a6f398ea03af.md) · [官网](https://help.aliyun.com/zh/model-studio/api-dianjin-2024-06-28-invokeplugin)
- [EndToEndRealTimeDialog - 语音实时对话](../../raw/_short/api-dianjin-2024-06-28-endtoendrealtimedialog-789616a9d974ef61.md) · [官网](https://help.aliyun.com/zh/model-studio/api-dianjin-2024-06-28-endtoendrealtimedialog)
- [平台能力-应用](../../raw/_short/api-dianjin-2024-06-28-dir-platform-capabilities-0c97405296f45b8f.md) · [官网](https://help.aliyun.com/zh/model-studio/api-dianjin-2024-06-28-dir-platform-capabilities-application)
- [RunDialogAnalysis - 会话分析结果生成](../../raw/_short/api-dianjin-2024-06-28-rundialoganalysis-9d097046c0901d7d.md) · [官网](https://help.aliyun.com/zh/model-studio/api-dianjin-2024-06-28-rundialoganalysis)
- [RunAgent - 运行智能体](../../raw/_short/api-dianjin-2024-06-28-runagent-291ba01f8150decb.md) · [官网](https://help.aliyun.com/zh/model-studio/api-dianjin-2024-06-28-runagent)
- [CreateDialog - 创建外呼会话](../../raw/_short/api-dianjin-2024-06-28-createdialog-4f1b6f52d296cff3.md) · [官网](https://help.aliyun.com/zh/model-studio/api-dianjin-2024-06-28-createdialog)
- [RealTimeDialog](../../raw/_short/api-dianjin-2024-06-28-realtimedialog-6e1584e95bab923f.md) · [官网](https://help.aliyun.com/zh/model-studio/api-dianjin-2024-06-28-realtimedialog)
- [RealtimeDialogAssist - 实时会话辅助](../../raw/_short/api-dianjin-2024-06-28-realtimedialogassist-b7d92807b0722c04.md) · [官网](https://help.aliyun.com/zh/model-studio/api-dianjin-2024-06-28-realtimedialogassist)
- [GetDialogDetail](../../raw/_short/api-dianjin-2024-06-28-getdialogdetail-afae609741520f70.md) · [官网](https://help.aliyun.com/zh/model-studio/api-dianjin-2024-06-28-getdialogdetail)
- [GetDialogLog - 获取对话日志](../../raw/_short/api-dianjin-2024-06-28-getdialoglog-4c2258166af0cd02.md) · [官网](https://help.aliyun.com/zh/model-studio/api-dianjin-2024-06-28-getdialoglog)
- [CreateDialogAnalysisTask - 创建会话分析任务](../../raw/_short/api-dianjin-2024-06-28-createdialoganalysistask-ef74d145582f87ee.md) · [官网](https://help.aliyun.com/zh/model-studio/api-dianjin-2024-06-28-createdialoganalysistask)
- [GetDialogAnalysisResult - 获取会话分析结果](../../raw/_short/api-dianjin-2024-06-28-getdialoganalysisresult-707cee4927aefc3f.md) · [官网](https://help.aliyun.com/zh/model-studio/api-dianjin-2024-06-28-getdialoganalysisresult)
- [RebuildTask - 重建任务](../../raw/_short/api-dianjin-2024-06-28-rebuildtask-261efcb12afc4125.md) · [官网](https://help.aliyun.com/zh/model-studio/api-dianjin-2024-06-28-rebuildtask)
- [GetTaskStatus - 获取任务状态](../../raw/_short/api-dianjin-2024-06-28-gettaskstatus-8e77d88df65964dc.md) · [官网](https://help.aliyun.com/zh/model-studio/api-dianjin-2024-06-28-gettaskstatus)
- [EvictTask - 取消任务](../../raw/_short/api-dianjin-2024-06-28-evicttask-9c7fbb21a4f0a49d.md) · [官网](https://help.aliyun.com/zh/model-studio/api-dianjin-2024-06-28-evicttask)
- [CreateAnnualDocSummaryTask - 创建按年份总结文档任务](../../raw/_short/api-dianjin-2024-06-28-createannualdocsummarytas-d0858b7a68f1501d.md) · [官网](https://help.aliyun.com/zh/model-studio/api-dianjin-2024-06-28-createannualdocsummarytask)
- [CreateDocsSummaryTask - 创建多文档总结任务](../../raw/_short/api-dianjin-2024-06-28-createdocssummarytask-4ee1b4b147537c6e.md) · [官网](https://help.aliyun.com/zh/model-studio/api-dianjin-2024-06-28-createdocssummarytask)
- [CreatePdfTranslateTask - 创建pdf文档翻译任务](../../raw/_short/api-dianjin-2024-06-28-createpdftranslatetask-f9276660d23e2fd5.md) · [官网](https://help.aliyun.com/zh/model-studio/api-dianjin-2024-06-28-createpdftranslatetask)
- [CreateFinReportSummaryTask - 创建财报总结任务](../../raw/_short/api-dianjin-2024-06-28-createfinreportsummarytas-5a84417ddeb394e2.md) · [官网](https://help.aliyun.com/zh/model-studio/api-dianjin-2024-06-28-createfinreportsummarytask)
- [GetSummaryTaskResult - 获取财报总结任务结果](../../raw/_short/api-dianjin-2024-06-28-getsummarytaskresult-0ce802b1fbb0f4a2.md) · [官网](https://help.aliyun.com/zh/model-studio/api-dianjin-2024-06-28-getsummarytaskresult)
- [GetTaskResult - 获取结果](../../raw/_short/api-dianjin-2024-06-28-gettaskresult-6d86ccbb347639e9.md) · [官网](https://help.aliyun.com/zh/model-studio/api-dianjin-2024-06-28-gettaskresult)
- [CreateQualityCheckTask - 创建质检任务](../../raw/_short/api-dianjin-2024-06-28-createqualitychecktask-7e856435445fc73e.md) · [官网](https://help.aliyun.com/zh/model-studio/api-dianjin-2024-06-28-createqualitychecktask)
- [GetQualityCheckTaskResult - 获取质检结果](../../raw/_short/api-dianjin-2024-06-28-getqualitychecktaskresult-fbfd65435be19a3a.md) · [官网](https://help.aliyun.com/zh/model-studio/api-dianjin-2024-06-28-getqualitychecktaskresult)
- [RecognizeIntention - 意图识别](../../raw/_short/api-dianjin-2024-06-28-recognizeintention-b7ec3836a14da8fd.md) · [官网](https://help.aliyun.com/zh/model-studio/api-dianjin-2024-06-28-recognizeintention)
- [UpdateQaLibrary - 更新QA问答库](../../raw/_short/api-dianjin-2024-06-28-updateqalibrary-1113de843f1bd0b6.md) · [官网](https://help.aliyun.com/zh/model-studio/api-dianjin-2024-06-28-updateqalibrary)
- [GenDocQaResult - 根据文档解析问答QA](../../raw/_short/api-dianjin-2024-06-28-gendocqaresult-861ddce81b5e38cd.md) · [官网](https://help.aliyun.com/zh/model-studio/api-dianjin-2024-06-28-gendocqaresult)
- [SubmitChatQuestion - 提交问题列表](../../raw/_short/api-dianjin-2024-06-28-submitchatquestion-015f8f190d5889df.md) · [官网](https://help.aliyun.com/zh/model-studio/api-dianjin-2024-06-28-submitchatquestion)
- [GetChatQuestionResp - 获取问答结果](../../raw/_short/api-dianjin-2024-06-28-getchatquestionresp-af6e2e087efc2119.md) · [官网](https://help.aliyun.com/zh/model-studio/api-dianjin-2024-06-28-getchatquestionresp)
- [RunChatResultGeneration - 对话结果生成](../../raw/_short/api-dianjin-2024-06-28-runchatresultgeneration-f618282b43943c42.md) · [官网](https://help.aliyun.com/zh/model-studio/api-dianjin-2024-06-28-runchatresultgeneration)
- [其他](../../raw/_short/api-dianjin-2024-06-28-dir-other-00eb1ad483361d3d.md) · [官网](https://help.aliyun.com/zh/model-studio/api-dianjin-2024-06-28-dir-other)
- [DashscopeAsyncTaskFinishEvent - Dashscope异步任务完成回调事件](../../raw/_short/api-dianjin-2024-06-28-dashscopeasynctaskfinishe-177ccb24aa56105f.md) · [官网](https://help.aliyun.com/zh/model-studio/api-dianjin-2024-06-28-dashscopeasynctaskfinishevent)
- [版本说明](../../raw/_short/api-dianjin-2024-06-28-changeset-fc41cc5113c8089e.md) · [官网](https://help.aliyun.com/zh/model-studio/api-dianjin-2024-06-28-changeset)


