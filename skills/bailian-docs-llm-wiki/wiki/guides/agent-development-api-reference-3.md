# agent development api reference 3

本页汇总通义点金（产品代号 `DianJin`，API 版本 `2024-06-28`）在百炼平台上的 OpenAPI 参考，覆盖文档库管理、文档召回与会话生成、智能体运行、实时语音/会话辅助以及异步任务管理等能力。所有接口均为 ROA 风格，统一以 `/{workspaceId}/...` 作为路径前缀，通过阿里云 AccessKey 签名调用。本页面向集成开发者，聚焦接入方式、关键参数与硬性限制。

## 服务接入与鉴权

### 接入点

目前仅提供华北2（北京）地域，详见 [服务接入点](../../raw/_short/api-dianjin-2024-06-28-endpoint-bdaa6c8d899dc0c1.md)：

| 地域 | 地域 ID | 公网接入地址 | VPC 接入地址 |
| --- | --- | --- | --- |
| 华北2（北京） | cn-beijing | `dianjin.cn-beijing.aliyuncs.com` | `dianjin-vpc.cn-beijing.aliyuncs.com` |

### 签名与 SDK

- 采用 ROA 签名风格，推荐使用官方多语言 SDK（`DianJin` / `2024-06-28`），无需自行处理签名细节。
- 可在 OpenAPI Explorer 中直接调试接口并自动生成 SDK 示例代码。
- 自签名对接复杂度高（官方估计约 5 个工作日），建议先咨询技术支持。参见 [API概览](../../raw/_short/api-dianjin-2024-06-28-overview-f10a51c692c81d9e.md)。

### 前提条件

1. 已开通阿里云百炼服务与通义点金服务；
2. 已获取 `workspaceId`（业务空间标识，形如 `llm-xxxxx`）；
3. 已准备 AccessKey，建议使用仅具备 API 访问权限的 RAM 用户并按最小权限原则授权。

### RAM 授权

RamCode 为 `dianjin`，授权粒度为**操作级**，各接口的资源类型均为「全部资源」（`*`），不支持资源级授权。Action 命名规则为 `dianjin:<ApiName>`，例如 `dianjin:CreateLibrary`、`dianjin:RunAgent`。策略结构见 [授权信息](../../raw/_short/api-dianjin-2024-06-28-ram-302673c899672f09.md)：

```json
{
  "Version": "1",
  "Statement": [
    { "Effect": "Allow", "Action": "dianjin:RecallDocument", "Resource": "*" }
  ]
}
```

> **注意**：授权信息文档将访问级别定义为写入（Write）/读取（Read）/列出（List），但各接口详情页实际标注的是 `create`、`get`、`update`、`delete`、`none` 等值，且大量写操作（如 `UploadDocument`、`DeleteDocument`、`RunAgent`）标为 `none`。编写策略时请以 Action 名称为准，不要依赖访问级别推断读写语义。

## API 目录

完整分类见 [API目录](../../raw/_short/api-dianjin-2024-06-28-dir-a0f55549fe1a0d87.md)，分为「平台能力-文档库」「平台能力-应用」「其他」三组。

### 文档库（Library / Document / Chunk）

