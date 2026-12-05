# agent development miaobi and miaoce best practices

全妙（AiMiaoBi）系列 API 提供妙笔写作、妙策分析、智能审校、妙搜搜索、妙读阅读、视频混剪和 PPT 生成等能力，统一通过 `alibabacloud-aimiaobi20230801` SDK 接入。本文汇总各模块的核心接口、关键参数与调用流程，帮助开发者快速集成。

## 通用前提条件

所有模块共享以下准备工作：

| 准备项 | 说明 |
|--------|------|
| 开通服务 | 在阿里云控制台开通对应产品 |
| AccessKey ID / Secret | 用于 API 鉴权，建议通过环境变量注入，避免硬编码 |
| Workspace ID | 百炼业务空间标识，所有请求必传 |
| AgentKey | 部分模块（妙策、妙搜）额外需要 |
| SDK 依赖 | Maven: `com.aliyun:alibabacloud-aimiaobi20230801`；Python: `alibabacloud-tea-openapi-sse` |
| Endpoint | 固定为 `aimiaobi.cn-beijing.aliyuncs.com`，协议 HTTPS，签名版本 V3 |

> **注意**：各文档示例中 SDK 版本号不一致（从 1.0.30 到 1.0.104），请始终前往 [阿里云 OpenAPI 门户](https://api.aliyun.com/api-tools/sdk/AiMiaoBi?version=2023-08-01) 获取最新版本。

## 妙笔——AI 写作

核心接口：`RunWritingV2`（SSE 流式返回）。

**关键参数：**

| 参数 | 类型 | 说明 |
|------|------|------|
| `Prompt` | String | 写作主题指令 |
| `WorkspaceId` | String | 业务空间 ID |
| `UseSearch` | Boolean | 是否启用联网搜索素材 |
| `SourceTraceMethod` | String | 设为 `"modelSourceTrace"` 启用溯源，返回实际引用文章列表 |

支持两种模式：**直接生成**（仅传 Prompt）和**模板生成**（传入模板变量 Map）。Java 使用 `AsyncClient.runWritingV2WithResponseIterable()` 消费 SSE 流；Python 使用 `call_sse_api_async()` 异步迭代。

详细代码示例见 [妙笔API最佳实践](../../raw/_short/best-practices-for-miaobi-api-c21821e26400df38.md)。

## 妙策——内容聚类分析

核心接口：`SubmitDocClusterTask` → `GetDocClusterTask`（异步轮询）。

将一批文档按语义聚合为主题。调用流程：

1. 构建 `Documents` 列表（含文章正文），提交聚类任务，获取 `TaskId`。
2. 轮询 `GetDocClusterTask`，状态为 `RUNNING` / `PENDING` 时继续等待（建议间隔 1s）。
3. 任务完成后从 `Topics` 字段获取聚类结果。

此模块需要额外传入 `AgentKey`。详见 [妙策API最佳实践](../../raw/_short/best-practices-for-miaoce-api-0c799d74212f1c13.md)。

## 智能审校

核心接口链路：

- `SubmitSmartAudit` — 提交审核任务
- `GetSmartAuditResult` — 轮询审核结果（最大轮询 300 次，每次 5s，约 25 分钟超时）
- `ExportAuditContentResult` — 导出审核报告

支持五种审校场景：基础文章审校、图片审校、联网事实性审校、规则库准备、基于规则库的审校。规则库管理通过 `SubmitAuditNote` → `GetAuditNoteProcessingStatus` → `ConfirmAndPostProcessAuditNote` → `GetAuditNotePostProcessingStatus` 完成。

审核结果中每条错误包含主/子维度编码、错误级别、上下文偏移、建议修改词等字段，便于程序化处理。需额外引入 `httpclient5` 依赖用于文件上传/下载。

## 妙搜——智能搜索生成

妙搜内置互联网搜索，同时支持企业自定义数据源。三类数据源：

1. **系统内置**：互联网搜索，不可修改。
2. **API 引入**：企业提供搜索 API，需遵循 [三方搜索API模板](../../raw/_short/third-party-search-api-template-d17eed946ef83ed7.md) 规范（POST JSON，`Authorization: Basic/Bearer`，返回 Article 对象列表）。
3. **文件上传**：通过数据集 API（`CreateDataset` / `AddDatasetDocument` 等）维护索引。

端到端搜索生成接口为 `RunSearchGeneration`，通过 `chatconfig.SearchSource` 配置信源。管控类接口（如 `ListDatasets`）为标准 HTTP 同步调用。

## 妙读——文档辅助阅读

调用流程分三步：

1. **上传文档**：`UploadDoc`，传入文件名和 OSS URL。
2. **确认上传状态**：`GetDocInfo`，检查文档解析是否完成。
3. **辅助阅读**：`RunDocIntroduction`（导读，含全文总结、关键要点、章节速览）、`RunDocSummary`（纯摘要）、脑图生成、文档问答等，均为 SSE 流式接口。

## 视频混剪

严格按顺序调用三个阶段接口：

```
asyncUploadVideo → asyncCreateClipsTimeLine → asyncCreateClipsTask
```

每个阶段通过 `getAutoClipsTaskInfo` 轮询状态，完成后才进入下一阶段。

**限制：** 单个视频素材 ≤ 200MB，全部素材总时长 ≤ 20 分钟。支持三种场景：单长视频裁剪、多素材拼接、参考样本风格学习后剪辑。可选传入 `ReferenceVideo` 作为风格参考，`splitInterval` 控制分段粒度。

## PPT 生成

分步调用：先 `RunPptOutlineGeneration` 生成大纲（SSE 流式），再基于大纲生成完整 PPT。支持 Java / Python / JavaScript 三语言 SDK。

> **注意**：PPT 流式接口必须通过本地环境直接调用，**不要使用阿里云 OpenAPI 在线调试**，否则无法正常接收 SSE 流。前端渲染需引入专用 JS SDK 并配置 referer 属性。

详见 [PPT生成最佳实践](../../raw/_short/ppt-generation-best-practices-019a3b75f1392a3a.md)。

## 通用注意事项

- **异步任务轮询**：妙策、智能审校、视频混剪均为异步模式，需实现轮询逻辑并设置合理超时。
- **SSE 流处理**：妙笔、妙读、PPT 生成使用 SSE 流式返回，Java 端用 `ResponseIterable` / `ResponseIterator`，Python 端用 `async for` 消费。注意处理 `header.errorMessage` 判断失败。
- **安全**：AccessKey 务必通过环境变量或 STS 临时凭证注入，禁止硬编码到代码仓库。
- **Region**：当前所有接口 Endpoint 均指向 `cn-beijing`，客户端 `.region("cn-beijing")` 需保持一致。

## 来源文档

- [最佳实践](../../raw/_short/miaobi-and-miaoce-best-practices-18dbf6dd3625e3f2.md) · [官网](https://help.aliyun.com/zh/model-studio/miaobi-and-miaoce-best-practices)
- [妙笔API最佳实践](../../raw/_short/best-practices-for-miaobi-api-c21821e26400df38.md) · [官网](https://help.aliyun.com/zh/model-studio/best-practices-for-miaobi-api)
- [妙策API最佳实践](../../raw/_short/best-practices-for-miaoce-api-0c799d74212f1c13.md) · [官网](https://help.aliyun.com/zh/model-studio/best-practices-for-miaoce-api)
- [智能审校最佳实践](../../raw/_short/best-practices-for-smart-audit-fbc5e690b412918f.md) · [官网](https://help.aliyun.com/zh/model-studio/best-practices-for-smart-audit)
- [三方搜索API模板](../../raw/_short/third-party-search-api-template-d17eed946ef83ed7.md) · [官网](https://help.aliyun.com/zh/model-studio/third-party-search-api-template)
- [妙读最佳实践](../../raw/_short/miaodu-best-practices-65d5a7e85423aa75.md) · [官网](https://help.aliyun.com/zh/model-studio/miaodu-best-practices)
- [妙搜API最佳实践](../../raw/_short/best-practices-for-miaosou-api-a3ea91ad17194cbd.md) · [官网](https://help.aliyun.com/zh/model-studio/best-practices-for-miaosou-api)
- [视频混剪最佳实践](../../raw/_short/best-practices-for-video-mixing-and-cutting-bd28dc7a62dad338.md) · [官网](https://help.aliyun.com/zh/model-studio/best-practices-for-video-mixing-and-cutting)
- [PPT生成最佳实践](../../raw/_short/ppt-generation-best-practices-019a3b75f1392a3a.md) · [官网](https://help.aliyun.com/zh/model-studio/ppt-generation-best-practices)


