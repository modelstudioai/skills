# get started with models model list embedding reranking

百炼平台提供了丰富的向量（Embedding）与重排序（Rerank）模型，涵盖文本、多模态及视觉专用场景。开发者可根据对精度、成本、延迟及输入模态的需求，选择从轻量级 Flash 版本到高性能 Qwen3.7/VL 系列的模型，以优化检索增强生成（RAG）、语义搜索及跨模态匹配的效果。

## 支持的模型分类

根据输入模态和应用场景，主要模型可分为以下三类：

### 1. 通用文本向量 (Text Embedding)
适用于纯文本的语义理解、检索和聚类。
*   **最新旗舰**：`qwen3.7-text-embedding` 支持最高 2560 维自定义向量，在 MTEB 等评测中性能显著提升；`qwen3.7-text-embedding-flash` 为轻量级版本，面向高吞吐低成本场景，支持 Sparse Embedding。
*   **经典系列**：`text-embedding-v4` 至 `v1`，其中 v4 基于 Qwen3 训练，支持 64~2048 维自定义。
*   **异步批处理**：`text-embedding-async-v1/v2` 适合离线大规模数据预处理，结果通过文件下载获取。

### 2. 多模态向量 (Multimodal Embedding)
支持文本、图片、视频的混合或单模态输入，输出统一表征向量。
*   **Qwen-VL 系列**：`qwen3-vl-embedding` 和 `qwen2.5-vl-embedding` 基于强大的 VL 底座，适用于复杂的跨模态检索（如图搜图、文搜视频）。
*   **视觉专用系列**：`tongyi-embedding-vision-plus/flash` 针对电商、安防等垂直领域优化，具备极高的性价比和特定场景下的优异表现。
*   **早期版本**：`multimodal-embedding-v1` 支持基础的多模态向量化。

### 3. 重排序模型 (Rerank)
用于对初步检索得到的候选文档进行二次精排，提升最终结果的相关性。
*   **文本重排**：`qwen3.7-text-rerank` 效果最优，尤其在 Web 检索和代码检索上提升显著；`qwen3-rerank` 对齐开源效果；`gte-rerank-v2` 提供稳定的多语言排序服务。
*   **多模态重排**：`qwen3-vl-rerank` 能够深入理解图文视频信息，优化跨模态搜索的准确率。

## 关键参数与能力对比

不同模型在上下文长度、向量维度及地域支持上存在差异，选型时需重点关注以下指标：

| 模型名称 | 最大输入长度 (Tokens) | 向量维度/特性 | 主要适用场景 | 参考文档 |
| :--- | :--- | :--- | :--- | :--- |
| qwen3.7-text-embedding | 131,072 | 256~2560 (自定义) | 高精度文本检索、长文档分析 | [qwen3.7-text-embedding](../../raw/_short/qwen3-7-text-embedding-478295fca1ec4866.md) |
| text-embedding-v4 | — | 64~2048 (自定义) | 通用文本向量化 | [text-embedding-v4](../../raw/model-user-guide/get-started-with-models/model-studio-model-list/model-list-embedding-reranking/text-embedding-v4.md) |
| qwen3-vl-embedding | 32,000 | 统一多模态向量 | 跨模态检索、视频/图像聚类 | [qwen3-vl-embedding](../../raw/_short/qwen3-vl-embedding-bf9582512d238ab7.md) |
| qwen3.7-text-rerank | 32,768 | 无输出向量，仅排序 | RAG 精排、搜索结果优化 | [qwen3.7-text-rerank](../../raw/_short/qwen3-7-text-rerank-932a730d5c14c17d.md) |
| tongyi-embedding-vision-flash | — | 轻量化视觉向量 | 电商/安防等垂直领域高性价比检索 | [tongyi-embedding-vision-flash](../../raw/_short/tongyi-embedding-vision-flash-5cf3486ac92ad1e2.md) |

> **注意**：部分旧版模型（如 `text-embedding-v1/v2/v3`）在文档中未明确标注具体的最大输入长度限制，实际调用时建议参考控制台最新说明或进行小规模测试。此外，`qwen3.7-text-embedding` 在新加坡区域不支持批量推理，而华北2（北京）区域支持。

## 使用方式与计费策略

所有模型均通过阿里云百炼 API 调用，计费模式主要分为“按 Token 计费”和“Batch File 计费”。

1.  **实时调用**：适用于在线查询场景。价格因模型而异，例如 `qwen3.7-text-embedding` 文本输入约为 0.5 元/百万 tokens，而轻量级的 `qwen3.7-text-embedding-flash` 仅为 0.125 元/百万 tokens。
2.  **批量推理 (Batch)**：适用于离线数据处理。通常享有更低单价，如 `qwen3.7-text-embedding` 的 Batch File 价格为 0.25 元/百万 tokens。
3.  **多模态计费**：图片和视频输入通常单独计价且高于文本。例如 `qwen3-vl-embedding` 的图片输入价格为 1.8 元/百万 tokens，文本输入为 0.7 元/百万 tokens。

