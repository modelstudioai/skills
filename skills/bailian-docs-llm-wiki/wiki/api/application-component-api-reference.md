# application component api reference

百炼应用组件 API（产品代码 `bailian/2023-12-29`）提供数据连接与知识库两大模块的 OpenAPI，用于通过程序化管理文件、类目、连接器、知识库及其切片。该 API 采用 ROA 签名风格，推荐使用官方多语言 SDK 调用，所有接口均以业务空间（WorkspaceId）为资源隔离边界。

## 服务接入点

| 地域 | 地域 ID | 公网地址 | VPC 地址 |
|------|---------|----------|----------|
| 华北2（北京） | cn-beijing | bailian.cn-beijing.aliyuncs.com | bailian-vpc.cn-beijing.aliyuncs.com |
| 新加坡 | ap-southeast-1 | bailian.ap-southeast-1.aliyuncs.com | bailian-vpc.ap-southeast-1.aliyuncs.com |

详见 [服务接入点](../../raw/application-api-reference/application-component-api-reference/api-bailian-2023-12-29-endpoint.md)。

## 认证与授权

- **AccessKey**：调用前需准备阿里云 AccessKey。建议使用 RAM 用户并遵循最小权限原则，避免直接使用主账号 AK。
- **RAM 策略**：百炼 RamCode 为 `sfm`，授权粒度为操作级。写操作通常需要 `AliyunBailianDataFullAccess` 策略；部分只读接口（如 DescribeFile、GetParseSettings、GetIndexJobStatus）也接受 `AliyunBailianDataReadOnlyAccess`。
- **业务空间**：RAM 用户必须加入目标业务空间后才能调用接口。主账号可直接调用。

权限策略结构及完整 Action 列表参见 [授权信息](../../raw/application-api-reference/application-component-api-reference/api-bailian-2023-12-29-ram.md)。

## API 目录总览

API 分为两个模块，完整目录见 [API目录](../../raw/application-api-reference/application-component-api-reference/api-bailian-2023-12-29-dir.md)：

### 数据连接（原应用数据）

管理文件、类目、连接器和解析设置。核心接口包括：

| 功能分类 | 接口 | HTTP 方法 & 路径 | 限流 |
|----------|------|------------------|------|
| 类目管理 | AddCategory | `POST /{WorkspaceId}/datacenter/category/` | 5 次/秒 |
| | ListCategory | `POST /{WorkspaceId}/datacenter/categories` | 5 次/秒 |
| | DeleteCategory | `DELETE /{WorkspaceId}/datacenter/category/{CategoryId}/` | 5 次/秒 |
| 文件上传 | ApplyFileUploadLease | `POST /{WorkspaceId}/datacenter/category/{CategoryId}` | 10 次/秒 |
| | AddFile | `PUT /{WorkspaceId}/datacenter/file` | 10 次/秒 |
| | AddFilesFromAuthorizedOss | `POST /{WorkspaceId}/datacenter/file/fromoss` | 5 次/秒 |
| 文件查询 | ListFile | `GET /{WorkspaceId}/datacenter/files` | 5 次/秒 |
| | DescribeFile | `GET /{WorkspaceId}/datacenter/file/{FileId}/` | 10 次/秒 |
| 文件标签 | UpdateFileTag | `PUT /{WorkspaceId}/datacenter/file/{FileId}` | 5 次/秒 |
| | BatchUpdateFileTag | `PUT /{WorkspaceId}/datacenter/batchupdatetag` | — |
| 文件删除 | DeleteFile | `DELETE /{WorkspaceId}/datacenter/file/{FileId}/` | 10 次/秒 |
| | DeleteFiles | `POST /{WorkspaceId}/datacenter/file/delete` | 10 次/秒 |
| 解析设置 | GetParseSettings | `GET /{WorkspaceId}/datacenter/parser/settings` | 10 次/秒 |
| | GetAvailableParserTypes | `GET /{WorkspaceId}/datacenter/parser/parsertype` | 10 次/秒 |
| | ChangeParseSetting | `PUT /{WorkspaceId}/datacenter/parser/settings` | 10 次/秒 |
| 连接器 | AddConnector | `POST /{WorkspaceId}/datacenter/connector` | 5 次/秒 |
| | GetConnector | `GET /{WorkspaceId}/datacenter/connector` | 5 次/秒 |
| | UpdateConnector | `PUT /{WorkspaceId}/datacenter/connector/{ConnectorId}` | 5 次/秒 |
| 表格 | AddTable | `POST /{WorkspaceId}/datacenter/table` | 10 次/秒 |
| | UpdateTableFromAuthorizedOss | `PUT /{WorkspaceId}/datacenter/table/fromoss/{TableId}` | 5 次/秒 |

