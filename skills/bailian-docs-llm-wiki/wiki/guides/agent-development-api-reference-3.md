# agent development api reference 3

本页汇总通义点金（产品代号 `DianJin`，API 版本 `2024-06-28`）在百炼平台上的 OpenAPI 能力，包括文档库管理、文档解析与召回、智能体运行、实时语音/文本会话以及异步任务管理。所有接口采用 ROA 签名风格，路径统一以业务空间 `workspaceId` 作为前缀，通过阿里云 AccessKey 鉴权。本页给出接口清单、关键参数与调用约束，便于快速对接。

## 接入准备

- **前提条件**：已开通阿里云百炼服务与通义点金服务，并获取 `workspaceId`（形如 `llm-xxxxx`）。
- **签名风格**：ROA。官方提供多语言预置 SDK，建议直接使用；自签名对接复杂度高（官方估计约 5 个工作日），详见 [API概览](../../raw/_short/api-dianjin-2024-06-28-overview-f10a51c692c81d9e.md)。
- **调试**：每个接口均可在 OpenAPI Explorer（`https://api.aliyun.com/api/DianJin/2024-06-28/<ApiName>`）中直接运行并生成 SDK 示例代码。
- **凭证安全**：不要使用主账号 AccessKey，建议创建 RAM 用户并按最小权限原则授权。

### 服务接入点

| 地域 | 地域 ID | 公网接入地址 | VPC 接入地址 |
| --- | --- | --- | --- |
| 华北2（北京） | cn-beijing | `dianjin.cn-beijing.aliyuncs.com` | `dianjin-vpc.cn-beijing.aliyuncs.com` |

目前仅公布北京地域，详见 [服务接入点](../../raw/_short/api-dianjin-2024-06-28-endpoint-bdaa6c8d899dc0c1.md)。

### RAM 授权

RamCode 为 `dianjin`，授权粒度为**操作级**，所有接口的资源类型均为「全部资源」（`*`），无条件关键字与关联操作。Action 命名规则为 `dianjin:<ApiName>`，例如 `dianjin:CreateLibrary`、`dianjin:RunAgent`。策略结构见 [授权信息](../../raw/_short/api-dianjin-2024-06-28-ram-302673c899672f09.md)。

```json
{
  "Version": "1",
  "Statement": [
    { "Effect": "Allow", "Action": ["dianjin:GetLibrary", "dianjin:RecallDocument"], "Resource": "*" }
  ]
}
```

## 接口清单

### 平台能力 — 文档库

| API | 方法与路径（均以 `/{workspaceId}` 开头） | 说明 |
| --- | --- | --- |
| CreateLibrary | `POST /api/library/create` | 创建文档库，隔离文档与索引，可自定义向量/文本索引 |
| GetLibrary / GetLibraryList | `GET /api/library/get`、`GET /api/library/list` | 文档库详情 / 列表（支持 `page`、`pageSize`、`query`） |
| UpdateLibrary / DeleteLibrary | `PUT /api/library/update`、`DELETE /api/library/delete` | 更新名称、描述、索引配置 / 删除文档库 |
| UploadDocument | `POST /api/library/document/upload` | 上传文档并触发解析、分块、建索引 |
| CreatePredefinedDocument | `POST /api/library/document/createPredefinedDocument` | 直接按业务自定义文档块入库 |
| GetDocumentList / GetFilterDocumentList | `GET /api/library/listDocument`、`POST /api/library/filterDocument` | 分页/按状态查询 / 按元信息（and 等条件）过滤 |
| UpdateDocument / DeleteDocument | `POST /api/library/document/updateDocument`、`POST /api/library/document/delete` | 更新标题与 meta / 批量删除（`docIds`） |
| GetDocumentUrl / PreviewDocument | `GET /api/library/document/url`、`GET /api/library/document/preview` | 下载链接 / 预览信息（类型、标题、链接） |
| GetParseResult | `POST /api/library/document/getParseResult` | 查询解析状态与解析结果 |
| GetDocumentChunkList / UpdateDocumentChunk | `POST /api/library/getDocumentChunk`、`PUT /api/library/updateDocumentChunk` | 查询文档块 / 修改文档块文本 |
| ReIndex | `PUT /api/library/document/reIndex` | 对指定文档重新解析、分块、建索引 |
| RecallDocument | `POST /api/library/recallDocument` | 文本召回文档块，可设 topK、元信息过滤、块补全 |
| RunLibraryChatGeneration | `POST /api/run/library/chat/generation` | 基于文档库的 RAG 问答生成 |
| GetHistoryListByBizType | `GET /api/history/list` | 按 `bizType`（`LlmChat` / `LibraryChat`）拉取历史 |
| InvokePlugin | `POST /api/plugin/invoke` | 调用插件，`params` 透传插件入参 |
| GetAppConfig | `GET /api/app/config` | 获取 app 配置（含 embedding 类型列表等） |

