# application component api reference

百炼应用组件 API（产品代码 `bailian/2023-12-29`）提供对数据连接、知识库、Prompt 模板等应用构建资源的管理能力，采用 ROA 签名风格。开发者可通过官方多语言 SDK 或自签名方式调用，实现对文件上传解析、知识库创建检索、Prompt 模板管理等操作的程序化控制。本文汇总各模块的接口清单、关键参数、调用方式与限制事项。

## 接入基础

### 服务接入点

| 地域 | 地域 ID | 公网接入地址 | VPC 接入地址 |
| --- | --- | --- | --- |
| 华北2（北京） | cn-beijing | bailian.cn-beijing.aliyuncs.com | bailian-vpc.cn-beijing.aliyuncs.com |
| 新加坡 | ap-southeast-1 | bailian.ap-southeast-1.aliyuncs.com | bailian-vpc.ap-southeast-1.aliyuncs.com |

详见 [服务接入点](../../raw/application-api-reference/application-component-api-reference/api-bailian-2023-12-29-endpoint.md)。

### 鉴权与权限

- 调用前需准备 AccessKey。建议使用 RAM 用户并按最小权限原则配置策略，避免直接使用主账号密钥。
- 百炼的 RAM 代码（RamCode）为 `sfm`，授权粒度为**操作级**，所有接口的资源类型均为"全部资源"（`*`），不支持资源级授权。
- 数据连接与知识库类接口通常要求 RAM 用户具备 `AliyunBailianDataFullAccess`（只读接口可用 `AliyunBailianDataReadOnlyAccess`），并**加入对应业务空间**。主账号可直接调用。
- 权限策略结构及 Action 列表参见 [授权信息](../../raw/application-api-reference/application-component-api-reference/api-bailian-2023-12-29-ram.md) 和 [API概览](../../raw/application-api-reference/application-component-api-reference/api-bailian-2023-12-29-overview.md)。

> **注意**：部分文档中权限点名称与接口名不一致，例如 [AddConnector](../../raw/_short/api-bailian-2023-12-29-addconnector-7a3c9650409710fe.md) 的接口说明写的是"已包括 sfm:AddCategory 权限点"，而授权表中实际为 `sfm:AddConnector`；[ListIndexDocuments](../../raw/_short/api-bailian-2023-12-29-listindexdocuments-9f0db0388c421903.md) 说明中提及 `sfm:ListIndexFiles`。配置 RAM 策略时请以各接口"授权信息"表格中的 Action 为准。

### 通用约定

- 几乎所有接口的路径中都包含 `WorkspaceId`（业务空间 ID，形如 `llm-xxxxxxxxxxxx`）。当前版本未提供枚举业务空间的 API，需在控制台获取。
- 列表类接口普遍采用 `MaxResults` + `NextToken` 的令牌分页：首页仅设 `MaxResults`，后续页传入上次返回的 `NextToken`；`NextToken` 为空表示结果已全部返回。
- 各接口均标注了幂等性与限流阈值，写入类接口多为非幂等，重复提交需谨慎。

## 数据连接（原应用数据）

用于管理文件类目、文件上传导入、解析配置及连接器。完整清单见 [数据连接（原应用数据）](../../raw/_short/api-bailian-2023-12-29-dir-data-connection-origi-a1f7f2601bd6f7cf.md)。

### 类目管理

| 接口 | 方法与路径 | 说明 | 限流 |
| --- | --- | --- | --- |
| AddCategory | `POST /{WorkspaceId}/datacenter/category/` | 创建类目，每空间上限 500 个；非幂等 | 5 次/秒 |
| ListCategory | `POST /{WorkspaceId}/datacenter/categories` | 查询类目列表，支持分页；幂等 | 5 次/秒 |
| DeleteCategory | `DELETE /{WorkspaceId}/datacenter/category/{CategoryId}/` | 永久删除类目；幂等 | 5 次/秒 |

> **注意**：类目相关 API 不支持新增、查询或删除**数据表**，数据表操作需在控制台的数据集详情页完成。

### 文件上传与管理

标准的文件导入流程为：**ApplyFileUploadLease → 自行上传文件 → AddFile**。

