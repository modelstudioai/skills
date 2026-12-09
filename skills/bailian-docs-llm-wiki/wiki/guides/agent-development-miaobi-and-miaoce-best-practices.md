# agent development miaobi and miaoce best practices

全妙（AiMiaoBi）系列 API 提供妙笔写作、妙策选题、智能审校、妙读阅读、妙搜搜索、视频混剪与 PPT 生成等能力，统一通过 `alibabacloud-aimiaobi20230801` SDK 调用。本文汇总各链路的接入前提、关键参数、调用顺序与限制，便于开发者快速集成到自有业务应用。完整入口见 [最佳实践](../../raw/_short/miaobi-and-miaoce-best-practices-18dbf6dd3625e3f2.md)。

## 通用接入前提

所有链路共用同一套 SDK 与服务端点：

| 项目 | 值 / 说明 |
| --- | --- |
| Maven artifact | `com.aliyun:alibabacloud-aimiaobi20230801` |
| API version | `2023-08-01` |
| Endpoint | `aimiaobi.cn-beijing.aliyuncs.com`（固定，Region `cn-beijing`） |
| 协议 / 签名 | HTTPS + `SignatureVersion.V3` |
| 鉴权 | AccessKey ID / AccessKey Secret（建议用环境变量或 STS，勿硬编码） |
| WorkspaceId | 百炼业务空间 ID，形如 `llm-xxxx`，几乎所有接口必填 |
| AgentKey | 妙策、妙搜部分管控接口需要 |

流式接口（写作、导读、PPT 大纲）使用 SSE：Java 侧用 `xxxWithResponseIterable()` 迭代；Python 侧用 `alibabacloud-tea-openapi-sse`，`body_type='sse'`、`req_body_type='formData'` 或 `'json'`，并设置 `read_timeout`（示例为 100 秒）。异步任务类接口（聚类、审校、混剪）统一采用「提交任务 → 轮询状态」模式，状态为 `RUNNING` / `PENDING` 时继续轮询。