| API | 方法与路径（省略 `/{workspaceId}` 前缀） | 说明 |
| --- | --- | --- |
| CreateLibrary | `POST /api/library/create` | 创建文档库，可自定义向量索引与文本索引 |
| GetLibraryList | `GET /api/library/list` | 分页 + 关键词（名称/描述）搜索 |
| GetLibrary | `GET /api/library/get` | 查看索引等详细配置 |
| UpdateLibrary | `PUT /api/library/update` | 更新名称、描述、索引配置 |
| DeleteLibrary | `DELETE /api/library/delete` | **级联删除库内所有文档** |
| UploadDocument | `POST /api/library/document/upload` | 上传并自动解析、分块、建索引 |
| CreatePredefinedDocument | `POST /api/library/document/createPredefinedDocument` | 自定义构建文档块 |
| UpdateDocument | `POST /api/library/document/updateDocument` | 更新标题、meta |
| DeleteDocument | `POST /api/library/document/delete` | 按 `docIds` 批量删除 |
| GetDocumentList | `GET /api/library/listDocument` | 分页、按文档状态过滤 |
| GetFilterDocumentList | `POST /api/library/filterDocument` | 按元信息（and/or 条件）过滤 |
| GetDocumentUrl | `GET /api/library/document/url` | 下载链接，有效期 1 小时 |
| PreviewDocument | `GET /api/library/document/preview` | 返回下载链接、类型、标题 |
| GetParseResult | `POST /api/library/document/getParseResult` | 查询解析状态/结果 |
| ReIndex | `PUT /api/library/document/reIndex` | 重新解析、分块、建索引 |
| GetDocumentChunkList | `POST /api/library/getDocumentChunk` | 按 `docId` + `chunkIdList` 查询块 |
| UpdateDocumentChunk | `PUT /api/library/updateDocumentChunk` | 更新块文本内容 |
| RecallDocument | `POST /api/library/recallDocument` | 文本召回块，支持 topK、元信息过滤、块补全 |
| RunLibraryChatGeneration | `POST /api/run/library/chat/generation` | 基于文档库的 RAG 问答生成 |
| GetHistoryListByBizType | `GET /api/history/list` | 按 `bizType` 拉取对话历史 |
| GetAppConfig | `GET /api/app/config` | 获取 app 配置（含 embedding 类型列表） |
| InvokePlugin | `POST /api/plugin/invoke` | 调用插件，`params` 透传插件参数 |

### 应用与会话

| API | 方法与路径 | 说明 |
| --- | --- | --- |
| RunAgent | `POST /api/bot/thread/run` | 运行智能体，支持流式/非流式 |
| CreateDialog | `POST /api/virtualHuman/dialog/create` | 创建外呼会话，绑定剧本与 QA 库 |
| RealTimeDialog | `POST /api/realtime/dialog/chat` | 实时会话（需先 CreateDialog） |
| RealtimeDialogAssist | `POST /api/realtime/dialog/assist` | 实时会话辅助，返回多意图/标签/SOP，**不支持流式** |
| EndToEndRealTimeDialog | `GET /ws/realtime/dialog`（WebSocket） | 端到端语音实时对话：转写 + 意图识别 + 语音合成 |
| GetDialogDetail | `GET /api/virtualHuman/dialog/detail` | 会话详情 |
| GetDialogLog | `POST /api/dialog/log` | 对话记录与意图分析结果 |
| RunDialogAnalysis | `POST /api/virtualHuman/dialog/stream/analysis` | 流式获取会话分析结果 |
| CreateDialogAnalysisTask | `POST /api/virtualHuman/dialog/analysis/submit` | 提交离线会话分析任务 |
| GetDialogAnalysisResult | `POST /api/virtualHuman/dialog/analysis` | 按 sessionId 列表或时间范围批量取结果 |

### 异步任务

| API | 方法与路径 | 说明 |
| --- | --- | --- |
| CreateAnnualDocSummaryTask | `POST /api/task/summary/doc/annual` | 按年份总结文档，入参 `anaYears`、`docInfos` |
| CreateDocsSummaryTask | 见 API 目录 | 多文档总结任务 |
| GetTaskStatus | `GET /api/task/status` | 查询任务状态 |
| RebuildTask | `POST /api/task/rebuild` | 按 `taskIds` 重建任务 |
| EvictTask | `POST /api/task/evict` | 取消任务，返回任务 id |

任务状态枚举（`GetTaskStatus.data`）：`pending`（排队中）、`running`（运行中）、`success`、`error`、`evict`（被取消）、`invalid`（参数或依赖资源不可用）。

## 关键参数

### 通用

- `workspaceId`：路径参数，几乎所有接口必填。
- 响应统一为 `ResultCode` 包装：`success`、`errCode`、`message`、`requestId`、`time`、`cost`、`data`。判断成功请以 `success` / `errCode` 为准。
- 分页参数：`page`（页码，默认示例 1）、`pageSize`（每页记录数，示例 10）。

