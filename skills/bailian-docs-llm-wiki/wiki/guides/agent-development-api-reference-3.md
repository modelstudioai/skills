# agent development api reference 3

本页面汇总通义点金（DianJin）`2024-06-28` 版本 OpenAPI 的接入方式、接口分组与关键参数，覆盖文档库管理、文档召回与会话生成、智能体运行、实时语音/外呼会话及异步任务管理等能力。所有接口采用 ROA 签名风格，路径中统一携带业务空间标识 `workspaceId`，适用于在百炼平台上构建金融场景 Agent 应用的开发者。

## 接入准备

### 前提条件

调用任何接口前需满足：

- 已开通阿里云百炼服务和通义点金服务；
- 已获取 `workspaceId`（业务空间 ID，形如 `llm-xxxxx`），作为几乎所有接口的路径参数；
- 已准备 AccessKey。建议使用仅具备 API 访问权限的 RAM 用户，并按最小权限原则配置策略，避免直接使用主账号 AK。

详见 [API概览](../../raw/_short/api-dianjin-2024-06-28-overview-f10a51c692c81d9e.md)。

### 签名与 SDK

产品标识为 `DianJin/2024-06-28`，OpenAPI 采用 **ROA** 签名风格。官方提供多语言预置 SDK，推荐直接下载 SDK 调用；自签名对接复杂度高（约需 5 个工作日），如有特殊需求建议先通过服务钉钉群（147535001692）获取指导。

每个接口均可在 OpenAPI Explorer 中在线调试并自动生成 SDK 示例代码，地址格式为：

```text
https://api.aliyun.com/api/DianJin/2024-06-28/{ApiName}
```

### 服务接入点

目前仅提供华北2（北京）地域，参见 [服务接入点](../../raw/_short/api-dianjin-2024-06-28-endpoint-bdaa6c8d899dc0c1.md)：

| 地域 | 地域 ID | 公网接入地址 | VPC 接入地址 |
| --- | --- | --- | --- |
| 华北2（北京） | cn-beijing | dianjin.cn-beijing.aliyuncs.com | dianjin-vpc.cn-beijing.aliyuncs.com |

### RAM 授权

RAM 代码（RamCode）为 `dianjin`，授权粒度为**操作级**。所有已收录接口的资源类型均为「全部资源」（`*`），即暂不支持资源级授权，也不支持产品自定义条件关键字。策略示例：

```json
{
  "Version": "1",
  "Statement": [
    {
      "Effect": "Allow",
      "Action": ["dianjin:RecallDocument", "dianjin:GetLibraryList"],
      "Resource": "*"
    }
  ]
}
```

完整 Action 列表见 [授权信息](../../raw/_short/api-dianjin-2024-06-28-ram-302673c899672f09.md)。

> **注意**：[授权信息](../../raw/_short/api-dianjin-2024-06-28-ram-302673c899672f09.md) 中说明访问级别取值为写入（Write）、读取（Read）、列出（List），但各接口详情页实际标注的是 `get` / `create` / `update` / `delete` / `none`。其中大量写操作（如 `UploadDocument`、`DeleteDocument`、`RunAgent`）被标为 `none`，编写策略时请以 Action 名称为准，不要依赖访问级别做批量筛选。

## 接口分组总览

按 [API目录](../../raw/_short/api-dianjin-2024-06-28-dir-a0f55549fe1a0d87.md) 划分为三类：平台能力-文档库、平台能力-应用、其他。

### 平台能力-文档库

| API | 方法与路径 | 用途 |
| --- | --- | --- |
| CreateLibrary | `POST /{workspaceId}/api/library/create` | 创建文档库，隔离文档与索引 |
| GetLibrary | `GET /{workspaceId}/api/library/get` | 查看文档库配置详情 |
| GetLibraryList | `GET /{workspaceId}/api/library/list` | 分页/关键词查询文档库 |
| UpdateLibrary | `PUT /{workspaceId}/api/library/update` | 更新名称、描述、索引配置 |
| DeleteLibrary | `DELETE /{workspaceId}/api/library/delete` | 删除文档库及其全部文档 |
| UploadDocument | `POST /{workspaceId}/api/library/document/upload` | 上传文档并解析、分块、建索引 |
| CreatePredefinedDocument | `POST /{workspaceId}/api/library/document/createPredefinedDocument` | 自定义构建文档块 |
| UpdateDocument | `POST /{workspaceId}/api/library/document/updateDocument` | 更新标题、元数据 |
| DeleteDocument | `POST /{workspaceId}/api/library/document/delete` | 批量删除文档 |
| GetDocumentList | `GET /{workspaceId}/api/library/listDocument` | 分页/按状态查询文档 |
| GetFilterDocumentList | `POST /{workspaceId}/api/library/filterDocument` | 按元信息条件过滤文档 |
| GetDocumentUrl | `GET /{workspaceId}/api/library/document/url` | 获取下载链接（有效期 1 小时） |
| PreviewDocument | `GET /{workspaceId}/api/library/document/preview` | 预览文档（含链接、类型、标题） |
| GetParseResult | `POST /{workspaceId}/api/library/document/getParseResult` | 查询解析状态与解析结果 |
| ReIndex | `PUT /{workspaceId}/api/library/document/reIndex` | 重新解析、分块、建索引 |
| GetDocumentChunkList | `POST /{workspaceId}/api/library/getDocumentChunk` | 获取文档块列表 |
| UpdateDocumentChunk | `PUT /{workspaceId}/api/library/updateDocumentChunk` | 更新文档块文本 |
| RecallDocument | `POST /{workspaceId}/api/library/recallDocument` | 文本召回文档块 |
| RunLibraryChatGeneration | `POST /{workspaceId}/api/run/library/chat/generation` | 文档库 RAG 问答生成 |
| GetHistoryListByBizType | `GET /{workspaceId}/api/history/list` | 按业务类型查对话历史 |
| InvokePlugin | `POST /{workspaceId}/api/plugin/invoke` | 调用插件 |
| GetAppConfig | `GET /{workspaceId}/api/app/config` | 获取 app 配置（含 embedding 类型列表） |

