# application component api reference

百炼应用组件 API（产品代码 `bailian/2023-12-29`）提供数据连接与知识库两大模块的 OpenAPI，用于以编程方式管理类目、文件、连接器、解析设置，以及创建/检索/维护知识库和文本切片。接口采用 ROA 签名风格，推荐通过官方多语言 SDK 调用；所有操作均以业务空间（WorkspaceId）为作用域，并受 RAM 权限策略约束。

## 接入准备

### 服务接入点

| 地域 | 地域 ID | 公网接入地址 | VPC 接入地址 |
| --- | --- | --- | --- |
| 华北2（北京） | cn-beijing | bailian.cn-beijing.aliyuncs.com | bailian-vpc.cn-beijing.aliyuncs.com |
| 新加坡 | ap-southeast-1 | bailian.ap-southeast-1.aliyuncs.com | bailian-vpc.ap-southeast-1.aliyuncs.com |

详见 [服务接入点](../../raw/application-api-reference/application-component-api-reference/api-bailian-2023-12-29-endpoint.md)。

### 认证与授权

- 使用阿里云 AccessKey 进行签名认证。建议创建仅具备 API 访问权限的 RAM 用户，按最小权限原则配置策略，避免直接使用主账号 AK。参见 [API概览](../../raw/application-api-reference/application-component-api-reference/api-bailian-2023-12-29-overview.md)。
- 百炼的 RAM 代码（RamCode）为 `sfm`，授权粒度为**操作级**，资源类型统一为"全部资源"（`*`），不支持资源级授权。策略结构见 [授权信息](../../raw/application-api-reference/application-component-api-reference/api-bailian-2023-12-29-ram.md)。
- RAM 用户调用前需满足两个条件：① 授予系统策略 `AliyunBailianDataFullAccess`（写操作）或 `AliyunBailianDataReadOnlyAccess`（部分只读接口可用）；② 加入目标业务空间。主账号可直接调用。
- 当前版本未提供枚举业务空间的 API，`WorkspaceId`（形如 `llm-xxxxxxxx`）需在控制台获取。

### 调用方式