具体价格请以 [百炼控制台](https://bailian.console.aliyun.com/cn-beijing/model/market) 显示的实时原价为准，限时优惠活动可能影响最终账单。

## 限制与注意事项

*   **限流 (Rate Limiting)**：各模型的 RPM（每分钟请求数）和 TPM（每分钟 Tokens）限制不同。例如，`qwen3.7-text-embedding` 在北京区域的 RPM 高达 24,000，而 `multimodal-embedding-v1` 仅为 120。高并发场景下需提前申请配额或采用异步接口。
*   **域名切换与向量复用**：若从 DashScope 共享域名切换至同地域的业务空间专属域名，只要保持模型版本、向量维度及预处理参数一致，已有向量索引可继续沿用。但若更换模型或调整维度，必须重建索引。详见 [text-embedding-v4](../../raw/model-user-guide/get-started-with-models/model-studio-model-list/model-list-embedding-reranking/text-embedding-v4.md) 中的常见问题解答。
*   **地域可用性**：并非所有模型在所有地域（如新加坡、中国香港）都可用，且同一模型在不同部署范围（国际/全球）下的价格和限流策略可能存在差异。例如 `qwen3-rerank` 在新加坡国际部署范围的价格高于北京区域。

## 来源文档

- [向量与重排序](../../raw/model-user-guide/get-started-with-models/model-studio-model-list/model-list-embedding-reranking.md) · [官网](https://help.aliyun.com/zh/model-studio/model-list-embedding-reranking)
- [qwen3.7-text-embedding](../../raw/_short/qwen3-7-text-embedding-478295fca1ec4866.md) · [官网](https://help.aliyun.com/zh/model-studio/qwen3-7-text-embedding)
- [qwen3.7-text-embedding-flash](../../raw/_short/qwen3-7-text-embedding-flash-b9536e88f34b801c.md) · [官网](https://help.aliyun.com/zh/model-studio/qwen3-7-text-embedding-flash)
- [qwen3-vl-embedding](../../raw/_short/qwen3-vl-embedding-bf9582512d238ab7.md) · [官网](https://help.aliyun.com/zh/model-studio/qwen3-vl-embedding)
- [qwen3-vl-rerank](../../raw/model-user-guide/get-started-with-models/model-studio-model-list/model-list-embedding-reranking/qwen3-vl-rerank.md) · [官网](https://help.aliyun.com/zh/model-studio/qwen3-vl-rerank)
- [qwen2.5-vl-embedding](../../raw/_short/qwen2-5-vl-embedding-ab6a432c7e5a7979.md) · [官网](https://help.aliyun.com/zh/model-studio/qwen2-5-vl-embedding)
- [qwen3.7-text-rerank](../../raw/_short/qwen3-7-text-rerank-932a730d5c14c17d.md) · [官网](https://help.aliyun.com/zh/model-studio/qwen3-7-text-rerank)
- [qwen3-rerank](../../raw/model-user-guide/get-started-with-models/model-studio-model-list/model-list-embedding-reranking/qwen3-rerank.md) · [官网](https://help.aliyun.com/zh/model-studio/qwen3-rerank)
- [gte-rerank-v2](../../raw/model-user-guide/get-started-with-models/model-studio-model-list/model-list-embedding-reranking/gte-rerank-v2.md) · [官网](https://help.aliyun.com/zh/model-studio/gte-rerank-v2)
- [text-embedding-v4](../../raw/model-user-guide/get-started-with-models/model-studio-model-list/model-list-embedding-reranking/text-embedding-v4.md) · [官网](https://help.aliyun.com/zh/model-studio/text-embedding-v4)
- [text-embedding-v3](../../raw/model-user-guide/get-started-with-models/model-studio-model-list/model-list-embedding-reranking/text-embedding-v3.md) · [官网](https://help.aliyun.com/zh/model-studio/text-embedding-v3)
- [text-embedding-v2](../../raw/model-user-guide/get-started-with-models/model-studio-model-list/model-list-embedding-reranking/text-embedding-v2.md) · [官网](https://help.aliyun.com/zh/model-studio/text-embedding-v2)
- [text-embedding-v1](../../raw/model-user-guide/get-started-with-models/model-studio-model-list/model-list-embedding-reranking/text-embedding-v1.md) · [官网](https://help.aliyun.com/zh/model-studio/text-embedding-v1)
- [text-embedding-async-v2](../../raw/_short/text-embedding-async-v2-e7d4a811ef90be52.md) · [官网](https://help.aliyun.com/zh/model-studio/text-embedding-async-v2)
- [text-embedding-async-v1](../../raw/_short/text-embedding-async-v1-5f6e5c95900fb585.md) · [官网](https://help.aliyun.com/zh/model-studio/text-embedding-async-v1)
- [multimodal-embedding-v1](../../raw/_short/multimodal-embedding-v1-9d42e080b56789b5.md) · [官网](https://help.aliyun.com/zh/model-studio/multimodal-embedding-v1)
- [tongyi-embedding-vision-flash](../../raw/_short/tongyi-embedding-vision-flash-5cf3486ac92ad1e2.md) · [官网](https://help.aliyun.com/zh/model-studio/tongyi-embedding-vision-flash)
- [tongyi-embedding-vision-plus](../../raw/_short/tongyi-embedding-vision-plus-77cd06813a410ad9.md) · [官网](https://help.aliyun.com/zh/model-studio/tongyi-embedding-vision-plus)


