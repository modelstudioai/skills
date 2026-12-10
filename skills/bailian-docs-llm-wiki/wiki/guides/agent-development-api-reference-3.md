# agent development api reference 3

通义点金（DianJin/2024-06-28）是百炼平台面向金融场景的智能体开发 API，提供文档库管理、智能体运行、实时对话和会话分析等能力。本文档汇总其 API 体系结构、核心接口参数和使用约束，帮助开发者快速完成接入。

## 服务接入与认证

### 接入点

当前仅支持华北2（北京）地域：

| 网络类型 | 接入地址 |
|---------|---------|
| 公网 | `dianjin.cn-beijing.aliyuncs.com` |
| VPC | `dianjin-vpc.cn-beijing.aliyuncs.com` |

详见 [服务接入点](../../raw/_short/api-dianjin-2024-06-28-endpoint-bdaa6c8d899dc0c1.md)。

### 签名与 SDK

API 采用 **ROA 签名风格**，已封装多语言预置 SDK。建议优先使用 SDK 调用；如需自签名对接，预计耗时约 5 个工作日，可联系钉钉群（147535001692）获取指导。

### RAM 授权

RAM 代码为 `dianjin`，授权粒度为**操作级**。所有接口的资源类型均为"全部资源"（`*`），不支持资源级细粒度授权。权限策略示例：

```json
{
  "Version": "1",
  "Statement": [{
    "Effect": "Allow",
    "Action": "dianjin:RunAgent",
    "Resource": "*"
  }]
}
```

建议使用 RAM 用户并遵循最小权限原则，避免直接使用主账号 AccessKey。详见 [授权信息](../../raw/_short/api-dianjin-2024-06-28-ram-302673c899672f09.md)。

## API 分类总览

根据 [API目录](../../raw/_short/api-dianjin-2024-06-28-dir-a0f55549fe1a0d87.md)，接口分为三大类：

### 平台能力 - 文档库

覆盖文档库全生命周期管理和检索召回：

| 接口 | HTTP 方法 | 路径 | 说明 |
|------|-----------|------|------|
| CreateLibrary | POST | `/{workspaceId}/api/library/create` | 创建文档库，支持自定义向量/文本索引 |
| GetLibraryList | GET | `/{workspaceId}/api/library/list` | 分页查询文档库列表 |
| GetLibrary | GET | `/{workspaceId}/api/library/get` | 获取文档库详情及索引配置 |
| UpdateLibrary | PUT | `/{workspaceId}/api/library/update` | 更新名称、描述、索引配置 |
| DeleteLibrary | DELETE | `/{workspaceId}/api/library/delete` | ⚠️ 删除文档库及其所有关联文档 |
| UploadDocument | POST | `/{workspaceId}/api/library/document/upload` | 上传文档并自动解析、分块、建索引 |
| RecallDocument | POST | `/{workspaceId}/api/library/recallDocument` | 基于文本的文档块召回 |
| RunLibraryChatGeneration | POST | `/{workspaceId}/api/run/library/chat/generation` | 文档库 RAG 问答生成 |
| ReIndex | PUT | `/{workspaceId}/api/library/document/reIndex` | 重建指定文档的索引 |

### 平台能力 - 应用

涵盖智能体运行、实时对话和任务管理：

| 接口 | HTTP 方法 | 路径 | 说明 |
|------|-----------|------|------|
| RunAgent | POST | `/{workspaceId}/api/bot/thread/run` | 运行智能体，支持流式/非流式 |
| EndToEndRealTimeDialog | GET (WebSocket) | `/{workspaceId}/ws/realtime/dialog` | 端到端语音实时对话 |
| CreateDialog | POST | `/{workspaceId}/api/virtualHuman/dialog/create` | 创建外呼会话 |
| RealTimeDialog | POST | `/{workspaceId}/api/realtime/dialog/chat` | 实时会话（需先 CreateDialog） |
| RealtimeDialogAssist | POST | `/{workspaceId}/api/realtime/dialog/assist` | 实时会话辅助，返回意图/标签/SOP |
| CreateDocsSummaryTask | POST | `/{workspaceId}/api/task/summary/docs` | 创建多文档总结任务 |
| GetTaskStatus | GET | `/{workspaceId}/api/task/status` | 查询异步任务状态 |

