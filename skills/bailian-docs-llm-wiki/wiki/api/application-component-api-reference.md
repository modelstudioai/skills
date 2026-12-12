# application component api reference

百炼应用组件 OpenAPI（产品代号 `bailian`，版本 `2023-12-29`）提供**数据连接（原应用数据）**与**知识库（RAG）**两大模块的编程接口，覆盖类目/文件管理、解析配置、连接器与表格管理、知识库创建与检索、切片维护及监控。接口采用 ROA 签名风格，路径统一以业务空间 ID（`WorkspaceId`）为前缀，推荐通过官方多语言 SDK 调用。本页汇总接口清单、关键参数、典型调用链路与限制项，便于开发者快速对接。

## 接入准备

- **签名与 SDK**：本产品 OpenAPI 采用 [ROA](https://help.aliyun.com/zh/sdk/product-overview/roa-mechanism) 风格。优先使用官方 SDK（已封装签名逻辑）；自签名复杂度高（约 5 个工作日），建议先咨询技术支持。详见 [API概览](../../raw/application-api-reference/application-component-api-reference/api-bailian-2023-12-29-overview.md)。
- **凭证**：使用阿里云 AccessKey（不是模型调用用的 DashScope API Key）。建议创建 RAM 用户并按最小权限原则授权，避免使用主账号 AK。
- **RAM 权限**：百炼 RamCode 为 `sfm`，授权粒度为**操作级**（资源均为 `*`，不支持资源级授权）。写操作需 `AliyunBailianDataFullAccess`；部分只读接口（`DescribeFile`、`GetParseSettings`、`GetAvailableParserTypes`、`GetIndexJobStatus`）可用 `AliyunBailianDataReadOnlyAccess`。策略结构见 [授权信息](../../raw/application-api-reference/application-component-api-reference/api-bailian-2023-12-29-ram.md)。
- **业务空间**：RAM 用户除授权外还须**加入目标业务空间**。`WorkspaceId`（形如 `llm-xxxxxxxx`）需在控制台获取，当前版本未提供枚举业务空间的 API。
- **调试**：可在 OpenAPI Explorer 中直接运行接口并自动生成 SDK 示例代码。

## 接口能力总览

### 数据连接（原应用数据）

完整列表见 [数据连接（原应用数据）](../../raw/_short/api-bailian-2023-12-29-dir-data-connection-origi-a1f7f2601bd6f7cf.md)。

| 分组 | 接口 | 请求语法 |
| --- | --- | --- |
| 类目 | AddCategory / ListCategory / DeleteCategory | `POST /{WorkspaceId}/datacenter/category/`<br>`POST /{WorkspaceId}/datacenter/categories`<br>`DELETE /{WorkspaceId}/datacenter/category/{CategoryId}/` |
| 文件上传 | ApplyFileUploadLease / AddFile / AddFilesFromAuthorizedOss | `POST /{WorkspaceId}/datacenter/category/{CategoryId}`<br>`PUT /{WorkspaceId}/datacenter/file`<br>`POST /{WorkspaceId}/datacenter/file/fromoss` |
| 文件查询与维护 | ListFile / DescribeFile / UpdateFileTag / BatchUpdateFileTag / DeleteFile / DeleteFiles | `GET /{WorkspaceId}/datacenter/files`<br>`GET /{WorkspaceId}/datacenter/file/{FileId}/`<br>`PUT /{WorkspaceId}/datacenter/file/{FileId}`<br>`PUT /{WorkspaceId}/datacenter/batchupdatetag`<br>`DELETE /{WorkspaceId}/datacenter/file/{FileId}/`<br>`POST /{WorkspaceId}/datacenter/file/delete` |
| 解析配置 | GetParseSettings / GetAvailableParserTypes / ChangeParseSetting | `GET /{WorkspaceId}/datacenter/parser/settings`<br>`GET /{WorkspaceId}/datacenter/parser/parsertype`<br>`PUT /{WorkspaceId}/datacenter/parser/settings` |
| 连接器与表格 | AddConnector / UpdateConnector / GetConnector / AddTable / UpdateTableFromAuthorizedOss | `POST /{WorkspaceId}/datacenter/connector`<br>`PUT /{WorkspaceId}/datacenter/connector/{ConnectorId}`<br>`GET /{WorkspaceId}/datacenter/connector`<br>`POST /{WorkspaceId}/datacenter/table`<br>`PUT /{WorkspaceId}/datacenter/table/fromoss/{TableId}` |

`AddConnector` / `GetConnector` 当前**仅支持文件类型连接器**（`ConnectorType=FILE`）。解析配置可按扩展名指定解析器，例如 `.pdf` 使用大模型文档解析、`.jpg` 使用 Qwen VL 解析，参见 [ChangeParseSetting](../../raw/_short/api-bailian-2023-12-29-changeparsesetting-59a7c69675f499ad.md)。

### 知识库

完整列表见 [知识库](../../raw/_short/api-bailian-2023-12-29-dir-knowledge-base-f6f202ad9694348f.md)。

| 分组 | 接口 | 请求语法 |
| --- | --- | --- |
| 生命周期 | CreateIndex / SubmitIndexJob / UpdateIndex / DeleteIndex / ListIndices | `POST /{WorkspaceId}/index/create`<br>`POST /{WorkspaceId}/index/submit_index_job`<br>`POST /{WorkspaceId}/index/update`<br>`POST /{WorkspaceId}/index/delete`<br>`GET /{WorkspaceId}/index/list_indices` |
| 任务与追加 | SubmitIndexAddDocumentsJob / GetIndexJobStatus | `POST /{WorkspaceId}/index/...`<br>`GET /{WorkspaceId}/index/job/status` |
| 检索 | Retrieve | `POST /{WorkspaceId}/index/retrieve` |
| 文件视图 | ListIndexDocuments / ListIndexFileDetails / DeleteIndexDocument | `GET /{WorkspaceId}/index/list_index_documents`<br>`POST /{WorkspaceId}/index/list_index_file_detail`<br>`POST /{WorkspaceId}/index/delete_index_document` |
| 切片 | ListChunks / AddChunk / UpdateChunk / DeleteChunk | `POST /{WorkspaceId}/index/list_chunks`<br>`POST /{WorkspaceId}/chunk/create`<br>`POST /{WorkspaceId}/chunk/update`<br>`POST /{WorkspaceId}/chunk/delete` |
| 监控 | GetIndexMonitor | `GET /{WorkspaceId}/rag/index/monitor` |

`CreateIndex` 支持两类知识库：基于文档/图片/音视频的**非结构化知识库**，以及用于数据查询的**结构化知识库**（类型标识：`document`、`table`、`image`、`multimedia`）。

## 关键参数

| 参数 | 说明 |
| --- | --- |
| `WorkspaceId` | 业务空间 ID，几乎所有接口的路径参数，必填 |
| `CategoryId` | 类目 ID（`cate_...`），由 `AddCategory` 返回 |
| `FileId` | 文件 ID（`file_...`），由 `AddFile` 返回 |
| `ConnectorId` / `TableId` | 连接器 ID（`conn_...`）/ 表格 ID（`table_...`） |
| `IndexId` / `Id` / `PipelineId` | 均指知识库 ID，取自 `CreateIndex` 返回的 `Data.Id`；知识库文件类接口用 `IndexId`，`UpdateIndex` 用 `Id`，切片类接口用 `PipelineId` |
| `JobId` | 知识库创建/追加任务 ID，用于 `GetIndexJobStatus` |
| `MaxResults` + `NextToken` | 游标分页（`ListCategory`、`ListFile`）：首页只传 `MaxResults`，后续页回传上次的 `NextToken`；`NextToken` 为空表示已取完 |
| `PageNumber` + `PageSize` | 页码分页（如 `ListIndices`，起始页 1） |
| `FileIds` | `DeleteFiles` 单次最多 20 个文件 |
| `ChunkIds` | `DeleteChunk` 单次最多 10 个切片 |
| `tags` / `FileInfos` | 标签最多 100 个、总长度 ≤700；单标签 ≤32 字符，支持中英文数字、`_`、`-`，不含空格 |
| `StartTimestamp` / `EndTimestamp` | `GetIndexMonitor` 查询跨度最大 30 天，返回窗口粒度随跨度动态调整 |

## 典型调用流程

**本地文件 → 知识库 → 检索**

1. `AddCategory` 创建类目（可选，也可用已有类目）。
2. `ApplyFileUploadLease` 申请上传租约，按租约将文件上传至百炼临时存储空间。
3. `AddFile` 将临时文件导入数据连接，得到 `FileId`；用 `DescribeFile` 轮询解析状态。
4. `CreateIndex` 初始化知识库，得到 `Data.Id`。
5. **必须**调用 `SubmitIndexJob` 完成创建，否则得到空知识库（见 [CreateIndex - 创建知识库](../../raw/_short/api-bailian-2023-12-29-createindex-8bc613c75f8af371.md)）。
6. `GetIndexJobStatus` 轮询任务状态（建议间隔 ≥5 秒）。
7. `Retrieve` 检索，或在应用管理中将知识库关联到同业务空间的智能体应用（也可通过应用调用的 `rag_options` 传入 IndexId）。

**其他路径**

- **OSS 批量导入**：`AddFilesFromAuthorizedOss`（文件）、`UpdateTableFromAuthorizedOss`（表格更新）。要求 Bucket 与百炼同主账号并完成授权；不支持归档/冷归档/深度冷归档存储类型；若开启 Referer 防盗链，需将 `*.console.aliyun.com` 加入白名单。
- **增量追加**：先 `AddFile`，再 `SubmitIndexAddDocumentsJob`，然后 `GetIndexJobStatus` 查看 `Documents` 中各文件导入结果。
- **切片精修**：`ListChunks` 定位 → `UpdateChunk` 改内容/标题/是否参与检索 → `AddChunk` 补充 → `DeleteChunk` 剔除噪声。

## 限流与配额

| 限制项 | 数值 |
| --- | --- |
| 类目数量 | 每业务空间最多 500 个 |
| 5 次/秒 | AddCategory、ListCategory、DeleteCategory、ListFile、UpdateFileTag、AddFilesFromAuthorizedOss、AddConnector、UpdateConnector、GetConnector、UpdateTableFromAuthorizedOss |
| 10 次/秒 | ApplyFileUploadLease、AddFile、DescribeFile、DeleteFile、DeleteFiles、解析类接口、AddTable、CreateIndex、SubmitIndexJob、SubmitIndexAddDocumentsJob、ListIndices、DeleteIndex、DeleteIndexDocument、切片类接口 |
| 15 次/秒 | ListIndexDocuments |
| 任务轮询 | GetIndexJobStatus 建议调用间隔 ≥5 秒 |

触发限流后应退避重试；创建/追加类任务在高峰期可能耗时数小时，任务完成前不要重复提交。

## 限制与注意事项

**幂等性**：查询与更新类接口（`ListCategory`、`ListFile`、`DescribeFile`、`DeleteFile(s)`、`DeleteCategory`、`UpdateIndex`、`DeleteIndex`、`DeleteIndexDocument`、`Retrieve`、切片类接口等）具备幂等性；`AddCategory`、`ApplyFileUploadLease`、`AddFile`、`AddFilesFromAuthorizedOss`、`AddConnector`、`UpdateConnector`、`AddTable`、`ChangeParseSetting`、`CreateIndex`、`SubmitIndexJob`、`SubmitIndexAddDocumentsJob` **不具备幂等性**。`CreateIndex` 重复调用会产生多个同名知识库，建议“先查询、后创建”。

**数据表操作**：`AddCategory`、`ListCategory`、`DeleteFile`、`DeleteFiles` 均不支持数据表（新建/查询/删除），需在控制台数据集页面操作；表格数据可通过 `AddTable`、`UpdateTableFromAuthorizedOss` 管理。

**删除语义区分**：`DeleteFile` / `DeleteFiles` 只删数据集中的文件，不影响已构建的知识库；删除知识库内文件用 `DeleteIndexDocument`（不会删数据集文件）；`DeleteIndex` 不会删数据集文件，且知识库被应用关联时须先在控制台解除关联。三类删除均不可逆。可删除状态有限制：数据连接侧仅 `PARSE_FAILED` / `PARSE_SUCCESS`，知识库侧仅 `INSERT_ERROR` / `FINISH`。

**知识库类型支持差异**：`SubmitIndexAddDocumentsJob` 与 `DeleteIndexDocument` 不支持数据查询/图片问答类知识库；`UpdateChunk` 仅支持文档搜索类；`AddChunk` 支持 document/table/image，不支持 multimedia，且 table/image 仅在数据源为表格连接器（excel）时生效；`ListChunks` 对 document/multimedia 按文件查询切片，对 table/image 返回全部切片。

> **注意**：`GetIndexJobStatus` 的频率约束在两处文档中不一致——[GetIndexJobStatus](../../raw/_short/api-bailian-2023-12-29-getindexjobstatus-1e88b6ccfffe0fe4.md) 建议“调用间隔 5 秒以上”（约 12 次/分钟），而 [SubmitIndexAddDocumentsJob](../../raw/_short/api-bailian-2023-12-29-submitindexadddocumentsjo-ec4f5cf285e2c447.md) 声明“请勿高于 20 次/分钟”。实现时取更严格值（≥5 秒间隔）更安全。

> **注意**：部分接口的“接口说明”与“授权信息”表存在权限点不一致：`AddConnector` 说明中写“已包括 sfm:AddCategory 权限点”，但授权表为 `sfm:AddConnector`；`ListIndexDocuments` 说明与授权表为 `sfm:ListIndexFiles`，而 `ListIndexFileDetails` 授权表为 `sfm:ListIndexFileDetails`；`AddChunk` 说明提到 `sfm:ChunkList`。配置自定义策略时建议同时授予相关权限点或直接使用 `AliyunBailianDataFullAccess`。

> **注意**：`BatchUpdateFileTag`、`DeleteFiles`、`UpdateConnector`、`UpdateTableFromAuthorizedOss`、`AddChunk` 的授权信息章节标注“当前 API 暂无授权信息透出”，但接口说明仍要求相应权限点，属于文档未同步；以接口说明中的权限点为准。

> **注意**：`GetParseSettings` 的请求参数表将 `WorkspaceId`、`CategoryId` 标为“否”，但请求语法 `GET /{WorkspaceId}/datacenter/parser/settings` 中 `WorkspaceId` 为路径占位符，实际必须提供。

> **注意**：`Retrieve` 存在两条不同链路——本页 OpenAPI `POST /{WorkspaceId}/index/retrieve` 使用 AccessKey 签名；Spring AI Alibaba 集成走 DashScope Pipeline Retrieve，使用百炼 API Key，请求语法与本页不同，勿混用。参见 [Retrieve - 检索知识库](../../raw/_short/api-bailian-2023-12-29-retrieve-c8e6b8d718a30a84.md)。

**其他工程建议**：`Retrieve` 含复杂检索匹配，响应可能较慢，需设置合理超时与重试；切片更新/删除通常立即生效，高峰期有秒级延迟；`ListIndexFileDetails`、`ListIndices`、`DeleteIndexDocument` 等接口只要求 API 权限，不强制加入业务空间，但仍需保证 `IndexId` 属于对应空间。

## 来源文档

- [应用组件](../../raw/application-api-reference/application-component-api-reference.md) · [官网](https://help.aliyun.com/zh/model-studio/application-component-api-reference)
- [API概览](../../raw/application-api-reference/application-component-api-reference/api-bailian-2023-12-29-overview.md) · [官网](https://help.aliyun.com/zh/model-studio/api-bailian-2023-12-29-overview)
- [数据连接（原应用数据）](../../raw/_short/api-bailian-2023-12-29-dir-data-connection-origi-a1f7f2601bd6f7cf.md) · [官网](https://help.aliyun.com/zh/model-studio/api-bailian-2023-12-29-dir-data-connection-original-application-data)
- [AddCategory](../../raw/_short/api-bailian-2023-12-29-addcategory-e2fe0e0435ed504e.md) · [官网](https://help.aliyun.com/zh/model-studio/api-bailian-2023-12-29-addcategory)
- [ListCategory](../../raw/_short/api-bailian-2023-12-29-listcategory-2521532ef3e828b3.md) · [官网](https://help.aliyun.com/zh/model-studio/api-bailian-2023-12-29-listcategory)
- [DeleteCategory - 删除类目](../../raw/_short/api-bailian-2023-12-29-deletecategory-9838436bd2db3113.md) · [官网](https://help.aliyun.com/zh/model-studio/api-bailian-2023-12-29-deletecategory)
- [ApplyFileUploadLease](../../raw/_short/api-bailian-2023-12-29-applyfileuploadlease-39e8ca15e0e9561a.md) · [官网](https://help.aliyun.com/zh/model-studio/api-bailian-2023-12-29-applyfileuploadlease)
- [AddFile](../../raw/_short/api-bailian-2023-12-29-addfile-8c254b3500bc50bc.md) · [官网](https://help.aliyun.com/zh/model-studio/api-bailian-2023-12-29-addfile)
- [AddFilesFromAuthorizedOss](../../raw/_short/api-bailian-2023-12-29-addfilesfromauthorizedoss-879556d685a301b3.md) · [官网](https://help.aliyun.com/zh/model-studio/api-bailian-2023-12-29-addfilesfromauthorizedoss)
- [ListFile](../../raw/_short/api-bailian-2023-12-29-listfile-360209e3a2479f14.md) · [官网](https://help.aliyun.com/zh/model-studio/api-bailian-2023-12-29-listfile)
- [DescribeFile](../../raw/_short/api-bailian-2023-12-29-describefile-020886c28a208bf2.md) · [官网](https://help.aliyun.com/zh/model-studio/api-bailian-2023-12-29-describefile)
- [UpdateFileTag](../../raw/_short/api-bailian-2023-12-29-updatefiletag-f84d2af6a45d6553.md) · [官网](https://help.aliyun.com/zh/model-studio/api-bailian-2023-12-29-updatefiletag)
- [授权信息](../../raw/application-api-reference/application-component-api-reference/api-bailian-2023-12-29-ram.md) · [官网](https://help.aliyun.com/zh/model-studio/api-bailian-2023-12-29-ram)
- [BatchUpdateFileTag](../../raw/_short/api-bailian-2023-12-29-batchupdatefiletag-34a8f009de66cb8b.md) · [官网](https://help.aliyun.com/zh/model-studio/api-bailian-2023-12-29-batchupdatefiletag)
- [DeleteFiles](../../raw/_short/api-bailian-2023-12-29-deletefiles-96ef0815114e4e37.md) · [官网](https://help.aliyun.com/zh/model-studio/api-bailian-2023-12-29-deletefiles)
- [DeleteFile](../../raw/_short/api-bailian-2023-12-29-deletefile-7e0409a458195fe2.md) · [官网](https://help.aliyun.com/zh/model-studio/api-bailian-2023-12-29-deletefile)
- [GetParseSettings - 获取类目解析设置](../../raw/_short/api-bailian-2023-12-29-getparsesettings-522514560c54f49f.md) · [官网](https://help.aliyun.com/zh/model-studio/api-bailian-2023-12-29-getparsesettings)
- [GetAvailableParserTypes - 获取文件支持的解析器类型](../../raw/_short/api-bailian-2023-12-29-getavailableparsertypes-09561c4e0fb505d5.md) · [官网](https://help.aliyun.com/zh/model-studio/api-bailian-2023-12-29-getavailableparsertypes)
- [ChangeParseSetting](../../raw/_short/api-bailian-2023-12-29-changeparsesetting-59a7c69675f499ad.md) · [官网](https://help.aliyun.com/zh/model-studio/api-bailian-2023-12-29-changeparsesetting)
- [AddTable](../../raw/_short/api-bailian-2023-12-29-addtable-6726351659db288d.md) · [官网](https://help.aliyun.com/zh/model-studio/api-bailian-2023-12-29-addtable)
- [AddConnector](../../raw/_short/api-bailian-2023-12-29-addconnector-7a3c9650409710fe.md) · [官网](https://help.aliyun.com/zh/model-studio/api-bailian-2023-12-29-addconnector)
- [UpdateTableFromAuthorizedOss](../../raw/_short/api-bailian-2023-12-29-updatetablefromauthorized-d7436828bcf51602.md) · [官网](https://help.aliyun.com/zh/model-studio/api-bailian-2023-12-29-updatetablefromauthorizedoss)
- [UpdateConnector](../../raw/_short/api-bailian-2023-12-29-updateconnector-6a24905a7d201597.md) · [官网](https://help.aliyun.com/zh/model-studio/api-bailian-2023-12-29-updateconnector)
- [GetConnector](../../raw/_short/api-bailian-2023-12-29-getconnector-cb2e485a0efd52f7.md) · [官网](https://help.aliyun.com/zh/model-studio/api-bailian-2023-12-29-getconnector)
- [CreateIndex - 创建知识库](../../raw/_short/api-bailian-2023-12-29-createindex-8bc613c75f8af371.md) · [官网](https://help.aliyun.com/zh/model-studio/api-bailian-2023-12-29-createindex)
- [GetIndexJobStatus - 查询知识库创建或追加任务状态](../../raw/_short/api-bailian-2023-12-29-getindexjobstatus-1e88b6ccfffe0fe4.md) · [官网](https://help.aliyun.com/zh/model-studio/api-bailian-2023-12-29-getindexjobstatus)
- [SubmitIndexJob - 提交知识库创建任务](../../raw/_short/api-bailian-2023-12-29-submitindexjob-63b38294171880d4.md) · [官网](https://help.aliyun.com/zh/model-studio/api-bailian-2023-12-29-submitindexjob)
- [SubmitIndexAddDocumentsJob - 提交知识库文件追加任务](../../raw/_short/api-bailian-2023-12-29-submitindexadddocumentsjo-ec4f5cf285e2c447.md) · [官网](https://help.aliyun.com/zh/model-studio/api-bailian-2023-12-29-submitindexadddocumentsjob)
- [Retrieve - 检索知识库](../../raw/_short/api-bailian-2023-12-29-retrieve-c8e6b8d718a30a84.md) · [官网](https://help.aliyun.com/zh/model-studio/api-bailian-2023-12-29-retrieve)
- [ListIndexDocuments - 查询知识库文件列表](../../raw/_short/api-bailian-2023-12-29-listindexdocuments-9f0db0388c421903.md) · [官网](https://help.aliyun.com/zh/model-studio/api-bailian-2023-12-29-listindexdocuments)
- [ListIndexFileDetails - 查询知识库文件详情](../../raw/_short/api-bailian-2023-12-29-listindexfiledetails-0e2036d0ef0d8fe8.md) · [官网](https://help.aliyun.com/zh/model-studio/api-bailian-2023-12-29-listindexfiledetails)
- [UpdateIndex - 更新知识库](../../raw/_short/api-bailian-2023-12-29-updateindex-551997e1d335e340.md) · [官网](https://help.aliyun.com/zh/model-studio/api-bailian-2023-12-29-updateindex)
- [DeleteIndexDocument - 删除知识库下的文件](../../raw/_short/api-bailian-2023-12-29-deleteindexdocument-0792a83f5a741348.md) · [官网](https://help.aliyun.com/zh/model-studio/api-bailian-2023-12-29-deleteindexdocument)
- [ListIndices - 查询知识库列表](../../raw/_short/api-bailian-2023-12-29-listindices-c555173be752eaaf.md) · [官网](https://help.aliyun.com/zh/model-studio/api-bailian-2023-12-29-listindices)
- [DeleteIndex - 删除知识库](../../raw/_short/api-bailian-2023-12-29-deleteindex-500502bd6df1c49c.md) · [官网](https://help.aliyun.com/zh/model-studio/api-bailian-2023-12-29-deleteindex)
- [ListChunks - 查询索引下的分片列表](../../raw/_short/api-bailian-2023-12-29-listchunks-30a6c87b93a583c6.md) · [官网](https://help.aliyun.com/zh/model-studio/api-bailian-2023-12-29-listchunks)
- [知识库](../../raw/_short/api-bailian-2023-12-29-dir-knowledge-base-f6f202ad9694348f.md) · [官网](https://help.aliyun.com/zh/model-studio/api-bailian-2023-12-29-dir-knowledge-base)
- [AddChunk - 新增切片](../../raw/_short/api-bailian-2023-12-29-addchunk-1607bcddf6713fd9.md) · [官网](https://help.aliyun.com/zh/model-studio/api-bailian-2023-12-29-addchunk)
- [DeleteChunk - 删除切片](../../raw/_short/api-bailian-2023-12-29-deletechunk-d249422088735d90.md) · [官网](https://help.aliyun.com/zh/model-studio/api-bailian-2023-12-29-deletechunk)
- [UpdateChunk - 修改切片](../../raw/_short/api-bailian-2023-12-29-updatechunk-589b46fcc24261f8.md) · [官网](https://help.aliyun.com/zh/model-studio/api-bailian-2023-12-29-updatechunk)
- [GetIndexMonitor - 获取知识库监控数据](../../raw/_short/api-bailian-2023-12-29-getindexmonitor-3a609181d5c9c034.md) · [官网](https://help.aliyun.com/zh/model-studio/api-bailian-2023-12-29-getindexmonitor)
- [版本说明](../../raw/application-api-reference/application-component-api-reference/api-bailian-2023-12-29-changeset.md) · [官网](https://help.aliyun.com/zh/model-studio/api-bailian-2023-12-29-changeset)
- [服务接入点](../../raw/application-api-reference/application-component-api-reference/api-bailian-2023-12-29-endpoint.md) · [官网](https://help.aliyun.com/zh/model-studio/api-bailian-2023-12-29-endpoint)
- [API目录](../../raw/application-api-reference/application-component-api-reference/api-bailian-2023-12-29-dir.md) · [官网](https://help.aliyun.com/zh/model-studio/api-bailian-2023-12-29-dir)


