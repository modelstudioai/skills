# agent development miaobi and miaoce best practices

全妙（AiMiaoBi）系列是百炼平台面向内容生产场景的 Agent 能力集合，涵盖妙笔写作、妙策分析、智能审校、妙搜搜索、妙读阅读、视频混剪和 PPT 生成七大模块。所有模块共用同一套 SDK（`alibabacloud-aimiaobi20230801`）和服务端点 `aimiaobi.cn-beijing.aliyuncs.com`，通过阿里云 AccessKey 鉴权，支持 Java / Python / JavaScript 多语言接入。本文汇总各模块的核心 API、关键参数与调用流程，帮助开发者快速集成。

---

## 通用前提条件

| 准备项 | 说明 |
|---|---|
| **开通服务** | 各模块需单独开通，入口见对应控制台或下单页 |
| **AccessKey ID / Secret** | 用于身份鉴权，建议通过环境变量注入，避免硬编码 |
| **WorkspaceId** | 百炼业务空间 ID，所有接口必传 |
| **AgentKey** | 部分模块（妙策、妙搜）额外需要此参数 |
| **SDK 依赖** | Maven: `com.aliyun:alibabacloud-aimiaobi20230801`；Python: `alibabacloud-tea-openapi-sse`；JS: `@alicloud/openapi-core` + `@alicloud/openapi-client` |
| **Endpoint** | 固定为 `aimiaobi.cn-beijing.aliyuncs.com`，协议 HTTPS，签名版本 V3 |

