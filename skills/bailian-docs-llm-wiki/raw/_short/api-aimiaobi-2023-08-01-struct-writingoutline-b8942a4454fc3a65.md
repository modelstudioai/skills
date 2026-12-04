---
source_url: https://help.aliyun.com/zh/model-studio/api-aimiaobi-2023-08-01-struct-writingoutline
---

# WritingOutline

| 名称 | 类型 | 描述 | 示例值 |
| --- | --- | --- | --- |
|  | object | 写作大纲 |  |
| WritingTips | string | 大纲写作要求、写作提示 | 大纲写作要求、写作提示 |
| OutlineId | string | 大纲唯一标识 | xxx |
| Outline | string | 大纲 | 大纲名称 |
| SearchKeyWordList | array | 大纲写作检索关键词列表 |  |
|  | string | 大纲写作检索关键词 | 检索关键词 |
| WordCount | string | 写作字数要求的描述。1K 字、2K 字，不低于 500 字。等等 | 写作字数要求的描述 |
| Articles | array | 大纲引用的文章列表 |  |
|  | OutlineWritingArticle | 大纲引用的文章 |  |
| Children | array | 子大纲列表 |  |
|  | WritingOutline | 子大纲 |  |