### 平台能力 — 应用

| API | 方法与路径 | 说明 |
| --- | --- | --- |
| RunAgent | `POST /api/bot/thread/run` | 运行智能体，支持流式与非流式 |
| CreateDialog | `POST /api/virtualHuman/dialog/create` | 创建外呼会话，返回 sessionId |
| RealTimeDialog | `POST /api/realtime/dialog/chat` | 实时会话（支持流式） |
| RealtimeDialogAssist | `POST /api/realtime/dialog/assist` | 实时会话辅助，返回多意图/标签/SOP，**不支持流式** |
| EndToEndRealTimeDialog | `GET /ws/realtime/dialog`（WebSocket） | 端到端语音实时对话：转写、意图识别、话术合成 |
| GetDialogDetail / GetDialogLog | `GET /api/virtualHuman/dialog/detail`、`POST /api/dialog/log` | 会话详情 / 对话记录与意图分析 |
| CreateDialogAnalysisTask | `POST /api/virtualHuman/dialog/analysis/submit` | 提交会话分析任务 |
| RunDialogAnalysis | `POST /api/virtualHuman/dialog/stream/analysis` | 流式获取会话分析结果 |
| GetDialogAnalysisResult | `POST /api/virtualHuman/dialog/analysis` | 批量获取分析结果（按 sessionIds 或时间范围） |
| GetTaskStatus / EvictTask / RebuildTask | `GET /api/task/status`、`POST /api/task/evict`、`POST /api/task/rebuild` | 任务状态查询 / 取消 / 重建 |
| CreateAnnualDocSummaryTask | `POST /api/task/summary/doc/annual` | 按年份（`anaYears`）+ 文档列表创建总结任务 |

完整目录另见「平台能力-应用」中的 CreateDocsSummaryTask 等接口。

## 关键参数

**通用**

- `workspaceId`（string，路径参数，必填）：业务空间 ID。
- `libraryId` / `docId`(`documentId`) / `chunkId`：文档库、文档、文档块标识，多数接口需成对传入。
- 分页：`page`（默认示例 1）、`pageSize`（默认示例 10）。
- 返回体统一为 `ResultCode` 结构：`success`、`errCode`、`message`、`data`、`requestId`、`cost`、`time`。

**文档写入与召回**

- `UploadDocument.fileName`：需带后缀；`data` 为文件元数据 JSON 字符串，可用于召回过滤。
- `RecallDocument`：`filters`（元信息条件）、召回数量、是否补全文档块。
- `GetParseResult.useUrlResult`：为 `true` 时结果放在 `resultUrl`，`result` 为空，适合大结果体。

**智能体与问答**

- `RunAgent`：`botId`（必填）、`userContent`（必填）、`modelId`（可选，为空时读智能体配置，如 `qwen-plus`）、`threadId`（可选，为空则新建会话）、`stream`。
- `RunLibraryChatGeneration`：`docIdList`、`enableFollowUp`（多轮增强）、`enableMultiQuery`（query 拆分）等开关。
- `CreateDialog`：`playCode`（剧本编码）、`channel`、`requestId` 必填；`qaLibraryList`、`enableLibrary`、`selfDirected` 可选。
- `RealTimeDialog`：`bizType` 默认 `mixIntentChat`，`analysis`、`recommend`、`metaData`（封装提示词变量）。

**语音**

