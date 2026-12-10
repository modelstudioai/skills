# agent development api aimiaobi 2023 08 01 struct dir

本页汇总 AiMiaoBi（AI 全妙）API 版本 `2023-08-01` 的公共数据结构（Struct Dir），这些结构被选题、大纲检索、写作生成、溯源等接口的请求/响应体复用。内容按「检索与素材」「选题与大纲」「文体模板」三类组织，给出字段语义、嵌套关系与解析要点，便于开发者在集成时快速定位字段含义。结构索引见 [数据结构](../../raw/_short/api-aimiaobi-2023-08-01-struct-dir-8d9cdd01a7255bee.md)。

## 结构总览

| 结构 | 用途 | 关键嵌套 |
| --- | --- | --- |
| `HottopicNews` | 热点新闻对象（含评论） | `Comments[]` |
| `GenerateTraceability` | 生成内容的引用溯源 | `News[]` |
| `OutlineSearchResult` | 按大纲维度的素材检索结果 | `Articles[]` → `OutlineWritingArticle` |
| `OutlineWritingArticle` | 新闻/素材对象，带大纲归属 | — |
| `TopicSelection` | 选题对象（视角 + 摘要 + 大纲） | `Outlines[]` |
| `WritingOutline` | 写作大纲（树形，可递归） | `Articles[]`、`Children[]` → 自身 |
| `WritingStyleTemplateDefine` | 写作文体模板定义 | `Fields[]` → `WritingStyleTemplateField` |
| `WritingStyleTemplateField` | 文体模板的单个表单字段定义 | `Enums[]`、`CascadingFields[]` → 自身、`Style` |

## 检索与素材类结构

### HottopicNews

新闻对象，字段：`Title`（标题）、`Content`（正文）、`Url`（原文链接）、`Comments`（评论数组，元素为对象，含 `Text` 评论内容）。详见 [HottopicNews](../../raw/_short/api-aimiaobi-2023-08-01-hottopicnews-779e2b5c8de53e3e.md)。

### OutlineWritingArticle

素材/新闻的通用载体，被 `OutlineSearchResult.Articles` 与 `WritingOutline.Articles` 复用：

| 字段 | 类型 | 说明 |
| --- | --- | --- |
| `Url` / `Title` / `Content` | string | 素材链接、标题、正文 |
| `SearchSource` | string | 检索源编码 |
| `SearchSourceName` | string | 检索源名称 |
| `PubTime` | string | 发布时间，形如 `2023-04-11 06:14:07` |
| `PrimaryOutline` | string | 所属一级大纲名称 |
| `Outline` | string | 所属叶子大纲名称 |

字段定义见 [OutlineWritingArticle](../../raw/_short/api-aimiaobi-2023-08-01-struct-outlinewritingart-7df9620fedc7db99.md)。`PrimaryOutline` + `Outline` 是把素材回填到大纲节点的关键依据。

### OutlineSearchResult

大纲检索结果：`Query`（实际检索 query）、`Outline`（命中的大纲）、`OutlineId`（大纲唯一标识）、`PrimaryOutline`（一级大纲）、`Articles`（`OutlineWritingArticle` 列表）。参见 [OutlineSearchResult](../../raw/_short/api-aimiaobi-2023-08-01-struct-outlinesearchresu-ecc7ccc1567368c1.md)。

### GenerateTraceability

生成结果的溯源信息，`News` 为 `array<object>`，每个元素包含 `Url`、`Title`、`PubTime`、`SearchSourceName`、`SearchSource`、`Index`。

`Index`（integer，从 1 开始）对应生成正文中的角标占位 `n`，用于把正文引用与新闻条目一一对应。渲染时建议先按 `Index` 建索引表，再替换正文角标为链接或脚注。字段见 [GenerateTraceability](../../raw/_short/api-aimiaobi-2023-08-01-struct-generatetraceabil-619a2841f2a0d3b2.md)。

> **注意**：`SearchSource` 在 `GenerateTraceability` 中描述为「检索源唯一标识」，而在 `OutlineWritingArticle` 中描述为「检索源编码」，两处示例值也不一致（前者示例为「检索源唯一标识」，后者为「检索源编码」）。跨结构做检索源关联时，不要假定二者可直接等值 join，建议以实际接口返回为准并做兼容映射。

## 选题与大纲结构

### TopicSelection

