# agent development api aimiaobi 2023 08 01 dir wonderful reading generate class

妙读（Wonderful Reading）生成类 API 旨在为开发者提供针对文档、书籍及多源内容的智能处理能力，涵盖摘要生成、导读提取、脑图构建、风格改写及评论预测等场景。该系列接口支持多语言输入输出，并允许通过自定义 Prompt 和模型选择来优化生成效果，适用于内容聚合、知识图谱构建及舆情模拟等业务需求。

## 核心功能与接口概览

根据 [妙读-生成类](../../raw/_short/api-aimiaobi-2023-08-01-dir-wonderful-reading-ge-0afcf55a498d626e.md) 目录索引，主要包含以下八类生成能力：

| 接口名称 | 功能描述 | 适用场景 |
| :--- | :--- | :--- |
| **RunMultiDocIntroduction** | 多文档聚合摘要 | 对多篇文档/视频进行综合概述和关键要点提取 |
| **RunDocIntroduction** | 文档导读 | 单篇文档的全文总结、章节速览及分段摘要 |
| **RunDocSummary** | 文档摘要 | 仅需要单篇文档的全文总结时使用 |
| **RunBookIntroduction** | 书籍导读 | 抽取书籍内容概要、结构化卖点及热词 |
| **RunDocBrainmap** | 文档脑图 | 基于文章或书生成三级脑图，支持控制节点数量 |
| **RunBookBrainmap** | 书籍脑图 | 专门针对书籍结构生成的脑图 |
| **RunDocWashing** | 文本改写 |将文章转换为指定文体风格（如小红书、新闻等） |
| **RunCommentGeneration** | 客户之声预测 | 基于文章内容预测用户评论，支持情感倾向控制 |

> **注意**：若仅需对单篇文章进行全文总结，建议使用 `RunDocSummary` 而非 `RunDocIntroduction`，后者包含更复杂的章节解析逻辑，详见 [RunDocIntroduction - 文档导读](../../raw/_short/api-aimiaobi-2023-08-01-rundocintroduction-10faef44b834783f.md)。

## 关键参数说明

所有接口均遵循阿里云百炼的标准调用规范，以下是通用及特定接口的关键参数：

### 1. 通用必填参数
*   **WorkspaceId**: 阿里云百炼业务空间唯一标识。获取方式参见各接口文档中的链接指引。
*   **SessionId**: 对话 ID，用于维持会话上下文。
*   **DocId / DocIds**: 
    *   单文档接口使用 `DocId` (string)。
    *   多文档接口使用 `DocIds` (array of string)。
    *   *注*：部分接口（如 `RunDocIntroduction`, `RunDocBrainmap`）支持传入 `referenceContent` 或 `RecommendContent` 直接处理文本内容，此时该字段优先级高于 `DocId`。

### 2. 模型与控制参数
*   **ModelName / ModelId**: 用户自定义模型名称。目前支持 `quanmiao-max` 和 `quanmiao-plus`。不同接口中参数名可能略有差异（如 `RunDocWashing` 使用 `ModelId`），请参照具体接口定义。
*   **Prompt 类参数**: 
    *   `SummaryPrompt`: 摘要/总结的自定义要求。
    *   `KeyPointPrompt`: 关键点的自定义要求。
    *   `IntroductionPrompt`: 导读内容的自定义要求。
    *   `Query` / `Prompt`: 在 `RunDocSummary` 和脑图接口中用于传递附加指令。
*   **CleanCache**: Boolean 类型，是否清除当前缓存以强制重新生成。

### 3. 特定功能参数
*   **RunDocWashing (改写)**:
    *   `WritingTypeName`: 目标文体（如“小红书文体”、“专业新闻文体”）。
    *   `ReferenceContent`: **必填**，待改写的原始文章内容。
    *   `WordNumber`: 改写后的字数要求。
*   **RunCommentGeneration (评论预测)**:
    *   `SourceMaterial`: **必填**，要评论的文章内容。
    *   `NumComments`: **必填**，生成的评论条数。
    *   `Type`: 评论类型分布（JSON Object），可选值包括 `emotion`, `opinion`, `interaction`, `experience`, `humor`。
    *   `Sentiment`: 情感倾向分布（JSON Object），可选值包括 `positive`, `neutral`, `negative`。
    *   `LengthRange`: 长度范围分布（JSON Object），可选值包括 `short`, `medium`, `long`。
*   **Brainmap (脑图)**:
    *   `NodeNumber`: 第二级节点的数量。
    *   `WordNumber`: 叶子节点文字的个数限制。

## 使用方式与响应结构

### 请求语法
大多数接口采用 POST 请求，路径通常为 `/miaodu/stream/[ActionName]` 或 `/quanmiao/aimiaobi/[ActionName]`。例如：
```text
POST /miaodu/stream/runMultiDocIntroduction HTTP/1.1
```

