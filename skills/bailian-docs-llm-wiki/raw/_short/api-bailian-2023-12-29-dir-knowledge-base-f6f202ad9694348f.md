---
source_url: https://help.aliyun.com/zh/model-studio/api-bailian-2023-12-29-dir-knowledge-base
---

# 知识库

使用 AccessKey 签名调用知识库 OpenAPI。按操作顺序查找 SDK 示例和方法。

已有阿里云 SDK 和 AccessKey 签名配置时，从[知识库 OpenAPI SDK 示例](rag-knowledge-base-openapi-sdk-9fd2b17f7fd77878.md)开始。使用百炼 API Key 时，查看[知识库 API 指南](../application-user-guide/agent-context/knowledge-base/integration/rag-knowledge-base-api-guide.md)。

<a id="创建-导入与检索"></a>

<a id="build"></a>

## 创建、导入与检索

先在[数据连接](api-bailian-2023-12-29-dir-data-connection-origi-a1f7f2601bd6f7cf.md)中注册文件。新建库用 `CreateIndex` 和 `SubmitIndexJob`，追加用 `SubmitIndexAddDocumentsJob`。两者都用 `GetIndexJobStatus` 查询进度。

-   [CreateIndex - 创建知识库](api-bailian-2023-12-29-createindex-8bc613c75f8af371.md)
-   [SubmitIndexJob - 提交知识库创建任务](api-bailian-2023-12-29-submitindexjob-63b38294171880d4.md)
-   [GetIndexJobStatus - 查询知识库创建或追加任务状态](api-bailian-2023-12-29-getindexjobstatus-1e88b6ccfffe0fe4.md)
-   [Retrieve - 检索知识库](api-bailian-2023-12-29-retrieve-c8e6b8d718a30a84.md)
-   [SubmitIndexAddDocumentsJob - 提交知识库文件追加任务](api-bailian-2023-12-29-submitindexadddocumentsjo-ec4f5cf285e2c447.md)

<a id="文档与切片"></a>

<a id="docs"></a>

## 文档与切片

-   [ListIndexDocuments - 查询知识库文件列表](api-bailian-2023-12-29-listindexdocuments-9f0db0388c421903.md)
-   [ListIndexFileDetails - 查询知识库文件详情](api-bailian-2023-12-29-listindexfiledetails-0e2036d0ef0d8fe8.md)
-   [DeleteIndexDocument - 删除知识库下的文件](api-bailian-2023-12-29-deleteindexdocument-0792a83f5a741348.md)
-   [ListChunks - 查询索引下的分片列表](api-bailian-2023-12-29-listchunks-30a6c87b93a583c6.md)
-   [AddChunk - 新增切片](api-bailian-2023-12-29-addchunk-1607bcddf6713fd9.md)
-   [UpdateChunk - 修改切片](api-bailian-2023-12-29-updatechunk-589b46fcc24261f8.md)
-   [DeleteChunk - 删除切片](api-bailian-2023-12-29-deletechunk-d249422088735d90.md)

<a id="管理与监控"></a>

<a id="management"></a>

## 管理与监控

-   [ListIndices - 查询知识库列表](api-bailian-2023-12-29-listindices-c555173be752eaaf.md)
-   [UpdateIndex - 更新知识库](api-bailian-2023-12-29-updateindex-551997e1d335e340.md)
-   [GetIndexMonitor - 获取知识库监控数据](api-bailian-2023-12-29-getindexmonitor-3a609181d5c9c034.md)
-   [DeleteIndex - 删除知识库](api-bailian-2023-12-29-deleteindex-500502bd6df1c49c.md)