选题对象：`Point`（选题视角）、`Summary`（选题摘要）、`Outlines`（选题大纲数组，元素含 `Outline` 大纲文本与 `Summary` 大纲摘要）。注意此处的大纲是扁平列表且无 ID，与 `WritingOutline` 不是同一结构。见 [TopicSelection](../../raw/_short/api-aimiaobi-2023-08-01-struct-topicselection-ca6fa6605ea7a8a7.md)。

### WritingOutline

写作大纲，树形结构，是写作链路的核心载体：

| 字段 | 类型 | 说明 |
| --- | --- | --- |
| `OutlineId` | string | 大纲唯一标识，跨接口引用用此值 |
| `Outline` | string | 大纲名称 |
| `WritingTips` | string | 该节点的写作要求/提示 |
| `SearchKeyWordList` | array\<string\> | 该节点的检索关键词列表 |
| `WordCount` | string | 字数要求的**自然语言描述**（如「1K 字」「不低于 500 字」） |
| `Articles` | array\<OutlineWritingArticle\> | 该节点引用的素材 |
| `Children` | array\<WritingOutline\> | 子大纲，递归同构 |

完整定义见 [WritingOutline](../../raw/_short/api-aimiaobi-2023-08-01-struct-writingoutline-b8942a4454fc3a65.md)。

结构示意（省略无关字段）：

```json
{
  "OutlineId": "root-1",
  "Outline": "大学生正能量的一天",
  "WordCount": "不低于 500 字",
  "SearchKeyWordList": ["高校环保义卖案例"],
  "Articles": [{ "Title": "...", "Outline": "晨光中的自律" }],
  "Children": [
    {
      "OutlineId": "leaf-1",
      "Outline": "晨光中的自律：清晨6:30的校园",
      "WritingTips": "以场景描写开头",
      "Children": []
    }
  ]
}
```

> **注意**：`WordCount` 类型为 string 而非 integer，内容是字数要求的描述性文本，不能直接当作数值上限做截断或校验；如需数值约束请自行解析或改用文体模板中的数值字段。

## 文体模板结构

### WritingStyleTemplateDefine

文体模板定义 = `Fields`（`WritingStyleTemplateField` 列表，描述表单结构）+ `Example`（示例表单，元素为 `{ Key, Value }` 的键值对，`Value` 为 string）。前端可据 `Fields` 动态渲染表单，据 `Example` 填充默认示例。见 [WritingStyleTemplateDefine](../../raw/_short/api-aimiaobi-2023-08-01-struct-writingstyletempl-aeaddfc8c9bfdfc2.md)。

### WritingStyleTemplateField

单个表单字段定义，字段可分为四组：

- **标识与基础**：`Key`（字段 KEY，如 `topic`）、`Name`（展示名）、`Description`（提示文案）、`Required`（是否必填）、`BuildIn`（是否内置字段）、`InitialValue`（初始值，string）。
- **取值约束**：字符长度 `MinLength` / `MaxLength`（integer）；数值范围 `Min` / `Max`（number）；数组元素个数 `MaxItem`（integer）；数组内单元素长度 `MinItemLength` / `MaxItemLength`（integer）。
- **枚举与级联**：`Enums`（元素含 `Key`、`Name`、`CascadingFields`（string 列表））；字段级 `CascadingFields` 为 `WritingStyleTemplateField` 列表，即级联字段本身也是完整字段定义，可递归。级联的具体用法参考「通知文体」的定义。
- **前端样式 `Style`（object）**：`Type`（组件类型）、`Placeholder`、`Suffix`（单位后缀）、`ShowTime`（日期选择器是否含时间）、`Format`（日期格式，如 `yyyy-mm-dd`）。

`Style.Type` 文档给出的可选值为：`input`、`textArea`、`inputNumber`、`datePicker`、`segmented`、`select`、`inputWord`、`inputTree`。完整字段表见 [WritingStyleTemplateField](../../raw/_short/api-aimiaobi-2023-08-01-struct-writingstyletempl-0bda4003ff632a24.md)。

> **注意**：`Style.Type` 的示例值为 `media`，但不在文档列出的可选值枚举中，说明枚举列表可能滞后于线上实现。渲染表单时请对未知 `Type` 做降级处理（如回退为 `input`），不要用严格枚举校验直接抛错。

## 使用方式

