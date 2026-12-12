# agent development api reference 3

本页汇总通义点金（DianJin）`2024-06-28` 版本 OpenAPI 的接入方式、鉴权模型、接口清单与关键参数，面向需要在百炼上构建金融类智能体、文档问答（RAG）与实时会话应用的开发者。该版本采用 ROA 风格签名，所有业务接口均以 `/{workspaceId}` 作为路径前缀，能力划分为「文档库」「应用（智能体/会话/任务）」与「其他」三组。完整的分节导航见 [API参考](../../raw/application-user-guide/agent-development/application-gallery/tongyi-dianjin/api-reference-3.md) 与 [API目录](../../raw/_short/api-dianjin-2024-06-28-dir-a0f55549fe1a0d87.md)。

## 接入准备

### 服务接入点

目前仅提供华北 2（北京）一个地域，详见 [服务接入点](../../raw/_short/api-dianjin-2024-06-28-endpoint-bdaa6c8d899dc0c1.md)：

| 地域 ID | 公网接入地址 | VPC 接入地址 |
| --- | --- | --- |
| cn-beijing | `dianjin.cn-beijing.aliyuncs.com` | `dianjin-vpc.cn-beijing.aliyuncs.com` |

### 签名与 SDK

- 产品标识：`DianJin/2024-06-28`，签名风格为 **ROA**（非 RPC）。
- 推荐使用官方多语言 SDK（可在 OpenAPI 门户下载），避免自行实现签名；自签名对接成本高（官方文档估计约 5 个工作日），建议先咨询技术支持。
- 调试可直接使用 OpenAPI Explorer：`https://api.aliyun.com/api/DianJin/2024-06-28/<ApiName>`，运行成功后可自动生成 SDK 示例代码。
- 调用前需准备 AccessKey。参见 [API概览](../../raw/_short/api-dianjin-2024-06-28-overview-f10a51c692c81d9e.md)。

### 前提条件（所有业务接口通用）

1. 已开通阿里云百炼服务与通义点金服务；
2. 已获取 `workspaceId`（业务空间标识，形如 `llm-xxxxx`）；
3. 涉及解析、索引、召回、生成、会话分析等接口为计费接口，调用前需确认计费方式。

### RAM 授权

RamCode 为 `dianjin`，授权粒度为**操作级**，所有接口的资源类型均为「全部资源」（`*`），无条件关键字、无关联操作。Action 命名规则为 `dianjin:<ApiName>`，例如 `dianjin:CreateLibrary`、`dianjin:RunAgent`。策略结构：

```json
{
  "Version": "1",
  "Statement": [
    { "Effect": "Allow", "Action": "dianjin:RecallDocument", "Resource": "*" }
  ]
}
```

建议使用仅具备 API 访问权限的 RAM 用户并按最小权限原则授权，不要使用主账号 AccessKey。详见 [授权信息](../../raw/_short/api-dianjin-2024-06-28-ram-302673c899672f09.md)。

> **注意**：[授权信息](../../raw/_short/api-dianjin-2024-06-28-ram-302673c899672f09.md) 中说明访问级别取值为 Write/Read/List，但各接口详情页实际标注为 `create`/`get`/`update`/`delete`/`none`（如 `UploadDocument`、`RunAgent` 标为 `none`）。编写策略时以 `Action` 名称为准，不要依赖访问级别字段做分级授权。

## 接口清单

以下路径均省略公共前缀 `/{workspaceId}`。

### 平台能力 - 文档库

