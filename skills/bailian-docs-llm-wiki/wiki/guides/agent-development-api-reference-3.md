# agent development api reference 3

通义点金（DianJin）API 参考第三部分，涵盖 `DianJin/2024-06-28` 版本的完整 OpenAPI 接口体系。该 API 集提供文档库管理、智能体运行、实时对话、会话分析及异步任务管理等能力，采用 ROA 签名风格，支持多语言 SDK 调用。

## 服务接入与认证

### 接入地址

当前仅支持华北2（北京）地域：

| 网络类型 | 接入地址 |
|---------|---------|
| 公网 | `dianjin.cn-beijing.aliyuncs.com` |
| VPC | `dianjin-vpc.cn-beijing.aliyuncs.com` |

详见 [服务接入点](../../raw/_short/api-dianjin-2024-06-28-endpoint-bdaa6c8d899dc0c1.md)。

### 认证方式

- **推荐方式**：使用阿里云预置 SDK（Java / Python / Go 等），通过 AccessKey 自动完成签名。
- **自签名**：ROA 签名机制较复杂（约需 5 个工作日对接），建议通过钉钉群（147535001692）获取专家指导。
- **安全建议**：创建 RAM 用户并基于最小权限原则配置策略，避免直接使用主账号 AccessKey。

RAM 授权代码为 `dianjin`，授权粒度为操作级。权限策略结构及 Action 列表参见 [授权信息](../../raw/_short/api-dianjin-2024-06-28-ram-302673c899672f09.md)。

### 前提条件

所有接口均需满足：
1. 已开通阿里云百炼服务和通义点金服务
2. 获取到 `workspaceId`（业务空间标识）

## API 功能分类

根据 [API目录](../../raw/_short/api-dianjin-2024-06-28-dir-a0f55549fe1a0d87.md)，接口分为三大类：

### 一、平台能力 - 文档库

文档库用于隔离文档信息和索引信息，支持按类别进行自然语言检索。核心接口如下：

| 接口 | HTTP 方法 | 路径 | 说明 |
|------|-----------|------|------|
| CreateLibrary | POST | `/{workspaceId}/api/library/create` | 创建文档库，支持自定义向量索引和文本索引 |
| GetLibraryList | GET | `/{workspaceId}/api/library/list` | 分页获取文档库列表，支持关键词搜索 |
| GetLibrary | GET | `/{workspaceId}/api/library/get` | 获取文档库详细配置 |
| UpdateLibrary | PUT | `/{workspaceId}/api/library/update` | 更新名称、描述、索引配置 |
| DeleteLibrary | DELETE | `/{workspaceId}/api/library/delete` | 删除文档库及其所有关联文档 |
| UploadDocument | POST | `/{workspaceId}/api/library/document/upload` | 上传文档，自动解析、分块、构建索引 |
| RecallDocument | POST | `/{workspaceId}/api/library/recallDocument` | 根据文本召回文档块，支持元信息过滤 |
| RunLibraryChatGeneration | POST | `/{workspaceId}/api/run/library/chat/generation` | 文档库问答生成（RAG） |
| ReIndex | PUT | `/{workspaceId}/api/library/document/reIndex` | 重建指定文档的索引 |

#### 关键参数说明

**UploadDocument**：
- `fileName`（必填）：完整文件名含后缀，支持 pdf、doc、docx、markdown、ppt、pptx
- 文件大小限制：**100MB**
- `data`：文件元数据 JSON，可用于召回时的筛选条件

**RecallDocument**：
- `filters`：元信息过滤条件
- 可设置召回文档块数量
- 可选择是否进行文档块补全

**RunLibraryChatGeneration**：
- `enableFollowUp`：是否开启多轮增强
- `enableMultiQuery`：是否开启 query 拆分
- `docIdList`：限定检索的文档范围

详见 [CreateLibrary - 创建文档库](../../raw/_short/api-dianjin-2024-06-28-createlibrary-fe96c03f278c21a9.md) 和 [RecallDocument - 文档召回](../../raw/_short/api-dianjin-2024-06-28-recalldocument-fad6fb7e42441a58.md)。

### 二、平台能力 - 应用

#### 智能体运行

[RunAgent - 运行智能体](../../raw/_short/api-dianjin-2024-06-28-runagent-291ba01f8150decb.md) 支持流式和非流式两种模式：

