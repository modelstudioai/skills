# agent development api aimiaobi 2023 08 01 struct dir

本页汇总 AI 妙笔（AiMiaoBi）API 版本 `2023-08-01` 的公共数据结构（struct dir），共 8 个结构体，覆盖选题、大纲、素材检索、写作溯源和文体模板表单五大场景。这些结构体本身不是可调用的接口，而是被妙笔各类写作/检索 API 的请求体与响应体复用的类型定义，开发时应结合具体 API 文档确认字段是否必填、是否返回。完整清单见 [数据结构](../../raw/_short/api-aimiaobi-2023-08-01-struct-dir-8d9cdd01a7255bee.md)。

## 结构总览

| 结构体 | 用途 | 关键嵌套 |
| --- | --- | --- |
| `TopicSelection` | 选题对象（视角 + 摘要 + 大纲列表） | 内联大纲对象 |
| `WritingOutline` | 写作大纲，支持树形递归 | `OutlineWritingArticle`、自身 `Children` |
| `OutlineSearchResult` | 按大纲检索素材的结果 | `OutlineWritingArticle` |
| `OutlineWritingArticle` | 新闻/素材对象，带大纲归属信息 | 无 |
| `HottopicNews` | 热点新闻对象，带评论列表 | 内联评论对象 |
| `GenerateTraceability` | 生成内容的引用溯源 | 内联溯源新闻对象 |
| `WritingStyleTemplateDefine` | 写作文体模板定义（表单 + 示例） | `WritingStyleTemplateField` |
| `WritingStyleTemplateField` | 文体表单字段定义，支持级联递归 | 自身 `CascadingFields` |

> **注意**：该目录仅定义数据类型，不包含模型列表或模型选择参数。使用哪个大模型、是否支持流式输出等能力由调用方所选的具体 API 决定，不要在本目录中查找模型相关配置。

## 选题与大纲

### TopicSelection

| 字段 | 类型 | 说明 |
| --- | --- | --- |
| `Point` | string | 选题视角 |
| `Summary` | string | 选题摘要 |
| `Outlines` | array\<object\> | 选题大纲列表，元素含 `Outline`（大纲文本）、`Summary`（大纲摘要） |

`TopicSelection.Outlines` 是轻量级的两层结构，只有文本与摘要，不含大纲 ID 和素材，适合选题阶段展示；进入写作阶段应改用 `WritingOutline`。字段定义见 [TopicSelection](../../raw/_short/api-aimiaobi-2023-08-01-struct-topicselection-ca6fa6605ea7a8a7.md)。

### WritingOutline

| 字段 | 类型 | 说明 |
| --- | --- | --- |
| `OutlineId` | string | 大纲唯一标识，跨接口传递大纲时使用 |
| `Outline` | string | 大纲名称/文本 |
| `WritingTips` | string | 该大纲的写作要求与提示 |
| `SearchKeyWordList` | array\<string\> | 用于素材检索的关键词列表 |
| `WordCount` | string | 字数要求的**自然语言描述**，如「1K 字」「不低于 500 字」 |
| `Articles` | array\<`OutlineWritingArticle`\> | 该大纲引用的素材 |
| `Children` | array\<`WritingOutline`\> | 子大纲，递归结构 |

> **注意**：`WordCount` 是 string 而非 integer，取值是描述性文本，不能直接当作数值参与字数校验或截断逻辑；如需硬性字数约束，请在业务侧自行解析或另行约定。详见 [WritingOutline](../../raw/_short/api-aimiaobi-2023-08-01-struct-writingoutline-b8942a4454fc3a65.md)。

## 素材与检索

### OutlineWritingArticle

新闻/素材的通用载体，字段包括 `Url`、`Title`、`Content`、`SearchSource`（检索源编码）、`SearchSourceName`（检索源名称）、`PubTime`（发布时间，形如 `2023-04-11 06:14:07`），以及归属信息 `PrimaryOutline`（所属一级大纲）与 `Outline`（所属叶子大纲）。它同时被 `WritingOutline.Articles` 和 `OutlineSearchResult.Articles` 复用，参见 [OutlineWritingArticle](../../raw/_short/api-aimiaobi-2023-08-01-struct-outlinewritingart-7df9620fedc7db99.md)。

### OutlineSearchResult

| 字段 | 类型 | 说明 |
| --- | --- | --- |
| `Query` | string | 实际执行的检索 query |
| `OutlineId` | string | 大纲唯一标识，可与 `WritingOutline.OutlineId` 对齐 |
| `Outline` | string | 被检索的（叶子）大纲 |
| `PrimaryOutline` | string | 对应的一级大纲 |
| `Articles` | array\<`OutlineWritingArticle`\> | 命中的素材列表 |

