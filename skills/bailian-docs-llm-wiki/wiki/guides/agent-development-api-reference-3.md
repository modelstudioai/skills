# agent development api reference 3

本文档汇总通义点金（DianJin）`2024-06-28` 版本 OpenAPI 的接入方式、核心接口与关键参数，覆盖文档库管理、智能体运行、实时会话及异步任务四大能力模块。所有接口采用 ROA 签名风格，以 `workspaceId` 作为路径前缀进行业务空间隔离。开发者可通过官方多语言 SDK 快速集成，也可在 OpenAPI Explorer 中在线调试并自动生成代码示例。

## 接入准备

### 服务接入点

当前仅支持华北2（北京）地域，详见[服务接入点](../../raw/_short/api-dianjin-2024-06-28-endpoint-bdaa6c8d899dc0c1.md)：

| 地域 | 公网地址 | VPC 地址 |
|------|---------|----------|
| cn-beijing | `dianjin.cn-beijing.aliyuncs.com` | `dianjin-vpc.cn-beijing.aliyuncs.com` |

### 认证与授权

- **AccessKey**：调用前需准备阿里云 AccessKey。建议使用 RAM 用户并按最小权限原则配置策略，避免主账号 AK 泄露风险。
- **RAM 代码**：`dianjin`，授权粒度为操作级。每个 API 对应一个 Action（如 `dianjin:CreateLibrary`），资源类型均为"全部资源"。完整授权信息参见[授权信息](../../raw/_short/api-dianjin-2024-06-28-ram-302673c899672f09.md)。
- **SDK**：官方提供 Java、Python、Go 等多语言 SDK，可从 [API 概览](../../raw/_short/api-dianjin-2024-06-28-overview-f10a51c692c81d9e.md) 页面下载。自签名对接复杂度较高（约 5 个工作日），建议优先使用 SDK。

### 前提条件

所有接口均要求：
1. 已开通阿里云百炼服务和通义点金服务。
2. 已获取 `workspaceId`（业务空间标识，格式如 `llm-xxxxx`）。

## 核心接口一览

### 一、文档库管理

文档库用于隔离文档和索引信息，建议按业务类别创建多个文档库。

| 接口 | 方法 | 路径 | 说明 |
|------|------|------|------|
| CreateLibrary | POST | `/{workspaceId}/api/library/create` | 创建文档库，支持自定义向量索引和文本索引 |
| GetLibraryList | GET | `/{workspaceId}/api/library/list` | 分页获取文档库列表，支持关键词搜索 |
| GetLibrary | GET | `/{workspaceId}/api/library/get` | 获取文档库详情（名称、描述、索引配置） |
| UpdateLibrary | PUT | `/{workspaceId}/api/library/update` | 更新文档库名称、描述、索引配置 |
| DeleteLibrary | DELETE | `/{workspaceId}/api/library/delete` | ⚠️ 删除文档库及其关联的所有文档 |
| UploadDocument | POST | `/{workspaceId}/api/library/document/upload` | 上传文档，自动解析、分块、构建索引 |
| GetDocumentList | GET | `/{workspaceId}/api/library/listDocument` | 分页获取文档列表，支持按状态过滤 |
| GetFilterDocumentList | POST | `/{workspaceId}/api/library/filterDocument` | 按元信息条件过滤查询文档 |
| UpdateDocument | POST | `/{workspaceId}/api/library/document/updateDocument` | 更新文档标题、元数据 |
| DeleteDocument | POST | `/{workspaceId}/api/library/document/delete` | 删除文档（不可恢复，无法再召回） |
| CreatePredefinedDocument | POST | `/{workspaceId}/api/library/document/createPredefinedDocument` | 手动构建文档块（预定义文档） |
| GetDocumentChunkList | POST | `/{workspaceId}/api/library/getDocumentChunk` | 获取文档块列表 |
| UpdateDocumentChunk | PUT | `/{workspaceId}/api/library/updateDocumentChunk` | 更新文档块文本内容 |
| RecallDocument | POST | `/{workspaceId}/api/library/recallDocument` | 文档召回（语义检索 + 元信息过滤） |
| RunLibraryChatGeneration | POST | `/{workspaceId}/api/run/library/chat/generation` | 基于文档库的 RAG 问答生成 |
| GetParseResult | POST | `/{workspaceId}/api/library/document/getParseResult` | 查询文档解析状态与结果 |
| ReIndex | PUT | `/{workspaceId}/api/library/document/reIndex` | 重建索引（重新解析、分块、建索引） |
| GetDocumentUrl | GET | `/{workspaceId}/api/library/document/url` | 获取文档下载链接（有效期 1 小时） |
| PreviewDocument | GET | `/{workspaceId}/api/library/document/preview` | 预览文档（返回下载链接、类型、标题） |

