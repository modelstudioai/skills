# agent development miaobi and miaoce best practices

全妙（AiMiaoBi）系列能力包括妙笔写作、妙策选题、妙搜搜索生成、妙读文档理解、智能审校、视频混剪与 PPT 生成，全部通过同一套 OpenAPI（产品 `AiMiaoBi`，版本 `2023-08-01`）对外提供。本页汇总各链路的接入前提、核心接口、关键参数、调用编排顺序与已知限制，便于开发者快速搭建业务应用。各能力的完整示例代码见 [最佳实践](../../raw/_short/miaobi-and-miaoce-best-practices-18dbf6dd3625e3f2.md) 索引下的子文档。

## 1. 统一接入基础

所有链路共用以下配置：

| 项 | 值 |
| --- | --- |
| Endpoint | `aimiaobi.cn-beijing.aliyuncs.com`（固定，仅北京地域） |
| Region | `cn-beijing` |
| API 版本 | `2023-08-01` |
| 协议 / 签名 | HTTPS + `SignatureVersion.V3` |
| Java SDK | `com.aliyun:alibabacloud-aimiaobi20230801` |
| Python SSE SDK | `alibabacloud-tea-openapi-sse==1.0.2` |
| JS SDK | `@alicloud/openapi-core`、`@alicloud/openapi-client`、`@alicloud/tea-typescript` |
| 鉴权 | AccessKey ID / AccessKey Secret（建议改用 STS，勿硬编码） |
| 业务空间 | `WorkspaceId`（形如 `llm-xxxx`） |
| 部分链路额外参数 | `AgentKey`（妙策、妙搜） |

客户端构造模式（Java 异步 SDK）统一为：`AsyncClient.builder().region("cn-beijing").credentialsProvider(StaticCredentialProvider...).serviceConfiguration(Configuration.create().setSignatureVersion(V3)).overrideConfiguration(...setProtocol("HTTPS").setEndpointOverride(...))`。

### SDK 版本

各文档给出的示例版本不一致：

| 链路 | 文档示例版本 |
| --- | --- |
| 妙笔写作 | 1.0.103 |
| PPT 生成 | 1.0.104 |
| 妙读 | 1.0.86 |
| 妙策 | 1.0.81 |
| 视频混剪 | 1.0.68 |
| 妙搜 | 1.0.30 |
| 智能审校 | `<latest_version>` |

> **注意**：以上版本号为各文档撰写时的快照，并非能力最低要求。实际开发请到阿里云 OpenAPI 门户取最新版本，统一使用一个 SDK 版本即可覆盖全部链路，不要按文档分别锁定旧版本（如妙搜的 1.0.30 缺少后续新增接口）。

> **注意**：环境变量命名在各文档中不统一——妙笔/智能审校使用 `ALIBABA_CLOUD_ACCESS_KEY_ID`、`ALIBABA_CLOUD_ACCESS_KEY_SECRET`、`WORKSPACE_ID`、`ENDPOINT`/`DOMAIN`；妙策与 PPT 的 Python 示例使用 `accessKeyId`、`accessKeySecret`、`domain`、`AgentKey`。移植示例代码时需先对齐变量名，否则会读到 null 凭证。

## 2. 妙笔：文章生成

核心接口 `RunWritingV2`（SSE 流式），支持直接写作与模板写作两种模式，详见 [妙笔API最佳实践](../../raw/_short/best-practices-for-miaobi-api-c21821e26400df38.md)。

关键参数：

| 参数 | 说明 |
| --- | --- |
| `WorkspaceId` | 必填，业务空间 ID |
| `Prompt` | 写作指令，如“写一个关于机器学习的文章” |
| `UseSearch` | `true` 时启用联网搜索素材 |
| `SourceTraceMethod` | 设为 `modelSourceTrace` 启用模型联网溯源 |
| 模板参数 | 模板写作场景下传入模板与变量映射（Map） |

