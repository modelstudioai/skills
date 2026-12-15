# vector and sort

百炼平台提供向量（Embedding）与排序（Rerank）两类核心模型能力，旨在解决语义搜索、推荐系统及 RAG 应用中的检索精度问题。向量模型将文本、图像等多模态数据转换为高维数值向量，支持跨模态匹配；排序模型则对召回结果进行二次精准重排，显著提升最终答案的相关性。开发者可根据业务场景选择同步/异步接口及不同规格的模型版本。

## 支持的模型与功能

### 1. 通用文本向量 (Text Embedding)
适用于纯文本的语义向量化，支持中文、英语等 201 种主流语种。主要模型包括：
*   **qwen3.7-text-embedding**：最新旗舰模型，支持最高 2560 维向量，单行最大 128,000 Token，适合长文本处理。
*   **text-embedding-v4 / v3**：基于 Qwen3-Embedding 系列，v4 支持多种维度（默认 1024），v3 为上一代稳定版本。
*   **text-embedding-v2 / v1**：早期版本，仅支持固定 1536 维，Token 限制较低，建议新项目优先使用 v3/v4 或 qwen3.7 系列。

详细参数对比可参考 [通用文本向量](../../raw/model-api-reference/vector-and-sort/general-text-vector.md)。

### 2. 多模态向量 (Multimodal Embedding)
将文本、图像、视频映射至同一语义空间，支持以文搜图、以图搜视频等跨模态检索。
*   **qwen3-vl-embedding**：支持独立向量与融合向量模式，通过 `enable_fusion=true` 可将多模态输入融合为单一表征。
*   **tongyi-embedding-vision-plus/flash**：支持多图序列输入（最多 64 张），其中 `-2026-03-06` 版本同时支持独立与融合向量。
*   **multimodal-embedding-v1**：基础版本，固定 1024 维，不支持自定义维度。

更多输入格式限制见 [多模态向量](../../raw/model-api-reference/vector-and-sort/multimodal-vector.md)。

### 3. 排序模型 (Rerank)
用于对初步召回的文档列表进行精细化排序，提升 Top-K 结果的准确率。
*   **qwen3.7-text-rerank**：支持 201 种语言，单条最大 30,000 Token，推荐用于高精度 RAG 场景。
*   **qwen3-rerank**：支持 100+ 语言，平衡性能与成本。
*   **qwen3-vl-rerank**：支持文本、图片、视频的混合排序，适用于多模态搜索结果的重排。
*   **gte-rerank-v2**：旧版模型，**注意**：该模型将于 2026 年 05 月 30 日下线，请迁移至 qwen3 系列。

具体调用方式参见 [排序模型（Rerank）](../../raw/model-api-reference/vector-and-sort/rerank-model.md)。

## 关键参数说明

| 参数名 | 适用模型 | 说明 |
| :--- | :--- | :--- |
| `model` | 所有 | 必选。指定模型名称，如 `qwen3.7-text-embedding`。 |
| `input` | Embedding | 必选。待处理文本。支持字符串、字符串数组或文件 URL。不同模型对批量大小和单行长度有限制。 |
| `dimensions` | Text/Multimodal | 可选。指定输出向量维度。例如 `qwen3.7-text-embedding` 支持 2560, 1024 等；`multimodal-embedding-v1` 不支持此参数。 |
| `encoding_format` | Text Embedding | 可选。控制返回格式，支持 `float` 或 `base64`。**注意**：老网关仅返回 `float`，新网关短请求支持 `base64`。 |
| `query` / `documents` | Rerank | 必选。分别传入查询语句和候选文档列表。`qwen3-vl-rerank` 支持对象格式指定模态类型。 |
| `top_n` | Rerank | 可选。返回排序后的前 N 个文档。默认返回全部。 |
| `instruct` | Rerank | 可选。自定义排序任务指令，如“问答检索”或“语义相似度”，仅部分 qwen3 系列模型支持。 |
| `enable_fusion` | Multimodal | 可选。`qwen3-vl-embedding` 专用，设为 `true` 时生成融合向量。 |

