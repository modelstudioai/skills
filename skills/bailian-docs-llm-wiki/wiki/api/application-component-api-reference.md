# application component api reference

百炼平台应用组件 API（产品代码 `bailian/2023-12-29`）提供数据连接、知识库和 Prompt 模板三大模块的 OpenAPI，用于以编程方式管理文件上传与解析、构建和检索 RAG 知识库、以及维护 Prompt 模板。所有接口采用 ROA 签名风格，推荐通过官方多语言 SDK 调用，也可在 OpenAPI Explorer 中在线调试。

## 服务接入点

| 地域 | 地域 ID | 公网地址 | VPC 地址 |
|------|---------|----------|----------|
| 华北2（北京） | cn-beijing | bailian.cn-beijing.aliyuncs.com | bailian-vpc.cn-beijing.aliyuncs.com |
| 新加坡 | ap-southeast-1 | bailian.ap-southeast-1.aliyuncs.com | bailian-vpc.ap-southeast-1.aliyuncs.com |

详见 [服务接入点](../../raw/application-api-reference/application-component-api-reference/api-bailian-2023-12-29-endpoint.md)。

## 认证与授权

- **AccessKey**：调用前需准备阿里云 AccessKey。建议使用 RAM 用户并遵循最小权限原则，避免直接使用主账号密钥。
- **RAM 策略**：写操作通常需要 `AliyunBailianDataFullAccess`；部分只读接口（如 DescribeFile、GetParseSettings、GetAvailableParserTypes、GetIndexJobStatus）也接受 `AliyunBailianDataReadOnlyAccess`。
- **业务空间**：RAM 用户必须加入目标业务空间后才能调用接口。主账号无需额外授权。
- **权限点命名**：RAM Action 前缀为 `sfm:`，例如 `sfm:AddCategory`、`sfm:CreateIndex`。完整列表见 [授权信息](../../raw/application-api-reference/application-component-api-reference/api-bailian-2023-12-29-ram.md)。

> **注意**：AddConnector 文档中接口说明提到需要 `sfm:AddCategory` 权限点，但授权信息表中实际权限点为 `sfm:AddConnector`，存在不一致，建议同时授予两个权限点或确认最新文档。

## API 模块总览

### 一、数据连接（原应用数据）

管理类目、文件、表格和连接器，是知识库的数据来源层。

#### 类目管理

| API | HTTP 方法 & 路径 | 说明 | 限流 |
|-----|------------------|------|------|
| AddCategory | `POST /{WorkspaceId}/datacenter/category/` | 创建类目（每空间上限 500） | 5 次/秒 |
| ListCategory | `POST /{WorkspaceId}/datacenter/categories` | 分页查询类目列表 | 5 次/秒 |
| DeleteCategory | `DELETE /{WorkspaceId}/datacenter/category/{CategoryId}/` | 永久删除类目 | 5 次/秒 |

#### 文件管理

| API | HTTP 方法 & 路径 | 说明 | 限流 |
|-----|------------------|------|------|
| ApplyFileUploadLease | `POST /{WorkspaceId}/datacenter/category/{CategoryId}` | 获取上传租约 | 10 次/秒 |
| AddFile | `PUT /{WorkspaceId}/datacenter/file` | 将临时存储文件导入数据连接 | 10 次/秒 |
| AddFilesFromAuthorizedOss | `POST /{WorkspaceId}/datacenter/file/fromoss` | 从已授权 OSS Bucket 导入文件 | 5 次/秒 |
| ListFile | `GET /{WorkspaceId}/datacenter/files` | 分页查询文件列表 | 5 次/秒 |
| DescribeFile | `GET /{WorkspaceId}/datacenter/file/{FileId}/` | 查询单个文件详情 | 10 次/秒 |
| UpdateFileTag | `PUT /{WorkspaceId}/datacenter/file/{FileId}` | 更新文件标签 | 5 次/秒 |
| BatchUpdateFileTag | `PUT /{WorkspaceId}/datacenter/batchupdatetag` | 批量更新文件标签 | — |
| DeleteFile | `DELETE /{WorkspaceId}/datacenter/file/{FileId}/` | 删除单个文件 | 10 次/秒 |
| DeleteFiles | `POST /{WorkspaceId}/datacenter/file/delete` | 批量删除文件（单次最多 20 个） | 10 次/秒 |

