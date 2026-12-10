# agent development api aimiaobi 2023 08 01 struct dir

本页汇总 AI 妙笔（AiMiaoBi）API `2023-08-01` 版本中使用的公共数据结构，涵盖选题、大纲、素材检索、溯源及写作文体模板等核心对象。这些结构在多个 API 接口的请求和响应中被复用，开发者可据此理解字段含义并正确解析返回数据。完整的数据结构索引见 [数据结构](../../raw/_short/api-aimiaobi-2023-08-01-struct-dir-8d9cdd01a7255bee.md)。

---

## 数据结构总览

| 结构名称 | 用途 |
|---|---|
| TopicSelection | 选题对象，包含视角、摘要及大纲列表 |
| WritingOutline | 写作大纲，支持递归子大纲 |
| OutlineSearchResult | 大纲检索结果，关联素材列表 |
| OutlineWritingArticle | 新闻或素材对象 |
| HottopicNews | 热点新闻对象，含评论列表 |
| GenerateTraceability | 生成内容的溯源信息 |
| WritingStyleTemplateDefine | 写作文体模板定义 |
| WritingStyleTemplateField | 文体模板表单字段定义 |

---

## 选题与大纲

### TopicSelection

选题对象，描述一个写作选题的视角和大纲结构。详见 [TopicSelection](../../raw/_short/api-aimiaobi-2023-08-01-struct-topicselection-ca6fa6605ea7a8a7.md)。

| 字段 | 类型 | 说明 |
|---|---|---|
| Point | string | 选题视角 |
| Summary | string | 选题摘要 |
| Outlines | array\<object\> | 选题大纲列表，每项含 `Outline`（大纲文本）和 `Summary`（大纲摘要） |

### WritingOutline

写作大纲对象，支持树形递归结构（`Children` 字段引用自身类型）。详见 [WritingOutline](../../raw/_short/api-aimiaobi-2023-08-01-struct-writingoutline-b8942a4454fc3a65.md)。

| 字段 | 类型 | 说明 |
|---|---|---|
| OutlineId | string | 大纲唯一标识 |
| Outline | string | 大纲名称 |
| WritingTips | string | 写作要求 / 提示 |
| WordCount | string | 字数要求描述（如"1K 字""不低于 500 字"） |
| SearchKeyWordList | array\<string\> | 检索关键词列表 |
| Articles | array\<OutlineWritingArticle\> | 引用的素材列表 |
| Children | array\<WritingOutline\> | 子大纲列表（递归） |

> **注意**：`WordCount` 类型为 `string` 而非数值，其值为自然语言描述，解析时不要直接做数值转换。

---

## 素材与检索

### OutlineSearchResult

大纲检索结果，将检索 query 与匹配到的大纲及素材关联起来。

| 字段 | 类型 | 说明 |
|---|---|---|
| Query | string | 检索 query |
| Outline | string | 匹配的大纲文本 |
| OutlineId | string | 大纲唯一标识 |
| PrimaryOutline | string | 所属一级大纲 |
| Articles | array\<OutlineWritingArticle\> | 检索到的素材列表 |

### OutlineWritingArticle

新闻或素材对象，同时被 `OutlineSearchResult.Articles` 和 `WritingOutline.Articles` 引用。详见 [OutlineWritingArticle](../../raw/_short/api-aimiaobi-2023-08-01-struct-outlinewritingart-7df9620fedc7db99.md)。

| 字段 | 类型 | 说明 |
|---|---|---|
| Url | string | 新闻 URL |
| Title | string | 标题 |
| Content | string | 内容正文 |
| SearchSource | string | 检索源编码 |
| SearchSourceName | string | 检索源名称 |
| PubTime | string | 发布时间（格式示例：`2023-04-11 06:14:07`） |
| PrimaryOutline | string | 所属一级大纲 |
| Outline | string | 所属叶子大纲 |

### HottopicNews

热点新闻对象，包含评论列表。

| 字段 | 类型 | 说明 |
|---|---|---|
| Title | string | 新闻标题 |
| Content | string | 新闻内容 |
| Url | string | 新闻 URL |
| Comments | array\<object\> | 评论列表，每项含 `Text`（评论内容） |

---

## 溯源

### GenerateTraceability

用于标记生成内容所引用的原始来源，支持按索引回溯到原文中的引用位置。详见 [GenerateTraceability](../../raw/_short/api-aimiaobi-2023-08-01-struct-generatetraceabil-619a2841f2a0d3b2.md)。

| 字段 | 类型 | 说明 |
|---|---|---|
| News | array\<object\> | 溯源新闻列表 |

`News` 数组中每个对象的字段：

| 字段 | 类型 | 说明 |
|---|---|---|
| Url | string | 来源 URL |
| Title | string | 来源标题 |
| PubTime | string | 发布时间 |
| SearchSourceName | string | 检索源名称 |
| SearchSource | string | 检索源唯一标识 |
| Index | integer | 原文中的引用索引，从 **1** 开始，对应原文中的 `n` 标记 |

> **注意**：`Index` 从 1 开始计数，不是 0。在渲染溯源标记时需与生成文本中的 `n` 占位符一一对应。

---

## 写作文体模板

### WritingStyleTemplateDefine

文体模板的顶层定义，包含表单字段列表和示例值。