流式消费要点：
- Java 用 `runWritingV2WithResponseIterable(...)` 迭代 `RunWritingV2ResponseBody`；Python 用 `call_sse_api_async`，`body_type='sse'`、`req_body_type='formData'`、`style='RPC'`、`pathname=""`。
- 先判断 `header.errorMessage`，非空即失败并中断。
- 正文增量在 `header.event == "task-progress-start-generating"` 时从 `payload.output.text` 读取。
- 溯源结果取 `payload.output.generateTraceability.news`，即模型实际引用的文章列表（需在循环外保留最后一次非空值）。

## 3. 妙策：选题与话题聚合

典型能力为新闻话题聚合：给定一批文档，按语义聚合成不同主题。见 [妙策API最佳实践](../../raw/_short/best-practices-for-miaoce-api-0c799d74212f1c13.md)。

调用编排（异步任务 + 轮询）：
1. `SubmitDocClusterTask`：传 `AgentKey` + `Documents` 列表，返回 `Data.TaskId`。
2. `GetDocClusterTask`：传 `AgentKey` + `TaskId`，状态为 `RUNNING` / `PENDING` 时继续轮询（示例间隔 1s）。
3. 状态终止且 `statusCode == 200` 后，读取 `Data.Topics` 获取聚类主题。

> **注意**：妙策示例使用 `AgentKey` 作为空间标识，而妙笔、妙读、视频混剪等使用 `WorkspaceId`。集成多条链路时不要混用这两个参数。

## 4. 妙搜：搜索生成与数据源集成

妙搜内置“互联网搜索”，并支持企业自有知识接入。数据源分三类（见 [妙搜API最佳实践](../../raw/_short/best-practices-for-miaosou-api-a3ea91ad17194cbd.md)）：

- **系统内置数据源**：互联网搜索，不可修改；
- **API 引入数据源**：企业提供搜索 API，由妙搜整合大模型能力；
- **上传文件数据源**：通过数据集 API 维护索引与知识。

接口分组：
- 数据源/数据集：`CreateDataset`、`GetDataset`、`UpdateDataset`、`ListDatasets`、`DeleteDataset`；文档级 `AddDatasetDocument`、`GetDatasetDocument`、`UpdateDatasetDocument`、`ListDatasetDocuments`、`SearchDatasetDocuments`、`DeleteDatasetDocument`。
- 信源管理：`SaveDataSourceOrderConfig`、`GetDataSourceOrderConfig`，控制信源启用、权重、召回文章数与 chunk 条数（也可在控制台“系统配置 → 通用/媒资搜索信源”配置）。
- 搜索生成：`RunSearchGeneration`（端到端流式），历史查询 `ListSearchTasks`、`ListSearchTaskDialogues`、`ListSearchTaskDialogueDatas`。信源通过 `chatConfig.SearchSource` 指定。

> **注意**：文档明确“通过 API 引入数据源”目前需联系后台技术维护，**暂未开放自定义**。若需接入企业搜索服务，先按下述模板实现接口，再走后台配置流程。

### 三方搜索 API 模板

企业侧需实现的接口规范（[三方搜索API模板](../../raw/_short/third-party-search-api-template-d17eed946ef83ed7.md)）：

- HTTP(S) `POST`，`Content-Type: application/json`；鉴权头 `Authorization: Basic ${Token}` 或 `Bearer ${Token}`。
- 请求体：`query`（必填）、`current`（默认 1）、`size`（默认 20）、`includeContent`（默认 true）。
- 响应体：`success`、`code`、`message`、`data`（Article 列表）、`current`、`size`、`total`。
- Article 必填字段：`source`、`title`、`content`、`url`、`pubTime`（格式 `yyyy-MM-dd HH:mm:ss`）；`summary` 可选，无摘要时可截取正文前 N 字。`includeContent=false` 时 `content` 可返回空串。

