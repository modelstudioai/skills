# application component api reference

百炼应用组件 API（产品代号 `bailian/2023-12-29`）提供对**数据连接（原应用数据）**、**知识库（RAG 索引与切片）**和 **Prompt 模板**的程序化管理能力，采用 ROA 签名风格的 OpenAPI。本文汇总接入方式、鉴权要求、各模块 API 清单与关键参数、典型调用流程，以及限流与功能边界，供集成开发时快速查阅。

## 接入方式

### API 标准与 SDK

- 签名风格：ROA（RESTful），版本 `2023-12-29`。
- 推荐使用官方多语言 SDK（已封装签名逻辑），可在 OpenAPI Explorer 中在线调试并自动生成示例代码。自签名对接复杂度高（约 5 个工作日），不建议自行实现，详见 [API概览](../../raw/application-api-reference/application-component-api-reference/api-bailian-2023-12-29-overview.md)。
- 凭证：阿里云 AccessKey（AK/SK）。**注意这套 OpenAPI 使用 AccessKey，而非模型调用用的百炼 API Key。**

### 服务接入点

| 地域 | 地域 ID | 公网接入地址 | VPC 接入地址 |
| --- | --- | --- | --- |
| 华北2（北京） | cn-beijing | bailian.cn-beijing.aliyuncs.com | bailian-vpc.cn-beijing.aliyuncs.com |
| 新加坡 | ap-southeast-1 | bailian.ap-southeast-1.aliyuncs.com | bailian-vpc.ap-southeast-1.aliyuncs.com |

来源：[服务接入点](../../raw/application-api-reference/application-component-api-reference/api-bailian-2023-12-29-endpoint.md)。

### 鉴权与业务空间

- RAM 代码（RamCode）为 `sfm`，授权粒度为**操作级**，资源类型均为「全部资源」（`*`），不支持资源级授权。策略结构见 [授权信息](../../raw/application-api-reference/application-component-api-reference/api-bailian-2023-12-29-ram.md)。
- RAM 用户调用需同时满足两点：
  1. 授予 API 权限策略：写操作需 `AliyunBailianDataFullAccess`；部分只读接口（`DescribeFile`、`GetParseSettings`、`GetAvailableParserTypes`、`GetIndexJobStatus`）`AliyunBailianDataReadOnlyAccess` 亦可。
  2. 已加入目标**[业务空间（Workspace）](../concepts/workspace.md)**。
- 阿里云主账号默认拥有权限，可直接调用；生产环境建议按最小权限原则使用 RAM 用户。

## 功能模块与 API 清单

### 1. 数据连接（原应用数据）

管理类目、文件、连接器、表格与解析设置。完整列表见 [数据连接（原应用数据）](../../raw/_short/api-bailian-2023-12-29-dir-data-connection-origi-a1f7f2601bd6f7cf.md)。

| 分组 | API | 请求语法 |
| --- | --- | --- |
| 类目 | AddCategory / ListCategory / DeleteCategory | `POST /{WorkspaceId}/datacenter/category/`<br>`POST /{WorkspaceId}/datacenter/categories`<br>`DELETE /{WorkspaceId}/datacenter/category/{CategoryId}/` |
| 文件上传 | ApplyFileUploadLease / AddFile / AddFilesFromAuthorizedOss | `POST /{WorkspaceId}/datacenter/category/{CategoryId}`<br>`PUT /{WorkspaceId}/datacenter/file`<br>`POST /{WorkspaceId}/datacenter/file/fromoss` |
| 文件查询 | ListFile / DescribeFile | `GET /{WorkspaceId}/datacenter/files`<br>`GET /{WorkspaceId}/datacenter/file/{FileId}/` |
| 文件标签 | UpdateFileTag / BatchUpdateFileTag | `PUT /{WorkspaceId}/datacenter/file/{FileId}`<br>`PUT /{WorkspaceId}/datacenter/batchupdatetag` |
| 文件删除 | DeleteFile / DeleteFiles | `DELETE /{WorkspaceId}/datacenter/file/{FileId}/`<br>`POST /{WorkspaceId}/datacenter/file/delete` |
| 解析配置 | GetParseSettings / ChangeParseSetting / GetAvailableParserTypes | `GET|PUT /{WorkspaceId}/datacenter/parser/settings`<br>`GET /{WorkspaceId}/datacenter/parser/parsertype` |
| 连接器与表格 | AddConnector / UpdateConnector / GetConnector / AddTable / UpdateTableFromAuthorizedOss | `POST /{WorkspaceId}/datacenter/connector`<br>`PUT /{WorkspaceId}/datacenter/connector/{ConnectorId}`<br>`GET /{WorkspaceId}/datacenter/connector`<br>`POST /{WorkspaceId}/datacenter/table`<br>`PUT /{WorkspaceId}/datacenter/table/fromoss/{TableId}` |