- `asrModelId`：默认 `nls-base`，可选 `paraformer-realtime-v2`、`paraformer-realtime-8k-v2`。
- `ttsModelId`：默认 `nls-base`，支持 `cosyvoice-v2`。
- 另有 `inputFormat` 等音频格式参数，参见 [EndToEndRealTimeDialog - 语音实时对话](../../raw/_short/api-dianjin-2024-06-28-endtoendrealtimedialog-789616a9d974ef61.md)。

## 典型使用流程

1. **构建知识库**：`CreateLibrary` → `UploadDocument`（或 `CreatePredefinedDocument`）→ 轮询 `GetParseResult` / `GetDocumentList`（按 `status` 过滤）确认解析完成。
2. **检索或问答**：纯检索用 `RecallDocument`；需要总结回答用 `RunLibraryChatGeneration`；结果溯源用 `PreviewDocument` / `GetDocumentUrl`。
3. **智能体调用**：`RunAgent` 首次不传 `threadId`，从响应中取会话 ID 后续续聊；流式场景设置 `stream=true`。
4. **实时会话**：`CreateDialog` 拿到 `sessionId` → `RealTimeDialog`（流式）或 `RealtimeDialogAssist`（非流式，多意图/SOP）→ `GetDialogLog` 取记录与意图。
5. **异步任务**：`CreateDialogAnalysisTask` / `CreateAnnualDocSummaryTask` 提交 → `GetTaskStatus` 轮询 → `GetDialogAnalysisResult` 取结果；失败可 `RebuildTask`，需终止用 `EvictTask`。

任务状态枚举（`GetTaskStatus.data`）：`pending`（排队）、`running`（运行中）、`success`、`error`、`evict`（被取消）、`invalid`（参数或依赖资源不可用）。

## 限制与注意事项

- **文件限制**：`UploadDocument` 支持 pdf、doc、docx、markdown、ppt、pptx，单文件 100MB，详见 [UploadDocument - 上传文档](../../raw/_short/api-dianjin-2024-06-28-uploaddocument-748599774e1f9b34.md)。
- **链接有效期**：`GetDocumentUrl` 返回的下载链接、`GetDialogAnalysisResult` 的 `ossUrl` 均为 **1 小时**，不要长期缓存。
- **批量上限**：`GetDialogAnalysisResult` 中 `useUrl=true`（默认）最多返回 1000 个会话；`useUrl=false` 仅支持 10 个会话，超出部分被截断。`sessionIds` 与时间范围不可同时为空。
- **破坏性操作**：`DeleteLibrary` 会级联删除文档库下所有文档；`DeleteDocument` 后原文不可查看、不可召回；`ReIndex` 会重新走解析与建索引流程。
- **任务重建约束**：排队中或执行中的任务不可 `RebuildTask`，需先 `EvictTask` 或等待终态。
- **计费**：`UploadDocument`、`CreatePredefinedDocument`、`ReIndex`、`UpdateDocumentChunk`、`RunAgent`、`RunDialogAnalysis`、`RealTimeDialog(Assist)`、各类 Task 创建接口均涉及计费，接入前确认通义点金价格。

> **注意**：`GetLibrary` 文档将路径参数 `workspaceId` 标为「否」（非必填），但其余所有接口均标为必填，且该参数出现在 URL 路径中无法省略。实际调用请始终传入 `workspaceId`，以 [GetLibrary - 获取文档库详情](../../raw/_short/api-dianjin-2024-06-28-getlibrary-4e60718f81cf43ec.md) 中的请求语法为准。

> **注意**：RAM 表中的「访问级别」在各接口文档里取值不统一：部分接口写为 `get`/`create`/`update`/`delete`，另一部分（如 `UploadDocument`、`RecallDocument`、`RunAgent`、`GetDocumentChunkList`）写为 `none`，而 [授权信息](../../raw/_short/api-dianjin-2024-06-28-ram-302673c899672f09.md) 声明的规范取值是 Write/Read/List。编写策略时请以 `dianjin:<ApiName>` 形式的 Action 为准，不要依赖访问级别字段做分级。

> **注意**：`GetDocumentList` 中 `pageSize` 的描述写作「页数」，与 `GetLibraryList` 的「每页记录的数量」不一致，按分页语义应理解为**每页记录数**。另外 `EvictTask` 的 `data` 声明为 string，但返回示例中为数字 `17071319`，解析时建议做宽松类型处理。

