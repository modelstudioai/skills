---
source_url: https://help.aliyun.com/zh/model-studio/api-aimiaobi-2023-08-01-struct-generatetraceability
---

# GenerateTraceability

| 名称 | 类型 | 描述 | 示例值 |
| --- | --- | --- | --- |
|  | object | 溯源对象 |  |
| News | array<object> | 溯源新闻列表 |  |
|  | object | 溯源新闻对象 |  |
| Url | string | URL | [http://www.example.com/xxx.html](http://www.example.com/xxx.html) |
| Title | string | 标题 | 新闻标题 |
| PubTime | string | 发布时间 | 2024-01-22 10:29:00 |
| SearchSourceName | string | 检索源名称 | 检索源编码 |
| SearchSource | string | 检索源唯一标识 | 检索源唯一标识 |
| Index | integer | 对于原文文章中的索引 n（从 1 开始）：\[\[n\]\] | 2 |