### 知识库

管理知识库生命周期、文件导入、检索和切片操作：

| 功能分类 | 接口 | HTTP 方法 & 路径 | 限流 |
|----------|------|------------------|------|
| 生命周期 | CreateIndex | `POST /{WorkspaceId}/index/create` | 10 次/秒 |
| | SubmitIndexJob | `POST /{WorkspaceId}/index/submit_index_job` | 10 次/秒 |
| | GetIndexJobStatus | `GET /{WorkspaceId}/index/job/status` | 建议间隔 ≥5s |
| | UpdateIndex | `POST /{WorkspaceId}/index/update` | — |
| | DeleteIndex | `POST /{WorkspaceId}/index/delete` | 10 次/秒 |
| | ListIndices | `GET /{WorkspaceId}/index/list_indices` | 10 次/秒 |
| 文件管理 | SubmitIndexAddDocumentsJob | `POST /{WorkspaceId}/index/add_documents_to_index` | 10 次/秒 |
| | ListIndexDocuments | `GET /{WorkspaceId}/index/list_index_documents` | 15 次/秒 |
| | ListIndexFileDetails | `POST /{WorkspaceId}/index/list_index_file_detail` | — |
| | DeleteIndexDocument | `POST /{WorkspaceId}/index/delete_index_document` | 10 次/秒 |
| 检索 | Retrieve | `POST /{WorkspaceId}/index/retrieve` | — |
| 切片操作 | ListChunks | `POST /{WorkspaceId}/index/list_chunks` | 10 次/秒 |
| | AddChunk | `POST /{WorkspaceId}/chunk/create` | 10 次/秒 |
| | UpdateChunk | `POST /{WorkspaceId}/chunk/update` | 10 次/秒 |
| | DeleteChunk | `POST /{WorkspaceId}/chunk/delete` | 10 次/秒 |
| 监控 | GetIndexMonitor | `GET /{WorkspaceId}/rag/index/monitor` | — |

## 关键参数说明

### 公共路径参数

- **WorkspaceId**（string，必填）：业务空间 ID，格式如 `llm-3z7uw7fwz0vxxxx`，在百炼控制台获取。当前版本无枚举业务空间的 API。

### 分页机制

ListCategory、ListFile 等列表接口使用 Token 分页：
- 首次请求设置 `MaxResults` 限制返回条目数。
- 响应中的 `NextToken` 作为下一页凭证；为空表示已返回全部结果。

ListIndices 使用传统页码分页（`PageNumber` + `PageSize`）。

### 文件上传流程

1. 调用 **ApplyFileUploadLease** 获取上传租约（含预签名 URL）。
2. 使用租约中的 URL 上传文件至临时存储。
3. 调用 **AddFile** 将文件从临时存储导入数据连接。

也可通过 **AddFilesFromAuthorizedOss** 直接从已授权 OSS Bucket 导入（需同主账号、完成授权配置，不支持归档类存储）。

### 知识库创建流程

1. 调用 [CreateIndex - 创建知识库](../../raw/_short/api-bailian-2023-12-29-createindex-8bc613c75f8af371.md) 初始化知识库，获得 `IndexId`。
2. 调用 **SubmitIndexJob** 提交创建任务（否则得到空知识库）。
3. 轮询 **GetIndexJobStatus** 等待任务完成（高峰期可能耗时数小时）。
4. 后续可通过 **SubmitIndexAddDocumentsJob** 追加文件，或直接调用 **Retrieve** 检索。

### 知识库类型

CreateIndex 支持创建以下类型：
- **document**：文档搜索类（非结构化）
- **table**：数据查询类（结构化）
- **image**：图片问答类
- **multimedia**：音视频搜索类