> **注意**：各文档给出的 SDK 版本不一致（妙搜 1.0.30、视频混剪 1.0.68、妙策 1.0.81、妙读 1.0.86、妙笔 1.0.103、PPT 1.0.104），这些是文档撰写时的快照而非最低要求。请以[阿里云 OpenAPI 门户](https://api.aliyun.com/api-tools/sdk/AiMiaoBi?version=2023-08-01&language=java-async-tea&tab=primer-doc)的最新版本为准，低版本可能缺少新接口。

## 妙笔：文章生成

核心接口 `RunWritingV2`（SSE 流式）。详见 [妙笔API最佳实践](../../raw/_short/best-practices-for-miaobi-api-c21821e26400df38.md)。

关键参数：

| 参数 | 说明 |
| --- | --- |
| `WorkspaceId` | 业务空间 ID |
| `Prompt` | 写作指令，如「写一个关于机器学习的文章」 |
| `UseSearch` | 是否启用联网搜索补充素材 |
| `SourceTraceMethod` | 设为 `modelSourceTrace` 开启模型溯源 |

两种典型用法：**直接生成**（仅传 Prompt）与**模板生成**（传入模板及变量映射）。

响应处理要点：
- 逐条读取事件，先判断 `header.errorMessage`，非空即中断；
- `header.event == "task-progress-start-generating"` 时输出 `payload.output.text`；
- 循环结束后从最后一次 `payload.output.generateTraceability.news` 取模型**实际引用**的文章列表（区别于检索到的全部素材）。

## 妙策：新闻话题聚合

接口对：`SubmitDocClusterTask` → `GetDocClusterTask`。给定一批文档内容，按语义聚合为主题。参见 [妙策API最佳实践](../../raw/_short/best-practices-for-miaoce-api-0c799d74212f1c13.md)。

- 提交时传 `AgentKey` + `Documents` 列表，返回 `Data.TaskId`；
- 以约 1 秒间隔轮询 `GetDocClusterTask`，直到状态不为 `RUNNING` / `PENDING`；
- HTTP 200 后遍历 `Data.Topics` 获取聚类主题。

## 智能审校

需单独开通「政务公文配套工具」服务。接口链路见 [智能审校最佳实践](../../raw/_short/best-practices-for-smart-audit-fbc5e690b412918f.md)。

主要 API：

- 审核：`SubmitSmartAudit` → `GetSmartAuditResult` → `ExportAuditContentResult`（导出报告）
- 规则库：`SubmitAuditNote` → `GetAuditNoteProcessingStatus` → `ConfirmAndPostProcessAuditNote` → `GetAuditNotePostProcessingStatus`（语义化索引状态）

支持场景：基础文章审校、图片审校、联网事实性审校、规则库准备与基于规则库的审校。文件上传需先调 `GenerateUploadConfig` 获取上传配置。

结果字段（`ErrorItemDetails`）：`majorCode` / `majorCodeDesc`（主维度）、`subClassCode` / `subClassDesc`（子维度）、`errorLevel`、`context`、`errorWord`、`contextOffset`（错误词在上下文中的偏移）、`offset`（全文偏移）、`reason`、`rightWord`（建议修改词）。

轮询策略：每 5 秒一次，最多 300 次（约 25 分钟）；超时仍为 `RUNNING`/`PENDING` 应抛错终止，`FAILED` 直接退出。导出的报告文件默认下载到系统临时目录，可能被 OS 清理，需及时转存。

## 妙读：文档辅助阅读

三步流程（[妙读最佳实践](../../raw/_short/miaodu-best-practices-65d5a7e85423aa75.md)）：

1. `UploadDoc`：传 `Docs`（`docName` + 可公网访问的 `fileUrl`，如 OSS 地址）入库；
2. `GetDocInfo`：按 `docId` 确认解析/上传是否成功；
3. 辅助阅读：`RunDocIntroduction`（导读，含全文总结、关键要点、章节速览，SSE 流式，需 `sessionId` + `docId`）、脑图、文档问答。仅需全文总结时用 `RunDocSummary`。

导读支持文章、视频、URL 输入，并支持多语言输入输出。

## 妙搜：智能搜索生成

内置「互联网搜索」，另支持两类企业数据源（[妙搜API最佳实践](../../raw/_short/best-practices-for-miaosou-api-a3ea91ad17194cbd.md)）：

- **系统内置数据源**：不可修改；
- **API 引入数据源**：企业提供搜索 API，目前需联系后台维护，暂未开放自助配置；
- **上传文件数据源**：通过数据集 API 自行维护索引与知识。

接口分三组：
- 数据源管理：`CreateDataset` / `GetDataset` / `UpdateDataset` / `ListDatasets` / `DeleteDataset`，文档级 `AddDatasetDocument` / `GetDatasetDocument` / `UpdateDatasetDocument` / `ListDatasetDocuments` / `SearchDatasetDocuments` / `DeleteDatasetDocument`；
- 信源配置：`SaveDataSourceOrderConfig` / `GetDataSourceOrderConfig`（控制启用、召回文章数与 chunk 条数）；
- 搜索生成：`RunSearchGeneration`（端到端 SSE），历史查询 `ListSearchTasks` / `ListSearchTaskDialogues` / `ListSearchTaskDialogueDatas`。

在 `chatconfig.SearchSource` 中指定使用的信源。

### 三方搜索 API 规范

自建搜索服务需遵循 [三方搜索API模板](../../raw/_short/third-party-search-api-template-d17eed946ef83ed7.md)：HTTP(S) POST，`Content-Type: application/json`，鉴权走 `Authorization: Basic|Bearer ${token}`。

请求体：`query`（必填）、`current`（默认 1）、`size`（默认 20）、`includeContent`（默认 true）。

响应体：`success` / `code` / `message` / `data` / `current` / `size` / `total`；`data` 中每个 Article 必填 `source`、`title`、`content`、`url`、`pubTime`（格式 `yyyy-MM-dd HH:mm:ss`），可选 `summary`（无原始摘要时可截取正文前 N 字）。`includeContent=false` 时 `content` 可返回空串。

## 视频混剪

面向营销广告场景，三种模式：单长视频 + 脚本主题、多素材视频 + 脚本主题、参考样本视频学习风格 + 新素材。严格按下述顺序调用（[视频混剪最佳实践](../../raw/_short/best-practices-for-video-mixing-and-cutting-bd28dc7a62dad338.md)）：

```
AsyncUploadVideo → AsyncCreateClipsTimeLine → AsyncCreateClipsTask
```

每阶段用 `GetAutoClipsTaskInfo` 轮询，**上一阶段完成才能进入下一阶段**。上传参数含 `SourceVideos`（`videoUrl` + `videoName`）、可选 `ReferenceVideo`、`splitInterval`。

限制：单个视频素材 ≤ 200 MB，全部素材总时长 ≤ 20 分钟。

## PPT 生成

分步调用，第一步 `RunPptOutlineGeneration` 生成大纲（SSE），入参 `WorkspaceId` + `Prompt`。除 AK/SK 外还需获取并配置 API Key，前端需引入全妙 JS SDK 资源并保证请求支持 refer 属性。多语言示例见 [PPT生成最佳实践](../../raw/_short/ppt-generation-best-practices-019a3b75f1392a3a.md)。

> **注意**：PPT 流式接口必须从本地环境直连服务 endpoint，**不要经阿里云 OpenAPI 网关调试/转发**，否则流式响应无法正常返回。

> **注意**：PPT 文档中 Python 示例的 `pathname` 为 `/quanmiao/aimiaosou/runPptOutlineGeneration`，JavaScript 示例为 `/quanmiao/miaosou/runPptOutlineGeneration`，两者不一致；同时 Java SDK 走 RPC 无需 pathname。以实际 SDK 封装为准，手写 HTTP 调用时请先验证路径。

## 其他注意事项

- 妙笔/PPT 与妙策/妙搜的前提条件描述不同（前者只需 AK/SK + WorkspaceId，后者额外要求 AgentKey），集成时按具体接口的必填项准备凭证。
- 各链路需分别开通对应商品（妙笔、政务公文配套工具、PPT 生成等），未开通会直接报错。
- 所有示例中的 AccessKey 均建议改为环境变量或 STS 临时凭证读取。

## 来源文档

- [最佳实践](../../raw/_short/miaobi-and-miaoce-best-practices-18dbf6dd3625e3f2.md) · [官网](https://help.aliyun.com/zh/model-studio/miaobi-and-miaoce-best-practices)
- [妙笔API最佳实践](../../raw/_short/best-practices-for-miaobi-api-c21821e26400df38.md) · [官网](https://help.aliyun.com/zh/model-studio/best-practices-for-miaobi-api)
- [妙策API最佳实践](../../raw/_short/best-practices-for-miaoce-api-0c799d74212f1c13.md) · [官网](https://help.aliyun.com/zh/model-studio/best-practices-for-miaoce-api)
- [智能审校最佳实践](../../raw/_short/best-practices-for-smart-audit-fbc5e690b412918f.md) · [官网](https://help.aliyun.com/zh/model-studio/best-practices-for-smart-audit)
- [妙读最佳实践](../../raw/_short/miaodu-best-practices-65d5a7e85423aa75.md) · [官网](https://help.aliyun.com/zh/model-studio/miaodu-best-practices)
- [妙搜API最佳实践](../../raw/_short/best-practices-for-miaosou-api-a3ea91ad17194cbd.md) · [官网](https://help.aliyun.com/zh/model-studio/best-practices-for-miaosou-api)
- [三方搜索API模板](../../raw/_short/third-party-search-api-template-d17eed946ef83ed7.md) · [官网](https://help.aliyun.com/zh/model-studio/third-party-search-api-template)
- [视频混剪最佳实践](../../raw/_short/best-practices-for-video-mixing-and-cutting-bd28dc7a62dad338.md) · [官网](https://help.aliyun.com/zh/model-studio/best-practices-for-video-mixing-and-cutting)
- [PPT生成最佳实践](../../raw/_short/ppt-generation-best-practices-019a3b75f1392a3a.md) · [官网](https://help.aliyun.com/zh/model-studio/ppt-generation-best-practices)