### 2. 知识库

覆盖知识库生命周期、异步任务、检索、文件与切片管理、监控，目录见 [知识库](../../raw/_short/api-bailian-2023-12-29-dir-knowledge-base-f6f202ad9694348f.md)。

| 分组 | API | 请求语法 |
| --- | --- | --- |
| 生命周期 | CreateIndex / UpdateIndex / DeleteIndex / ListIndices | `POST /{WorkspaceId}/index/create`<br>`POST /{WorkspaceId}/index/update`<br>`POST /{WorkspaceId}/index/delete`<br>`GET /{WorkspaceId}/index/list_indices` |
| 异步任务 | SubmitIndexJob / SubmitIndexAddDocumentsJob / GetIndexJobStatus | `POST /{WorkspaceId}/index/submit_index_job`<br>`POST /{WorkspaceId}/index/add_documents_to_index`<br>`GET /{WorkspaceId}/index/job/status` |
| 检索 | Retrieve | `POST /{WorkspaceId}/index/retrieve` |
| 文件 | ListIndexDocuments / ListIndexFileDetails / DeleteIndexDocument | `GET /{WorkspaceId}/index/list_index_documents`<br>`POST /{WorkspaceId}/index/list_index_file_detail`<br>`POST /{WorkspaceId}/index/delete_index_document` |
| 切片 | ListChunks / AddChunk / UpdateChunk / DeleteChunk | `POST /{WorkspaceId}/chunk/create`<br>`POST /{WorkspaceId}/chunk/update`<br>`POST /{WorkspaceId}/chunk/delete` |
| 监控 | GetIndexMonitor | `GET /{WorkspaceId}/rag/index/monitor` |

`CreateIndex` 支持两类知识库：基于文档/图片/音视频的**非结构化知识库**，以及用于数据查询的**结构化知识库**（见 [CreateIndex - 创建知识库](../../raw/_short/api-bailian-2023-12-29-createindex-8bc613c75f8af371.md)）。切片接口中知识库类型标识为 `document` / `table` / `image` / `multimedia`。

### 3. Prompt 模板

`CreatePromptTemplate`、`GetPromptTemplate`、`UpdatePromptTemplate`、`DeletePromptTemplate`、`ListPromptTemplates`，见 [Prompt 模板](../../raw/_short/api-bailian-2023-12-29-dir-prompt-engineering-11ee962a5f5d5d1e.md)。

创建接口：`POST /{workspaceId}/promptTemplates`，请求体 `name`（必填）、`content`（必填，变量用 `${var}` 占位），返回 `promptTemplateId`、`requestId`。**暂不支持文生图 Prompt 模板的创建**（[CreatePromptTemplate - 创建Prompt模板](../../raw/_short/api-bailian-2023-12-29-createprompttemplate-1194e536beb0529a.md)）。

> **注意**：[API目录](../../raw/application-api-reference/application-component-api-reference/api-bailian-2023-12-29-dir.md) 仅列出「数据连接」与「知识库」两个分组，未收录 Prompt 模板分组，但 Prompt 模板接口文档已存在。以实际接口文档与 SDK 为准。

## 关键参数