> **注意**：SubmitIndexAddDocumentsJob 不支持数据查询/图片问答类知识库的追加；DeleteIndexDocument 同样不支持这两类。UpdateChunk 仅支持文档搜索类知识库。AddChunk 对 table/image 类型仅在数据源为表格连接器（excel）时生效，且不支持 multimedia 类型。

## 幂等性

| 幂等（可安全重试） | 非幂等（重复调用可能产生副作用） |
|---|---|
| ListCategory, DeleteCategory, ListFile, DescribeFile, DeleteFile, DeleteFiles, GetParseSettings, GetAvailableParserTypes, GetConnector, GetIndexJobStatus, ListIndexDocuments, ListIndexFileDetails, UpdateIndex, DeleteIndexDocument, DeleteIndex, ListIndices, ListChunks, AddChunk, UpdateChunk, DeleteChunk, Retrieve, GetIndexMonitor | AddCategory, ApplyFileUploadLease, AddFile, AddFilesFromAuthorizedOss, AddTable, ChangeParseSetting, AddConnector, UpdateConnector, UpdateTableFromAuthorizedOss, CreateIndex, SubmitIndexJob, SubmitIndexAddDocumentsJob |

对于非幂等的 CreateIndex，建议采用"先查询、后创建"逻辑避免重复。

## 限制与注意事项

1. **类目上限**：每个业务空间最多 500 个类目。
2. **批量删除上限**：DeleteFiles 单次最多 20 个文件；DeleteChunk 单次最多 10 个切片。
3. **文件标签限制**：单文件最多 100 个标签，标签字符总长度 ≤700，单标签 ≤32 字符，不含空格。
4. **文件删除前置条件**：DeleteFile/DeleteFiles 仅能删除状态为 `PARSE_FAILED` 或 `PARSE_SUCCESS` 的文件。
5. **数据连接 vs 知识库**：DeleteFile 删除的是数据集中的文件，不影响已构建的知识库；如需删除知识库中的文件应调用 DeleteIndexDocument。反之亦然。
6. **知识库删除前置条件**：若知识库正被应用关联，需先在控制台解除关联才能删除。
7. **OSS 导入要求**：Bucket 须与百炼同主账号、已完成授权；不支持归档/冷归档/深度冷归档存储类型；开启 Referer 防盗链时需将 `*.console.aliyun.com` 加入白名单。
8. **数据表操作**：AddCategory/ListCategory/DeleteFile 等接口不支持数据表的新增/查询/删除，需通过控制台操作。
9. **监控查询范围**：GetIndexMonitor 的 `EndTimestamp - StartTimestamp` 最大 30 天。
10. **异步任务**：SubmitIndexJob 和 SubmitIndexAddDocumentsJob 为异步操作，任务完成前勿重复发起；通过 GetIndexJobStatus 轮询状态（建议间隔 ≥5 秒，频率 ≤20 次/分钟）。

> **注意**：AddConnector 接口说明中提及所需权限点为 `sfm:AddCategory`，但授权信息表中实际 Action 为 `sfm:AddConnector`，以授权信息表为准。类似地，AddChunk 接口说明中提及 `sfm:ChunkList` 权限点，但该接口实际为写入操作，请确保授予 `AliyunBailianDataFullAccess` 策略。

## SDK 与调试