1. **按 ID 串联链路**：选题（`TopicSelection`）→ 大纲（`WritingOutline.OutlineId`）→ 检索（`OutlineSearchResult.OutlineId` / `Query`）→ 写作与溯源（`GenerateTraceability`）。跨接口传递时优先使用 `OutlineId`，而非大纲文本。
2. **素材归属回填**：检索返回的 `OutlineWritingArticle` 通过 `PrimaryOutline` / `Outline` 标明归属节点，可据此挂载到 `WritingOutline` 对应节点的 `Articles` 上；名称可能重复，建议结合 `OutlineId` 与树路径消歧。
3. **递归解析**：`WritingOutline.Children` 与 `WritingStyleTemplateField.CascadingFields` 均为自引用结构，解析器需支持递归，并设置深度上限防御异常数据。
4. **动态表单**：以 `WritingStyleTemplateDefine.Fields` 驱动渲染，用 `Required`、长度/数值/数组约束做前端校验，用 `Enums[].CascadingFields` 与字段级 `CascadingFields` 控制联动显隐。提交时表单值统一按 string 传递（参考 `Example[].Value`）。
5. **溯源渲染**：按 `GenerateTraceability.News[].Index` 替换正文角标 `n`，`Url` 作为跳转链接，`Title` / `PubTime` / `SearchSourceName` 作为展示信息。

## 限制与注意事项

- 本页仅覆盖公共数据结构，不含具体接口的请求参数、鉴权与错误码；调用方式请查阅对应 API 文档。
- 所有时间字段（`PubTime`）均为 string，格式形如 `yyyy-MM-dd HH:mm:ss`，文档未声明时区，跨时区展示需自行约定。
- 多数组字段在文档中仅标注为 `array`（如 `HottopicNews.Comments`、`OutlineSearchResult.Articles`、`WritingOutline.Articles` / `Children`），元素类型需结合子表或引用结构判断；反序列化时建议对 `null` 与空数组做统一兜底。
- 文档未给出各字符串字段的最大长度、数组最大元素数（`MaxItem` 等约束仅适用于文体模板表单），不要假设无上限。
- `BuildIn=true` 的内置字段通常由平台预置，自定义模板时避免覆盖其 `Key`。
- 结构索引中 `HottopicNews` 的文件名与其他结构不同（缺少 `struct-` 前缀），按目录索引跳转时注意路径差异。

## 来源文档

- [数据结构](../../raw/_short/api-aimiaobi-2023-08-01-struct-dir-8d9cdd01a7255bee.md) · [官网](https://help.aliyun.com/zh/model-studio/api-aimiaobi-2023-08-01-struct-dir)
- [HottopicNews](../../raw/_short/api-aimiaobi-2023-08-01-hottopicnews-779e2b5c8de53e3e.md) · [官网](https://help.aliyun.com/zh/model-studio/api-aimiaobi-2023-08-01-hottopicnews)
- [GenerateTraceability](../../raw/_short/api-aimiaobi-2023-08-01-struct-generatetraceabil-619a2841f2a0d3b2.md) · [官网](https://help.aliyun.com/zh/model-studio/api-aimiaobi-2023-08-01-struct-generatetraceability)
- [OutlineSearchResult](../../raw/_short/api-aimiaobi-2023-08-01-struct-outlinesearchresu-ecc7ccc1567368c1.md) · [官网](https://help.aliyun.com/zh/model-studio/api-aimiaobi-2023-08-01-struct-outlinesearchresult)
- [TopicSelection](../../raw/_short/api-aimiaobi-2023-08-01-struct-topicselection-ca6fa6605ea7a8a7.md) · [官网](https://help.aliyun.com/zh/model-studio/api-aimiaobi-2023-08-01-struct-topicselection)
- [OutlineWritingArticle](../../raw/_short/api-aimiaobi-2023-08-01-struct-outlinewritingart-7df9620fedc7db99.md) · [官网](https://help.aliyun.com/zh/model-studio/api-aimiaobi-2023-08-01-struct-outlinewritingarticle)
- [WritingOutline](../../raw/_short/api-aimiaobi-2023-08-01-struct-writingoutline-b8942a4454fc3a65.md) · [官网](https://help.aliyun.com/zh/model-studio/api-aimiaobi-2023-08-01-struct-writingoutline)
- [WritingStyleTemplateField](../../raw/_short/api-aimiaobi-2023-08-01-struct-writingstyletempl-0bda4003ff632a24.md) · [官网](https://help.aliyun.com/zh/model-studio/api-aimiaobi-2023-08-01-struct-writingstyletemplatefield)
- [WritingStyleTemplateDefine](../../raw/_short/api-aimiaobi-2023-08-01-struct-writingstyletempl-aeaddfc8c9bfdfc2.md) · [官网](https://help.aliyun.com/zh/model-studio/api-aimiaobi-2023-08-01-struct-writingstyletemplatedefine)