### 其他

包括 InvokePlugin（插件调用）、GetAppConfig（获取配置）、GetHistoryListByBizType（对话历史）等辅助接口。

## 关键参数说明

### 公共路径参数

所有接口均需 `workspaceId`（业务空间 ID，格式如 `llm-xxxxx`），作为 URL 路径的一部分。

> **注意**：[GetLibrary](../../raw/_short/api-dianjin-2024-06-28-getlibrary-4e60718f81cf43ec.md) 文档中 `workspaceId` 标注为"否"（非必填），但其他所有接口均标注为"是"（必填）。实际调用时建议始终传入该参数。

### RunAgent 核心参数

| 参数 | 类型 | 必填 | 说明 |
|------|------|------|------|
| botId | string | 是 | 智能体 ID |
| userContent | string | 是 | 用户输入文本 |
| stream | boolean | 否 | 是否流式返回 |
| modelId | string | 否 | 模型 ID（如 `qwen-plus`），为空则从智能体配置读取 |
| threadId | string | 否 | 会话 ID，为空时新建会话 |

### UploadDocument 文件限制

- 支持格式：pdf、doc、docx、markdown、ppt、pptx
- 文件大小上限：**100MB**
- 可通过 `data` 字段附加元数据用于召回过滤

### EndToEndRealTimeDialog 语音模型

| 参数 | 默认值 | 可选值 |
|------|--------|--------|
| asrModelId | nls-base | paraformer-realtime-v2、paraformer-realtime-8k-v2 |
| ttsModelId | nls-base | cosyvoice-v2 |

### 异步任务状态枚举

通过 [GetTaskStatus](../../raw/_short/api-dianjin-2024-06-28-gettaskstatus-8e77d88df65964dc.md) 查询，返回值包括：

- `pending` — 排队中
- `running` — 运行中
- `success` — 成功
- `error` — 失败
- `evict` — 被取消
- `invalid` — 参数/依赖资源不可用

## 使用方式

### 前提条件

1. 开通阿里云百炼服务和通义点金服务
2. 获取 workspaceId（在百炼控制台"我的应用"中查看）
3. 准备 AccessKey（建议使用 RAM 用户）

### 典型调用流程

**文档库 RAG 问答：**
```
CreateLibrary → UploadDocument → (等待解析完成) → RunLibraryChatGeneration
```

**智能体对话：**
```
RunAgent(botId, userContent, stream=true)
→ 复用返回的 threadId 进行多轮对话
```

**外呼实时对话：**
```
CreateDialog(playCode, channel) → RealTimeDialog(sessionId, ...)
→ GetDialogLog / RunDialogAnalysis
```

**异步任务（多文档总结/会话分析）：**
```
CreateDocsSummaryTask / CreateDialogAnalysisTask
→ 轮询 GetTaskStatus
→ 获取结果
```

### 调试工具

