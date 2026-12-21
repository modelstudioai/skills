---
source_url: https://help.aliyun.com/zh/model-studio/rag-api-wiki-pages
---

# 维护 Wiki 页面和版本

使用 Wiki 页面和版本接口浏览、编辑、恢复或删除页面。

[查询页面](rag-api-wiki-pages/rag-api-wiki-list-pages.md) · [更新正文](rag-api-wiki-pages/rag-api-wiki-update-page.md) · [比较版本](rag-api-wiki-pages/rag-api-wiki-list-revisions.md) · [回滚](rag-api-wiki-pages/rag-api-wiki-revert-page.md)

按 `slug` 查询正文，保存返回的 `wiki_page_id` 和 `version`。回滚前比较目标版本和当前版本。

| 要完成的任务 | 从这里开始 |
| --- | --- |
| 查看页面和正文 | [查询页面列表](rag-api-wiki-pages/rag-api-wiki-list-pages.md) → [查询页面详情](rag-api-wiki-pages/rag-api-wiki-get-page.md) |
| 创建页面或修改已有页面 | [新建页面](rag-api-wiki-pages/rag-api-wiki-create-page.md) → [更新页面](rag-api-wiki-pages/rag-api-wiki-update-page.md) |
| 查历史版本，确认差异后恢复 | [查询版本列表](rag-api-wiki-pages/rag-api-wiki-list-revisions.md) → [查询版本详情](rag-api-wiki-pages/rag-api-wiki-get-revision.md) → [回滚页面](rag-api-wiki-pages/rag-api-wiki-revert-page.md) |
| 核对链接影响再删除页面 | [查询链接图谱](rag-api-wiki-generation/rag-api-wiki-graph.md) → [删除页面](rag-api-wiki-pages/rag-api-wiki-delete-page.md) |