## 5. 智能审校

需单独开通“政务公文配套工具”服务。接口链路（[智能审校最佳实践](../../raw/_short/best-practices-for-smart-audit-fbc5e690b412918f.md)）：

- 审校：`SubmitSmartAudit` → 轮询 `GetSmartAuditResult` → `ExportAuditContentResult` 导出报告。
- 规则库：`SubmitAuditNote` → `GetAuditNoteProcessingStatus`（解析状态）→ `ConfirmAndPostProcessAuditNote`（确认处理）→ `GetAuditNotePostProcessingStatus`（语义化索引状态）。

支持场景：基础文章审校、图片审校、联网事实性审校、规则库准备与基于规则库的审校。

轮询与结果字段：
- 状态 `PENDING` / `RUNNING` 继续等待，`FAILED` 终止；示例每 5 秒一次、最多 300 次（约 25 分钟）后抛超时。
- `Data.ErrorItemDetails` 每项包含 `majorCode`/`majorCodeDesc`（主维度）、`subClassCode`/`subClassDesc`（子维度）、`errorLevel`、`context`、`errorWord`、`contextOffset`、`offset`（全文偏移）、`reason`、`rightWord`。定位改错建议同时使用 `offset` 与 `contextOffset`。
- 额外依赖 `org.apache.httpcomponents.client5:httpclient5:5.2.1`（用于上传素材与下载审核报告）。

> **注意**：示例工具类把报告下载到 `java.io.tmpdir`，该目录可能被系统清理。生产环境应在下载后立即转存到持久目录或对象存储。

## 6. 妙读：文档理解

流程见 [妙读最佳实践](../../raw/_short/miaodu-best-practices-65d5a7e85423aa75.md)：

1. `UploadDoc`：传 `WorkspaceId` + `Docs`（`docName`、`fileUrl`，支持 OSS 等可访问 URL）。
2. `GetDocInfo`：传 `WorkspaceId` + `DocId`，确认上传/解析成功。
3. 辅助阅读能力（流式）：
   - `RunDocIntroduction`：导读，含全文总结、关键要点、章节速览；参数 `WorkspaceId`、`SessionId`、`DocId`；支持多语言输入输出，也可对视频或 URL 生成导读。
   - `RunDocSummary`：仅需全文摘要时使用，比导读更轻量。
   - 全文脑图、文档问答等生成类接口。

## 7. 视频混剪

三阶段严格串行，每阶段用 `GetAutoClipsTaskInfo` 轮询到终态后再进入下一阶段（[视频混剪最佳实践](../../raw/_short/best-practices-for-video-mixing-and-cutting-bd28dc7a62dad338.md)）：

`AsyncUploadVideo` → `AsyncCreateClipsTimeLine` → `AsyncCreateClipsTask`

关键参数：`WorkspaceId`、`SourceVideos`（`videoUrl` + `videoName` 列表）、`SplitInterval`（切片粒度）、可选 `ReferenceVideo`（样本视频，模型学习其脚本与剪辑风格）。

支持三类场景：单长视频 + 主题脚本 → 短视频；多素材视频 + 主题脚本 → 短视频；参考样本视频风格 + 新素材 + 脚本 → 新短视频。当前主要面向营销广告领域。

**素材限制**：单个视频 ≤ 200 MB，全部素材总时长 ≤ 20 分钟。

## 8. PPT 生成

需单独开通 PPT 生成商品，并获取 API Key。分步调用，第一步为 `RunPptOutlineGeneration`（SSE）生成大纲，参数 `WorkspaceId` + `Prompt`。多语言实现见 [PPT生成最佳实践](../../raw/_short/ppt-generation-best-practices-019a3b75f1392a3a.md)。

