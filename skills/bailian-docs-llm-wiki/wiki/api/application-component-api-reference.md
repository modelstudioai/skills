# application component api reference

百炼平台应用组件 API 主要涵盖“数据连接（原应用数据）”与“知识库”两大核心模块，支持通过 OpenAPI 进行类目管理、文件上传解析、知识库构建及检索等操作。该 API 采用 ROA 签名风格，提供多语言 SDK 封装，旨在帮助开发者以编程方式高效管理私有数据并集成至智能体应用中。

## 1. 接入准备与安全配置

在调用任何接口前，需完成身份认证与权限配置。本产品 API 版本为 `bailian/2023-12-29`，建议优先使用官方提供的 [SDK](https://api.aliyun.com/api-tools/sdk/bailian?version=2023-12-29) 进行调用，以避免复杂的自签名计算。

*   **服务接入点**：目前支持华北2（北京）和新加坡地域。公网地址格式为 `bailian.{region-id}.aliyuncs.com`，VPC 内网访问建议使用对应的 VPC 接入地址以降低延迟并提升安全性。具体信息可参考 [服务接入点](../../raw/application-api-reference/application-component-api-reference/api-bailian-2023-12-29-endpoint.md)。
*   **权限管理**：阿里云主账号拥有所有资源的管理权限，但出于安全考虑，强烈建议创建仅具备 API 访问权限的 RAM 用户。RAM 用户需获取 `AliyunBailianDataFullAccess` 策略权限，并加入指定的业务空间后方可调用写操作接口。详细的授权结构与 Action 定义请参见 [授权信息](../../raw/application-api-reference/application-component-api-reference/api-bailian-2023-12-29-ram.md)。

## 2. 数据连接（原应用数据）

该模块主要用于管理原始数据文件，包括类目创建、文件上传、标签管理及解析设置。

### 核心功能与参数
*   **类目管理**：通过 `AddCategory` 和 `ListCategory` 等接口对文件进行分类。注意每个业务空间最多支持创建 500 个类目。
*   **文件上传流程**：
    1.  调用 `ApplyFileUploadLease` 获取上传租约。
    2.  将文件上传至临时存储空间。
    3.  调用 `AddFile` 将文件导入百炼数据连接。
    *   若数据源位于 OSS，可直接使用 `AddFilesFromAuthorizedOss` 接口导入，但需确保 Bucket 已完成跨账号或同账号授权，且存储类型不支持归档类存储。
*   **解析设置**：使用 `ChangeParseSetting` 可为特定文件类型（如 PDF、JPG）指定解析器（如大模型文档解析或 Qwen VL）。可通过 `GetAvailableParserTypes` 查询支持的解析器列表。

> **注意**：部分接口如 `AddTable` 和 `UpdateTableFromAuthorizedOss` 涉及表格数据处理，但 `DeleteFile` 和 `DeleteFiles` 明确说明**不支持通过 API 删除数据表**，此类操作需在控制台完成。此外，`BatchUpdateFileTag` 接口当前暂无授权信息透出，使用前请确认最新权限要求。

## 3. 知识库管理

知识库模块负责将处理后的数据构建为索引，并提供检索能力。

### 关键工作流
1.  **创建知识库**：调用 `CreateIndex` 初始化知识库配置（支持非结构化文档、图片、音视频及结构化数据）。此步骤仅创建作业任务，必须后续调用 `SubmitIndexJob` 才能正式触发构建过程。
2.  **追加文件**：对于已存在的知识库，可使用 `SubmitIndexAddDocumentsJob` 向其中追加新解析的文件。
3.  **状态查询**：由于知识库构建耗时较长（高峰期可能数小时），需轮询 `GetIndexJobStatus` 查询任务进度。建议调用间隔不少于 5 秒。
4.  **检索应用**：知识库构建完成后，可通过 `Retrieve` 接口直接检索内容，或在智能体应用中通过 `rag_options` 关联 IndexId 使用。

### 切片管理
针对文档搜索类知识库，支持细粒度的切片管理：
*   `ListChunks`：查看文本切片列表。
*   `AddChunk` / `UpdateChunk` / `DeleteChunk`：新增、修改或删除切片。
*   **限制**：`UpdateChunk` 和 `DeleteChunk` 仅支持文档搜索类知识库，不支持数据查询和图片问答类知识库。`AddChunk` 目前也不支持音视频搜索类知识库。

## 4. 限制与注意事项

*   **限流策略**：不同接口的 QPS 限制不同。例如，`AddCategory` 和 `ListCategory` 限制为 5 次/秒，而 `ApplyFileUploadLease` 和 `DescribeFile` 允许 10 次/秒。高频调用前请务必查阅各接口文档中的“限流说明”。
*   **幂等性差异**：
    *   **具备幂等性**：`DeleteCategory`, `ListFile`, `DescribeFile`, `Retrieve`, `ListIndices`, `DeleteIndexDocument`, `ListChunks`, `UpdateChunk`, `DeleteChunk` 等读取或删除类接口通常具备幂等性，重复调用返回相同结果。
    *   **不具备幂等性**：`AddCategory`, `ApplyFileUploadLease`, `AddFile`, `CreateIndex`, `SubmitIndexJob` 等写入类接口不具备幂等性，重复调用可能导致创建多个同名资源或产生冗余数据。建议通过“先查询后创建”的逻辑实现业务层面的幂等。
*   **数据一致性**：删除数据集文件（`DeleteFile`）不会自动删除已构建知识库中的对应文档；反之，删除知识库（`DeleteIndex`）也不会删除原始数据集中的文件。如需彻底清理，需分别调用对应模块的删除接口。
*   **版本变更**：API 参数可能会随版本更新发生变化。例如 `CreateIndex` 在 2025-12-03 有请求参数变更，`Retrieve` 在 2024-07-23 也有参数调整。开发时请参考最新的 [版本说明](../../raw/application-api-reference/application-component-api-reference/api-bailian-2023-12-29-changeset.md) 以确保兼容性。

## 来源文档

- [应用组件](../../raw/application-api-reference/application-component-api-reference.md) · [官网](https://help.aliyun.com/zh/model-studio/application-component-api-reference)
- [API概览](../../raw/application-api-reference/application-component-api-reference/api-bailian-2023-12-29-overview.md) · [官网](https://help.aliyun.com/zh/model-studio/api-bailian-2023-12-29-overview)
- [服务接入点](../../raw/application-api-reference/application-component-api-reference/api-bailian-2023-12-29-endpoint.md) · [官网](https://help.aliyun.com/zh/model-studio/api-bailian-2023-12-29-endpoint)
- [授权信息](../../raw/application-api-reference/application-component-api-reference/api-bailian-2023-12-29-ram.md) · [官网](https://help.aliyun.com/zh/model-studio/api-bailian-2023-12-29-ram)
- [API目录](../../raw/application-api-reference/application-component-api-reference/api-bailian-2023-12-29-dir.md) · [官网](https://help.aliyun.com/zh/model-studio/api-bailian-2023-12-29-dir)
- [AddCategory](../../raw/_short/api-bailian-2023-12-29-addcategory-e2fe0e0435ed504e.md) · [官网](https://help.aliyun.com/zh/model-studio/api-bailian-2023-12-29-addcategory)
- [DeleteCategory - 删除类目](../../raw/_short/api-bailian-2023-12-29-deletecategory-9838436bd2db3113.md) · [官网](https://help.aliyun.com/zh/model-studio/api-bailian-2023-12-29-deletecategory)
- [ApplyFileUploadLease](../../raw/_short/api-bailian-2023-12-29-applyfileuploadlease-39e8ca15e0e9561a.md) · [官网](https://help.aliyun.com/zh/model-studio/api-bailian-2023-12-29-applyfileuploadlease)
- [AddFile](../../raw/_short/api-bailian-2023-12-29-addfile-8c254b3500bc50bc.md) · [官网](https://help.aliyun.com/zh/model-studio/api-bailian-2023-12-29-addfile)
- [AddFilesFromAuthorizedOss](../../raw/_short/api-bailian-2023-12-29-addfilesfromauthorizedoss-879556d685a301b3.md) · [官网](https://help.aliyun.com/zh/model-studio/api-bailian-2023-12-29-addfilesfromauthorizedoss)
- [ListFile](../../raw/_short/api-bailian-2023-12-29-listfile-360209e3a2479f14.md) · [官网](https://help.aliyun.com/zh/model-studio/api-bailian-2023-12-29-listfile)
- [DescribeFile](../../raw/_short/api-bailian-2023-12-29-describefile-020886c28a208bf2.md) · [官网](https://help.aliyun.com/zh/model-studio/api-bailian-2023-12-29-describefile)
- [UpdateFileTag](../../raw/_short/api-bailian-2023-12-29-updatefiletag-f84d2af6a45d6553.md) · [官网](https://help.aliyun.com/zh/model-studio/api-bailian-2023-12-29-updatefiletag)
- [BatchUpdateFileTag](../../raw/_short/api-bailian-2023-12-29-batchupdatefiletag-34a8f009de66cb8b.md) · [官网](https://help.aliyun.com/zh/model-studio/api-bailian-2023-12-29-batchupdatefiletag)
- [DeleteFile](../../raw/_short/api-bailian-2023-12-29-deletefile-7e0409a458195fe2.md) · [官网](https://help.aliyun.com/zh/model-studio/api-bailian-2023-12-29-deletefile)
- [GetAvailableParserTypes - 获取文件支持的解析器类型](../../raw/_short/api-bailian-2023-12-29-getavailableparsertypes-09561c4e0fb505d5.md) · [官网](https://help.aliyun.com/zh/model-studio/api-bailian-2023-12-29-getavailableparsertypes)
- [ChangeParseSetting](../../raw/_short/api-bailian-2023-12-29-changeparsesetting-59a7c69675f499ad.md) · [官网](https://help.aliyun.com/zh/model-studio/api-bailian-2023-12-29-changeparsesetting)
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
- [Retrieve - 检索知识库](../../raw/_short/api-bailian-2023-12-29-retrieve-c8e6b8d718a30a84.md) · [官网](https://help.aliyun.com/zh/model-studio/api-bailian-2023-12-29-retrieve)
- [ListIndexDocuments - 查询知识库文件列表](../../raw/_short/api-bailian-2023-12-29-listindexdocuments-9f0db0388c421903.md) · [官网](https://help.aliyun.com/zh/model-studio/api-bailian-2023-12-29-listindexdocuments)
- [ListIndexFileDetails - 查询知识库文件详情](../../raw/_short/api-bailian-2023-12-29-listindexfiledetails-0e2036d0ef0d8fe8.md) · [官网](https://help.aliyun.com/zh/model-studio/api-bailian-2023-12-29-listindexfiledetails)
- [UpdateIndex - 更新知识库](../../raw/_short/api-bailian-2023-12-29-updateindex-551997e1d335e340.md) · [官网](https://help.aliyun.com/zh/model-studio/api-bailian-2023-12-29-updateindex)
- [DeleteIndexDocument - 删除知识库下的文件](../../raw/_short/api-bailian-2023-12-29-deleteindexdocument-0792a83f5a741348.md) · [官网](https://help.aliyun.com/zh/model-studio/api-bailian-2023-12-29-deleteindexdocument)
- [ListIndices - 查询知识库列表](../../raw/_short/api-bailian-2023-12-29-listindices-c555173be752eaaf.md) · [官网](https://help.aliyun.com/zh/model-studio/api-bailian-2023-12-29-listindices)
- [DeleteIndex - 删除知识库](../../raw/_short/api-bailian-2023-12-29-deleteindex-500502bd6df1c49c.md) · [官网](https://help.aliyun.com/zh/model-studio/api-bailian-2023-12-29-deleteindex)
- [ListChunks - 查询索引下的分片列表](../../raw/_short/api-bailian-2023-12-29-listchunks-30a6c87b93a583c6.md) · [官网](https://help.aliyun.com/zh/model-studio/api-bailian-2023-12-29-listchunks)
- [AddChunk - 新增切片](../../raw/_short/api-bailian-2023-12-29-addchunk-1607bcddf6713fd9.md) · [官网](https://help.aliyun.com/zh/model-studio/api-bailian-2023-12-29-addchunk)
- [UpdateChunk - 修改切片](../../raw/_short/api-bailian-2023-12-29-updatechunk-589b46fcc24261f8.md) · [官网](https://help.aliyun.com/zh/model-studio/api-bailian-2023-12-29-updatechunk)
- [DeleteFiles](../../raw/_short/api-bailian-2023-12-29-deletefiles-96ef0815114e4e37.md) · [官网](https://help.aliyun.com/zh/model-studio/api-bailian-2023-12-29-deletefiles)
- [GetIndexMonitor - 获取知识库监控数据](../../raw/_short/api-bailian-2023-12-29-getindexmonitor-3a609181d5c9c034.md) · [官网](https://help.aliyun.com/zh/model-studio/api-bailian-2023-12-29-getindexmonitor)
- [DeleteChunk - 删除切片](../../raw/_short/api-bailian-2023-12-29-deletechunk-d249422088735d90.md) · [官网](https://help.aliyun.com/zh/model-studio/api-bailian-2023-12-29-deletechunk)
- [版本说明](../../raw/application-api-reference/application-component-api-reference/api-bailian-2023-12-29-changeset.md) · [官网](https://help.aliyun.com/zh/model-studio/api-bailian-2023-12-29-changeset)
- [GetParseSettings - 获取类目解析设置](../../raw/_short/api-bailian-2023-12-29-getparsesettings-522514560c54f49f.md) · [官网](https://help.aliyun.com/zh/model-studio/api-bailian-2023-12-29-getparsesettings)
- [数据连接（原应用数据）](../../raw/_short/api-bailian-2023-12-29-dir-data-connection-origi-a1f7f2601bd6f7cf.md) · [官网](https://help.aliyun.com/zh/model-studio/api-bailian-2023-12-29-dir-data-connection-original-application-data)
- [ListCategory](../../raw/_short/api-bailian-2023-12-29-listcategory-2521532ef3e828b3.md) · [官网](https://help.aliyun.com/zh/model-studio/api-bailian-2023-12-29-listcategory)