### 二、智能体与应用

| 接口 | 方法 | 路径 | 说明 |
|------|------|------|------|
| RunAgent | POST | `/{workspaceId}/api/bot/thread/run` | 运行智能体，支持流式/非流式 |
| InvokePlugin | POST | `/{workspaceId}/api/plugin/invoke` | 调用插件并获取返回结果 |
| GetAppConfig | GET | `/{workspaceId}/api/app/config` | 获取应用配置（embedding 类型等） |
| GetHistoryListByBizType | GET | `/{workspaceId}/api/history/list` | 按业务类型获取对话历史 |

### 三、实时会话

| 接口 | 方法 | 路径 | 说明 |
|------|------|------|------|
| CreateDialog | POST | `/{workspaceId}/api/virtualHuman/dialog/create` | 创建外呼会话 |
| RealTimeDialog | POST | `/{workspaceId}/api/realtime/dialog/chat` | 实时会话（流式） |
| RealtimeDialogAssist | POST | `/{workspaceId}/api/realtime/dialog/assist` | 实时会话辅助（非流式，返回意图/标签/SOP） |
| EndToEndRealTimeDialog | WebSocket | `/{workspaceId}/ws/realtime/dialog` | 端到端语音实时对话（ASR + 意图识别 + TTS） |
| GetDialogDetail | GET | `/{workspaceId}/api/virtualHuman/dialog/detail` | 获取会话详情 |
| GetDialogLog | POST | `/{workspaceId}/api/dialog/log` | 获取对话日志及意图分析 |
| RunDialogAnalysis | POST | `/{workspaceId}/api/virtualHuman/dialog/stream/analysis` | 流式获取会话分析结果 |
| CreateDialogAnalysisTask | POST | `/{workspaceId}/api/virtualHuman/dialog/analysis/submit` | 创建会话分析任务 |
| GetDialogAnalysisResult | POST | `/{workspaceId}/api/virtualHuman/dialog/analysis` | 批量获取会话分析结果 |

### 四、异步任务管理

| 接口 | 方法 | 路径 | 说明 |
|------|------|------|------|
| CreateDocsSummaryTask | POST | `/{workspaceId}/api/task/summary/docs` | 创建多文档总结任务 |
| GetTaskStatus | GET | `/{workspaceId}/api/task/status` | 查询任务状态 |
| RebuildTask | POST | `/{workspaceId}/api/task/rebuild` | 重建已完成/失败的任务 |
| EvictTask | POST | `/{workspaceId}/api/task/evict` | 取消正在排队或执行中的任务 |

## 关键参数说明

### RunAgent 核心参数

```json
{
  "botId": "d6zxykawk9",       // 必填，智能体 ID
  "userContent": "你是谁",      // 必填，用户输入
  "modelId": "qwen-plus",      // 可选，为空时从智能体配置读取
  "threadId": "4vlag5ken3",    // 可选，为空时新建会话
  "stream": true               // 是否流式返回
}
```

### UploadDocument 文件限制

- 支持格式：`pdf`、`doc`、`docx`、`markdown`、`ppt`、`pptx`
- 文件大小上限：**100 MB**
- `data` 字段可传入 JSON 格式的元数据，用于召回时的筛选条件

