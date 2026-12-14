# agent development api aimiaobi 2023 08 01 struct dir

本文档汇总了百炼平台妙笔（Aimiao）Agent 开发 API（版本 2023-08-01）中涉及的核心数据结构定义。这些结构体主要用于描述新闻溯源、热点资讯、写作大纲生成、素材检索以及文体模板配置等场景下的请求与响应数据格式，为开发者提供标准化的数据交互规范。

## 核心数据结构概览

在妙笔 Agent 的开发过程中，主要依赖以下八类数据结构来承载业务逻辑数据。详细字段定义请参考 [数据结构](../../raw/_short/api-aimiaobi-2023-08-01-struct-dir-8d9cdd01a7255bee.md) 索引页。

### 1. 新闻与溯源相关
*   **GenerateTraceability**：用于返回文章生成的溯源信息，包含引用的新闻列表及其 URL、标题、发布时间及检索源标识。
*   **HottopicNews**：描述热点新闻对象，包含标题、内容、URL 链接以及评论列表。

### 2. 写作大纲与素材相关
*   **WritingOutline**：核心的写作大纲结构，支持递归嵌套（通过 `Children` 字段），包含大纲 ID、名称、写作提示、字数要求、检索关键词及引用的文章列表。
*   **OutlineSearchResult**：大纲检索结果，记录了检索 Query、匹配的大纲层级（一级/叶子）、大纲 ID 以及关联的素材列表。
*   **OutlineWritingArticle**：具体的素材或新闻对象，除了基础的 URL、标题、内容和发布时间外，还标记了该素材所属的一级大纲和叶子大纲，便于前端展示素材归属关系。
*   **TopicSelection**：选题对象，包含选题视角、摘要以及由多个大纲组成的列表，每个大纲项也包含独立的摘要信息。

### 3. 文体模板配置
*   **WritingStyleTemplateDefine**：写作文体模板的定义，包含表单字段列表（`Fields`）和示例数据（`Example`）。
*   **WritingStyleTemplateField**：单个表单字段的详细定义，涵盖输入类型、校验规则（长度、数值范围）、枚举值、级联关系及前端样式配置。

## 关键参数详解

### 素材与大纲关联
在 [OutlineWritingArticle](../../raw/_short/api-aimiaobi-2023-08-01-struct-outlinewritingart-7df9620fedc7db99.md) 结构中，`PrimaryOutline` 和 `Outline` 字段至关重要。前者标识素材属于哪个一级大纲，后者标识具体属于哪个叶子节点大纲。这种设计允许开发者在渲染界面时，将检索到的素材准确挂载到对应的章节下。

### 文体模板字段约束
[WritingStyleTemplateField](../../raw/_short/api-aimiaobi-2023-08-01-struct-writingstyletempl-0bda4003ff632a24.md) 提供了丰富的前端组件映射能力。
*   **Type**：指定前端组件类型，可选值包括 `input`, `textArea`, `inputNumber`, `datePicker`, `segmented`, `select`, `inputWord`, `inputTree` 等。
*   **Validation**：通过 `MinLength`, `MaxLength`, `Min`, `Max` 等字段实现基础校验；对于数组类型，使用 `MinItemLength`, `MaxItemLength` 控制元素长度，`MaxItem` 控制数组最大个数。
*   **Cascading**：支持 `CascadingFields` 实现字段间的级联联动，例如选择“通知”文体后动态显示特定的子字段。

### 溯源索引机制
在 [GenerateTraceability](../../raw/_short/api-aimiaobi-2023-08-01-struct-generatetraceabil-619a2841f2a0d3b2.md) 中，`Index` 字段表示引用新闻在原文中的索引位置（从 1 开始，对应 `n` 格式）。开发者需确保在展示生成文本时，正确解析此索引以高亮或链接至对应的 `News` 对象。

## 使用方式与注意事项

1.  **递归结构处理**：`WritingOutline` 结构支持无限层级的子大纲（`Children` 数组中包含 `WritingOutline` 对象）。在序列化或反序列化时，需注意防止循环引用导致的栈溢出，并合理设置递归深度限制。
2.  **日期格式统一**：多个结构体（如 `GenerateTraceability`, `OutlineWritingArticle`）中的时间字段（`PubTime`）均为字符串类型，示例格式为 `yyyy-MM-dd HH:mm:ss`。建议在客户端进行统一的时区转换和格式化展示。
3.  **空值处理**：部分字段如 `Comments`（在 `HottopicNews` 中）或 `Enums`（在 `WritingStyleTemplateField` 中）可能为空数组或 null，前端渲染时需做好判空处理。

> **注意**：在原始文档 [数据结构](../../raw/_short/api-aimiaobi-2023-08-01-struct-dir-8d9cdd01a7255bee.md) 的目录列表中，`HottopicNews` 的文件名路径与其他结构体命名风格略有不同（缺少 `struct-` 前缀），但在实际 API 调用和数据解析中，应严格遵循各子文档中定义的 JSON Key 名称，而非文件名。

## 来源文档

- [数据结构](../../raw/_short/api-aimiaobi-2023-08-01-struct-dir-8d9cdd01a7255bee.md) · [官网](https://help.aliyun.com/zh/model-studio/api-aimiaobi-2023-08-01-struct-dir)
- [GenerateTraceability](../../raw/_short/api-aimiaobi-2023-08-01-struct-generatetraceabil-619a2841f2a0d3b2.md) · [官网](https://help.aliyun.com/zh/model-studio/api-aimiaobi-2023-08-01-struct-generatetraceability)
- [HottopicNews](../../raw/_short/api-aimiaobi-2023-08-01-hottopicnews-779e2b5c8de53e3e.md) · [官网](https://help.aliyun.com/zh/model-studio/api-aimiaobi-2023-08-01-hottopicnews)
- [OutlineSearchResult](../../raw/_short/api-aimiaobi-2023-08-01-struct-outlinesearchresu-ecc7ccc1567368c1.md) · [官网](https://help.aliyun.com/zh/model-studio/api-aimiaobi-2023-08-01-struct-outlinesearchresult)
- [OutlineWritingArticle](../../raw/_short/api-aimiaobi-2023-08-01-struct-outlinewritingart-7df9620fedc7db99.md) · [官网](https://help.aliyun.com/zh/model-studio/api-aimiaobi-2023-08-01-struct-outlinewritingarticle)
- [TopicSelection](../../raw/_short/api-aimiaobi-2023-08-01-struct-topicselection-ca6fa6605ea7a8a7.md) · [官网](https://help.aliyun.com/zh/model-studio/api-aimiaobi-2023-08-01-struct-topicselection)
- [WritingOutline](../../raw/_short/api-aimiaobi-2023-08-01-struct-writingoutline-b8942a4454fc3a65.md) · [官网](https://help.aliyun.com/zh/model-studio/api-aimiaobi-2023-08-01-struct-writingoutline)
- [WritingStyleTemplateDefine](../../raw/_short/api-aimiaobi-2023-08-01-struct-writingstyletempl-aeaddfc8c9bfdfc2.md) · [官网](https://help.aliyun.com/zh/model-studio/api-aimiaobi-2023-08-01-struct-writingstyletemplatedefine)
- [WritingStyleTemplateField](../../raw/_short/api-aimiaobi-2023-08-01-struct-writingstyletempl-0bda4003ff632a24.md) · [官网](https://help.aliyun.com/zh/model-studio/api-aimiaobi-2023-08-01-struct-writingstyletemplatefield)


