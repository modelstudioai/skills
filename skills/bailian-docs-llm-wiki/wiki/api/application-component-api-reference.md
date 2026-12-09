# application component api reference

百炼应用组件 API（产品代码 `bailian/2023-12-29`）提供对数据连接、知识库和 Prompt 模板的编程管理能力，采用 ROA 签名风格。开发者可通过官方多语言 SDK 调用，也可基于 AccessKey 自签名对接。本文汇总各模块的核心接口、关键参数、调用方式及限制事项。

## 服务接入点与认证

API 当前支持以下地域：

| 地域 | 地域 ID | 公网地址 | VPC 地址 |
|------|---------|----------|----------|
| 华北2（北京） | cn-beijing | bailian.cn-beijing.aliyuncs.com | bailian-vpc.cn-beijing.aliyuncs.com |
| 新加坡 | ap-southeast-1 | bailian.ap-southeast-1.aliyuncs.com | bailian-vpc.ap-southeast-1.aliyuncs.com |

详见 [服务接入点](../../raw/application-api-reference/application-component-api-reference/api-bailian-2023-12-29-endpoint.md)。

**认证要求：**
- 使用阿里云 AccessKey 进行身份验证，建议创建 RAM 用户并按最小权限原则配置策略。
- RAM 用户需获取 `AliyunBailianDataFullAccess`（写操作）或 `AliyunBailianDataReadOnlyAccess`（只读操作）权限，并加入目标业务空间。
- RAM 授权粒度为操作级，RamCode 为 `sfm`。详见 [授权信息](../../raw/application-api-reference/application-component-api-reference/api-bailian-2023-12-29-ram.md)。

