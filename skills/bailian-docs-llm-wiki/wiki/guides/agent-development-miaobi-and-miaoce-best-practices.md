# agent development miaobi and miaoce best practices

全妙（AiMiaoBi）系列是百炼平台面向内容生产场景的 Agent 解决方案，涵盖妙笔写作、妙策选题、智能审校、妙搜检索、妙读阅读、视频混剪和 PPT 生成七大能力。所有能力共用同一套 SDK（`alibabacloud-aimiaobi20230801`）和服务端点（`aimiaobi.cn-beijing.aliyuncs.com`），通过阿里云 AccessKey + WorkspaceId 鉴权，支持 Java / Python / JavaScript 多语言接入。本文汇总各能力的核心 API、关键参数与调用流程，帮助开发者快速集成。

## 统一接入基础

### SDK 与依赖

所有全妙能力共用同一个 Maven artifact：

```xml
<dependency>
  <groupId>com.aliyun</groupId>
  <artifactId>alibabacloud-aimiaobi20230801</artifactId>
  <version><!-- 请前往 OpenAPI 门户获取最新版本 --></version>
</dependency>
```

Python SSE 客户端依赖 `alibabacloud-tea-openapi-sse==1.0.2`；JavaScript 依赖 `@alicloud/openapi-core`、`@alicloud/tea-typescript`、`@alicloud/openapi-client`。