典型链路：`WritingOutline.SearchKeyWordList` → 检索接口 → `OutlineSearchResult`（按 `OutlineId` 回填）→ 素材写入 `WritingOutline.Articles` → 生成正文。

### HottopicNews

热点新闻对象：`Title`、`Content`、`Url`，以及 `Comments`（array\<object\>，元素仅含 `Text` 评论文本）。它与 `OutlineWritingArticle` 字段高度重叠但**不是同一类型**，缺少 `SearchSource`、`PubTime` 和大纲归属字段，多了评论列表。

> **注意**：`HottopicNews`、`OutlineWritingArticle` 与 `GenerateTraceability.News` 的元素都描述「新闻」，但三处各自独立定义（后两者为内联对象），字段集合并不一致。反序列化时不要共用同一个 DTO 强行映射，尤其不要假设热点新闻一定带 `PubTime` 或溯源新闻一定带 `Content`。

## 生成溯源：GenerateTraceability

`News` 为 array\<object\>，每个元素字段：

| 字段 | 类型 | 说明 |
| --- | --- | --- |
| `Index` | integer | 引用序号 n，从 **1** 开始，对应正文中以双方括号包裹该序号的引用标记 |
| `Title` | string | 新闻标题 |
| `Url` | string | 新闻链接 |
| `PubTime` | string | 发布时间，如 `2024-01-22 10:29:00` |
| `SearchSource` | string | 检索源唯一标识 |
| `SearchSourceName` | string | 检索源名称 |

渲染建议：解析生成正文中的引用标记，用 `Index` 与 `News` 做映射，生成角标或脚注；`Index` 从 1 开始，不要按 0 基下标直接取数组。字段定义见 [GenerateTraceability](../../raw/_short/api-aimiaobi-2023-08-01-struct-generatetraceabil-619a2841f2a0d3b2.md)。

> **注意**：原文中 `SearchSourceName` 的示例值被写为「检索源编码」，与 `SearchSource`（检索源唯一标识）的语义描述冲突。按字段名与描述理解即可：`SearchSource` 为编码/标识，`SearchSourceName` 为展示名称；示例值属文档笔误。

## 文体模板表单

### WritingStyleTemplateDefine

- `Fields`：array\<`WritingStyleTemplateField`\>，模板的表单字段定义列表。
- `Example`：array\<object\>，表单示例，元素为 `Key` / `Value` 键值对（如 `Key=topic`、`Value=123`）。

即：用 `Fields` 渲染表单，用 `Example` 预填或做提示；提交时按 `Key` 组装参数。

### WritingStyleTemplateField

字段可分为四类：

**标识与元信息**：`Key`（表单 KEY，如 `topic`）、`Name`（展示名）、`BuildIn`（是否内置字段）、`Required`（是否必填）、`InitialValue`（初始值）、`Description`（提示文案）。

**取值约束**：
- 字符类：`MinLength` / `MaxLength`
- 数值类：`Min` / `Max`（number）
- 数组类：`MaxItem`（元素个数上限）、`MinItemLength` / `MaxItemLength`（单个元素长度上下限）

**枚举与级联**：`Enums` 为 array\<object\>，元素含 `Key`（枚举唯一 KEY）、`Name`（枚举名称）、`CascadingFields`（array\<string\>，该枚举值触发的级联字段 KEY 列表）；字段级 `CascadingFields` 为 array\<`WritingStyleTemplateField`\>，即级联字段的完整定义，可递归。

**前端样式 `Style`（object）**：`Type`（组件类型）、`Placeholder`、`Suffix`（单位后缀）、`ShowTime`（日期选择器是否含时间）、`Format`（日期格式，如 `yyyy-mm-dd`）。

`Style.Type` 文档给出的可选值为：`input`、`textArea`、`inputNumber`、`datePicker`、`segmented`、`select`、`inputWord`、`inputTree`。

> **注意**：`Style.Type` 的示例值写作 `media`，不在上述枚举列表内；`Placeholder` 示例「清输入Prompt」疑为「请输入 Prompt」的错字。实现渲染器时应以枚举列表为准，同时对未知 `Type` 做兜底（例如降级为 `input`），避免因新增组件类型导致解析失败。完整字段见 [WritingStyleTemplateField](../../raw/_short/api-aimiaobi-2023-08-01-struct-writingstyletempl-0bda4003ff632a24.md)。

## 使用方式

1. **按 API 定位结构**：先确定调用的妙笔 API，再在其请求/响应参数表中查看引用了哪个结构体，最后回到本目录查字段语义。结构体文档不标注必填性，必填约束以具体 API 为准。
2. **递归结构处理**：`WritingOutline.Children` 与 `WritingStyleTemplateField.CascadingFields` 均为自引用，反序列化需使用支持递归的类型定义，遍历需做深度上限保护。
3. **大纲对齐**：跨接口传递大纲一律使用 `OutlineId`，`Outline` / `PrimaryOutline` 仅用于展示与人工核对，文本可能重名或被改写。
4. **表单驱动渲染**：读取 `WritingStyleTemplateDefine.Fields` → 按 `Style.Type` 选组件 → 应用 `Required` 与长度/数值/数组约束做前端校验 → 依据选中 `Enums[].CascadingFields` 动态展开级联字段 → 按 `Key` 提交。

