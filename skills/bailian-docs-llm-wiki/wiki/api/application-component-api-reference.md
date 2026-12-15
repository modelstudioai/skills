# application component api reference

百炼平台应用组件 API（版本 `bailian/2023-12-29`）主要提供数据连接管理、知识库构建与检索等核心能力，支持通过 OpenAPI 对类目、文件、表格连接器及索引进行全生命周期管理。开发者需使用阿里云 AccessKey 进行 ROA 风格签名认证，并遵循特定的限流策略以确保服务稳定性。本文档汇总了关键接口的参数规范、调用流程及注意事项。

## 1. 接入准备与安全配置

在调用任何 API 之前，必须完成身份验证与权限配置。本产品采用 [ROA](https://help.aliyun.com/zh/sdk/product-overview/roa-mechanism) 签名风格，建议优先使用官方 SDK 以简化签名计算。

*   **账号安全**：强烈建议使用 RAM 用户（子账号）而非主账号 AccessKey，并遵循最小权限原则（PoLP）。详见 [API概览](../../raw/application-api-reference/application-component-api-reference/api-bailian-2023-12-29-overview.md)。
*   **权限策略**：RAM 用户需授予 `AliyunBailianDataFullAccess` 或相应的只读权限，并加入指定的业务空间（WorkspaceId）后方可调用接口。具体 Action 定义参见 [授权信息](../../raw/application-api-reference/application-component-api-reference/api-bailian-2023-12-29-ram.md)。
*   **服务接入点**：目前支持华北2（北京）和新加坡地域，公网地址格式为 `bailian.{region-id}.aliyuncs.com`。

## 2. 数据连接管理 (Data Connection)

数据连接模块负责原始数据的上传、解析与管理，是构建知识库的基础。

### 2.1 类目与文件操作
*   **AddCategory**：创建类目用于分类文件。**注意**：每个业务空间最多创建 500 个类目，且该接口不支持新增数据表。详见 [AddCategory](../../raw/_short/api-bailian-2023-12-29-addcategory-e2fe0e0435ed504e.md)。
*   **ApplyFileUploadLease & AddFile**：标准文件上传流程为先申请租约，再导入文件至临时存储空间。
*   **DeleteFile / DeleteFiles**：仅能删除状态为 `PARSE_FAILED` 或 `PARSE_SUCCESS` 的文件。删除数据集文件**不会**自动删除已构建知识库中的对应文档，如需同步删除知识库内容，必须调用 `DeleteIndexDocument`。

### 2.2 OSS 直连导入
*   **AddFilesFromAuthorizedOss**：支持从已授权的 OSS Bucket 直接导入文件。
    *   **限制**：不支持归档、冷归档存储类型；若 Bucket 开启 Referer 防盗链，需将 `*.console.aliyun.com` 加入白名单。
    *   **幂等性**：该接口不具备幂等性，重复调用可能导致数据重复导入。

### 2.3 解析设置
*   **ChangeParseSetting**：可针对特定文件类型（如 .pdf, .jpg）指定解析器（如大模型文档解析、Qwen VL）。
*   **GetAvailableParserTypes**：根据文件扩展名查询支持的解析器列表。

> **注意**：部分文档中提到 `ListCategory` 和 `DescribeFile` 具有幂等性，而 `AddCategory` 和 `ApplyFileUploadLease` 不具备幂等性。在编写重试逻辑时，请务必区分接口的幂等特性，避免产生脏数据。

## 3. 知识库构建与检索 (Knowledge Base)

知识库模块涵盖索引创建、任务提交、状态查询及向量检索。

### 3.1 创建流程
创建知识库是一个异步过程，通常包含以下步骤：
1.  **CreateIndex**：初始化知识库配置（名称、描述、嵌入模型等）。此步骤仅创建空壳，不执行索引构建。
2.  **SubmitIndexJob**：提交创建任务，触发后台索引构建。
3.  **GetIndexJobStatus**：轮询任务状态。建议调用间隔大于 5 秒，频繁调用会被限流。

详见 [CreateIndex - 创建知识库](../../raw/_short/api-bailian-2023-12-29-createindex-8bc613c75f8af371.md) 和 [SubmitIndexJob - 提交知识库创建任务](../../raw/_short/api-bailian-2023-12-29-submitindexjob-63b38294171880d4.md)。

### 3.2 增量更新
*   **SubmitIndexAddDocumentsJob**：向现有知识库追加已解析的文件。
    *   **前置条件**：必须先通过 `AddFile` 上传文件。
    *   **限制**：不支持数据查询类和图片问答类知识库的追加操作。
    *   **耗时**：高峰期可能耗时数小时，任务完成前请勿重复发起请求。

### 3.3 检索 (Retrieve)
*   **接口路径**：`POST /{WorkspaceId}/index/retrieve`
*   **调用方式**：本页描述的是 OpenAPI 接口，使用 AccessKey 签名。
*   **Spring AI Alibaba 用户注意**：如果使用 Spring AI Alibaba 框架，应使用独立的 DashScope Pipeline Retrieve 路径和 API Key，**不要**混用本页的 OpenAPI 请求语法。详见 [Retrieve - 检索知识库](../../raw/_short/api-bailian-2023-12-29-retrieve-c8e6b8d718a30a84.md)。

### 3.4 切片管理 (Chunk Management)
*   **AddChunk / UpdateChunk / DeleteChunk**：允许直接操作知识库中的文本切片。
    *   **UpdateChunk**：仅支持文档搜索类知识库，不支持数据查询和图片问答类。
    *   **DeleteChunk**：硬删除操作，不可恢复。单次最多传入 10 个切片 ID。

## 4. 关键参数与通用规范

| 参数名 | 类型 | 必填 | 说明 |
| :--- | :--- | :--- | :--- |
| WorkspaceId | string | 是 | 业务空间 ID，格式通常为 `llm-xxxxx`。需在控制台获取。 |
| IndexId | string | 视情况 | 知识库 ID，由 `CreateIndex` 返回。 |
| CategoryId | string | 视情况 | 类目 ID，由 `AddCategory` 返回。 |
| FileId | string | 视情况 | 文件 ID，由 `AddFile` 返回。 |
| MaxResults | int | 否 | 分页查询每页最大条目数。 |
| NextToken | string | 否 | 分页游标，用于获取下一页数据。 |

## 5. 限制与注意事项

1.  **限流策略**：
    *   大多数写操作（如 `AddCategory`, `CreateIndex`）限流频率为 **5-10 次/秒**。
    *   读操作（如 `ListCategory`, `Retrieve`）限流频率通常为 **5-15 次/秒**。
    *   `GetIndexJobStatus` 建议调用间隔 > 5 秒，否则易触发限流。
    *   如遇限流，请实施指数退避重试策略。

2.  **数据一致性**：
    *   删除数据集文件（`DeleteFile`）与删除知识库文档（`DeleteIndexDocument`）是两个独立操作。前者不影响后者，反之亦然。
    *   `DeleteIndex` 会永久删除知识库，但不会删除源数据集中的文件。

3.  **版本变更**：
    *   根据 [版本说明](../../raw/application-api-reference/application-component-api-reference/api-bailian-2023-12-29-changeset.md)，`CreateIndex` 和 `Retrieve` 接口在近期有参数变更，请确保 SDK 更新至最新版本以兼容新参数结构。

4.  **调试工具**：
    *   推荐使用阿里云 OpenAPI Explorer 进行在线调试，它会自动生成多语言 SDK 代码示例，避免手动处理签名错误。

## 来源文档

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
- [AddFilesFromAuthorizedOss](../../raw/_short/api-bailian-2023-12-29-addfilesfromauthorizedoss-879556d685a301b3.md) · [官网](https://help.aliyun.com/zh/model-studio/api-bailian-2023-12-29-addfilesfromauthorizedoss)
- [ListFile](../../raw/_short/api-bailian-2023-12-29-listfile-360209e3a2479f14.md) · [官网](https://help.aliyun.com/zh/model-studio/api-bailian-2023-12-29-listfile)
- [DescribeFile](../../raw/_short/api-bailian-2023-12-29-describefile-020886c28a208bf2.md) · [官网](https://help.aliyun.com/zh/model-studio/api-bailian-2023-12-29-describefile)
- [UpdateFileTag](../../raw/_short/api-bailian-2023-12-29-updatefiletag-f84d2af6a45d6553.md) · [官网](https://help.aliyun.com/zh/model-studio/api-bailian-2023-12-29-updatefiletag)
- [DeleteFile](../../raw/_short/api-bailian-2023-12-29-deletefile-7e0409a458195fe2.md) · [官网](https://help.aliyun.com/zh/model-studio/api-bailian-2023-12-29-deletefile)
- [DeleteFiles](../../raw/_short/api-bailian-2023-12-29-deletefiles-96ef0815114e4e37.md) · [官网](https://help.aliyun.com/zh/model-studio/api-bailian-2023-12-29-deletefiles)
- [GetParseSettings - 获取类目解析设置](../../raw/_short/api-bailian-2023-12-29-getparsesettings-522514560c54f49f.md) · [官网](https://help.aliyun.com/zh/model-studio/api-bailian-2023-12-29-getparsesettings)
- [GetAvailableParserTypes - 获取文件支持的解析器类型](../../raw/_short/api-bailian-2023-12-29-getavailableparsertypes-09561c4e0fb505d5.md) · [官网](https://help.aliyun.com/zh/model-studio/api-bailian-2023-12-29-getavailableparsertypes)
- [ChangeParseSetting](../../raw/_short/api-bailian-2023-12-29-changeparsesetting-59a7c69675f499ad.md) · [官网](https://help.aliyun.com/zh/model-studio/api-bailian-2023-12-29-changeparsesetting)
- [AddTable](../../raw/_short/api-bailian-2023-12-29-addtable-6726351659db288d.md) · [官网](https://help.aliyun.com/zh/model-studio/api-bailian-2023-12-29-addtable)
- [UpdateTableFromAuthorizedOss](../../raw/_short/api-bailian-2023-12-29-updatetablefromauthorized-d7436828bcf51602.md) · [官网](https://help.aliyun.com/zh/model-studio/api-bailian-2023-12-29-updatetablefromauthorizedoss)
- [AddConnector](../../raw/_short/api-bailian-2023-12-29-addconnector-7a3c9650409710fe.md) · [官网](https://help.aliyun.com/zh/model-studio/api-bailian-2023-12-29-addconnector)
- [GetConnector](../../raw/_short/api-bailian-2023-12-29-getconnector-cb2e485a0efd52f7.md) · [官网](https://help.aliyun.com/zh/model-studio/api-bailian-2023-12-29-getconnector)
- [应用组件](../../raw/application-api-reference/application-component-api-reference.md) · [官网](https://help.aliyun.com/zh/model-studio/application-component-api-reference)
- [UpdateConnector](../../raw/_short/api-bailian-2023-12-29-updateconnector-6a24905a7d201597.md) · [官网](https://help.aliyun.com/zh/model-studio/api-bailian-2023-12-29-updateconnector)
- [知识库](../../raw/_short/api-bailian-2023-12-29-dir-knowledge-base-f6f202ad9694348f.md) · [官网](https://help.aliyun.com/zh/model-studio/api-bailian-2023-12-29-dir-knowledge-base)
- [GetIndexJobStatus - 查询知识库创建或追加任务状态](../../raw/_short/api-bailian-2023-12-29-getindexjobstatus-1e88b6ccfffe0fe4.md) · [官网](https://help.aliyun.com/zh/model-studio/api-bailian-2023-12-29-getindexjobstatus)
- [CreateIndex - 创建知识库](../../raw/_short/api-bailian-2023-12-29-createindex-8bc613c75f8af371.md) · [官网](https://help.aliyun.com/zh/model-studio/api-bailian-2023-12-29-createindex)
- [SubmitIndexAddDocumentsJob - 提交知识库文件追加任务](../../raw/_short/api-bailian-2023-12-29-submitindexadddocumentsjo-ec4f5cf285e2c447.md) · [官网](https://help.aliyun.com/zh/model-studio/api-bailian-2023-12-29-submitindexadddocumentsjob)
- [SubmitIndexJob - 提交知识库创建任务](../../raw/_short/api-bailian-2023-12-29-submitindexjob-63b38294171880d4.md) · [官网](https://help.aliyun.com/zh/model-studio/api-bailian-2023-12-29-submitindexjob)
- [Retrieve - 检索知识库](../../raw/_short/api-bailian-2023-12-29-retrieve-c8e6b8d718a30a84.md) · [官网](https://help.aliyun.com/zh/model-studio/api-bailian-2023-12-29-retrieve)
- [ListIndexDocuments - 查询知识库文件列表](../../raw/_short/api-bailian-2023-12-29-listindexdocuments-9f0db0388c421903.md) · [官网](https://help.aliyun.com/zh/model-studio/api-bailian-2023-12-29-listindexdocuments)
- [UpdateIndex - 更新知识库](../../raw/_short/api-bailian-2023-12-29-updateindex-551997e1d335e340.md) · [官网](https://help.aliyun.com/zh/model-studio/api-bailian-2023-12-29-updateindex)
- [ListIndexFileDetails - 查询知识库文件详情](../../raw/_short/api-bailian-2023-12-29-listindexfiledetails-0e2036d0ef0d8fe8.md) · [官网](https://help.aliyun.com/zh/model-studio/api-bailian-2023-12-29-listindexfiledetails)
- [DeleteIndexDocument - 删除知识库下的文件](../../raw/_short/api-bailian-2023-12-29-deleteindexdocument-0792a83f5a741348.md) · [官网](https://help.aliyun.com/zh/model-studio/api-bailian-2023-12-29-deleteindexdocument)
- [ListIndices - 查询知识库列表](../../raw/_short/api-bailian-2023-12-29-listindices-c555173be752eaaf.md) · [官网](https://help.aliyun.com/zh/model-studio/api-bailian-2023-12-29-listindices)
- [DeleteIndex - 删除知识库](../../raw/_short/api-bailian-2023-12-29-deleteindex-500502bd6df1c49c.md) · [官网](https://help.aliyun.com/zh/model-studio/api-bailian-2023-12-29-deleteindex)
- [AddChunk - 新增切片](../../raw/_short/api-bailian-2023-12-29-addchunk-1607bcddf6713fd9.md) · [官网](https://help.aliyun.com/zh/model-studio/api-bailian-2023-12-29-addchunk)
- [ListChunks - 查询索引下的分片列表](../../raw/_short/api-bailian-2023-12-29-listchunks-30a6c87b93a583c6.md) · [官网](https://help.aliyun.com/zh/model-studio/api-bailian-2023-12-29-listchunks)
- [DeleteChunk - 删除切片](../../raw/_short/api-bailian-2023-12-29-deletechunk-d249422088735d90.md) · [官网](https://help.aliyun.com/zh/model-studio/api-bailian-2023-12-29-deletechunk)
- [UpdateChunk - 修改切片](../../raw/_short/api-bailian-2023-12-29-updatechunk-589b46fcc24261f8.md) · [官网](https://help.aliyun.com/zh/model-studio/api-bailian-2023-12-29-updatechunk)
- [GetIndexMonitor - 获取知识库监控数据](../../raw/_short/api-bailian-2023-12-29-getindexmonitor-3a609181d5c9c034.md) · [官网](https://help.aliyun.com/zh/model-studio/api-bailian-2023-12-29-getindexmonitor)
- [版本说明](../../raw/application-api-reference/application-component-api-reference/api-bailian-2023-12-29-changeset.md) · [官网](https://help.aliyun.com/zh/model-studio/api-bailian-2023-12-29-changeset)
- [BatchUpdateFileTag](../../raw/_short/api-bailian-2023-12-29-batchupdatefiletag-34a8f009de66cb8b.md) · [官网](https://help.aliyun.com/zh/model-studio/api-bailian-2023-12-29-batchupdatefiletag)