## 使用方式

### OpenAI 兼容接口
对于熟悉 OpenAI SDK 的开发者，可直接使用兼容模式快速迁移。
*   **Endpoint**: `https://{WorkspaceId}.cn-beijing.maas.aliyuncs.com/compatible-mode/v1/embeddings`
*   **示例代码**:
    ```python
    from openai import OpenAI
    client = OpenAI(api_key="YOUR_API_KEY", base_url="...")
    completion = client.embeddings.create(
        model="qwen3.7-text-embedding",
        input="待向量化文本",
        dimensions=1024
    )
    ```

### DashScope HTTP/SDK 接口
提供更丰富的独有特性（如异步批处理、多模态融合）。
*   **同步调用**: 直接 POST 请求获取向量或排序结果。
*   **异步批处理**: 针对大规模文本向量化，需先创建任务获取 `task_id`，再轮询查询结果。HTTP 调用必须设置 Header `X-DashScope-Async: enable`。

> **注意**：异步批处理接口的任务 ID 有效期仅为 24 小时，且结果 URL 也会过期，请及时下载保存。详见 [批处理接口API详情](../../raw/model-api-reference/vector-and-sort/general-text-vector/text-embedding-batch-api.md)。

## 限制与注意事项

1.  **Token 限制差异**：
    *   `qwen3.7-text-embedding` 单行支持高达 128,000 Token，而 `text-embedding-v3/v4` 仅支持 8,192 Token。超长文本请选择 qwen3.7 系列或自行截断。
    *   Rerank 模型的 `query` 通常限制在 4,000 - 30,000 Token 之间，超出会报错而非截断。

2.  **网关兼容性**：
    *   在使用 `encoding_format="base64"` 时，若请求被路由到老网关，仍会返回 `float` 格式。建议在解析响应时做好兼容处理。

3.  **模型下线预警**：
    *   `gte-rerank` 系列模型即将停止服务，请务必检查现有代码并替换为 `qwen3-rerank` 或 `qwen3.7-text-rerank`。

4.  **免费额度**：
    *   大部分新模型（如 qwen3.7 系列）提供开通后 90 天内的免费额度（通常为 100 万 Token），具体以控制台显示为准。旧模型如 `text-embedding-v1/v2` 无免费额度。

## 来源文档

- [通用文本向量](../../raw/model-api-reference/vector-and-sort/general-text-vector.md) · [官网](https://help.aliyun.com/zh/model-studio/general-text-vector)
- [向量与排序](../../raw/model-api-reference/vector-and-sort.md) · [官网](https://help.aliyun.com/zh/model-studio/vector-and-sort)
- [同步接口API详情](../../raw/model-api-reference/vector-and-sort/general-text-vector/text-embedding-synchronous-api.md) · [官网](https://help.aliyun.com/zh/model-studio/text-embedding-synchronous-api)
- [批处理接口API详情](../../raw/model-api-reference/vector-and-sort/general-text-vector/text-embedding-batch-api.md) · [官网](https://help.aliyun.com/zh/model-studio/text-embedding-batch-api)
- [多模态向量](../../raw/model-api-reference/vector-and-sort/multimodal-vector.md) · [官网](https://help.aliyun.com/zh/model-studio/multimodal-vector)
- [Multimodal-Embedding API详情](../../raw/model-api-reference/vector-and-sort/multimodal-vector/multimodal-embedding-api-reference.md) · [官网](https://help.aliyun.com/zh/model-studio/multimodal-embedding-api-reference)
- [排序模型（Rerank）](../../raw/model-api-reference/vector-and-sort/rerank-model.md) · [官网](https://help.aliyun.com/zh/model-studio/rerank-model)
- [文本排序](../../raw/model-api-reference/vector-and-sort/rerank-model/text-rerank-api.md) · [官网](https://help.aliyun.com/zh/model-studio/text-rerank-api)