```
POST /{workspaceId}/api/bot/thread/run
```

| 参数 | 类型 | 必填 | 说明 |
|------|------|------|------|
| botId | string | 是 | 智能体 ID |
| userContent | string | 是 | 用户输入 |
| modelId | string | 否 | 模型 ID（如 qwen-plus），为空时从智能体配置读取 |
| threadId | string | 否 | 会话 ID，为空时新建会话 |
| stream | boolean | 否 | 是否流式返回 |

#### 实时对话

| 接口 | 协议 | 说明 |
|------|------|------|
| EndToEndRealTimeDialog | WebSocket | 端到端语音实时对话，集成 ASR + 意图识别 + TTS |
| RealTimeDialog | HTTP POST | 文本实时会话（需先 CreateDialog） |
| RealtimeDialogAssist | HTTP POST | 实时会话辅助，返回意图、标签、SOP 流程（非流式） |

**EndToEndRealTimeDialog 支持的模型**：
- ASR：`paraformer-realtime-v2`、`paraformer-realtime-8k-v2`、`nls-base`（默认）
- TTS：`cosyvoice-v2`、`nls-base`（默认）

> **注意**：RealtimeDialogAssist 与 RealTimeDialog 的区别在于：会话辅助可返回多个意图、标签和 SOP 流程，但不支持流式返回；而 RealTimeDialog 支持流式但侧重单一对话交互。

#### 会话分析

典型工作流：
1. `CreateDialogAnalysisTask` — 提交分析任务
2. `GetTaskStatus` — 轮询任务状态
3. `GetDialogAnalysisResult` — 获取结果

`GetDialogAnalysisResult` 的 `useUrl` 参数影响返回容量：
- `useUrl=true`（默认）：返回 OSS URL，支持最多 **1000** 个会话
- `useUrl=false`：直接返回结果，仅支持最多 **10** 个会话

### 三、异步任务管理

| 接口 | 路径 | 说明 |
|------|------|------|
| GetTaskStatus | `GET /{workspaceId}/api/task/status` | 查询任务状态 |
| RebuildTask | `POST /{workspaceId}/api/task/rebuild` | 重建已完成/失败的任务 |
| EvictTask | `POST /{workspaceId}/api/task/evict` | 取消排队中或运行中的任务 |
| CreateDocsSummaryTask | `POST /{workspaceId}/api/task/summary/docs` | 创建多文档总结任务 |

任务状态枚举值：`pending`（排队中）、`running`（运行中）、`success`（成功）、`error`（失败）、`evict`（被取消）、`invalid`（资源不可用）。

> **注意**：RebuildTask 仅可对已完成或已失败的任务进行重建，队列中或执行中的任务不可重建。

## 通用请求规范

- **路径参数**：所有接口均以 `/{workspaceId}/` 开头
- **请求体**：POST/PUT 接口通过 JSON body 传参
- **分页**：列表接口统一使用 `page`（页码）+ `pageSize`（每页数量）
- **返回结构**：统一包含 `success`、`errCode`、`message`、`data`、`requestId`、`cost` 字段

## 限制与注意事项

