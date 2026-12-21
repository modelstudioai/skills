---
source_url: https://help.aliyun.com/zh/model-studio/api-bailian-2023-12-29-dir-data-connection-original-application-data
---

# 数据连接（原应用数据）

通过阿里云 OpenAPI 管理类目、文件、解析设置、数据表和连接器。

使用阿里云 OpenAPI（bailian 2023-12-29）和 AccessKey 将文件导入数据中心。要用这些文件创建知识库，请参见[知识库 OpenAPI SDK 示例](sdk-create-a4857e0f5751242b.md#example-create)或[知识库接口目录](api-bailian-2023-12-29-dir-knowledge-base-f6f202ad9694348f.md)。如果您使用百炼 API Key，请从[知识库 API 指南](../application-user-guide/agent-context/knowledge-base/integration/rag-knowledge-base-api-guide.md)开始。

<a id="上传和管理文件"></a>

<a id="openapi-files"></a>

## 上传和管理文件

本地文件先申请租约，按租约上传后调用 `AddFile` 注册，再用 `DescribeFile` 检查解析状态。已有 OSS 授权时可直接导入。

-   [ApplyFileUploadLease - 申请文件上传租约](api-bailian-2023-12-29-applyfileuploadlease-39e8ca15e0e9561a.md)
-   [AddFile - 添加文件](api-bailian-2023-12-29-addfile-8c254b3500bc50bc.md)
-   [DescribeFile - 查询文件详情](api-bailian-2023-12-29-describefile-020886c28a208bf2.md)
-   [AddFilesFromAuthorizedOss - 从已授权的 OSS 导入文件](api-bailian-2023-12-29-addfilesfromauthorizedoss-879556d685a301b3.md)
-   [ListFile - 查询文件列表](api-bailian-2023-12-29-listfile-360209e3a2479f14.md)
-   [UpdateFileTag - 更新文件标签](api-bailian-2023-12-29-updatefiletag-f84d2af6a45d6553.md)
-   [BatchUpdateFileTag - 批量更新文件标签](api-bailian-2023-12-29-batchupdatefiletag-34a8f009de66cb8b.md)
-   [DeleteFile - 删除文件](api-bailian-2023-12-29-deletefile-7e0409a458195fe2.md)
-   [DeleteFiles - 批量删除文件](api-bailian-2023-12-29-deletefiles-96ef0815114e4e37.md)

<a id="管理类目"></a>

<a id="openapi-categories"></a>

## 管理类目

-   [ListCategory - 查询类目列表](api-bailian-2023-12-29-listcategory-2521532ef3e828b3.md)
-   [AddCategory - 创建类目](api-bailian-2023-12-29-addcategory-e2fe0e0435ed504e.md)
-   [DeleteCategory - 删除类目](api-bailian-2023-12-29-deletecategory-9838436bd2db3113.md)

<a id="配置文件解析"></a>

<a id="openapi-parsing"></a>

## 配置文件解析

-   [GetParseSettings - 获取类目解析设置](api-bailian-2023-12-29-getparsesettings-522514560c54f49f.md)
-   [GetAvailableParserTypes - 获取文件支持的解析器类型](api-bailian-2023-12-29-getavailableparsertypes-09561c4e0fb505d5.md)
-   [ChangeParseSetting - 修改解析设置](api-bailian-2023-12-29-changeparsesetting-59a7c69675f499ad.md)

<a id="管理连接器"></a>

<a id="openapi-connectors"></a>

## 管理连接器

-   [AddConnector - 创建连接器](api-bailian-2023-12-29-addconnector-7a3c9650409710fe.md)
-   [GetConnector - 查询连接器](api-bailian-2023-12-29-getconnector-cb2e485a0efd52f7.md)
-   [UpdateConnector - 更新连接器](api-bailian-2023-12-29-updateconnector-6a24905a7d201597.md)

<a id="管理数据表"></a>

<a id="openapi-tables"></a>

## 管理数据表

-   [AddTable - 添加数据表](api-bailian-2023-12-29-addtable-6726351659db288d.md)
-   [UpdateTableFromAuthorizedOss - 从已授权的 OSS 更新数据表](api-bailian-2023-12-29-updatetablefromauthorized-d7436828bcf51602.md)