> **注意**：各最佳实践文档中示例的 SDK 版本不一致（妙笔 `1.0.103`、妙策 `1.0.81`、妙读 `1.0.86`、妙搜 `1.0.30`、视频混剪 `1.0.68`、PPT `1.0.104`），这些均为文档编写时的快照版本。**务必前往 [OpenAPI 门户](https://api.aliyun.com/api-tools/sdk/AiMiaoBi?version=2023-08-01&language=java-async-tea&tab=primer-doc) 获取最新版本**，低版本可能缺少新接口。

### 环境变量与鉴权

| 环境变量 | 说明 |
|---|---|
| `ALIBABA_CLOUD_ACCESS_KEY_ID` | 阿里云 AccessKey ID |
| `ALIBABA_CLOUD_ACCESS_KEY_SECRET` | 阿里云 AccessKey Secret |
| `WORKSPACE_ID` | 百炼业务空间 ID |
| `ENDPOINT` | 固定为 `aimiaobi.cn-beijing.aliyuncs.com` |

部分接口（如妙策聚类、妙搜数据源管理）还需要 `AgentKey`。建议使用 STS 临时凭证替代长期 AK/SK，避免泄露风险。

### 客户端初始化模式

Java 异步客户端的标准构建方式：

```java
AsyncClient client = AsyncClient.builder()
    .credentialsProvider(StaticCredentialProvider.create(
        Credential.builder()
            .accessKeyId(accessKeyId)
            .accessKeySecret(accessKeySecret)
            .build()))
    .serviceConfiguration(Configuration.create()
        .setSignatureVersion(SignatureVersion.V3))
    .overrideConfiguration(ClientOverrideConfiguration.create()
        .setProtocol("HTTPS")
        .setEndpointOverride("aimiaobi.cn-beijing.aliyuncs.com"))
    .build();
```

流式接口使用 `WithResponseIterable` 后缀方法获取 SSE 事件流；非流式接口返回 `CompletableFuture`。

## 妙笔——AI 写作

详见 [妙笔API最佳实践](../../raw/_short/best-practices-for-miaobi-api-c21821e26400df38.md)。

### 核心接口

| 接口 | 用途 |
|---|---|
| `RunWritingV2` | 端到端文章生成（流式 SSE） |

### 关键参数

| 参数 | 类型 | 说明 |
|---|---|---|
| `Prompt` | String | 写作指令，如"写一个关于机器学习的文章" |
| `WorkspaceId` | String | 业务空间 ID |
| `UseSearch` | Boolean | 是否启用联网搜索素材 |
| `SourceTraceMethod` | String | 溯源方式，设为 `"modelSourceTrace"` 启用模型级引用溯源 |

### 两种写作模式

1. **直接生成**：传入 `Prompt`，可选开启 `UseSearch` + `SourceTraceMethod`，系统自动联网检索并生成带引用的文章。
2. **模板生成**：在请求中指定模板参数，按预设结构输出文章。

### 响应处理

流式响应中关注以下事件：
- `task-progress-start-generating`：正文开始输出，从 `payload.output.text` 读取增量文本。
- `header.errorMessage` 非空时表示写作失败，应立即中断。
- 最终帧的 `generateTraceability.news` 包含模型实际引用的文章列表。

## 妙策——新闻话题聚合

详见 [妙策API最佳实践](../../raw/_short/best-practices-for-miaoce-api-0c799d74212f1c13.md)。

### 核心接口

| 接口 | 用途 |
|---|---|
| `SubmitDocClusterTask` | 提交文档聚类任务 |
| `GetDocClusterTask` | 轮询聚类结果 |

### 调用流程

1. 构建 `Documents` 列表（每条包含文章正文）。
2. 调用 `SubmitDocClusterTask`，传入 `AgentKey` + `Documents`，获取 `TaskId`。
3. 轮询 `GetDocClusterTask`，状态为 `RUNNING` / `PENDING` 时继续等待（建议间隔 1 秒）。
4. 任务完成后从 `data.topics` 获取按语义聚合的主题列表。

> **注意**：妙策接口使用 `AgentKey` 而非 `WorkspaceId` 作为业务标识，与妙笔等接口不同，集成时需注意区分。

## 智能审校

详见 [智能审校最佳实践](../../raw/_short/best-practices-for-smart-audit-fbc5e690b412918f.md)。

### 前提条件

需单独开通**政务公文配套工具**服务。

### 核心接口

| 接口 | 用途 |
|---|---|
| `SubmitSmartAudit` | 提交审核任务 |
| `GetSmartAuditResult` | 查询审核结果 |
| `ExportAuditContentResult` | 导出审核报告 |
| `SubmitAuditNote` | 提交自定义规则库 |
| `GetAuditNoteProcessingStatus` | 查询规则库解析状态 |
| `ConfirmAndPostProcessAuditNote` | 确认并处理规则库 |
| `GetAuditNotePostProcessingStatus` | 查询语义化索引状态 |

### 支持的审校类型

- **基础文章审校**：语法、用词、标点等通用检查
- **图片审校**：图片内容合规性检查
- **联网事实性审校**：结合互联网信息验证事实准确性
- **规则库审校**：基于用户自定义规则进行专项检查

### 轮询机制

审核任务为异步执行，需轮询 `GetSmartAuditResult`。工具类默认最大轮询 300 次、每次间隔 5 秒（约 25 分钟超时）。返回的 `ErrorItemDetails` 包含主/子维度编码、错误级别、错误词、上下文偏移、修改建议等结构化信息。

## 妙搜——智能搜索生成

详见 [妙搜API最佳实践](../../raw/_short/best-practices-for-miaosou-api-a3ea91ad17194cbd.md)。

### 数据源类型

| 类型 | 说明 |
|---|---|
| 系统内置 | 互联网搜索，不可修改 |
| API 引入 | 企业自有搜索 API，需联系后台配置 |
| 文件上传 | 通过数据集 API 维护知识索引 |

### 核心接口分组

- **数据源管理**：`CreateDataset` / `GetDataset` / `UpdateDataset` / `ListDatasets` / `DeleteDataset`，以及文档级 CRUD（`AddDatasetDocument` 等）。
- **信源配置**：`SaveDataSourceOrderConfig` / `GetDataSourceOrderConfig`，控制搜索召回权重。
- **智能搜索**：`RunSearchGeneration`（端到端搜索生成）、`ListSearchTasks` / `ListSearchTaskDialogues` / `ListSearchTaskDialogueDatas`（历史查询）。

### 三方搜索 API 对接规范

如需将企业搜索服务接入妙搜，须遵循 [三方搜索API模板](../../raw/_short/third-party-search-api-template-d17eed946ef83ed7.md) 定义的协议：

- **请求**：POST + JSON，必填 `query`，可选 `current`（页码）、`size`（条数，默认 20）、`includeContent`（是否返回正文）。
- **鉴权**：`Authorization: Basic/Bearer ${token}`。
- **响应**：`success` + `data`（Article 列表），每个 Article 必须包含 `source`、`title`、`content`、`url`、`pubTime`（格式 `yyyy-MM-dd HH:mm:ss`）。

## 妙读——文档辅助阅读

详见 [妙读最佳实践](../../raw/_short/miaodu-best-practices-65d5a7e85423aa75.md)。

### 调用流程

1. **上传文档**：调用 `UploadDoc`，传入 `docName` + `fileUrl`（OSS 地址）。
2. **确认上传状态**：调用 `GetDocInfo`，传入 `docId`，确认文档解析完成。
3. **辅助阅读**：按需调用以下接口——

| 接口 | 能力 |
|---|---|
| `RunDocIntroduction` | 导读（全文总结 + 关键要点 + 章节速览），支持多语言 |
| `RunDocSummary` | 仅全文摘要 |
| 脑图 / 问答接口 | 结构化思维导图、基于文档的问答 |

导读接口为流式 SSE，需传入 `sessionId` 和 `docId`。

## 视频混剪

详见 [视频混剪最佳实践](../../raw/_short/best-practices-for-video-mixing-and-cutting-bd28dc7a62dad338.md)。

### 支持的场景

1. 单个长视频 → 按主题脚本剪辑为短视频
2. 多个素材视频 → 按主题脚本合成短视频
3. 样本视频学习 + 新素材 → 模仿风格生成短视频

### 三步调用流程（严格顺序）

| 步骤 | 接口 | 说明 |
|---|---|---|
| 1. 上传素材 | `AsyncUploadVideo` | 传入 `sourceVideos` 列表，可选 `referenceVideo`（样本） |
| 2. 生成 Timeline | `AsyncCreateClipsTimeLine` | 基于素材和脚本生成剪辑时间线 |
| 3. 生成视频 | `AsyncCreateClipsTask` | 渲染最终视频 |

每步之间必须通过 `GetAutoClipsTaskInfo` 轮询确认上一阶段完成后才能进入下一步。

### 素材限制

- 单个视频不超过 **200 MB**
- 全部素材总时长不超过 **20 分钟**

## PPT 生成

详见 [PPT生成最佳实践](../../raw/_short/ppt-generation-best-practices-019a3b75f1392a3a.md)。

### 调用流程

1. **生成大纲**：调用 `RunPptOutlineGeneration`（流式 SSE），传入 `Prompt` + `WorkspaceId`。
2. **生成 PPT**：基于大纲调用后续渲染接口。

### 前端集成

PPT 预览需引入前端 SDK：
```
https://quanmiao-public.oss-cn-beijing.aliyuncs.com/quanmiao-sdk/v2.0.1/index.js
```
接口请求需支持 `refer` 属性。

> **注意**：PPT 流式接口要求**本地环境直接调用**，不要通过阿里云 OpenAPI 网关代理，否则可能导致 SSE 连接异常。这与其他全妙接口的调用方式有所不同。

## 通用注意事项

1. **异步任务轮询**：妙策聚类、智能审校、视频混剪均为异步任务模式，需实现轮询逻辑并设置合理超时。推荐审校场景 5 秒间隔 / 25 分钟上限，聚类场景 1 秒间隔。
2. **SSE 流式处理**：妙笔写作、妙读导读、PPT 大纲等接口返回 SSE 事件流，Java 使用 `ResponseIterable`，Python 使用 `call_sse_api_async`，需正确处理 JSON 解析异常。
3. **Region 固定**：当前所有接口端点均为 `cn-beijing`，不支持其他 Region。
4. **安全建议**：生产环境使用环境变量或 STS 临时凭证管理 AK/SK，禁止硬编码。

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


