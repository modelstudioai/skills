# application component api reference

百炼应用组件 API（产品代码 `bailian/2023-12-29`）提供对数据连接（原应用数据）和知识库的程序化管理能力，涵盖类目与文件管理、连接器与表格、知识库创建/检索/切片操作及监控。接口采用 ROA 签名风格，推荐通过官方多语言 SDK 调用，避免自行实现复杂的签名逻辑。本页汇总接入方式、核心接口清单、关键参数与限流约束，便于开发者快速集成。

## 接入准备

### 服务接入点

根据 [服务接入点](../../raw/application-api-reference/application-component-api-reference/api-bailian-2023-12-29-endpoint.md)，当前支持两个地域：

| 地域 | 地域 ID | 公网接入地址 | VPC 接入地址 |
| --- | --- | --- | --- |
| 华北2（北京） | cn-beijing | bailian.cn-beijing.aliyuncs.com | bailian-vpc.cn-beijing.aliyuncs.com |
| 新加坡 | ap-southeast-1 | bailian.ap-southeast-1.aliyuncs.com | bailian-vpc.ap-southeast-1.aliyuncs.com |

### 认证与授权

- OpenAPI 使用阿里云 AccessKey 认证（ROA 签名）。建议创建 RAM 用户并按最小权限原则配置策略，不要直接使用主账号 AccessKey。详见 [API概览](../../raw/application-api-reference/application-component-api-reference/api-bailian-2023-12-29-overview.md)。
- 百炼的 RAM 代码（RamCode）为 `sfm`，授权粒度为**操作级**，资源类型均为"全部资源"（`*`），不支持资源级授权。参见 [授权信息](../../raw/application-api-reference/application-component-api-reference/api-bailian-2023-12-29-ram.md)。
- RAM 用户调用前需满足两个条件：
  1. 授予系统策略 `AliyunBailianDataFullAccess`（写操作必需）；只读类接口（如 DescribeFile、GetParseSettings、GetAvailableParserTypes、GetIndexJobStatus）也可使用 `AliyunBailianDataReadOnlyAccess`。
  2. 加入目标业务空间（Workspace）。主账号可直接调用，无需额外授权。
- 所有接口的路径均包含 `WorkspaceId`（形如 `llm-xxxx`）。当前版本未提供枚举业务空间的 API，需在控制台获取。

> **注意**：个别文档中的权限点描述与授权表不一致，例如 AddConnector 的接口说明写的是 `sfm:AddCategory`，而授权表为 `sfm:AddConnector`；ListIndexDocuments / ListIndexFileDetails 的说明写 `sfm:ListIndexFiles`，AddChunk / ListChunks 的说明写 `sfm:ChunkList`。以各接口"授权信息"表格中的 Action 为准，或直接使用 `AliyunBailianDataFullAccess` 系统策略覆盖。

## 功能模块与核心接口

完整清单见 [API目录](../../raw/application-api-reference/application-component-api-reference/api-bailian-2023-12-29-dir.md)，分为两大模块。

### 数据连接（原应用数据）

管理类目的接口：

| API | 请求语法 | 说明 |
| --- | --- | --- |
| AddCategory | `POST /{WorkspaceId}/datacenter/category/` | 新建类目，每个业务空间最多 500 个；不幂等 |
| ListCategory | `POST /{WorkspaceId}/datacenter/categories` | 分页查询类目（NextToken 机制） |
| DeleteCategory | `DELETE /{WorkspaceId}/datacenter/category/{CategoryId}/` | 永久删除类目 |

文件上传与管理：

