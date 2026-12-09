# agent development api aimiaobi 2023 08 01 struct dir

本页汇总 AI 妙笔（AiMiaoBi）API `2023-08-01` 版本中定义的公共数据结构，涵盖新闻溯源、热点选题、写作大纲及文体模板等核心对象。这些结构体作为各业务接口的请求参数或响应字段被复用，开发者在集成时应参照此处的字段定义进行序列化与反序列化。完整的数据结构索引参见 [数据结构](../../raw/_short/api-aimiaobi-2023-08-01-struct-dir-8d9cdd01a7255bee.md)。

## 数据结构总览

| 结构体 | 用途 |
|---|---|
| GenerateTraceability | 生成内容的新闻溯源信息 |
| HottopicNews | 热点新闻及其评论 |
| TopicSelection | 选题视角、摘要与大纲 |
| WritingOutline | 写作大纲（支持递归子大纲） |
| OutlineSearchResult | 大纲检索结果及关联素材 |
| OutlineWritingArticle | 新闻/素材文章对象 |
| WritingStyleTemplateDefine | 写作文体模板定义 |
| WritingStyleTemplateField | 文体模板表单字段定义 |

## 新闻与溯源

### GenerateTraceability

用于返回生成内容所引用的新闻来源列表，便于前端展示引用标注。详细字段见 [GenerateTraceability](../../raw/_short/api-aimiaobi-2023-08-01-struct-generatetraceabil-619a2841f2a0d3b2.md)。

关键字段：

- **News** (`array<object>`)：溯源新闻列表，每个元素包含：
  - `Url` / `Title` / `PubTime`：新闻链接、标题、发布时间
  - `SearchSourceName` / `SearchSource`：检索源名称与唯一标识
  - `Index` (`integer`)：对应原文中的引用索引 `n`，从 1 开始

### HottopicNews

表示一条热点新闻，附带用户评论。字段定义见 [HottopicNews](../../raw/_short/api-aimiaobi-2023-08-01-hottopicnews-779e2b5c8de53e3e.md)。

- `Title` / `Content` / `Url`：新闻基本信息
- `Comments` (`array<object>`)：评论列表，每项含 `Text` 字段

## 选题与大纲

### TopicSelection

选题对象，描述一个写作切入角度。

- `Point`：选题视角
- `Summary`：选题摘要
- `Outlines` (`array<object>`)：选题下的大纲列表，每项含 `Outline`（大纲文本）和 `Summary`（大纲摘要）

### WritingOutline

写作大纲的核心结构，**支持树形递归**（`Children` 字段类型为 `WritingOutline[]`）。详见 [WritingOutline](../../raw/_short/api-aimiaobi-2023-08-01-struct-writingoutline-b8942a4454fc3a65.md)。

关键字段：

| 字段 | 类型 | 说明 |
|---|---|---|
| OutlineId | string | 大纲唯一标识 |
| Outline | string | 大纲名称 |
| WritingTips | string | 写作要求/提示 |
| WordCount | string | 字数要求描述（如"1K字""不低于500字"） |
| SearchKeyWordList | array\<string\> | 检索关键词列表 |
| Articles | array\<OutlineWritingArticle\> | 引用的素材文章 |
| Children | array\<WritingOutline\> | 子大纲（递归结构） |

> **注意**：`WordCount` 为自然语言描述的字符串而非数值，解析时需自行提取数字或做模糊匹配。

### OutlineSearchResult

大纲检索的返回结构，将检索 query 与命中的大纲及素材关联起来。

- `Query`：检索词
- `Outline` / `OutlineId` / `PrimaryOutline`：命中的大纲信息
- `Articles` (`array<OutlineWritingArticle>`)：关联素材列表

### OutlineWritingArticle

新闻或素材文章的通用表示，被 `WritingOutline.Articles` 和 `OutlineSearchResult.Articles` 共同引用。

- `Url` / `Title` / `Content` / `PubTime`：文章基本信息
- `SearchSource` / `SearchSourceName`：检索源编码与名称
- `PrimaryOutline` / `Outline`：该素材归属的一级大纲和叶子大纲

## 文体模板

### WritingStyleTemplateDefine

定义一种写作文体的表单模板，由字段列表和示例组成。

- `Fields` (`array<WritingStyleTemplateField>`)：模板包含的表单字段
- `Example` (`array<object>`)：示例数据，每项为 `{ Key, Value }` 键值对

