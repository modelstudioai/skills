# get started with models model list embedding reranking

百炼平台提供丰富的向量（Embedding）与重排序（Rerank）模型，涵盖文本、多模态及视觉场景。开发者可根据对精度、成本、延迟及输入模态的需求，选择从轻量级 Flash 版本到高性能 Qwen3.7/VL 系列的模型，以优化检索增强生成（RAG）、语义搜索及跨模态匹配的效果。

## 支持的模型分类

根据功能定位和输入模态，主要模型可分为以下三类：

### 1. 文本向量模型 (Text Embedding)
适用于纯文本的语义向量化，支持长文本处理和多语言检索。
*   **旗舰/高精度**：`qwen3.7-text-embedding`（基于Qwen3.7，性能大幅提升，支持256~2560维自定义维度）、`text-embedding-v4`（基于Qwen3，性价比均衡）。
*   **轻量/高吞吐**：`qwen3.7-text-embedding-flash`（面向成本和吞吐敏感场景，支持Sparse Embedding，默认1024维）。
*   **历史版本**：`text-embedding-v3`、`v2`、`v1`（建议新项目优先使用 v4 或 qwen3.7 系列）。
*   **异步批处理**：`text-embedding-async-v1/v2`（适合离线大规模数据预处理，结果通过文件下载）。

### 2. 多模态向量模型 (Multimodal Embedding)
支持文本、图片、视频的混合输入，输出统一表征向量，适用于跨模态检索。
*   **通用多模态**：`qwen3-vl-embedding`（基于Qwen3-VL，支持单模态/混合模态输入）、`qwen2.5-vl-embedding`。
*   **视觉专用**：`tongyi-embedding-vision-plus`（全场景性能优异）、`tongyi-embedding-vision-flash`（轻量化高性价比版本）。
*   **早期版本**：`multimodal-embedding-v1`（最大输入长度限制较严，仅512 tokens）。

### 3. 重排序模型 (Rerank)
用于在初步检索后对候选文档进行二次精排，提升最终结果的准确率。
*   **文本重排**：`qwen3.7-text-rerank`（最新一代，Web检索效果显著提升）、`qwen3-rerank`、`gte-rerank-v2`。
*   **多模态重排**：`qwen3-vl-rerank`（支持文本、图片、视频的多模态关联排序）。

> **注意**：部分旧版模型（如 `text-embedding-v1/v2`）与新模型在向量空间上不兼容。若切换模型，需重新计算所有文档向量并重建索引。详见 [text-embedding-v4](../../raw/model-user-guide/get-started-with-models/model-studio-model-list/model-list-embedding-reranking/text-embedding-v4.md) 中的常见问题说明。

## 关键参数与上下文限制

不同模型的上下文窗口和输入限制差异较大，开发时需特别注意：

| 模型类别 | 代表模型 | 最大输入长度 (Tokens) | 备注 |
| :--- | :--- | :--- | :--- |
| **文本向量** | `qwen3.7-text-embedding` | 131,072 | 支持超长文本，无需截断即可获取完整语义 |
| **文本向量** | `qwen3.7-text-embedding-flash` | 131,072 | 同上，但价格更低 |
| **文本向量** | `text-embedding-v4` | — | 文档未明确具体数值，通常遵循底层LLM限制 |
| **多模态向量** | `qwen3-vl-embedding` | 32,000 | 包含图像/视频Token折算后的总长度 |
| **多模态向量** | `multimodal-embedding-v1` | 512 | **限制极严**，仅适合短文本或简单图像描述 |
| **文本重排** | `qwen3.7-text-rerank` | 32,768 | 输入为 Query + Docs 拼接后的总长度 |
| **文本重排** | `gte-rerank-v2` | 30,000 | 传统强基线模型 |

