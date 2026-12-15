# agent development api aimiaobi 2023 08 01 struct dir

本文档汇总了百炼平台妙笔（Aimiao）Agent 开发 API（版本 2023-08-01）中涉及的核心数据结构定义。这些结构体主要用于描述文章生成、大纲检索、选题推荐及文体模板配置等场景下的输入输出对象，帮助开发者准确解析 API 响应数据。

## 核心数据结构概览

在 [数据结构](../../raw/_short/api-aimiaobi-2023-08-01-struct-dir-8d9cdd01a7255bee.md) 索引页中，列出了该模块下所有可用的结构体类型。主要包含以下几类：

*   **内容生成与溯源**：`GenerateTraceability`、`HottopicNews`
*   **大纲与素材管理**：`OutlineSearchResult`、`OutlineWritingArticle`、`WritingOutline`
*   **选题与文体配置**：`TopicSelection`、`WritingStyleTemplateDefine`、`WritingStyleTemplateField`

## 关键参数详解

### 1. 溯源与新闻数据

**GenerateTraceability** 用于返回生成内容的来源信息，确保 AI 创作的可追溯性。其核心字段包括 `News` 数组，每个元素包含 `Url`、`Title`、`PubTime` 以及 `Index`（原文中的引用索引）。

**HottopicNews** 则侧重于热点新闻的展示，包含 `Title`、`Content`、`Url` 以及 `Comments`（评论列表）。

> **注意**：`GenerateTraceability` 中的 `Index` 字段从 1 开始计数，对应原文中的 `n` 引用标记；而 `HottopicNews` 未提供此类索引字段，两者适用场景不同，请勿混用。

### 2. 大纲与素材关联

**OutlineSearchResult** 是大纲检索的结果对象，包含 `Query`（检索词）、`Outline`（大纲内容）、`OutlineId` 以及关联的 `Articles` 列表。

**OutlineWritingArticle** 描述了具体的素材或新闻对象，除了基础的 `Url`、`Title`、`Content` 外，还特别包含了 `PrimaryOutline`（所属一级大纲）和 `Outline`（所属叶子大纲），用于建立素材与大纲结构的层级关系。

**WritingOutline** 定义了写作大纲的结构，支持递归嵌套（通过 `Children` 字段）。它包含 `WritingTips`（写作提示）、`SearchKeyWordList`（检索关键词）以及 `WordCount`（字数要求描述）。

### 3. 选题与文体模板

**TopicSelection** 用于返回推荐的选题视角，包含 `Point`（视角）、`Summary`（摘要）以及 `Outlines`（大纲列表）。

**WritingStyleTemplateDefine** 和 **WritingStyleTemplateField** 共同构成了文体模板的定义体系。前者包含 `Fields`（表单字段列表）和 `Example`（示例值）；后者详细定义了每个字段的属性，如 `Type`（前端组件类型）、`Required`（是否必填）、`MinLength`/`MaxLength`（长度限制）以及 `Enums`（枚举值）。

## 使用方式与注意事项

1.  **字段类型匹配**：在解析 `WritingStyleTemplateField` 时，需根据 `Type` 字段动态渲染前端组件。支持的类型包括 `"input"`, `"textArea"`, `"inputNumber"`, `"datePicker"`, `"segmented"`, `"select"`, `"inputWord"`, `"inputTree"`。
2.  **级联字段处理**：`WritingStyleTemplateField` 中包含 `CascadingFields` 数组，表示该字段可能依赖于其他字段的值进行联动显示或选项过滤，开发时需实现相应的逻辑处理。
3.  **日期格式规范**：涉及时间字段的结构（如 `GenerateTraceability` 中的 `PubTime` 和 `WritingStyleTemplateField` 中的 `Format`），通常遵循 `yyyy-MM-dd HH:mm:ss` 或 `yyyy-mm-dd` 格式，具体以接口实际返回为准。
4.  **内置字段标识**：`WritingStyleTemplateField` 中的 `BuildIn` 布尔值指示该字段是否为系统内置字段，自定义扩展时应避免覆盖内置 Key。

## 来源文档

- [数据结构](../../raw/_short/api-aimiaobi-2023-08-01-struct-dir-8d9cdd01a7255bee.md) · [官网](https://help.aliyun.com/zh/model-studio/api-aimiaobi-2023-08-01-struct-dir)
- [GenerateTraceability](../../raw/_short/api-aimiaobi-2023-08-01-struct-generatetraceabil-619a2841f2a0d3b2.md) · [官网](https://help.aliyun.com/zh/model-studio/api-aimiaobi-2023-08-01-struct-generatetraceability)
- [HottopicNews](../../raw/_short/api-aimiaobi-2023-08-01-hottopicnews-779e2b5c8de53e3e.md) · [官网](https://help.aliyun.com/zh/model-studio/api-aimiaobi-2023-08-01-hottopicnews)
- [OutlineSearchResult](../../raw/_short/api-aimiaobi-2023-08-01-struct-outlinesearchresu-ecc7ccc1567368c1.md) · [官网](https://help.aliyun.com/zh/model-studio/api-aimiaobi-2023-08-01-struct-outlinesearchresult)
- [OutlineWritingArticle](../../raw/_short/api-aimiaobi-2023-08-01-struct-outlinewritingart-7df9620fedc7db99.md) · [官网](https://help.aliyun.com/zh/model-studio/api-aimiaobi-2023-08-01-struct-outlinewritingarticle)
- [TopicSelection](../../raw/_short/api-aimiaobi-2023-08-01-struct-topicselection-ca6fa6605ea7a8a7.md) · [官网](https://help.aliyun.com/zh/model-studio/api-aimiaobi-2023-08-01-struct-topicselection)
- [WritingStyleTemplateDefine](../../raw/_short/api-aimiaobi-2023-08-01-struct-writingstyletempl-aeaddfc8c9bfdfc2.md) · [官网](https://help.aliyun.com/zh/model-studio/api-aimiaobi-2023-08-01-struct-writingstyletemplatedefine)
- [WritingOutline](../../raw/_short/api-aimiaobi-2023-08-01-struct-writingoutline-b8942a4454fc3a65.md) · [官网](https://help.aliyun.com/zh/model-studio/api-aimiaobi-2023-08-01-struct-writingoutline)
- [WritingStyleTemplateField](../../raw/_short/api-aimiaobi-2023-08-01-struct-writingstyletempl-0bda4003ff632a24.md) · [官网](https://help.aliyun.com/zh/model-studio/api-aimiaobi-2023-08-01-struct-writingstyletemplatefield)