示例（大纲片段，仅示意字段组合）：

```json
{
  "OutlineId": "ol-001",
  "Outline": "大学生正能量的一天",
  "WordCount": "不低于 500 字",
  "SearchKeyWordList": ["高校环保义卖案例", "大学生旧物循环利用"],
  "Children": [
    {
      "OutlineId": "ol-001-1",
      "Outline": "晨光中的自律：清晨6:30的校园",
      "WritingTips": "以场景描写开头",
      "Articles": [
        {
          "Title": "新闻标题",
          "Url": "http://www.example.com/xxxx.html",
          "SearchSource": "检索源编码",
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

- **无必填/默认值信息**：本目录只给出名称、类型、描述、示例值，未标注必填性与默认值；除 `Required`、`InitialValue` 这类表单语义字段外，不要推断服务端默认行为。
- **时间字段均为 string**：`PubTime` 形如 `2023-04-11 06:14:07`，无时区标识；跨时区业务需自行约定时区，不要直接按 UTC 解析。
- **数值与文本混用**：`WordCount` 为描述性 string，而表单约束中的 `Min`/`Max` 为 number、长度类为 integer，注意区分类型再做校验。
- **空值与缺字段**：数组字段（`Articles`、`Comments`、`Children`、`Enums`、`CascadingFields`）可能为空或缺失，客户端需做空安全处理；`ShowTime` 等字段在原文中未给示例值，取值范围以实际返回为准。
- **示例值不可作为契约**：多处示例值为占位文本（如「新闻标题xxx」「xxxxxx」），甚至存在与描述不符的情况（见上文两处注意），联调时以真实响应为准。
- **版本绑定**：以上定义对应 API 版本 `2023-08-01`，升级版本或新增文体（如通知文体的级联定义）时字段可能扩展，解析器应容忍未知字段。

## 来源文档

- [数据结构](../../raw/_short/api-aimiaobi-2023-08-01-struct-dir-8d9cdd01a7255bee.md) · [官网](https://help.aliyun.com/zh/model-studio/api-aimiaobi-2023-08-01-struct-dir)
- [HottopicNews](../../raw/_short/api-aimiaobi-2023-08-01-hottopicnews-779e2b5c8de53e3e.md) · [官网](https://help.aliyun.com/zh/model-studio/api-aimiaobi-2023-08-01-hottopicnews)
- [OutlineSearchResult](../../raw/_short/api-aimiaobi-2023-08-01-struct-outlinesearchresu-ecc7ccc1567368c1.md) · [官网](https://help.aliyun.com/zh/model-studio/api-aimiaobi-2023-08-01-struct-outlinesearchresult)
- [OutlineWritingArticle](../../raw/_short/api-aimiaobi-2023-08-01-struct-outlinewritingart-7df9620fedc7db99.md) · [官网](https://help.aliyun.com/zh/model-studio/api-aimiaobi-2023-08-01-struct-outlinewritingarticle)
- [TopicSelection](../../raw/_short/api-aimiaobi-2023-08-01-struct-topicselection-ca6fa6605ea7a8a7.md) · [官网](https://help.aliyun.com/zh/model-studio/api-aimiaobi-2023-08-01-struct-topicselection)
- [WritingStyleTemplateDefine](../../raw/_short/api-aimiaobi-2023-08-01-struct-writingstyletempl-aeaddfc8c9bfdfc2.md) · [官网](https://help.aliyun.com/zh/model-studio/api-aimiaobi-2023-08-01-struct-writingstyletemplatedefine)
- [WritingOutline](../../raw/_short/api-aimiaobi-2023-08-01-struct-writingoutline-b8942a4454fc3a65.md) · [官网](https://help.aliyun.com/zh/model-studio/api-aimiaobi-2023-08-01-struct-writingoutline)
- [WritingStyleTemplateField](../../raw/_short/api-aimiaobi-2023-08-01-struct-writingstyletempl-0bda4003ff632a24.md) · [官网](https://help.aliyun.com/zh/model-studio/api-aimiaobi-2023-08-01-struct-writingstyletemplatefield)
- [GenerateTraceability](../../raw/_short/api-aimiaobi-2023-08-01-struct-generatetraceabil-619a2841f2a0d3b2.md) · [官网](https://help.aliyun.com/zh/model-studio/api-aimiaobi-2023-08-01-struct-generatetraceability)