| API | 请求语法 | 说明 |
| --- | --- | --- |
| ApplyFileUploadLease | `POST /{WorkspaceId}/datacenter/category/{CategoryId}` | 申请上传租约，用于知识库文件或智能体会话文件上传 |
| AddFile | `PUT /{WorkspaceId}/datacenter/file` | 将临时存储空间的文件导入数据连接，返回 `FileId` |
| AddFilesFromAuthorizedOss | `POST /{WorkspaceId}/datacenter/file/fromoss` | 从已授权 OSS Bucket 批量导入 |
| ListFile / DescribeFile | `GET .../datacenter/files`、`GET .../datacenter/file/{FileId}/` | 列表 / 单文件详情查询 |
| UpdateFileTag / BatchUpdateFileTag | `PUT .../datacenter/file/{FileId}`、`PUT .../datacenter/batchupdatetag` | 单个 / 批量更新文件标签 |
| DeleteFile / DeleteFiles | `DELETE .../datacenter/file/{FileId}/`、`POST .../datacenter/file/delete` | 单个 / 批量删除（单次最多 20 个） |

解析设置：

- [GetAvailableParserTypes - 获取文件支持的解析器类型](../../raw/_short/api-bailian-2023-12-29-getavailableparsertypes-09561c4e0fb505d5.md)：按文件扩展名查询可用解析器。
- GetParseSettings / ChangeParseSetting：查询与配置类目下特定文件类型的解析方式（如 `.pdf` 用大模型文档解析、`.jpg` 用 Qwen VL 解析）。

连接器与表格：AddConnector（当前仅支持 FILE 类型）、GetConnector、UpdateConnector、AddTable、UpdateTableFromAuthorizedOss。

### 知识库

典型生命周期接口：

| API | 请求语法 | 说明 |
| --- | --- | --- |
| CreateIndex | `POST /{WorkspaceId}/index/create` | 初始化知识库（非结构化 / 结构化），返回 `Data.Id` |
| SubmitIndexJob | `POST /{WorkspaceId}/index/submit_index_job` | 提交创建任务，真正完成构建 |
| SubmitIndexAddDocumentsJob | — | 向已有知识库追加已解析文件 |
| GetIndexJobStatus | `GET /{WorkspaceId}/index/job/status` | 轮询创建 / 追加任务状态 |
| Retrieve | `POST /{WorkspaceId}/index/retrieve` | 检索知识库 |
| ListIndices / ListIndexDocuments / ListIndexFileDetails | — | 查询知识库列表、文件列表与详情 |
| UpdateIndex / DeleteIndex | `POST .../index/update`、`POST .../index/delete` | 更新配置 / 删除知识库 |
| DeleteIndexDocument | `POST .../index/delete_index_document` | 删除知识库内文件（不影响数据集） |
| AddChunk / UpdateChunk / DeleteChunk / ListChunks | `POST .../chunk/create` 等 | 切片级增删改查 |
| GetIndexMonitor | `GET /{WorkspaceId}/rag/index/monitor` | 存储用量与检索 QPS 监控 |

## 典型使用流程

### 上传文件并构建知识库

1. `AddCategory` 创建类目 → `ApplyFileUploadLease` 获取上传租约 → 按租约上传文件到临时存储 → `AddFile` 导入，获得 `FileId`。OSS 场景可改用 `AddFilesFromAuthorizedOss` 一步导入。
2. `CreateIndex` 初始化知识库，拿到 `IndexId`。
3. **必须**调用 `SubmitIndexJob` 完成创建，否则得到的是空知识库。详见 [CreateIndex - 创建知识库](../../raw/_short/api-bailian-2023-12-29-createindex-8bc613c75f8af371.md)。
4. 通过 `GetIndexJobStatus` 轮询任务状态（建议间隔 ≥ 5 秒），高峰期任务可能耗时数小时，完成前勿重复提交。
5. 构建完成后，可在应用中关联知识库（或应用调用时通过 `rag_options` 传入 IndexId），也可直接调用 `Retrieve` 检索。

追加文件走 `AddFile` → `SubmitIndexAddDocumentsJob` → `GetIndexJobStatus`，参见 [SubmitIndexAddDocumentsJob - 提交知识库文件追加任务](../../raw/_short/api-bailian-2023-12-29-submitindexadddocumentsjo-ec4f5cf285e2c447.md)。