### RecallDocument 召回参数

- `filters`：元信息过滤条件
- 可设置召回文档块数量（topK）
- 支持文档块补全选项

### RunLibraryChatGeneration 增强选项

| 参数 | 类型 | 说明 |
|------|------|------|
| `enableFollowUp` | boolean | 开启多轮增强 |
| `enableMultiQuery` | boolean | 开启 query 拆分 |
| `docIdList` | array | 限定召回的文档范围 |

### EndToEndRealTimeDialog 语音模型

| 参数 | 默认值 | 可选值 |
|------|--------|--------|
| `asrModelId` | nls-base | paraformer-realtime-v2、paraformer-realtime-8k-v2 |
| `ttsModelId` | nls-base | cosyvoice-v2 |

### GetTaskStatus 返回值枚举

| 状态值 | 含义 |
|--------|------|
| `pending` | 排队中 |
| `running` | 运行中 |
| `success` | 成功 |
| `error` | 失败 |
| `evict` | 被取消 |
| `invalid` | 参数/依赖资源不可用 |

### GetDialogAnalysisResult 批量限制

- `useUrl=true`（默认）：返回 OSS 链接（有效期 1 小时），最多支持 **1000** 个会话
- `useUrl=false`：直接返回分析结果，最多支持 **10** 个会话

## 使用方式

### SDK 调用（推荐）