> **注意**：强烈建议使用最新版[阿里云百炼 SDK](https://api.aliyun.com/api-tools/sdk/bailian?version=2023-12-29) 调用接口，SDK 已封装签名逻辑。自签名对接复杂度高（约 5 个工作日），如需自签名请先联系技术支持（钉钉群：147535001692）。

## 数据连接（原应用数据）

数据连接模块管理文件和类目的生命周期，包括上传、查询、标签管理和解析配置。完整接口列表见 [数据连接（原应用数据）](../../raw/_short/api-bailian-2023-12-29-dir-data-connection-origi-a1f7f2601bd6f7cf.md)。

### 类目管理

| 接口 | 方法 | 路径 | 说明 | 限流 |
|------|------|------|------|------|
| AddCategory | POST | `/{WorkspaceId}/datacenter/category/` | 创建类目，每空间上限 500 个 | 5 次/秒 |
| ListCategory | POST | `/{WorkspaceId}/datacenter/categories` | 分页查询类目列表 | 5 次/秒 |
| DeleteCategory | DELETE | `/{WorkspaceId}/datacenter/category/{CategoryId}/` | 永久删除类目 | 5 次/秒 |

### 文件管理

| 接口 | 方法 | 路径 | 说明 | 限流 |
|------|------|------|------|------|
| ApplyFileUploadLease | POST | `/{WorkspaceId}/datacenter/category/{CategoryId}` | 获取上传租约 | 10 次/秒 |
| AddFile | PUT | `/{WorkspaceId}/datacenter/file` | 将临时存储文件导入数据连接 | 10 次/秒 |
| AddFilesFromAuthorizedOss | POST | `/{WorkspaceId}/datacenter/file/fromoss` | 从已授权 OSS Bucket 导入文件 | 5 次/秒 |
| ListFile | GET | `/{WorkspaceId}/datacenter/files` | 分页查询文件列表 | 5 次/秒 |
| DescribeFile | GET | `/{WorkspaceId}/datacenter/file/{FileId}/` | 查询文件详情 | 10 次/秒 |
| UpdateFileTag | PUT | `/{WorkspaceId}/datacenter/file/{FileId}` | 更新单文件标签 | 5 次/秒 |
| BatchUpdateFileTag | PUT | `/{WorkspaceId}/datacenter/batchupdatetag` | 批量更新文件标签 | — |
| DeleteFile | DELETE | `/{WorkspaceId}/datacenter/file/{FileId}/` | 删除单个文件 | 10 次/秒 |
| DeleteFiles | POST | `/{WorkspaceId}/datacenter/file/delete` | 批量删除文件（单次最多 20 个） | 10 次/秒 |

**文件上传流程：** 先调用 `ApplyFileUploadLease` 获取上传凭证 → 上传文件至临时存储 → 调用 `AddFile` 完成导入。

**关键限制：**
- DeleteFile / DeleteFiles 仅能删除状态为 `PARSE_FAILED` 或 `PARSE_SUCCESS` 的文件。
- 删除数据连接中的文件**不会**影响已构建的知识库；删除知识库文件需调用 `DeleteIndexDocument`。
- 不支持通过 API 新增或删除数据表，需在控制台操作。
- 从 OSS 导入时，Bucket 须与百炼同属一个主账号，不支持归档/冷归档/深度冷归档存储类型。

### 连接器与表格管理

| 接口 | 方法 | 路径 | 说明 |
|------|------|------|------|
| AddConnector | POST | `/{WorkspaceId}/datacenter/connector` | 创建连接器（当前仅支持文件类型） |
| GetConnector | GET | `/{WorkspaceId}/datacenter/connector` | 获取连接器信息 |
| UpdateConnector | PUT | `/{WorkspaceId}/datacenter/connector/{ConnectorId}` | 编辑连接器 |
| AddTable | POST | `/{WorkspaceId}/datacenter/table` | 为表格连接器添加表格 |
| UpdateTableFromAuthorizedOss | PUT | `/{WorkspaceId}/datacenter/table/fromoss/{TableId}` | 从 OSS 更新表格数据 |

### 解析配置

| 接口 | 方法 | 路径 | 说明 |
|------|------|------|------|
| GetParseSettings | GET | `/{WorkspaceId}/datacenter/parser/settings` | 查询类目解析设置 |
| GetAvailableParserTypes | GET | `/{WorkspaceId}/datacenter/parser/parsertype` | 获取文件支持的解析器类型 |
| ChangeParseSetting | PUT | `/{WorkspaceId}/datacenter/parser/settings` | 配置文件类型的解析方式 |

## 知识库

知识库模块覆盖创建、检索、文件管理、切片操作和监控。完整接口列表见 [知识库](../../raw/_short/api-bailian-2023-12-29-dir-knowledge-base-f6f202ad9694348f.md)。

### 知识库生命周期

| 接口 | 方法 | 路径 | 说明 | 限流 |
|------|------|------|------|------|
| CreateIndex | POST | `/{WorkspaceId}/index/create` | 初始化知识库（非结构化/结构化） | 10 次/秒 |
| SubmitIndexJob | POST | `/{WorkspaceId}/index/submit_index_job` | 提交创建任务，完成知识库构建 | 10 次/秒 |
| SubmitIndexAddDocumentsJob | POST | `/{WorkspaceId}/index/add_documents_to_in...` | 追加已解析文件到知识库 | 10 次/秒 |
| GetIndexJobStatus | GET | `/{WorkspaceId}/index/job/status` | 查询创建/追加任务状态 | 建议间隔 ≥5 秒 |
| UpdateIndex | POST | `/{WorkspaceId}/index/update` | 更新知识库配置 | — |
| DeleteIndex | POST | `/{WorkspaceId}/index/delete` | 永久删除知识库 | 10 次/秒 |
| ListIndices | GET | `/{WorkspaceId}/index/list_indices` | 分页查询知识库列表 | 10 次/秒 |

**创建知识库的标准流程：**

```
CreateIndex → 获取 IndexId → SubmitIndexJob → 轮询 GetIndexJobStatus 直到完成
```

> **注意**：`CreateIndex` 仅初始化作业，**必须**随后调用 `SubmitIndexJob` 才能完成创建，否则得到空知识库。任务执行高峰期可能耗时数小时，请勿重复提交。

### 知识库文件与检索

| 接口 | 方法 | 路径 | 说明 |
|------|------|------|------|
| ListIndexDocuments | GET | `/{WorkspaceId}/index/list_index_documents` | 查询知识库文件概要（限流 15 次/秒） |
| ListIndexFileDetails | POST | `/{WorkspaceId}/index/list_index_file_detail` | 查询知识库文件详情 |
| DeleteIndexDocument | POST | `/{WorkspaceId}/index/delete_index_document` | 删除知识库中的文件（不可逆） |
| Retrieve | POST | `/{WorkspaceId}/index/retrieve` | 检索知识库内容 |

**Retrieve 接口注意事项：**
- 响应时间可能较长，需合理设置超时与重试策略。
- 本接口使用 OpenAPI + AccessKey 认证；Spring AI Alibaba 框架使用的是 DashScope Pipeline Retrieve 路径 + API Key，两者不同。

### 切片（Chunk）管理

| 接口 | 方法 | 路径 | 适用知识库类型 |
|------|------|------|---------------|
| ListChunks | POST | `/{WorkspaceId}/index/list_chunks` | 全部类型 |
| AddChunk | POST | `/{WorkspaceId}/chunk/create` | document / table / image（不支持 multimedia） |
| UpdateChunk | POST | `/{WorkspaceId}/chunk/update` | 仅 document 类型 |
| DeleteChunk | — | — | — |

> **注意**：`UpdateChunk` 仅支持文档搜索类知识库，不支持数据查询和图片问答类。`AddChunk` 对 table/image 类型仅在数据源为表格连接器（excel）时生效。

### 监控

`GetIndexMonitor`（GET `/{WorkspaceId}/rag/index/monitor`）返回存储用量和检索 QPS 指标，查询时间范围最大 30 天，时间窗口粒度根据范围动态调整。

## Prompt 模板

Prompt 模板模块提供模板的 CRUD 操作，详见 [Prompt 模板](../../raw/_short/api-bailian-2023-12-29-dir-prompt-engineering-11ee962a5f5d5d1e.md)。

| 接口 | 方法 | 路径 |
|------|------|------|
| CreatePromptTemplate | POST | `/{workspaceId}/promptTemplates` |
| GetPromptTemplate | — | — |
| UpdatePromptTemplate | — | — |
| DeletePromptTemplate | — | — |
| ListPromptTemplates | — | — |

**CreatePromptTemplate 请求体示例：**

```json
{
  "name": "小红书文案助手",
  "content": "请写一篇小红书种草笔记，增加丰富的emoji元素，结尾作总结，并加上相关标签。主题为：${theme}"
}
```

模板内容中使用 `${变量名}` 定义占位符。当前不支持文生图 Prompt 模板的创建。

## 通用参数与约定

### 路径参数

几乎所有接口都需要 `WorkspaceId`（业务空间 ID），格式如 `llm-3z7uw7fwz0vxxxx`，在百炼控制台获取。当前版本未提供枚举业务空间的 API。

### 分页机制

列表类接口（ListCategory、ListFile 等）使用 Token 分页：
- 首次请求设置 `MaxResults` 限制返回条目数。
- 后续请求传入上次返回的 `NextToken`；`NextToken` 为空表示已全部返回。

ListIndices 使用传统页码分页（`PageNumber` + `PageSize`）。

### 幂等性

| 幂等（可安全重试） | 非幂等（需防重复） |
|-------------------|-------------------|
| ListCategory, ListFile, DescribeFile, DeleteCategory, DeleteFile, DeleteFiles, GetIndexJobStatus, ListIndices, DeleteIndex, DeleteIndexDocument, UpdateIndex, Retrieve, UpdateChunk, ListChunks | AddCategory, AddFile, ApplyFileUploadLease, AddFilesFromAuthorizedOss, CreateIndex, SubmitIndexJob, SubmitIndexAddDocumentsJob, AddConnector, AddTable, ChangeParseSetting |

### 标签约束（BatchUpdateFileTag）

- 每个文件最多 100 个标签，所有标签字符长度总和 ≤ 700。
- 单个标签最多 32 个字符，支持中英文、数字、下划线、中划线，不能包含空格。

## 限制与注意事项汇总

1. **类目上限**：每个业务空间最多 500 个类目。
2. **批量删除上限**：`DeleteFiles` 单次最多 20 个文件。
3. **文件删除前置条件**：仅 `PARSE_FAILED` / `PARSE_SUCCESS` 状态可删除。
4. **知识库删除前置条件**：被应用关联的知识库需先在控制台解除关联。
5. **数据表操作**：新增/删除数据表不支持 API，需通过控制台。
6. **OSS 导入限制**：不支持归档类存储；开启 Referer 防盗链需白名单 `*.console.aliyun.com`。
7. **GetIndexJobStatus 轮询频率**：建议 ≥ 5 秒间隔，追加任务场景下不高于 20 次/分钟。
8. **监控查询范围**：`GetIndexMonitor` 最大跨度 30 天。

## 来源文档

- [应用组件](../../raw/application-api-reference/application-component-api-reference.md) · [官网](https://help.aliyun.com/zh/model-studio/application-component-api-reference)
- [API概览](../../raw/application-api-reference/application-component-api-reference/api-bailian-2023-12-29-overview.md) · [官网](https://help.aliyun.com/zh/model-studio/api-bailian-2023-12-29-overview)
- [服务接入点](../../raw/application-api-reference/application-component-api-reference/api-bailian-2023-12-29-endpoint.md) · [官网](https://help.aliyun.com/zh/model-studio/api-bailian-2023-12-29-endpoint)
- [授权信息](../../raw/application-api-reference/application-component-api-reference/api-bailian-2023-12-29-ram.md) · [官网](https://help.aliyun.com/zh/model-studio/api-bailian-2023-12-29-ram)
- [API目录](../../raw/application-api-reference/application-component-api-reference/api-bailian-2023-12-29-dir.md) · [官网](https://help.aliyun.com/zh/model-studio/api-bailian-2023-12-29-dir)
- [数据连接（原应用数据）](../../raw/_short/api-bailian-2023-12-29-dir-data-connection-origi-a1f7f2601bd6f7cf.md) · [官网](https://help.aliyun.com/zh/model-studio/api-bailian-2023-12-29-dir-data-connection-original-application-data)
- [AddCategory](../../raw/_short/api-bailian-2023-12-29-addcategory-e2fe0e0435ed504e.md) · [官网](https://help.aliyun.com/zh/model-studio/api-bailian-2023-12-29-addcategory)
- [ListCategory](../../raw/_short/api-bailian-2023-12-29-listcategory-2521532ef3e828b3.md) · [官网](https://help.aliyun.com/zh/model-studio/api-bailian-2023-12-29-listcategory)
- [DeleteCategory - 删除类目](../../raw/_short/api-bailian-2023-12-29-deletecategory-9838436bd2db3113.md) · [官网](https://help.aliyun.com/zh/model-studio/api-bailian-2023-12-29-deletecategory)
- [AddFile](../../raw/_short/api-bailian-2023-12-29-addfile-8c254b3500bc50bc.md) · [官网](https://help.aliyun.com/zh/model-studio/api-bailian-2023-12-29-addfile)
- [AddFilesFromAuthorizedOss](../../raw/_short/api-bailian-2023-12-29-addfilesfromauthorizedoss-879556d685a301b3.md) · [官网](https://help.aliyun.com/zh/model-studio/api-bailian-2023-12-29-addfilesfromauthorizedoss)
- [ListFile](../../raw/_short/api-bailian-2023-12-29-listfile-360209e3a2479f14.md) · [官网](https://help.aliyun.com/zh/model-studio/api-bailian-2023-12-29-listfile)
- [ApplyFileUploadLease](../../raw/_short/api-bailian-2023-12-29-applyfileuploadlease-39e8ca15e0e9561a.md) · [官网](https://help.aliyun.com/zh/model-studio/api-bailian-2023-12-29-applyfileuploadlease)
- [DescribeFile](../../raw/_short/api-bailian-2023-12-29-describefile-020886c28a208bf2.md) · [官网](https://help.aliyun.com/zh/model-studio/api-bailian-2023-12-29-describefile)
- [UpdateFileTag](../../raw/_short/api-bailian-2023-12-29-updatefiletag-f84d2af6a45d6553.md) · [官网](https://help.aliyun.com/zh/model-studio/api-bailian-2023-12-29-updatefiletag)
- [BatchUpdateFileTag](../../raw/_short/api-bailian-2023-12-29-batchupdatefiletag-34a8f009de66cb8b.md) · [官网](https://help.aliyun.com/zh/model-studio/api-bailian-2023-12-29-batchupdatefiletag)
- [DeleteFile](../../raw/_short/api-bailian-2023-12-29-deletefile-7e0409a458195fe2.md) · [官网](https://help.aliyun.com/zh/model-studio/api-bailian-2023-12-29-deletefile)
- [DeleteFiles](../../raw/_short/api-bailian-2023-12-29-deletefiles-96ef0815114e4e37.md) · [官网](https://help.aliyun.com/zh/model-studio/api-bailian-2023-12-29-deletefiles)
- [GetAvailableParserTypes - 获取文件支持的解析器类型](../../raw/_short/api-bailian-2023-12-29-getavailableparsertypes-09561c4e0fb505d5.md) · [官网](https://help.aliyun.com/zh/model-studio/api-bailian-2023-12-29-getavailableparsertypes)
- [GetParseSettings - 获取类目解析设置](../../raw/_short/api-bailian-2023-12-29-getparsesettings-522514560c54f49f.md) · [官网](https://help.aliyun.com/zh/model-studio/api-bailian-2023-12-29-getparsesettings)
- [ChangeParseSetting](../../raw/_short/api-bailian-2023-12-29-changeparsesetting-59a7c69675f499ad.md) · [官网](https://help.aliyun.com/zh/model-studio/api-bailian-2023-12-29-changeparsesetting)
- [UpdateTableFromAuthorizedOss](../../raw/_short/api-bailian-2023-12-29-updatetablefromauthorized-d7436828bcf51602.md) · [官网](https://help.aliyun.com/zh/model-studio/api-bailian-2023-12-29-updatetablefromauthorizedoss)
- [AddConnector](../../raw/_short/api-bailian-2023-12-29-addconnector-7a3c9650409710fe.md) · [官网](https://help.aliyun.com/zh/model-studio/api-bailian-2023-12-29-addconnector)
- [AddTable](../../raw/_short/api-bailian-2023-12-29-addtable-6726351659db288d.md) · [官网](https://help.aliyun.com/zh/model-studio/api-bailian-2023-12-29-addtable)
- [UpdateConnector](../../raw/_short/api-bailian-2023-12-29-updateconnector-6a24905a7d201597.md) · [官网](https://help.aliyun.com/zh/model-studio/api-bailian-2023-12-29-updateconnector)
- [GetConnector](../../raw/_short/api-bailian-2023-12-29-getconnector-cb2e485a0efd52f7.md) · [官网](https://help.aliyun.com/zh/model-studio/api-bailian-2023-12-29-getconnector)
- [知识库](../../raw/_short/api-bailian-2023-12-29-dir-knowledge-base-f6f202ad9694348f.md) · [官网](https://help.aliyun.com/zh/model-studio/api-bailian-2023-12-29-dir-knowledge-base)
- [GetIndexJobStatus - 查询知识库创建或追加任务状态](../../raw/_short/api-bailian-2023-12-29-getindexjobstatus-1e88b6ccfffe0fe4.md) · [官网](https://help.aliyun.com/zh/model-studio/api-bailian-2023-12-29-getindexjobstatus)
- [CreateIndex - 创建知识库](../../raw/_short/api-bailian-2023-12-29-createindex-8bc613c75f8af371.md) · [官网](https://help.aliyun.com/zh/model-studio/api-bailian-2023-12-29-createindex)
- [SubmitIndexJob - 提交知识库创建任务](../../raw/_short/api-bailian-2023-12-29-submitindexjob-63b38294171880d4.md) · [官网](https://help.aliyun.com/zh/model-studio/api-bailian-2023-12-29-submitindexjob)
- [SubmitIndexAddDocumentsJob - 提交知识库文件追加任务](../../raw/_short/api-bailian-2023-12-29-submitindexadddocumentsjo-ec4f5cf285e2c447.md) · [官网](https://help.aliyun.com/zh/model-studio/api-bailian-2023-12-29-submitindexadddocumentsjob)
- [ListIndexFileDetails - 查询知识库文件详情](../../raw/_short/api-bailian-2023-12-29-listindexfiledetails-0e2036d0ef0d8fe8.md) · [官网](https://help.aliyun.com/zh/model-studio/api-bailian-2023-12-29-listindexfiledetails)
- [UpdateIndex - 更新知识库](../../raw/_short/api-bailian-2023-12-29-updateindex-551997e1d335e340.md) · [官网](https://help.aliyun.com/zh/model-studio/api-bailian-2023-12-29-updateindex)
- [DeleteIndexDocument - 删除知识库下的文件](../../raw/_short/api-bailian-2023-12-29-deleteindexdocument-0792a83f5a741348.md) · [官网](https://help.aliyun.com/zh/model-studio/api-bailian-2023-12-29-deleteindexdocument)
- [ListIndexDocuments - 查询知识库文件列表](../../raw/_short/api-bailian-2023-12-29-listindexdocuments-9f0db0388c421903.md) · [官网](https://help.aliyun.com/zh/model-studio/api-bailian-2023-12-29-listindexdocuments)
- [DeleteIndex - 删除知识库](../../raw/_short/api-bailian-2023-12-29-deleteindex-500502bd6df1c49c.md) · [官网](https://help.aliyun.com/zh/model-studio/api-bailian-2023-12-29-deleteindex)
- [ListChunks - 查询索引下的分片列表](../../raw/_short/api-bailian-2023-12-29-listchunks-30a6c87b93a583c6.md) · [官网](https://help.aliyun.com/zh/model-studio/api-bailian-2023-12-29-listchunks)
- [AddChunk - 新增切片](../../raw/_short/api-bailian-2023-12-29-addchunk-1607bcddf6713fd9.md) · [官网](https://help.aliyun.com/zh/model-studio/api-bailian-2023-12-29-addchunk)
- [UpdateChunk - 修改切片](../../raw/_short/api-bailian-2023-12-29-updatechunk-589b46fcc24261f8.md) · [官网](https://help.aliyun.com/zh/model-studio/api-bailian-2023-12-29-updatechunk)
- [Retrieve - 检索知识库](../../raw/_short/api-bailian-2023-12-29-retrieve-c8e6b8d718a30a84.md) · [官网](https://help.aliyun.com/zh/model-studio/api-bailian-2023-12-29-retrieve)
- [GetIndexMonitor - 获取知识库监控数据](../../raw/_short/api-bailian-2023-12-29-getindexmonitor-3a609181d5c9c034.md) · [官网](https://help.aliyun.com/zh/model-studio/api-bailian-2023-12-29-getindexmonitor)
- [Prompt 模板](../../raw/_short/api-bailian-2023-12-29-dir-prompt-engineering-11ee962a5f5d5d1e.md) · [官网](https://help.aliyun.com/zh/model-studio/api-bailian-2023-12-29-dir-prompt-engineering)
- [CreatePromptTemplate - 创建Prompt模板](../../raw/_short/api-bailian-2023-12-29-createprompttemplate-1194e536beb0529a.md) · [官网](https://help.aliyun.com/zh/model-studio/api-bailian-2023-12-29-createprompttemplate)
- [ListIndices - 查询知识库列表](../../raw/_short/api-bailian-2023-12-29-listindices-c555173be752eaaf.md) · [官网](https://help.aliyun.com/zh/model-studio/api-bailian-2023-12-29-listindices)
- [GetPromptTemplate - 获取Prompt模板](../../raw/_short/api-bailian-2023-12-29-getprompttemplate-584c357dd7cb48d6.md) · [官网](https://help.aliyun.com/zh/model-studio/api-bailian-2023-12-29-getprompttemplate)
- [DeletePromptTemplate - 删除Prompt模板](../../raw/_short/api-bailian-2023-12-29-deleteprompttemplate-b441fa1b9c777b81.md) · [官网](https://help.aliyun.com/zh/model-studio/api-bailian-2023-12-29-deleteprompttemplate)
- [ListPromptTemplates - 获取Prompt模板列表](../../raw/_short/api-bailian-2023-12-29-listprompttemplates-ab5ba5362e93cfcd.md) · [官网](https://help.aliyun.com/zh/model-studio/api-bailian-2023-12-29-listprompttemplates)
- [其他](../../raw/_short/api-bailian-2023-12-29-dir-others-b9c3a16db11771f5.md) · [官网](https://help.aliyun.com/zh/model-studio/api-bailian-2023-12-29-dir-others)
- [GetAlipayUrl - 获取支付宝打赏URL](../../raw/_short/api-bailian-2023-12-29-getalipayurl-e6e9715d5164f74a.md) · [官网](https://help.aliyun.com/zh/model-studio/api-bailian-2023-12-29-getalipayurl)
- [UpdatePromptTemplate - 更新Prompt模板](../../raw/_short/api-bailian-2023-12-29-updateprompttemplate-519fb4af5ea50522.md) · [官网](https://help.aliyun.com/zh/model-studio/api-bailian-2023-12-29-updateprompttemplate)
- [版本说明](../../raw/application-api-reference/application-component-api-reference/api-bailian-2023-12-29-changeset.md) · [官网](https://help.aliyun.com/zh/model-studio/api-bailian-2023-12-29-changeset)
- [GetAlipayTransferStatus - 查询支付宝打赏状态](../../raw/_short/api-bailian-2023-12-29-getalipaytransferstatus-04aa88852762fd85.md) · [官网](https://help.aliyun.com/zh/model-studio/api-bailian-2023-12-29-getalipaytransferstatus)
- [ApplyTempStorageLease - 申请临时文件上传许可](../../raw/_short/api-bailian-2023-12-29-applytempstoragelease-5a38ce0eefc66408.md) · [官网](https://help.aliyun.com/zh/model-studio/api-bailian-2023-12-29-applytempstoragelease)
- [DeleteChunk - 删除切片](../../raw/_short/api-bailian-2023-12-29-deletechunk-d249422088735d90.md) · [官网](https://help.aliyun.com/zh/model-studio/api-bailian-2023-12-29-deletechunk)