> **注意**：GetIndexJobStatus 的限流口径在不同文档中不一致——[GetIndexJobStatus - 查询知识库创建或追加任务状态](../../raw/_short/api-bailian-2023-12-29-getindexjobstatus-1e88b6ccfffe0fe4.md) 建议调用间隔 5 秒以上，而 SubmitIndexAddDocumentsJob 文档要求频率不高于 20 次/分钟。建议按更严格的 20 次/分钟实现轮询。

### 关键参数约定

- **分页**：数据连接类列表接口（ListCategory、ListFile）使用 `MaxResults` + `NextToken` 游标分页，`NextToken` 为空表示已取完；知识库 ListIndices 则使用 `PageNumber` / `PageSize` 页码分页。两套机制不要混用。
- **ID 传递链**：`CategoryId`（AddCategory 返回）→ `FileId`（AddFile 返回）→ `IndexId`（CreateIndex 返回的 `Data.Id`）。切片接口（AddChunk / UpdateChunk / DeleteChunk）中知识库 ID 的参数名为 `PipelineId`，取值即 IndexId。
- **标签限制**（BatchUpdateFileTag）：单文件最多 100 个标签，标签字符总长 ≤ 700，单个标签 ≤ 32 字符，支持中英文数字、`_`、`-`，不能含空格。
- **批量上限**：DeleteFiles 单次最多 20 个文件；DeleteChunk 单次最多 10 个切片。
- **监控查询**（GetIndexMonitor）：时间范围最大 30 天，返回窗口粒度随查询范围动态调整。

## 限流与幂等性

各接口独立限流，超限返回限流错误，需退避重试：

| 频率上限 | 代表接口 |
| --- | --- |
| 5 次/秒 | AddCategory、ListCategory、DeleteCategory、ListFile、UpdateFileTag、AddConnector、GetConnector、UpdateConnector、AddFilesFromAuthorizedOss、UpdateTableFromAuthorizedOss |
| 10 次/秒 | ApplyFileUploadLease、AddFile、DescribeFile、DeleteFile、DeleteFiles、ChangeParseSetting、AddTable、CreateIndex、SubmitIndexJob、SubmitIndexAddDocumentsJob、DeleteIndex、DeleteIndexDocument、切片类接口等 |
| 15 次/秒 | ListIndexDocuments |
| 20 次/分钟 | GetIndexJobStatus（轮询场景，见上文注意事项） |

幂等性：**查询与删除类接口大多幂等**（ListCategory、DescribeFile、DeleteFile、DeleteIndex、UpdateChunk、DeleteChunk 等）；**创建与提交类接口不幂等**（AddCategory、AddFile、ApplyFileUploadLease、CreateIndex、SubmitIndexJob、SubmitIndexAddDocumentsJob、AddConnector 等）。对不幂等的创建接口，建议实现"先查询、后创建"逻辑避免重复资源。

## 限制和注意事项

- **数据表操作受限**：AddCategory / ListCategory / DeleteFile / DeleteFiles 均不支持数据表的新增、查询与删除，需在控制台的数据集页面操作。表格数据可通过 AddTable / UpdateTableFromAuthorizedOss 管理。
- **数据集与知识库相互独立**：DeleteFile / DeleteFiles 只删数据集中的文件，不影响已构建的知识库；反之 DeleteIndexDocument / DeleteIndex 也不会删除数据集中的源文件。删除知识库内文件须用 DeleteIndexDocument。
- **删除状态前置条件**：DeleteFile / DeleteFiles 仅能删除 `PARSE_FAILED` 或 `PARSE_SUCCESS` 状态的文件；DeleteIndexDocument 仅能删除 `INSERT_ERROR` 或 `FINISH` 状态的文件。删除均为硬删除、不可恢复。
- **知识库类型差异**：SubmitIndexAddDocumentsJob 和 DeleteIndexDocument 不支持数据查询 / 图片问答类知识库；UpdateChunk 仅支持文档搜索类；AddChunk 支持 document / table / image 三类（table / image 仅当数据源为表格连接器 excel 时生效），不支持音视频（multimedia）类。
- **删除知识库前需解除应用关联**，该操作目前只能在控制台完成。
- **OSS 导入要求**：Bucket 须与百炼同主账号并完成授权；不支持归档 / 冷归档 / 深度冷归档存储类型；开启 Referer 防盗链的 Bucket 需将 `*.console.aliyun.com` 加入白名单。
- **Retrieve 的两条调用路径**：本页 OpenAPI（AccessKey + ROA 签名）与 Spring AI Alibaba 使用的 DashScope Pipeline Retrieve（API Key）是不同接口，请求语法不通用，参见 [Retrieve - 检索知识库](../../raw/_short/api-bailian-2023-12-29-retrieve-c8e6b8d718a30a84.md)。Retrieve 涉及复杂检索匹配，响应可能较慢，请合理设置超时与重试。
- 调试可在 OpenAPI Explorer 中直接运行接口并自动生成 SDK 示例代码；自签名对接复杂度高（约 5 个工作日），优先使用 SDK。