1. 下载对应语言的 [DianJin SDK](https://api.aliyun.com/api-tools/sdk/DianJin?version=2024-06-28)。
2. 配置 AccessKey 和 Endpoint（`dianjin.cn-beijing.aliyuncs.com`）。
3. 构造请求对象，设置 `workspaceId` 和业务参数，调用对应方法。

### OpenAPI Explorer 调试

每个接口均可在 OpenAPI Explorer 中直接运行，免去签名计算。例如：
- [RunAgent 调试](https://api.aliyun.com/api/DianJin/2024-06-28/RunAgent)
- [CreateLibrary 调试](https://api.aliyun.com/api/DianJin/2024-06-28/CreateLibrary)

运行成功后可自动生成 SDK 代码示例。

### 典型工作流

```
1. CreateLibrary → 创建文档库
2. UploadDocument → 上传文档（自动解析建索引）
3. GetParseResult → 轮询解析状态
4. RecallDocument / RunLibraryChatGeneration → 检索或问答
5. RunAgent → 运行智能体进行多轮对话
```

## 限制与注意事项

> **注意**：`DeleteLibrary` 会级联删除文档库内所有文档及索引，操作不可逆。生产环境务必做好确认逻辑。

> **注意**：`RebuildTask` 仅对已完成或已失败的任务生效，队列中（pending）或执行中（running）的任务不可重建，需先调用 `EvictTask` 取消。

- **计费提醒**：`UploadDocument`、`CreatePredefinedDocument`、`ReIndex`、`RunAgent`、`RunDialogAnalysis`、`CreateDialogAnalysisTask`、`CreateDocsSummaryTask` 等接口涉及计费，调用前请确认已了解通义点金的收费方式。
- **下载链接时效**：`GetDocumentUrl` 和 `GetDialogAnalysisResult`（useUrl=true）返回的链接有效期均为 **1 小时**，过期需重新获取。
- **地域限制**：当前仅支持 `cn-beijing`，无其他地域接入点。
- **RealtimeDialogAssist 与 RealTimeDialog 的区别**：前者返回多个意图、标签和 SOP 流程但**不支持流式**；后者支持流式返回。两者均需先通过 `CreateDialog` 创建会话。
- **自签名对接**：ROA 签名机制较复杂，官方建议通过钉钉群（147535001692）获取专家指导，预计耗时约 5 个工作日。

## 来源文档

- [API参考](../../raw/application-user-guide/agent-development/application-gallery/tongyi-dianjin/api-reference-3.md) · [官网](https://help.aliyun.com/zh/model-studio/api-reference-3)
- [API概览](../../raw/_short/api-dianjin-2024-06-28-overview-f10a51c692c81d9e.md) · [官网](https://help.aliyun.com/zh/model-studio/api-dianjin-2024-06-28-overview)
- [服务接入点](../../raw/_short/api-dianjin-2024-06-28-endpoint-bdaa6c8d899dc0c1.md) · [官网](https://help.aliyun.com/zh/model-studio/api-dianjin-2024-06-28-endpoint)
- [API目录](../../raw/_short/api-dianjin-2024-06-28-dir-a0f55549fe1a0d87.md) · [官网](https://help.aliyun.com/zh/model-studio/api-dianjin-2024-06-28-dir)
- [授权信息](../../raw/_short/api-dianjin-2024-06-28-ram-302673c899672f09.md) · [官网](https://help.aliyun.com/zh/model-studio/api-dianjin-2024-06-28-ram)
- [平台能力-文档库](../../raw/_short/api-dianjin-2024-06-28-dir-platform-capabilities-394f0efc3033bb07.md) · [官网](https://help.aliyun.com/zh/model-studio/api-dianjin-2024-06-28-dir-platform-capabilities-document-library)
- [GetAppConfig - 获取配置信息](../../raw/_short/api-dianjin-2024-06-28-getappconfig-f485996c5592f58d.md) · [官网](https://help.aliyun.com/zh/model-studio/api-dianjin-2024-06-28-getappconfig)
- [UpdateDocumentChunk - 更新文档块内容](../../raw/_short/api-dianjin-2024-06-28-updatedocumentchunk-95f1a29a25b7c6b4.md) · [官网](https://help.aliyun.com/zh/model-studio/api-dianjin-2024-06-28-updatedocumentchunk)
- [CreateLibrary - 创建文档库](../../raw/_short/api-dianjin-2024-06-28-createlibrary-fe96c03f278c21a9.md) · [官网](https://help.aliyun.com/zh/model-studio/api-dianjin-2024-06-28-createlibrary)
- [UploadDocument - 上传文档](../../raw/_short/api-dianjin-2024-06-28-uploaddocument-748599774e1f9b34.md) · [官网](https://help.aliyun.com/zh/model-studio/api-dianjin-2024-06-28-uploaddocument)
- [GetLibrary - 获取文档库详情](../../raw/_short/api-dianjin-2024-06-28-getlibrary-4e60718f81cf43ec.md) · [官网](https://help.aliyun.com/zh/model-studio/api-dianjin-2024-06-28-getlibrary)
- [GetLibraryList - 获取文档库列表](../../raw/_short/api-dianjin-2024-06-28-getlibrarylist-d4c0f01c6da10135.md) · [官网](https://help.aliyun.com/zh/model-studio/api-dianjin-2024-06-28-getlibrarylist)
- [GetDocumentUrl - 获取文档的下载链接](../../raw/_short/api-dianjin-2024-06-28-getdocumenturl-177de44f49163647.md) · [官网](https://help.aliyun.com/zh/model-studio/api-dianjin-2024-06-28-getdocumenturl)
- [GetFilterDocumentList - 按元信息过滤查询文档列表](../../raw/_short/api-dianjin-2024-06-28-getfilterdocumentlist-10c5255d093607e7.md) · [官网](https://help.aliyun.com/zh/model-studio/api-dianjin-2024-06-28-getfilterdocumentlist)
- [PreviewDocument - 预览文档](../../raw/_short/api-dianjin-2024-06-28-previewdocument-7cc9b2e89958a89a.md) · [官网](https://help.aliyun.com/zh/model-studio/api-dianjin-2024-06-28-previewdocument)
- [GetDocumentList - 获取文档列表](../../raw/_short/api-dianjin-2024-06-28-getdocumentlist-97cc9f04612aafd3.md) · [官网](https://help.aliyun.com/zh/model-studio/api-dianjin-2024-06-28-getdocumentlist)
- [UpdateDocument - 更新文档](../../raw/_short/api-dianjin-2024-06-28-updatedocument-9b247eb074c12c6d.md) · [官网](https://help.aliyun.com/zh/model-studio/api-dianjin-2024-06-28-updatedocument)
- [DeleteDocument - 删除文档](../../raw/_short/api-dianjin-2024-06-28-deletedocument-1cac7eaaa8be4c82.md) · [官网](https://help.aliyun.com/zh/model-studio/api-dianjin-2024-06-28-deletedocument)
- [CreatePredefinedDocument - 创建预定义文档](../../raw/_short/api-dianjin-2024-06-28-createpredefineddocument-87ec6835919ceb8a.md) · [官网](https://help.aliyun.com/zh/model-studio/api-dianjin-2024-06-28-createpredefineddocument)
- [GetDocumentChunkList - 获取文档块列表](../../raw/_short/api-dianjin-2024-06-28-getdocumentchunklist-fcc333a65326dc4b.md) · [官网](https://help.aliyun.com/zh/model-studio/api-dianjin-2024-06-28-getdocumentchunklist)
- [RecallDocument - 文档召回](../../raw/_short/api-dianjin-2024-06-28-recalldocument-fad6fb7e42441a58.md) · [官网](https://help.aliyun.com/zh/model-studio/api-dianjin-2024-06-28-recalldocument)
- [GetParseResult - 获取文档解析结果](../../raw/_short/api-dianjin-2024-06-28-getparseresult-bdc9de7bd8602bf1.md) · [官网](https://help.aliyun.com/zh/model-studio/api-dianjin-2024-06-28-getparseresult)
- [ReIndex - 重建索引](../../raw/_short/api-dianjin-2024-06-28-reindex-15ae475eaeb9f921.md) · [官网](https://help.aliyun.com/zh/model-studio/api-dianjin-2024-06-28-reindex)
- [UpdateLibrary - 更新文档库](../../raw/_short/api-dianjin-2024-06-28-updatelibrary-ca4fa6020b3343e7.md) · [官网](https://help.aliyun.com/zh/model-studio/api-dianjin-2024-06-28-updatelibrary)
- [DeleteLibrary - 删除文档库](../../raw/_short/api-dianjin-2024-06-28-deletelibrary-5b704daaf5dc6eab.md) · [官网](https://help.aliyun.com/zh/model-studio/api-dianjin-2024-06-28-deletelibrary)
- [RunLibraryChatGeneration - 文档库会话生成](../../raw/_short/api-dianjin-2024-06-28-runlibrarychatgeneration-aa6a43f9039346d0.md) · [官网](https://help.aliyun.com/zh/model-studio/api-dianjin-2024-06-28-runlibrarychatgeneration)
- [GetHistoryListByBizType - 根据业务类型获取对话历史记录](../../raw/_short/api-dianjin-2024-06-28-gethistorylistbybiztype-37e128c2a4d84a3d.md) · [官网](https://help.aliyun.com/zh/model-studio/api-dianjin-2024-06-28-gethistorylistbybiztype)
- [InvokePlugin - 调用插件](../../raw/_short/api-dianjin-2024-06-28-invokeplugin-0b57a6f398ea03af.md) · [官网](https://help.aliyun.com/zh/model-studio/api-dianjin-2024-06-28-invokeplugin)
- [平台能力-应用](../../raw/_short/api-dianjin-2024-06-28-dir-platform-capabilities-0c97405296f45b8f.md) · [官网](https://help.aliyun.com/zh/model-studio/api-dianjin-2024-06-28-dir-platform-capabilities-application)
- [RunDialogAnalysis - 会话分析结果生成](../../raw/_short/api-dianjin-2024-06-28-rundialoganalysis-9d097046c0901d7d.md) · [官网](https://help.aliyun.com/zh/model-studio/api-dianjin-2024-06-28-rundialoganalysis)
- [EndToEndRealTimeDialog - 语音实时对话](../../raw/_short/api-dianjin-2024-06-28-endtoendrealtimedialog-789616a9d974ef61.md) · [官网](https://help.aliyun.com/zh/model-studio/api-dianjin-2024-06-28-endtoendrealtimedialog)
- [RunAgent - 运行智能体](../../raw/_short/api-dianjin-2024-06-28-runagent-291ba01f8150decb.md) · [官网](https://help.aliyun.com/zh/model-studio/api-dianjin-2024-06-28-runagent)
- [RealTimeDialog](../../raw/_short/api-dianjin-2024-06-28-realtimedialog-6e1584e95bab923f.md) · [官网](https://help.aliyun.com/zh/model-studio/api-dianjin-2024-06-28-realtimedialog)
- [CreateDialog - 创建外呼会话](../../raw/_short/api-dianjin-2024-06-28-createdialog-4f1b6f52d296cff3.md) · [官网](https://help.aliyun.com/zh/model-studio/api-dianjin-2024-06-28-createdialog)
- [GetDialogDetail](../../raw/_short/api-dianjin-2024-06-28-getdialogdetail-afae609741520f70.md) · [官网](https://help.aliyun.com/zh/model-studio/api-dianjin-2024-06-28-getdialogdetail)
- [RealtimeDialogAssist - 实时会话辅助](../../raw/_short/api-dianjin-2024-06-28-realtimedialogassist-b7d92807b0722c04.md) · [官网](https://help.aliyun.com/zh/model-studio/api-dianjin-2024-06-28-realtimedialogassist)
- [GetDialogLog - 获取对话日志](../../raw/_short/api-dianjin-2024-06-28-getdialoglog-4c2258166af0cd02.md) · [官网](https://help.aliyun.com/zh/model-studio/api-dianjin-2024-06-28-getdialoglog)
- [GetDialogAnalysisResult - 获取会话分析结果](../../raw/_short/api-dianjin-2024-06-28-getdialoganalysisresult-707cee4927aefc3f.md) · [官网](https://help.aliyun.com/zh/model-studio/api-dianjin-2024-06-28-getdialoganalysisresult)
- [CreateDialogAnalysisTask - 创建会话分析任务](../../raw/_short/api-dianjin-2024-06-28-createdialoganalysistask-ef74d145582f87ee.md) · [官网](https://help.aliyun.com/zh/model-studio/api-dianjin-2024-06-28-createdialoganalysistask)
- [RebuildTask - 重建任务](../../raw/_short/api-dianjin-2024-06-28-rebuildtask-261efcb12afc4125.md) · [官网](https://help.aliyun.com/zh/model-studio/api-dianjin-2024-06-28-rebuildtask)
- [EvictTask - 取消任务](../../raw/_short/api-dianjin-2024-06-28-evicttask-9c7fbb21a4f0a49d.md) · [官网](https://help.aliyun.com/zh/model-studio/api-dianjin-2024-06-28-evicttask)
- [GetTaskStatus - 获取任务状态](../../raw/_short/api-dianjin-2024-06-28-gettaskstatus-8e77d88df65964dc.md) · [官网](https://help.aliyun.com/zh/model-studio/api-dianjin-2024-06-28-gettaskstatus)
- [CreateDocsSummaryTask - 创建多文档总结任务](../../raw/_short/api-dianjin-2024-06-28-createdocssummarytask-4ee1b4b147537c6e.md) · [官网](https://help.aliyun.com/zh/model-studio/api-dianjin-2024-06-28-createdocssummarytask)
- [CreateAnnualDocSummaryTask - 创建按年份总结文档任务](../../raw/_short/api-dianjin-2024-06-28-createannualdocsummarytas-d0858b7a68f1501d.md) · [官网](https://help.aliyun.com/zh/model-studio/api-dianjin-2024-06-28-createannualdocsummarytask)
- [CreatePdfTranslateTask - 创建pdf文档翻译任务](../../raw/_short/api-dianjin-2024-06-28-createpdftranslatetask-f9276660d23e2fd5.md) · [官网](https://help.aliyun.com/zh/model-studio/api-dianjin-2024-06-28-createpdftranslatetask)
- [CreateFinReportSummaryTask - 创建财报总结任务](../../raw/_short/api-dianjin-2024-06-28-createfinreportsummarytas-5a84417ddeb394e2.md) · [官网](https://help.aliyun.com/zh/model-studio/api-dianjin-2024-06-28-createfinreportsummarytask)
- [GetTaskResult - 获取结果](../../raw/_short/api-dianjin-2024-06-28-gettaskresult-6d86ccbb347639e9.md) · [官网](https://help.aliyun.com/zh/model-studio/api-dianjin-2024-06-28-gettaskresult)
- [CreateQualityCheckTask - 创建质检任务](../../raw/_short/api-dianjin-2024-06-28-createqualitychecktask-7e856435445fc73e.md) · [官网](https://help.aliyun.com/zh/model-studio/api-dianjin-2024-06-28-createqualitychecktask)
- [GetSummaryTaskResult - 获取财报总结任务结果](../../raw/_short/api-dianjin-2024-06-28-getsummarytaskresult-0ce802b1fbb0f4a2.md) · [官网](https://help.aliyun.com/zh/model-studio/api-dianjin-2024-06-28-getsummarytaskresult)
- [GetQualityCheckTaskResult - 获取质检结果](../../raw/_short/api-dianjin-2024-06-28-getqualitychecktaskresult-fbfd65435be19a3a.md) · [官网](https://help.aliyun.com/zh/model-studio/api-dianjin-2024-06-28-getqualitychecktaskresult)
- [RecognizeIntention - 意图识别](../../raw/_short/api-dianjin-2024-06-28-recognizeintention-b7ec3836a14da8fd.md) · [官网](https://help.aliyun.com/zh/model-studio/api-dianjin-2024-06-28-recognizeintention)
- [GenDocQaResult - 根据文档解析问答QA](../../raw/_short/api-dianjin-2024-06-28-gendocqaresult-861ddce81b5e38cd.md) · [官网](https://help.aliyun.com/zh/model-studio/api-dianjin-2024-06-28-gendocqaresult)
- [SubmitChatQuestion - 提交问题列表](../../raw/_short/api-dianjin-2024-06-28-submitchatquestion-015f8f190d5889df.md) · [官网](https://help.aliyun.com/zh/model-studio/api-dianjin-2024-06-28-submitchatquestion)
- [GetChatQuestionResp - 获取问答结果](../../raw/_short/api-dianjin-2024-06-28-getchatquestionresp-af6e2e087efc2119.md) · [官网](https://help.aliyun.com/zh/model-studio/api-dianjin-2024-06-28-getchatquestionresp)
- [UpdateQaLibrary - 更新QA问答库](../../raw/_short/api-dianjin-2024-06-28-updateqalibrary-1113de843f1bd0b6.md) · [官网](https://help.aliyun.com/zh/model-studio/api-dianjin-2024-06-28-updateqalibrary)
- [RunChatResultGeneration - 对话结果生成](../../raw/_short/api-dianjin-2024-06-28-runchatresultgeneration-f618282b43943c42.md) · [官网](https://help.aliyun.com/zh/model-studio/api-dianjin-2024-06-28-runchatresultgeneration)
- [其他](../../raw/_short/api-dianjin-2024-06-28-dir-other-00eb1ad483361d3d.md) · [官网](https://help.aliyun.com/zh/model-studio/api-dianjin-2024-06-28-dir-other)
- [DashscopeAsyncTaskFinishEvent - Dashscope异步任务完成回调事件](../../raw/_short/api-dianjin-2024-06-28-dashscopeasynctaskfinishe-177ccb24aa56105f.md) · [官网](https://help.aliyun.com/zh/model-studio/api-dianjin-2024-06-28-dashscopeasynctaskfinishevent)
- [版本说明](../../raw/_short/api-dianjin-2024-06-28-changeset-fc41cc5113c8089e.md) · [官网](https://help.aliyun.com/zh/model-studio/api-dianjin-2024-06-28-changeset)