所有接口均可在 [OpenAPI Explorer](https://api.aliyun.com/api/DianJin/2024-06-28/) 中在线调试，自动生成 SDK 代码示例。

## 限制与注意事项

1. **计费接口**：UploadDocument、UpdateDocumentChunk、CreatePredefinedDocument、ReIndex、RunAgent、RunDialogAnalysis、RealTimeDialog、RealtimeDialogAssist、CreateDialogAnalysisTask、CreateDocsSummaryTask、RebuildTask 等涉及模型调用的接口会产生费用，调用前请确认计费规则。

2. **文档下载链接有效期**：GetDocumentUrl 返回的链接过期时间为 **1 小时**。

3. **会话分析批量限制**：GetDialogAnalysisResult 中 `useUrl=true` 时最多支持 1000 个会话，`useUrl=false` 时仅支持 10 个会话。

4. **任务重建约束**：RebuildTask 不可对队列中或执行中的任务进行重建，需等待任务完成或取消后再操作。

5. **DeleteLibrary 不可逆**：删除文档库会同时删除其关联的所有文档，无法恢复。

6. **RealtimeDialogAssist 与 RealTimeDialog 的区别**：会话辅助接口可返回多个意图、标签和 SOP 流程，但**不支持流式返回**；实时会话接口支持流式。

## 来源文档

- [API概览](../../raw/_short/api-dianjin-2024-06-28-overview-f10a51c692c81d9e.md) · [官网](https://help.aliyun.com/zh/model-studio/api-dianjin-2024-06-28-overview)
- [API参考](../../raw/application-user-guide/agent-development/application-gallery/tongyi-dianjin/api-reference-3.md) · [官网](https://help.aliyun.com/zh/model-studio/api-reference-3)
- [服务接入点](../../raw/_short/api-dianjin-2024-06-28-endpoint-bdaa6c8d899dc0c1.md) · [官网](https://help.aliyun.com/zh/model-studio/api-dianjin-2024-06-28-endpoint)
- [API目录](../../raw/_short/api-dianjin-2024-06-28-dir-a0f55549fe1a0d87.md) · [官网](https://help.aliyun.com/zh/model-studio/api-dianjin-2024-06-28-dir)
- [授权信息](../../raw/_short/api-dianjin-2024-06-28-ram-302673c899672f09.md) · [官网](https://help.aliyun.com/zh/model-studio/api-dianjin-2024-06-28-ram)
- [GetAppConfig - 获取配置信息](../../raw/_short/api-dianjin-2024-06-28-getappconfig-f485996c5592f58d.md) · [官网](https://help.aliyun.com/zh/model-studio/api-dianjin-2024-06-28-getappconfig)
- [平台能力-文档库](../../raw/_short/api-dianjin-2024-06-28-dir-platform-capabilities-394f0efc3033bb07.md) · [官网](https://help.aliyun.com/zh/model-studio/api-dianjin-2024-06-28-dir-platform-capabilities-document-library)
- [UpdateDocumentChunk - 更新文档块内容](../../raw/_short/api-dianjin-2024-06-28-updatedocumentchunk-95f1a29a25b7c6b4.md) · [官网](https://help.aliyun.com/zh/model-studio/api-dianjin-2024-06-28-updatedocumentchunk)
- [GetLibraryList - 获取文档库列表](../../raw/_short/api-dianjin-2024-06-28-getlibrarylist-d4c0f01c6da10135.md) · [官网](https://help.aliyun.com/zh/model-studio/api-dianjin-2024-06-28-getlibrarylist)
- [GetLibrary - 获取文档库详情](../../raw/_short/api-dianjin-2024-06-28-getlibrary-4e60718f81cf43ec.md) · [官网](https://help.aliyun.com/zh/model-studio/api-dianjin-2024-06-28-getlibrary)
- [CreateLibrary - 创建文档库](../../raw/_short/api-dianjin-2024-06-28-createlibrary-fe96c03f278c21a9.md) · [官网](https://help.aliyun.com/zh/model-studio/api-dianjin-2024-06-28-createlibrary)
- [UploadDocument - 上传文档](../../raw/_short/api-dianjin-2024-06-28-uploaddocument-748599774e1f9b34.md) · [官网](https://help.aliyun.com/zh/model-studio/api-dianjin-2024-06-28-uploaddocument)
- [GetDocumentUrl - 获取文档的下载链接](../../raw/_short/api-dianjin-2024-06-28-getdocumenturl-177de44f49163647.md) · [官网](https://help.aliyun.com/zh/model-studio/api-dianjin-2024-06-28-getdocumenturl)
- [PreviewDocument - 预览文档](../../raw/_short/api-dianjin-2024-06-28-previewdocument-7cc9b2e89958a89a.md) · [官网](https://help.aliyun.com/zh/model-studio/api-dianjin-2024-06-28-previewdocument)
- [GetFilterDocumentList - 按元信息过滤查询文档列表](../../raw/_short/api-dianjin-2024-06-28-getfilterdocumentlist-10c5255d093607e7.md) · [官网](https://help.aliyun.com/zh/model-studio/api-dianjin-2024-06-28-getfilterdocumentlist)
- [GetDocumentList - 获取文档列表](../../raw/_short/api-dianjin-2024-06-28-getdocumentlist-97cc9f04612aafd3.md) · [官网](https://help.aliyun.com/zh/model-studio/api-dianjin-2024-06-28-getdocumentlist)
- [DeleteDocument - 删除文档](../../raw/_short/api-dianjin-2024-06-28-deletedocument-1cac7eaaa8be4c82.md) · [官网](https://help.aliyun.com/zh/model-studio/api-dianjin-2024-06-28-deletedocument)
- [CreatePredefinedDocument - 创建预定义文档](../../raw/_short/api-dianjin-2024-06-28-createpredefineddocument-87ec6835919ceb8a.md) · [官网](https://help.aliyun.com/zh/model-studio/api-dianjin-2024-06-28-createpredefineddocument)
- [UpdateDocument - 更新文档](../../raw/_short/api-dianjin-2024-06-28-updatedocument-9b247eb074c12c6d.md) · [官网](https://help.aliyun.com/zh/model-studio/api-dianjin-2024-06-28-updatedocument)
- [RecallDocument - 文档召回](../../raw/_short/api-dianjin-2024-06-28-recalldocument-fad6fb7e42441a58.md) · [官网](https://help.aliyun.com/zh/model-studio/api-dianjin-2024-06-28-recalldocument)
- [GetDocumentChunkList - 获取文档块列表](../../raw/_short/api-dianjin-2024-06-28-getdocumentchunklist-fcc333a65326dc4b.md) · [官网](https://help.aliyun.com/zh/model-studio/api-dianjin-2024-06-28-getdocumentchunklist)
- [GetParseResult - 获取文档解析结果](../../raw/_short/api-dianjin-2024-06-28-getparseresult-bdc9de7bd8602bf1.md) · [官网](https://help.aliyun.com/zh/model-studio/api-dianjin-2024-06-28-getparseresult)
- [UpdateLibrary - 更新文档库](../../raw/_short/api-dianjin-2024-06-28-updatelibrary-ca4fa6020b3343e7.md) · [官网](https://help.aliyun.com/zh/model-studio/api-dianjin-2024-06-28-updatelibrary)
- [ReIndex - 重建索引](../../raw/_short/api-dianjin-2024-06-28-reindex-15ae475eaeb9f921.md) · [官网](https://help.aliyun.com/zh/model-studio/api-dianjin-2024-06-28-reindex)
- [DeleteLibrary - 删除文档库](../../raw/_short/api-dianjin-2024-06-28-deletelibrary-5b704daaf5dc6eab.md) · [官网](https://help.aliyun.com/zh/model-studio/api-dianjin-2024-06-28-deletelibrary)
- [RunLibraryChatGeneration - 文档库会话生成](../../raw/_short/api-dianjin-2024-06-28-runlibrarychatgeneration-aa6a43f9039346d0.md) · [官网](https://help.aliyun.com/zh/model-studio/api-dianjin-2024-06-28-runlibrarychatgeneration)
- [GetHistoryListByBizType - 根据业务类型获取对话历史记录](../../raw/_short/api-dianjin-2024-06-28-gethistorylistbybiztype-37e128c2a4d84a3d.md) · [官网](https://help.aliyun.com/zh/model-studio/api-dianjin-2024-06-28-gethistorylistbybiztype)
- [平台能力-应用](../../raw/_short/api-dianjin-2024-06-28-dir-platform-capabilities-0c97405296f45b8f.md) · [官网](https://help.aliyun.com/zh/model-studio/api-dianjin-2024-06-28-dir-platform-capabilities-application)
- [InvokePlugin - 调用插件](../../raw/_short/api-dianjin-2024-06-28-invokeplugin-0b57a6f398ea03af.md) · [官网](https://help.aliyun.com/zh/model-studio/api-dianjin-2024-06-28-invokeplugin)
- [EndToEndRealTimeDialog - 语音实时对话](../../raw/_short/api-dianjin-2024-06-28-endtoendrealtimedialog-789616a9d974ef61.md) · [官网](https://help.aliyun.com/zh/model-studio/api-dianjin-2024-06-28-endtoendrealtimedialog)
- [RunDialogAnalysis - 会话分析结果生成](../../raw/_short/api-dianjin-2024-06-28-rundialoganalysis-9d097046c0901d7d.md) · [官网](https://help.aliyun.com/zh/model-studio/api-dianjin-2024-06-28-rundialoganalysis)
- [CreateDialog - 创建外呼会话](../../raw/_short/api-dianjin-2024-06-28-createdialog-4f1b6f52d296cff3.md) · [官网](https://help.aliyun.com/zh/model-studio/api-dianjin-2024-06-28-createdialog)
- [RunAgent - 运行智能体](../../raw/_short/api-dianjin-2024-06-28-runagent-291ba01f8150decb.md) · [官网](https://help.aliyun.com/zh/model-studio/api-dianjin-2024-06-28-runagent)
- [RealTimeDialog](../../raw/_short/api-dianjin-2024-06-28-realtimedialog-6e1584e95bab923f.md) · [官网](https://help.aliyun.com/zh/model-studio/api-dianjin-2024-06-28-realtimedialog)
- [RealtimeDialogAssist - 实时会话辅助](../../raw/_short/api-dianjin-2024-06-28-realtimedialogassist-b7d92807b0722c04.md) · [官网](https://help.aliyun.com/zh/model-studio/api-dianjin-2024-06-28-realtimedialogassist)
- [GetDialogDetail](../../raw/_short/api-dianjin-2024-06-28-getdialogdetail-afae609741520f70.md) · [官网](https://help.aliyun.com/zh/model-studio/api-dianjin-2024-06-28-getdialogdetail)
- [GetDialogAnalysisResult - 获取会话分析结果](../../raw/_short/api-dianjin-2024-06-28-getdialoganalysisresult-707cee4927aefc3f.md) · [官网](https://help.aliyun.com/zh/model-studio/api-dianjin-2024-06-28-getdialoganalysisresult)
- [GetDialogLog - 获取对话日志](../../raw/_short/api-dianjin-2024-06-28-getdialoglog-4c2258166af0cd02.md) · [官网](https://help.aliyun.com/zh/model-studio/api-dianjin-2024-06-28-getdialoglog)
- [CreateDialogAnalysisTask - 创建会话分析任务](../../raw/_short/api-dianjin-2024-06-28-createdialoganalysistask-ef74d145582f87ee.md) · [官网](https://help.aliyun.com/zh/model-studio/api-dianjin-2024-06-28-createdialoganalysistask)
- [RebuildTask - 重建任务](../../raw/_short/api-dianjin-2024-06-28-rebuildtask-261efcb12afc4125.md) · [官网](https://help.aliyun.com/zh/model-studio/api-dianjin-2024-06-28-rebuildtask)
- [EvictTask - 取消任务](../../raw/_short/api-dianjin-2024-06-28-evicttask-9c7fbb21a4f0a49d.md) · [官网](https://help.aliyun.com/zh/model-studio/api-dianjin-2024-06-28-evicttask)
- [GetTaskStatus - 获取任务状态](../../raw/_short/api-dianjin-2024-06-28-gettaskstatus-8e77d88df65964dc.md) · [官网](https://help.aliyun.com/zh/model-studio/api-dianjin-2024-06-28-gettaskstatus)
- [CreateDocsSummaryTask - 创建多文档总结任务](../../raw/_short/api-dianjin-2024-06-28-createdocssummarytask-4ee1b4b147537c6e.md) · [官网](https://help.aliyun.com/zh/model-studio/api-dianjin-2024-06-28-createdocssummarytask)
- [CreateAnnualDocSummaryTask - 创建按年份总结文档任务](../../raw/_short/api-dianjin-2024-06-28-createannualdocsummarytas-d0858b7a68f1501d.md) · [官网](https://help.aliyun.com/zh/model-studio/api-dianjin-2024-06-28-createannualdocsummarytask)
- [CreatePdfTranslateTask - 创建pdf文档翻译任务](../../raw/_short/api-dianjin-2024-06-28-createpdftranslatetask-f9276660d23e2fd5.md) · [官网](https://help.aliyun.com/zh/model-studio/api-dianjin-2024-06-28-createpdftranslatetask)
- [GetSummaryTaskResult - 获取财报总结任务结果](../../raw/_short/api-dianjin-2024-06-28-getsummarytaskresult-0ce802b1fbb0f4a2.md) · [官网](https://help.aliyun.com/zh/model-studio/api-dianjin-2024-06-28-getsummarytaskresult)
- [CreateFinReportSummaryTask - 创建财报总结任务](../../raw/_short/api-dianjin-2024-06-28-createfinreportsummarytas-5a84417ddeb394e2.md) · [官网](https://help.aliyun.com/zh/model-studio/api-dianjin-2024-06-28-createfinreportsummarytask)
- [GetTaskResult - 获取结果](../../raw/_short/api-dianjin-2024-06-28-gettaskresult-6d86ccbb347639e9.md) · [官网](https://help.aliyun.com/zh/model-studio/api-dianjin-2024-06-28-gettaskresult)
- [CreateQualityCheckTask - 创建质检任务](../../raw/_short/api-dianjin-2024-06-28-createqualitychecktask-7e856435445fc73e.md) · [官网](https://help.aliyun.com/zh/model-studio/api-dianjin-2024-06-28-createqualitychecktask)
- [GetQualityCheckTaskResult - 获取质检结果](../../raw/_short/api-dianjin-2024-06-28-getqualitychecktaskresult-fbfd65435be19a3a.md) · [官网](https://help.aliyun.com/zh/model-studio/api-dianjin-2024-06-28-getqualitychecktaskresult)
- [GenDocQaResult - 根据文档解析问答QA](../../raw/_short/api-dianjin-2024-06-28-gendocqaresult-861ddce81b5e38cd.md) · [官网](https://help.aliyun.com/zh/model-studio/api-dianjin-2024-06-28-gendocqaresult)
- [RecognizeIntention - 意图识别](../../raw/_short/api-dianjin-2024-06-28-recognizeintention-b7ec3836a14da8fd.md) · [官网](https://help.aliyun.com/zh/model-studio/api-dianjin-2024-06-28-recognizeintention)
- [UpdateQaLibrary - 更新QA问答库](../../raw/_short/api-dianjin-2024-06-28-updateqalibrary-1113de843f1bd0b6.md) · [官网](https://help.aliyun.com/zh/model-studio/api-dianjin-2024-06-28-updateqalibrary)
- [SubmitChatQuestion - 提交问题列表](../../raw/_short/api-dianjin-2024-06-28-submitchatquestion-015f8f190d5889df.md) · [官网](https://help.aliyun.com/zh/model-studio/api-dianjin-2024-06-28-submitchatquestion)
- [GetChatQuestionResp - 获取问答结果](../../raw/_short/api-dianjin-2024-06-28-getchatquestionresp-af6e2e087efc2119.md) · [官网](https://help.aliyun.com/zh/model-studio/api-dianjin-2024-06-28-getchatquestionresp)
- [RunChatResultGeneration - 对话结果生成](../../raw/_short/api-dianjin-2024-06-28-runchatresultgeneration-f618282b43943c42.md) · [官网](https://help.aliyun.com/zh/model-studio/api-dianjin-2024-06-28-runchatresultgeneration)
- [其他](../../raw/_short/api-dianjin-2024-06-28-dir-other-00eb1ad483361d3d.md) · [官网](https://help.aliyun.com/zh/model-studio/api-dianjin-2024-06-28-dir-other)
- [DashscopeAsyncTaskFinishEvent - Dashscope异步任务完成回调事件](../../raw/_short/api-dianjin-2024-06-28-dashscopeasynctaskfinishe-177ccb24aa56105f.md) · [官网](https://help.aliyun.com/zh/model-studio/api-dianjin-2024-06-28-dashscopeasynctaskfinishevent)
- [版本说明](../../raw/_short/api-dianjin-2024-06-28-changeset-fc41cc5113c8089e.md) · [官网](https://help.aliyun.com/zh/model-studio/api-dianjin-2024-06-28-changeset)


