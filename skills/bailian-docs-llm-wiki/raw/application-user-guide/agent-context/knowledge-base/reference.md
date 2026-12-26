---
source_url: https://help.aliyun.com/zh/model-studio/rag/reference
---

# 监控与故障排查

从报错、旧内容、错误回答或用量异常入手，查找对应的日志和配置。

请求失败时，查看响应中的状态和错误码。请求成功但回答有误时，对照原文检查检索到的切片。

| 任务 | 相关文档 |
| --- | --- |
| 找不到请求，或需要检查延迟和用量 | [日志与监控](reference/rag-knowledge-base-log-monitoring.md) → [获取监控数据](../../../application-api-reference/rag-api/rag-api-knowledge-base/rag-api-get-index-monitor.md) |
| 回答仍引用旧版本 | [定时同步](data-connection-overview/data-sync-guide.md) → [文档管理](data-connection-overview/documents.md) → [Playground 调试](service/playground.md) |
| 没有召回、召回无关内容或回答不准确 | [检索与问答调优](reference/rag-optimization.md) |
| 出现鉴权失败或接口报错 | [身份认证](../../../application-api-reference/rag-api/rag-api-authentication.md) → [错误码](../../../application-api-reference/rag-api/rag-api-errors.md) |
| 请求被限流或导入超出上限 | [限流](../../../application-api-reference/rag-api/rag-api-rate-limits.md) → [容量与限制](reference/rag-knowledge-base-specifications.md) |
| 排查权限变更后的可见范围 | [钉钉权限同步](best-practices/acl-best-practice.md) |
| 了解存储、模型调用或规格费用 | [Knowledge（原 RAG） 计费](../../agent-billing/billing-for-knowledge-base.md) |