**文件上传流程**：先调用 ApplyFileUploadLease 获取上传凭证 → 上传文件到临时存储 → 调用 AddFile 完成导入。也可直接使用 AddFilesFromAuthorizedOss 从 OSS 导入。

**文件删除限制**：仅能删除状态为 `PARSE_FAILED` 或 `PARSE_SUCCESS` 的文件。DeleteFile/DeleteFiles 删除的是数据集中的文件，不影响已构建的知识库；如需删除知识库中的文件，应调用 DeleteIndexDocument。

#### 解析设置

| API | 路径 | 说明 |
|-----|------|------|
| GetParseSettings | `GET /{WorkspaceId}/datacenter/parser/settings` | 查询类目解析配置 |
| ChangeParseSetting | `PUT /{WorkspaceId}/datacenter/parser/settings` | 配置文件类型对应的解析器 |
| GetAvailableParserTypes | `GET /{WorkspaceId}/datacenter/parser/parsertype` | 获取指定文件扩展名支持的解析器列表 |

#### 连接器与表格

| API | 路径 | 说明 |
|-----|------|------|
| AddConnector | `POST /{WorkspaceId}/datacenter/connector` | 创建连接器（当前仅支持 FILE 类型） |
| GetConnector | `GET /{WorkspaceId}/datacenter/connector` | 查询连接器信息（当前仅支持文件连接器） |
| UpdateConnector | `PUT /{WorkspaceId}/datacenter/connector/{ConnectorId}` | 编辑连接器 |
| AddTable | `POST /{WorkspaceId}/datacenter/table` | 为表格连接器添加表格 |
| UpdateTableFromAuthorizedOss | `PUT /{WorkspaceId}/datacenter/table/fromoss/{TableId}` | 从 OSS 更新表格数据 |

> **注意**：AddCategory、ListCategory、DeleteFile、DeleteFiles 均不支持对数据表的操作，数据表的增删需通过控制台完成。

### 二、知识库

覆盖知识库全生命周期：创建、文件追加、检索、切片管理和监控。详见 [知识库 API 目录](../../raw/_short/api-bailian-2023-12-29-dir-knowledge-base-f6f202ad9694348f.md)。

#### 知识库生命周期

| API | 路径 | 说明 | 限流 |
|-----|------|------|------|
| CreateIndex | `POST /{WorkspaceId}/index/create` | 初始化知识库（非结构化/结构化） | 10 次/秒 |
| SubmitIndexJob | `POST /{WorkspaceId}/index/submit_index_job` | 提交创建任务，完成知识库构建 | 10 次/秒 |
| SubmitIndexAddDocumentsJob | `POST /{WorkspaceId}/index/add_documents_to_in...` | 向已有知识库追加文件 | 10 次/秒 |
| GetIndexJobStatus | `GET /{WorkspaceId}/index/job/status` | 查询创建/追加任务状态 | 建议间隔 ≥5 秒 |
| UpdateIndex | `POST /{WorkspaceId}/index/update` | 更新知识库配置 | — |
| DeleteIndex | `POST /{WorkspaceId}/index/delete` | 永久删除知识库 | 10 次/秒 |
| ListIndices | `GET /{WorkspaceId}/index/list_indices` | 查询业务空间下知识库列表 | 10 次/秒 |

**关键流程**：CreateIndex 仅初始化作业，**必须**随后调用 SubmitIndexJob 才能完成创建，否则得到空知识库。任务执行可能耗时数小时（高峰期），期间通过 GetIndexJobStatus 轮询状态，不要重复提交。

> **注意**：GetIndexJobStatus 在 SubmitIndexAddDocumentsJob 文档中提到限流为 20 次/分钟，而其自身文档建议调用间隔 5 秒以上（约 12 次/分钟）。建议保守按 20 次/分钟控制。

#### 知识库文件管理