### 文档相关

- `libraryId`、`docId` / `documentId`、`chunkId`：三级标识，注意不同接口命名不一致（如 `DeleteDocument` 用 `docIds` 数组，`ReIndex` 用 `documentId`）。
- `UploadDocument.fileName`：必须带后缀；`data` 为文件元数据字符串（如 `{"category": "报告"}`），可用于召回过滤。
- `GetParseResult.useUrlResult`：为 `true` 时结果放在 `resultUrl`，`result` 为空。
- `RunLibraryChatGeneration`：`docIdList` 限定检索范围，`enableFollowUp`（多轮增强）、`enableMultiQuery`（query 拆分）等开关默认 `false`。

### 智能体与语音

`RunAgent` 关键参数见 [RunAgent - 运行智能体](../../raw/_short/api-dianjin-2024-06-28-runagent-291ba01f8150decb.md)：

| 参数 | 必填 | 说明 |
| --- | --- | --- |
| `botId` | 是 | 智能体 ID |
| `userContent` | 是 | 用户输入 |
| `modelId` | 否 | 为空时从智能体配置读取，示例 `qwen-plus` |
| `threadId` | 否 | 为空时新建会话 |
| `stream` | 否 | 流式/非流式 |

`EndToEndRealTimeDialog` 的模型参数：

- `asrModelId`：默认 `nls-base`，可选 `paraformer-realtime-v2`、`paraformer-realtime-8k-v2`；
- `ttsModelId`：默认 `nls-base`，支持 `cosyvoice-v2`；
- 另有 `inputFormat` 等音频格式参数，输入输出支持多种音频格式。

`CreateDialog` 必填 `playCode`（剧本编码）、`channel`（渠道）、`requestId`；可选 `qaLibraryList`、`enableLibrary`（意图库）、`selfDirected`（自主问答）。`RealTimeDialog.bizType` 默认 `mixIntentChat`，`metaData` 用于封装提示词变量。

## 使用方式

典型的文档库 RAG 集成流程：

1. `CreateLibrary` 创建文档库（按业务类别拆分库以隔离索引）；
2. `UploadDocument` 上传文件，或 `CreatePredefinedDocument` 直接写入自定义块；
3. 轮询 `GetParseResult` / `GetDocumentList` 确认解析与索引完成；
4. `RecallDocument` 做纯召回（自行拼 prompt），或 `RunLibraryChatGeneration` 直接得到总结回答；
5. 需要更新内容时用 `UpdateDocumentChunk` / `UpdateDocument`，结构性变更后用 `ReIndex` 重建。

智能体场景直接调用 `RunAgent`（传 `botId` + `userContent`，用 `threadId` 维持多轮）；外呼/坐席辅助场景先 `CreateDialog` 拿 `sessionId`，再走 `RealTimeDialog`（流式）或 `RealtimeDialogAssist`（非流式，多意图/SOP），事后用 `GetDialogLog`、`CreateDialogAnalysisTask` + `GetDialogAnalysisResult` 做分析。

## 限制和注意事项