*   **向量维度**：`qwen3.7-text-embedding` 支持用户自定义维度（256~2560），`qwen3.7-text-embedding-flash` 支持离散维度（256/512/768/1024）。其他多数模型固定维度或范围较小。
*   **批量推理**：`qwen3.7-text-embedding` 在北京地域支持 Batch File 调用，价格减半（0.25元/百万tokens vs 0.5元/百万tokens）。

## 使用方式与计费策略

### 1. 同步调用 vs 异步批处理
*   **实时检索/RAG**：使用同步接口（如 `qwen3.7-text-embedding`），低延迟，按 Token 计费。
*   **离线数据入库**：使用异步接口（如 `text-embedding-async-v2`）或 Batch File 模式。虽然 RPM 限制较低（如 async 版本仅 60 RPM），但单价更优且适合海量数据。

### 2. 地域与部署范围
*   **华北2（北京）**：国内主节点，支持大多数模型，限流较高（如 `qwen3.7-text-embedding` RPM 达 24,000）。
*   **新加坡**：国际节点。注意部分模型在新加坡不支持批量推理（如 `qwen3.7-text-embedding`），且价格略高（约 5%~10% 溢价）。
*   **中国香港**：仅部分模型（如 `text-embedding-v4`）支持，需查阅具体模型文档确认可用性。

### 3. 价格参考（每百万 Tokens）
*   **文本向量**：
    *   `qwen3.7-text-embedding`: 0.5 元
    *   `qwen3.7-text-embedding-flash`: 0.125 元 (**极具性价比**)
    *   `text-embedding-v4`: 0.5 元
*   **多模态向量**：
    *   `qwen3-vl-embedding`: 文本 0.7 元 / 图片 1.8 元
    *   `tongyi-embedding-vision-flash`: 文本/图片均 0.15 元
*   **重排序**：
    *   `qwen3.7-text-rerank`: 0.5 元
    *   `gte-rerank-v2`: 0.8 元

详细定价请参见 [qwen3.7-text-embedding](../../raw/_short/qwen3-7-text-embedding-478295fca1ec4866.md) 和 [qwen3.7-text-embedding-flash](../../raw/_short/qwen3-7-text-embedding-flash-b9536e88f34b801c.md)。

## 限制与注意事项

1.  **限流 (Rate Limiting)**：
    *   高并发场景下需注意 TPM（每分钟 Tokens）限制。例如 `qwen3.7-text-embedding` 在北京地域 TPM 为 1,000,000，而 `qwen3-vl-embedding` 仅为 1,200,000 但 RPM 较低（2,400）。
    *   异步模型（`text-embedding-async-*`）RPM 极低（60），不适合实时业务。

2.  **向量兼容性**：
    *   不同版本的 Embedding 模型生成的向量空间不互通。**严禁**混用 `text-embedding-v3` 生成的库向量与 `qwen3.7-text-embedding` 生成的查询向量。
    *   若更换 Base URL 至专属域名，只要模型版本、维度、预处理参数一致，可复用已有向量；否则必须重建索引。

3.  **多模态输入格式**：
    *   `qwen3-vl-embedding` 和 `qwen3-vl-rerank` 支持视频输入，但视频会被转换为帧序列，消耗大量 Tokens。建议在 API 调用前对视频进行抽帧或压缩处理，以控制成本。

4.  **模型选型建议**：
    *   **追求极致效果**：选 `qwen3.7-text-embedding` + `qwen3.7-text-rerank`。
    *   **追求低成本/高吞吐**：选 `qwen3.7-text-embedding-flash`。
    *   **图搜/视频检索**：选 `qwen3-vl-embedding` 或 `tongyi-embedding-vision-flash`。

## 来源文档