| 接口 | 方法与路径 | 关键点 | 限流 |
| --- | --- | --- | --- |
| ApplyFileUploadLease | `POST /{WorkspaceId}/datacenter/category/{CategoryId}` | 申请上传租约，用于知识库文件或智能体会话文件；非幂等 | 10 次/秒 |
| AddFile | `PUT /{WorkspaceId}/datacenter/file` | 将临时存储空间的文件导入数据连接；非幂等 | 10 次/秒 |
| AddFilesFromAuthorizedOss | `POST /{WorkspaceId}/datacenter/file/fromoss` | 从已授权 OSS Bucket 批量导入；非幂等 | 5 次/秒 |
| ListFile | `GET /{WorkspaceId}/datacenter/files` | 查询类目下文件列表，分页；幂等 | 5 次/秒 |
| DescribeFile | `GET /{WorkspaceId}/datacenter/file/{FileId}/` | 查询单个文件基本信息与状态；幂等 | 10 次/秒 |
| UpdateFileTag | `PUT /{WorkspaceId}/datacenter/file/{FileId}` | 更新单文件标签 | 5 次/秒 |
| BatchUpdateFileTag | `PUT /{WorkspaceId}/datacenter/batchupdatetag` | 批量更新标签，单次最多 100 个标签、总长 ≤700 字符，单标签 ≤32 字符且不含空格 | — |
| DeleteFile | `DELETE /{WorkspaceId}/datacenter/file/{FileId}/` | 删除单文件；幂等 | 10 次/秒 |
| DeleteFiles | `POST /{WorkspaceId}/datacenter/file/delete` | 批量删除，单次最多 20 个文件；幂等 | 10 次/秒 |

OSS 导入的前置条件（AddFilesFromAuthorizedOss / UpdateTableFromAuthorizedOss 共用）：

- Bucket 须与百炼同属一个主账号，并完成授权配置。
- 不支持归档、冷归档、深度冷归档存储类型；支持内容加密及公共读写/公共读/私有 Bucket。
- 若开启 Referer 防盗链，需将 `*.console.aliyun.com` 加入白名单。

删除限制：DeleteFile / DeleteFiles 仅能删除状态为 `PARSE_FAILED` 或 `PARSE_SUCCESS` 的文件，且**不影响已构建的知识库**——删除知识库内文件需调用 DeleteIndexDocument。

### 解析配置

| 接口 | 方法与路径 | 说明 |
| --- | --- | --- |
| GetParseSettings | `GET /{WorkspaceId}/datacenter/parser/settings` | 查询类目解析设置 |
| GetAvailableParserTypes | `GET /{WorkspaceId}/datacenter/parser/parsertype` | 按文件扩展名查询可用解析器类型 |
| ChangeParseSetting | `PUT /{WorkspaceId}/datacenter/parser/settings` | 为特定文件类型指定解析方式（如 .pdf 用大模型文档解析、.jpg 用 Qwen VL）；非幂等 |

### 连接器与表格

| 接口 | 方法与路径 | 说明 |
| --- | --- | --- |
| AddConnector | `POST /{WorkspaceId}/datacenter/connector` | 创建连接器，当前仅支持 `FILE` 类型 |
| GetConnector | `GET /{WorkspaceId}/datacenter/connector` | 查询连接器，当前仅支持文件连接器 |
| UpdateConnector | `PUT /{WorkspaceId}/datacenter/connector/{ConnectorId}` | 编辑连接器名称与描述 |
| AddTable | `POST /{WorkspaceId}/datacenter/table` | 为表格连接器添加表格，需传 `TableName`、`ConnectorId` |
| UpdateTableFromAuthorizedOss | `PUT /{WorkspaceId}/datacenter/table/fromoss/{TableId}` | 用已授权 OSS 文件更新表格 |

## 知识库

覆盖知识库全生命周期：创建、任务提交与状态查询、文件追加、检索、切片管理与监控。完整清单见 [知识库](../../raw/_short/api-bailian-2023-12-29-dir-knowledge-base-f6f202ad9694348f.md)。

### 创建与任务流程

标准流程：**CreateIndex → SubmitIndexJob → GetIndexJobStatus（轮询）**。追加文件则走 **AddFile → SubmitIndexAddDocumentsJob → GetIndexJobStatus**。