### 响应结构
返回数据通常包含 `Header`（状态信息）、`Payload`（业务数据）和 `Usage`（Token 消耗）。

*   **流式事件**: `Header.Event` 指示当前状态，如 `task-started`, `finished`, `result-generated` 等。
*   **输出内容**:
    *   摘要/导读类：位于 `Payload.Output.Summary` 或 `Payload.Output.Introductions` 数组中。
    *   脑图类：位于 `Payload.Output.Content`，通常为 JSON 字符串格式。
    *   改写/评论类：位于 `Payload.Output.Text`。
*   **Token 统计**: `Payload.Usage` 中包含 `InputTokens`, `OutputTokens`, `TotalTokens`。

参考 [RunMultiDocIntroduction - 多文档聚合摘要](../../raw/_short/api-aimiaobi-2023-08-01-runmultidocintroduction-1aa5a5e92698ff45.md) 的示例，成功响应如下：
```json
{
  "RequestId": "...",
  "Header": { "Event": "finished", ... },
  "Payload": {
    "Output": {
      "Summary": "大纲摘要内容",
      "KeyPoints": [ { "KeyPoint": "...", "Source": "..." } ]
    },
    "Usage": { "TotalTokens": 165, ... }
  }
}
```

## 限制与注意事项

1.  **权限配置**: 调用前需确保 RAM 用户或角色拥有对应操作的权限（如 `aimiaobi:RunMultiDocIntroduction`）。若遇到 `403 NoPermission` 错误，请检查 `WorkspaceId` 赋值是否正确以及权限策略是否生效。
2.  **内容优先级**: 在支持直接传入文本内容的接口中（如 `RunDocIntroduction` 的 `referenceContent`），显式传入的内容优先于通过 `DocId` 引用的文档。
3.  **多语言支持**: 所有接口均支持多语言的输入和输出，可通过 Prompt 参数指定输出语言（如“用英文输出”）。
4.  **调试建议**: 建议在 OpenAPI Explorer 中先行调试，以自动生成 SDK 代码示例并验证签名逻辑。

## 来源文档

- [妙读-生成类](../../raw/_short/api-aimiaobi-2023-08-01-dir-wonderful-reading-ge-0afcf55a498d626e.md) · [官网](https://help.aliyun.com/zh/model-studio/api-aimiaobi-2023-08-01-dir-wonderful-reading-generate-class)
- [RunMultiDocIntroduction - 多文档聚合摘要](../../raw/_short/api-aimiaobi-2023-08-01-runmultidocintroduction-1aa5a5e92698ff45.md) · [官网](https://help.aliyun.com/zh/model-studio/api-aimiaobi-2023-08-01-runmultidocintroduction)
- [RunDocIntroduction - 文档导读](../../raw/_short/api-aimiaobi-2023-08-01-rundocintroduction-10faef44b834783f.md) · [官网](https://help.aliyun.com/zh/model-studio/api-aimiaobi-2023-08-01-rundocintroduction)
- [RunDocSummary - 文档摘要](../../raw/_short/api-aimiaobi-2023-08-01-rundocsummary-747d3826b5a072aa.md) · [官网](https://help.aliyun.com/zh/model-studio/api-aimiaobi-2023-08-01-rundocsummary)
- [RunBookIntroduction](../../raw/_short/api-aimiaobi-2023-08-01-runbookintroduction-187585ee56810a9d.md) · [官网](https://help.aliyun.com/zh/model-studio/api-aimiaobi-2023-08-01-runbookintroduction)
- [RunDocWashing - 改写](../../raw/_short/api-aimiaobi-2023-08-01-rundocwashing-c04c4d4024297e9e.md) · [官网](https://help.aliyun.com/zh/model-studio/api-aimiaobi-2023-08-01-rundocwashing)
- [RunBookBrainmap](../../raw/_short/api-aimiaobi-2023-08-01-runbookbrainmap-6df4d57ebb0aa70e.md) · [官网](https://help.aliyun.com/zh/model-studio/api-aimiaobi-2023-08-01-runbookbrainmap)
- [RunCommentGeneration - 客户之声预测](../../raw/_short/api-aimiaobi-2023-08-01-runcommentgeneration-14291096fd211b29.md) · [官网](https://help.aliyun.com/zh/model-studio/api-aimiaobi-2023-08-01-runcommentgeneration)
- [RunDocBrainmap](../../raw/_short/api-aimiaobi-2023-08-01-rundocbrainmap-dc8e5bb64d710c98.md) · [官网](https://help.aliyun.com/zh/model-studio/api-aimiaobi-2023-08-01-rundocbrainmap)


