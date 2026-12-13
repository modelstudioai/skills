# model experience embedding rerank model

百炼平台的向量（Embedding）与重排序（Rerank）模型用于语义搜索、RAG 检索、跨模态匹配等场景：Embedding 将文本/图片/视频转换为数值向量用于召回，Rerank 对召回的候选文档重新打分以提升排序精度。典型 RAG 流程为：Embedding 检索 50–100 个候选 → Rerank 筛选 Top 5–10 → 传入大语言模型。本页汇总模型选型、关键参数、调用方式与限制，选型总览见 [向量与重排序](../../raw/model-user-guide/model-experience/embedding-rerank-model.md)。

## 支持的模型与功能

### 文本 Embedding

| 模型 ID | 向量维度 | 最大 Token | 说明 |
| --- | --- | --- | --- |
| `qwen3.7-text-embedding` | 256~2560（默认 1024） | 131,072 | 长文本搜索、RAG、聚类 |
| `qwen3.7-text-embedding-flash` | 256~1024（默认 1024） | 131,072 | 注重成本与吞吐 |
| `text-embedding-v4` | 64~2048（默认 1024） | 8,192 | 通用文本搜索、RAG、聚类 |
| `text-embedding-v3` | 512~1024（默认 1024） | 8,192 | 已有 v3 索引迁移（维度兼容） |

维度选择建议（参见 [向量与重排序](../../raw/model-user-guide/model-experience/embedding-rerank-model.md)）：

- 大规模检索、存储受限：256 或 512 维
- 通用场景：1024 维（默认，效果与成本平衡）
- 高精度检索：1536 或 2048 维

> **注意**：选型文档推荐纯文本场景使用 `text-embedding-v4`，而 [向量化（Embedding）](../../raw/model-user-guide/model-experience/embedding-rerank-model/embedding.md) 的示例代码统一使用 `qwen3.7-text-embedding`。两者上下文长度差异较大（8,192 vs 131,072），长文本入库请优先选择 qwen3.7 系列，并注意 `text-embedding-v4` 的维度下限为 64，与"256/512"的建议档位并非同一约束。

### 多模态 Embedding

分为两类输出形态：

- **融合向量**：文本与图片/视频融合为单个向量，适合图文混合检索。
- **独立向量**：每种模态分别生成向量，适合文搜图、图搜图、文搜视频。

| 模型 ID | 维度 | 最大 Token | 融合向量 | 独立向量 |
| --- | --- | --- | --- | --- |
| `qwen3-vl-embedding` | 256~2560（默认 2560） | 32,000 | 支持（`enable_fusion=true`） | 支持 |
| `qwen2.5-vl-embedding` | 512~2048（默认 1024） | 32,000 | 支持 | 不支持 |
| `tongyi-embedding-vision-plus-2026-03-06` | 64~1152（默认 1152） | 1,024 | 支持（同一 content 对象） | 支持 |
| `tongyi-embedding-vision-flash-2026-03-06` | 64~768（默认 768） | 1,024 | 支持 | 支持 |
| `tongyi-embedding-vision-plus` | 64~1152（默认 1152） | 1,024 | 不支持 | 支持 |
| `tongyi-embedding-vision-flash` | 64~768（默认 768） | 1,024 | 不支持 | 支持 |

> **注意**：不带日期后缀的 `tongyi-embedding-vision-plus/flash` 仅支持独立向量；需要融合向量时必须使用 `-2026-03-06` 快照版本或 `qwen3-vl-embedding`。两类模型的融合写法不同：qwen3-vl 系列用 `enable_fusion` 参数，tongyi 快照版通过将 `text`/`image`/`video` 放入**同一个 content 对象**实现（返回 `type="fused"`），不接受 `enable_fusion`。

纯文本数据不要使用多模态 Embedding：文本专用模型速度更快、成本更低、维度档位更多。

### 重排序（Rerank）

| 模型 | 最大文档数 | 单条最大 Token | 单次请求最大 Token | 语言 |
| --- | --- | --- | --- | --- |
| `qwen3.7-text-rerank` | 500 | 30,000 | 120,000（建议） | 201 种语种与方言 |
| `qwen3-rerank` | 500 | 4,000 | 120,000 | 100+ |
| `qwen3-vl-rerank` | 文本 100 / 图片 40 / 视频 4 | 8,000 | 120,000 | 33 种 |
| `gte-rerank-v2` | 500 | 4,000 | 30,000 | 50+ |