| 接口 | 方法与路径 | 关键点 |
| --- | --- | --- |
| CreateIndex | — | 创建知识库定义，返回 `IndexId` |
| SubmitIndexJob | `POST /{WorkspaceId}/index/submit_index_job` | 提交创建任务，须先有 `IndexId`；非幂等，限流 10 次/秒 |
| SubmitIndexAddDocumentsJob | `POST /...` | 追加已解析文件；不支持数据查询/图片问答类知识库；非幂等，限流 10 次/秒 |
| GetIndexJobStatus | `GET /{WorkspaceId}/index/job/status` | 查询任务状态，建议调用间隔 ≥5 秒；幂等 |

任务执行为异步，高峰期可能耗时数小时，**任务完成前请勿重复发起请求**。知识库创建完成后，可在应用中关联，或通过应用调用的 `rag_options` 传入 `IndexId`，也可直接调用 Retrieve 接口检索。

> **注意**：GetIndexJobStatus 自身文档建议调用间隔 5 秒以上，而 [SubmitIndexAddDocumentsJob](../../raw/_short/api-bailian-2023-12-29-submitindexadddocumentsjo-ec4f5cf285e2c447.md) 中提示其频率勿高于 20 次/分钟，两处口径不完全一致，建议按更保守的 20 次/分钟执行轮询。

### 查询、更新与删除

| 接口 | 方法与路径 | 说明 |
| --- | --- | --- |
| ListIndices | — | 查询知识库列表 |
| ListIndexDocuments | `GET /{WorkspaceId}/index/list_index_documents` | 查询知识库文件概要，限流 15 次/秒 |
| ListIndexFileDetails | `POST /{WorkspaceId}/index/list_index_file_detail` | 查询文件详细信息 |
| UpdateIndex | `POST /{WorkspaceId}/index/update` | 增量更新知识库配置（参数名为 `Id`）；幂等 |
| DeleteIndex | — | 删除知识库 |
| DeleteIndexDocument | `POST /{WorkspaceId}/index/delete_index_document` | 删除知识库内文件；幂等，限流 10 次/秒 |
| Retrieve | — | 检索知识库 |
| GetIndexMonitor | — | 获取知识库监控数据 |

DeleteIndexDocument 的限制：

- 不支持数据查询/图片问答类知识库，需在控制台操作。
- 仅能删除状态为 `INSERT_ERROR` 或 `FINISH` 的文件。
- 删除不可逆，Retrieve 将无法再获取相关内容；但**不会删除数据集中的源文件**。

### 切片管理

ListChunks（查询分片列表）、AddChunk（新增切片）、UpdateChunk（修改切片）、DeleteChunk（删除切片），用于对索引内容进行细粒度维护。

## Prompt 模板

提供 Prompt 模板的 CRUD 与列表查询，模板内容支持 `${变量名}` 占位符（如 `${theme}`），变量列表由 GetPromptTemplate 的 `variables` 字段返回。接口清单见 [Prompt 模板](../../raw/_short/api-bailian-2023-12-29-dir-prompt-engineering-11ee962a5f5d5d1e.md)。

| 接口 | 方法与路径 | 关键参数 |
| --- | --- | --- |
| CreatePromptTemplate | `POST /{workspaceId}/promptTemplates` | 请求体必填 `name`、`content`；返回 `promptTemplateId` |
| GetPromptTemplate | `GET /{workspaceId}/promptTemplates/{promptTemplateId}` | 返回 `content`、`name`、`variables` 等 |
| UpdatePromptTemplate | `PATCH /{workspaceId}/promptTemplates/{promptTemplateId}` | 增量更新，`name`、`content` 均可选 |
| DeletePromptTemplate | `DELETE /{workspaceId}/promptTemplates/{promptTemplateId}` | 返回 `requestId` |
| ListPromptTemplates | `GET /{workspaceId}/promptTemplates` | 查询参数：`name`（关键字搜索）、`type`（`System`/`Custom`）、`maxResults`、`nextToken` |

限制与错误码：

- [CreatePromptTemplate](../../raw/_short/api-bailian-2023-12-29-createprompttemplate-1194e536beb0529a.md) **暂不支持文生图 Prompt 模板的创建**。
- 常见错误：`404 PromptTemplate.TemplateNotFound`（模板不存在）、`500 PromptTemplate.InternalError`（服务内部异常）。

## 其他接口

