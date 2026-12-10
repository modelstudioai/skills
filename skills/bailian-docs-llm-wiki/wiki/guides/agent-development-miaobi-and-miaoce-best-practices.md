# agent development miaobi and miaoce best practices

全妙（AiMiaoBi）系列能力通过统一的 OpenAPI 产品 `AiMiaoBi`（版本 `2023-08-01`）对外提供，涵盖妙笔写作、妙策选题、智能审校、妙读、妙搜、视频混剪与 PPT 生成。所有能力共用同一套 SDK（`alibabacloud-aimiaobi20230801`）、同一个 Endpoint（`aimiaobi.cn-beijing.aliyuncs.com`）和同一套阿里云 AccessKey 鉴权，差异主要体现在接口链路、任务模型（同步 / 异步轮询 / SSE 流式）与业务参数上。本文汇总各链路的接入前提、关键参数、调用模式与已知限制，便于开发者快速选型与集成。

## 能力总览

| 能力 | 核心接口 | 调用模式 | 参考文档 |
| --- | --- | --- | --- |
| 妙笔写作 | `RunWritingV2` | SSE 流式 | [妙笔API最佳实践](../../raw/_short/best-practices-for-miaobi-api-c21821e26400df38.md) |
| 妙策（话题聚合等） | `SubmitDocClusterTask` / `GetDocClusterTask` | 异步提交 + 轮询 | [妙策API最佳实践](../../raw/_short/best-practices-for-miaoce-api-0c799d74212f1c13.md) |
| 智能审校 | `SubmitSmartAudit` / `GetSmartAuditResult` / `ExportAuditContentResult` | 异步提交 + 轮询 | [智能审校最佳实践](../../raw/_short/best-practices-for-smart-audit-fbc5e690b412918f.md) |
| 妙读 | `UploadDoc` / `GetDocInfo` / `RunDocIntroduction` / `RunDocSummary` | 异步上传 + SSE 生成 | [妙读最佳实践](../../raw/_short/miaodu-best-practices-65d5a7e85423aa75.md) |
| 妙搜 | `CreateDataset` 系列 / `SaveDataSourceOrderConfig` / `RunSearchGeneration` | 管控 HTTP + SSE 生成 | [妙搜API最佳实践](../../raw/_short/best-practices-for-miaosou-api-a3ea91ad17194cbd.md) |
| 视频混剪 | `AsyncUploadVideo` → `AsyncCreateClipsTimeLine` → `AsyncCreateClipsTask` | 三阶段异步 + 轮询 | [视频混剪最佳实践](../../raw/_short/best-practices-for-video-mixing-and-cutting-bd28dc7a62dad338.md) |
| PPT 生成 | `RunPptOutlineGeneration` 等 | SSE 流式（分步骤） | [PPT生成最佳实践](../../raw/_short/ppt-generation-best-practices-019a3b75f1392a3a.md) |

能力索引见 [最佳实践](../../raw/_short/miaobi-and-miaoce-best-practices-18dbf6dd3625e3f2.md)。

## 通用接入准备

### 1. 开通服务与获取凭证

- 各能力需单独开通商品（妙笔、PPT 生成、政务公文配套工具/智能审校等开通入口不同）。
- 获取 `AccessKey ID` / `AccessKey Secret`；妙策、妙搜链路还需 `AgentKey`。
- 获取百炼业务空间 `WorkspaceId`（形如 `llm-xxxxxx`）。

### 2. Endpoint 与签名

固定使用：

- Endpoint：`aimiaobi.cn-beijing.aliyuncs.com`
- Region：`cn-beijing`
- 协议：`HTTPS`
- 签名版本：`SignatureVersion.V3`

### 3. SDK 依赖

Java（版本以阿里云 OpenAPI 门户最新为准）：

```xml
<dependency>
  <groupId>com.aliyun</groupId>
  <artifactId>alibabacloud-aimiaobi20230801</artifactId>
  <version><latest_version></version>
</dependency>
```

Python SSE：`alibabacloud-tea-openapi-sse==1.0.2`
JavaScript：`@alicloud/openapi-core`、`@alicloud/openapi-client`、`@alicloud/tea-typescript`

常用三方依赖：`fastjson2`、`lombok`、`junit-jupiter`；智能审校的文件上传/下载示例使用 `httpclient5`（5.2.1）；妙搜 SSE 示例使用 `okhttp` + `okhttp-sse`（4.9.1）。

