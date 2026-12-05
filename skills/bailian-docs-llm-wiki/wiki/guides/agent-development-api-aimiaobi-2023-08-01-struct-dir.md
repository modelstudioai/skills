# agent development api aimiaobi 2023 08 01 struct dir

本页汇总 AiMiaoBi（AI 全妙）API `aimiaobi-2023-08-01` 版本下的公共数据结构定义，涵盖选题、大纲检索、写作素材、溯源及文体模板等核心对象。这些结构在多个 API 接口的请求和响应中被复用，开发者可据此理解字段含义与嵌套关系。完整目录见 [数据结构](../../raw/_short/api-aimiaobi-2023-08-01-struct-dir-8d9cdd01a7255bee.md)。

---

## 数据结构总览

| 结构名称 | 用途 |
|---|---|
| **TopicSelection** | 选题对象，包含视角、摘要及大纲列表 |
| **WritingOutline** | 写作大纲，支持递归子大纲、检索关键词和字数要求 |
| **OutlineSearchResult** | 大纲检索结果，关联 query、大纲标识及素材列表 |
| **OutlineWritingArticle** | 新闻/素材对象，携带来源、发布时间及所属大纲信息 |
| **HottopicNews** | 热点新闻对象，含标题、内容、URL 及评论列表 |
| **GenerateTraceability** | 生成内容溯源对象，记录引用新闻及文中索引位置 |
| **WritingStyleTemplateDefine** | 写作文体模板定义，包含表单字段列表和示例 |
| **WritingStyleTemplateField** | 文体模板的单个表单字段定义，支持多种前端组件类型 |

---

## 核心结构详解

### TopicSelection — 选题

用于描述一个选题方案，包含选题视角（`Point`）、摘要（`Summary`）以及大纲列表（`Outlines`）。每个大纲项包含 `Outline`（大纲文本）和 `Summary`（大纲摘要）。详见 [TopicSelection](../../raw/_short/api-aimiaobi-2023-08-01-struct-topicselection-ca6fa6605ea7a8a7.md)。

### WritingOutline — 写作大纲

树形递归结构，关键字段：

| 字段 | 类型 | 说明 |
|---|---|---|
| `OutlineId` | string | 大纲唯一标识 |
| `Outline` | string | 大纲名称 |
| `WritingTips` | string | 写作要求/提示 |
| `WordCount` | string | 字数要求描述（如"1K 字""不低于 500 字"） |
| `SearchKeyWordList` | array\<string\> | 检索关键词列表 |
| `Articles` | array\<OutlineWritingArticle\> | 引用的素材文章 |
| `Children` | array\<WritingOutline\> | 子大纲（递归） |

### OutlineSearchResult — 大纲检索结果

将检索 query 与匹配的大纲及素材关联起来：

- `Query`：检索语句
- `Outline` / `OutlineId`：匹配的大纲及其 ID
- `PrimaryOutline`：所属一级大纲
- `Articles`：类型为 `OutlineWritingArticle` 的素材数组

### OutlineWritingArticle — 素材/新闻对象

在 `WritingOutline.Articles` 和 `OutlineSearchResult.Articles` 中复用，字段包括 `Url`、`Title`、`Content`、`PubTime`、`SearchSource`（检索源编码）、`SearchSourceName`（检索源名称）、`PrimaryOutline`（一级大纲归属）、`Outline`（叶子大纲归属）。详见 [OutlineWritingArticle](../../raw/_short/api-aimiaobi-2023-08-01-struct-outlinewritingart-7df9620fedc7db99.md)。

### HottopicNews — 热点新闻

包含 `Title`、`Content`、`Url` 及 `Comments`（评论数组，每项含 `Text` 字段）。用于热点话题相关接口返回。

### GenerateTraceability — 溯源

用于标注生成内容的引用来源，核心字段：

| 字段 | 类型 | 说明 |
|---|---|---|
| `News` | array\<object\> | 溯源新闻列表 |
| `News[].Url` | string | 来源 URL |
| `News[].Title` | string | 来源标题 |
| `News[].PubTime` | string | 发布时间 |
| `News[].SearchSource` | string | 检索源唯一标识 |
| `News[].SearchSourceName` | string | 检索源名称 |
| `News[].Index` | integer | 文中引用索引，从 1 开始，对应 `n` 标记 |

### WritingStyleTemplateDefine & WritingStyleTemplateField — 文体模板

`WritingStyleTemplateDefine` 定义一套文体模板，包含：
- `Fields`：`WritingStyleTemplateField` 数组，描述表单字段
- `Example`：示例键值对数组（`Key` + `Value`）

`WritingStyleTemplateField` 是表单字段的完整定义，支持丰富的约束和 UI 配置：

