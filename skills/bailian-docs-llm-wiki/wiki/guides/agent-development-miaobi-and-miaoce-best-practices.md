# agent development miaobi and miaoce best practices

全妙（AI 妙笔，OpenAPI 产品代号 `AiMiaoBi`，版本 `2023-08-01`）在百炼应用开发中以 PaaS API 形式提供写作、内容聚合、审校、搜索生成、文档阅读、视频混剪与 PPT 生成等能力。本文汇总各链路的前提条件、鉴权与客户端配置、核心接口与关键参数、调用编排方式及已知限制，供集成开发参考。各能力的完整示例代码见 [最佳实践](../../raw/_short/miaobi-and-miaoce-best-practices-18dbf6dd3625e3f2.md) 索引下的分篇文档。

## 1. 能力矩阵

| 能力 | 核心接口 | 交互模式 | 参考文档 |
| --- | --- | --- | --- |
| 妙笔写作 | `RunWritingV2` | SSE 流式 | [妙笔API最佳实践](../../raw/_short/best-practices-for-miaobi-api-c21821e26400df38.md) |
| 妙策话题聚合 | `SubmitDocClusterTask` / `GetDocClusterTask` | 异步任务 + 轮询 | [妙策API最佳实践](../../raw/_short/best-practices-for-miaoce-api-0c799d74212f1c13.md) |
| 智能审校 | `SubmitSmartAudit` / `GetSmartAuditResult` 等 | 异步任务 + 轮询 | [智能审校最佳实践](../../raw/_short/best-practices-for-smart-audit-fbc5e690b412918f.md) |
| 妙搜搜索生成 | `RunSearchGeneration`、数据集/信源管控 API | SSE + HTTP 管控 | [妙搜API最佳实践](../../raw/_short/best-practices-for-miaosou-api-a3ea91ad17194cbd.md) |
| 妙读辅助阅读 | `UploadDoc` / `GetDocInfo` / `RunDocIntroduction` / `RunDocSummary` | HTTP + SSE | [妙读最佳实践](../../raw/_short/miaodu-best-practices-65d5a7e85423aa75.md) |
| 视频混剪 | `AsyncUploadVideo` → `AsyncCreateClipsTimeLine` → `AsyncCreateClipsTask` | 三阶段异步任务 | [视频混剪最佳实践](../../raw/_short/best-practices-for-video-mixing-and-cutting-bd28dc7a62dad338.md) |
| PPT 生成 | `RunPptOutlineGeneration` 等 | SSE 流式 | [PPT生成最佳实践](../../raw/_short/ppt-generation-best-practices-019a3b75f1392a3a.md) |

> **注意**：原始文档均以“接口能力”维度组织，未声明各链路底层使用的具体大模型型号，也未提供模型选择参数。若业务需要指定模型，需另行确认接口是否支持，不要按通用文本生成接口的 `model` 参数假设。

## 2. 通用前提与客户端配置

### 2.1 前提条件

- 已开通对应商品服务（妙笔写作、政务公文配套工具/智能审校、妙搜、PPT 生成等分别下单，控制台入口 `aimiaobi.console.aliyun.com`）。
- 获取 **Workspace ID**（形如 `llm-xxxxxx`）。
- 获取 **AccessKey ID / AccessKey Secret**；妙策链路另需 **AgentKey**。
- 引入 SDK：`com.aliyun:alibabacloud-aimiaobi20230801`。

### 2.2 客户端固定配置

所有链路共用以下配置，建议抽取为公共 Client 工厂：

| 配置项 | 值 |
| --- | --- |
| Endpoint | `aimiaobi.cn-beijing.aliyuncs.com` |
| Region | `cn-beijing` |
| Protocol | `HTTPS` |
| SignatureVersion | `V3` |
| API Version | `2023-08-01` |
| Style / Method | `RPC` / `POST` |
| 流式响应类型 | `body_type = sse` |

推荐环境变量（智能审校文档给出的规范命名）：`ALIBABA_CLOUD_ACCESS_KEY_ID`、`ALIBABA_CLOUD_ACCESS_KEY_SECRET`、`WORKSPACE_ID`、`ENDPOINT`。