- **文件限制**：`UploadDocument` 支持 pdf、doc、docx、markdown、ppt、pptx，单文件不超过 100MB，详见 [UploadDocument - 上传文档](../../raw/_short/api-dianjin-2024-06-28-uploaddocument-748599774e1f9b34.md)。
- **链接时效**：`GetDocumentUrl` 下载链接、`GetDialogAnalysisResult` 的 `ossUrl` 均为 1 小时有效，不要长期缓存。
- **批量上限**：`GetDialogAnalysisResult` 中 `useUrl=true`（默认）最多返回 1000 个会话结果；`useUrl=false` 仅支持 10 个会话，超出部分被截断。`sessionIds` 与 `startTime`/`endTime` 不可同时为空。
- **破坏性操作**：`DeleteLibrary` 会删除文档库及其关联的所有文档；`DeleteDocument` 删除后原文不可查看、不可召回，均不可逆。
- **任务重建约束**：`RebuildTask` 不允许重建处于队列中或执行中的任务，需先用 `GetTaskStatus` 确认状态或用 `EvictTask` 取消。
- **计费**：`UploadDocument`、`ReIndex`、`CreatePredefinedDocument`、`UpdateDocumentChunk`、`RunAgent`、`RunDialogAnalysis`、`CreateDialogAnalysisTask`、`CreateAnnualDocSummaryTask` 等接口涉及计费，调用前请确认通义点金的计费方式与价格。
- **地域单一**：仅 `cn-beijing` 提供接入点，跨地域调用需自行评估网络延迟；VPC 内调用请使用 `dianjin-vpc` 域名。

> **注意**：`GetLibrary` 的参数表将 `workspaceId` 标为「否」（非必填），而其余所有接口均标为必填，且路径中含 `{workspaceId}` 占位符。实际调用请始终传入 `workspaceId`，该处应为文档笔误。

> **注意**：`GetDocumentList` 把 `pageSize` 描述为「页数」，而 `GetLibraryList`、`GetHistoryListByBizType` 描述为「每页记录的数量」。按后者语义使用（每页条数）。

> **注意**：部分接口命名与 HTTP 方法不一致，如 `GetFilterDocumentList`、`GetDocumentChunkList`、`GetParseResult`、`GetDialogLog`、`GetDialogAnalysisResult` 实际为 `POST`，`DeleteDocument` 也是 `POST` 而非 `DELETE`。手写 HTTP 请求时不要按名称推断方法，以各接口「请求语法」为准。

## 来源文档