| 字段 | 说明 |
|---|---|
| `Key` / `Name` | 字段标识与显示名 |
| `Required` / `BuildIn` | 是否必填 / 是否内置 |
| `Type` | 前端组件类型，可选值：`input`、`textArea`、`inputNumber`、`datePicker`、`segmented`、`select`、`inputWord`、`inputTree` |
| `Min` / `Max` | 数值范围约束 |
| `MinLength` / `MaxLength` | 字符长度约束 |
| `MaxItem` / `MinItemLength` / `MaxItemLength` | 数组元素个数及元素长度约束 |
| `Enums` | 枚举选项列表，每项含 `Key`、`Name`、`CascadingFields` |
| `CascadingFields` | 级联字段定义（递归引用自身） |
| `InitialValue` | 初始值 |
| `Style` | 前端样式对象，含 `Placeholder`、`Suffix`、`Description`、`Format`、`ShowTime` |

详见 [WritingStyleTemplateField](../../raw/_short/api-aimiaobi-2023-08-01-struct-writingstyletempl-0bda4003ff632a24.md)。

---

## 结构间引用关系

```
TopicSelection
  └─ Outlines[] (内联 object)

WritingOutline
  ├─ Articles[] → OutlineWritingArticle
  └─ Children[] → WritingOutline (递归)

OutlineSearchResult
  └─ Articles[] → OutlineWritingArticle

GenerateTraceability
  └─ News[] (内联 object，字段与 OutlineWritingArticle 部分重叠)

WritingStyleTemplateDefine
  ├─ Fields[] → WritingStyleTemplateField
  └─ Example[] (内联 Key/Value)

WritingStyleTemplateField
  └─ CascadingFields[] → WritingStyleTemplateField (递归)
```

---

## 注意事项

> **注意**：`GenerateTraceability.News` 中的 `SearchSource` 描述为"检索源唯一标识"，而 `OutlineWritingArticle.SearchSource` 描述为"检索源编码"。两者语义相近但措辞不同，实际使用时应以接口返回值为准，确认是否为同一编码体系。

> **注意**：`WritingStyleTemplateField.Type` 的文档示例值为 `media`，但该值不在列出的可选值集合（`input`、`textArea`、`inputNumber` 等）中。开发时请以可选值列表为准，`media` 可能为旧版或特殊扩展类型。

- `WritingOutline.WordCount` 类型为 **string** 而非 integer，其值为自然语言描述（如"1K 字""不低于 500 字"），解析时需做文本处理。
- `GenerateTraceability.Index` 从 **1** 开始计数，对应正文中的 `1`、`2` 等引用标记。
- `WritingOutline.Children` 和 `WritingStyleTemplateField.CascadingFields` 均为递归结构，遍历时注意设置深度上限以防无限循环。

## 来源文档

- [数据结构](../../raw/_short/api-aimiaobi-2023-08-01-struct-dir-8d9cdd01a7255bee.md) · [官网](https://help.aliyun.com/zh/model-studio/api-aimiaobi-2023-08-01-struct-dir)
- [HottopicNews](../../raw/_short/api-aimiaobi-2023-08-01-hottopicnews-779e2b5c8de53e3e.md) · [官网](https://help.aliyun.com/zh/model-studio/api-aimiaobi-2023-08-01-hottopicnews)
- [GenerateTraceability](../../raw/_short/api-aimiaobi-2023-08-01-struct-generatetraceabil-619a2841f2a0d3b2.md) · [官网](https://help.aliyun.com/zh/model-studio/api-aimiaobi-2023-08-01-struct-generatetraceability)
- [OutlineSearchResult](../../raw/_short/api-aimiaobi-2023-08-01-struct-outlinesearchresu-ecc7ccc1567368c1.md) · [官网](https://help.aliyun.com/zh/model-studio/api-aimiaobi-2023-08-01-struct-outlinesearchresult)
- [OutlineWritingArticle](../../raw/_short/api-aimiaobi-2023-08-01-struct-outlinewritingart-7df9620fedc7db99.md) · [官网](https://help.aliyun.com/zh/model-studio/api-aimiaobi-2023-08-01-struct-outlinewritingarticle)
- [WritingOutline](../../raw/_short/api-aimiaobi-2023-08-01-struct-writingoutline-b8942a4454fc3a65.md) · [官网](https://help.aliyun.com/zh/model-studio/api-aimiaobi-2023-08-01-struct-writingoutline)
- [TopicSelection](../../raw/_short/api-aimiaobi-2023-08-01-struct-topicselection-ca6fa6605ea7a8a7.md) · [官网](https://help.aliyun.com/zh/model-studio/api-aimiaobi-2023-08-01-struct-topicselection)
- [WritingStyleTemplateDefine](../../raw/_short/api-aimiaobi-2023-08-01-struct-writingstyletempl-aeaddfc8c9bfdfc2.md) · [官网](https://help.aliyun.com/zh/model-studio/api-aimiaobi-2023-08-01-struct-writingstyletemplatedefine)
- [WritingStyleTemplateField](../../raw/_short/api-aimiaobi-2023-08-01-struct-writingstyletempl-0bda4003ff632a24.md) · [官网](https://help.aliyun.com/zh/model-studio/api-aimiaobi-2023-08-01-struct-writingstyletemplatefield)


