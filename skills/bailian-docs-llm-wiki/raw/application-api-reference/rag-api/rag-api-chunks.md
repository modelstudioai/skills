---
source_url: https://help.aliyun.com/zh/model-studio/rag-api-chunks
---

# 维护切片

按文档列出切片，新增、修改或删除切片后验证检索结果。

[列出切片](rag-api-chunks/rag-api-list-chunks.md) · [新增](rag-api-chunks/rag-api-add-chunk.md) · [更新](rag-api-chunks/rag-api-update-chunk.md) · [删除](rag-api-chunks/rag-api-delete-chunk.md)

先按文档查出切片 ID。修改前记录原文，保存后用同一问题复测。 新增后重新查询切片列表，从 `data.nodes[].metadata._id` 获取切片 ID。

| 要完成的任务 | 从这里开始 |
| --- | --- |
| 定位命中的原文 | [查询文档列表](rag-api-documents/rag-api-list-documents.md) → [查询切片列表](rag-api-chunks/rag-api-list-chunks.md) |
| 补充内容或更新已有切片 | [新增切片](rag-api-chunks/rag-api-add-chunk.md) → [更新切片](rag-api-chunks/rag-api-update-chunk.md) |
| 移除错误切片并复查结果 | [删除切片](rag-api-chunks/rag-api-delete-chunk.md) → [单库检索（Retrieve）](knowledge/rag-api-retrieve.md) |