> **注意**：各原始文档给出的 SDK 版本号不一致（妙搜 1.0.30、视频混剪 1.0.68、妙策 1.0.81、妙读 1.0.86、妙笔 1.0.103、PPT 1.0.104）。这些是文档撰写时的快照版本，不代表能力差异；实际开发请统一使用 OpenAPI 门户上的最新版本，避免旧版本缺少新接口（如 `RunWritingV2`、`RunPptOutlineGeneration`）。

### 4. 环境变量约定

| 环境变量 | 说明 |
| --- | --- |
| `ALIBABA_CLOUD_ACCESS_KEY_ID` | 阿里云 AccessKey ID |
| `ALIBABA_CLOUD_ACCESS_KEY_SECRET` | 阿里云 AccessKey Secret |
| `WORKSPACE_ID` | 百炼业务空间 ID |
| `ENDPOINT` / `DOMAIN` | 服务入口，固定 `aimiaobi.cn-beijing.aliyuncs.com` |
| `AgentKey` | 妙策、妙搜链路使用 |

> **注意**：示例代码中的环境变量命名不统一——妙笔/智能审校使用 `ALIBABA_CLOUD_ACCESS_KEY_ID`、`WORKSPACE_ID`、`DOMAIN`，而妙策/PPT Python 示例使用 `accessKeyId`、`accessKeySecret`、`domain`、`AgentKey`。落地时请自行统一命名，不要直接混用示例。生产环境建议使用 STS 临时凭证，避免 AK 硬编码。

### 5. 客户端构建（Java 通用模板）

```java
AsyncClient client = AsyncClient.builder()
    .region("cn-beijing")
    .credentialsProvider(StaticCredentialProvider.create(
        Credential.builder()
            .accessKeyId(System.getenv("ALIBABA_CLOUD_ACCESS_KEY_ID"))
            .accessKeySecret(System.getenv("ALIBABA_CLOUD_ACCESS_KEY_SECRET"))
            .build()))
    .serviceConfiguration(Configuration.create().setSignatureVersion(SignatureVersion.V3))
    .overrideConfiguration(ClientOverrideConfiguration.create()
        .setProtocol("HTTPS")
        .setEndpointOverride("aimiaobi.cn-beijing.aliyuncs.com"))
    .build();
```

## 关键参数与调用模式

### 妙笔写作：RunWritingV2

关键请求参数：

| 参数 | 说明 |
| --- | --- |
| `WorkspaceId` | 业务空间 ID，必填 |
| `Prompt` | 写作指令，如“写一个关于机器学习的文章” |
| `UseSearch` | 是否启用联网搜索素材 |
| `SourceTraceMethod` | 溯源方式，`modelSourceTrace` 表示模型级溯源 |

流式消费要点（Java）：使用 `runWritingV2WithResponseIterable`，逐条判断 `Header.Event`；`task-progress-start-generating` 事件对应正文增量输出（`Payload.Output.Text`）；`Header.ErrorMessage` 非空表示写作失败，应立即中断。结束时读取 `Payload.Output.GenerateTraceability.News` 获取模型实际引用的文章列表。

Python 侧使用 `call_sse_api_async`，`Params` 关键配置：`version='2023-08-01'`、`method='POST'`、`auth_type='AK'`、`style='RPC'`、`req_body_type='formData'`、`body_type='sse'`。

模板写作复用同一接口，通过在请求中传入模板与变量映射（`Map`）实现，参见 [妙笔API最佳实践](../../raw/_short/best-practices-for-miaobi-api-c21821e26400df38.md) 的 `RunWritingV2WithTemplate` 示例。

### 妙策：文档聚类（话题聚合）

给定一批内容，按语义聚合成不同主题。

1. `SubmitDocClusterTask`：传入 `AgentKey` + `Documents` 列表，返回 `Data.TaskId`。
2. `GetDocClusterTask`：传入 `AgentKey` + `TaskId`，轮询 `Data.Status`。
3. 状态非 `RUNNING`/`PENDING` 后，从 `Data.Topics` 读取聚类主题。

示例轮询间隔为 1 秒；建议在生产中改为退避轮询并设置超时上限。

### 智能审校

接口分两组：

- 审校任务：`SubmitSmartAudit` → `GetSmartAuditResult` → `ExportAuditContentResult`（导出报告）
- 规则库：`SubmitAuditNote` → `GetAuditNoteProcessingStatus`（解析状态）→ `ConfirmAndPostProcessAuditNote`（确认并处理）→ `GetAuditNotePostProcessingStatus`（语义化索引状态）

支持场景：基础文章审校、图片审校、联网事实性审校、规则库准备与基于规则库的审校。

`GetSmartAuditResult` 返回的 `ErrorItemDetails` 关键字段：

