# agent development api aimiaobi 2023 08 01 struct dir

本页汇总 AiMiaoBi（AI 全妙）API 版本 `2023-08-01` 的公共数据结构（struct dir），共 8 个结构体，覆盖热点新闻、素材溯源、选题/大纲、写作文体模板四类场景。这些结构不单独调用，而是作为选题、大纲检索、文章生成等接口的请求/响应字段被嵌套引用。开发者可据此解析返回结果或构造文体模板表单。

## 结构总览

完整清单见 [数据结构](../../raw/_short/api-aimiaobi-2023-08-01-struct-dir-8d9cdd01a7255bee.md)。

| 结构 | 用途 | 关键嵌套 |
| --- | --- | --- |
| `HottopicNews` | 热点新闻对象（标题、正文、URL、评论） | 内联评论对象 |
| `GenerateTraceability` | 生成内容的溯源信息 | 内联溯源新闻对象 |
| `OutlineWritingArticle` | 新闻/素材对象，大纲引用的原文 | — |
| `OutlineSearchResult` | 大纲维度的素材检索结果 | `OutlineWritingArticle` |
| `TopicSelection` | 选题视角、摘要与大纲列表 | 内联大纲对象 |
| `WritingOutline` | 写作大纲（可递归） | `OutlineWritingArticle`、`WritingOutline` |
| `WritingStyleTemplateDefine` | 写作文体模板定义 | `WritingStyleTemplateField` |
| `WritingStyleTemplateField` | 文体模板表单字段定义（可递归级联） | 自身 |

> **注意**：本目录只定义数据结构，不包含模型列表、模型参数或调用配额信息。模型与接口能力需查阅 AiMiaoBi API 参考中对应的操作（Action）文档。

## 素材与溯源类结构

### HottopicNews

字段：`Title`（string，新闻标题）、`Content`（string，新闻内容）、`Url`（string，新闻链接）、`Comments`（array&lt;object&gt;，评论列表，元素仅含 `Text`）。详见 [HottopicNews](../../raw/_short/api-aimiaobi-2023-08-01-hottopicnews-779e2b5c8de53e3e.md)。该结构不含发布时间与检索源字段，需要这些信息时使用 `OutlineWritingArticle`。

### OutlineWritingArticle

| 字段 | 类型 | 说明 |
| --- | --- | --- |
| `Url` / `Title` / `Content` | string | 素材链接、标题、正文 |
| `SearchSource` | string | 检索源编码 |
| `SearchSourceName` | string | 检索源名称 |
| `PubTime` | string | 发布时间，如 `2023-04-11 06:14:07` |
| `PrimaryOutline` | string | 素材归属的一级大纲 |
| `Outline` | string | 素材归属的叶子大纲 |

字段定义见 [OutlineWritingArticle](../../raw/_short/api-aimiaobi-2023-08-01-struct-outlinewritingart-7df9620fedc7db99.md)。`PrimaryOutline` + `Outline` 可用于把素材回填到大纲树的对应节点。

### GenerateTraceability

`News` 为 array&lt;object&gt;，元素字段：`Url`、`Title`、`PubTime`、`SearchSourceName`、`SearchSource`、`Index`（integer）。

`Index` 表示正文中的引用角标序号，**从 1 开始**，正文中以 `n` 形式出现；渲染时需将 `n` 替换为指向 `News[Index-1].Url` 的链接。定义见 [GenerateTraceability](../../raw/_short/api-aimiaobi-2023-08-01-struct-generatetraceabil-619a2841f2a0d3b2.md)。

> **注意**：`SearchSource` / `SearchSourceName` 的语义在两篇文档中不一致——`GenerateTraceability` 描述为「检索源唯一标识 / 检索源名称」，而 `OutlineWritingArticle` 描述为「检索源编码 / 检索名称」，且两处示例值互相错位。建议按「`SearchSource` = 机器可读标识（编码），`SearchSourceName` = 展示名称」处理，不要依赖示例值。

## 选题与大纲类结构

### TopicSelection

`Point`（选题视角）、`Summary`（选题摘要）、`Outlines`（array&lt;object&gt;，元素含 `Outline` 大纲、`Summary` 大纲摘要）。这是扁平的一层大纲，适合选题阶段展示，参见 [TopicSelection](../../raw/_short/api-aimiaobi-2023-08-01-struct-topicselection-ca6fa6605ea7a8a7.md)。

### WritingOutline