> **注意**：`RealTimeDialog` 与 `RealtimeDialogAssist` 名称相近但能力不同——前者面向实时会话且支持流式，后者返回多意图、标签与 SOP 流程但**不支持流式**；两者都必须先通过 `CreateDialog` 创建会话。`EndToEndRealTimeDialog` 走 WebSocket（`/ws/realtime/dialog`），与上述 HTTP 接口不属同一链路，不要混用 sessionId 语义。

## 来源文档

- [API参考](../../raw/application-user-guide/agent-development/application-gallery/tongyi-dianjin/api-reference-3.md) · [官网](https://help.aliyun.com/zh/model-studio/api-reference-3)
- [API概览](../../raw/_short/api-dianjin-2024-06-28-overview-f10a51c692c81d9e.md) · [官网](https://help.aliyun.com/zh/model-studio/api-dianjin-2024-06-28-overview)
- [服务接入点](../../raw/_short/api-dianjin-2024-06-28-endpoint-bdaa6c8d899dc0c1.md) · [官网](https://help.aliyun.com/zh/model-studio/api-dianjin-2024-06-28-endpoint)
- [授权信息](../../raw/_short/api-dianjin-2024-06-28-ram-302673c899672f09.md) · [官网](https://help.aliyun.com/zh/model-studio/api-dianjin-2024-06-28-ram)
- [API目录](../../raw/_short/api-dianjin-2024-06-28-dir-a0f55549fe1a0d87.md) · [官网](https://help.aliyun.com/zh/model-studio/api-dianjin-2024-06-28-dir)
- [平台能力-文档库](../../raw/_short/api-dianjin-2024-06-28-dir-platform-capabilities-394f0efc3033bb07.md) · [官网](https://help.aliyun.com/zh/model-studio/api-dianjin-2024-06-28-dir-platform-capabilities-document-library)
- [GetAppConfig - 获取配置信息](../../raw/_short/api-dianjin-2024-06-28-getappconfig-f485996c5592f58d.md) · [官网](https://help.aliyun.com/zh/model-studio/api-dianjin-2024-06-28-getappconfig)
- [UpdateDocumentChunk - 更新文档块内容](../../raw/_short/api-dianjin-2024-06-28-updatedocumentchunk-95f1a29a25b7c6b4.md) · [官网](https://help.aliyun.com/zh/model-studio/api-dianjin-2024-06-28-updatedocumentchunk)
- [GetLibrary - 获取文档库详情](../../raw/_short/api-dianjin-2024-06-28-getlibrary-4e60718f81cf43ec.md) · [官网](https://help.aliyun.com/zh/model-studio/api-dianjin-2024-06-28-getlibrary)
- [CreateLibrary - 创建文档库](../../raw/_short/api-dianjin-2024-06-28-createlibrary-fe96c03f278c21a9.md) · [官网](https://help.aliyun.com/zh/model-studio/api-dianjin-2024-06-28-createlibrary)
- [GetLibraryList - 获取文档库列表](../../raw/_short/api-dianjin-2024-06-28-getlibrarylist-d4c0f01c6da10135.md) · [官网](https://help.aliyun.com/zh/model-studio/api-dianjin-2024-06-28-getlibrarylist)
- [GetDocumentUrl - 获取文档的下载链接](../../raw/_short/api-dianjin-2024-06-28-getdocumenturl-177de44f49163647.md) · [官网](https://help.aliyun.com/zh/model-studio/api-dianjin-2024-06-28-getdocumenturl)
- [UploadDocument - 上传文档](../../raw/_short/api-dianjin-2024-06-28-uploaddocument-748599774e1f9b34.md) · [官网](https://help.aliyun.com/zh/model-studio/api-dianjin-2024-06-28-uploaddocument)
- [PreviewDocument - 预览文档](../../raw/_short/api-dianjin-2024-06-28-previewdocument-7cc9b2e89958a89a.md) · [官网](https://help.aliyun.com/zh/model-studio/api-dianjin-2024-06-28-previewdocument)
- [GetFilterDocumentList - 按元信息过滤查询文档列表](../../raw/_short/api-dianjin-2024-06-28-getfilterdocumentlist-10c5255d093607e7.md) · [官网](https://help.aliyun.com/zh/model-studio/api-dianjin-2024-06-28-getfilterdocumentlist)
- [GetDocumentList - 获取文档列表](../../raw/_short/api-dianjin-2024-06-28-getdocumentlist-97cc9f04612aafd3.md) · [官网](https://help.aliyun.com/zh/model-studio/api-dianjin-2024-06-28-getdocumentlist)
- [DeleteDocument - 删除文档](../../raw/_short/api-dianjin-2024-06-28-deletedocument-1cac7eaaa8be4c82.md) · [官网](https://help.aliyun.com/zh/model-studio/api-dianjin-2024-06-28-deletedocument)
- [UpdateDocument - 更新文档](../../raw/_short/api-dianjin-2024-06-28-updatedocument-9b247eb074c12c6d.md) · [官网](https://help.aliyun.com/zh/model-studio/api-dianjin-2024-06-28-updatedocument)
- [CreatePredefinedDocument - 创建预定义文档](../../raw/_short/api-dianjin-2024-06-28-createpredefineddocument-87ec6835919ceb8a.md) · [官网](https://help.aliyun.com/zh/model-studio/api-dianjin-2024-06-28-createpredefineddocument)
- [GetDocumentChunkList - 获取文档块列表](../../raw/_short/api-dianjin-2024-06-28-getdocumentchunklist-fcc333a65326dc4b.md) · [官网](https://help.aliyun.com/zh/model-studio/api-dianjin-2024-06-28-getdocumentchunklist)
- [GetParseResult - 获取文档解析结果](../../raw/_short/api-dianjin-2024-06-28-getparseresult-bdc9de7bd8602bf1.md) · [官网](https://help.aliyun.com/zh/model-studio/api-dianjin-2024-06-28-getparseresult)
- [RecallDocument - 文档召回](../../raw/_short/api-dianjin-2024-06-28-recalldocument-fad6fb7e42441a58.md) · [官网](https://help.aliyun.com/zh/model-studio/api-dianjin-2024-06-28-recalldocument)
- [ReIndex - 重建索引](../../raw/_short/api-dianjin-2024-06-28-reindex-15ae475eaeb9f921.md) · [官网](https://help.aliyun.com/zh/model-studio/api-dianjin-2024-06-28-reindex)
- [UpdateLibrary - 更新文档库](../../raw/_short/api-dianjin-2024-06-28-updatelibrary-ca4fa6020b3343e7.md) · [官网](https://help.aliyun.com/zh/model-studio/api-dianjin-2024-06-28-updatelibrary)
- [DeleteLibrary - 删除文档库](../../raw/_short/api-dianjin-2024-06-28-deletelibrary-5b704daaf5dc6eab.md) · [官网](https://help.aliyun.com/zh/model-studio/api-dianjin-2024-06-28-deletelibrary)
- [RunLibraryChatGeneration - 文档库会话生成](../../raw/_short/api-dianjin-2024-06-28-runlibrarychatgeneration-aa6a43f9039346d0.md) · [官网](https://help.aliyun.com/zh/model-studio/api-dianjin-2024-06-28-runlibrarychatgeneration)
- [GetHistoryListByBizType - 根据业务类型获取对话历史记录](../../raw/_short/api-dianjin-2024-06-28-gethistorylistbybiztype-37e128c2a4d84a3d.md) · [官网](https://help.aliyun.com/zh/model-studio/api-dianjin-2024-06-28-gethistorylistbybiztype)
- [InvokePlugin - 调用插件](../../raw/_short/api-dianjin-2024-06-28-invokeplugin-0b57a6f398ea03af.md) · [官网](https://help.aliyun.com/zh/model-studio/api-dianjin-2024-06-28-invokeplugin)
- [平台能力-应用](../../raw/_short/api-dianjin-2024-06-28-dir-platform-capabilities-0c97405296f45b8f.md) · [官网](https://help.aliyun.com/zh/model-studio/api-dianjin-2024-06-28-dir-platform-capabilities-application)
- [EndToEndRealTimeDialog - 语音实时对话](../../raw/_short/api-dianjin-2024-06-28-endtoendrealtimedialog-789616a9d974ef61.md) · [官网](https://help.aliyun.com/zh/model-studio/api-dianjin-2024-06-28-endtoendrealtimedialog)
- [RunDialogAnalysis - 会话分析结果生成](../../raw/_short/api-dianjin-2024-06-28-rundialoganalysis-9d097046c0901d7d.md) · [官网](https://help.aliyun.com/zh/model-studio/api-dianjin-2024-06-28-rundialoganalysis)
- [CreateDialog - 创建外呼会话](../../raw/_short/api-dianjin-2024-06-28-createdialog-4f1b6f52d296cff3.md) · [官网](https://help.aliyun.com/zh/model-studio/api-dianjin-2024-06-28-createdialog)
- [RunAgent - 运行智能体](../../raw/_short/api-dianjin-2024-06-28-runagent-291ba01f8150decb.md) · [官网](https://help.aliyun.com/zh/model-studio/api-dianjin-2024-06-28-runagent)
- [RealTimeDialog](../../raw/_short/api-dianjin-2024-06-28-realtimedialog-6e1584e95bab923f.md) · [官网](https://help.aliyun.com/zh/model-studio/api-dianjin-2024-06-28-realtimedialog)
- [RealtimeDialogAssist - 实时会话辅助](../../raw/_short/api-dianjin-2024-06-28-realtimedialogassist-b7d92807b0722c04.md) · [官网](https://help.aliyun.com/zh/model-studio/api-dianjin-2024-06-28-realtimedialogassist)
- [GetDialogDetail](../../raw/_short/api-dianjin-2024-06-28-getdialogdetail-afae609741520f70.md) · [官网](https://help.aliyun.com/zh/model-studio/api-dianjin-2024-06-28-getdialogdetail)
- [GetDialogLog - 获取对话日志](../../raw/_short/api-dianjin-2024-06-28-getdialoglog-4c2258166af0cd02.md) · [官网](https://help.aliyun.com/zh/model-studio/api-dianjin-2024-06-28-getdialoglog)
- [CreateDialogAnalysisTask - 创建会话分析任务](../../raw/_short/api-dianjin-2024-06-28-createdialoganalysistask-ef74d145582f87ee.md) · [官网](https://help.aliyun.com/zh/model-studio/api-dianjin-2024-06-28-createdialoganalysistask)
- [GetDialogAnalysisResult - 获取会话分析结果](../../raw/_short/api-dianjin-2024-06-28-getdialoganalysisresult-707cee4927aefc3f.md) · [官网](https://help.aliyun.com/zh/model-studio/api-dianjin-2024-06-28-getdialoganalysisresult)
- [GetTaskStatus - 获取任务状态](../../raw/_short/api-dianjin-2024-06-28-gettaskstatus-8e77d88df65964dc.md) · [官网](https://help.aliyun.com/zh/model-studio/api-dianjin-2024-06-28-gettaskstatus)
- [EvictTask - 取消任务](../../raw/_short/api-dianjin-2024-06-28-evicttask-9c7fbb21a4f0a49d.md) · [官网](https://help.aliyun.com/zh/model-studio/api-dianjin-2024-06-28-evicttask)
- [RebuildTask - 重建任务](../../raw/_short/api-dianjin-2024-06-28-rebuildtask-261efcb12afc4125.md) · [官网](https://help.aliyun.com/zh/model-studio/api-dianjin-2024-06-28-rebuildtask)
- [CreateAnnualDocSummaryTask - 创建按年份总结文档任务](../../raw/_short/api-dianjin-2024-06-28-createannualdocsummarytas-d0858b7a68f1501d.md) · [官网](https://help.aliyun.com/zh/model-studio/api-dianjin-2024-06-28-createannualdocsummarytask)
- [CreateDocsSummaryTask - 创建多文档总结任务](../../raw/_short/api-dianjin-2024-06-28-createdocssummarytask-4ee1b4b147537c6e.md) · [官网](https://help.aliyun.com/zh/model-studio/api-dianjin-2024-06-28-createdocssummarytask)
- [CreatePdfTranslateTask - 创建pdf文档翻译任务](../../raw/_short/api-dianjin-2024-06-28-createpdftranslatetask-f9276660d23e2fd5.md) · [官网](https://help.aliyun.com/zh/model-studio/api-dianjin-2024-06-28-createpdftranslatetask)
- [CreateFinReportSummaryTask - 创建财报总结任务](../../raw/_short/api-dianjin-2024-06-28-createfinreportsummarytas-5a84417ddeb394e2.md) · [官网](https://help.aliyun.com/zh/model-studio/api-dianjin-2024-06-28-createfinreportsummarytask)
- [GetTaskResult - 获取结果](../../raw/_short/api-dianjin-2024-06-28-gettaskresult-6d86ccbb347639e9.md) · [官网](https://help.aliyun.com/zh/model-studio/api-dianjin-2024-06-28-gettaskresult)
- [GetSummaryTaskResult - 获取财报总结任务结果](../../raw/_short/api-dianjin-2024-06-28-getsummarytaskresult-0ce802b1fbb0f4a2.md) · [官网](https://help.aliyun.com/zh/model-studio/api-dianjin-2024-06-28-getsummarytaskresult)
- [CreateQualityCheckTask - 创建质检任务](../../raw/_short/api-dianjin-2024-06-28-createqualitychecktask-7e856435445fc73e.md) · [官网](https://help.aliyun.com/zh/model-studio/api-dianjin-2024-06-28-createqualitychecktask)
- [GetQualityCheckTaskResult - 获取质检结果](../../raw/_short/api-dianjin-2024-06-28-getqualitychecktaskresult-fbfd65435be19a3a.md) · [官网](https://help.aliyun.com/zh/model-studio/api-dianjin-2024-06-28-getqualitychecktaskresult)
- [GenDocQaResult - 根据文档解析问答QA](../../raw/_short/api-dianjin-2024-06-28-gendocqaresult-861ddce81b5e38cd.md) · [官网](https://help.aliyun.com/zh/model-studio/api-dianjin-2024-06-28-gendocqaresult)
- [RecognizeIntention - 意图识别](../../raw/_short/api-dianjin-2024-06-28-recognizeintention-b7ec3836a14da8fd.md) · [官网](https://help.aliyun.com/zh/model-studio/api-dianjin-2024-06-28-recognizeintention)
- [GetChatQuestionResp - 获取问答结果](../../raw/_short/api-dianjin-2024-06-28-getchatquestionresp-af6e2e087efc2119.md) · [官网](https://help.aliyun.com/zh/model-studio/api-dianjin-2024-06-28-getchatquestionresp)
- [UpdateQaLibrary - 更新QA问答库](../../raw/_short/api-dianjin-2024-06-28-updateqalibrary-1113de843f1bd0b6.md) · [官网](https://help.aliyun.com/zh/model-studio/api-dianjin-2024-06-28-updateqalibrary)
- [SubmitChatQuestion - 提交问题列表](../../raw/_short/api-dianjin-2024-06-28-submitchatquestion-015f8f190d5889df.md) · [官网](https://help.aliyun.com/zh/model-studio/api-dianjin-2024-06-28-submitchatquestion)
- [RunChatResultGeneration - 对话结果生成](../../raw/_short/api-dianjin-2024-06-28-runchatresultgeneration-f618282b43943c42.md) · [官网](https://help.aliyun.com/zh/model-studio/api-dianjin-2024-06-28-runchatresultgeneration)
- [其他](../../raw/_short/api-dianjin-2024-06-28-dir-other-00eb1ad483361d3d.md) · [官网](https://help.aliyun.com/zh/model-studio/api-dianjin-2024-06-28-dir-other)
- [DashscopeAsyncTaskFinishEvent - Dashscope异步任务完成回调事件](../../raw/_short/api-dianjin-2024-06-28-dashscopeasynctaskfinishe-177ccb24aa56105f.md) · [官网](https://help.aliyun.com/zh/model-studio/api-dianjin-2024-06-28-dashscopeasynctaskfinishevent)
- [版本说明](../../raw/_short/api-dianjin-2024-06-28-changeset-fc41cc5113c8089e.md) · [官网](https://help.aliyun.com/zh/model-studio/api-dianjin-2024-06-28-changeset)