| 字段 | 含义 |
| --- | --- |
| `MajorCode` / `MajorCodeDesc` | 主维度编码与描述 |
| `SubClassCode` / `SubClassDesc` | 子维度编码与描述 |
| `ErrorLevel` | 错误级别 |
| `Context` / `ContextOffset` | 错误上下文及错误词在上下文中的偏移 |
| `ErrorWord` / `Offset` | 错误词及其在全文中的偏移 |
| `Reason` / `RightWord` | 错误原因与建议修改词 |

官方 `AuditUtils.pollAuditResult` 采用固定 5 秒间隔、最多 300 次轮询（约 25 分钟）；超时仍是 `RUNNING`/`PENDING` 则抛出异常，`FAILED` 直接终止。

### 妙读

三步链路：

1. `UploadDoc`：传入 `WorkspaceId` + `Docs`（`DocName`、`FileUrl`，支持 OSS 公网可访问链接）。
2. `GetDocInfo`：传入 `WorkspaceId` + `DocId`，确认文档解析/入库是否成功。
3. 辅助阅读生成：`RunDocIntroduction`（导读：全文总结、关键要点、章节速览，支持多语言输入输出）、全文脑图、文档问答；仅需全文总结时用 `RunDocSummary`。生成类接口为 SSE，需带 `SessionId`、`DocId`。

### 妙搜

数据源分三类：

- **系统内置**：互联网搜索，不可修改；
- **API 引入**：企业自建搜索 API，由妙搜整合大模型能力；
- **上传文件**：通过数据集 API 维护索引与知识。

管控面接口：`CreateDataset` / `GetDataset` / `UpdateDataset` / `ListDatasets` / `DeleteDataset`，以及文档级 `AddDatasetDocument` / `GetDatasetDocument` / `UpdateDatasetDocument` / `ListDatasetDocuments` / `SearchDatasetDocuments` / `DeleteDatasetDocument`。
信源配置：`SaveDataSourceOrderConfig` / `GetDataSourceOrderConfig`，可控制信源启用、召回文章数与 chunk 条数。
生成面：`RunSearchGeneration`（端到端搜索生成），历史与明细通过 `ListSearchTasks` / `ListSearchTaskDialogues` / `ListSearchTaskDialogueDatas` 查询；数据源在 `chatConfig.SearchSource` 中指定。

> **注意**：[妙搜API最佳实践](../../raw/_short/best-practices-for-miaosou-api-a3ea91ad17194cbd.md) 中说明“通过 API 引入数据源目前需联系后台技术维护，暂未开放自定义”，但同目录已提供 [三方搜索API模板](../../raw/_short/third-party-search-api-template-d17eed946ef83ed7.md) 规范。以“协议规范已公开、控制台自助配置能力可能尚未全量开放”理解为准，接入前请向服务方确认开通方式。

### 视频混剪

严格按三阶段串行调用，每阶段用 `GetAutoClipsTaskInfo`（`WorkspaceId` + `TaskId`）确认完成后才进入下一阶段：

```
AsyncUploadVideo → AsyncCreateClipsTimeLine → AsyncCreateClipsTask
```

`AsyncUploadVideo` 关键参数：`WorkspaceId`、`SourceVideos`（`VideoUrl` + `VideoName` 列表）、`SplitInterval`（切片间隔）、可选 `ReferenceVideo`（样本参考视频，用于学习样本风格）。

支持三类场景：单长视频 + 主题脚本 → 短视频；多素材视频 + 主题脚本 → 短视频；样本视频学习 + 新素材 + 主题脚本 → 风格化短视频。当前主要面向营销广告领域。

### PPT 生成

分步骤调用，第一步 `RunPptOutlineGeneration` 生成大纲（`WorkspaceId` + `Prompt`），以 SSE 迭代消费。

- Java：`runPptOutlineGenerationWithResponseIterable(...).iterator()`
- Python：`Params` 中 `style='RPC'`、`req_body_type='json'`、`body_type='sse'`、`pathname='/quanmiao/aimiaosou/runPptOutlineGeneration'`
- 前端渲染资源：`https://quanmiao-public.oss-cn-beijing.aliyuncs.com/quanmiao-sdk/v2.0.1/index.js`，接口请求需支持 refer 属性

> **注意**：PPT 文档明确要求“通过本地环境直接调用 PPT 流式接口，避免使用阿里云 OpenAPI（门户调试）”。此外，Python 示例的 `pathname` 为 `/quanmiao/aimiaosou/runPptOutlineGeneration`，JavaScript 示例为 `/quanmiao/miaosou/runPptOutlineGeneration`，且 `style` 分别为 `RPC` 与 `V3`，两者不一致。优先使用官方 SDK 封装方法（不手写 pathname）；若必须手写，请以服务端实际返回为准并做联调验证。