| 字段 | 类型 | 说明 |
| --- | --- | --- |
| `OutlineId` | string | 大纲唯一标识 |
| `Outline` | string | 大纲名称 |
| `WritingTips` | string | 该节点的写作要求/提示 |
| `SearchKeyWordList` | array&lt;string&gt; | 该节点的检索关键词 |
| `WordCount` | string | 字数要求的**自然语言描述**，如「1K 字」「不低于 500 字」 |
| `Articles` | array&lt;OutlineWritingArticle&gt; | 该节点引用的素材 |
| `Children` | array&lt;WritingOutline&gt; | 子大纲，递归结构 |

> **注意**：`WordCount` 是 string 类型的描述性文本，不是数值，不能直接参与字数计算或校验；如需硬性字数控制，请在业务侧自行解析或另行约束。

结构定义见 [WritingOutline](../../raw/_short/api-aimiaobi-2023-08-01-struct-writingoutline-b8942a4454fc3a65.md)。

### OutlineSearchResult

`Query`（实际检索 query）、`Outline`（命中的大纲）、`OutlineId`、`PrimaryOutline`（一级大纲）、`Articles`（array&lt;OutlineWritingArticle&gt;）。可视为「按大纲节点聚合的检索结果」，与 `WritingOutline.Articles` 使用同一素材结构，便于直接合并。见 [OutlineSearchResult](../../raw/_short/api-aimiaobi-2023-08-01-struct-outlinesearchresu-ecc7ccc1567368c1.md)。

## 写作文体模板

### WritingStyleTemplateDefine

- `Fields`：array&lt;[WritingStyleTemplateField](../../raw/_short/api-aimiaobi-2023-08-01-struct-writingstyletempl-0bda4003ff632a24.md)&gt;，模板的表单字段定义。
- `Example`：array&lt;object&gt;，示例表单值，元素为 `{ "Key": "topic", "Value": "123" }`。

即：用 `Fields` 渲染表单，用 `Example` 提供一组可直接提交的 `Key/Value` 样例。定义见 [WritingStyleTemplateDefine](../../raw/_short/api-aimiaobi-2023-08-01-struct-writingstyletempl-aeaddfc8c9bfdfc2.md)。

### WritingStyleTemplateField 关键参数

| 分组 | 字段 | 说明 |
| --- | --- | --- |
| 标识 | `Key`、`Name`、`BuildIn`、`Required` | 字段 KEY、显示名、是否内置、是否必填 |
| 默认值 | `InitialValue` | 初始化值（string） |
| 文本约束 | `MinLength`、`MaxLength` | 字符长度上下限 |
| 数值约束 | `Min`、`Max`（number） | 数值输入范围 |
| 数组约束 | `MaxItem`、`MinItemLength`、`MaxItemLength` | 元素个数上限、单元素长度上下限 |
| 枚举 | `Enums[]`：`Key`、`Name`、`CascadingFields`(array&lt;string&gt;) | 可选值及选中后触发的级联字段 KEY |
| 级联 | `CascadingFields`：array&lt;WritingStyleTemplateField&gt; | 级联字段的完整定义，递归 |
| 前端样式 | `Style`：`Type`、`Placeholder`、`Suffix`、`Description`、`Format`、`ShowTime` | 组件类型与展示细节 |

`Style.Type` 文档给出的可选值为：`input`、`textArea`、`inputNumber`、`datePicker`、`segmented`、`select`、`inputWord`、`inputTree`。日期类字段配合 `Format`（如 `yyyy-mm-dd`）与 `ShowTime` 使用。

> **注意**：`Style.Type` 的示例值写作 `media`，但该值不在文档列出的可选值集合中，属于文档示例与枚举不一致（疑为过时示例）。实现时建议对未知 `Type` 做降级处理（如回退为 `input`），不要按示例值硬编码。

> **注意**：`CascadingFields` 存在两种形态——`Enums` 内为字符串数组（仅字段 KEY 引用），字段层为 `WritingStyleTemplateField` 对象数组（完整定义）。解析时必须区分层级，否则会出现类型错误。文档中「级联字段列表（详情参考 通知文体的定义）」指向的「通知文体定义」未在本目录内给出，需另行查阅文体模板相关文档。

## 使用方式

1. **解析生成结果**：从生成类接口响应中读取 `GenerateTraceability.News`，按 `Index` 将正文 `n` 角标替换为可点击引用。
2. **构建大纲树**：以 `WritingOutline.Children` 递归遍历，叶子节点通过 `Articles`（`OutlineWritingArticle`）拿到素材；素材的 `PrimaryOutline` / `Outline` 用于校验归属。
3. **合并检索素材**：将 `OutlineSearchResult.Articles` 按 `OutlineId` 合并进对应 `WritingOutline.Articles`，注意按 `Url` 去重。
4. **渲染文体表单**：读取 `WritingStyleTemplateDefine.Fields` 生成表单，按 `Required` / `MinLength` / `Max` / `MaxItem` 等做前端校验，按 `Enums[].CascadingFields` 联动展开 `CascadingFields` 中的子字段，提交时组装为 `Key/Value` 列表（参考 `Example`）。

