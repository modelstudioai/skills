---
source_url: https://help.aliyun.com/zh/model-studio/rag-api
---

# Knowledge API（原 RAG API）

查找 Knowledge API 的鉴权、检索、问答、文档导入和服务管理接口。

[鉴权](rag-api/rag-api-authentication.md) · [按接口查找](rag-api/rag-api-overview.md#h-ragapi-overview-list) · [错误码](rag-api/rag-api-errors.md) · [限流](rag-api/rag-api-rate-limits.md)

本目录使用百炼 API Key 和业务空间 ID。如果已有 AccessKey 签名代码，请查看[两套接口的区别](rag-api/rag-api-overview.md#h-ragapi-overview-openapi)，或直接进入[知识库 OpenAPI](../_short/api-bailian-2023-12-29-dir-knowledge-base-f6f202ad9694348f.md)。

| 任务 | 相关文档 |
| --- | --- |
| 第一次调用，核对请求地址和凭证 | [身份认证](rag-api/rag-api-authentication.md) → [API 概览](rag-api/rag-api-overview.md) → [知识库 API 指南](../application-user-guide/agent-context/knowledge-base/integration/rag-knowledge-base-api-guide.md) |
| 已有知识库 ID 或已发布的服务 ID | [检索与问答](rag-api/knowledge.md) |
| 从本地文件或 OSS 开始建库 | [数据集与文件](rag-api/rag-api-data-import.md) → [知识库管理](rag-api/rag-api-knowledge-base.md) |
| 已有知识库，导入一批新文档 | [文档导入](rag-api/rag-api-sync-jobs.md) → [库内文档](rag-api/rag-api-documents.md) |
| 核对或修改检索到的文本 | [切片管理](rag-api/rag-api-chunks.md) |
| 配置并发布一个服务 | [服务管理](rag-api/rag-api-agents.md) |
| 生成主题页面，检查或回滚内容 | [Wiki 生成](rag-api/rag-api-wiki-generation.md) → [Wiki 页面与版本](rag-api/rag-api-wiki-pages.md) |
| 处理异常或限流 | [错误码](rag-api/rag-api-errors.md) → [限流](rag-api/rag-api-rate-limits.md) |

用 AccessKey 上传文件时，请从[数据连接 OpenAPI](../_short/api-bailian-2023-12-29-dir-data-connection-origi-a1f7f2601bd6f7cf.md)或[完整 SDK 示例](../_short/rag-knowledge-base-openapi-sdk-9fd2b17f7fd77878.md)开始。