- **SDK 下载**：[多语言 SDK](https://api.aliyun.com/api-tools/sdk/bailian?version=2023-12-29)，封装了 ROA 签名逻辑，推荐优先使用。
- **在线调试**：所有接口均可在 [OpenAPI Explorer](https://api.aliyun.com/api/bailian/2023-12-29/) 中直接运行并自动生成代码示例。
- **自签名**：如 SDK 不满足需求，可自行实现 ROA 签名，但复杂度较高（约 5 个工作日），建议联系技术支持（钉钉群 147535001692）。

## 来源文档

- [应用组件](../../raw/application-api-reference/application-component-api-reference.md) · [官网](https://help.aliyun.com/zh/model-studio/application-component-api-reference)
- [服务接入点](../../raw/application-api-reference/application-component-api-reference/api-bailian-2023-12-29-endpoint.md) · [官网](https://help.aliyun.com/zh/model-studio/api-bailian-2023-12-29-endpoint)
- [API概览](../../raw/application-api-reference/application-component-api-reference/api-bailian-2023-12-29-overview.md) · [官网](https://help.aliyun.com/zh/model-studio/api-bailian-2023-12-29-overview)
- [授权信息](../../raw/application-api-reference/application-component-api-reference/api-bailian-2023-12-29-ram.md) · [官网](https://help.aliyun.com/zh/model-studio/api-bailian-2023-12-29-ram)
- [API目录](../../raw/application-api-reference/application-component-api-reference/api-bailian-2023-12-29-dir.md) · [官网](https://help.aliyun.com/zh/model-studio/api-bailian-2023-12-29-dir)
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
- [BatchUpdateFileTag](../../raw/_short/api-bailian-2023-12-29-batchupdatefiletag-34a8f009de66cb8b.md) · [官网](https://help.aliyun.com/zh/model-studio/api-bailian-2023-12-29-batchupdatefiletag)
- [DeleteFile](../../raw/_short/api-bailian-2023-12-29-deletefile-7e0409a458195fe2.md) · [官网](https://help.aliyun.com/zh/model-studio/api-bailian-2023-12-29-deletefile)
- [DeleteFiles](../../raw/_short/api-bailian-2023-12-29-deletefiles-96ef0815114e4e37.md) · [官网](https://help.aliyun.com/zh/model-studio/api-bailian-2023-12-29-deletefiles)
- [GetParseSettings - 获取类目解析设置](../../raw/_short/api-bailian-2023-12-29-getparsesettings-522514560c54f49f.md) · [官网](https://help.aliyun.com/zh/model-studio/api-bailian-2023-12-29-getparsesettings)
- [GetAvailableParserTypes - 获取文件支持的解析器类型](../../raw/_short/api-bailian-2023-12-29-getavailableparsertypes-09561c4e0fb505d5.md) · [官网](https://help.aliyun.com/zh/model-studio/api-bailian-2023-12-29-getavailableparsertypes)
- [AddTable](../../raw/_short/api-bailian-2023-12-29-addtable-6726351659db288d.md) · [官网](https://help.aliyun.com/zh/model-studio/api-bailian-2023-12-29-addtable)
- [ChangeParseSetting](../../raw/_short/api-bailian-2023-12-29-changeparsesetting-59a7c69675f499ad.md) · [官网](https://help.aliyun.com/zh/model-studio/api-bailian-2023-12-29-changeparsesetting)
- [GetConnector](../../raw/_short/api-bailian-2023-12-29-getconnector-cb2e485a0efd52f7.md) · [官网](https://help.aliyun.com/zh/model-studio/api-bailian-2023-12-29-getconnector)
- [UpdateTableFromAuthorizedOss](../../raw/_short/api-bailian-2023-12-29-updatetablefromauthorized-d7436828bcf51602.md) · [官网](https://help.aliyun.com/zh/model-studio/api-bailian-2023-12-29-updatetablefromauthorizedoss)
- [AddConnector](../../raw/_short/api-bailian-2023-12-29-addconnector-7a3c9650409710fe.md) · [官网](https://help.aliyun.com/zh/model-studio/api-bailian-2023-12-29-addconnector)
- [CreateIndex - 创建知识库](../../raw/_short/api-bailian-2023-12-29-createindex-8bc613c75f8af371.md) · [官网](https://help.aliyun.com/zh/model-studio/api-bailian-2023-12-29-createindex)
- [知识库](../../raw/_short/api-bailian-2023-12-29-dir-knowledge-base-f6f202ad9694348f.md) · [官网](https://help.aliyun.com/zh/model-studio/api-bailian-2023-12-29-dir-knowledge-base)
- [UpdateConnector](../../raw/_short/api-bailian-2023-12-29-updateconnector-6a24905a7d201597.md) · [官网](https://help.aliyun.com/zh/model-studio/api-bailian-2023-12-29-updateconnector)
- [GetIndexJobStatus - 查询知识库创建或追加任务状态](../../raw/_short/api-bailian-2023-12-29-getindexjobstatus-1e88b6ccfffe0fe4.md) · [官网](https://help.aliyun.com/zh/model-studio/api-bailian-2023-12-29-getindexjobstatus)
- [SubmitIndexJob - 提交知识库创建任务](../../raw/_short/api-bailian-2023-12-29-submitindexjob-63b38294171880d4.md) · [官网](https://help.aliyun.com/zh/model-studio/api-bailian-2023-12-29-submitindexjob)
- [SubmitIndexAddDocumentsJob - 提交知识库文件追加任务](../../raw/_short/api-bailian-2023-12-29-submitindexadddocumentsjo-ec4f5cf285e2c447.md) · [官网](https://help.aliyun.com/zh/model-studio/api-bailian-2023-12-29-submitindexadddocumentsjob)
- [Retrieve - 检索知识库](../../raw/_short/api-bailian-2023-12-29-retrieve-c8e6b8d718a30a84.md) · [官网](https://help.aliyun.com/zh/model-studio/api-bailian-2023-12-29-retrieve)
- [ListIndexFileDetails - 查询知识库文件详情](../../raw/_short/api-bailian-2023-12-29-listindexfiledetails-0e2036d0ef0d8fe8.md) · [官网](https://help.aliyun.com/zh/model-studio/api-bailian-2023-12-29-listindexfiledetails)
- [ListIndexDocuments - 查询知识库文件列表](../../raw/_short/api-bailian-2023-12-29-listindexdocuments-9f0db0388c421903.md) · [官网](https://help.aliyun.com/zh/model-studio/api-bailian-2023-12-29-listindexdocuments)
- [UpdateIndex - 更新知识库](../../raw/_short/api-bailian-2023-12-29-updateindex-551997e1d335e340.md) · [官网](https://help.aliyun.com/zh/model-studio/api-bailian-2023-12-29-updateindex)
- [DeleteIndexDocument - 删除知识库下的文件](../../raw/_short/api-bailian-2023-12-29-deleteindexdocument-0792a83f5a741348.md) · [官网](https://help.aliyun.com/zh/model-studio/api-bailian-2023-12-29-deleteindexdocument)
- [DeleteIndex - 删除知识库](../../raw/_short/api-bailian-2023-12-29-deleteindex-500502bd6df1c49c.md) · [官网](https://help.aliyun.com/zh/model-studio/api-bailian-2023-12-29-deleteindex)
- [ListIndices - 查询知识库列表](../../raw/_short/api-bailian-2023-12-29-listindices-c555173be752eaaf.md) · [官网](https://help.aliyun.com/zh/model-studio/api-bailian-2023-12-29-listindices)
- [ListChunks - 查询索引下的分片列表](../../raw/_short/api-bailian-2023-12-29-listchunks-30a6c87b93a583c6.md) · [官网](https://help.aliyun.com/zh/model-studio/api-bailian-2023-12-29-listchunks)
- [UpdateChunk - 修改切片](../../raw/_short/api-bailian-2023-12-29-updatechunk-589b46fcc24261f8.md) · [官网](https://help.aliyun.com/zh/model-studio/api-bailian-2023-12-29-updatechunk)
- [AddChunk - 新增切片](../../raw/_short/api-bailian-2023-12-29-addchunk-1607bcddf6713fd9.md) · [官网](https://help.aliyun.com/zh/model-studio/api-bailian-2023-12-29-addchunk)
- [DeleteChunk - 删除切片](../../raw/_short/api-bailian-2023-12-29-deletechunk-d249422088735d90.md) · [官网](https://help.aliyun.com/zh/model-studio/api-bailian-2023-12-29-deletechunk)
- [GetIndexMonitor - 获取知识库监控数据](../../raw/_short/api-bailian-2023-12-29-getindexmonitor-3a609181d5c9c034.md) · [官网](https://help.aliyun.com/zh/model-studio/api-bailian-2023-12-29-getindexmonitor)
- [版本说明](../../raw/application-api-reference/application-component-api-reference/api-bailian-2023-12-29-changeset.md) · [官网](https://help.aliyun.com/zh/model-studio/api-bailian-2023-12-29-changeset)


