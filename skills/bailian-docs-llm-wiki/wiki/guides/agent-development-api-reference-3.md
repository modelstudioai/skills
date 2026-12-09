# agent development api reference 3

通义点金（DianJin）是百炼平台面向金融场景的智能体开发服务，提供文档库管理、智能体运行、实时会话及异步任务等 API 能力。本文档汇总 `DianJin/2024-06-28` 版本 OpenAPI 的核心接口、关键参数及使用约束，帮助开发者快速集成。所有接口采用 ROA 签名风格，当前仅部署于华北2（北京）地域。

## 服务接入与认证

### 接入地址

| 网络类型 | 接入地址 |
|---------|---------|
| 公网 | `dianjin.cn-beijing.aliyuncs.com` |
| VPC | `dianjin-vpc.cn-beijing.aliyuncs.com` |

详见 [服务接入点](../../raw/_short/api-dianjin-2024-06-28-endpoint-bdaa6c8d899dc0c1.md)。

### 认证方式

- 使用阿里云 AccessKey 进行 ROA 签名认证。建议创建 RAM 用户并按最小权限原则配置策略，避免直接使用主账号 AK。
- 官方提供多语言 SDK（Java、Python、Go 等），可通过 [SDK 下载页](https://api.aliyun.com/api-tools/sdk/DianJin?version=2024-06-28) 获取。
- 自签名对接复杂度高（约 5 个工作日），建议通过钉钉群（147535001692）获取技术支持。

### 前提条件

所有接口调用前需满足：
1. 已开通阿里云百炼服务和通义点金服务。
2. 获取 `workspaceId`（业务空间标识）。

完整 API 列表参见 [API概览](../../raw/_short/api-dianjin-2024-06-28-overview-f10a51c692c81d9e.md)。

## API 功能分类

接口按功能分为三大类：**平台能力-文档库**、**平台能力-应用**、**其他**。

### 文档库管理

文档库用于隔离文档和索引信息，支持自定义向量索引与文本索引。核心接口如下：

| 接口 | HTTP 方法 | 路径 | 说明 |
|------|----------|------|------|
| CreateLibrary | POST | `/{workspaceId}/api/library/create` | 创建文档库 |
| GetLibraryList | GET | `/{workspaceId}/api/library/list` | 分页获取文档库列表，支持关键词搜索 |
| GetLibrary | GET | `/{workspaceId}/api/library/get` | 获取文档库详情及索引配置 |
| UpdateLibrary | PUT | `/{workspaceId}/api/library/update` | 更新名称、描述、索引配置 |
| DeleteLibrary | DELETE | `/{workspaceId}/api/library/delete` | **删除文档库及其所有关联文档** |
| UploadDocument | POST | `/{workspaceId}/api/library/document/upload` | 上传文档，自动解析、分块、建索引 |
| RecallDocument | POST | `/{workspaceId}/api/library/recallDocument` | 基于文本召回文档块，支持元信息过滤 |
| RunLibraryChatGeneration | POST | `/{workspaceId}/api/run/library/chat/generation` | 文档库问答生成（RAG） |

> **注意**：`DeleteLibrary` 会级联删除文档库下所有文档，操作不可逆，请在调用前确认。

#### 文档上传限制

根据 [UploadDocument - 上传文档](../../raw/_short/api-dianjin-2024-06-28-uploaddocument-748599774e1f9b34.md)：

- **支持格式**：pdf、doc、docx、markdown、ppt、pptx
- **文件大小上限**：100MB
- 可通过 `data` 字段传入 JSON 格式的元数据，用于后续召回时的筛选

#### 文档召回关键参数

`RecallDocument` 支持以下能力：
- 设置召回文档块数量（topK）
- 按元信息条件过滤
- 可选是否进行文档块补全

#### 文档库问答生成

`RunLibraryChatGeneration` 支持的增强选项：
- `enableFollowUp`：多轮增强
- `enableMultiQuery`：query 拆分
- `docIdList`：限定检索范围的文档 ID 列表

### 智能体与会话

| 接口 | HTTP 方法 | 路径 | 说明 |
|------|----------|------|------|
| RunAgent | POST | `/{workspaceId}/api/bot/thread/run` | 运行智能体，支持流式/非流式 |
| CreateDialog | POST | `/{workspaceId}/api/virtualHuman/dialog/create` | 创建外呼会话 |
| RealTimeDialog | POST | `/{workspaceId}/api/realtime/dialog/chat` | 实时会话（需先 CreateDialog） |
| RealtimeDialogAssist | POST | `/{workspaceId}/api/realtime/dialog/assist` | 实时会话辅助，返回意图/标签/SOP |
| EndToEndRealTimeDialog | GET (WebSocket) | `/{workspaceId}/ws/realtime/dialog` | 端到端语音实时对话 |

#### RunAgent 关键参数

根据 [RunAgent - 运行智能体](../../raw/_short/api-dianjin-2024-06-28-runagent-291ba01f8150decb.md)：

| 参数 | 类型 | 必填 | 说明 |
|------|------|------|------|
| botId | string | 是 | 智能体 ID |
| userContent | string | 是 | 用户输入 |
| modelId | string | 否 | 模型 ID（如 `qwen-plus`），为空时从智能体配置读取 |
| threadId | string | 否 | 会话 ID，为空时新建会话 |
| stream | boolean | 否 | 是否流式返回 |

#### 语音实时对话

`EndToEndRealTimeDialog` 通过 WebSocket 协议实现语音转写、意图识别和话术合成：
- **ASR 模型**：默认 `nls-base`，支持 `paraformer-realtime-v2`、`paraformer-realtime-8k-v2`
- **TTS 模型**：默认 `nls-base`，支持 `cosyvoice-v2`

> **注意**：`RealtimeDialogAssist` 与 `RealTimeDialog` 功能不同——前者可返回多个意图、标签和 SOP 流程，但**不支持流式返回**；后者支持流式。两者均需先通过 `CreateDialog` 创建会话。

### 异步任务

适用于耗时较长的批量处理场景，采用提交-轮询模式：

| 接口 | 路径 | 说明 |
|------|------|------|
| CreateDocsSummaryTask | `POST /{workspaceId}/api/task/summary/docs` | 多文档总结 |
| CreatePdfTranslateTask | `POST /{workspaceId}/api/task/pdfTranslate` | PDF 翻译（异步） |
| CreateDialogAnalysisTask | `POST /{workspaceId}/api/virtualHuman/dialog/analysis/submit` | 会话分析 |
| GetTaskStatus | `GET /{workspaceId}/api/task/status` | 查询任务状态 |
| RebuildTask | `POST /{workspaceId}/api/task/rebuild` | 重建已完成/失败的任务 |
| EvictTask | `POST /{workspaceId}/api/task/evict` | 取消任务 |

#### 任务状态枚举

`GetTaskStatus` 返回的 `data` 字段取值：

| 状态值 | 含义 |
|--------|------|
| `pending` | 排队中 |
| `running` | 运行中 |
| `success` | 成功 |
| `error` | 失败 |
| `evict` | 被取消 |
| `invalid` | 参数/依赖资源不可用 |

> **注意**：`RebuildTask` 仅对已完成或已失败的任务有效，队列中（pending）或执行中（running）的任务不可重建。

#### 会话分析结果获取

`GetDialogAnalysisResult` 有两种返回模式：
- `useUrl=true`（默认）：返回 OSS 链接（有效期 1 小时），最多支持 1000 个会话
- `useUrl=false`：直接返回分析结果，最多支持 10 个会话

### 其他辅助接口

| 接口 | 说明 |
|------|------|
| GetAppConfig | 获取应用配置（含 embedding 类型列表） |
| InvokePlugin | 调用插件，传入 pluginId 和 params |
| GetHistoryListByBizType | 按业务类型获取对话历史（LlmChat / LibraryChat） |
| GetDocumentUrl | 获取文档下载链接（有效期 1 小时） |
| PreviewDocument | 预览文档，获取类型、标题等信息 |
| GetParseResult | 查询文档解析状态及结果 |
| ReIndex | 对指定文档重新解析、分块、建索引 |

## 通用约定

### 请求路径规范

所有 REST 接口路径均以 `/{workspaceId}/` 开头，`workspaceId` 为必填路径参数。

### 返回结构

标准返回体包含以下公共字段：

```json
{
  "success": true,
  "errCode": "0",
  "message": "ok",
  "requestId": "xxx",
  "cost": 0,
  "data": {},
  "time": "2024-01-01 00:00:00"
}
```

### RAM 授权

每个接口对应一个 `dianjin:<ActionName>` 权限点，当前所有接口的资源类型均为"全部资源"（`*`），不支持资源级授权。配置 RAM 策略时在 `Action` 元素中指定即可。

### 计费提醒

涉及文档解析、索引构建、智能体运行、会话分析、PDF 翻译等操作的接口均会产生费用，调用前请确认已了解通义点金的计费方式。

## 来源文档

- [API概览](../../raw/_short/api-dianjin-2024-06-28-overview-f10a51c692c81d9e.md) · [官网](https://help.aliyun.com/zh/model-studio/api-dianjin-2024-06-28-overview)
- [API参考](../../raw/application-user-guide/agent-development/application-gallery/tongyi-dianjin/api-reference-3.md) · [官网](https://help.aliyun.com/zh/model-studio/api-reference-3)
- [服务接入点](../../raw/_short/api-dianjin-2024-06-28-endpoint-bdaa6c8d899dc0c1.md) · [官网](https://help.aliyun.com/zh/model-studio/api-dianjin-2024-06-28-endpoint)
- [API目录](../../raw/_short/api-dianjin-2024-06-28-dir-a0f55549fe1a0d87.md) · [官网](https://help.aliyun.com/zh/model-studio/api-dianjin-2024-06-28-dir)
- [平台能力-文档库](../../raw/_short/api-dianjin-2024-06-28-dir-platform-capabilities-394f0efc3033bb07.md) · [官网](https://help.aliyun.com/zh/model-studio/api-dianjin-2024-06-28-dir-platform-capabilities-document-library)
- [UpdateDocumentChunk - 更新文档块内容](../../raw/_short/api-dianjin-2024-06-28-updatedocumentchunk-95f1a29a25b7c6b4.md) · [官网](https://help.aliyun.com/zh/model-studio/api-dianjin-2024-06-28-updatedocumentchunk)
- [CreateLibrary - 创建文档库](../../raw/_short/api-dianjin-2024-06-28-createlibrary-fe96c03f278c21a9.md) · [官网](https://help.aliyun.com/zh/model-studio/api-dianjin-2024-06-28-createlibrary)
- [GetLibraryList - 获取文档库列表](../../raw/_short/api-dianjin-2024-06-28-getlibrarylist-d4c0f01c6da10135.md) · [官网](https://help.aliyun.com/zh/model-studio/api-dianjin-2024-06-28-getlibrarylist)
- [GetLibrary - 获取文档库详情](../../raw/_short/api-dianjin-2024-06-28-getlibrary-4e60718f81cf43ec.md) · [官网](https://help.aliyun.com/zh/model-studio/api-dianjin-2024-06-28-getlibrary)
- [UploadDocument - 上传文档](../../raw/_short/api-dianjin-2024-06-28-uploaddocument-748599774e1f9b34.md) · [官网](https://help.aliyun.com/zh/model-studio/api-dianjin-2024-06-28-uploaddocument)
- [GetDocumentUrl - 获取文档的下载链接](../../raw/_short/api-dianjin-2024-06-28-getdocumenturl-177de44f49163647.md) · [官网](https://help.aliyun.com/zh/model-studio/api-dianjin-2024-06-28-getdocumenturl)
- [PreviewDocument - 预览文档](../../raw/_short/api-dianjin-2024-06-28-previewdocument-7cc9b2e89958a89a.md) · [官网](https://help.aliyun.com/zh/model-studio/api-dianjin-2024-06-28-previewdocument)
- [GetFilterDocumentList - 按元信息过滤查询文档列表](../../raw/_short/api-dianjin-2024-06-28-getfilterdocumentlist-10c5255d093607e7.md) · [官网](https://help.aliyun.com/zh/model-studio/api-dianjin-2024-06-28-getfilterdocumentlist)
- [GetDocumentList - 获取文档列表](../../raw/_short/api-dianjin-2024-06-28-getdocumentlist-97cc9f04612aafd3.md) · [官网](https://help.aliyun.com/zh/model-studio/api-dianjin-2024-06-28-getdocumentlist)
- [DeleteDocument - 删除文档](../../raw/_short/api-dianjin-2024-06-28-deletedocument-1cac7eaaa8be4c82.md) · [官网](https://help.aliyun.com/zh/model-studio/api-dianjin-2024-06-28-deletedocument)
- [UpdateDocument - 更新文档](../../raw/_short/api-dianjin-2024-06-28-updatedocument-9b247eb074c12c6d.md) · [官网](https://help.aliyun.com/zh/model-studio/api-dianjin-2024-06-28-updatedocument)
- [CreatePredefinedDocument - 创建预定义文档](../../raw/_short/api-dianjin-2024-06-28-createpredefineddocument-87ec6835919ceb8a.md) · [官网](https://help.aliyun.com/zh/model-studio/api-dianjin-2024-06-28-createpredefineddocument)
- [GetDocumentChunkList - 获取文档块列表](../../raw/_short/api-dianjin-2024-06-28-getdocumentchunklist-fcc333a65326dc4b.md) · [官网](https://help.aliyun.com/zh/model-studio/api-dianjin-2024-06-28-getdocumentchunklist)
- [RecallDocument - 文档召回](../../raw/_short/api-dianjin-2024-06-28-recalldocument-fad6fb7e42441a58.md) · [官网](https://help.aliyun.com/zh/model-studio/api-dianjin-2024-06-28-recalldocument)
- [GetParseResult - 获取文档解析结果](../../raw/_short/api-dianjin-2024-06-28-getparseresult-bdc9de7bd8602bf1.md) · [官网](https://help.aliyun.com/zh/model-studio/api-dianjin-2024-06-28-getparseresult)
- [GetAppConfig - 获取配置信息](../../raw/_short/api-dianjin-2024-06-28-getappconfig-f485996c5592f58d.md) · [官网](https://help.aliyun.com/zh/model-studio/api-dianjin-2024-06-28-getappconfig)
- [ReIndex - 重建索引](../../raw/_short/api-dianjin-2024-06-28-reindex-15ae475eaeb9f921.md) · [官网](https://help.aliyun.com/zh/model-studio/api-dianjin-2024-06-28-reindex)
- [UpdateLibrary - 更新文档库](../../raw/_short/api-dianjin-2024-06-28-updatelibrary-ca4fa6020b3343e7.md) · [官网](https://help.aliyun.com/zh/model-studio/api-dianjin-2024-06-28-updatelibrary)
- [DeleteLibrary - 删除文档库](../../raw/_short/api-dianjin-2024-06-28-deletelibrary-5b704daaf5dc6eab.md) · [官网](https://help.aliyun.com/zh/model-studio/api-dianjin-2024-06-28-deletelibrary)
- [RunLibraryChatGeneration - 文档库会话生成](../../raw/_short/api-dianjin-2024-06-28-runlibrarychatgeneration-aa6a43f9039346d0.md) · [官网](https://help.aliyun.com/zh/model-studio/api-dianjin-2024-06-28-runlibrarychatgeneration)
- [GetHistoryListByBizType - 根据业务类型获取对话历史记录](../../raw/_short/api-dianjin-2024-06-28-gethistorylistbybiztype-37e128c2a4d84a3d.md) · [官网](https://help.aliyun.com/zh/model-studio/api-dianjin-2024-06-28-gethistorylistbybiztype)
- [平台能力-应用](../../raw/_short/api-dianjin-2024-06-28-dir-platform-capabilities-0c97405296f45b8f.md) · [官网](https://help.aliyun.com/zh/model-studio/api-dianjin-2024-06-28-dir-platform-capabilities-application)
- [InvokePlugin - 调用插件](../../raw/_short/api-dianjin-2024-06-28-invokeplugin-0b57a6f398ea03af.md) · [官网](https://help.aliyun.com/zh/model-studio/api-dianjin-2024-06-28-invokeplugin)
- [EndToEndRealTimeDialog - 语音实时对话](../../raw/_short/api-dianjin-2024-06-28-endtoendrealtimedialog-789616a9d974ef61.md) · [官网](https://help.aliyun.com/zh/model-studio/api-dianjin-2024-06-28-endtoendrealtimedialog)
- [RunAgent - 运行智能体](../../raw/_short/api-dianjin-2024-06-28-runagent-291ba01f8150decb.md) · [官网](https://help.aliyun.com/zh/model-studio/api-dianjin-2024-06-28-runagent)
- [RunDialogAnalysis - 会话分析结果生成](../../raw/_short/api-dianjin-2024-06-28-rundialoganalysis-9d097046c0901d7d.md) · [官网](https://help.aliyun.com/zh/model-studio/api-dianjin-2024-06-28-rundialoganalysis)
- [CreateDialog - 创建外呼会话](../../raw/_short/api-dianjin-2024-06-28-createdialog-4f1b6f52d296cff3.md) · [官网](https://help.aliyun.com/zh/model-studio/api-dianjin-2024-06-28-createdialog)
- [RealTimeDialog](../../raw/_short/api-dianjin-2024-06-28-realtimedialog-6e1584e95bab923f.md) · [官网](https://help.aliyun.com/zh/model-studio/api-dianjin-2024-06-28-realtimedialog)
- [RealtimeDialogAssist - 实时会话辅助](../../raw/_short/api-dianjin-2024-06-28-realtimedialogassist-b7d92807b0722c04.md) · [官网](https://help.aliyun.com/zh/model-studio/api-dianjin-2024-06-28-realtimedialogassist)
- [GetDialogDetail](../../raw/_short/api-dianjin-2024-06-28-getdialogdetail-afae609741520f70.md) · [官网](https://help.aliyun.com/zh/model-studio/api-dianjin-2024-06-28-getdialogdetail)
- [GetDialogLog - 获取对话日志](../../raw/_short/api-dianjin-2024-06-28-getdialoglog-4c2258166af0cd02.md) · [官网](https://help.aliyun.com/zh/model-studio/api-dianjin-2024-06-28-getdialoglog)
- [GetDialogAnalysisResult - 获取会话分析结果](../../raw/_short/api-dianjin-2024-06-28-getdialoganalysisresult-707cee4927aefc3f.md) · [官网](https://help.aliyun.com/zh/model-studio/api-dianjin-2024-06-28-getdialoganalysisresult)
- [CreateDialogAnalysisTask - 创建会话分析任务](../../raw/_short/api-dianjin-2024-06-28-createdialoganalysistask-ef74d145582f87ee.md) · [官网](https://help.aliyun.com/zh/model-studio/api-dianjin-2024-06-28-createdialoganalysistask)
- [RebuildTask - 重建任务](../../raw/_short/api-dianjin-2024-06-28-rebuildtask-261efcb12afc4125.md) · [官网](https://help.aliyun.com/zh/model-studio/api-dianjin-2024-06-28-rebuildtask)
- [GetTaskStatus - 获取任务状态](../../raw/_short/api-dianjin-2024-06-28-gettaskstatus-8e77d88df65964dc.md) · [官网](https://help.aliyun.com/zh/model-studio/api-dianjin-2024-06-28-gettaskstatus)
- [EvictTask - 取消任务](../../raw/_short/api-dianjin-2024-06-28-evicttask-9c7fbb21a4f0a49d.md) · [官网](https://help.aliyun.com/zh/model-studio/api-dianjin-2024-06-28-evicttask)
- [CreateDocsSummaryTask - 创建多文档总结任务](../../raw/_short/api-dianjin-2024-06-28-createdocssummarytask-4ee1b4b147537c6e.md) · [官网](https://help.aliyun.com/zh/model-studio/api-dianjin-2024-06-28-createdocssummarytask)
- [CreatePdfTranslateTask - 创建pdf文档翻译任务](../../raw/_short/api-dianjin-2024-06-28-createpdftranslatetask-f9276660d23e2fd5.md) · [官网](https://help.aliyun.com/zh/model-studio/api-dianjin-2024-06-28-createpdftranslatetask)
- [CreateAnnualDocSummaryTask - 创建按年份总结文档任务](../../raw/_short/api-dianjin-2024-06-28-createannualdocsummarytas-d0858b7a68f1501d.md) · [官网](https://help.aliyun.com/zh/model-studio/api-dianjin-2024-06-28-createannualdocsummarytask)
- [CreateFinReportSummaryTask - 创建财报总结任务](../../raw/_short/api-dianjin-2024-06-28-createfinreportsummarytas-5a84417ddeb394e2.md) · [官网](https://help.aliyun.com/zh/model-studio/api-dianjin-2024-06-28-createfinreportsummarytask)
- [GetSummaryTaskResult - 获取财报总结任务结果](../../raw/_short/api-dianjin-2024-06-28-getsummarytaskresult-0ce802b1fbb0f4a2.md) · [官网](https://help.aliyun.com/zh/model-studio/api-dianjin-2024-06-28-getsummarytaskresult)
- [GetTaskResult - 获取结果](../../raw/_short/api-dianjin-2024-06-28-gettaskresult-6d86ccbb347639e9.md) · [官网](https://help.aliyun.com/zh/model-studio/api-dianjin-2024-06-28-gettaskresult)
- [CreateQualityCheckTask - 创建质检任务](../../raw/_short/api-dianjin-2024-06-28-createqualitychecktask-7e856435445fc73e.md) · [官网](https://help.aliyun.com/zh/model-studio/api-dianjin-2024-06-28-createqualitychecktask)
- [GetQualityCheckTaskResult - 获取质检结果](../../raw/_short/api-dianjin-2024-06-28-getqualitychecktaskresult-fbfd65435be19a3a.md) · [官网](https://help.aliyun.com/zh/model-studio/api-dianjin-2024-06-28-getqualitychecktaskresult)
- [RecognizeIntention - 意图识别](../../raw/_short/api-dianjin-2024-06-28-recognizeintention-b7ec3836a14da8fd.md) · [官网](https://help.aliyun.com/zh/model-studio/api-dianjin-2024-06-28-recognizeintention)
- [UpdateQaLibrary - 更新QA问答库](../../raw/_short/api-dianjin-2024-06-28-updateqalibrary-1113de843f1bd0b6.md) · [官网](https://help.aliyun.com/zh/model-studio/api-dianjin-2024-06-28-updateqalibrary)
- [GenDocQaResult - 根据文档解析问答QA](../../raw/_short/api-dianjin-2024-06-28-gendocqaresult-861ddce81b5e38cd.md) · [官网](https://help.aliyun.com/zh/model-studio/api-dianjin-2024-06-28-gendocqaresult)
- [GetChatQuestionResp - 获取问答结果](../../raw/_short/api-dianjin-2024-06-28-getchatquestionresp-af6e2e087efc2119.md) · [官网](https://help.aliyun.com/zh/model-studio/api-dianjin-2024-06-28-getchatquestionresp)
- [SubmitChatQuestion - 提交问题列表](../../raw/_short/api-dianjin-2024-06-28-submitchatquestion-015f8f190d5889df.md) · [官网](https://help.aliyun.com/zh/model-studio/api-dianjin-2024-06-28-submitchatquestion)
- [其他](../../raw/_short/api-dianjin-2024-06-28-dir-other-00eb1ad483361d3d.md) · [官网](https://help.aliyun.com/zh/model-studio/api-dianjin-2024-06-28-dir-other)
- [RunChatResultGeneration - 对话结果生成](../../raw/_short/api-dianjin-2024-06-28-runchatresultgeneration-f618282b43943c42.md) · [官网](https://help.aliyun.com/zh/model-studio/api-dianjin-2024-06-28-runchatresultgeneration)
- [DashscopeAsyncTaskFinishEvent - Dashscope异步任务完成回调事件](../../raw/_short/api-dianjin-2024-06-28-dashscopeasynctaskfinishe-177ccb24aa56105f.md) · [官网](https://help.aliyun.com/zh/model-studio/api-dianjin-2024-06-28-dashscopeasynctaskfinishevent)
- [版本说明](../../raw/_short/api-dianjin-2024-06-28-changeset-fc41cc5113c8089e.md) · [官网](https://help.aliyun.com/zh/model-studio/api-dianjin-2024-06-28-changeset)
- [授权信息](../../raw/_short/api-dianjin-2024-06-28-ram-302673c899672f09.md) · [官网](https://help.aliyun.com/zh/model-studio/api-dianjin-2024-06-28-ram)