> **注意**：各文档示例中引用的 SDK 版本不一致（从 `1.0.30` 到 `1.0.104`），请始终前往 [阿里云 OpenAPI 门户](https://api.aliyun.com/api-tools/sdk/AiMiaoBi?version=2023-08-01&language=java-async-tea&tab=primer-doc) 获取最新版本，不要照搬示例中的版本号。

---

## 一、妙笔——AI 写作

详见 [妙笔API最佳实践](../../raw/_short/best-practices-for-miaobi-api-c21821e26400df38.md)。

### 核心 API

| 接口 | 用途 |
|---|---|
| `RunWritingV2` | 流式生成文章（SSE），支持直接写作和模板写作 |

### 关键参数

| 参数 | 类型 | 说明 |
|---|---|---|
| `Prompt` | String | 写作指令，如"写一个关于机器学习的文章" |
| `UseSearch` | Boolean | 是否启用联网搜索素材 |
| `SourceTraceMethod` | String | 设为 `"modelSourceTrace"` 可开启溯源，返回模型实际引用的文章列表 |
| `WorkspaceId` | String | 业务空间 ID |

### 调用模式

- **直接生成**：传入 Prompt，通过 `runWritingV2WithResponseIterable` 获取 SSE 流，监听 `task-progress-start-generating` 事件读取生成文本。
- **模板生成**：在请求中指定模板 ID 和模板变量，其余流程一致。
- **溯源结果**：流结束后从 `GenerateTraceability.News` 获取引用来源列表。

Java 和 Python 均有完整示例，Python 使用 `call_sse_api_async` 异步迭代 SSE 事件。

---

## 二、妙策——内容聚类与分析

详见 [妙策API最佳实践](../../raw/_short/best-practices-for-miaoce-api-0c799d74212f1c13.md)。

### 核心 API

| 接口 | 用途 |
|---|---|
| `SubmitDocClusterTask` | 提交文档聚类任务 |
| `GetDocClusterTask` | 轮询聚类任务状态与结果 |

### 调用流程

1. 构建 `Documents` 列表（每条包含文章正文）。
2. 调用 `SubmitDocClusterTask`，传入 `AgentKey` + 文档列表，获取 `TaskId`。
3. 轮询 `GetDocClusterTask`，状态为 `RUNNING` / `PENDING` 时继续等待（建议间隔 1~5 秒）。
4. 任务完成后从 `Topics` 字段获取按语义聚合的主题列表。

> **注意**：妙策接口需要 `AgentKey` 参数，而妙笔写作接口仅需 `WorkspaceId`，两者鉴权参数不同，请勿混淆。

---

## 三、智能审校

详见 [智能审校最佳实践](../../raw/_short/best-practices-for-smart-audit-fbc5e690b412918f.md)。

### 核心 API

| 接口 | 用途 |
|---|---|
| `SubmitSmartAudit` | 提交审核任务 |
| `GetSmartAuditResult` | 查询审核结果 |
| `ExportAuditContentResult` | 导出审核报告 |
| `SubmitAuditNote` | 提交自定义规则库 |
| `GetAuditNoteProcessingStatus` | 查询规则库解析状态 |
| `ConfirmAndPostProcessAuditNote` | 确认并处理规则库 |
| `GetAuditNotePostProcessingStatus` | 查询语义化索引状态 |

### 支持的审校场景

- **基础文章审校**：语法、用词、标点等
- **图片审校**：图片内容合规检查
- **联网事实性审校**：结合互联网信息验证事实准确性
- **规则库审校**：基于用户上传的自定义规则进行专项审核

### 轮询机制

工具类 `AuditUtils.pollAuditResult` 封装了标准轮询逻辑：每 5 秒查询一次，最多 300 次（约 25 分钟超时）。任务状态包括 `PENDING`、`RUNNING`、`FAILED` 及成功态。

### 审校结果字段

每条错误项（`ErrorItemDetails`）包含：主维度编码/描述、子维度编码/描述、错误级别、错误上下文、错误词、全文偏移量、错误原因、建议修改词。

---

## 四、妙搜——智能搜索

详见 [妙搜API最佳实践](../../raw/_short/best-practices-for-miaosou-api-a3ea91ad17194cbd.md)。

### 数据源类型

| 类型 | 说明 |
|---|---|
| 系统内置 | 互联网搜索，不可修改 |
| API 引入 | 企业自有搜索服务，需遵循三方搜索 API 规范 |
| 文件上传 | 通过数据集 API 维护知识索引 |

### 核心 API 分组

- **数据源管理**：`CreateDataset` / `GetDataset` / `UpdateDataset` / `ListDatasets` / `DeleteDataset`，以及文档级 CRUD（`AddDatasetDocument` 等）
- **信源配置**：`SaveDataSourceOrderConfig` / `GetDataSourceOrderConfig`
- **智能搜索**：`RunSearchGeneration`（端到端搜索+生成），`ListSearchTasks` / `ListSearchTaskDialogues` / `ListSearchTaskDialogueDatas`

### 三方搜索 API 接入规范

如需将企业搜索服务接入妙搜，需实现标准 HTTP POST 接口，详见 [三方搜索API模板](../../raw/_short/third-party-search-api-template-d17eed946ef83ed7.md)：

- **鉴权**：`Authorization: Basic/Bearer ${Token}`
- **请求体**：`query`（必填）、`current`（页码，默认 1）、`size`（每页条数，默认 20）、`includeContent`（是否返回正文，默认 true）
- **响应体**：`success` + `data`（Article 列表），每个 Article 必须包含 `source`、`title`、`content`、`url`、`pubTime`（格式 `yyyy-MM-dd HH:mm:ss`）

---

## 五、妙读——文档辅助阅读

详见 [妙读最佳实践](../../raw/_short/miaodu-best-practices-65d5a7e85423aa75.md)。

### 调用流程

1. **上传文档**：调用 `UploadDoc`，传入文档名称和 OSS URL。
2. **确认上传状态**：调用 `GetDocInfo`，检查文档是否解析完成。
3. **辅助阅读**：
   - `RunDocIntroduction`：生成导读（全文总结 + 关键要点 + 章节速览），SSE 流式返回
   - `RunDocSummary`：仅生成全文摘要
   - 脑图生成、文档问答等能力

支持多语言输入输出。所有生成类接口均为 SSE 流式响应。

---

## 六、视频混剪

详见 [视频混剪最佳实践](../../raw/_short/best-practices-for-video-mixing-and-cutting-bd28dc7a62dad338.md)。

### 三步调用流程（严格顺序）

| 步骤 | 接口 | 说明 |
|---|---|---|
| 1. 上传素材 | `AsyncUploadVideo` | 提交视频 URL 列表，可选参考视频 |
| 2. 生成 Timeline | `AsyncCreateClipsTimeLine` | 基于素材和脚本主题生成剪辑时间线 |
| 3. 生成视频 | `AsyncCreateClipsTask` | 执行最终剪辑渲染 |

每步之间必须通过 `GetAutoClipsTaskInfo` 轮询确认上一阶段完成后才能进入下一步。

### 限制

- 单个视频素材 ≤ **200 MB**
- 全部素材总时长 ≤ **20 分钟**
- 当前主要适用于**营销广告**领域

### 三种剪辑场景

1. 单长视频 + 脚本主题 → 短视频
2. 多素材视频 + 脚本主题 → 短视频
3. 样本视频学习 + 新素材 + 脚本主题 → 风格化短视频

---

## 七、PPT 生成

详见 [PPT生成最佳实践](../../raw/_short/ppt-generation-best-practices-019a3b75f1392a3a.md)。

### 核心 API

| 接口 | 用途 |
|---|---|
| `RunPptOutlineGeneration` | 流式生成 PPT 大纲（SSE） |

### 关键参数

- `WorkspaceId`：业务空间 ID
- `Prompt`：PPT 主题描述，如"生成一个关于消防主题的ppt"

### 多语言支持

提供 Java、Python、JavaScript 三端完整示例。前端渲染需引入专用 JS SDK（`quanmiao-sdk/v2.0.1/index.js`），并确保接口请求支持 `refer` 属性。

> **注意**：PPT 生成文档明确要求**通过本地环境直接调用流式接口，避免使用阿里云 OpenAPI 调试工具**，否则可能无法正常接收 SSE 流。这与其他模块可通过 OpenAPI 门户在线调试的方式不同。

---

## 通用注意事项

1. **异步任务统一模式**：妙策聚类、智能审校、视频混剪均采用"提交任务 → 轮询状态 → 获取结果"模式，状态值统一为 `PENDING` / `RUNNING` / `FAILED` / 成功态。
2. **SSE 流式接口**：妙笔写作、妙读导读、PPT 大纲生成均为 SSE 流式返回，Java 使用 `ResponseIterable` / `ResponseIterator`，Python 使用 `call_sse_api_async`。
3. **安全建议**：所有示例均推荐通过环境变量传递 AccessKey，生产环境建议使用 STS 临时凭证。
4. **Region 固定**：当前所有接口 Endpoint 均为 `cn-beijing`，不支持其他 Region。

## 来源文档

- [最佳实践](../../raw/_short/miaobi-and-miaoce-best-practices-18dbf6dd3625e3f2.md) · [官网](https://help.aliyun.com/zh/model-studio/miaobi-and-miaoce-best-practices)
- [智能审校最佳实践](../../raw/_short/best-practices-for-smart-audit-fbc5e690b412918f.md) · [官网](https://help.aliyun.com/zh/model-studio/best-practices-for-smart-audit)
- [妙策API最佳实践](../../raw/_short/best-practices-for-miaoce-api-0c799d74212f1c13.md) · [官网](https://help.aliyun.com/zh/model-studio/best-practices-for-miaoce-api)
- [妙笔API最佳实践](../../raw/_short/best-practices-for-miaobi-api-c21821e26400df38.md) · [官网](https://help.aliyun.com/zh/model-studio/best-practices-for-miaobi-api)
- [三方搜索API模板](../../raw/_short/third-party-search-api-template-d17eed946ef83ed7.md) · [官网](https://help.aliyun.com/zh/model-studio/third-party-search-api-template)
- [妙读最佳实践](../../raw/_short/miaodu-best-practices-65d5a7e85423aa75.md) · [官网](https://help.aliyun.com/zh/model-studio/miaodu-best-practices)
- [妙搜API最佳实践](../../raw/_short/best-practices-for-miaosou-api-a3ea91ad17194cbd.md) · [官网](https://help.aliyun.com/zh/model-studio/best-practices-for-miaosou-api)
- [视频混剪最佳实践](../../raw/_short/best-practices-for-video-mixing-and-cutting-bd28dc7a62dad338.md) · [官网](https://help.aliyun.com/zh/model-studio/best-practices-for-video-mixing-and-cutting)
- [PPT生成最佳实践](../../raw/_short/ppt-generation-best-practices-019a3b75f1392a3a.md) · [官网](https://help.aliyun.com/zh/model-studio/ppt-generation-best-practices)


