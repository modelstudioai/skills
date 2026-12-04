---
source_url: https://help.aliyun.com/zh/model-studio/api-aimiaobi-2023-08-01-struct-outlinesearchresult
---

# OutlineSearchResult

| 名称 | 类型 | 描述 | 示例值 |
| --- | --- | --- | --- |
|  | object | 大纲检索结果 |  |
| Query | string | 检索的 query | 高校环保义卖案例 大学生旧物循环利用率的文章 |
| Outline | string | 检索的大纲 | 晨光中的自律：清晨6:30的校园 |
| OutlineId | string | 大纲唯一标识 | xxxxxx |
| PrimaryOutline | string | 一级大纲 | 大学生正能量的一天 |
| Articles | array | 检索到的素材列表 |  |
|  | OutlineWritingArticle | 检索到的素材 |  |
