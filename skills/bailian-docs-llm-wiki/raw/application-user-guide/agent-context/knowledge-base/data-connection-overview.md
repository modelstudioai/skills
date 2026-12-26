---
source_url: https://help.aliyun.com/zh/model-studio/data-connection-overview
---

# 创建知识库和接入数据

选择知识库规格和数据来源。文档已经入库时，可以更新文件、配置同步或调整文档标签。

创建知识库时可以直接上传文件。已有知识库可以[导入文档](data-connection-overview/documents.md)。更新文件用[定时同步](data-connection-overview/data-sync-guide.md)，同步数据库表用 [MySQL 数据源](data-connection-overview/mysql-connection.md)。

| 任务 | 相关文档 |
| --- | --- |
| 选择知识库规格，估算费用 | [创建知识库](data-connection-overview/rag-knowledge-base.md) → [Knowledge（原 RAG） 计费](../../agent-billing/billing-for-knowledge-base.md) |
| 导入本地文件或复制 OSS 对象 | [文件数据集](data-connection-overview/data-connection.md) → [文档管理](data-connection-overview/documents.md) |
| 覆盖或追加表格数据 | [表格数据集](data-connection-overview/table-data.md) |
| 从 RDS 或自建 MySQL 读取数据 | [MySQL 数据源](data-connection-overview/mysql-connection.md) |
| 定期同步 OSS、钉钉、飞书、语雀或 SharePoint | [定时同步](data-connection-overview/data-sync-guide.md) |
| 检查文档解析状态和切片质量 | [文档管理](data-connection-overview/documents.md) → [切片与向量化](data-connection-overview/chunking.md) |
| 按标签筛选文档 | [文档标签](data-connection-overview/auto-tag.md) |

创建前先确认是否需要[主题页面](best-practices/rag-wiki.md)或[按员工控制访问](best-practices/rag-acl.md)。不同规格支持的功能和计费方式不同。
