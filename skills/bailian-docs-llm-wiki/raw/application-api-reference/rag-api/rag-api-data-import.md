---
source_url: https://help.aliyun.com/zh/model-studio/rag-api-data-import
---

# 准备数据集和文件

查找上传、文件注册、解析状态、数据集、类目和权限管理接口。

[本地上传](rag-api-data-import/rag-api-upload-lease.md) · [OSS 导入](rag-api-data-import/rag-api-oss-import.md) · [自有存储](rag-api-data-import/rag-api-add-connector.md#kb-in-fileConnectorConfig--storeType) · [文件权限](rag-api-data-import/rag-api-batch-update-file-acl.md)

本地文件需先申请上传租约，向签名地址 PUT 原始文件，再注册文件并检查解析状态。

| 要完成的任务 | 从这里开始 |
| --- | --- |
| 上传本地文件并获取文件 ID | [申请上传租约](rag-api-data-import/rag-api-upload-lease.md) → [注册文件](rag-api-data-import/rag-api-add-file.md) → [查询源文件和解析状态](rag-api-data-import/rag-api-describe-file.md) |
| 导入 OSS 对象或查询已有文件 | [OSS 批量导入](rag-api-data-import/rag-api-oss-import.md) → [查询文件列表](rag-api-data-import/rag-api-list-file.md) → [查询源文件和解析状态](rag-api-data-import/rag-api-describe-file.md) |
| 删除数据集中的源文件 | [删除数据集文件](rag-api-data-import/rag-api-delete-file.md) |
| 维护检索标签 | [批量更新标签](rag-api-data-import/rag-api-batch-update-tag.md) → [自动打标并按标签检索](../../application-user-guide/agent-context/knowledge-base/data-connection-overview/auto-tag.md) |
| 查找或创建数据集 | [查询数据集](rag-api-data-import/rag-api-get-connector.md) → [新增数据集](rag-api-data-import/rag-api-add-connector.md) |
| 按身份控制文件访问 | [企业版文档权限（ACL）](../../application-user-guide/agent-context/knowledge-base/best-practices/rag-acl.md) → [开启或关闭数据集 ACL](rag-api-data-import/rag-api-update-connector.md) → [批量更新文件 ACL](rag-api-data-import/rag-api-batch-update-file-acl.md) |
| 查询、创建或清理类目 | [查询类目列表](rag-api-data-import/rag-api-list-category.md) → [新增类目](rag-api-data-import/rag-api-add-category.md) → [删除类目](rag-api-data-import/rag-api-delete-category.md) |

文件解析完成后，[新建知识库](rag-api-knowledge-base/rag-api-create-index.md)或[追加到已有库](rag-api-sync-jobs/rag-api-submit-sync-job.md)。完整上传示例见[知识库 API 指南](../../application-user-guide/agent-context/knowledge-base/integration/rag-knowledge-base-api-guide.md#complete-examples)。