| 参数 | 说明 |
| --- | --- |
| `WorkspaceId` | 业务空间 ID（如 `llm-3shx2gu255oqxxxx`），几乎所有接口的路径参数。**2023-12-29 版本未提供枚举业务空间的 API**，需在控制台获取。 |
| `CategoryId` | 类目 ID，`AddCategory` 返回；每个业务空间最多 **500 个类目**。 |
| `FileId` | 文件 ID，`AddFile` 返回（形如 `file_xxx_10045951`）。 |
| `IndexId` / `Id` / `PipelineId` | 均指知识库 ID，即 `CreateIndex` 返回的 `Data.Id`。索引类接口用 `IndexId`（`UpdateIndex` 用 `Id`），切片类接口用 `PipelineId`。 |
| `JobId` | 知识库创建/追加任务 ID，用于 `GetIndexJobStatus` 轮询。 |
| `ConnectorId` / `TableId` | 连接器实例 ID（`conn_xxx`）与表格 ID（`table_xxx`）。 |
| `MaxResults` + `NextToken` | 游标分页（`ListFile`、`ListCategory`）：首页只传 `MaxResults`，后续页回传上次的 `NextToken`；`NextToken` 为空表示已取完。 |
| `PageNumber` + `PageSize` | 页码分页（`ListIndices`），起始页为 1。 |
| `FileIds` | `DeleteFiles` 单次最多 **20 个**文件。 |
| `ChunkIds` | `DeleteChunk` 单次最多 **10 个**切片。 |
| `tags` | 单文件最多 **100 个**标签，标签字符总长 ≤ **700**，单标签 ≤ **32** 字符；支持 Unicode letter、`_`、`-`，不含空格。 |
| `StartTimestamp` / `EndTimestamp` | `GetIndexMonitor` 查询跨度最大 **30 天**，返回时间窗口粒度随跨度动态调整。 |

> **注意**：分页机制在不同接口间不统一（游标式 vs 页码式），封装通用列表逻辑时需按接口区分。

## 典型调用流程

### 上传文件到数据连接

1. `ApplyFileUploadLease` 申请上传租约（用于知识库文件或智能体应用会话文件），参见 [ApplyFileUploadLease](../../raw/_short/api-bailian-2023-12-29-applyfileuploadlease-39e8ca15e0e9561a.md)。
2. 按租约将文件上传至百炼临时存储空间。
3. `AddFile` 将临时存储中的文件导入数据连接，得到 `FileId`（[AddFile](../../raw/_short/api-bailian-2023-12-29-addfile-8c254b3500bc50bc.md)）。
4. `DescribeFile` 轮询解析状态，直到 `PARSE_SUCCESS` 或 `PARSE_FAILED`。

批量场景可改用 `AddFilesFromAuthorizedOss` 从已授权 OSS Bucket 导入；表格数据用 `AddTable` + `UpdateTableFromAuthorizedOss`。

**OSS 导入前置条件**：Bucket 与百炼同属一个主账号并完成授权；不支持归档/冷归档/深度冷归档存储类型（支持内容加密、公共读写/公共读/私有）；若开启 Referer 防盗链，需将 `*.console.aliyun.com` 加入白名单。

### 构建并检索知识库

1. `CreateIndex` 初始化知识库，拿到 `IndexId`。**此步仅初始化，不调用下一步会得到空知识库。**
2. `SubmitIndexJob` 提交创建任务；高峰期可能耗时数小时，任务完成前不要重复提交。
3. `GetIndexJobStatus` 轮询任务状态（建议间隔 ≥ 5 秒）。
4. 追加文件：先 `AddFile` 上传并解析，再 `SubmitIndexAddDocumentsJob`，同样用 `GetIndexJobStatus` 跟踪，返回的 `Documents` 可逐文件确认导入结果。
5. 消费方式二选一：在应用管理中关联同业务空间的智能体应用（或应用调用时通过 `rag_options` 传入 `IndexId`）；或直接调用 `Retrieve` 检索。