| API | 方法与路径 | 说明 |
| --- | --- | --- |
| CreateLibrary | `POST /api/library/create` | 创建文档库，隔离文档与索引，可自定义向量/文本索引 |
| GetLibraryList | `GET /api/library/list` | 分页 + 关键词（名称/描述）查询 |
| GetLibrary | `GET /api/library/get` | 查看文档库配置详情 |
| UpdateLibrary | `PUT /api/library/update` | 更新名称、描述、索引配置 |
| DeleteLibrary | `DELETE /api/library/delete` | **级联删除库内全部文档** |
| UploadDocument | `POST /api/library/document/upload` | 上传并自动解析、分块、建索引 |
| UpdateDocument | `POST /api/library/document/updateDocument` | 更新标题、meta |
| DeleteDocument | `POST /api/library/document/delete` | 按 `docIds` 批量删除 |
| GetDocumentList | `GET /api/library/listDocument` | 分页 + 按文档状态过滤 |
| GetFilterDocumentList | `POST /api/library/filterDocument` | 按元信息（and/or 条件）过滤 |
| GetDocumentUrl | `GET /api/library/document/url` | 下载链接，有效期 1 小时 |
| PreviewDocument | `GET /api/library/document/preview` | 预览信息（类型、标题、链接） |
| GetParseResult | `POST /api/library/document/getParseResult` | 查询解析状态/结果，可返回 URL |
| ReIndex | `PUT /api/library/document/reIndex` | 对指定文档重跑解析→分块→索引 |
| CreatePredefinedDocument | `POST /api/library/document/createPredefinedDocument` | 自行构造 chunks 写入 |
| GetDocumentChunkList | `POST /api/library/getDocumentChunk` | 按 `docId` / `chunkIdList` 查询块 |
| UpdateDocumentChunk | `PUT /api/library/updateDocumentChunk` | 更新块文本内容 |
| RecallDocument | `POST /api/library/recallDocument` | 文本召回，可设 topK、元信息过滤、块补全 |
| RunLibraryChatGeneration | `POST /api/run/library/chat/generation` | 文档库 RAG 问答生成 |
| GetHistoryListByBizType | `GET /api/history/list` | 按业务类型查历史会话 |
| InvokePlugin | `POST /api/plugin/invoke` | 调用插件（如检索插件） |
| GetAppConfig | `GET /api/app/config` | 获取 app 配置（含 embedding 类型列表） |

清单原文见 [平台能力-文档库](../../raw/_short/api-dianjin-2024-06-28-dir-platform-capabilities-394f0efc3033bb07.md)。

### 平台能力 - 应用

| API | 方法与路径 | 说明 |
| --- | --- | --- |
| RunAgent | `POST /api/bot/thread/run` | 运行智能体，支持流式/非流式 |
| EndToEndRealTimeDialog | `GET /ws/realtime/dialog` | WebSocket 端到端语音实时对话 |
| RealTimeDialog | — | 实时会话（目录中未给出描述） |
| RealtimeDialogAssist | `POST /api/realtime/dialog/assist` | 实时会话辅助，返回意图/标签/SOP，**不支持流式** |
| CreateDialog | `POST /api/virtualHuman/dialog/create` | 创建外呼会话（剧本、渠道、QA 库） |
| GetDialogDetail | `GET /api/virtualHuman/dialog/detail` | 会话详情 |
| GetDialogLog | `POST /api/dialog/log` | 对话记录与意图分析结果 |
| RunDialogAnalysis | `POST /api/virtualHuman/dialog/stream/analysis` | 流式生成会话分析 |
| CreateDialogAnalysisTask | `POST /api/virtualHuman/dialog/analysis/submit` | 提交异步会话分析任务 |
| GetDialogAnalysisResult | `POST /api/virtualHuman/dialog/analysis` | 批量查询分析结果（按 ID 或时间范围） |
| CreateDocsSummaryTask | `POST /api/task/summary/docs` | 多文档总结任务 |
| CreateAnnualDocSummaryTask | `POST /api/task/summary/doc/annual` | 按年份总结文档任务 |
| GetTaskStatus | `GET /api/task/status` | 查询任务状态 |
| RebuildTask | `POST /api/task/rebuild` | 重建任务（排队/执行中不可重建） |
| EvictTask | `POST /api/task/evict` | 取消任务 |

清单原文见 [平台能力-应用](../../raw/_short/api-dianjin-2024-06-28-dir-platform-capabilities-0c97405296f45b8f.md)。

## 关键参数

### 公共标识