推荐使用[官方 SDK](https://api.aliyun.com/api-tools/sdk/bailian?version=2023-12-29)（已封装签名逻辑），或在 OpenAPI Explorer 中在线调试并生成示例代码。自签名对接复杂度高（约 5 个工作日），如有特殊需求建议先咨询技术支持（钉钉群 147535001692）。

> **注意**：本页描述的 OpenAPI Retrieve 使用 AccessKey 签名调用；Spring AI Alibaba 框架集成知识库时使用的是百炼 API Key 和独立的 DashScope Pipeline Retrieve 路径，两者请求语法不同，不要混用。参见 [Retrieve - 检索知识库](../../raw/_short/api-bailian-2023-12-29-retrieve-c8e6b8d718a30a84.md)。

## 数据连接（原应用数据）

用于管理知识库的数据源：类目、文件、表格、连接器与解析设置。完整列表见 [数据连接（原应用数据）](../../raw/_short/api-bailian-2023-12-29-dir-data-connection-origi-a1f7f2601bd6f7cf.md)。

### 类目管理

| API | 方法与路径 | 说明 | 限流 |
| --- | --- | --- | --- |
| AddCategory | `POST /{WorkspaceId}/datacenter/category/` | 创建类目，每个业务空间最多 500 个；不幂等 | 5 次/秒 |
| ListCategory | `POST /{WorkspaceId}/datacenter/categories` | 分页查询类目（`MaxResults` + `NextToken`）；幂等 | 5 次/秒 |
| DeleteCategory | `DELETE /{WorkspaceId}/datacenter/category/{CategoryId}/` | 永久删除类目；幂等 | 5 次/秒 |

类目 API 不支持数据表的新增/查询/删除，数据表操作需在控制台完成。参见 [AddCategory](../../raw/_short/api-bailian-2023-12-29-addcategory-e2fe0e0435ed504e.md)。

### 文件上传与管理

标准上传流程为三步：**ApplyFileUploadLease（申请上传租约）→ 按租约上传文件到临时存储 → AddFile（导入数据连接）**。

| API | 方法与路径 | 说明 | 限流 |
| --- | --- | --- | --- |
| ApplyFileUploadLease | `POST /{WorkspaceId}/datacenter/category/{CategoryId}` | 申请上传租约，可用于知识库文件或智能体会话文件；不幂等 | 10 次/秒 |
| AddFile | `PUT /{WorkspaceId}/datacenter/file` | 将临时存储中的文件导入数据连接；不幂等 | 10 次/秒 |
| AddFilesFromAuthorizedOss | `POST /{WorkspaceId}/datacenter/file/fromoss` | 从已授权 OSS Bucket 批量导入；不幂等 | 5 次/秒 |
| ListFile | `GET /{WorkspaceId}/datacenter/files` | 分页查询类目下文件；幂等 | 5 次/秒 |
| DescribeFile | `GET /{WorkspaceId}/datacenter/file/{FileId}/` | 查询单个文件基本信息与状态；幂等 | 10 次/秒 |
| UpdateFileTag | `PUT /{WorkspaceId}/datacenter/file/{FileId}` | 更新单文件标签 | 5 次/秒 |
| BatchUpdateFileTag | `PUT /{WorkspaceId}/datacenter/batchupdatetag` | 批量更新文档标签 | — |
| DeleteFile | `DELETE /{WorkspaceId}/datacenter/file/{FileId}/` | 删除单个文件；幂等 | 10 次/秒 |
| DeleteFiles | `POST /{WorkspaceId}/datacenter/file/delete` | 批量删除，单次最多 20 个文件；幂等 | 10 次/秒 |

关键约束：

- **OSS 导入**：Bucket 须与百炼同属一个主账号并完成授权；不支持归档/冷归档/深度冷归档存储类型；若开启 Referer 防盗链，需将 `*.console.aliyun.com` 加入白名单。参见 [AddFilesFromAuthorizedOss](../../raw/_short/api-bailian-2023-12-29-addfilesfromauthorizedoss-879556d685a301b3.md)。
- **删除限制**：DeleteFile/DeleteFiles 仅能删除状态为 `PARSE_FAILED` 或 `PARSE_SUCCESS` 的文件；删除数据集文件**不影响已构建的知识库**，删除知识库内文件需调用 DeleteIndexDocument。
- **标签规则**（BatchUpdateFileTag）：每文件最多 100 个标签，标签总长度 ≤ 700 字符；单个标签 ≤ 32 字符，支持中英文、数字、下划线、中划线，不能含空格。

### 解析设置

| API | 方法与路径 | 说明 |
| --- | --- | --- |
| GetAvailableParserTypes | `GET /{WorkspaceId}/datacenter/parser/parsertype` | 按文件扩展名查询支持的解析器类型 |
| ChangeParseSetting | `PUT /{WorkspaceId}/datacenter/parser/settings` | 为特定文件类型指定解析方式（如 .pdf 用大模型文档解析、.jpg 用 Qwen VL）；不幂等 |
| GetParseSettings | `GET /{WorkspaceId}/datacenter/parser/settings` | 查询指定类目的解析设置 |

只读接口（GetAvailableParserTypes、GetParseSettings、DescribeFile）可使用 `AliyunBailianDataReadOnlyAccess` 策略。

### 连接器与表格

| API | 方法与路径 | 说明 |
| --- | --- | --- |
| AddConnector | `POST /{WorkspaceId}/datacenter/connector` | 创建连接器，当前仅支持文件类型（`ConnectorType=FILE`） |
| GetConnector | `GET /{WorkspaceId}/datacenter/connector` | 查询连接器信息，支持按名称精确查询或 ConnectorId 查询 |
| UpdateConnector | `PUT /{WorkspaceId}/datacenter/connector/{ConnectorId}` | 编辑连接器名称与描述 |
| AddTable | `POST /{WorkspaceId}/datacenter/table` | 为表格连接器添加表格（需 `TableName`、`ConnectorId`） |
| UpdateTableFromAuthorizedOss | `PUT /{WorkspaceId}/datacenter/table/fromoss/{TableId}` | 用已授权 OSS 文件更新表格 |

> **注意**：[AddConnector](../../raw/_short/api-bailian-2023-12-29-addconnector-7a3c9650409710fe.md) 的接口说明中写的是"已包括 sfm:AddCategory 权限点"，但其授权信息表中实际权限点为 `sfm:AddConnector`，疑为文档笔误，配置策略时请以授权信息表为准。另外 BatchUpdateFileTag、DeleteFiles、UpdateConnector、UpdateTableFromAuthorizedOss、AddChunk 等接口的授权信息标注为"暂无透出"，但接口说明仍要求 `AliyunBailianDataFullAccess`，建议直接授予该系统策略。

## 知识库

覆盖知识库全生命周期：创建 → 提交任务 → 轮询状态 → 检索 → 维护。完整列表见 [知识库](../../raw/_short/api-bailian-2023-12-29-dir-knowledge-base-f6f202ad9694348f.md)。

### 创建与追加流程

1. **CreateIndex**（`POST /{WorkspaceId}/index/create`）：初始化知识库，支持非结构化（文档/图片/音视频）与结构化（数据查询）两类。**仅初始化作业，必须继续调用 SubmitIndexJob，否则得到空知识库**。不幂等，重复调用会创建多个同名知识库，建议"先查询、后创建"。
2. **SubmitIndexJob**（`POST /{WorkspaceId}/index/submit_index_job`）：提交创建任务。任务异步执行，高峰期可能耗时数小时，完成前勿重复发起。
3. **GetIndexJobStatus**（`GET /{WorkspaceId}/index/job/status`）：按 `JobId` 轮询创建/追加任务状态，建议调用间隔 ≥ 5 秒。
4. **SubmitIndexAddDocumentsJob**：向已有知识库追加已解析文件（需先通过 AddFile 上传）。不支持数据查询/图片问答类知识库。

详见 [CreateIndex - 创建知识库](../../raw/_short/api-bailian-2023-12-29-createindex-8bc613c75f8af371.md) 与 [SubmitIndexJob - 提交知识库创建任务](../../raw/_short/api-bailian-2023-12-29-submitindexjob-63b38294171880d4.md)。

> **注意**：GetIndexJobStatus 自身的接口说明建议"调用间隔 5 秒以上"，而 [SubmitIndexAddDocumentsJob](../../raw/_short/api-bailian-2023-12-29-submitindexadddocumentsjo-ec4f5cf285e2c447.md) 中给出的限流为"不高于 20 次/分钟"（即约 3 秒一次）。两处口径不一致，建议按更保守的 5 秒间隔轮询。

### 检索

**Retrieve**（`POST /{WorkspaceId}/index/retrieve`）：在指定知识库中检索信息，幂等。由于包含复杂的检索与匹配，响应时间可能较长，请合理设置超时与重试策略。知识库创建完成后，可在应用中关联知识库（或通过应用调用的 `rag_options` 传入 IndexId），也可以直接调用 Retrieve 独立使用。

### 查询与维护

| API | 方法与路径 | 说明 | 限流 |
| --- | --- | --- | --- |
| ListIndices | `GET /{WorkspaceId}/index/list_indices` | 查询业务空间下知识库列表，支持按名称过滤、页码分页 | 10 次/秒 |
| ListIndexDocuments | `GET /{WorkspaceId}/index/list_index_documents` | 查询知识库文件及概要信息 | 15 次/秒 |
| ListIndexFileDetails | `POST /{WorkspaceId}/index/list_index_file_detail` | 查询知识库文件详细信息 | — |
| UpdateIndex | `POST /{WorkspaceId}/index/update` | 更新知识库部分配置（参数名为 `Id`）；幂等 | — |
| DeleteIndexDocument | `POST /{WorkspaceId}/index/delete_index_document` | 删除知识库内文件，仅限 `INSERT_ERROR`/`FINISH` 状态；不支持数据查询/图片问答类知识库；不可逆 | 10 次/秒 |
| DeleteIndex | `POST /{WorkspaceId}/index/delete` | 永久删除知识库；被应用关联时需先在控制台解除关联；不可逆 | 10 次/秒 |
| GetIndexMonitor | `GET /{WorkspaceId}/rag/index/monitor` | 查询存储用量与检索 QPS 监控（成功/失败/限流细分），时间范围最长 30 天 | — |

删除语义区分：DeleteIndex 不会删除数据集中的源文件；DeleteIndexDocument 也不会删除数据集中已导入的文档。二者与数据连接侧的 DeleteFile 相互独立。

### 切片（Chunk）管理

| API | 路径 | 适用范围 |
| --- | --- | --- |
| ListChunks | `POST /{WorkspaceId}/index/list_chunks` | 文档/音视频搜索类可查指定文件切片；数据查询/图片问答类可查全部切片 |
| AddChunk | `POST /{WorkspaceId}/chunk/create` | document/table/image 类；table 与 image 仅当数据源为表格连接器（excel）时生效；不支持 multimedia |
| UpdateChunk | `POST /{WorkspaceId}/chunk/update` | **仅文档搜索类**；可修改 content、title 及是否参与检索 |
| DeleteChunk | `POST /{WorkspaceId}/chunk/delete` | 硬删除、不可恢复；单次最多 10 个切片 |

切片接口的知识库 ID 参数名为 `PipelineId`（取值即 CreateIndex 返回的 `Data.Id`），与其他接口的 `IndexId`/`Id` 命名不同，注意区分。更新/删除通常立即生效，高峰期可能有秒级延迟。参见 [UpdateChunk - 修改切片](../../raw/_short/api-bailian-2023-12-29-updatechunk-589b46fcc24261f8.md) 与 [DeleteChunk - 删除切片](../../raw/_short/api-bailian-2023-12-29-deletechunk-d249422088735d90.md)。

> **注意**：ListChunks 与 AddChunk 的接口说明均标注权限点为 `sfm:ChunkList`，而 UpdateChunk/DeleteChunk 分别使用 `sfm:UpdateChunk`/`sfm:DeleteChunk`。AddChunk 作为写入操作复用 `sfm:ChunkList` 权限点疑似文档遗留问题，自定义策略时建议同时授予相关权限点或直接使用 `AliyunBailianDataFullAccess`。

## 通用约定与注意事项

- **分页模式**：数据连接侧的列表接口（ListCategory、ListFile）使用 `MaxResults` + `NextToken` 游标分页，`NextToken` 为空表示已取完；知识库侧的 ListIndices 使用 `PageNumber`/`PageSize` 页码分页。两套模式不通用。
- **幂等性**：查询类和大部分删除/更新接口幂等；创建类接口（AddCategory、AddFile、AddConnector、AddTable、CreateIndex、SubmitIndexJob、SubmitIndexAddDocumentsJob、ApplyFileUploadLease 等）**不幂等**，重试前需自行去重。
- **限流**：各接口限流多为 5~15 次/秒（详见上文各表），触发限流后请稍后重试；异步任务类接口在任务完成前不要重复提交。
- **异步任务**：知识库创建/追加为异步作业，需通过 GetIndexJobStatus 轮询确认结果，返回的 `Documents` 列表可查看每个文件的导入（解析）状态。
- **API 不支持的操作**：数据表的新增/查询/删除、解除知识库与应用的关联、数据查询/图片问答类知识库的文件追加与删除，均需通过控制台完成。
- **版本变更**：CreateIndex 于 2025-12-03、Retrieve 于 2024-07-23 发生过请求参数变更，升级 SDK 或对接旧代码时请核对 [版本

## 来源文档

- [API概览](../../raw/application-api-reference/application-component-api-reference/api-bailian-2023-12-29-overview.md) · [官网](https://help.aliyun.com/zh/model-studio/api-bailian-2023-12-29-overview)
- [服务接入点](../../raw/application-api-reference/application-component-api-reference/api-bailian-2023-12-29-endpoint.md) · [官网](https://help.aliyun.com/zh/model-studio/api-bailian-2023-12-29-endpoint)
- [授权信息](../../raw/application-api-reference/application-component-api-reference/api-bailian-2023-12-29-ram.md) · [官网](https://help.aliyun.com/zh/model-studio/api-bailian-2023-12-29-ram)
- [AddCategory](../../raw/_short/api-bailian-2023-12-29-addcategory-e2fe0e0435ed504e.md) · [官网](https://help.aliyun.com/zh/model-studio/api-bailian-2023-12-29-addcategory)
- [ListCategory](../../raw/_short/api-bailian-2023-12-29-listcategory-2521532ef3e828b3.md) · [官网](https://help.aliyun.com/zh/model-studio/api-bailian-2023-12-29-listcategory)
- [DeleteCategory - 删除类目](../../raw/_short/api-bailian-2023-12-29-deletecategory-9838436bd2db3113.md) · [官网](https://help.aliyun.com/zh/model-studio/api-bailian-2023-12-29-deletecategory)
- [AddFile](../../raw/_short/api-bailian-2023-12-29-addfile-8c254b3500bc50bc.md) · [官网](https://help.aliyun.com/zh/model-studio/api-bailian-2023-12-29-addfile)
- [ListFile](../../raw/_short/api-bailian-2023-12-29-listfile-360209e3a2479f14.md) · [官网](https://help.aliyun.com/zh/model-studio/api-bailian-2023-12-29-listfile)
- [DescribeFile](../../raw/_short/api-bailian-2023-12-29-describefile-020886c28a208bf2.md) · [官网](https://help.aliyun.com/zh/model-studio/api-bailian-2023-12-29-describefile)
- [UpdateFileTag](../../raw/_short/api-bailian-2023-12-29-updatefiletag-f84d2af6a45d6553.md) · [官网](https://help.aliyun.com/zh/model-studio/api-bailian-2023-12-29-updatefiletag)
- [BatchUpdateFileTag](../../raw/_short/api-bailian-2023-12-29-batchupdatefiletag-34a8f009de66cb8b.md) · [官网](https://help.aliyun.com/zh/model-studio/api-bailian-2023-12-29-batchupdatefiletag)
- [DeleteFile](../../raw/_short/api-bailian-2023-12-29-deletefile-7e0409a458195fe2.md) · [官网](https://help.aliyun.com/zh/model-studio/api-bailian-2023-12-29-deletefile)
- [DeleteFiles](../../raw/_short/api-bailian-2023-12-29-deletefiles-96ef0815114e4e37.md) · [官网](https://help.aliyun.com/zh/model-studio/api-bailian-2023-12-29-deletefiles)
- [AddFilesFromAuthorizedOss](../../raw/_short/api-bailian-2023-12-29-addfilesfromauthorizedoss-879556d685a301b3.md) · [官网](https://help.aliyun.com/zh/model-studio/api-bailian-2023-12-29-addfilesfromauthorizedoss)
- [GetAvailableParserTypes - 获取文件支持的解析器类型](../../raw/_short/api-bailian-2023-12-29-getavailableparsertypes-09561c4e0fb505d5.md) · [官网](https://help.aliyun.com/zh/model-studio/api-bailian-2023-12-29-getavailableparsertypes)
- [ChangeParseSetting](../../raw/_short/api-bailian-2023-12-29-changeparsesetting-59a7c69675f499ad.md) · [官网](https://help.aliyun.com/zh/model-studio/api-bailian-2023-12-29-changeparsesetting)
- [AddTable](../../raw/_short/api-bailian-2023-12-29-addtable-6726351659db288d.md) · [官网](https://help.aliyun.com/zh/model-studio/api-bailian-2023-12-29-addtable)
- [UpdateTableFromAuthorizedOss](../../raw/_short/api-bailian-2023-12-29-updatetablefromauthorized-d7436828bcf51602.md) · [官网](https://help.aliyun.com/zh/model-studio/api-bailian-2023-12-29-updatetablefromauthorizedoss)
- [AddConnector](../../raw/_short/api-bailian-2023-12-29-addconnector-7a3c9650409710fe.md) · [官网](https://help.aliyun.com/zh/model-studio/api-bailian-2023-12-29-addconnector)
- [GetConnector](../../raw/_short/api-bailian-2023-12-29-getconnector-cb2e485a0efd52f7.md) · [官网](https://help.aliyun.com/zh/model-studio/api-bailian-2023-12-29-getconnector)
- [GetParseSettings - 获取类目解析设置](../../raw/_short/api-bailian-2023-12-29-getparsesettings-522514560c54f49f.md) · [官网](https://help.aliyun.com/zh/model-studio/api-bailian-2023-12-29-getparsesettings)
- [知识库](../../raw/_short/api-bailian-2023-12-29-dir-knowledge-base-f6f202ad9694348f.md) · [官网](https://help.aliyun.com/zh/model-studio/api-bailian-2023-12-29-dir-knowledge-base)
- [CreateIndex - 创建知识库](../../raw/_short/api-bailian-2023-12-29-createindex-8bc613c75f8af371.md) · [官网](https://help.aliyun.com/zh/model-studio/api-bailian-2023-12-29-createindex)
- [GetIndexJobStatus - 查询知识库创建或追加任务状态](../../raw/_short/api-bailian-2023-12-29-getindexjobstatus-1e88b6ccfffe0fe4.md) · [官网](https://help.aliyun.com/zh/model-studio/api-bailian-2023-12-29-getindexjobstatus)
- [SubmitIndexJob - 提交知识库创建任务](../../raw/_short/api-bailian-2023-12-29-submitindexjob-63b38294171880d4.md) · [官网](https://help.aliyun.com/zh/model-studio/api-bailian-2023-12-29-submitindexjob)
- [SubmitIndexAddDocumentsJob - 提交知识库文件追加任务](../../raw/_short/api-bailian-2023-12-29-submitindexadddocumentsjo-ec4f5cf285e2c447.md) · [官网](https://help.aliyun.com/zh/model-studio/api-bailian-2023-12-29-submitindexadddocumentsjob)
- [Retrieve - 检索知识库](../../raw/_short/api-bailian-2023-12-29-retrieve-c8e6b8d718a30a84.md) · [官网](https://help.aliyun.com/zh/model-studio/api-bailian-2023-12-29-retrieve)
- [ListIndexDocuments - 查询知识库文件列表](../../raw/_short/api-bailian-2023-12-29-listindexdocuments-9f0db0388c421903.md) · [官网](https://help.aliyun.com/zh/model-studio/api-bailian-2023-12-29-listindexdocuments)
- [UpdateConnector](../../raw/_short/api-bailian-2023-12-29-updateconnector-6a24905a7d201597.md) · [官网](https://help.aliyun.com/zh/model-studio/api-bailian-2023-12-29-updateconnector)
- [ListIndexFileDetails - 查询知识库文件详情](../../raw/_short/api-bailian-2023-12-29-listindexfiledetails-0e2036d0ef0d8fe8.md) · [官网](https://help.aliyun.com/zh/model-studio/api-bailian-2023-12-29-listindexfiledetails)
- [UpdateIndex - 更新知识库](../../raw/_short/api-bailian-2023-12-29-updateindex-551997e1d335e340.md) · [官网](https://help.aliyun.com/zh/model-studio/api-bailian-2023-12-29-updateindex)
- [ListIndices - 查询知识库列表](../../raw/_short/api-bailian-2023-12-29-listindices-c555173be752eaaf.md) · [官网](https://help.aliyun.com/zh/model-studio/api-bailian-2023-12-29-listindices)
- [DeleteIndex - 删除知识库](../../raw/_short/api-bailian-2023-12-29-deleteindex-500502bd6df1c49c.md) · [官网](https://help.aliyun.com/zh/model-studio/api-bailian-2023-12-29-deleteindex)
- [ListChunks - 查询索引下的分片列表](../../raw/_short/api-bailian-2023-12-29-listchunks-30a6c87b93a583c6.md) · [官网](https://help.aliyun.com/zh/model-studio/api-bailian-2023-12-29-listchunks)
- [UpdateChunk - 修改切片](../../raw/_short/api-bailian-2023-12-29-updatechunk-589b46fcc24261f8.md) · [官网](https://help.aliyun.com/zh/model-studio/api-bailian-2023-12-29-updatechunk)
- [DeleteChunk - 删除切片](../../raw/_short/api-bailian-2023-12-29-deletechunk-d249422088735d90.md) · [官网](https://help.aliyun.com/zh/model-studio/api-bailian-2023-12-29-deletechunk)
- [GetIndexMonitor - 获取知识库监控数据](../../raw/_short/api-bailian-2023-12-29-getindexmonitor-3a609181d5c9c034.md) · [官网](https://help.aliyun.com/zh/model-studio/api-bailian-2023-12-29-getindexmonitor)
- [版本说明](../../raw/application-api-reference/application-component-api-reference/api-bailian-2023-12-29-changeset.md) · [官网](https://help.aliyun.com/zh/model-studio/api-bailian-2023-12-29-changeset)
- [DeleteIndexDocument - 删除知识库下的文件](../../raw/_short/api-bailian-2023-12-29-deleteindexdocument-0792a83f5a741348.md) · [官网](https://help.aliyun.com/zh/model-studio/api-bailian-2023-12-29-deleteindexdocument)
- [AddChunk - 新增切片](../../raw/_short/api-bailian-2023-12-29-addchunk-1607bcddf6713fd9.md) · [官网](https://help.aliyun.com/zh/model-studio/api-bailian-2023-12-29-addchunk)
- [API目录](../../raw/application-api-reference/application-component-api-reference/api-bailian-2023-12-29-dir.md) · [官网](https://help.aliyun.com/zh/model-studio/api-bailian-2023-12-29-dir)
- [数据连接（原应用数据）](../../raw/_short/api-bailian-2023-12-29-dir-data-connection-origi-a1f7f2601bd6f7cf.md) · [官网](https://help.aliyun.com/zh/model-studio/api-bailian-2023-12-29-dir-data-connection-original-application-data)
- [ApplyFileUploadLease](../../raw/_short/api-bailian-2023-12-29-applyfileuploadlease-39e8ca15e0e9561a.md) · [官网](https://help.aliyun.com/zh/model-studio/api-bailian-2023-12-29-applyfileuploadlease)