## 三方搜索 API 接入规范

企业向妙搜提供搜索服务时，需实现如下契约（详见 [三方搜索API模板](../../raw/_short/third-party-search-api-template-d17eed946ef83ed7.md)）：

- 协议 HTTP(S)，方法 `POST`，`Content-Type: application/json`
- 鉴权：`Authorization: Basic ${Token}` 或 `Authorization: Bearer ${Token}`

请求体：

| 字段 | 类型 | 必填 | 默认 | 说明 |
| --- | --- | --- | --- | --- |
| `query` | String | 是 | — | 搜索关键字 |
| `current` | Integer | 否 | 1 | 页码 |
| `size` | Integer | 否 | 20 | 每页条数 |
| `includeContent` | Boolean | 否 | true | 是否返回正文 |

响应体：`success`、`code`、`message`、`data`（Article 列表）、`current`、`size`、`total`。

Article 对象：`source`（必填）、`title`（必填）、`content`（必填，`includeContent=false` 时可返回空串）、`url`（必填）、`summary`（可选，可截取正文前 N 字）、`pubTime`（必填，格式 `yyyy-MM-dd HH:mm:ss`）。

## 限制与注意事项

- **视频素材**：单个视频不超过 200 MB，全部素材总时长不超过 20 分钟。
- **异步任务状态机**：统一为 `PENDING` / `RUNNING` → 成功或 `FAILED`。轮询必须设置最大次数与超时（智能审校示例为 300 次 × 5 秒 ≈ 25 分钟），不要无限 `while(true)`。
- **阶段依赖**：视频混剪三阶段、妙读“上传 → 校验 → 生成”、审校规则库“提交 → 解析 → 确认 → 索引”均不可跳步，需先确认前置状态成功。
- **SSE 消费**：需处理 `JSONDecodeError` 等非 JSON 事件帧；Java 侧务必检查 `Header.ErrorMessage` 并提前 break，避免无效迭代。
- **文件落地**：`AuditUtils.downloadResultFile` 将报告写入系统临时目录（`java.io.tmpdir`），可能被系统清理，下载后应立即转存到持久化目录或对象存储。
- **凭证安全**：示例中的 AK/SK 硬编码仅供演示，生产请使用环境变量或 STS 临时凭证。
- **区域限制**：所有链路当前 Endpoint 固定为 `cn-beijing`，跨地域调用需确认服务可用性。
- **文档时效**：原始文档中的 SDK 版本号、前端资源版本（v2.0.1）、控制台入口链接均为快照，集成前请以阿里云 OpenAPI 门户与最新控制台为准。

## 来源文档

- [最佳实践](../../raw/_short/miaobi-and-miaoce-best-practices-18dbf6dd3625e3f2.md) · [官网](https://help.aliyun.com/zh/model-studio/miaobi-and-miaoce-best-practices)
- [智能审校最佳实践](../../raw/_short/best-practices-for-smart-audit-fbc5e690b412918f.md) · [官网](https://help.aliyun.com/zh/model-studio/best-practices-for-smart-audit)
- [妙笔API最佳实践](../../raw/_short/best-practices-for-miaobi-api-c21821e26400df38.md) · [官网](https://help.aliyun.com/zh/model-studio/best-practices-for-miaobi-api)
- [妙策API最佳实践](../../raw/_short/best-practices-for-miaoce-api-0c799d74212f1c13.md) · [官网](https://help.aliyun.com/zh/model-studio/best-practices-for-miaoce-api)
- [三方搜索API模板](../../raw/_short/third-party-search-api-template-d17eed946ef83ed7.md) · [官网](https://help.aliyun.com/zh/model-studio/third-party-search-api-template)
- [妙读最佳实践](../../raw/_short/miaodu-best-practices-65d5a7e85423aa75.md) · [官网](https://help.aliyun.com/zh/model-studio/miaodu-best-practices)
- [妙搜API最佳实践](../../raw/_short/best-practices-for-miaosou-api-a3ea91ad17194cbd.md) · [官网](https://help.aliyun.com/zh/model-studio/best-practices-for-miaosou-api)
- [视频混剪最佳实践](../../raw/_short/best-practices-for-video-mixing-and-cutting-bd28dc7a62dad338.md) · [官网](https://help.aliyun.com/zh/model-studio/best-practices-for-video-mixing-and-cutting)
- [PPT生成最佳实践](../../raw/_short/ppt-generation-best-practices-019a3b75f1392a3a.md) · [官网](https://help.aliyun.com/zh/model-studio/ppt-generation-best-practices)