| 参数 | 位置 | 说明 |
| --- | --- | --- |
| `workspaceId` | path | 业务空间 ID，所有接口必需 |
| `libraryId` | body/query | 文档库 ID，文档与召回类接口必需 |
| `docId` / `documentId` / `docIds` | body/query | 文档标识；不同接口命名不统一，需按各接口文档取值 |
| `chunkId` / `chunkIdList` | body | 文档块标识 |
| `sessionId` | body/query | 会话标识（会话分析、日志类） |
| `taskId` / `taskIds` | body/query | 异步任务标识 |
| `page` / `pageSize` | query | 分页，默认示例 1 / 10 |
| `requestId` | body | 部分接口（CreateDialog、RealtimeDialogAssist）必填，用于幂等与追踪 |

> **注意**：[GetLibrary - 获取文档库详情](../../raw/_short/api-dianjin-2024-06-28-getlibrary-4e60718f81cf43ec.md) 将 `workspaceId` 标为「非必填」，但它是路径参数，实际必须提供；另 [GetDocumentList](../../raw/_short/api-dianjin-2024-06-28-getdocumentlist-97cc9f04612aafd3.md) 把 `pageSize` 描述为「页数」，与其他接口的「每页记录数」不一致，应按每页条数理解。

### 文档与召回

- `UploadDocument`：`fileName` 必填且需带后缀，支持 pdf、doc、docx、markdown、ppt、pptx，单文件上限 **100 MB**；`data` 为文件元数据（JSON 字符串），可用于召回时筛选。详见 [UploadDocument - 上传文档](../../raw/_short/api-dianjin-2024-06-28-uploaddocument-748599774e1f9b34.md)。
- `RecallDocument`：支持 `filters`（元信息条件）、召回数量、文档块补全开关。
- `GetParseResult`：`useUrlResult=true` 时解析结果放在 `resultUrl`，`result` 为空，适合大结果体。
- `RunLibraryChatGeneration`：`docIdList` 限定检索范围，`enableFollowUp`（多轮增强）、`enableMultiQuery`（query 拆分）等开关默认 `false`。
- `InvokePlugin`：`pluginId` + `params`，例如 `{"query":"...","filters":[{"libraryId":"9xznrxw"}],"topK":1}`。

### 智能体运行

`RunAgent` 关键参数（[RunAgent - 运行智能体](../../raw/_short/api-dianjin-2024-06-28-runagent-291ba01f8150decb.md)）：

| 参数 | 必填 | 说明 |
| --- | --- | --- |
| `botId` | 是 | 智能体 ID |
| `userContent` | 是 | 用户输入 |
| `threadId` | 否 | 会话 ID，为空则新建会话 |
| `modelId` | 否 | 如 `qwen-plus`；为空时读取智能体配置中的模型 |
| `stream` | 否 | 是否流式返回 |

### 语音实时对话

`EndToEndRealTimeDialog` 通过 WebSocket 提供转写、意图识别与话术合成（[EndToEndRealTimeDialog](../../raw/_short/api-dianjin-2024-06-28-endtoendrealtimedialog-789616a9d974ef61.md)）：

- `asrModelId`：默认 `nls-base`，可选 `paraformer-realtime-v2`、`paraformer-realtime-8k-v2`；
- `ttsModelId`：默认 `nls-base`，支持 `cosyvoice-v2`；
- `inputFormat` / 输出格式等音频参数按接口文档配置。

### 异步任务状态

`GetTaskStatus` 的 `data` 取值：`pending`（排队）、`running`（运行中）、`success`、`error`、`evict`（被取消）、`invalid`（参数或依赖资源不可用）。参见 [GetTaskStatus - 获取任务状态](../../raw/_short/api-dianjin-2024-06-28-gettaskstatus-8e77d88df65964dc.md)。

## 典型使用方式

### 文档库 RAG

```text
CreateLibrary → UploadDocument → GetParseResult(轮询解析状态)
             → RecallDocument(检索) 或 RunLibraryChatGeneration(检索+生成)
             → GetHistoryListByBizType(bizType=LibraryChat, bizId=libraryId)
```