> **注意**：各文档示例的 SDK 版本不一致——妙搜 `1.0.30`、视频混剪 `1.0.68`、妙策 `1.0.81`、妙读 `1.0.86`、妙笔 `1.0.103`、PPT `1.0.104`。这些版本号是各文档撰写时的快照，并非能力最低要求，请以 [阿里云 OpenAPI 门户](https://api.aliyun.com/api-tools/sdk/AiMiaoBi?version=2023-08-01&language=java-async-tea&tab=primer-doc) 的最新版本为准，避免混用多份依赖。

> **注意**：环境变量命名在文档间不统一：妙策示例读取 `accessKeyId` / `accessKeySecret` / `domain` / `AgentKey`，PPT 的 Python 示例读取 `accessKeyId` / `accessKeySecret`，而妙笔与智能审校使用 `ALIBABA_CLOUD_*` 大写规范。集成时统一为一套命名，不要直接复制多份示例。

### 2.3 鉴权口径差异

- 妙笔、妙读、视频混剪、智能审校、PPT：以 `WorkspaceId` 作为业务空间标识。
- 妙策：请求体使用 `AgentKey`（`SubmitDocClusterTaskRequest.builder().agentKey(...)`），不使用 `WorkspaceId`。
- PPT 文档的“环境准备”同时要求获取 API Key，但示例代码实际使用 AK/SK 签名。

> **注意**：PPT 生成文档的前提条件列出“获取与配置 API Key”，而所有示例仍使用 AccessKey 签名（`auth_type='AK'`）。以示例中的 AK/SK 方式为准；API Key 属于百炼模型调用体系的凭证，不能直接替代此处的签名鉴权。

## 3. 妙笔：文章生成

### 3.1 关键参数（`RunWritingV2`）

| 参数 | 说明 |
| --- | --- |
| `WorkspaceId` | 业务空间 ID，必填 |
| `Prompt` | 写作指令，如“写一个关于机器学习的文章” |
| `UseSearch` | `true` 时启用联网检索 |
| `SourceTraceMethod` | 设为 `modelSourceTrace` 启用模型溯源，与 `UseSearch` 配合使用 |

### 3.2 流式消费要点

- Java 使用 `runWritingV2WithResponseIterable(...)` 获取 `ResponseIterable`；Python 使用 `alibabacloud_tea_openapi_sse` 的 `call_sse_api_async`。
- 逐事件检查 `header.errorMessage`，非空即中断，避免无效等待。
- 正文增量在 `header.event == "task-progress-start-generating"` 时从 `payload.output.text` 读取。
- 溯源结果从 `payload.output.generateTraceability.news` 获取，即模型**实际引用**的文章列表（区别于检索召回列表），可用于前端角标与参考链接渲染。
- 除直接写作外还支持模板写作，详见 [妙笔API最佳实践](../../raw/_short/best-practices-for-miaobi-api-c21821e26400df38.md) 的“使用模板生成文章”一节。
- Python 示例的 `read_timeout` 设为 `1000 * 100`（100 秒），长文写作建议按业务上调。

## 4. 妙策：新闻话题聚合

给定一批文档，按语义聚合为不同主题。

调用编排：

1. `SubmitDocClusterTask`，传入 `agentKey` 与 `documents` 列表，返回 `data.taskId`。
2. 轮询 `GetDocClusterTask(agentKey, taskId)`，状态为 `RUNNING` 或 `PENDING` 时继续（示例间隔 1 秒）。
3. 状态终止且 `statusCode == 200` 时，读取 `data.topics` 获取聚类主题。

工程建议：示例中的 `while(true)` 无退出上限，生产环境应加最大轮询次数与超时熔断（可参考智能审校工具类的做法）。

## 5. 智能审校

### 5.1 接口清单

| 用途 | 接口 |
| --- | --- |
| 提交审核任务 | `SubmitSmartAudit` |
| 查询审核结果 | `GetSmartAuditResult` |
| 导出审核报告 | `ExportAuditContentResult` |
| 提交规则库 | `SubmitAuditNote` |
| 查询规则库解析状态 | `GetAuditNoteProcessingStatus` |
| 确认并处理规则库 | `ConfirmAndPostProcessAuditNote` |
| 查询语义化索引状态 | `GetAuditNotePostProcessingStatus` |

支持场景：基础文章审校、图片审校、联网事实性审校、规则库准备与基于规则库的审校。规则库链路为“提交 → 解析状态 → 确认与后处理 → 语义索引状态 → 规则审校”的顺序流程。

### 5.2 轮询与结果结构

- 状态机：`PENDING` / `RUNNING` 继续轮询，`FAILED` 终止，其余视为成功。
- 官方工具类 `AuditUtils` 采用 **5 秒间隔 × 300 次**（约 25 分钟）上限，超时抛异常。
- 结果项 `errorItemDetails` 字段：`majorCode` / `majorCodeDesc`（主维度）、`subClassCode` / `subClassDesc`（子维度）、`errorLevel`、`context`、`errorWord`、`contextOffset`（错误词在上下文中的偏移）、`offset`（全文偏移）、`reason`、`rightWord`（建议修改词）。前端高亮应使用 `offset` + `errorWord` 定位。
- 依赖 `org.apache.httpcomponents.client5:httpclient5:5.2.1` 完成上传配置获取（`GenerateUploadConfig`）与报告下载。

> **注意**：`AuditUtils.downloadResultFile` 将报告写入 `java.io.tmpdir`，该目录可能被系统清理。下载后应立即转存至持久目录或对象存储。

## 6. 妙搜：搜索生成与数据源

### 6.1 数据源类型

| 类型 | 可维护性 |
| --- | --- |
| 系统内置（互联网搜索） | 不可修改 |
| 通过 API 引入企业搜索服务 | 需按三方搜索 API 规范实现 |
| 上传文件作为数据源 | 通过数据集 API 自助维护索引与知识 |

> **注意**：[妙搜API最佳实践](../../raw/_short/best-practices-for-miaosou-api-a3ea91ad17194cbd.md) 中写明“通过 API 引入数据源……目前需联系后台技术维护，暂未开放自定义”，但同目录已提供 [三方搜索API模板](../../raw/_short/third-party-search-api-template-d17eed946ef83ed7.md) 规范。前者描述可能已过时，实际接入前请向产品侧确认是否已开放自助配置。

### 6.2 管控与推理接口

- 数据集：`CreateDataset` / `GetDataset` / `UpdateDataset` / `ListDatasets` / `DeleteDataset`；文档级：`AddDatasetDocument` / `GetDatasetDocument` / `UpdateDatasetDocument` / `ListDatasetDocuments` / `SearchDatasetDocuments` / `DeleteDatasetDocument`。
- 信源配置：`SaveDataSourceOrderConfig` / `GetDataSourceOrderConfig`，控制信源启用、召回文章数与 chunk 条数。
- 推理：`RunSearchGeneration`（端到端搜索生成），通过 `chatConfig.SearchSource` 指定信源；历史查询用 `ListSearchTasks` / `ListSearchTaskDialogues` / `ListSearchTaskDialogueDatas`。
- SSE 示例基于 `okhttp` 与 `okhttp-sse` `4.9.1`。

### 6.3 三方搜索 API 接入规范

企业自建搜索服务需实现：`POST`，`Content-Type: application/json`，鉴权头 `Authorization: Basic ${Token}` 或 `Bearer ${Token}`。

请求体：

| 字段 | 类型 | 必填 | 默认 |
| --- | --- | --- | --- |
| `query` | String | 是 | — |
| `current` | Integer | 否 | 1 |
| `size` | Integer | 否 | 20 |
| `includeContent` | Boolean | 否 | true |

响应体：`success`、`code`、`message`、`data`（Article 列表）、`current`、`size`、`total`。

Article 对象：`source`、`title`、`content`、`url`、`pubTime` 必填，`summary` 可选；`pubTime` 格式固定为 `yyyy-MM-dd HH:mm:ss`；`includeContent=false` 时 `content` 可返回空字符串；无摘要字段时可截取正文前 N 字。

## 7. 妙读：文档辅助阅读

顺序调用：

1. `UploadDoc`：传入 `workspaceId` 与 `docs`（`docName` + `fileUrl`，示例使用可公网访问的 OSS 地址）。
2. `GetDocInfo`：按 `docId` 确认解析/上传是否成功，成功后再进入生成阶段。
3. 生成能力：`RunDocIntroduction`（导读，含全文总结、关键要点、章节速览，支持多语言输入输出，需 `sessionId` + `docId`，SSE 返回）、全文脑图、文档问答。

仅需全文总结时改用 `RunDocSummary`，避免为单一摘要需求承担导读的生成开销。

## 8. 视频混剪

适用领域为营销广告，支持三种场景：单长视频 + 主题脚本、多素材视频 + 主题脚本、样本视频风格学习 + 新素材 + 主题脚本（通过 `referenceVideo` 传入参考样本）。

**严格按阶段串行调用**：

```
AsyncUploadVideo → AsyncCreateClipsTimeLine → AsyncCreateClipsTask
```

- 每个阶段用 `GetAutoClipsTaskInfo(workspaceId, taskId)` 轮询，**上一阶段结束才能进入下一阶段**。
- `AsyncUploadVideoRequest` 关键参数：`workspaceId`、`sourceVideos`（`videoUrl` + `videoName`）、可选 `referenceVideo`、`splitInterval`。

**素材限制**：单个视频 ≤ 200 MB，全部素材总时长 ≤ 20 分钟。

## 9. PPT 生成

- 后端 SDK：Java `alibabacloud-aimiaobi20230801`；Python `alibabacloud-tea-openapi-sse==1.0.2`；JS `@alicloud/openapi-core`、`@alicloud/openapi-client`、`@alicloud/tea-typescript`。
- 第一步 `RunPptOutlineGeneration`：参数 `WorkspaceId` + `Prompt`，SSE 流式返回大纲。
- 前端渲染资源：`https://quanmiao-public.oss-cn-beijing.aliyuncs.com/quanmiao-sdk/v2.0.1/index.js`，接口请求需支持 refer 属性。

> **注意**：PPT 文档明确要求“通过本地环境直接调用 PPT 流式接口，避免使用阿里云 OpenAPI（门户在线调试）”，因为门户不支持 SSE 流式返回。

> **注意**：PPT 示例中的请求 `pathname` 在 Python 与 JavaScript 版本间不一致（`/quanmiao/aimiaosou/runPptOutlineGeneration` vs `/quanmiao/miaosou/runPptOutlineGeneration`），且 `style` 分别写作 `RPC` 与 `V3`。优先使用官方 SDK 封装方法（如 Java 的 `runPptOutlineGenerationWithResponseIterable`）由 SDK 生成路由；手工拼装 HTTP 请求时须先验证路径。

## 10. 限制与工程注意事项汇总

1. **地域固定**：所有链路 Endpoint 均为 `aimiaobi.cn-beijing.aliyuncs.com`，无多地域示例。
2. **凭证安全**：禁止硬编码 AK/SK，使用环境变量或 STS 临时凭证；示例中的明文写法仅供演示。
3. **异步任务必须轮询**：妙策、智能审校、视频混剪均为任务制，状态 `RUNNING`/`PENDING` 表示未完成；务必设置最大轮询次数与超时，避免死循环。
4. **流式错误处理**：SSE 场景需同时处理业务错误事件（`header.errorMessage`）与 JSON 解析异常，解析失败时打印原始 `event.data` 便于排查。
5. **素材与文件约束**：视频单文件 200 MB / 总时长 20 分钟；妙读、视频混剪的素材 URL 需服务侧可访问。
6. **结果落地**：审校报告等下载产物不要长期留在系统临时目录。
7. **版本与命名一致性**：统一 SDK 版本、统一环境变量命名、统一 `WorkspaceId` 与 `AgentKey` 的使用口径，是跨链路集成时最常见的踩坑点。

## 来源文档

- [最佳实践](../../raw/_short/miaobi-and-miaoce-best-practices-18dbf6dd3625e3f2.md) · [官网](https://help.aliyun.com/zh/model-studio/miaobi-and-miaoce-best-practices)
- [妙笔API最佳实践](../../raw/_short/best-practices-for-miaobi-api-c21821e26400df38.md) · [官网](https://help.aliyun.com/zh/model-studio/best-practices-for-miaobi-api)
- [智能审校最佳实践](../../raw/_short/best-practices-for-smart-audit-fbc5e690b412918f.md) · [官网](https://help.aliyun.com/zh/model-studio/best-practices-for-smart-audit)
- [妙策API最佳实践](../../raw/_short/best-practices-for-miaoce-api-0c799d74212f1c13.md) · [官网](https://help.aliyun.com/zh/model-studio/best-practices-for-miaoce-api)
- [三方搜索API模板](../../raw/_short/third-party-search-api-template-d17eed946ef83ed7.md) · [官网](https://help.aliyun.com/zh/model-studio/third-party-search-api-template)
- [妙搜API最佳实践](../../raw/_short/best-practices-for-miaosou-api-a3ea91ad17194cbd.md) · [官网](https://help.aliyun.com/zh/model-studio/best-practices-for-miaosou-api)
- [妙读最佳实践](../../raw/_short/miaodu-best-practices-65d5a7e85423aa75.md) · [官网](https://help.aliyun.com/zh/model-studio/miaodu-best-practices)
- [视频混剪最佳实践](../../raw/_short/best-practices-for-video-mixing-and-cutting-bd28dc7a62dad338.md) · [官网](https://help.aliyun.com/zh/model-studio/best-practices-for-video-mixing-and-cutting)
- [PPT生成最佳实践](../../raw/_short/ppt-generation-best-practices-019a3b75f1392a3a.md) · [官网](https://help.aliyun.com/zh/model-studio/ppt-generation-best-practices)