| API | 路径 | 说明 |
|-----|------|------|
| ListIndexDocuments | `GET /{WorkspaceId}/index/list_index_documents` | 查询知识库文件概要列表（限流 15 次/秒） |
| ListIndexFileDetails | `POST /{WorkspaceId}/index/list_index_file_detail` | 查询知识库文件详细信息 |
| DeleteIndexDocument | `POST /{WorkspaceId}/index/delete_index_document` | 删除知识库中的文件（不可逆） |

DeleteIndexDocument 仅能删除状态为 `INSERT_ERROR` 或 `FINISH` 的文件，且不会删除数据集中的源文件。不支持数据查询/图片问答类知识库。

#### 检索

| API | 路径 | 说明 |
|-----|------|------|
| Retrieve | `POST /{WorkspaceId}/index/retrieve` | 在指定知识库中检索信息 |

Retrieve 接口响应时间可能较长，需合理设置超时与重试策略。该接口使用 AccessKey + ROA 签名调用，与 DashScope Pipeline Retrieve（使用 API Key）是不同的调用路径。

#### 切片管理

| API | 路径 | 说明 |
|-----|------|------|
| ListChunks | `POST /{WorkspaceId}/index/list_chunks` | 查询切片列表 |
| AddChunk | — | 新增切片 |
| UpdateChunk | `POST /{WorkspaceId}/chunk/update` | 修改切片内容和标题 |
| DeleteChunk | `POST /{WorkspaceId}/chunk/delete` | 删除切片（硬删除，不可恢复，单次最多 10 个） |

UpdateChunk 和 DeleteChunk **仅支持文档搜索类知识库**，不支持数据查询和图片问答类。切片操作通常立即生效，高峰期可能有秒级延迟。

#### 监控

| API | 路径 | 说明 |
|-----|------|------|
| GetIndexMonitor | `GET /{WorkspaceId}/rag/index/monitor` | 查询存储用量和检索 QPS 监控数据 |

查询时间范围最大 30 天，返回的时间窗口粒度根据查询范围动态调整。

### 三、Prompt 模板

| API | 路径 | 说明 |
|-----|------|------|
| CreatePromptTemplate | — | 创建 Prompt 模板 |
| GetPromptTemplate | `GET /{workspaceId}/promptTemplates/{promptTemplateId}` | 获取模板内容及变量列表 |
| UpdatePromptTemplate | — | 更新模板 |
| DeletePromptTemplate | — | 删除模板 |
| ListPromptTemplates | — | 获取模板列表 |

模板内容中使用 `${variableName}` 语法定义变量，响应中 `variables` 字段返回变量名列表。

## 关键参数说明

| 参数 | 说明 |
|------|------|
| `WorkspaceId` | 业务空间 ID，几乎所有接口的必填路径参数，格式如 `llm-xxxxxxxxxxxx`，在控制台获取 |
| `CategoryId` | 类目 ID，由 AddCategory 返回，格式如 `cate_xxxxxxxx` |
| `FileId` | 文件 ID，由 AddFile 返回，格式如 `file_xxxxxxxx` |
| `IndexId` | 知识库 ID，由 CreateIndex 返回的 `Data.Id` |
| `ConnectorId` | 连接器 ID，由 AddConnector 返回 |
| `MaxResults` / `NextToken` | 分页参数：首页设 MaxResults，后续页传入上次返回的 NextToken；NextToken 为空表示已全部返回 |

## 幂等性一览

| 具备幂等性 | 不具备幂等性 |
|------------|-------------|
| ListCategory, DeleteCategory, ListFile, DescribeFile, DeleteFile, DeleteFiles, GetParseSettings, GetAvailableParserTypes, GetConnector, GetIndexJobStatus, ListIndexDocuments, ListIndexFileDetails, UpdateIndex, DeleteIndexDocument, ListIndices, DeleteIndex, ListChunks, UpdateChunk, DeleteChunk, GetIndexMonitor, Retrieve | AddCategory, AddFile, AddFilesFromAuthorizedOss, ApplyFileUploadLease, ChangeParseSetting, AddConnector, UpdateConnector, AddTable, UpdateTableFromAuthorizedOss, CreateIndex, SubmitIndexJob, SubmitIndexAddDocumentsJob |