### WritingStyleTemplateField

单个表单字段的完整定义，支持多种前端组件类型和校验规则。字段较多，按功能分组如下：

**基本属性**：`Key`、`Name`、`Description`、`Required`（是否必填）、`BuildIn`（是否内置）、`InitialValue`

**输入约束**：
- 字符型：`MinLength` / `MaxLength`
- 数值型：`Min` / `Max`
- 数组型：`MaxItem`（最大元素数）、`MinItemLength` / `MaxItemLength`（元素长度范围）

**枚举与级联**：
- `Enums` (`array<object>`)：枚举选项，每项含 `Key`、`Name`、`CascadingFields`（级联字段 key 列表）
- `CascadingFields` (`array<WritingStyleTemplateField>`)：级联子字段定义（递归结构）

**前端样式** (`Style` 对象)：
- `Type`：组件类型，可选值 `input` / `textArea` / `inputNumber` / `datePicker` / `segmented` / `select` / `inputWord` / `inputTree`
- `Placeholder` / `Suffix` / `ShowTime` / `Format`

> **注意**：`Style.Type` 的文档示例值为 `media`，但该值不在官方枚举列表中，实际使用时应以枚举列表为准。

## 使用注意事项

1. **递归结构处理**：`WritingOutline.Children` 和 `WritingStyleTemplateField.CascadingFields` 均为自引用递归类型，反序列化时需注意深度限制，避免栈溢出。
2. **时间格式**：`PubTime` 等时间字段为字符串类型，格式为 `yyyy-MM-dd HH:mm:ss`，非 ISO 8601 标准，解析时需指定格式。
3. **索引约定**：`GenerateTraceability.News[].Index` 从 **1** 开始，对应正文中 `1`、`2` 等引用标记。
4. **结构体复用**：`OutlineWritingArticle` 同时出现在大纲引用和检索结果中，开发时建议统一建模，避免重复定义。

## 来源文档

- [GenerateTraceability](../../raw/_short/api-aimiaobi-2023-08-01-struct-generatetraceabil-619a2841f2a0d3b2.md) · [官网](https://help.aliyun.com/zh/model-studio/api-aimiaobi-2023-08-01-struct-generatetraceability)
- [数据结构](../../raw/_short/api-aimiaobi-2023-08-01-struct-dir-8d9cdd01a7255bee.md) · [官网](https://help.aliyun.com/zh/model-studio/api-aimiaobi-2023-08-01-struct-dir)
- [OutlineSearchResult](../../raw/_short/api-aimiaobi-2023-08-01-struct-outlinesearchresu-ecc7ccc1567368c1.md) · [官网](https://help.aliyun.com/zh/model-studio/api-aimiaobi-2023-08-01-struct-outlinesearchresult)
- [OutlineWritingArticle](../../raw/_short/api-aimiaobi-2023-08-01-struct-outlinewritingart-7df9620fedc7db99.md) · [官网](https://help.aliyun.com/zh/model-studio/api-aimiaobi-2023-08-01-struct-outlinewritingarticle)
- [HottopicNews](../../raw/_short/api-aimiaobi-2023-08-01-hottopicnews-779e2b5c8de53e3e.md) · [官网](https://help.aliyun.com/zh/model-studio/api-aimiaobi-2023-08-01-hottopicnews)
- [TopicSelection](../../raw/_short/api-aimiaobi-2023-08-01-struct-topicselection-ca6fa6605ea7a8a7.md) · [官网](https://help.aliyun.com/zh/model-studio/api-aimiaobi-2023-08-01-struct-topicselection)
- [WritingOutline](../../raw/_short/api-aimiaobi-2023-08-01-struct-writingoutline-b8942a4454fc3a65.md) · [官网](https://help.aliyun.com/zh/model-studio/api-aimiaobi-2023-08-01-struct-writingoutline)
- [WritingStyleTemplateDefine](../../raw/_short/api-aimiaobi-2023-08-01-struct-writingstyletempl-aeaddfc8c9bfdfc2.md) · [官网](https://help.aliyun.com/zh/model-studio/api-aimiaobi-2023-08-01-struct-writingstyletemplatedefine)
- [WritingStyleTemplateField](../../raw/_short/api-aimiaobi-2023-08-01-struct-writingstyletempl-0bda4003ff632a24.md) · [官网](https://help.aliyun.com/zh/model-studio/api-aimiaobi-2023-08-01-struct-writingstyletemplatefield)