大纲结构示意（字段裁剪，仅示意嵌套关系）：

```json
{
  "OutlineId": "root-1",
  "Outline": "大学生正能量的一天",
  "WordCount": "不低于 500 字",
  "SearchKeyWordList": ["高校环保义卖案例"],
  "Children": [
    {
      "OutlineId": "leaf-1",
      "Outline": "晨光中的自律：清晨6:30的校园",
      "WritingTips": "以场景描写开头",
      "Articles": [
        {
          "Title": "新闻标题",
          "Url": "http://www.example.com/xxxx.html",
          "PubTime": "2023-04-11 06:14:07",
          "PrimaryOutline": "大学生正能量的一天",
          "Outline": "晨光中的自律：清晨6:30的校园"
        }
      ]
    }
  ]
}
```

## 限制与注意事项

- 所有结构均为**数据类型定义**，不是可调用接口；字段是否出现取决于具体 Action，解析时对数组与对象字段做空值兜底。
- 时间字段（`PubTime`）为字符串，格式形如 `yyyy-MM-dd HH:mm:ss`，无时区信息，跨时区场景需自行约定。
- `Index` 从 1 开始，与数组下标相差 1，是最常见的越界来源。
- `WordCount` 为描述性字符串，`InitialValue`、`Example.Value` 亦统一为 string，数值/日期语义需业务侧转换。
- `WritingOutline` 与 `WritingStyleTemplateField` 均为递归结构，遍历与序列化需设置深度上限，避免异常数据导致栈溢出。
- 文档中部分示例值存在错别字或占位（如 `Placeholder` 示例「清输入Prompt」、`OutlineId` 示例 `xxx`），仅用于说明字段形态，不可作为真实取值参考。

## 来源文档

- [HottopicNews](../../raw/_short/api-aimiaobi-2023-08-01-hottopicnews-779e2b5c8de53e3e.md) · [官网](https://help.aliyun.com/zh/model-studio/api-aimiaobi-2023-08-01-hottopicnews)
- [数据结构](../../raw/_short/api-aimiaobi-2023-08-01-struct-dir-8d9cdd01a7255bee.md) · [官网](https://help.aliyun.com/zh/model-studio/api-aimiaobi-2023-08-01-struct-dir)
- [GenerateTraceability](../../raw/_short/api-aimiaobi-2023-08-01-struct-generatetraceabil-619a2841f2a0d3b2.md) · [官网](https://help.aliyun.com/zh/model-studio/api-aimiaobi-2023-08-01-struct-generatetraceability)
- [OutlineSearchResult](../../raw/_short/api-aimiaobi-2023-08-01-struct-outlinesearchresu-ecc7ccc1567368c1.md) · [官网](https://help.aliyun.com/zh/model-studio/api-aimiaobi-2023-08-01-struct-outlinesearchresult)
- [OutlineWritingArticle](../../raw/_short/api-aimiaobi-2023-08-01-struct-outlinewritingart-7df9620fedc7db99.md) · [官网](https://help.aliyun.com/zh/model-studio/api-aimiaobi-2023-08-01-struct-outlinewritingarticle)
- [TopicSelection](../../raw/_short/api-aimiaobi-2023-08-01-struct-topicselection-ca6fa6605ea7a8a7.md) · [官网](https://help.aliyun.com/zh/model-studio/api-aimiaobi-2023-08-01-struct-topicselection)
- [WritingOutline](../../raw/_short/api-aimiaobi-2023-08-01-struct-writingoutline-b8942a4454fc3a65.md) · [官网](https://help.aliyun.com/zh/model-studio/api-aimiaobi-2023-08-01-struct-writingoutline)
- [WritingStyleTemplateDefine](../../raw/_short/api-aimiaobi-2023-08-01-struct-writingstyletempl-aeaddfc8c9bfdfc2.md) · [官网](https://help.aliyun.com/zh/model-studio/api-aimiaobi-2023-08-01-struct-writingstyletemplatedefine)
- [WritingStyleTemplateField](../../raw/_short/api-aimiaobi-2023-08-01-struct-writingstyletempl-0bda4003ff632a24.md) · [官网](https://help.aliyun.com/zh/model-studio/api-aimiaobi-2023-08-01-struct-writingstyletemplatefield)