对于不具备幂等性的创建类接口，建议实现"先查询、后创建"逻辑避免重复资源。

## 使用方式

1. **SDK 调用（推荐）**：下载对应语言的 [百炼 SDK](https://api.aliyun.com/api-tools/sdk/bailian?version=2023-12-29)，SDK 已封装 ROA 签名逻辑。
2. **OpenAPI Explorer**：在 [调试页面](https://api.aliyun.com/api/bailian/2023-12-29/) 直接运行接口并自动生成代码示例。
3. **自签名**：如有特殊需求可自行实现 ROA 签名，复杂度较高（约 5 个工作日），建议联系技术支持（钉钉群 147535001692）。

## 限制与注意事项

- **OSS 导入要求**：Bucket 须与百炼同属一个主账号，不支持归档/冷归档/深度冷归档存储类型。开启 Referer 防盗链时需将 `*.console.aliyun.com` 加入白名单。
- **标签限制**：单文件最多 100 个标签，所有标签字符总长不超过 700，单个标签最多 32 字符，不能包含空格。
- **知识库删除前置条件**：如果知识库正在被应用关联，需先在控制台解除关联才能删除。
- **SubmitIndexAddDocumentsJob 不支持**数据查询/图片问答类知识库的追加操作。
- **业务空间 ID 无枚举 API**：当前版本（2023-12-29）未提供列举业务空间的接口，需在控制台手动获取。

## 来源文档

- [应用组件](../../raw/application-api-reference/application-component-api-reference.md) · [官网](https://help.aliyun.com/zh/model-studio/application-component-api-reference)
- [服务接入点](../../raw/application-api-reference/application-component-api-reference/api-bailian-2023-12-29-endpoint.md) · [官网](https://help.aliyun.com/zh/model-studio/api-bailian-2023-12-29-endpoint)
- [API概览](../../raw/application-api-reference/application-component-api-reference/api-bailian-2023-12-29-overview.md) · [官网](https://help.aliyun.com/zh/model-studio/api-bailian-2023-12-29-overview)
- [API目录](../../raw/application-api-reference/application-component-api-reference/api-bailian-2023-12-29-dir.md) · [官网](https://help.aliyun.com/zh/model-studio/api-bailian-2023-12-29-dir)
- [数据连接（原应用数据）](../../raw/_short/api-bailian-2023-12-29-dir-data-connection-origi-a1f7f2601bd6f7cf.md) · [官网](https://help.aliyun.com/zh/model-studio/api-bailian-2023-12-29-dir-data-connection-original-application-data)
- [AddCategory](../../raw/_short/api-bailian-2023-12-29-addcategory-e2fe0e0435ed504e.md) · [官网](https://help.aliyun.com/zh/model-studio/api-bailian-2023-12-29-addcategory)
- [ListCategory](../../raw/_short/api-bailian-2023-12-29-listcategory-2521532ef3e828b3.md) · [官网](https://help.aliyun.com/zh/model-studio/api-bailian-2023-12-29-listcategory)
- [DeleteCategory - 删除类目](../../raw/_short/api-bailian-2023-12-29-deletecategory-9838436bd2db3113.md) · [官网](https://help.aliyun.com/zh/model-studio/api-bailian-2023-12-29-deletecategory)
- [AddFile](../../raw/_short/api-bailian-2023-12-29-addfile-8c254b3500bc50bc.md) · [官网](https://help.aliyun.com/zh/model-studio/api-bailian-2023-12-29-addfile)
- [AddFilesFromAuthorizedOss](../../raw/_short/api-bailian-2023-12-29-addfilesfromauthorizedoss-879556d685a301b3.md) · [官网](https://help.aliyun.com/zh/model-studio/api-bailian-2023-12-29-addfilesfromauthorizedoss)
- [ListFile](../../raw/_short/api-bailian-2023-12-29-listfile-360209e3a2479f14.md) · [官网](https://help.aliyun.com/zh/model-studio/api-bailian-2023-12-29-listfile)
- [DescribeFile](../../raw/_short/api-bailian-2023-12-29-describefile-020886c28a208bf2.md) · [官网](https://help.aliyun.com/zh/model-studio/api-bailian-2023-12-29-describefile)
- [UpdateFileTag](../../raw/_short/api-bailian-2023-12-29-updatefiletag-f84d2af6a45d6553.md) · [官网](https://help.aliyun.com/zh/model-studio/api-bailian-2023-12-29-updatefiletag)
- [BatchUpdateFileTag](../../raw/_short/api-bailian-2023-12-29-batchupdatefiletag-34a8f009de66cb8b.md) · [官网](https://help.aliyun.com/zh/model-studio/api-bailian-2023-12-29-batchupdatefiletag)
- [DeleteFile](../../raw/_short/api-bailian-2023-12-29-deletefile-7e0409a458195fe2.md) · [官网](https://help.aliyun.com/zh/model-studio/api-bailian-2023-12-29-deletefile)
- [DeleteFiles](../../raw/_short/api-bailian-2023-12-29-deletefiles-96ef0815114e4e37.md) · [官网](https://help.aliyun.com/zh/model-studio/api-bailian-2023-12-29-deletefiles)
- [ApplyFileUploadLease](../../raw/_short/api-bailian-2023-12-29-applyfileuploadlease-39e8ca15e0e9561a.md) · [官网](https://help.aliyun.com/zh/model-studio/api-bailian-2023-12-29-applyfileuploadlease)
- [GetParseSettings - 获取类目解析设置](../../raw/_short/api-bailian-2023-12-29-getparsesettings-522514560c54f49f.md) · [官网](https://help.aliyun.com/zh/model-studio/api-bailian-2023-12-29-getparsesettings)
- [ChangeParseSetting](../../raw/_short/api-bailian-2023-12-29-changeparsesetting-59a7c69675f499ad.md) · [官网](https://help.aliyun.com/zh/model-studio/api-bailian-2023-12-29-changeparsesetting)
- [GetAvailableParserTypes - 获取文件支持的解析器类型](../../raw/_short/api-bailian-2023-12-29-getavailableparsertypes-09561c4e0fb505d5.md) · [官网](https://help.aliyun.com/zh/model-studio/api-bailian-2023-12-29-getavailableparsertypes)
- [AddTable](../../raw/_short/api-bailian-2023-12-29-addtable-6726351659db288d.md) · [官网](https://help.aliyun.com/zh/model-studio/api-bailian-2023-12-29-addtable)
- [UpdateTableFromAuthorizedOss](../../raw/_short/api-bailian-2023-12-29-updatetablefromauthorized-d7436828bcf51602.md) · [官网](https://help.aliyun.com/zh/model-studio/api-bailian-2023-12-29-updatetablefromauthorizedoss)
- [GetConnector](../../raw/_short/api-bailian-2023-12-29-getconnector-cb2e485a0efd52f7.md) · [官网](https://help.aliyun.com/zh/model-studio/api-bailian-2023-12-29-getconnector)
- [AddConnector](../../raw/_short/api-bailian-2023-12-29-addconnector-7a3c9650409710fe.md) · [官网](https://help.aliyun.com/zh/model-studio/api-bailian-2023-12-29-addconnector)
- [UpdateConnector](../../raw/_short/api-bailian-2023-12-29-updateconnector-6a24905a7d201597.md) · [官网](https://help.aliyun.com/zh/model-studio/api-bailian-2023-12-29-updateconnector)
- [知识库](../../raw/_short/api-bailian-2023-12-29-dir-knowledge-base-f6f202ad9694348f.md) · [官网](https://help.aliyun.com/zh/model-studio/api-bailian-2023-12-29-dir-knowledge-base)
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
- [ListChunks - 查询索引下的分片列表](../../raw/_short/api-bailian-2023-12-29-listchunks-30a6c87b93a583c6.md) · [官网](https://help.aliyun.com/zh/model-studio/api-bailian-2023-12-29-listchunks)
- [授权信息](../../raw/application-api-reference/application-component-api-reference/api-bailian-2023-12-29-ram.md) · [官网](https://help.aliyun.com/zh/model-studio/api-bailian-2023-12-29-ram)
- [UpdateChunk - 修改切片](../../raw/_short/api-bailian-2023-12-29-updatechunk-589b46fcc24261f8.md) · [官网](https://help.aliyun.com/zh/model-studio/api-bailian-2023-12-29-updatechunk)
- [DeleteIndex - 删除知识库](../../raw/_short/api-bailian-2023-12-29-deleteindex-500502bd6df1c49c.md) · [官网](https://help.aliyun.com/zh/model-studio/api-bailian-2023-12-29-deleteindex)
- [DeleteChunk - 删除切片](../../raw/_short/api-bailian-2023-12-29-deletechunk-d249422088735d90.md) · [官网](https://help.aliyun.com/zh/model-studio/api-bailian-2023-12-29-deletechunk)
- [GetIndexMonitor - 获取知识库监控数据](../../raw/_short/api-bailian-2023-12-29-getindexmonitor-3a609181d5c9c034.md) · [官网](https://help.aliyun.com/zh/model-studio/api-bailian-2023-12-29-getindexmonitor)
- [Prompt 模板](../../raw/_short/api-bailian-2023-12-29-dir-prompt-engineering-11ee962a5f5d5d1e.md) · [官网](https://help.aliyun.com/zh/model-studio/api-bailian-2023-12-29-dir-prompt-engineering)
- [GetPromptTemplate - 获取Prompt模板](../../raw/_short/api-bailian-2023-12-29-getprompttemplate-584c357dd7cb48d6.md) · [官网](https://help.aliyun.com/zh/model-studio/api-bailian-2023-12-29-getprompttemplate)
- [CreatePromptTemplate - 创建Prompt模板](../../raw/_short/api-bailian-2023-12-29-createprompttemplate-1194e536beb0529a.md) · [官网](https://help.aliyun.com/zh/model-studio/api-bailian-2023-12-29-createprompttemplate)
- [AddChunk - 新增切片](../../raw/_short/api-bailian-2023-12-29-addchunk-1607bcddf6713fd9.md) · [官网](https://help.aliyun.com/zh/model-studio/api-bailian-2023-12-29-addchunk)
- [UpdatePromptTemplate - 更新Prompt模板](../../raw/_short/api-bailian-2023-12-29-updateprompttemplate-519fb4af5ea50522.md) · [官网](https://help.aliyun.com/zh/model-studio/api-bailian-2023-12-29-updateprompttemplate)
- [DeletePromptTemplate - 删除Prompt模板](../../raw/_short/api-bailian-2023-12-29-deleteprompttemplate-b441fa1b9c777b81.md) · [官网](https://help.aliyun.com/zh/model-studio/api-bailian-2023-12-29-deleteprompttemplate)
- [ListPromptTemplates - 获取Prompt模板列表](../../raw/_short/api-bailian-2023-12-29-listprompttemplates-ab5ba5362e93cfcd.md) · [官网](https://help.aliyun.com/zh/model-studio/api-bailian-2023-12-29-listprompttemplates)
- [其他](../../raw/_short/api-bailian-2023-12-29-dir-others-b9c3a16db11771f5.md) · [官网](https://help.aliyun.com/zh/model-studio/api-bailian-2023-12-29-dir-others)
- [GetAlipayTransferStatus - 查询支付宝打赏状态](../../raw/_short/api-bailian-2023-12-29-getalipaytransferstatus-04aa88852762fd85.md) · [官网](https://help.aliyun.com/zh/model-studio/api-bailian-2023-12-29-getalipaytransferstatus)
- [版本说明](../../raw/application-api-reference/application-component-api-reference/api-bailian-2023-12-29-changeset.md) · [官网](https://help.aliyun.com/zh/model-studio/api-bailian-2023-12-29-changeset)
- [ApplyTempStorageLease - 申请临时文件上传许可](../../raw/_short/api-bailian-2023-12-29-applytempstoragelease-5a38ce0eefc66408.md) · [官网](https://help.aliyun.com/zh/model-studio/api-bailian-2023-12-29-applytempstoragelease)
- [GetAlipayUrl - 获取支付宝打赏URL](../../raw/_short/api-bailian-2023-12-29-getalipayurl-e6e9715d5164f74a.md) · [官网](https://help.aliyun.com/zh/model-studio/api-bailian-2023-12-29-getalipayurl)