- 后端 SSE 参数：`action=RunPptOutlineGeneration`、`version=2023-08-01`、`method=POST`、`authType=AK`、`reqBodyType=json`、`bodyType=sse`。
- 前端渲染 SDK：`https://quanmiao-public.oss-cn-beijing.aliyuncs.com/quanmiao-sdk/v2.0.1/index.js`，接口请求需支持 refer 属性。

> **注意**：文档要求“通过本地环境直接调用 PPT 流式接口，避免使用阿里云 OpenAPI（门户调试）”，即不要用 OpenAPI 在线调试替代真实调用。

> **注意**：同一接口在不同语言示例中的 `pathname` 不一致——Python 为 `/quanmiao/aimiaosou/runPptOutlineGeneration`，JavaScript 为 `/quanmiao/miaosou/runPptOutlineGeneration`，且 `style` 分别为 `RPC` 与 `V3`。以 Java SDK 封装的调用为准；自行拼 HTTP 请求时需先验证路径，避免 404。

## 9. 通用限制与注意事项

- **地域**：所有链路 Endpoint 固定北京，无多地域切换能力。
- **开通粒度**：妙笔（`sfm_miaobi_public_cn`）、PPT 生成（`sfm_pptgeneration_public_cn`）、智能审校（政务公文配套工具）为独立商品，需分别开通。
- **流式超时**：Python SSE 示例统一设置 `read_timeout=1000*100`（100 秒）。长文写作/PPT 大纲生成需保证读超时足够，并处理 `json.JSONDecodeError`（非 JSON 的心跳/异常帧）。
- **异步任务范式**：妙策、智能审校、视频混剪均为“提交任务 → 轮询状态 → 取结果”，务必设置最大轮询次数与退避，避免死循环（妙策示例为无上限 `while(true)`，生产不可直接照搬）。
- **凭证安全**：示例中的 AK/SK 硬编码或明文环境变量仅供演示，生产建议 STS 临时凭证。
- **错误处理**：流式接口检查 `header.errorMessage`；异步接口检查 `body.success` 与 `statusCode`，两者都为成功才可读取数据。

## 来源文档

- [妙笔API最佳实践](../../raw/_short/best-practices-for-miaobi-api-c21821e26400df38.md) · [官网](https://help.aliyun.com/zh/model-studio/best-practices-for-miaobi-api)
- [最佳实践](../../raw/_short/miaobi-and-miaoce-best-practices-18dbf6dd3625e3f2.md) · [官网](https://help.aliyun.com/zh/model-studio/miaobi-and-miaoce-best-practices)
- [智能审校最佳实践](../../raw/_short/best-practices-for-smart-audit-fbc5e690b412918f.md) · [官网](https://help.aliyun.com/zh/model-studio/best-practices-for-smart-audit)
- [妙搜API最佳实践](../../raw/_short/best-practices-for-miaosou-api-a3ea91ad17194cbd.md) · [官网](https://help.aliyun.com/zh/model-studio/best-practices-for-miaosou-api)
- [妙策API最佳实践](../../raw/_short/best-practices-for-miaoce-api-0c799d74212f1c13.md) · [官网](https://help.aliyun.com/zh/model-studio/best-practices-for-miaoce-api)
- [三方搜索API模板](../../raw/_short/third-party-search-api-template-d17eed946ef83ed7.md) · [官网](https://help.aliyun.com/zh/model-studio/third-party-search-api-template)
- [视频混剪最佳实践](../../raw/_short/best-practices-for-video-mixing-and-cutting-bd28dc7a62dad338.md) · [官网](https://help.aliyun.com/zh/model-studio/best-practices-for-video-mixing-and-cutting)
- [PPT生成最佳实践](../../raw/_short/ppt-generation-best-practices-019a3b75f1392a3a.md) · [官网](https://help.aliyun.com/zh/model-studio/ppt-generation-best-practices)
- [妙读最佳实践](../../raw/_short/miaodu-best-practices-65d5a7e85423aa75.md) · [官网](https://help.aliyun.com/zh/model-studio/miaodu-best-practices)