### 平台能力-应用

| API | 方法与路径 | 用途 |
| --- | --- | --- |
| RunAgent | `POST /{workspaceId}/api/bot/thread/run` | 运行智能体，支持流式/非流式 |
| CreateDialog | `POST /{workspaceId}/api/virtualHuman/dialog/create` | 创建外呼会话 |
| RealTimeDialog | `POST /{workspaceId}/api/realtime/dialog/chat` | 实时会话 |
| RealtimeDialogAssist | `POST /{workspaceId}/api/realtime/dialog/assist` | 实时会话辅助（多意图/标签/SOP） |
| EndToEndRealTimeDialog | `GET /{workspaceId}/ws/realtime/dialog` | WebSocket 端到端语音对话 |
| GetDialogDetail | `GET /{workspaceId}/api/virtualHuman/dialog/detail` | 会话详情 |
| GetDialogLog | `POST /{workspaceId}/api/dialog/log` | 对话记录与意图分析 |
| RunDialogAnalysis | `POST /{workspaceId}/api/virtualHuman/dialog/stream/analysis` | 流式获取会话分析结果 |
| CreateDialogAnalysisTask | `POST /{workspaceId}/api/virtualHuman/dialog/analysis/submit` | 提交离线会话分析任务 |
| GetDialogAnalysisResult | `POST /{workspaceId}/api/virtualHuman/dialog/analysis` | 批量获取会话分析结果 |
| CreateDocsSummaryTask | `POST /{workspaceId}/api/task/summary/docs` | 多文档总结任务 |
| GetTaskStatus | `GET /{workspaceId}/api/task/status` | 查询任务状态 |
| RebuildTask | `POST /{workspaceId}/api/task/rebuild` | 重建任务 |
| EvictTask | `POST /{workspaceId}/api/task/evict` | 取消任务 |

## 关键参数说明

### 文档库与索引

[CreateLibrary - 创建文档库](../../raw/_short/api-dianjin-2024-06-28-createlibrary-fe96c03f278c21a9.md) 用于隔离文档信息与索引信息，支持自定义向量索引和文本索引格式。若业务需要按类别做自然语言检索，建议创建多个文档库分别承载不同类型数据，而不是把所有文档塞进同一个库。可先调用 `GetAppConfig` 获取可用的 `embeddingTypeList` 再决定索引配置。

### 文档上传

[UploadDocument - 上传文档](../../raw/_short/api-dianjin-2024-06-28-uploaddocument-748599774e1f9b34.md) 会触发解析、分块、构建索引的完整流程，属于计费操作。

- `fileName`（必填）：完整文件名含后缀，支持 `pdf`、`doc`、`docx`、`markdown`、`ppt`、`pptx`；
- 文件大小限制 **100 MB**；
- `data`：文件元数据（JSON 字符串），可在召回时作为筛选条件，例如 `{"category": "报告"}`。

上传后可用 `GetParseResult` 轮询解析状态；该接口的 `useUrlResult=true` 时解析结果放在 `resultUrl` 中、`result` 为空，适合大文档场景。

### 召回与 RAG 问答

[RecallDocument - 文档召回](../../raw/_short/api-dianjin-2024-06-28-recalldocument-fad6fb7e42441a58.md) 根据文本从文档库召回文档块，可设置召回数量（topK）、按元信息 `filters` 过滤，并选择是否对文档块做上下文补全。

若需要「检索 + 总结」一体化输出，使用 `RunLibraryChatGeneration`，主要开关：

| 参数 | 类型 | 说明 |
| --- | --- | --- |
| docIdList | array\<string\> | 限定参与问答的文档范围 |
| enableFollowUp | boolean | 多轮增强，默认 false |
| enableMultiQuery | boolean | query 拆分，默认 false |

对话历史通过 `GetHistoryListByBizType` 查询，`bizType` 目前支持 `LlmChat`（模型问答）与 `LibraryChat`（文档库问答）；当 `bizType=LibraryChat` 时，`bizId` 传文档库 ID。

### 智能体运行