> **注意**：[重排序](../../raw/model-user-guide/model-experience/embedding-rerank-model/rerank.md) 明确 gte-rerank 模型将于 **2026 年 05 月 30 日下线**，推荐迁移到 `qwen3-rerank`；但选型文档仍将 `gte-rerank-v2` 列为闭源 Rerank 的对位推荐。新项目请直接选用 `qwen3-rerank` 或 `qwen3.7-text-rerank`。

## 关键参数

| 参数 | 适用接口 | 说明 |
| --- | --- | --- |
| `model` | 全部 | 模型 ID |
| `input` | Embedding | 文本为字符串或字符串数组；多模态为 `[{"text":...},{"image":...},{"video":...}]` |
| `dimension` | Embedding | 输出向量维度，取值范围随模型不同，见上表 |
| `enable_fusion` | 多模态 Embedding | bool，仅 `qwen3-vl-embedding` 使用，`true` 返回融合向量 |
| `query` / `documents` | Rerank | 查询与候选文档；多模态时为对象形式 |
| `top_n` | Rerank | 仅返回前 N 条；未设置返回全部排序结果；超过文档总数则返回全部 |
| `return_documents` | Rerank | 是否在结果中回传文档原文 |
| `instruct` | Rerank | 英文指令，切换排序策略 |
| `fps` | 多模态 Rerank | 视频抽帧帧率（示例中为 `1.0`） |

`instruct` 常用策略（详见 [重排序](../../raw/model-user-guide/model-experience/embedding-rerank-model/rerank.md)）：

- 问答检索（默认）：`Given a web search query, retrieve relevant passages that answer the query.` —— 侧重"能回答问题"。
- 语义相似度：`Retrieve semantically similar text.` —— 侧重语义等价，适合 FAQ 匹配（如"如何修改密码？" ↔ "忘记密码怎么办？"）。

## 使用方式

前置条件：获取 API Key 并配置到环境变量 `DASHSCOPE_API_KEY`；使用 SDK 时先安装 OpenAI SDK 或 DashScope SDK。各地域 API Key 与 Endpoint 不同，`{WorkspaceId}` 需替换为真实业务空间 ID。

### 接口与路径

| 能力 | OpenAI 兼容 | DashScope |
| --- | --- | --- |
| 文本 Embedding | `POST /compatible-mode/v1/embeddings` | `POST /api/v1/services/embeddings/text-embedding/text-embedding` |
| 多模态 Embedding | 不支持 | DashScope SDK `client.multimodal.embeddings.create` |
| 文本 Rerank | `POST /compatible-api/v1/reranks` | `POST /api/v1/services/rerank/text-rerank/text-rerank` |
| 多模态 Rerank | 不支持 | 同上 DashScope 路径 |

> **注意**：Embedding 的 OpenAI 兼容前缀是 `compatible-mode/v1`，而 Rerank 是 `compatible-api/v1`，两者不一致，混用会 404。此外 Rerank 的 OpenAI 兼容调用需使用 `client.post("/reranks", body=..., cast_to=object)`，SDK 并无原生 `rerank` 方法。

### 文本 Embedding（OpenAI 兼容）

```python
import os
from openai import OpenAI

client = OpenAI(
    api_key=os.getenv("DASHSCOPE_API_KEY"),
    base_url="https://{WorkspaceId}.cn-beijing.maas.aliyuncs.com/compatible-mode/v1",
)
resp = client.embeddings.create(
    model="qwen3.7-text-embedding",
    input="衣服的质量杠杠的",
    # dimension=1024,
)
print(resp.model_dump_json())
```

DashScope 原生 HTTP 请求体结构为 `{"model": ..., "input": {"texts": [...]}}`，与 OpenAI 兼容的扁平 `input` 字段不同。

### 多模态融合向量（DashScope Python）

```python
import dashscope, os

client = dashscope.Client(
    api_key=os.getenv("DASHSCOPE_API_KEY"),
    workspace="{WorkspaceId}",
    region="cn-beijing",
)

# qwen3-vl-embedding：多个 content 对象 + enable_fusion
resp = client.multimodal.embeddings.create(
    model="qwen3-vl-embedding",
    input=[{"text": "白色运动鞋"}, {"image": "https://.../256_1.png"}],
    enable_fusion=True,
    dimension=1024,   # 可选：2560/2048/1536/1024/768/512/256
)

# tongyi 快照版：同一 content 对象即融合，无需 enable_fusion
resp2 = client.multimodal.embeddings.create(
    model="tongyi-embedding-vision-plus-2026-03-06",
    input=[{"text": "白色运动鞋，轻量透气", "image": "https://.../256_1.png"}],
    dimension=1152,   # 可选：1152/1024/512/256/128/64
)
```