| 接口 | 方法与路径 | 说明 |
| --- | --- | --- |
| GetAlipayUrl | `GET /openapi/alipay/transfer/url` | 获取应用的支付宝打赏链接，返回 `qrUrl` 与回查用 `code` |
| GetAlipayTransferStatus | `GET/POST /openapi/alipay/transfer/status` | 按 `code` 查询打赏状态（1 成功、2 待打赏、3 取消、4 退款、5 关闭、6 失败、7 纠纷异常等） |
| ApplyTempStorageLease | `POST /{WorkspaceId}/datacenter` | 申请临时文件上传许可，**仅限高代码部署场景**；需传 `FileName`（含后缀）、`SizeInBytes`，返回租约 ID 与上传用 HTTP 参数（Method/Url/Headers），上传动作需自行完成 |

> **注意**：ApplyTempStorageLease 与数据连接下的 ApplyFileUploadLease 用途不同——前者面向高代码部署的临时文件上传，后者面向知识库/智能体会话文件导入，请勿混用。

## 使用建议与注意事项

1. **优先使用官方 SDK**：自签名对接复杂度高（官方估计约 5 个工作日），建议通过 [SDK 下载页](https://api.aliyun.com/api-tools/sdk/bailian?version=2023-12-29) 获取多语言 SDK，或在 OpenAPI Explorer 中调试并生成示例代码。
2. **遵守限流**：各接口限流阈值不同（5/10/15 次/秒不等），触发限流后应退避重试；异步任务状态查询建议拉长间隔。
3. **区分幂等性**：AddCategory、AddFile、SubmitIndexJob 等写入接口为非幂等，网络重试可能导致重复资源，需结合返回 ID 做去重。
4. **数据集与知识库解耦**：删除数据集文件不影响知识库，反之亦然；两侧需分别调用对应删除接口。
5. **API 能力边界**：数据表管理、数据查询/图片问答类知识库的部分操作、文生图 Prompt 模板创建等目前仅能通过控制台完成。

## 来源文档

- [Prompt 模板](../../raw/_short/api-bailian-2023-12-29-dir-prompt-engineering-11ee962a5f5d5d1e.md) · [官网](https://help.aliyun.com/zh/model-studio/api-bailian-2023-12-29-dir-prompt-engineering)
- [CreatePromptTemplate - 创建Prompt模板](../../raw/_short/api-bailian-2023-12-29-createprompttemplate-1194e536beb0529a.md) · [官网](https://help.aliyun.com/zh/model-studio/api-bailian-2023-12-29-createprompttemplate)
- [GetPromptTemplate - 获取Prompt模板](../../raw/_short/api-bailian-2023-12-29-getprompttemplate-584c357dd7cb48d6.md) · [官网](https://help.aliyun.com/zh/model-studio/api-bailian-2023-12-29-getprompttemplate)
- [DeletePromptTemplate - 删除Prompt模板](../../raw/_short/api-bailian-2023-12-29-deleteprompttemplate-b441fa1b9c777b81.md) · [官网](https://help.aliyun.com/zh/model-studio/api-bailian-2023-12-29-deleteprompttemplate)
- [UpdatePromptTemplate - 更新Prompt模板](../../raw/_short/api-bailian-2023-12-29-updateprompttemplate-519fb4af5ea50522.md) · [官网](https://help.aliyun.com/zh/model-studio/api-bailian-2023-12-29-updateprompttemplate)
- [ListPromptTemplates - 获取Prompt模板列表](../../raw/_short/api-bailian-2023-12-29-listprompttemplates-ab5ba5362e93cfcd.md) · [官网](https://help.aliyun.com/zh/model-studio/api-bailian-2023-12-29-listprompttemplates)
- [其他](../../raw/_short/api-bailian-2023-12-29-dir-others-b9c3a16db11771f5.md) · [官网](https://help.aliyun.com/zh/model-studio/api-bailian-2023-12-29-dir-others)
- [GetAlipayUrl - 获取支付宝打赏URL](../../raw/_short/api-bailian-2023-12-29-getalipayurl-e6e9715d5164f74a.md) · [官网](https://help.aliyun.com/zh/model-studio/api-bailian-2023-12-29-getalipayurl)
- [GetAlipayTransferStatus - 查询支付宝打赏状态](../../raw/_short/api-bailian-2023-12-29-getalipaytransferstatus-04aa88852762fd85.md) · [官网](https://help.aliyun.com/zh/model-studio/api-bailian-2023-12-29-getalipaytransferstatus)
- [ApplyTempStorageLease - 申请临时文件上传许可](../../raw/_short/api-bailian-2023-12-29-applytempstoragelease-5a38ce0eefc66408.md) · [官网](https://help.aliyun.com/zh/model-studio/api-bailian-2023-12-29-applytempstoragelease)
- [应用组件](../../raw/application-api-reference/application-component-api-reference.md) · [官网](https://help.aliyun.com/zh/model-studio/application-component-api-reference)
- [API概览](../../raw/application-api-reference/application-component-api-reference/api-bailian-2023-12-29-overview.md) · [官网](https://help.aliyun.com/zh/model-studio/api-bailian-2023-12-29-overview)
- [服务接入点](../../raw/application-api-reference/application-component-api-reference/api-bailian-2023-12-29-endpoint.md) · [官网](https://help.aliyun.com/zh/model-studio/api-bailian-2023-12-29-endpoint)
- [授权信息](../../raw/application-api-reference/application-component-api-reference/api-bailian-2023-12-29-ram.md) · [官网](https://help.aliyun.com/zh/model-studio/api-bailian-2023-12-29-ram)
- [API目录](../../raw/application-api-reference/application-component-api-reference/api-bailian-2023-12-29-dir.md) · [官网](https://help.aliyun.com/zh/model-studio/api-bailian-2023-12-29-dir)
- [数据连接（原应用数据）](../../raw/_short/api-bailian-2023-12-29-dir-data-connection-origi-a1f7f2601bd6f7cf.md) · [官网](https://help.aliyun.com/zh/model-studio/api-bailian-2023-12-29-dir-data-connection-original-application-data)
- [AddCategory](../../raw/_short/api-bailian-2023-12-29-addcategory-e2fe0e0435ed504e.md) · [官网](https://help.aliyun.com/zh/model-studio/api-bailian-2023-12-29-addcategory)
- [ListCategory](../../raw/_short/api-bailian-2023-12-29-listcategory-2521532ef3e828b3.md) · [官网](https://help.aliyun.com/zh/model-studio/api-bailian-2023-12-29-listcategory)
- [DeleteCategory - 删除类目](../../raw/_short/api-bailian-2023-12-29-deletecategory-9838436bd2db3113.md) · [官网](https://help.aliyun.com/zh/model-studio/api-bailian-2023-12-29-deletecategory)
- [ApplyFileUploadLease](../../raw/_short/api-bailian-2023-12-29-applyfileuploadlease-39e8ca15e0e9561a.md) · [官网](https://help.aliyun.com/zh/model-studio/api-bailian-2023-12-29-applyfileuploadlease)
- [AddFile](../../raw/_short/api-bailian-2023-12-29-addfile-8c254b3500bc50bc.md) · [官网](https://help.aliyun.com/zh/model-studio/api-bailian-2023-12-29-addfile)
- [ListFile](../../raw/_short/api-bailian-2023-12-29-listfile-360209e3a2479f14.md) · [官网](https://help.aliyun.com/zh/model-studio/api-bailian-2023-12-29-listfile)
- [AddFilesFromAuthorizedOss](../../raw/_short/api-bailian-2023-12-29-addfilesfromauthorizedoss-879556d685a301b3.md) · [官网](https://help.aliyun.com/zh/model-studio/api-bailian-2023-12-29-addfilesfromauthorizedoss)
- [DescribeFile](../../raw/_short/api-bailian-2023-12-29-describefile-020886c28a208bf2.md) · [官网](https://help.aliyun.com/zh/model-studio/api-bailian-2023-12-29-describefile)
- [UpdateFileTag](../../raw/_short/api-bailian-2023-12-29-updatefiletag-f84d2af6a45d6553.md) · [官网](https://help.aliyun.com/zh/model-studio/api-bailian-2023-12-29-updatefiletag)
- [BatchUpdateFileTag](../../raw/_short/api-bailian-2023-12-29-batchupdatefiletag-34a8f009de66cb8b.md) · [官网](https://help.aliyun.com/zh/model-studio/api-bailian-2023-12-29-batchupdatefiletag)
- [DeleteFiles](../../raw/_short/api-bailian-2023-12-29-deletefiles-96ef0815114e4e37.md) · [官网](https://help.aliyun.com/zh/model-studio/api-bailian-2023-12-29-deletefiles)
- [DeleteFile](../../raw/_short/api-bailian-2023-12-29-deletefile-7e0409a458195fe2.md) · [官网](https://help.aliyun.com/zh/model-studio/api-bailian-2023-12-29-deletefile)
- [GetParseSettings - 获取类目解析设置](../../raw/_short/api-bailian-2023-12-29-getparsesettings-522514560c54f49f.md) · [官网](https://help.aliyun.com/zh/model-studio/api-bailian-2023-12-29-getparsesettings)
- [GetAvailableParserTypes - 获取文件支持的解析器类型](../../raw/_short/api-bailian-2023-12-29-getavailableparsertypes-09561c4e0fb505d5.md) · [官网](https://help.aliyun.com/zh/model-studio/api-bailian-2023-12-29-getavailableparsertypes)
- [ChangeParseSetting](../../raw/_short/api-bailian-2023-12-29-changeparsesetting-59a7c69675f499ad.md) · [官网](https://help.aliyun.com/zh/model-studio/api-bailian-2023-12-29-changeparsesetting)
- [AddTable](../../raw/_short/api-bailian-2023-12-29-addtable-6726351659db288d.md) · [官网](https://help.aliyun.com/zh/model-studio/api-bailian-2023-12-29-addtable)
- [UpdateTableFromAuthorizedOss](../../raw/_short/api-bailian-2023-12-29-updatetablefromauthorized-d7436828bcf51602.md) · [官网](https://help.aliyun.com/zh/model-studio/api-bailian-2023-12-29-updatetablefromauthorizedoss)
- [GetConnector](../../raw/_short/api-bailian-2023-12-29-getconnector-cb2e485a0efd52f7.md) · [官网](https://help.aliyun.com/zh/model-studio/api-bailian-2023-12-29-getconnector)
- [UpdateConnector](../../raw/_short/api-bailian-2023-12-29-updateconnector-6a24905a7d201597.md) · [官网](https://help.aliyun.com/zh/model-studio/api-bailian-2023-12-29-updateconnector)
- [知识库](../../raw/_short/api-bailian-2023-12-29-dir-knowledge-base-f6f202ad9694348f.md) · [官网](https://help.aliyun.com/zh/model-studio/api-bailian-2023-12-29-dir-knowledge-base)
- [AddConnector](../../raw/_short/api-bailian-2023-12-29-addconnector-7a3c9650409710fe.md) · [官网](https://help.aliyun.com/zh/model-studio/api-bailian-2023-12-29-addconnector)
- [SubmitIndexJob - 提交知识库创建任务](../../raw/_short/api-bailian-2023-12-29-submitindexjob-63b38294171880d4.md) · [官网](https://help.aliyun.com/zh/model-studio/api-bailian-2023-12-29-submitindexjob)
- [SubmitIndexAddDocumentsJob - 提交知识库文件追加任务](../../raw/_short/api-bailian-2023-12-29-submitindexadddocumentsjo-ec4f5cf285e2c447.md) · [官网](https://help.aliyun.com/zh/model-studio/api-bailian-2023-12-29-submitindexadddocumentsjob)
- [GetIndexJobStatus - 查询知识库创建或追加任务状态](../../raw/_short/api-bailian-2023-12-29-getindexjobstatus-1e88b6ccfffe0fe4.md) · [官网](https://help.aliyun.com/zh/model-studio/api-bailian-2023-12-29-getindexjobstatus)
- [ListIndexDocuments - 查询知识库文件列表](../../raw/_short/api-bailian-2023-12-29-listindexdocuments-9f0db0388c421903.md) · [官网](https://help.aliyun.com/zh/model-studio/api-bailian-2023-12-29-listindexdocuments)
- [ListIndexFileDetails - 查询知识库文件详情](../../raw/_short/api-bailian-2023-12-29-listindexfiledetails-0e2036d0ef0d8fe8.md) · [官网](https://help.aliyun.com/zh/model-studio/api-bailian-2023-12-29-listindexfiledetails)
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
- [CreateIndex - 创建知识库](../../raw/_short/api-bailian-2023-12-29-createindex-8bc613c75f8af371.md) · [官网](https://help.aliyun.com/zh/model-studio/api-bailian-2023-12-29-createindex)
- [Retrieve - 检索知识库](../../raw/_short/api-bailian-2023-12-29-retrieve-c8e6b8d718a30a84.md) · [官网](https://help.aliyun.com/zh/model-studio/api-bailian-2023-12-29-retrieve)


