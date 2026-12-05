# agent development api aimiaobi 2023 08 01 struct dir

本页汇总 AiMiaoBi（AI 全妙）API `2023-08-01` 版本中定义的公共数据结构，涵盖选题、大纲检索与写作、新闻素材、生成溯源以及写作文体模板等场景。这些结构作为各 API 接口的请求/响应嵌套对象被复用，开发者在对接智能写作类接口时应先熟悉其字段含义与层级关系。完整索引见 [数据结构](../../raw/_short/api-aimiaobi-2023-08-01-struct-dir-8d9cdd01a7255bee.md)。

## 数据结构总览

| 结构名 | 用途 |
| --- | --- |
| TopicSelection | 选题对象：视角、摘要及选题大纲列表 |
| OutlineSearchResult | 大纲检索结果：query、大纲及其关联素材 |
| WritingOutline | 写作大纲：支持递归子大纲、检索关键词、字数要求 |
| OutlineWritingArticle | 新闻/素材对象：URL、内容、检索源、所属大纲 |
| HottopicNews | 热点新闻对象：标题、内容、URL、评论列表 |
| GenerateTraceability | 生成内容溯源：引用新闻列表及正文角标索引 |
| WritingStyleTemplateDefine | 写作文体模板定义：表单字段 + 示例值 |
| WritingStyleTemplateField | 文体模板单个表单字段的完整定义（含级联） |

按业务链路可分为三组：**选题与大纲**（TopicSelection → WritingOutline / OutlineSearchResult）、**素材与溯源**（HottopicNews、OutlineWritingArticle、GenerateTraceability）、**文体模板**（WritingStyleTemplateDefine / WritingStyleTemplateField）。

## 选题与大纲结构

### TopicSelection

选题对象包含 `Point`（选题视角）、`Summary`（选题摘要）和 `Outlines`（选题大纲数组，每项含 `Outline` 大纲文本与 `Summary` 大纲摘要）。详见 [TopicSelection](../../raw/_short/api-aimiaobi-2023-08-01-struct-topicselection-ca6fa6605ea7a8a7.md)。

### WritingOutline

写作大纲是树形结构，关键字段：

- `OutlineId` / `Outline`：大纲唯一标识与名称
- `WritingTips`：该节点的写作要求或提示
- `SearchKeyWordList`：`array<string>`，用于素材检索的关键词
- `WordCount`：字数要求的自然语言描述（如 "1K 字"、"不低于 500 字"），类型为 **string** 而非数值
- `Articles`：`array<OutlineWritingArticle>`，该大纲引用的素材
- `Children`：`array<WritingOutline>`，子大纲，**自引用递归**，解析时需按树遍历

### OutlineSearchResult

大纲检索结果，字段包括 `Query`（检索词）、`Outline` / `OutlineId`（命中的叶子大纲）、`PrimaryOutline`（所属一级大纲）、`Articles`（`array<OutlineWritingArticle>` 素材列表）。

> **注意**：`WritingOutline.WordCount` 是字符串描述而非整数，不要直接当数值参与计算；如需精确字数控制，应在业务侧自行解析约定格式。

## 素材与溯源结构

### OutlineWritingArticle

新闻或素材对象，是大纲检索与写作引用的基本单元：`Url`、`Title`、`Content`、`PubTime`（发布时间，格式如 `2023-04-11 06:14:07`）、`SearchSource`（检索源编码）、`SearchSourceName`（检索源名称）、`PrimaryOutline` / `Outline`（素材归属的一级大纲与叶子大纲）。

### HottopicNews

热点新闻对象：`Title`、`Content`、`Url`，以及 `Comments` 评论数组（每项仅含 `Text` 评论内容）。与 OutlineWritingArticle 相比不含检索源与大纲归属字段，适用于热点话题输入场景。

### GenerateTraceability

生成内容的溯源对象，核心是 `News` 数组，每项包含：