[RunAgent - 运行智能体](../../raw/_short/api-dianjin-2024-06-28-runagent-291ba01f8150decb.md) 是构建 Agent 应用的核心入口：

| 参数 | 必填 | 说明 |
| --- | --- | --- |
| botId | 是 | 智能体 ID |
| userContent | 是 | 用户输入 |
| threadId | 否 | 会话 ID，为空时新建会话 |
| modelId | 否 | 模型 ID（如 `qwen-plus`），为空时读取智能体配置中的模型 |
| stream | 否 | 是否流式返回 |

典型用法：首轮不传 `threadId`，从响应中取出会话 ID，后续轮次带上同一 `threadId` 维持上下文。

### 实时语音与外呼会话

- [EndToEndRealTimeDialog - 语音实时对话](../../raw/_short/api-dianjin-2024-06-28-endtoendrealtimedialog-789616a9d974ef61.md) 走 **WebSocket** 协议（`GET /{workspaceId}/ws/realtime/dialog`），一次连接完成语音转写、意图识别、话术语音合成。`asrModelId` 默认 `nls-base`，可选 `paraformer-realtime-v2`、`paraformer-realtime-8k-v2`；`ttsModelId` 默认 `nls-base`，支持 `cosyvoice-v2`。
- 文本侧外呼链路为：`CreateDialog`（传 `playCode` 剧本编码、`channel` 渠道、`requestId`，可选 `qaLibraryList`、`enableLibrary`、`selfDirected`）→ `RealTimeDialog` 或 `RealtimeDialogAssist`。
- `RealTimeDialog` 的 `bizType` 默认 `mixIntentChat`，可通过 `analysis`、`recommend` 控制分析与意图推荐，`metaData` 用于封装提示词变量。
- `RealtimeDialogAssist` 可返回多个意图、标签和 SOP 流程，但**不支持流式返回**，与 `RealTimeDialog` 定位不同，坐席辅助类场景应选前者。

### 异步任务

`CreateDialogAnalysisTask`、`CreateDocsSummaryTask` 等提交后返回 `taskId`，随后用 `GetTaskStatus` 轮询。状态枚举：

| 状态 | 含义 |
| --- | --- |
| pending | 排队中 |
| running | 运行中 |
| success | 成功 |
| error | 失败 |
| evict | 被取消 |
| invalid | 参数或依赖资源状态不可用 |

`RebuildTask` 支持批量传 `taskIds`，但**队列中或执行中的任务不可重建**，需先等待终态或调用 `EvictTask` 取消。

`GetDialogAnalysisResult` 的容量随 `useUrl` 变化：

- `useUrl=true`（默认）：返回 OSS 链接，有效期 1 小时，最多 1000 个会话，超出只返回前 1000 个；
- `useUrl=false`：直接返回分析结果，最多 10 个会话，超出只返回前 10 个。

`sessionIds` 与 `startTime`/`endTime` 二者不可同时为空；`sessionIds` 非空时按 ID 查询，时间范围被忽略。

## 通用返回结构

多数接口返回统一包装体：

```json
{
  "success": true,
  "errCode": "0",
  "message": "ok",
  "requestId": "44BD277A-87F9-5310-8D63-3E6645F1DA85",
  "time": "2024-04-24 11:54:34",
  "cost": 0,
  "dataType": null,
  "data": {}
}
```

`data` 为业务数据，列表类接口在 `data` 中包含 `currentPage`、`pageSize`、`records` 等分页字段。建议以 `success` 与 `errCode` 判定结果，出错时保留 `requestId` 便于排查。

> **注意**：`errCode` 在参数表中声明为 `string`（示例 `"0"`），但部分接口（如 EvictTask）的返回示例里写作数字 `0`；`data` 也存在声明 `string` 而示例为数字的情况。反序列化时请做宽松处理，不要强绑定类型。

## 限制与注意事项

1. **地域限制**：当前仅有 cn-beijing 接入点，跨地域部署需评估公网/VPC 网络延迟。
2. **计费接口**：`UploadDocument`、`UpdateDocumentChunk`、`CreatePredefinedDocument`、`ReIndex`、`RunAgent`、`RunDialogAnalysis`、`RealTimeDialog`、`RealtimeDialogAssist`、`CreateDialogAnalysisTask`、`RebuildTask`、`CreateDocsSummaryTask` 等在文档中明确提示需先了解通义点金的收费方式与价格，批量调用前务必确认配额与成本。
3. **破坏性操作**：`DeleteLibrary` 会连带删除库内所有文档；`DeleteDocument` 删除后原始文档不可查看、也无法再被召回。生产环境建议加二次确认与软删除层。
4. **链接时效**：`GetDocumentUrl`、`PreviewDocument` 返回的下载链接以及 `GetDialogAnalysisResult`（`useUrl=true`）的 OSS 链接均为 **1 小时**有效，不要持久化缓存。
5. **分页与截断**：列表接口普遍使用 `page` / `pageSize`；`GetDialogAnalysisResult` 存在静默截断（1000 / 10 条上限），大批量分析需自行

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