## 来源文档

- [应用组件](../../raw/application-api-reference/application-component-api-reference.md) · [官网](https://help.aliyun.com/zh/model-studio/application-component-api-reference)
- [API概览](../../raw/application-api-reference/application-component-api-reference/api-bailian-2023-12-29-overview.md) · [官网](https://help.aliyun.com/zh/model-studio/api-bailian-2023-12-29-overview)
- [服务接入点](../../raw/application-api-reference/application-component-api-reference/api-bailian-2023-12-29-endpoint.md) · [官网](https://help.aliyun.com/zh/model-studio/api-bailian-2023-12-29-endpoint)
- [授权信息](../../raw/application-api-reference/application-component-api-reference/api-bailian-2023-12-29-ram.md) · [官网](https://help.aliyun.com/zh/model-studio/api-bailian-2023-12-29-ram)
- [API目录](../../raw/application-api-reference/application-component-api-reference/api-bailian-2023-12-29-dir.md) · [官网](https://help.aliyun.com/zh/model-studio/api-bailian-2023-12-29-dir)
- [AddCategory](../../raw/_short/api-bailian-2023-12-29-addcategory-e2fe0e0435ed504e.md) · [官网](https://help.aliyun.com/zh/model-studio/api-bailian-2023-12-29-addcategory)
- [数据连接（原应用数据）](../../raw/_short/api-bailian-2023-12-29-dir-data-connection-origi-a1f7f2601bd6f7cf.md) · [官网](https://help.aliyun.com/zh/model-studio/api-bailian-2023-12-29-dir-data-connection-original-application-data)
- [ListCategory](../../raw/_short/api-bailian-2023-12-29-listcategory-2521532ef3e828b3.md) · [官网](https://help.aliyun.com/zh/model-studio/api-bailian-2023-12-29-listcategory)
- [DeleteCategory - 删除类目](../../raw/_short/api-bailian-2023-12-29-deletecategory-9838436bd2db3113.md) · [官网](https://help.aliyun.com/zh/model-studio/api-bailian-2023-12-29-deletecategory)
- [ApplyFileUploadLease](../../raw/_short/api-bailian-2023-12-29-applyfileuploadlease-39e8ca15e0e9561a.md) · [官网](https://help.aliyun.com/zh/model-studio/api-bailian-2023-12-29-applyfileuploadlease)
- [AddFile](../../raw/_short/api-bailian-2023-12-29-addfile-8c254b3500bc50bc.md) · [官网](https://help.aliyun.com/zh/model-studio/api-bailian-2023-12-29-addfile)
- [AddFilesFromAuthorizedOss](../../raw/_short/api-bailian-2023-12-29-addfilesfromauthorizedoss-879556d685a301b3.md) · [官网](https://help.aliyun.com/zh/model-studio/api-bailian-2023-12-29-addfilesfromauthorizedoss)
- [DescribeFile](../../raw/_short/api-bailian-2023-12-29-describefile-020886c28a208bf2.md) · [官网](https://help.aliyun.com/zh/model-studio/api-bailian-2023-12-29-describefile)
- [UpdateFileTag](../../raw/_short/api-bailian-2023-12-29-updatefiletag-f84d2af6a45d6553.md) · [官网](https://help.aliyun.com/zh/model-studio/api-bailian-2023-12-29-updatefiletag)
- [ListFile](../../raw/_short/api-bailian-2023-12-29-listfile-360209e3a2479f14.md) · [官网](https://help.aliyun.com/zh/model-studio/api-bailian-2023-12-29-listfile)
- [BatchUpdateFileTag](../../raw/_short/api-bailian-2023-12-29-batchupdatefiletag-34a8f009de66cb8b.md) · [官网](https://help.aliyun.com/zh/model-studio/api-bailian-2023-12-29-batchupdatefiletag)
- [DeleteFiles](../../raw/_short/api-bailian-2023-12-29-deletefiles-96ef0815114e4e37.md) · [官网](https://help.aliyun.com/zh/model-studio/api-bailian-2023-12-29-deletefiles)
- [DeleteFile](../../raw/_short/api-bailian-2023-12-29-deletefile-7e0409a458195fe2.md) · [官网](https://help.aliyun.com/zh/model-studio/api-bailian-2023-12-29-deletefile)
- [GetParseSettings - 获取类目解析设置](../../raw/_short/api-bailian-2023-12-29-getparsesettings-522514560c54f49f.md) · [官网](https://help.aliyun.com/zh/model-studio/api-bailian-2023-12-29-getparsesettings)
- [ChangeParseSetting](../../raw/_short/api-bailian-2023-12-29-changeparsesetting-59a7c69675f499ad.md) · [官网](https://help.aliyun.com/zh/model-studio/api-bailian-2023-12-29-changeparsesetting)
- [GetAvailableParserTypes - 获取文件支持的解析器类型](../../raw/_short/api-bailian-2023-12-29-getavailableparsertypes-09561c4e0fb505d5.md) · [官网](https://help.aliyun.com/zh/model-studio/api-bailian-2023-12-29-getavailableparsertypes)
- [AddTable](../../raw/_short/api-bailian-2023-12-29-addtable-6726351659db288d.md) · [官网](https://help.aliyun.com/zh/model-studio/api-bailian-2023-12-29-addtable)
- [AddConnector](../../raw/_short/api-bailian-2023-12-29-addconnector-7a3c9650409710fe.md) · [官网](https://help.aliyun.com/zh/model-studio/api-bailian-2023-12-29-addconnector)
- [UpdateTableFromAuthorizedOss](../../raw/_short/api-bailian-2023-12-29-updatetablefromauthorized-d7436828bcf51602.md) · [官网](https://help.aliyun.com/zh/model-studio/api-bailian-2023-12-29-updatetablefromauthorizedoss)
- [GetConnector](../../raw/_short/api-bailian-2023-12-29-getconnector-cb2e485a0efd52f7.md) · [官网](https://help.aliyun.com/zh/model-studio/api-bailian-2023-12-29-getconnector)
- [知识库](../../raw/_short/api-bailian-2023-12-29-dir-knowledge-base-f6f202ad9694348f.md) · [官网](https://help.aliyun.com/zh/model-studio/api-bailian-2023-12-29-dir-knowledge-base)
- [UpdateConnector](../../raw/_short/api-bailian-2023-12-29-updateconnector-6a24905a7d201597.md) · [官网](https://help.aliyun.com/zh/model-studio/api-bailian-2023-12-29-updateconnector)
- [GetIndexJobStatus - 查询知识库创建或追加任务状态](../../raw/_short/api-bailian-2023-12-29-getindexjobstatus-1e88b6ccfffe0fe4.md) · [官网](https://help.aliyun.com/zh/model-studio/api-bailian-2023-12-29-getindexjobstatus)
- [CreateIndex - 创建知识库](../../raw/_short/api-bailian-2023-12-29-createindex-8bc613c75f8af371.md) · [官网](https://help.aliyun.com/zh/model-studio/api-bailian-2023-12-29-createindex)
- [SubmitIndexJob - 提交知识库创建任务](../../raw/_short/api-bailian-2023-12-29-submitindexjob-63b38294171880d4.md) · [官网](https://help.aliyun.com/zh/model-studio/api-bailian-2023-12-29-submitindexjob)
- [SubmitIndexAddDocumentsJob - 提交知识库文件追加任务](../../raw/_short/api-bailian-2023-12-29-submitindexadddocumentsjo-ec4f5cf285e2c447.md) · [官网](https://help.aliyun.com/zh/model-studio/api-bailian-2023-12-29-submitindexadddocumentsjob)
- [ListIndexDocuments - 查询知识库文件列表](../../raw/_short/api-bailian-2023-12-29-listindexdocuments-9f0db0388c421903.md) · [官网](https://help.aliyun.com/zh/model-studio/api-bailian-2023-12-29-listindexdocuments)
- [Retrieve - 检索知识库](../../raw/_short/api-bailian-2023-12-29-retrieve-c8e6b8d718a30a84.md) · [官网](https://help.aliyun.com/zh/model-studio/api-bailian-2023-12-29-retrieve)
- [ListIndexFileDetails - 查询知识库文件详情](../../raw/_short/api-bailian-2023-12-29-listindexfiledetails-0e2036d0ef0d8fe8.md) · [官网](https://help.aliyun.com/zh/model-studio/api-bailian-2023-12-29-listindexfiledetails)
- [UpdateIndex - 更新知识库](../../raw/_short/api-bailian-2023-12-29-updateindex-551997e1d335e340.md) · [官网](https://help.aliyun.com/zh/model-studio/api-bailian-2023-12-29-updateindex)
- [DeleteIndexDocument - 删除知识库下的文件](../../raw/_short/api-bailian-2023-12-29-deleteindexdocument-0792a83f5a741348.md) · [官网](https://help.aliyun.com/zh/model-studio/api-bailian-2023-12-29-deleteindexdocument)
- [DeleteIndex - 删除知识库](../../raw/_short/api-bailian-2023-12-29-deleteindex-500502bd6df1c49c.md) · [官网](https://help.aliyun.com/zh/model-studio/api-bailian-2023-12-29-deleteindex)
- [ListIndices - 查询知识库列表](../../raw/_short/api-bailian-2023-12-29-listindices-c555173be752eaaf.md) · [官网](https://help.aliyun.com/zh/model-studio/api-bailian-2023-12-29-listindices)
- [ListChunks - 查询索引下的分片列表](../../raw/_short/api-bailian-2023-12-29-listchunks-30a6c87b93a583c6.md) · [官网](https://help.aliyun.com/zh/model-studio/api-bailian-2023-12-29-listchunks)
- [UpdateChunk - 修改切片](../../raw/_short/api-bailian-2023-12-29-updatechunk-589b46fcc24261f8.md) · [官网](https://help.aliyun.com/zh/model-studio/api-bailian-2023-12-29-updatechunk)
- [DeleteChunk - 删除切片](../../raw/_short/api-bailian-2023-12-29-deletechunk-d249422088735d90.md) · [官网](https://help.aliyun.com/zh/model-studio/api-bailian-2023-12-29-deletechunk)
- [AddChunk - 新增切片](../../raw/_short/api-bailian-2023-12-29-addchunk-1607bcddf6713fd9.md) · [官网](https://help.aliyun.com/zh/model-studio/api-bailian-2023-12-29-addchunk)
- [GetIndexMonitor - 获取知识库监控数据](../../raw/_short/api-bailian-2023-12-29-getindexmonitor-3a609181d5c9c034.md) · [官网](https://help.aliyun.com/zh/model-studio/api-bailian-2023-12-29-getindexmonitor)
- [版本说明](../../raw/application-api-reference/application-component-api-reference/api-bailian-2023-12-29-changeset.md) · [官网](https://help.aliyun.com/zh/model-studio/api-bailian-2023-12-29-changeset)