`Retrieve` 包含复杂检索与匹配，响应可能较慢，需合理设置超时与重试策略。

> **注意**：`Retrieve` 存在两条不同链路——本页所述 OpenAPI（`POST /{WorkspaceId}/index/retrieve`，AccessKey 鉴权）与 Spring AI Alibaba 使用的 DashScope Pipeline Retrieve（百炼 API Key 鉴权）。两者请求语法与凭证不通用，勿混用，见 [Retrieve - 检索知识库](../../raw/_short/api-bailian-2023-12-29-retrieve-c8e6b8d718a30a84.md)。

## 限流

各接口独立限流，超限返回限流错误，应退避重试。

| 频率上限 | 接口 |
| --- | --- |
| 5 次/秒 | AddCategory、ListCategory、DeleteCategory、ListFile、UpdateFileTag、AddFilesFromAuthorizedOss、UpdateTableFromAuthorizedOss、AddConnector、UpdateConnector、GetConnector |
| 10 次/秒 | ApplyFileUploadLease、AddFile、DescribeFile、DeleteFile、DeleteFiles、GetParseSettings、ChangeParseSetting、GetAvailableParserTypes、AddTable、CreateIndex、SubmitIndexJob、SubmitIndexAddDocumentsJob、ListIndices、DeleteIndex、DeleteIndexDocument、AddChunk、UpdateChunk、DeleteChunk |
| 15 次/秒 | ListIndexDocuments |
| 特殊 | GetIndexJobStatus：建议调用间隔 ≥ 5 秒 |

> **注意**：`GetIndexJobStatus` 的频率描述在文档间不一致——[GetIndexJobStatus](../../raw/_short/api-bailian-2023-12-29-getindexjobstatus-1e88b6ccfffe0fe4.md) 建议间隔 ≥ 5 秒，而 [SubmitIndexAddDocumentsJob](../../raw/_short/api-bailian-2023-12-29-submitindexadddocumentsjo-ec4f5cf285e2c447.md) 写「不高于 20 次/分钟」（约 3 秒一次）。建议按更保守的 5 秒间隔实现轮询。

## 幂等性

- **具幂等性**：ListCategory、DeleteCategory、ListFile、DescribeFile、DeleteFile、DeleteFiles、GetParseSettings、GetAvailableParserTypes、GetConnector、GetIndexJobStatus、ListIndexDocuments、ListIndexFileDetails、ListIndices、UpdateIndex、DeleteIndex、DeleteIndexDocument、Retrieve、AddChunk、UpdateChunk、DeleteChunk。
- **不具幂等性**：AddCategory、ApplyFileUploadLease、AddFile、AddFilesFromAuthorizedOss、AddTable、AddConnector、UpdateConnector、ChangeParseSetting、UpdateTableFromAuthorizedOss、CreateIndex、SubmitIndexJob、SubmitIndexAddDocumentsJob。

`CreateIndex` 重复调用会创建多个同名知识库，建议「先查询（`ListIndices`）、后创建」实现业务侧幂等。

## 限制与注意事项

**功能边界**

- 类目/文件 API **不支持数据表的新增、查询与删除**，需在控制台「数据集 → 表格数据集 → 数据表管理」操作；表格连接器场景请使用 `AddTable` / `UpdateTableFromAuthorizedOss`。
- `AddConnector` / `GetConnector` 当前**仅支持文件类型连接器**（`ConnectorType=FILE`）。
- `SubmitIndexAddDocumentsJob`、`DeleteIndexDocument` **不支持数据查询类 / 图片问答类知识库**，需在控制台更新。
- `UpdateChunk` **仅支持文档搜索类知识库**；`AddChunk` 支持 document / table / image，**不支持 multimedia（音视频）**，且 table / image 仅在数据源为表格连接器（excel）时生效。
- `CreatePromptTemplate` 不支持文生图模板。

**删除语义（易混淆）**