- [API参考](../../raw/application-user-guide/agent-development/application-gallery/tongyi-dianjin/api-reference-3.md) · [官网](https://help.aliyun.com/zh/model-studio/api-reference-3)
- [服务接入点](../../raw/_short/api-dianjin-2024-06-28-endpoint-bdaa6c8d899dc0c1.md) · [官网](https://help.aliyun.com/zh/model-studio/api-dianjin-2024-06-28-endpoint)
- [API概览](../../raw/_short/api-dianjin-2024-06-28-overview-f10a51c692c81d9e.md) · [官网](https://help.aliyun.com/zh/model-studio/api-dianjin-2024-06-28-overview)
- [授权信息](../../raw/_short/api-dianjin-2024-06-28-ram-302673c899672f09.md) · [官网](https://help.aliyun.com/zh/model-studio/api-dianjin-2024-06-28-ram)
- [API目录](../../raw/_short/api-dianjin-2024-06-28-dir-a0f55549fe1a0d87.md) · [官网](https://help.aliyun.com/zh/model-studio/api-dianjin-2024-06-28-dir)
- [平台能力-文档库](../../raw/_short/api-dianjin-2024-06-28-dir-platform-capabilities-394f0efc3033bb07.md) · [官网](https://help.aliyun.com/zh/model-studio/api-dianjin-2024-06-28-dir-platform-capabilities-document-library)
- [UpdateDocumentChunk - 更新文档块内容](../../raw/_short/api-dianjin-2024-06-28-updatedocumentchunk-95f1a29a25b7c6b4.md) · [官网](https://help.aliyun.com/zh/model-studio/api-dianjin-2024-06-28-updatedocumentchunk)
- [GetAppConfig - 获取配置信息](../../raw/_short/api-dianjin-2024-06-28-getappconfig-f485996c5592f58d.md) · [官网](https://help.aliyun.com/zh/model-studio/api-dianjin-2024-06-28-getappconfig)
- [CreateLibrary - 创建文档库](../../raw/_short/api-dianjin-2024-06-28-createlibrary-fe96c03f278c21a9.md) · [官网](https://help.aliyun.com/zh/model-studio/api-dianjin-2024-06-28-createlibrary)
- [UploadDocument - 上传文档](../../raw/_short/api-dianjin-2024-06-28-uploaddocument-748599774e1f9b34.md) · [官网](https://help.aliyun.com/zh/model-studio/api-dianjin-2024-06-28-uploaddocument)
- [GetLibraryList - 获取文档库列表](../../raw/_short/api-dianjin-2024-06-28-getlibrarylist-d4c0f01c6da10135.md) · [官网](https://help.aliyun.com/zh/model-studio/api-dianjin-2024-06-28-getlibrarylist)
- [GetLibrary - 获取文档库详情](../../raw/_short/api-dianjin-2024-06-28-getlibrary-4e60718f81cf43ec.md) · [官网](https://help.aliyun.com/zh/model-studio/api-dianjin-2024-06-28-getlibrary)
- [GetDocumentUrl - 获取文档的下载链接](../../raw/_short/api-dianjin-2024-06-28-getdocumenturl-177de44f49163647.md) · [官网](https://help.aliyun.com/zh/model-studio/api-dianjin-2024-06-28-getdocumenturl)
- [PreviewDocument - 预览文档](../../raw/_short/api-dianjin-2024-06-28-previewdocument-7cc9b2e89958a89a.md) · [官网](https://help.aliyun.com/zh/model-studio/api-dianjin-2024-06-28-previewdocument)
- [GetFilterDocumentList - 按元信息过滤查询文档列表](../../raw/_short/api-dianjin-2024-06-28-getfilterdocumentlist-10c5255d093607e7.md) · [官网](https://help.aliyun.com/zh/model-studio/api-dianjin-2024-06-28-getfilterdocumentlist)
- [GetDocumentList - 获取文档列表](../../raw/_short/api-dianjin-2024-06-28-getdocumentlist-97cc9f04612aafd3.md) · [官网](https://help.aliyun.com/zh/model-studio/api-dianjin-2024-06-28-getdocumentlist)
- [DeleteDocument - 删除文档](../../raw/_short/api-dianjin-2024-06-28-deletedocument-1cac7eaaa8be4c82.md) · [官网](https://help.aliyun.com/zh/model-studio/api-dianjin-2024-06-28-deletedocument)
- [UpdateDocument - 更新文档](../../raw/_short/api-dianjin-2024-06-28-updatedocument-9b247eb074c12c6d.md) · [官网](https://help.aliyun.com/zh/model-studio/api-dianjin-2024-06-28-updatedocument)
- [CreatePredefinedDocument - 创建预定义文档](../../raw/_short/api-dianjin-2024-06-28-createpredefineddocument-87ec6835919ceb8a.md) · [官网](https://help.aliyun.com/zh/model-studio/api-dianjin-2024-06-28-createpredefineddocument)
- [RecallDocument - 文档召回](../../raw/_short/api-dianjin-2024-06-28-recalldocument-fad6fb7e42441a58.md) · [官网](https://help.aliyun.com/zh/model-studio/api-dianjin-2024-06-28-recalldocument)
- [GetDocumentChunkList - 获取文档块列表](../../raw/_short/api-dianjin-2024-06-28-getdocumentchunklist-fcc333a65326dc4b.md) · [官网](https://help.aliyun.com/zh/model-studio/api-dianjin-2024-06-28-getdocumentchunklist)
- [ReIndex - 重建索引](../../raw/_short/api-dianjin-2024-06-28-reindex-15ae475eaeb9f921.md) · [官网](https://help.aliyun.com/zh/model-studio/api-dianjin-2024-06-28-reindex)
- [GetParseResult - 获取文档解析结果](../../raw/_short/api-dianjin-2024-06-28-getparseresult-bdc9de7bd8602bf1.md) · [官网](https://help.aliyun.com/zh/model-studio/api-dianjin-2024-06-28-getparseresult)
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
- [GetDialogDetail](../../raw/_short/api-dianjin-2024-06-28-getdialogdetail-afae609741520f70.md) · [官网](https://help.aliyun.com/zh/model-studio/api-dianjin-2024-06-28-getdialogdetail)
- [RealtimeDialogAssist - 实时会话辅助](../../raw/_short/api-dianjin-2024-06-28-realtimedialogassist-b7d92807b0722c04.md) · [官网](https://help.aliyun.com/zh/model-studio/api-dianjin-2024-06-28-realtimedialogassist)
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
- [GetTaskResult - 获取结果](../../raw/_short/api-dianjin-2024-06-28-gettaskresult-6d86ccbb347639e9.md) · [官网](https://help.aliyun.com/zh/model-studio/api-dianjin-2024-06-28-gettaskresult)
- [GetSummaryTaskResult - 获取财报总结任务结果](../../raw/_short/api-dianjin-2024-06-28-getsummarytaskresult-0ce802b1fbb0f4a2.md) · [官网](https://help.aliyun.com/zh/model-studio/api-dianjin-2024-06-28-getsummarytaskresult)
- [CreateQualityCheckTask - 创建质检任务](../../raw/_short/api-dianjin-2024-06-28-createqualitychecktask-7e856435445fc73e.md) · [官网](https://help.aliyun.com/zh/model-studio/api-dianjin-2024-06-28-createqualitychecktask)
- [GetQualityCheckTaskResult - 获取质检结果](../../raw/_short/api-dianjin-2024-06-28-getqualitychecktaskresult-fbfd65435be19a3a.md) · [官网](https://help.aliyun.com/zh/model-studio/api-dianjin-2024-06-28-getqualitychecktaskresult)
- [RecognizeIntention - 意图识别](../../raw/_short/api-dianjin-2024-06-28-recognizeintention-b7ec3836a14da8fd.md) · [官网](https://help.aliyun.com/zh/model-studio/api-dianjin-2024-06-28-recognizeintention)
- [SubmitChatQuestion - 提交问题列表](../../raw/_short/api-dianjin-2024-06-28-submitchatquestion-015f8f190d5889df.md) · [官网](https://help.aliyun.com/zh/model-studio/api-dianjin-2024-06-28-submitchatquestion)
- [GenDocQaResult - 根据文档解析问答QA](../../raw/_short/api-dianjin-2024-06-28-gendocqaresult-861ddce81b5e38cd.md) · [官网](https://help.aliyun.com/zh/model-studio/api-dianjin-2024-06-28-gendocqaresult)
- [UpdateQaLibrary - 更新QA问答库](../../raw/_short/api-dianjin-2024-06-28-updateqalibrary-1113de843f1bd0b6.md) · [官网](https://help.aliyun.com/zh/model-studio/api-dianjin-2024-06-28-updateqalibrary)
- [RunChatResultGeneration - 对话结果生成](../../raw/_short/api-dianjin-2024-06-28-runchatresultgeneration-f618282b43943c42.md) · [官网](https://help.aliyun.com/zh/model-studio/api-dianjin-2024-06-28-runchatresultgeneration)
- [GetChatQuestionResp - 获取问答结果](../../raw/_short/api-dianjin-2024-06-28-getchatquestionresp-af6e2e087efc2119.md) · [官网](https://help.aliyun.com/zh/model-studio/api-dianjin-2024-06-28-getchatquestionresp)
- [其他](../../raw/_short/api-dianjin-2024-06-28-dir-other-00eb1ad483361d3d.md) · [官网](https://help.aliyun.com/zh/model-studio/api-dianjin-2024-06-28-dir-other)
- [版本说明](../../raw/_short/api-dianjin-2024-06-28-changeset-fc41cc5113c8089e.md) · [官网](https://help.aliyun.com/zh/model-studio/api-dianjin-2024-06-28-changeset)
- [DashscopeAsyncTaskFinishEvent - Dashscope异步任务完成回调事件](../../raw/_short/api-dianjin-2024-06-28-dashscopeasynctaskfinishe-177ccb24aa56105f.md) · [官网](https://help.aliyun.com/zh/model-studio/api-dianjin-2024-06-28-dashscopeasynctaskfinishevent)