- 需要自定义切分策略时，用 `CreatePredefinedDocument` 直接写入 chunks，再用 `UpdateDocumentChunk` 修正文本；
- 索引配置变更后用 `UpdateLibrary` + `ReIndex` 重建；
- 按类别检索的场景建议创建多个文档库以隔离数据与索引。

### 智能体调用

```text
POST /{workspaceId}/api/bot/thread/run
{ "botId": "d6zxykawk9", "userContent": "你是谁", "stream": true }
```

首次调用不传 `threadId`，从响应中取回后续轮次复用，实现多轮上下文。

### 实时会话与会话分析

```text
CreateDialog(playCode, channel, requestId[, qaLibraryList])
  → RealTimeDialog / EndToEndRealTimeDialog（流式）
    或 RealtimeDialogAssist（非流式，返回意图/标签/SOP）
  → GetDialogLog(id, sessionId) 查看单轮记录与意图
  → CreateDialogAnalysisTask → GetDialogAnalysisResult(sessionIds 或时间范围)
```

### 文档总结任务

`CreateDocsSummaryTask`（`docInfos` 指定 `libraryId`、`docId`、起止页）或 `CreateAnnualDocSummaryTask`（额外传 `anaYears`）提交任务，随后用 `GetTaskStatus` 轮询；失败可 `RebuildTask`，不再需要则 `EvictTask`。

## 限制与注意事项

- **地域限制**：仅 `cn-beijing` 提供接入点，跨地域调用需自行处理网络与延迟。
- **文件限制**：上传单文件 ≤ 100 MB，格式限于 pdf/doc/docx/markdown/ppt/pptx。
- **链接有效期**：`GetDocumentUrl` 下载链接、`GetDialogAnalysisResult` 的 `ossUrl` 均为 **1 小时**，不要持久化缓存。
- **批量上限**：`GetDialogAnalysisResult` 中 `useUrl=true`（默认）最多返回 1000 个会话结果；`useUrl=false` 最多 10 个，超出部分被截断。`sessionIds` 与时间范围不可同时为空。
- **破坏性操作**：`DeleteLibrary` 会删除库及其全部文档；`DeleteDocument` 删除后原文不可查看、不可召回。
- **任务约束**：排队中或执行中的任务不可 `RebuildTask`。
- **流式能力差异**：`RunAgent`、`RunDialogAnalysis`、实时对话支持流式；`RealtimeDialogAssist` 明确不支持流式。
- **响应结构**：统一包含 `success`、`errCode`、`message`、`requestId`、`time`、`cost`、`data`；判断成功请以 `success`/`errCode` 为准，`cost` 常为 `null`。
- **计费**：解析、索引、召回、生成、会话分析、总结类接口均计费，批量任务前建议评估用量。

> **注意**：目录页中的 `RealTimeDialog`、`GetDialogDetail` 等条目缺少功能描述，`GetDialogDetail` 详情页也未提供 OpenAPI Explorer 调试链接，与其他接口不一致。集成这类接口时建议先在 Explorer 中确认参数与返回结构，或以最新线上 API 元数据为准。

## 来源文档

