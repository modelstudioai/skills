---
source_url: https://help.aliyun.com/zh/model-studio/rag-start-using
---

# 开始使用知识库

根据手头的文件或知识库选择第一步。

-   [快速开始](quickstart.md)提供了一份商品说明。上传后，询问手机价格，在引用中查看标价。
-   如果**已有文档搜索类知识库**，等索引就绪后，用同一业务空间的 API Key 和知识库 ID [直接检索](integration/rag-knowledge-base-api-guide.md#fa1aa9ede9zck)。只有本地文件时，可以[用 Python、cURL 或 Node.js 建库](integration/rag-knowledge-base-api-guide.md#complete-examples)。
-   如果**回答不符合预期**，先[查看原文切片](service/playground.md)。如果命中的是旧内容，[逐步检查同步状态](data-connection-overview/data-sync-guide.md#check-update)。如果切片正确但回答有误，[检查回答和生成参数](reference/rag-optimization.md#h-ragopt-diagnose)。

了解[核心概念](concepts.md)或[查看全部任务](../knowledge-base.md)。