- `DeleteFile` / `DeleteFiles` 删除的是**数据集中的文件**，不影响已构建的知识库；删除知识库内文件须用 `DeleteIndexDocument`；反之 `DeleteIndexDocument` / `DeleteIndex` 也不会删除数据集中的文件。
- `DeleteFile` / `DeleteFiles` 仅能删除 `PARSE_FAILED` 或 `PARSE_SUCCESS` 状态的文件；`DeleteIndexDocument` 仅能删除 `INSERT_ERROR` 或 `FINISH` 状态的文件。
- 所有删除均为**不可逆硬删除**（含 `DeleteChunk`，删除后无法检索召回）。`DeleteIndex` 前若知识库仍被应用关联，需先在控制台解除关联。

**生效延迟**

- 切片更新/删除通常立即生效，高峰期可能有秒级延迟；知识库创建/追加为异步任务，高峰期可能耗时数小时。

**文档一致性问题（集成时以实际接口/SDK 为准）**

> **注意**：部分接口「接口说明」中的权限点与「授权信息」表不一致：`AddConnector` 说明写 `sfm:AddCategory`，授权表为 `sfm:AddConnector`；`ListIndexDocuments` 说明与授权表均为 `sfm:ListIndexFiles`，而 `ListIndexFileDetails` 说明写 `sfm:ListIndexFiles`、授权表为 `sfm:ListIndexFileDetails`；`AddChunk` 说明写 `sfm:ChunkList`。使用自定义 RAM 策略时，建议直接使用 `AliyunBailianDataFullAccess`，或同时授予上述相关权限点。

> **注意**：`DeleteFiles`、`BatchUpdateFileTag`、`UpdateConnector`、`UpdateTableFromAuthorizedOss`、`AddChunk` 的「授权信息」标注为「当前 API 暂无授权信息透出」，但接口说明仍要求 `AliyunBailianDataFullAccess`。授权信息缺失不代表免鉴权。

> **注意**：`GetParseSettings` 的请求语法含路径变量 `{WorkspaceId}`，但参数表将其标为「非必填」；实际调用仍应传入业务空间 ID。此外 `ListCategory` 使用 `POST` 而非 `GET`，`DeleteIndex` 的访问级别标为 `none` 而非 `delete`，属文档标注差异，不影响实际行为。

## 来源文档