| 字段 | 类型 | 说明 |
| --- | --- | --- |
| Url / Title | string | 引用新闻链接与标题 |
| PubTime | string | 发布时间 |
| SearchSource / SearchSourceName | string | 检索源唯一标识 / 名称 |
| Index | integer | 对应生成正文中的角标 `n`，**从 1 开始** |

渲染溯源时，将正文中的 `n` 标记与 `Index == n` 的新闻条目关联即可。字段详情见 [GenerateTraceability](../../raw/_short/api-aimiaobi-2023-08-01-struct-generatetraceabil-619a2841f2a0d3b2.md)。

> **注意**：`SearchSource` 在不同文档中描述不一致——[OutlineWritingArticle](../../raw/_short/api-aimiaobi-2023-08-01-struct-outlinewritingart-7df9620fedc7db99.md) 中为"检索源编码"，而 GenerateTraceability 中为"检索源唯一标识"（其 `SearchSourceName` 示例值反而写作"检索源编码"）。建议以实际接口返回为准，统一按检索源唯一标识处理。

## 写作文体模板结构

### WritingStyleTemplateDefine

文体模板定义由两部分组成：

- `Fields`：`array<WritingStyleTemplateField>`，模板的表单字段定义
- `Example`：示例表单值数组，每项为 `{ Key, Value }` 键值对（如 `Key: "topic"`）

### WritingStyleTemplateField

单个表单字段的定义，字段较多，按用途分组：

**基础属性**：`Key`（字段唯一 KEY）、`Name`（显示名称）、`Required`（是否必填）、`BuildIn`（是否内置字段）、`InitialValue`（初始值）、`Description`（提示文案）。

**取值约束**：
- 字符类：`MinLength` / `MaxLength`
- 数值类：`Min` / `Max`（number 类型）
- 数组类：`MaxItem`（元素个数上限）、`MinItemLength` / `MaxItemLength`（单元素长度范围）

**枚举与级联**：`Enums` 为枚举列表，每项含 `Key`、`Name` 及 `CascadingFields`（`array<string>`，选中该枚举后联动展示的字段 KEY）；字段级 `CascadingFields` 则为 `array<WritingStyleTemplateField>`，即**级联子字段的完整定义，结构自引用**。具体用法官方指向"通知文体的定义"。

**前端样式（Style 对象）**：
- `Type`：组件类型，可选 `input`、`textArea`、`inputNumber`、`datePicker`、`segmented`、`select`、`inputWord`、`inputTree`
- `Placeholder`、`Suffix`（单位后缀）
- 日期选择器专用：`ShowTime`（是否含时间）、`Format`（如 `yyyy-mm-dd`）

完整字段表见 [WritingStyleTemplateField](../../raw/_short/api-aimiaobi-2023-08-01-struct-writingstyletempl-0bda4003ff632a24.md)。

> **注意**：原文档中 `Style.Type` 的示例值为 `media`，不在其声明的可选值集合内，疑为文档笔误；实现时应以枚举列表为准。另外 `Format` 示例 `yyyy-mm-dd` 中的 `mm` 通常表示分钟，日期格式化时请确认服务端实际语义（月份一般为 `MM`）。

## 使用方式与注意事项

1. **复用而非独立调用**：以上均为嵌套数据结构，不单独提供接口，需结合具体 API（选题、大纲检索、写作、溯源等）的请求/响应使用。
2. **递归结构解析**：`WritingOutline.Children` 与 `WritingStyleTemplateField.CascadingFields` 均为自引用类型，反序列化模型需支持递归，遍历渲染时注意深度控制。
3. **两种级联表达**：枚举内的 `CascadingFields` 是字段 KEY 字符串列表（触发条件），字段级的 `CascadingFields` 是子字段定义（联动内容），二者配合使用，不要混淆。
4. **时间字段均为 string**：`PubTime` 等时间字段无时区信息，格式为 `yyyy-MM-dd HH:mm:ss`，跨时区场景需自行约定。
5. **溯源角标从 1 起**：`GenerateTraceability.Index` 与正文 `n` 一一对应，做数组映射时注意偏移。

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