- [向量与重排序](../../raw/model-user-guide/get-started-with-models/model-studio-model-list/model-list-embedding-reranking.md) · [官网](https://help.aliyun.com/zh/model-studio/model-list-embedding-reranking)
- [qwen3.7-text-embedding](../../raw/_short/qwen3-7-text-embedding-478295fca1ec4866.md) · [官网](https://help.aliyun.com/zh/model-studio/qwen3-7-text-embedding)
- [qwen3-vl-embedding](../../raw/_short/qwen3-vl-embedding-bf9582512d238ab7.md) · [官网](https://help.aliyun.com/zh/model-studio/qwen3-vl-embedding)
- [qwen3.7-text-embedding-flash](../../raw/_short/qwen3-7-text-embedding-flash-b9536e88f34b801c.md) · [官网](https://help.aliyun.com/zh/model-studio/qwen3-7-text-embedding-flash)
- [qwen3-vl-rerank](../../raw/model-user-guide/get-started-with-models/model-studio-model-list/model-list-embedding-reranking/qwen3-vl-rerank.md) · [官网](https://help.aliyun.com/zh/model-studio/qwen3-vl-rerank)
- [qwen3.7-text-rerank](../../raw/_short/qwen3-7-text-rerank-932a730d5c14c17d.md) · [官网](https://help.aliyun.com/zh/model-studio/qwen3-7-text-rerank)
- [qwen2.5-vl-embedding](../../raw/_short/qwen2-5-vl-embedding-ab6a432c7e5a7979.md) · [官网](https://help.aliyun.com/zh/model-studio/qwen2-5-vl-embedding)
- [qwen3-rerank](../../raw/model-user-guide/get-started-with-models/model-studio-model-list/model-list-embedding-reranking/qwen3-rerank.md) · [官网](https://help.aliyun.com/zh/model-studio/qwen3-rerank)
- [gte-rerank-v2](../../raw/model-user-guide/get-started-with-models/model-studio-model-list/model-list-embedding-reranking/gte-rerank-v2.md) · [官网](https://help.aliyun.com/zh/model-studio/gte-rerank-v2)
- [text-embedding-v4](../../raw/model-user-guide/get-started-with-models/model-studio-model-list/model-list-embedding-reranking/text-embedding-v4.md) · [官网](https://help.aliyun.com/zh/model-studio/text-embedding-v4)
- [text-embedding-v3](../../raw/model-user-guide/get-started-with-models/model-studio-model-list/model-list-embedding-reranking/text-embedding-v3.md) · [官网](https://help.aliyun.com/zh/model-studio/text-embedding-v3)
- [text-embedding-v2](../../raw/model-user-guide/get-started-with-models/model-studio-model-list/model-list-embedding-reranking/text-embedding-v2.md) · [官网](https://help.aliyun.com/zh/model-studio/text-embedding-v2)
- [text-embedding-v1](../../raw/model-user-guide/get-started-with-models/model-studio-model-list/model-list-embedding-reranking/text-embedding-v1.md) · [官网](https://help.aliyun.com/zh/model-studio/text-embedding-v1)
- [multimodal-embedding-v1](../../raw/_short/multimodal-embedding-v1-9d42e080b56789b5.md) · [官网](https://help.aliyun.com/zh/model-studio/multimodal-embedding-v1)
- [text-embedding-async-v1](../../raw/_short/text-embedding-async-v1-5f6e5c95900fb585.md) · [官网](https://help.aliyun.com/zh/model-studio/text-embedding-async-v1)
- [tongyi-embedding-vision-flash](../../raw/_short/tongyi-embedding-vision-flash-5cf3486ac92ad1e2.md) · [官网](https://help.aliyun.com/zh/model-studio/tongyi-embedding-vision-flash)
- [tongyi-embedding-vision-plus](../../raw/_short/tongyi-embedding-vision-plus-77cd06813a410ad9.md) · [官网](https://help.aliyun.com/zh/model-studio/tongyi-embedding-vision-plus)
- [text-embedding-async-v2](../../raw/_short/text-embedding-async-v2-e7d4a811ef90be52.md) · [官网](https://help.aliyun.com/zh/model-studio/text-embedding-async-v2)