| 字段 | 类型 | 说明 |
|---|---|---|
| Fields | array\<WritingStyleTemplateField\> | 模板表单字段列表 |
| Example | array\<object\> | 表单示例，每项含 `Key`（字段 KEY）和 `Value`（示例值） |

### WritingStyleTemplateField

单个表单字段的完整定义，支持多种前端组件类型和校验规则。详见 [WritingStyleTemplateField](../../raw/_short/api-aimiaobi-2023-08-01-struct-writingstyletempl-0bda4003ff632a24.md)。

**基础属性：**

| 字段 | 类型 | 说明 |
|---|---|---|
| Key | string | 字段唯一 KEY |
| Name | string | 字段显示名称 |
| Required | boolean | 是否必填 |
| BuildIn | boolean | 是否为内置字段 |
| InitialValue | string | 初始值 |

**校验约束：**

| 字段 | 类型 | 说明 |
|---|---|---|
| MinLength / MaxLength | integer | 字符长度范围 |
| Min / Max | number | 数值范围 |
| MinItemLength / MaxItemLength | integer | 数组元素长度范围 |
| MaxItem | integer | 数组最大元素个数 |

**枚举与级联：**

| 字段 | 类型 | 说明 |
|---|---|---|
| Enums | array\<object\> | 枚举值列表，每项含 `Key`、`Name`、`CascadingFields`（级联字段 KEY 列表） |
| CascadingFields | array\<WritingStyleTemplateField\> | 级联字段定义（递归引用自身） |

**前端样式（Style 对象）：**

| 字段 | 类型 | 说明 |
|---|---|---|
| Type | string | 组件类型，可选值：`input`、`textArea`、`inputNumber`、`datePicker`、`segmented`、`select`、`inputWord`、`inputTree` |
| Placeholder | string | 输入框占位符 |
| Suffix | string | 后缀（展示单位） |
| Description | string | 提示文案 |
| Format | string | 日期格式（如 `yyyy-mm-dd`） |
| ShowTime | boolean | 日期选择器是否支持时间 |

> **注意**：`Style.Type` 的文档示例值为 `media`，但该值不在官方枚举列表中。实际开发时应以枚举列表为准，`media` 可能是过时或内部扩展值。

---

## 使用注意事项

1. **递归结构**：`WritingOutline.Children` 和 `WritingStyleTemplateField.CascadingFields` 均为自引用类型，解析时需做递归处理并注意防止无限循环。
2. **时间格式**：`PubTime` 等时间字段为字符串类型，格式为 `yyyy-MM-dd HH:mm:ss`，无时区信息，默认视为服务端时区。
3. **跨结构复用**：`OutlineWritingArticle` 同时出现在检索结果和写作大纲中，字段含义一致，可统一建模。
4. **溯源索引对齐**：`GenerateTraceability.News[].Index` 与生成文本中的 `n` 标记配合使用，渲染时需替换为可点击的来源链接。

## 来源文档

- [数据结构](../../raw/_short/api-aimiaobi-2023-08-01-struct-dir-8d9cdd01a7255bee.md) · [官网](https://help.aliyun.com/zh/model-studio/api-aimiaobi-2023-08-01-struct-dir)
- [HottopicNews](../../raw/_short/api-aimiaobi-2023-08-01-hottopicnews-779e2b5c8de53e3e.md) · [官网](https://help.aliyun.com/zh/model-studio/api-aimiaobi-2023-08-01-hottopicnews)
- [OutlineSearchResult](../../raw/_short/api-aimiaobi-2023-08-01-struct-outlinesearchresu-ecc7ccc1567368c1.md) · [官网](https://help.aliyun.com/zh/model-studio/api-aimiaobi-2023-08-01-struct-outlinesearchresult)
- [GenerateTraceability](../../raw/_short/api-aimiaobi-2023-08-01-struct-generatetraceabil-619a2841f2a0d3b2.md) · [官网](https://help.aliyun.com/zh/model-studio/api-aimiaobi-2023-08-01-struct-generatetraceability)
- [OutlineWritingArticle](../../raw/_short/api-aimiaobi-2023-08-01-struct-outlinewritingart-7df9620fedc7db99.md) · [官网](https://help.aliyun.com/zh/model-studio/api-aimiaobi-2023-08-01-struct-outlinewritingarticle)
- [TopicSelection](../../raw/_short/api-aimiaobi-2023-08-01-struct-topicselection-ca6fa6605ea7a8a7.md) · [官网](https://help.aliyun.com/zh/model-studio/api-aimiaobi-2023-08-01-struct-topicselection)
- [WritingOutline](../../raw/_short/api-aimiaobi-2023-08-01-struct-writingoutline-b8942a4454fc3a65.md) · [官网](https://help.aliyun.com/zh/model-studio/api-aimiaobi-2023-08-01-struct-writingoutline)
- [WritingStyleTemplateDefine](../../raw/_short/api-aimiaobi-2023-08-01-struct-writingstyletempl-aeaddfc8c9bfdfc2.md) · [官网](https://help.aliyun.com/zh/model-studio/api-aimiaobi-2023-08-01-struct-writingstyletemplatedefine)
- [WritingStyleTemplateField](../../raw/_short/api-aimiaobi-2023-08-01-struct-writingstyletempl-0bda4003ff632a24.md) · [官网](https://help.aliyun.com/zh/model-studio/api-aimiaobi-2023-08-01-struct-writingstyletemplatefield)