1. **地域限制**：当前仅支持 `cn-beijing` 地域部署
2. **文件限制**：上传文档最大 100MB，支持格式为 pdf/doc/docx/markdown/ppt/pptx
3. **下载链接有效期**：GetDocumentUrl 返回的链接有效期为 **1 小时**
4. **删除不可逆**：DeleteLibrary 会删除文档库及其所有关联文档；DeleteDocument 后无法查看原始文档且无法召回
5. **计费提醒**：UploadDocument、CreatePredefinedDocument、ReIndex、RunAgent、RunDialogAnalysis、RealtimeDialogAssist、CreateDialogAnalysisTask、CreateDocsSummaryTask 等接口涉及计费，使用前请确认收费方式
6. **SDK 优先**：强烈建议使用官方 SDK 而非自签名，可通过 [OpenAPI Explorer](https://api.aliyun.com/api/DianJin/2024-06-28/) 在线调试并自动生成代码示例

## 来源文档

- [API概览](../../raw/_short/api-dianjin-2024-06-28-overview-f10a51c692c81d9e.md) · [官网](https://help.aliyun.com/zh/model-studio/api-dianjin-2024-06-28-overview)
- [API参考](../../raw/application-user-guide/agent-development/application-gallery/tongyi-dianjin/api-reference-3.md) · [官网](https://help.aliyun.com/zh/model-studio/api-reference-3)
- [服务接入点](../../raw/_short/api-dianjin-2024-06-28-endpoint-bdaa6c8d899dc0c1.md) · [官网](https://help.aliyun.com/zh/model-studio/api-dianjin-2024-06-28-endpoint)
- [授权信息](../../raw/_short/api-dianjin-2024-06-28-ram-302673c899672f09.md) · [官网](https://help.aliyun.com/zh/model-studio/api-dianjin-2024-06-28-ram)
- [API目录](../../raw/_short/api-dianjin-2024-06-28-dir-a0f55549fe1a0d87.md) · [官网](https://help.aliyun.com/zh/model-studio/api-dianjin-2024-06-28-dir)
- [平台能力-文档库](../../raw/_short/api-dianjin-2024-06-28-dir-platform-capabilities-394f0efc3033bb07.md) · [官网](https://help.aliyun.com/zh/model-studio/api-dianjin-2024-06-28-dir-platform-capabilities-document-library)
- [UpdateDocumentChunk - 更新文档块内容](../../raw/_short/api-dianjin-2024-06-28-updatedocumentchunk-95f1a29a25b7c6b4.md) · [官网](https://help.aliyun.com/zh/model-studio/api-dianjin-2024-06-28-updatedocumentchunk)
- [GetAppConfig - 获取配置信息](../../raw/_short/api-dianjin-2024-06-28-getappconfig-f485996c5592f58d.md) · [官网](https://help.aliyun.com/zh/model-studio/api-dianjin-2024-06-28-getappconfig)
- [CreateLibrary - 创建文档库](../../raw/_short/api-dianjin-2024-06-28-createlibrary-fe96c03f278c21a9.md) · [官网](https://help.aliyun.com/zh/model-studio/api-dianjin-2024-06-28-createlibrary)
- [GetLibraryList - 获取文档库列表](../../raw/_short/api-dianjin-2024-06-28-getlibrarylist-d4c0f01c6da10135.md) · [官网](https://help.aliyun.com/zh/model-studio/api-dianjin-2024-06-28-getlibrarylist)
- [UploadDocument - 上传文档](../../raw/_short/api-dianjin-2024-06-28-uploaddocument-748599774e1f9b34.md) · [官网](https://help.aliyun.com/zh/model-studio/api-dianjin-2024-06-28-uploaddocument)
- [GetLibrary - 获取文档库详情](../../raw/_short/api-dianjin-2024-06-28-getlibrary-4e60718f81cf43ec.md) · [官网](https://help.aliyun.com/zh/model-studio/api-dianjin-2024-06-28-getlibrary)
- [GetFilterDocumentList - 按元信息过滤查询文档列表](../../raw/_short/api-dianjin-2024-06-28-getfilterdocumentlist-10c5255d093607e7.md) · [官网](https://help.aliyun.com/zh/model-studio/api-dianjin-2024-06-28-getfilterdocumentlist)
- [GetDocumentUrl - 获取文档的下载链接](../../raw/_short/api-dianjin-2024-06-28-getdocumenturl-177de44f49163647.md) · [官网](https://help.aliyun.com/zh/model-studio/api-dianjin-2024-06-28-getdocumenturl)
- [PreviewDocument - 预览文档](../../raw/_short/api-dianjin-2024-06-28-previewdocument-7cc9b2e89958a89a.md) · [官网](https://help.aliyun.com/zh/model-studio/api-dianjin-2024-06-28-previewdocument)
- [GetDocumentList - 获取文档列表](../../raw/_short/api-dianjin-2024-06-28-getdocumentlist-97cc9f04612aafd3.md) · [官网](https://help.aliyun.com/zh/model-studio/api-dianjin-2024-06-28-getdocumentlist)
- [DeleteDocument - 删除文档](../../raw/_short/api-dianjin-2024-06-28-deletedocument-1cac7eaaa8be4c82.md) · [官网](https://help.aliyun.com/zh/model-studio/api-dianjin-2024-06-28-deletedocument)
- [UpdateDocument - 更新文档](../../raw/_short/api-dianjin-2024-06-28-updatedocument-9b247eb074c12c6d.md) · [官网](https://help.aliyun.com/zh/model-studio/api-dianjin-2024-06-28-updatedocument)
- [CreatePredefinedDocument - 创建预定义文档](../../raw/_short/api-dianjin-2024-06-28-createpredefineddocument-87ec6835919ceb8a.md) · [官网](https://help.aliyun.com/zh/model-studio/api-dianjin-2024-06-28-createpredefineddocument)
- [GetDocumentChunkList - 获取文档块列表](../../raw/_short/api-dianjin-2024-06-28-getdocumentchunklist-fcc333a65326dc4b.md) · [官网](https://help.aliyun.com/zh/model-studio/api-dianjin-2024-06-28-getdocumentchunklist)
- [RecallDocument - 文档召回](../../raw/_short/api-dianjin-2024-06-28-recalldocument-fad6fb7e42441a58.md) · [官网](https://help.aliyun.com/zh/model-studio/api-dianjin-2024-06-28-recalldocument)
- [GetParseResult - 获取文档解析结果](../../raw/_short/api-dianjin-2024-06-28-getparseresult-bdc9de7bd8602bf1.md) · [官网](https://help.aliyun.com/zh/model-studio/api-dianjin-2024-06-28-getparseresult)
- [UpdateLibrary - 更新文档库](../../raw/_short/api-dianjin-2024-06-28-updatelibrary-ca4fa6020b3343e7.md) · [官网](https://help.aliyun.com/zh/model-studio/api-dianjin-2024-06-28-updatelibrary)
- [ReIndex - 重建索引](../../raw/_short/api-dianjin-2024-06-28-reindex-15ae475eaeb9f921.md) · [官网](https://help.aliyun.com/zh/model-studio/api-dianjin-2024-06-28-reindex)
- [RunLibraryChatGeneration - 文档库会话生成](../../raw/_short/api-dianjin-2024-06-28-runlibrarychatgeneration-aa6a43f9039346d0.md) · [官网](https://help.aliyun.com/zh/model-studio/api-dianjin-2024-06-28-runlibrarychatgeneration)
- [DeleteLibrary - 删除文档库](../../raw/_short/api-dianjin-2024-06-28-deletelibrary-5b704daaf5dc6eab.md) · [官网](https://help.aliyun.com/zh/model-studio/api-dianjin-2024-06-28-deletelibrary)
- [GetHistoryListByBizType - 根据业务类型获取对话历史记录](../../raw/_short/api-dianjin-2024-06-28-gethistorylistbybiztype-37e128c2a4d84a3d.md) · [官网](https://help.aliyun.com/zh/model-studio/api-dianjin-2024-06-28-gethistorylistbybiztype)
- [平台能力-应用](../../raw/_short/api-dianjin-2024-06-28-dir-platform-capabilities-0c97405296f45b8f.md) · [官网](https://help.aliyun.com/zh/model-studio/api-dianjin-2024-06-28-dir-platform-capabilities-application)
- [InvokePlugin - 调用插件](../../raw/_short/api-dianjin-2024-06-28-invokeplugin-0b57a6f398ea03af.md) · [官网](https://help.aliyun.com/zh/model-studio/api-dianjin-2024-06-28-invokeplugin)
- [EndToEndRealTimeDialog - 语音实时对话](../../raw/_short/api-dianjin-2024-06-28-endtoendrealtimedialog-789616a9d974ef61.md) · [官网](https://help.aliyun.com/zh/model-studio/api-dianjin-2024-06-28-endtoendrealtimedialog)
- [RunDialogAnalysis - 会话分析结果生成](../../raw/_short/api-dianjin-2024-06-28-rundialoganalysis-9d097046c0901d7d.md) · [官网](https://help.aliyun.com/zh/model-studio/api-dianjin-2024-06-28-rundialoganalysis)
- [RunAgent - 运行智能体](../../raw/_short/api-dianjin-2024-06-28-runagent-291ba01f8150decb.md) · [官网](https://help.aliyun.com/zh/model-studio/api-dianjin-2024-06-28-runagent)
- [CreateDialog - 创建外呼会话](../../raw/_short/api-dianjin-2024-06-28-createdialog-4f1b6f52d296cff3.md) · [官网](https://help.aliyun.com/zh/model-studio/api-dianjin-2024-06-28-createdialog)
- [RealtimeDialogAssist - 实时会话辅助](../../raw/_short/api-dianjin-2024-06-28-realtimedialogassist-b7d92807b0722c04.md) · [官网](https://help.aliyun.com/zh/model-studio/api-dianjin-2024-06-28-realtimedialogassist)
- [RealTimeDialog](../../raw/_short/api-dianjin-2024-06-28-realtimedialog-6e1584e95bab923f.md) · [官网](https://help.aliyun.com/zh/model-studio/api-dianjin-2024-06-28-realtimedialog)
- [GetDialogDetail](../../raw/_short/api-dianjin-2024-06-28-getdialogdetail-afae609741520f70.md) · [官网](https://help.aliyun.com/zh/model-studio/api-dianjin-2024-06-28-getdialogdetail)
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
- [GetSummaryTaskResult - 获取财报总结任务结果](../../raw/_short/api-dianjin-2024-06-28-getsummarytaskresult-0ce802b1fbb0f4a2.md) · [官网](https://help.aliyun.com/zh/model-studio/api-dianjin-2024-06-28-getsummarytaskresult)
- [GetTaskResult - 获取结果](../../raw/_short/api-dianjin-2024-06-28-gettaskresult-6d86ccbb347639e9.md) · [官网](https://help.aliyun.com/zh/model-studio/api-dianjin-2024-06-28-gettaskresult)
- [CreateQualityCheckTask - 创建质检任务](../../raw/_short/api-dianjin-2024-06-28-createqualitychecktask-7e856435445fc73e.md) · [官网](https://help.aliyun.com/zh/model-studio/api-dianjin-2024-06-28-createqualitychecktask)
- [GetQualityCheckTaskResult - 获取质检结果](../../raw/_short/api-dianjin-2024-06-28-getqualitychecktaskresult-fbfd65435be19a3a.md) · [官网](https://help.aliyun.com/zh/model-studio/api-dianjin-2024-06-28-getqualitychecktaskresult)
- [GenDocQaResult - 根据文档解析问答QA](../../raw/_short/api-dianjin-2024-06-28-gendocqaresult-861ddce81b5e38cd.md) · [官网](https://help.aliyun.com/zh/model-studio/api-dianjin-2024-06-28-gendocqaresult)
- [UpdateQaLibrary - 更新QA问答库](../../raw/_short/api-dianjin-2024-06-28-updateqalibrary-1113de843f1bd0b6.md) · [官网](https://help.aliyun.com/zh/model-studio/api-dianjin-2024-06-28-updateqalibrary)
- [GetChatQuestionResp - 获取问答结果](../../raw/_short/api-dianjin-2024-06-28-getchatquestionresp-af6e2e087efc2119.md) · [官网](https://help.aliyun.com/zh/model-studio/api-dianjin-2024-06-28-getchatquestionresp)
- [RecognizeIntention - 意图识别](../../raw/_short/api-dianjin-2024-06-28-recognizeintention-b7ec3836a14da8fd.md) · [官网](https://help.aliyun.com/zh/model-studio/api-dianjin-2024-06-28-recognizeintention)
- [RunChatResultGeneration - 对话结果生成](../../raw/_short/api-dianjin-2024-06-28-runchatresultgeneration-f618282b43943c42.md) · [官网](https://help.aliyun.com/zh/model-studio/api-dianjin-2024-06-28-runchatresultgeneration)
- [其他](../../raw/_short/api-dianjin-2024-06-28-dir-other-00eb1ad483361d3d.md) · [官网](https://help.aliyun.com/zh/model-studio/api-dianjin-2024-06-28-dir-other)
- [DashscopeAsyncTaskFinishEvent - Dashscope异步任务完成回调事件](../../raw/_short/api-dianjin-2024-06-28-dashscopeasynctaskfinishe-177ccb24aa56105f.md) · [官网](https://help.aliyun.com/zh/model-studio/api-dianjin-2024-06-28-dashscopeasynctaskfinishevent)
- [版本说明](../../raw/_short/api-dianjin-2024-06-28-changeset-fc41cc5113c8089e.md) · [官网](https://help.aliyun.com/zh/model-studio/api-dianjin-2024-06-28-changeset)
- [SubmitChatQuestion - 提交问题列表](../../raw/_short/api-dianjin-2024-06-28-submitchatquestion-015f8f190d5889df.md) · [官网](https://help.aliyun.com/zh/model-studio/api-dianjin-2024-06-28-submitchatquestion)


