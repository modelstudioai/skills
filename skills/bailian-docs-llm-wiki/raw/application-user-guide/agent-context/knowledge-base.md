---
source_url: https://help.aliyun.com/zh/model-studio/knowledge-base
---

# 知识库（Knowledge，原 RAG）

了解知识库如何检索文档和生成回答，选择适合应用的数据源与调用方式。

阿里云百炼 Knowledge（原 RAG）将文档解析成切片并构建索引。检索返回相关内容，问答用这些内容生成可追溯到原文的回答。

<a id="快速入口"></a>

<a id="h-rag-entries"></a>

## 快速入口

-   通过[快速开始](knowledge-base/quickstart.md)上传示例商品说明，提问查询手机价格并在引用中核对原文标价，快速体验建库与问答全流程。
-   如果**已有文档搜索类知识库**，等索引就绪后，用同一业务空间的 API Key 和知识库 ID [直接检索](knowledge-base/integration/rag-knowledge-base-api-guide.md#fa1aa9ede9zck)。只有本地文件时，可以[用 Python、cURL 或 Node.js 建库](knowledge-base/integration/rag-knowledge-base-api-guide.md#complete-examples)。
-   如果**回答不符合预期**，先[查看原文切片](knowledge-base/service/playground.md)。如果命中的是旧内容，[逐步检查同步状态](knowledge-base/data-connection-overview/data-sync-guide.md#check-update)。如果切片正确但回答有误，[检查回答和生成参数](knowledge-base/reference/rag-optimization.md#h-ragopt-diagnose)。

<a id="按任务查找文档"></a>

<a id="by-task"></a>

## 按任务查找文档

| 当前任务 | 操作指引 |
| --- | --- |
| 了解数据集、索引和服务的关系 | [核心概念](knowledge-base/concepts.md) |
| 接入文件、数据库或在线文档并保持更新 | [建库与数据接入](knowledge-base/data-connection-overview.md) |
| 检查命中结果、调试引用并发布服务 | [检索与问答](knowledge-base/service.md) |
| 从自建应用、终端或智能体发起调用 | [应用集成](knowledge-base/integration.md) → [Knowledge API（原 RAG API）](../../application-api-reference/rag-api.md) |
| 整理主题页面，或按员工身份限制可见文档 | [Wiki 与文档权限](knowledge-base/best-practices.md) |
| 检查日志、容量、费用和服务异常 | [监控与排障](knowledge-base/reference.md) → [Knowledge（原 RAG）计费](../agent-billing/billing-for-knowledge-base.md) |

<a id="需要主题页面或文档权限时"></a>

<a id="extensions"></a>

## 需要主题页面或文档权限时

旗舰版和企业版的基础文档问答可以开启[Wiki 与本体知识图谱](knowledge-base/best-practices/rag-wiki.md)。系统把文档整理为可检索的主题页面，按页面关联构建图谱。可将页面和切片结合使用。

[企业版文档权限](knowledge-base/best-practices/rag-acl.md)支持同步钉钉、飞书和 SharePoint 的源端权限，也支持为本地和 OSS 文件设置自定义（`bailian`）身份标签。按[钉钉示例](knowledge-base/best-practices/acl-best-practice.md)验证不同员工能看到的结果。
