# application component api reference

百炼「应用组件」OpenAPI（产品代号 `bailian`，版本 `2023-12-29`）用于以编程方式管理**数据连接（原应用数据）**与**知识库（RAG 索引）**，覆盖类目/连接器/文件/表格的增删改查、知识库构建与追加、切片管理和检索。该套 API 采用 ROA 签名风格，鉴权使用阿里云 AccessKey（区别于模型调用使用的 DashScope API Key），所有操作均以业务空间（WorkspaceId）为作用域。本文汇总接入方式、接口清单、关键参数、限流与幂等约束，便于开发者快速集成。

## 1. 接入准备

### 1.1 签名与 SDK

- OpenAPI 采用 [ROA](https://help.aliyun.com/zh/sdk/product-overview/roa-mechanism) 签名风格，推荐直接使用官方多语言 SDK（`bailian?version=2023-12-29`），无需自行处理签名细节；自签名对接成本高（约 5 个工作日），建议先咨询技术支持。详见 [API概览](../../raw/application-api-reference/application-component-api-reference/api-bailian-2023-12-29-overview.md)。
- 调用前需准备 AccessKey。安全实践：不要使用主账号 AK，创建仅具备 API 访问权限的 RAM 用户，并按最小权限原则（PoLP）配置策略。
- 可在 OpenAPI Explorer 中在线调试并自动生成 SDK 代码示例。

### 1.2 服务接入点

| 地域 | 地域 ID | 公网接入地址 | VPC 接入地址 |
| --- | --- | --- | --- |
| 华北2（北京） | cn-beijing | bailian.cn-beijing.aliyuncs.com | bailian-vpc.cn-beijing.aliyuncs.com |
| 新加坡 | ap-southeast-1 | bailian.ap-southeast-1.aliyuncs.com | bailian-vpc.ap-southeast-1.aliyuncs.com |

来源：[服务接入点](../../raw/application-api-reference/application-component-api-reference/api-bailian-2023-12-29-endpoint.md)。

### 1.3 授权

- RAM 代码（RamCode）为 `sfm`，授权粒度为**操作级**，资源类型多为「全部资源 `*`」，即不支持资源级授权。策略结构见 [授权信息](../../raw/application-api-reference/application-component-api-reference/api-bailian-2023-12-29-ram.md)。
- RAM 用户调用需同时满足两点：① 获得百炼数据 API 权限（写操作用 `AliyunBailianDataFullAccess`；部分只读接口如 DescribeFile、GetParseSettings、GetIndexJobStatus 用 `AliyunBailianDataReadOnlyAccess` 亦可）；② **加入目标业务空间**。主账号默认有权限。
- 权限点命名与接口名基本一致（如 `sfm:AddFile`、`sfm:CreateIndex`、`sfm:Retrieve`），但存在例外，见第 6 节。

## 2. 接口能力总览

接口按两大目录组织：**数据连接（原应用数据）** 与 **知识库**（见 [API目录](../../raw/application-api-reference/application-component-api-reference/api-bailian-2023-12-29-dir.md)）。

### 2.1 数据连接（原应用数据）

| 分组 | 接口 | HTTP 方法与路径 |
| --- | --- | --- |
| 类目 | AddCategory | `POST /{WorkspaceId}/datacenter/category/` |
| 类目 | ListCategory | `POST /{WorkspaceId}/datacenter/categories` |
| 类目 | DeleteCategory | `DELETE /{WorkspaceId}/datacenter/category/{CategoryId}/` |
| 文件导入 | ApplyFileUploadLease | `POST /{WorkspaceId}/datacenter/category/{CategoryId}` |
| 文件导入 | AddFile | `PUT /{WorkspaceId}/datacenter/file` |
| 文件导入 | AddFilesFromAuthorizedOss | `POST /{WorkspaceId}/datacenter/file/fromoss` |
| 文件查询 | ListFile | `GET /{WorkspaceId}/datacenter/files` |
| 文件查询 | DescribeFile | `GET /{WorkspaceId}/datacenter/file/{FileId}/` |
| 文件标签 | UpdateFileTag | `PUT /{WorkspaceId}/datacenter/file/{FileId}` |
| 文件标签 | BatchUpdateFileTag | `PUT /{WorkspaceId}/datacenter/batchupdatetag` |
| 文件删除 | DeleteFile | `DELETE /{WorkspaceId}/datacenter/file/{FileId}/` |
| 文件删除 | DeleteFiles | `POST /{WorkspaceId}/datacenter/file/delete` |
| 解析设置 | GetParseSettings | `GET /{WorkspaceId}/datacenter/parser/settings` |
| 解析设置 | ChangeParseSetting | `PUT /{WorkspaceId}/datacenter/parser/settings` |
| 连接器 | AddConnector / GetConnector / UpdateConnector | `POST|GET /{WorkspaceId}/datacenter/connector`、`PUT .../connector/{ConnectorId}` |
| 表格 | AddTable | `POST /{WorkspaceId}/datacenter/table` |
| 表格 | UpdateTableFromAuthorizedOss | `PUT /{WorkspaceId}/datacenter/table/fromoss/{TableId}` |

完整列表见 [数据连接（原应用数据）](../../raw/_short/api-bailian-2023-12-29-dir-data-connection-origi-a1f7f2601bd6f7cf.md)。

### 2.2 知识库

| 分组 | 接口 | HTTP 方法与路径 |
| --- | --- | --- |
| 构建 | CreateIndex | `POST /{WorkspaceId}/index/create` |
| 构建 | SubmitIndexJob | `POST /{WorkspaceId}/index/submit_index_job` |
| 构建 | SubmitIndexAddDocumentsJob | `POST /{WorkspaceId}/index/...`（追加导入） |
| 构建 | GetIndexJobStatus | `GET /{WorkspaceId}/index/job/status` |
| 检索 | Retrieve | `POST /{WorkspaceId}/index/retrieve` |
| 管理 | UpdateIndex / DeleteIndex | `POST /{WorkspaceId}/index/update`、`.../index/delete` |
| 查询 | ListIndices | `GET /{WorkspaceId}/index/list_indices` |
| 文件 | ListIndexDocuments | `GET /{WorkspaceId}/index/list_index_documents` |
| 文件 | ListIndexFileDetails | `POST /{WorkspaceId}/index/list_index_file_detail` |
| 文件 | DeleteIndexDocument | `POST /{WorkspaceId}/index/delete_index_document` |
| 切片 | ListChunks | `POST /{WorkspaceId}/index/list_chunks` |
| 切片 | AddChunk / UpdateChunk / DeleteChunk | `POST /{WorkspaceId}/chunk/create|update|delete` |
| 监控 | GetIndexMonitor | `GET /{WorkspaceId}/rag/index/monitor` |

完整列表见 [知识库](../../raw/_short/api-bailian-2023-12-29-dir-knowledge-base-f6f202ad9694348f.md)。

### 2.3 支持的知识库类型与操作矩阵

CreateIndex 支持两类知识库：基于文档/图片/音视频的**非结构化知识库**，以及用于数据查询的**结构化知识库**（[CreateIndex - 创建知识库](../../raw/_short/api-bailian-2023-12-29-createindex-8bc613c75f8af371.md)）。不同类型对 API 的支持度不同：

| 操作 | document（文档搜索） | multimedia（音视频） | table（数据查询） | image（图片问答） |
| --- | --- | --- | --- | --- |
| SubmitIndexAddDocumentsJob | 支持 | 支持 | 不支持 | 不支持 |
| DeleteIndexDocument | 支持 | 支持 | 不支持（走控制台） | 不支持（走控制台） |
| ListChunks | 按文件查全部切片 | 按文件查全部切片 | 返回全部切片信息 | 返回全部切片信息 |
| AddChunk | 支持 | 不支持 | 仅数据源为表格连接器（excel）时支持 | 仅数据源为表格连接器（excel）时支持 |
| UpdateChunk | 支持 | 不支持 | 不支持 | 不支持 |

## 3. 关键参数

| 参数 | 说明 |
| --- | --- |
| `WorkspaceId` | 业务空间 ID（如 `llm-3z7uw7fwz0vxxxx`），几乎所有接口的路径参数。**2023-12-29 版本未提供枚举业务空间的 API**，需在控制台获取。 |
| `CategoryId` | 类目 ID，AddCategory 返回；每个业务空间最多 **500 个类目**。 |
| `FileId` | 文件 ID，AddFile 返回；也可在控制台「数据集 → 详情」复制。 |
| `ConnectorId` / `TableId` | 连接器实例 ID（`conn_xxx`）与表格 ID（`table_xxx`）。 |
| `IndexId` / `Id` / `PipelineId` | 均指知识库 ID，即 CreateIndex 返回的 `Data.Id`。不同接口字段名不统一：Index 系列多用 `IndexId`，UpdateIndex 用 `Id`，Chunk 系列用 `PipelineId`。 |
| `JobId` | SubmitIndexJob / SubmitIndexAddDocumentsJob 返回，用于 GetIndexJobStatus 轮询。 |
| `MaxResults` + `NextToken` | 游标分页（ListCategory、ListFile）：首页只传 `MaxResults`，后续页回传上次的 `NextToken`；`NextToken` 为空表示已取完。 |
| `PageNumber` + `PageSize` | 页码分页（ListIndices），起始页为 1。 |
| `FileIds` | DeleteFiles 批量删除，单次最多 **20 个**。 |
| `ChunkIds` | DeleteChunk 批量删除，单次最多 **10 个**。 |
| `tags` / `FileInfos` | BatchUpdateFileTag：单文件最多 **100 个标签**，标签字符总长 ≤ **700**；单标签 ≤ **32 字符**，支持 Unicode letter、`_`、`-`，不含空格；`UpdateMode` 控制覆盖/追加。 |
| `StartTimestamp` / `EndTimestamp` | GetIndexMonitor 查询区间，最大跨度 **30 天**，返回时间窗口粒度随区间动态调整。 |

## 4. 典型使用流程

### 4.1 文件入库 → 构建知识库 → 检索

1. **创建类目**：AddCategory（或 AddConnector 创建文件连接器）。
2. **申请上传租约**：ApplyFileUploadLease 获取临时上传凭证，将文件上传至百炼临时存储空间。租约也可用于智能体应用会话交互文件（[ApplyFileUploadLease](../../raw/_short/api-bailian-2023-12-29-applyfileuploadlease-39e8ca15e0e9561a.md)）。
3. **导入数据连接**：AddFile（从临时空间导入）或 AddFilesFromAuthorizedOss（从已授权 OSS 批量导入）。
4. **等待解析完成**：DescribeFile / ListFile 查询状态，必要时用 ChangeParseSetting 调整解析器（如 `.pdf` 用大模型文档解析、`.jpg` 用 Qwen VL 解析）。
5. **创建知识库**：CreateIndex 仅**初始化作业**，必须再调用 SubmitIndexJob 才会真正构建，否则得到空知识库。
6. **轮询任务**：GetIndexJobStatus 查询状态，建议间隔 ≥ 5 秒；高峰期构建可能耗时数小时，任务完成前不要重复提交。
7. **使用知识库**：在应用管理中关联同业务空间的智能体应用，或在应用调用时通过 `rag_options` 传入 IndexId；也可脱离应用直接调用 Retrieve 检索（[SubmitIndexJob - 提交知识库创建任务](../../raw/_short/api-bailian-2023-12-29-submitindexjob-63b38294171880d4.md)）。

### 4.2 增量更新

- 追加文件：先 AddFile 上传解析，再 SubmitIndexAddDocumentsJob 追加导入，用 GetIndexJobStatus 查看返回的 `Documents` 判断每个文件是否导入成功。
- 表格更新：UpdateTableFromAuthorizedOss 用已授权 OSS 文件更新表格连接器中的表。
- 切片级修正：ListChunks 定位 → UpdateChunk 修改 `content`/`title` 及是否参与检索 → AddChunk 补充 → DeleteChunk 移除。切片更新/删除通常立即生效，高峰期有秒级延迟。

### 4.3 从 OSS 导入的前置条件

- OSS Bucket 必须与百炼**同属一个主账号**，并完成导入授权配置。
- **不支持**归档、冷归档、深度冷归档存储类型；支持内容加密 Bucket；支持私有/公共读/公共读写。
- 若开启 Referer 防盗链，需将 `*.console.aliyun.com` 加入白名单 Referer。

详见 [AddFilesFromAuthorizedOss](../../raw/_short/api-bailian-2023-12-29-addfilesfromauthorizedoss-879556d685a301b3.md)。

## 5. 限流与幂等性

### 5.1 限流阈值（按接口）

| 阈值 | 接口 |
| --- | --- |
| 5 次/秒 | AddCategory、ListCategory、DeleteCategory、ListFile、UpdateFileTag、AddFilesFromAuthorizedOss、UpdateTableFromAuthorizedOss、AddConnector、GetConnector、UpdateConnector |
| 10 次/秒 | ApplyFileUploadLease、AddFile、DescribeFile、DeleteFile、DeleteFiles、GetParseSettings、ChangeParseSetting、AddTable、CreateIndex、SubmitIndexJob、SubmitIndexAddDocumentsJob、DeleteIndexDocument、ListIndices、DeleteIndex、ListChunks、AddChunk、UpdateChunk、DeleteChunk |
| 15 次/秒 | ListIndexDocuments |
| 建议 ≥ 5 秒/次 | GetIndexJobStatus（轮询） |

触发限流后应退避重试，不要立即重发。

### 5.2 幂等性

- **不具备幂等性**（重复调用会产生重复资源/任务）：AddCategory、ApplyFileUploadLease、AddFile、AddFilesFromAuthorizedOss、AddTable、UpdateTableFromAuthorizedOss、AddConnector、UpdateConnector、ChangeParseSetting、CreateIndex、SubmitIndexJob、SubmitIndexAddDocumentsJob。
  - CreateIndex 重复调用可能创建多个同名知识库，建议「先查询（ListIndices）、后创建」实现业务幂等。
- **具备幂等性**：ListCategory、DeleteCategory、ListFile、DescribeFile、DeleteFile、DeleteFiles、GetParseSettings、GetConnector、GetIndexJobStatus、Retrieve、UpdateIndex、DeleteIndex、ListIndices、ListIndexDocuments、ListIndexFileDetails、DeleteIndexDocument、ListChunks、AddChunk、UpdateChunk、DeleteChunk、GetIndexMonitor。

## 6. 限制与注意事项

### 6.1 数据删除的边界

- DeleteFile / DeleteFiles 只删除**数据集**中的文件，**不影响已构建的知识库**；要删知识库中的文件请用 DeleteIndexDocument。反之，DeleteIndexDocument 不会删除数据集中的文档，DeleteIndex 也不会删除应用数据中的文件。
- DeleteFile / DeleteFiles 仅能删除状态为 `PARSE_FAILED` 或 `PARSE_SUCCESS` 的文件；DeleteIndexDocument 仅能删除状态为 `INSERT_ERROR` 或 `FINISH` 的文件。
- DeleteIndex 前若知识库正被应用关联，需先在**控制台**解除关联（当前无 API 支持）。
- DeleteCategory、DeleteIndex、DeleteIndexDocument、DeleteChunk 均为**不可逆硬删除**，切片删除后无法恢复且不再被召回。

### 6.2 文档间的不一致与过时信息

> **注意**：[AddCategory](../../raw/_short/api-bailian-2023-12-29-addcategory-e2fe0e0435ed504e.md)、ListCategory、DeleteFile 等文档仍写「API 不支持新增/查询/删除数据表，请到控制台操作」，但目录中已存在 [AddTable](../../raw/_short/api-bailian-2023-12-29-addtable-6726351659db288d.md) 与 UpdateTableFromAuthorizedOss 等表格接口。这些「不支持」表述属于旧版遗留说明，实际能力以最新接口文档与 OpenAPI Explorer 为准；数据表的**删除**目前确实仍需控制台操作。

> **注意**：GetIndexJobStatus 文档建议「调用间隔 5 秒以上」，而 [SubmitIndexAddDocumentsJob](../../raw/_short/api-bailian-2023-12-29-submitindexadddocumentsjo-ec4f5cf285e2c447.md) 中写「频率请勿高于 20 次/分钟」（约 3 秒一次）。两处口径不一致，建议按更保守的 **≥ 5 秒/次** 实现轮询。

> **注意**：权限点命名存在不一致：ListIndexDocuments 文档标注权限点为 `sfm:ListIndexFiles`，而 [ListIndexFileDetails](../../raw/_short/api-bailian-2023-12-29-listindexfiledetails-0e2036d0ef0d8fe8.md) 标注为 `sfm:ListIndexFileDetails`；AddChunk / ListChunks 均写 `sfm:ChunkList`；[AddConnector](../../raw/_short/api-bailian-2023-12-29-addconnector-7a3c9650409710fe.md) 的接口说明写「已包括 sfm:AddCategory 权限点」但授权表为 `sfm:AddConnector`。自定义 RAM 策略时建议直接使用 `AliyunBailianDataFullAccess`，或同时授予上述相关权限点，避免遗漏。

> **注意**：BatchUpdateFileTag、DeleteFiles、UpdateConnector、UpdateTableFromAuthorizedOss、AddChunk 的「授权信息」章节显示「当前 API 暂无授权信息透出」，但接口说明中仍要求 `AliyunBailianDataFullAccess`。这是文档透出缺失，不代表免鉴权。

> **注意**：知识库 ID 的字段名在不同接口中不统一（`IndexId` / `Id` / `PipelineId`），三者含义相同，均为 CreateIndex 返回的 `Data.Id`。切片类接口（AddChunk/UpdateChunk/DeleteChunk）使用 `PipelineId`，请勿误填 DashScope 侧的其他 ID。另外 GetParseSettings 将 `WorkspaceId`、`CategoryId` 标为「否」（非必填），与同类接口的必填约定不一致，实际调用建议显式传入。

> **注意**：[Retrieve - 检索知识库](../../raw/_short/api-bailian-2023-12-29-retrieve-c8e6b8d718a30a84.md) 描述的是 OpenAPI 路径 `POST /{WorkspaceId}/index/retrieve`，使用 **AccessKey** 鉴权；Spring AI Alibaba 走的是 DashScope Pipeline Retrieve 路径，使用 **API Key**，两者请求语法与鉴权方式不同，不可混用。

### 6.3 其他工程建议

- **版本变更**：CreateIndex 于 2025-12-03、Retrieve 于 2024-07-23 发生过请求参数变更，升级 SDK 或自签名对接前请核对 [版本说明](../../raw/application-api-reference/application-component-api-reference/api-bailian-2023-12-29-changeset.md)。
- **超时与重试**：Retrieve 包含复杂检索匹配，响应时间可能较长，需合理设置超时与重试策略；构建类任务为异步长耗时作业，务必用 JobId 轮询而非同步等待。
- **业务空间隔离**：知识库与关联的智能体应用必须位于同一业务空间；跨空间调用会失败。
- **错误处理**：响应体统一包含 `RequestId`、`Code`、`Message`、`Data`，失败时按 `Code`（如 `Index.Forbidden`）与 `Message` 定位问题，并保留 `RequestId` 便于工单排查。

## 来源文档

- [API概览](../../raw/application-api-reference/application-component-api-reference/api-bailian-2023-12-29-overview.md) · [官网](https://help.aliyun.com/zh/model-studio/api-bailian-2023-12-29-overview)
- [应用组件](../../raw/application-api-reference/application-component-api-reference.md) · [官网](https://help.aliyun.com/zh/model-studio/application-component-api-reference)
- [服务接入点](../../raw/application-api-reference/application-component-api-reference/api-bailian-2023-12-29-endpoint.md) · [官网](https://help.aliyun.com/zh/model-studio/api-bailian-2023-12-29-endpoint)
- [授权信息](../../raw/application-api-reference/application-component-api-reference/api-bailian-2023-12-29-ram.md) · [官网](https://help.aliyun.com/zh/model-studio/api-bailian-2023-12-29-ram)
- [数据连接（原应用数据）](../../raw/_short/api-bailian-2023-12-29-dir-data-connection-origi-a1f7f2601bd6f7cf.md) · [官网](https://help.aliyun.com/zh/model-studio/api-bailian-2023-12-29-dir-data-connection-original-application-data)
- [API目录](../../raw/application-api-reference/application-component-api-reference/api-bailian-2023-12-29-dir.md) · [官网](https://help.aliyun.com/zh/model-studio/api-bailian-2023-12-29-dir)
- [AddCategory](../../raw/_short/api-bailian-2023-12-29-addcategory-e2fe0e0435ed504e.md) · [官网](https://help.aliyun.com/zh/model-studio/api-bailian-2023-12-29-addcategory)
- [ListCategory](../../raw/_short/api-bailian-2023-12-29-listcategory-2521532ef3e828b3.md) · [官网](https://help.aliyun.com/zh/model-studio/api-bailian-2023-12-29-listcategory)
- [DeleteCategory - 删除类目](../../raw/_short/api-bailian-2023-12-29-deletecategory-9838436bd2db3113.md) · [官网](https://help.aliyun.com/zh/model-studio/api-bailian-2023-12-29-deletecategory)
- [AddFile](../../raw/_short/api-bailian-2023-12-29-addfile-8c254b3500bc50bc.md) · [官网](https://help.aliyun.com/zh/model-studio/api-bailian-2023-12-29-addfile)
- [ApplyFileUploadLease](../../raw/_short/api-bailian-2023-12-29-applyfileuploadlease-39e8ca15e0e9561a.md) · [官网](https://help.aliyun.com/zh/model-studio/api-bailian-2023-12-29-applyfileuploadlease)
- [AddFilesFromAuthorizedOss](../../raw/_short/api-bailian-2023-12-29-addfilesfromauthorizedoss-879556d685a301b3.md) · [官网](https://help.aliyun.com/zh/model-studio/api-bailian-2023-12-29-addfilesfromauthorizedoss)
- [ListFile](../../raw/_short/api-bailian-2023-12-29-listfile-360209e3a2479f14.md) · [官网](https://help.aliyun.com/zh/model-studio/api-bailian-2023-12-29-listfile)
- [DescribeFile](../../raw/_short/api-bailian-2023-12-29-describefile-020886c28a208bf2.md) · [官网](https://help.aliyun.com/zh/model-studio/api-bailian-2023-12-29-describefile)
- [UpdateFileTag](../../raw/_short/api-bailian-2023-12-29-updatefiletag-f84d2af6a45d6553.md) · [官网](https://help.aliyun.com/zh/model-studio/api-bailian-2023-12-29-updatefiletag)
- [DeleteFile](../../raw/_short/api-bailian-2023-12-29-deletefile-7e0409a458195fe2.md) · [官网](https://help.aliyun.com/zh/model-studio/api-bailian-2023-12-29-deletefile)
- [BatchUpdateFileTag](../../raw/_short/api-bailian-2023-12-29-batchupdatefiletag-34a8f009de66cb8b.md) · [官网](https://help.aliyun.com/zh/model-studio/api-bailian-2023-12-29-batchupdatefiletag)
- [DeleteFiles](../../raw/_short/api-bailian-2023-12-29-deletefiles-96ef0815114e4e37.md) · [官网](https://help.aliyun.com/zh/model-studio/api-bailian-2023-12-29-deletefiles)
- [GetParseSettings - 获取类目解析设置](../../raw/_short/api-bailian-2023-12-29-getparsesettings-522514560c54f49f.md) · [官网](https://help.aliyun.com/zh/model-studio/api-bailian-2023-12-29-getparsesettings)
- [AddTable](../../raw/_short/api-bailian-2023-12-29-addtable-6726351659db288d.md) · [官网](https://help.aliyun.com/zh/model-studio/api-bailian-2023-12-29-addtable)
- [UpdateTableFromAuthorizedOss](../../raw/_short/api-bailian-2023-12-29-updatetablefromauthorized-d7436828bcf51602.md) · [官网](https://help.aliyun.com/zh/model-studio/api-bailian-2023-12-29-updatetablefromauthorizedoss)
- [AddConnector](../../raw/_short/api-bailian-2023-12-29-addconnector-7a3c9650409710fe.md) · [官网](https://help.aliyun.com/zh/model-studio/api-bailian-2023-12-29-addconnector)
- [GetConnector](../../raw/_short/api-bailian-2023-12-29-getconnector-cb2e485a0efd52f7.md) · [官网](https://help.aliyun.com/zh/model-studio/api-bailian-2023-12-29-getconnector)
- [UpdateConnector](../../raw/_short/api-bailian-2023-12-29-updateconnector-6a24905a7d201597.md) · [官网](https://help.aliyun.com/zh/model-studio/api-bailian-2023-12-29-updateconnector)
- [知识库](../../raw/_short/api-bailian-2023-12-29-dir-knowledge-base-f6f202ad9694348f.md) · [官网](https://help.aliyun.com/zh/model-studio/api-bailian-2023-12-29-dir-knowledge-base)
- [CreateIndex - 创建知识库](../../raw/_short/api-bailian-2023-12-29-createindex-8bc613c75f8af371.md) · [官网](https://help.aliyun.com/zh/model-studio/api-bailian-2023-12-29-createindex)
- [GetIndexJobStatus - 查询知识库创建或追加任务状态](../../raw/_short/api-bailian-2023-12-29-getindexjobstatus-1e88b6ccfffe0fe4.md) · [官网](https://help.aliyun.com/zh/model-studio/api-bailian-2023-12-29-getindexjobstatus)
- [SubmitIndexJob - 提交知识库创建任务](../../raw/_short/api-bailian-2023-12-29-submitindexjob-63b38294171880d4.md) · [官网](https://help.aliyun.com/zh/model-studio/api-bailian-2023-12-29-submitindexjob)
- [SubmitIndexAddDocumentsJob - 提交知识库文件追加任务](../../raw/_short/api-bailian-2023-12-29-submitindexadddocumentsjo-ec4f5cf285e2c447.md) · [官网](https://help.aliyun.com/zh/model-studio/api-bailian-2023-12-29-submitindexadddocumentsjob)
- [ChangeParseSetting](../../raw/_short/api-bailian-2023-12-29-changeparsesetting-59a7c69675f499ad.md) · [官网](https://help.aliyun.com/zh/model-studio/api-bailian-2023-12-29-changeparsesetting)
- [Retrieve - 检索知识库](../../raw/_short/api-bailian-2023-12-29-retrieve-c8e6b8d718a30a84.md) · [官网](https://help.aliyun.com/zh/model-studio/api-bailian-2023-12-29-retrieve)
- [ListIndexDocuments - 查询知识库文件列表](../../raw/_short/api-bailian-2023-12-29-listindexdocuments-9f0db0388c421903.md) · [官网](https://help.aliyun.com/zh/model-studio/api-bailian-2023-12-29-listindexdocuments)
- [UpdateIndex - 更新知识库](../../raw/_short/api-bailian-2023-12-29-updateindex-551997e1d335e340.md) · [官网](https://help.aliyun.com/zh/model-studio/api-bailian-2023-12-29-updateindex)
- [DeleteIndexDocument - 删除知识库下的文件](../../raw/_short/api-bailian-2023-12-29-deleteindexdocument-0792a83f5a741348.md) · [官网](https://help.aliyun.com/zh/model-studio/api-bailian-2023-12-29-deleteindexdocument)
- [ListIndices - 查询知识库列表](../../raw/_short/api-bailian-2023-12-29-listindices-c555173be752eaaf.md) · [官网](https://help.aliyun.com/zh/model-studio/api-bailian-2023-12-29-listindices)
- [DeleteIndex - 删除知识库](../../raw/_short/api-bailian-2023-12-29-deleteindex-500502bd6df1c49c.md) · [官网](https://help.aliyun.com/zh/model-studio/api-bailian-2023-12-29-deleteindex)
- [ListChunks - 查询索引下的分片列表](../../raw/_short/api-bailian-2023-12-29-listchunks-30a6c87b93a583c6.md) · [官网](https://help.aliyun.com/zh/model-studio/api-bailian-2023-12-29-listchunks)
- [AddChunk - 新增切片](../../raw/_short/api-bailian-2023-12-29-addchunk-1607bcddf6713fd9.md) · [官网](https://help.aliyun.com/zh/model-studio/api-bailian-2023-12-29-addchunk)
- [UpdateChunk - 修改切片](../../raw/_short/api-bailian-2023-12-29-updatechunk-589b46fcc24261f8.md) · [官网](https://help.aliyun.com/zh/model-studio/api-bailian-2023-12-29-updatechunk)
- [DeleteChunk - 删除切片](../../raw/_short/api-bailian-2023-12-29-deletechunk-d249422088735d90.md) · [官网](https://help.aliyun.com/zh/model-studio/api-bailian-2023-12-29-deletechunk)
- [GetIndexMonitor - 获取知识库监控数据](../../raw/_short/api-bailian-2023-12-29-getindexmonitor-3a609181d5c9c034.md) · [官网](https://help.aliyun.com/zh/model-studio/api-bailian-2023-12-29-getindexmonitor)
- [版本说明](../../raw/application-api-reference/application-component-api-reference/api-bailian-2023-12-29-changeset.md) · [官网](https://help.aliyun.com/zh/model-studio/api-bailian-2023-12-29-changeset)
- [ListIndexFileDetails - 查询知识库文件详情](../../raw/_short/api-bailian-2023-12-29-listindexfiledetails-0e2036d0ef0d8fe8.md) · [官网](https://help.aliyun.com/zh/model-studio/api-bailian-2023-12-29-listindexfiledetails)
- [GetAvailableParserTypes - 获取文件支持的解析器类型](../../raw/_short/api-bailian-2023-12-29-getavailableparsertypes-09561c4e0fb505d5.md) · [官网](https://help.aliyun.com/zh/model-studio/api-bailian-2023-12-29-getavailableparsertypes)