- [应用组件](../../raw/application-api-reference/application-component-api-reference.md) · [官网](https://help.aliyun.com/zh/model-studio/application-component-api-reference)
- [API概览](../../raw/application-api-reference/application-component-api-reference/api-bailian-2023-12-29-overview.md) · [官网](https://help.aliyun.com/zh/model-studio/api-bailian-2023-12-29-overview)
- [服务接入点](../../raw/application-api-reference/application-component-api-reference/api-bailian-2023-12-29-endpoint.md) · [官网](https://help.aliyun.com/zh/model-studio/api-bailian-2023-12-29-endpoint)
- [授权信息](../../raw/application-api-reference/application-component-api-reference/api-bailian-2023-12-29-ram.md) · [官网](https://help.aliyun.com/zh/model-studio/api-bailian-2023-12-29-ram)
- [API目录](../../raw/application-api-reference/application-component-api-reference/api-bailian-2023-12-29-dir.md) · [官网](https://help.aliyun.com/zh/model-studio/api-bailian-2023-12-29-dir)
- [数据连接（原应用数据）](../../raw/_short/api-bailian-2023-12-29-dir-data-connection-origi-a1f7f2601bd6f7cf.md) · [官网](https://help.aliyun.com/zh/model-studio/api-bailian-2023-12-29-dir-data-connection-original-application-data)
- [DeleteCategory - 删除类目](../../raw/_short/api-bailian-2023-12-29-deletecategory-9838436bd2db3113.md) · [官网](https://help.aliyun.com/zh/model-studio/api-bailian-2023-12-29-deletecategory)
- [ApplyFileUploadLease](../../raw/_short/api-bailian-2023-12-29-applyfileuploadlease-39e8ca15e0e9561a.md) · [官网](https://help.aliyun.com/zh/model-studio/api-bailian-2023-12-29-applyfileuploadlease)
- [AddFile](../../raw/_short/api-bailian-2023-12-29-addfile-8c254b3500bc50bc.md) · [官网](https://help.aliyun.com/zh/model-studio/api-bailian-2023-12-29-addfile)
- [AddFilesFromAuthorizedOss](../../raw/_short/api-bailian-2023-12-29-addfilesfromauthorizedoss-879556d685a301b3.md) · [官网](https://help.aliyun.com/zh/model-studio/api-bailian-2023-12-29-addfilesfromauthorizedoss)
- [ListFile](../../raw/_short/api-bailian-2023-12-29-listfile-360209e3a2479f14.md) · [官网](https://help.aliyun.com/zh/model-studio/api-bailian-2023-12-29-listfile)
- [DescribeFile](../../raw/_short/api-bailian-2023-12-29-describefile-020886c28a208bf2.md) · [官网](https://help.aliyun.com/zh/model-studio/api-bailian-2023-12-29-describefile)
- [UpdateFileTag](../../raw/_short/api-bailian-2023-12-29-updatefiletag-f84d2af6a45d6553.md) · [官网](https://help.aliyun.com/zh/model-studio/api-bailian-2023-12-29-updatefiletag)
- [AddCategory](../../raw/_short/api-bailian-2023-12-29-addcategory-e2fe0e0435ed504e.md) · [官网](https://help.aliyun.com/zh/model-studio/api-bailian-2023-12-29-addcategory)
- [BatchUpdateFileTag](../../raw/_short/api-bailian-2023-12-29-batchupdatefiletag-34a8f009de66cb8b.md) · [官网](https://help.aliyun.com/zh/model-studio/api-bailian-2023-12-29-batchupdatefiletag)
- [DeleteFile](../../raw/_short/api-bailian-2023-12-29-deletefile-7e0409a458195fe2.md) · [官网](https://help.aliyun.com/zh/model-studio/api-bailian-2023-12-29-deletefile)
- [DeleteFiles](../../raw/_short/api-bailian-2023-12-29-deletefiles-96ef0815114e4e37.md) · [官网](https://help.aliyun.com/zh/model-studio/api-bailian-2023-12-29-deletefiles)
- [GetParseSettings - 获取类目解析设置](../../raw/_short/api-bailian-2023-12-29-getparsesettings-522514560c54f49f.md) · [官网](https://help.aliyun.com/zh/model-studio/api-bailian-2023-12-29-getparsesettings)
- [GetAvailableParserTypes - 获取文件支持的解析器类型](../../raw/_short/api-bailian-2023-12-29-getavailableparsertypes-09561c4e0fb505d5.md) · [官网](https://help.aliyun.com/zh/model-studio/api-bailian-2023-12-29-getavailableparsertypes)
- [AddTable](../../raw/_short/api-bailian-2023-12-29-addtable-6726351659db288d.md) · [官网](https://help.aliyun.com/zh/model-studio/api-bailian-2023-12-29-addtable)
- [ChangeParseSetting](../../raw/_short/api-bailian-2023-12-29-changeparsesetting-59a7c69675f499ad.md) · [官网](https://help.aliyun.com/zh/model-studio/api-bailian-2023-12-29-changeparsesetting)
- [AddConnector](../../raw/_short/api-bailian-2023-12-29-addconnector-7a3c9650409710fe.md) · [官网](https://help.aliyun.com/zh/model-studio/api-bailian-2023-12-29-addconnector)
- [UpdateTableFromAuthorizedOss](../../raw/_short/api-bailian-2023-12-29-updatetablefromauthorized-d7436828bcf51602.md) · [官网](https://help.aliyun.com/zh/model-studio/api-bailian-2023-12-29-updatetablefromauthorizedoss)
- [ListCategory](../../raw/_short/api-bailian-2023-12-29-listcategory-2521532ef3e828b3.md) · [官网](https://help.aliyun.com/zh/model-studio/api-bailian-2023-12-29-listcategory)
- [UpdateConnector](../../raw/_short/api-bailian-2023-12-29-updateconnector-6a24905a7d201597.md) · [官网](https://help.aliyun.com/zh/model-studio/api-bailian-2023-12-29-updateconnector)
- [GetConnector](../../raw/_short/api-bailian-2023-12-29-getconnector-cb2e485a0efd52f7.md) · [官网](https://help.aliyun.com/zh/model-studio/api-bailian-2023-12-29-getconnector)
- [知识库](../../raw/_short/api-bailian-2023-12-29-dir-knowledge-base-f6f202ad9694348f.md) · [官网](https://help.aliyun.com/zh/model-studio/api-bailian-2023-12-29-dir-knowledge-base)
- [GetIndexJobStatus - 查询知识库创建或追加任务状态](../../raw/_short/api-bailian-2023-12-29-getindexjobstatus-1e88b6ccfffe0fe4.md) · [官网](https://help.aliyun.com/zh/model-studio/api-bailian-2023-12-29-getindexjobstatus)
- [CreateIndex - 创建知识库](../../raw/_short/api-bailian-2023-12-29-createindex-8bc613c75f8af371.md) · [官网](https://help.aliyun.com/zh/model-studio/api-bailian-2023-12-29-createindex)
- [SubmitIndexJob - 提交知识库创建任务](../../raw/_short/api-bailian-2023-12-29-submitindexjob-63b38294171880d4.md) · [官网](https://help.aliyun.com/zh/model-studio/api-bailian-2023-12-29-submitindexjob)
- [ListIndexDocuments - 查询知识库文件列表](../../raw/_short/api-bailian-2023-12-29-listindexdocuments-9f0db0388c421903.md) · [官网](https://help.aliyun.com/zh/model-studio/api-bailian-2023-12-29-listindexdocuments)
- [SubmitIndexAddDocumentsJob - 提交知识库文件追加任务](../../raw/_short/api-bailian-2023-12-29-submitindexadddocumentsjo-ec4f5cf285e2c447.md) · [官网](https://help.aliyun.com/zh/model-studio/api-bailian-2023-12-29-submitindexadddocumentsjob)
- [Retrieve - 检索知识库](../../raw/_short/api-bailian-2023-12-29-retrieve-c8e6b8d718a30a84.md) · [官网](https://help.aliyun.com/zh/model-studio/api-bailian-2023-12-29-retrieve)
- [ListIndexFileDetails - 查询知识库文件详情](../../raw/_short/api-bailian-2023-12-29-listindexfiledetails-0e2036d0ef0d8fe8.md) · [官网](https://help.aliyun.com/zh/model-studio/api-bailian-2023-12-29-listindexfiledetails)
- [DeleteIndexDocument - 删除知识库下的文件](../../raw/_short/api-bailian-2023-12-29-deleteindexdocument-0792a83f5a741348.md) · [官网](https://help.aliyun.com/zh/model-studio/api-bailian-2023-12-29-deleteindexdocument)
- [ListIndices - 查询知识库列表](../../raw/_short/api-bailian-2023-12-29-listindices-c555173be752eaaf.md) · [官网](https://help.aliyun.com/zh/model-studio/api-bailian-2023-12-29-listindices)
- [UpdateIndex - 更新知识库](../../raw/_short/api-bailian-2023-12-29-updateindex-551997e1d335e340.md) · [官网](https://help.aliyun.com/zh/model-studio/api-bailian-2023-12-29-updateindex)
- [DeleteIndex - 删除知识库](../../raw/_short/api-bailian-2023-12-29-deleteindex-500502bd6df1c49c.md) · [官网](https://help.aliyun.com/zh/model-studio/api-bailian-2023-12-29-deleteindex)
- [AddChunk - 新增切片](../../raw/_short/api-bailian-2023-12-29-addchunk-1607bcddf6713fd9.md) · [官网](https://help.aliyun.com/zh/model-studio/api-bailian-2023-12-29-addchunk)
- [DeleteChunk - 删除切片](../../raw/_short/api-bailian-2023-12-29-deletechunk-d249422088735d90.md) · [官网](https://help.aliyun.com/zh/model-studio/api-bailian-2023-12-29-deletechunk)
- [UpdateChunk - 修改切片](../../raw/_short/api-bailian-2023-12-29-updatechunk-589b46fcc24261f8.md) · [官网](https://help.aliyun.com/zh/model-studio/api-bailian-2023-12-29-updatechunk)
- [GetIndexMonitor - 获取知识库监控数据](../../raw/_short/api-bailian-2023-12-29-getindexmonitor-3a609181d5c9c034.md) · [官网](https://help.aliyun.com/zh/model-studio/api-bailian-2023-12-29-getindexmonitor)
- [Prompt 模板](../../raw/_short/api-bailian-2023-12-29-dir-prompt-engineering-11ee962a5f5d5d1e.md) · [官网](https://help.aliyun.com/zh/model-studio/api-bailian-2023-12-29-dir-prompt-engineering)
- [CreatePromptTemplate - 创建Prompt模板](../../raw/_short/api-bailian-2023-12-29-createprompttemplate-1194e536beb0529a.md) · [官网](https://help.aliyun.com/zh/model-studio/api-bailian-2023-12-29-createprompttemplate)
- [GetPromptTemplate - 获取Prompt模板](../../raw/_short/api-bailian-2023-12-29-getprompttemplate-584c357dd7cb48d6.md) · [官网](https://help.aliyun.com/zh/model-studio/api-bailian-2023-12-29-getprompttemplate)
- [UpdatePromptTemplate - 更新Prompt模板](../../raw/_short/api-bailian-2023-12-29-updateprompttemplate-519fb4af5ea50522.md) · [官网](https://help.aliyun.com/zh/model-studio/api-bailian-2023-12-29-updateprompttemplate)
- [DeletePromptTemplate - 删除Prompt模板](../../raw/_short/api-bailian-2023-12-29-deleteprompttemplate-b441fa1b9c777b81.md) · [官网](https://help.aliyun.com/zh/model-studio/api-bailian-2023-12-29-deleteprompttemplate)
- [ListPromptTemplates - 获取Prompt模板列表](../../raw/_short/api-bailian-2023-12-29-listprompttemplates-ab5ba5362e93cfcd.md) · [官网](https://help.aliyun.com/zh/model-studio/api-bailian-2023-12-29-listprompttemplates)
- [其他](../../raw/_short/api-bailian-2023-12-29-dir-others-b9c3a16db11771f5.md) · [官网](https://help.aliyun.com/zh/model-studio/api-bailian-2023-12-29-dir-others)
- [GetAlipayTransferStatus - 查询支付宝打赏状态](../../raw/_short/api-bailian-2023-12-29-getalipaytransferstatus-04aa88852762fd85.md) · [官网](https://help.aliyun.com/zh/model-studio/api-bailian-2023-12-29-getalipaytransferstatus)
- [GetAlipayUrl - 获取支付宝打赏URL](../../raw/_short/api-bailian-2023-12-29-getalipayurl-e6e9715d5164f74a.md) · [官网](https://help.aliyun.com/zh/model-studio/api-bailian-2023-12-29-getalipayurl)
- [版本说明](../../raw/application-api-reference/application-component-api-reference/api-bailian-2023-12-29-changeset.md) · [官网](https://help.aliyun.com/zh/model-studio/api-bailian-2023-12-29-changeset)
- [ApplyTempStorageLease - 申请临时文件上传许可](../../raw/_short/api-bailian-2023-12-29-applytempstoragelease-5a38ce0eefc66408.md) · [官网](https://help.aliyun.com/zh/model-studio/api-bailian-2023-12-29-applytempstoragelease)
- [ListChunks - 查询索引下的分片列表](../../raw/_short/api-bailian-2023-12-29-listchunks-30a6c87b93a583c6.md) · [官网](https://help.aliyun.com/zh/model-studio/api-bailian-2023-12-29-listchunks)


