---
source_url: https://help.aliyun.com/zh/model-studio/rag/playground
---

# 在 Playground 中测试检索和问答

用同一个问题比较原文切片和模型回答，检查回答引用了哪些文档。

Playground 是知识库的交互式调试面板。选择一个或多个知识库，输入问题，即可实时查看检索结果与模型回答。

> **说明**
>
> 知识问答会消耗免费额度或产生按量付费费用。

<a id="功能"></a>

<a id="h-ragpg-features"></a>

## 功能

| 功能 | 说明 |
| --- | --- |
| 检索/问答切换 | 顶部切换 **知识问答**（检索后由大模型生成回答）与 **知识检索**（仅返回相关切片，不生成） |
| 模型切换 | 支持 Qwen 系列模型，可对比生成效果 |
| 引用高亮 | 回答中标注引用来源，点击可定位到原文切片 |
| 知识源可视化 | 显示命中文档卡片与数据源计数 |

<a id="使用步骤"></a>

<a id="h-ragpg-steps"></a>

## 使用步骤

1.  **进入 Playground**：登录控制台，进入 [**Playground**](https://bailian.console.aliyun.com/cn-beijing/rag/playground)。
2.  **选择知识库**：本例选择一个知识库。在列表中单击对应的卡片。
3.  **选择检索或问答模式**：在顶部切换 **知识问答**（检索后生成自然语言回答）或 **知识检索**（仅返回相关切片列表）。
4.  输入问题并查看结果。
    -   **知识检索**返回命中切片和相关性分数。确认切片来自目标文件，且包含回答问题所需的内容。
    -   **知识问答**生成回答。展开引用标注（如 \[1\]），将关键数值和出处与原文逐一比对。

如果没有命中，先[检查文档状态](../data-connection-overview/documents.md#h-ragdoc-status)。已命中正确切片但回答仍不准确时，[排查生成参数](../reference/rag-optimization.md#h-ragopt-diagnose)。确认效果后，按需发布[检索服务](rag-knowledge-retrieval.md)或[问答服务](rag-knowledge-qa.md)。

<a id="使用建议"></a>

<a id="h-ragpg-tips"></a>

## 使用建议

> **重要**
>
> Playground 适合用来验证知识库的检索质量和问答效果。在正式接入应用前，建议先在 Playground 中测试几轮，确认召回和回答符合预期。

-   **切片质量检查**：观察返回的切片是否包含正确答案，如果命中率低，调整[切片策略](../data-connection-overview/chunking.md)
-   **模型对比**：切换不同 Qwen 模型对比回答质量，选择最适合业务场景的模型

<a id="与知识库详情页的区别"></a>

<a id="h-ragpg-compare"></a>

## 与知识库详情页的区别

| 入口 | 适用场景 |
| --- | --- |
| Playground | 对一个或多个知识库测试检索与问答 |
| 知识库详情页 → 知识检索 | 针对单个知识库做召回测试 |
| 知识库详情页 → 知识问答 | 针对单个知识库做问答测试 |