独立向量调用同一方法但不传 `enable_fusion`，输入为单模态对象（如 `[{"image": url}]` 或 `[{"video": url}]`）。

### 文本 Rerank（DashScope）

```python
resp = client.rerank.create(
    model="qwen3-rerank",
    query="什么是重排序模型",
    documents=["重排序模型按相关性对候选文本排序", "量子计算是计算科学的前沿领域"],
    top_n=2,
    return_documents=True,
    # instruct="Retrieve semantically similar text.",
)
```

DashScope HTTP 请求体为 `{"model":..., "input": {"query":..., "documents":[...]}, "parameters": {"top_n":2, "return_documents":true}}`。

### 多模态 Rerank

`query` 可为文本或图片，`documents` 可混合文本、图片、视频：

```python
resp = client.rerank.create(
    model="qwen3-vl-rerank",
    query={"text": "什么是文本排序模型"},
    documents=[
        {"text": "文本排序模型广泛用于搜索引擎和推荐系统中"},
        {"image": "https://.../pic.jpg"},
        {"video": "https://.../new+video.mp4"},
    ],
    top_n=2,
    return_documents=True,
)
```

## 限制和注意事项

**调用方式限制**

- 多模态独立向量：仅支持 DashScope SDK / API，不支持 [OpenAI 兼容接口](../concepts/openai-compatible-interface.md)，也不支持控制台直接体验。
- 多模态融合向量：仅支持 **Python** DashScope SDK 或 HTTP API，不支持 [OpenAI 兼容接口](../concepts/openai-compatible-interface.md)与 Java DashScope SDK；Java 侧需自行发 HTTP 请求（[向量化（Embedding）](../../raw/model-user-guide/model-experience/embedding-rerank-model/embedding.md) 提供了 Java HTTP 示例）。
- 多模态 Rerank：仅支持 DashScope SDK / API，不支持 [OpenAI 兼容接口](../concepts/openai-compatible-interface.md)。

**长度与配额**

- Rerank 单条 query 或 document 超过模型单条 Token 上限时，API 直接返回 **HTTP 400**，不会自动截断，需在应用侧自行切分。
- Rerank 单次请求 Token 估算公式：`查询 Token 数 × 文档数量 + 所有文档 Token 总数`，不得超过单次请求上限（qwen3 系列 120,000，gte-rerank-v2 30,000）。
- `qwen3-vl-rerank` 的文档数上限按模态区分（文本 100 / 图片 40 / 视频 4），混合模态场景需按实际类型核算，不能一律按 500 条设计。
- 多模态 Embedding 中 tongyi-embedding-vision 系列最大 Token 仅 1,024，长文本请改用文本 Embedding 或 qwen3-vl 系列（32,000）。

**工程实践**

- 索引与查询必须使用**同一模型 + 同一维度**；跨模型（如 v3 → v4）需重建索引，仅在维度兼容的迁移场景下可复用 `text-embedding-v3`。
- Rerank 在初始召回 20–100+ 条、相关度参差不齐时收益最大；若召回已是精确关键词匹配，收益有限。
- `instruct` 请使用英文书写；未设置时默认问答检索策略，FAQ/相似问匹配场景建议显式切换为语义相似度指令。
- 调用失败参见错误码文档，吞吐规划参见限流文档；北京与新加坡地域的 API Key、base_url、`region` 均需分别配置。

## 来源文档

- [向量与重排序](../../raw/model-user-guide/model-experience/embedding-rerank-model.md) · [官网](https://help.aliyun.com/zh/model-studio/embedding-rerank-model)
- [向量化（Embedding）](../../raw/model-user-guide/model-experience/embedding-rerank-model/embedding.md) · [官网](https://help.aliyun.com/zh/model-studio/embedding)
- [重排序](../../raw/model-user-guide/model-experience/embedding-rerank-model/rerank.md) · [官网](https://help.aliyun.com/zh/model-studio/rerank)