- [API参考](../../raw/application-user-guide/agent-development/application-gallery/tongyi-dianjin/api-reference-3.md) · [官网](https://help.aliyun.com/zh/model-studio/api-reference-3)
- [API概览](../../raw/_short/api-dianjin-2024-06-28-overview-f10a51c692c81d9e.md) · [官网](https://help.aliyun.com/zh/model-studio/api-dianjin-2024-06-28-overview)
- [授权信息](../../raw/_short/api-dianjin-2024-06-28-ram-302673c899672f09.md) · [官网](https://help.aliyun.com/zh/model-studio/api-dianjin-2024-06-28-ram)
- [服务接入点](../../raw/_short/api-dianjin-2024-06-28-endpoint-bdaa6c8d899dc0c1.md) · [官网](https://help.aliyun.com/zh/model-studio/api-dianjin-2024-06-28-endpoint)
- [UpdateDocumentChunk - 更新文档块内容](../../raw/_short/api-dianjin-2024-06-28-updatedocumentchunk-95f1a29a25b7c6b4.md) · [官网](https://help.aliyun.com/zh/model-studio/api-dianjin-2024-06-28-updatedocumentchunk)
- [GetAppConfig - 获取配置信息](../../raw/_short/api-dianjin-2024-06-28-getappconfig-f485996c5592f58d.md) · [官网](https://help.aliyun.com/zh/model-studio/api-dianjin-2024-06-28-getappconfig)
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
- [ReIndex - 重建索引](../../raw/_short/api-dianjin-2024-06-28-reindex-15ae475eaeb9f921.md) · [官网](https://help.aliyun.com/zh/model-studio/api-dianjin-2024-06-28-reindex)
- [UpdateLibrary - 更新文档库](../../raw/_short/api-dianjin-2024-06-28-updatelibrary-ca4fa6020b3343e7.md) · [官网](https://help.aliyun.com/zh/model-studio/api-dianjin-2024-06-28-updatelibrary)
- [DeleteLibrary - 删除文档库](../../raw/_short/api-dianjin-2024-06-28-deletelibrary-5b704daaf5dc6eab.md) · [官网](https://help.aliyun.com/zh/model-studio/api-dianjin-2024-06-28-deletelibrary)
- [RunLibraryChatGeneration - 文档库会话生成](../../raw/_short/api-dianjin-2024-06-28-runlibrarychatgeneration-aa6a43f9039346d0.md) · [官网](https://help.aliyun.com/zh/model-studio/api-dianjin-2024-06-28-runlibrarychatgeneration)
- [GetHistoryListByBizType - 根据业务类型获取对话历史记录](../../raw/_short/api-dianjin-2024-06-28-gethistorylistbybiztype-37e128c2a4d84a3d.md) · [官网](https://help.aliyun.com/zh/model-studio/api-dianjin-2024-06-28-gethistorylistbybiztype)
- [InvokePlugin - 调用插件](../../raw/_short/api-dianjin-2024-06-28-invokeplugin-0b57a6f398ea03af.md) · [官网](https://help.aliyun.com/zh/model-studio/api-dianjin-2024-06-28-invokeplugin)
- [平台能力-应用](../../raw/_short/api-dianjin-2024-06-28-dir-platform-capabilities-0c97405296f45b8f.md) · [官网](https://help.aliyun.com/zh/model-studio/api-dianjin-2024-06-28-dir-platform-capabilities-application)
- [EndToEndRealTimeDialog - 语音实时对话](../../raw/_short/api-dianjin-2024-06-28-endtoendrealtimedialog-789616a9d974ef61.md) · [官网](https://help.aliyun.com/zh/model-studio/api-dianjin-2024-06-28-endtoendrealtimedialog)
- [RunDialogAnalysis - 会话分析结果生成](../../raw/_short/api-dianjin-2024-06-28-rundialoganalysis-9d097046c0901d7d.md) · [官网](https://help.aliyun.com/zh/model-studio/api-dianjin-2024-06-28-rundialoganalysis)
- [平台能力-文档库](../../raw/_short/api-dianjin-2024-06-28-dir-platform-capabilities-394f0efc3033bb07.md) · [官网](https://help.aliyun.com/zh/model-studio/api-dianjin-2024-06-28-dir-platform-capabilities-document-library)
- [API目录](../../raw/_short/api-dianjin-2024-06-28-dir-a0f55549fe1a0d87.md) · [官网](https://help.aliyun.com/zh/model-studio/api-dianjin-2024-06-28-dir)
- [RunAgent - 运行智能体](../../raw/_short/api-dianjin-2024-06-28-runagent-291ba01f8150decb.md) · [官网](https://help.aliyun.com/zh/model-studio/api-dianjin-2024-06-28-runagent)
- [CreateDialog - 创建外呼会话](../../raw/_short/api-dianjin-2024-06-28-createdialog-4f1b6f52d296cff3.md) · [官网](https://help.aliyun.com/zh/model-studio/api-dianjin-2024-06-28-createdialog)
- [RealtimeDialogAssist - 实时会话辅助](../../raw/_short/api-dianjin-2024-06-28-realtimedialogassist-b7d92807b0722c04.md) · [官网](https://help.aliyun.com/zh/model-studio/api-dianjin-2024-06-28-realtimedialogassist)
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
- [GetTaskResult - 获取结果](../../raw/_short/api-dianjin-2024-06-28-gettaskresult-6d86ccbb347639e9.md) · [官网](https://help.aliyun.com/zh/model-studio/api-dianjin-2024-06-28-gettaskresult)
- [GetSummaryTaskResult - 获取财报总结任务结果](../../raw/_short/api-dianjin-2024-06-28-getsummarytaskresult-0ce802b1fbb0f4a2.md) · [官网](https://help.aliyun.com/zh/model-studio/api-dianjin-2024-06-28-getsummarytaskresult)
- [CreateQualityCheckTask - 创建质检任务](../../raw/_short/api-dianjin-2024-06-28-createqualitychecktask-7e856435445fc73e.md) · [官网](https://help.aliyun.com/zh/model-studio/api-dianjin-2024-06-28-createqualitychecktask)
- [GetQualityCheckTaskResult - 获取质检结果](../../raw/_short/api-dianjin-2024-06-28-getqualitychecktaskresult-fbfd65435be19a3a.md) · [官网](https://help.aliyun.com/zh/model-studio/api-dianjin-2024-06-28-getqualitychecktaskresult)
- [RecognizeIntention - 意图识别](../../raw/_short/api-dianjin-2024-06-28-recognizeintention-b7ec3836a14da8fd.md) · [官网](https://help.aliyun.com/zh/model-studio/api-dianjin-2024-06-28-recognizeintention)
- [GenDocQaResult - 根据文档解析问答QA](../../raw/_short/api-dianjin-2024-06-28-gendocqaresult-861ddce81b5e38cd.md) · [官网](https://help.aliyun.com/zh/model-studio/api-dianjin-2024-06-28-gendocqaresult)
- [UpdateQaLibrary - 更新QA问答库](../../raw/_short/api-dianjin-2024-06-28-updateqalibrary-1113de843f1bd0b6.md) · [官网](https://help.aliyun.com/zh/model-studio/api-dianjin-2024-06-28-updateqalibrary)
- [SubmitChatQuestion - 提交问题列表](../../raw/_short/api-dianjin-2024-06-28-submitchatquestion-015f8f190d5889df.md) · [官网](https://help.aliyun.com/zh/model-studio/api-dianjin-2024-06-28-submitchatquestion)
- [GetChatQuestionResp - 获取问答结果](../../raw/_short/api-dianjin-2024-06-28-getchatquestionresp-af6e2e087efc2119.md) · [官网](https://help.aliyun.com/zh/model-studio/api-dianjin-2024-06-28-getchatquestionresp)
- [RunChatResultGeneration - 对话结果生成](../../raw/_short/api-dianjin-2024-06-28-runchatresultgeneration-f618282b43943c42.md) · [官网](https://help.aliyun.com/zh/model-studio/api-dianjin-2024-06-28-runchatresultgeneration)
- [其他](../../raw/_short/api-dianjin-2024-06-28-dir-other-00eb1ad483361d3d.md) · [官网](https://help.aliyun.com/zh/model-studio/api-dianjin-2024-06-28-dir-other)
- [DashscopeAsyncTaskFinishEvent - Dashscope异步任务完成回调事件](../../raw/_short/api-dianjin-2024-06-28-dashscopeasynctaskfinishe-177ccb24aa56105f.md) · [官网](https://help.aliyun.com/zh/model-studio/api-dianjin-2024-06-28-dashscopeasynctaskfinishevent)
- [版本说明](../../raw/_short/api-dianjin-2024-06-28-changeset-fc41cc5113c8089e.md) · [官网](https://help.aliyun.com/zh/model-studio/api-dianjin-2024-06-28-changeset)
- [RealTimeDialog](../../raw/_short/api-dianjin-2024-06-28-realtimedialog-6e1584e95bab923f.md) · [官网](https://help.aliyun.com/zh/model-studio/api-dianjin-2024-06-28-realtimedialog)


