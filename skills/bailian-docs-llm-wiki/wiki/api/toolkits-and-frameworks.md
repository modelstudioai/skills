# toolkits and frameworks

百炼平台提供与 OpenAI 兼容的系列接口（Chat、Responses、Vision、File、Batch、Embedding、Conversations），并支持通过 LangChain 等主流框架集成。开发者只需替换 `api_key`、`base_url` 和 `model` 三个参数，即可将现有 OpenAI 代码迁移至百炼服务。本页汇总各接口的适用模型、关键配置与限制，便于快速选型和接入。

## 接口总览

| 接口 | 用途 | 参考文档 |
| --- | --- | --- |
| Chat Completions | 文本对话、工具调用、流式输出 | [OpenAI Chat接口兼容](../../raw/model-api-reference/toolkits-and-frameworks/compatibility-of-openai-with-dashscope.md) |
| Responses | Agent 原生能力：内置工具、简化上下文管理 | [OpenAI Responses接口兼容](../../raw/model-api-reference/toolkits-and-frameworks/compatibility-with-openai-responses-api.md) |
| Vision | 图像/视频理解（Qwen-VL、Qwen-OCR） | [OpenAI Vision接口兼容](../../raw/model-api-reference/toolkits-and-frameworks/qwen-vl-compatible-with-openai.md) |
| File | 文件上传/查询/删除，供文档问答、Batch、调优使用 | [OpenAI文件接口兼容](../../raw/model-api-reference/toolkits-and-frameworks/openai-file-interface.md) |
| Batch（文件输入） | JSONL 文件批量异步推理，费用为实时调用 50% | [OpenAI兼容-Batch（文件输入）](../../raw/model-api-reference/toolkits-and-frameworks/batch-interfaces-compatible-with-openai.md) |
| Batch Chat | 单请求同步批量推理，独立端点，限时 5 折 | [OpenAI兼容-Batch Chat](../../raw/model-api-reference/toolkits-and-frameworks/openai-compatible-batch-chat.md) |
| Embedding | 文本向量化 | [OpenAI Embedding接口兼容](../../raw/model-api-reference/toolkits-and-frameworks/embedding-interfaces-compatible-with-openai.md) |
| Conversations | 服务端会话管理，配合 Responses API 自动注入历史 | [OpenAI Conversations接口兼容](../../raw/model-api-reference/toolkits-and-frameworks/openai-compatible-conversations.md) |
| LangChain | Python / JavaScript / Java 框架集成 | [在LangChain中使用阿里云百炼](../../raw/model-api-reference/toolkits-and-frameworks/use-bailian-in-langchain.md) |

## 服务地址与鉴权

### BASE_URL

推荐使用业务空间专属域名（性能与稳定性更优），`{WorkspaceId}` 为业务空间 ID，可在控制台**业务空间详情**页查看：

```http
北京：       https://{WorkspaceId}.cn-beijing.maas.aliyuncs.com/compatible-mode/v1
新加坡：     https://{WorkspaceId}.ap-southeast-1.maas.aliyuncs.com/compatible-mode/v1
弗吉尼亚：   https://{WorkspaceId}.us-east-1.maas.aliyuncs.com/compatible-mode/v1
东京：       https://{WorkspaceId}.ap-northeast-1.maas.aliyuncs.com/compatible-mode/v1
法兰克福：   https://{WorkspaceId}.eu-central-1.maas.aliyuncs.com/compatible-mode/v1   # Responses API
中国香港：   https://{WorkspaceId}.cn-hongkong.maas.aliyuncs.com/compatible-mode/v1    # Responses API
```

HTTP 调用时在 `base_url` 后追加资源路径，如 `/chat/completions`、`/responses`、`/embeddings`、`/files`、`/conversations`。旧域名 `https://dashscope.aliyuncs.com`（北京）和 `https://dashscope-intl.aliyuncs.com`（新加坡）仍可使用。

> **注意**：各文档中的示例代码尚未统一——[OpenAI文件接口兼容](../../raw/model-api-reference/toolkits-and-frameworks/openai-file-interface.md)、[OpenAI兼容-Batch（文件输入）](../../raw/model-api-reference/toolkits-and-frameworks/batch-interfaces-compatible-with-openai.md) 和 [在LangChain中使用阿里云百炼](../../raw/model-api-reference/toolkits-and-frameworks/use-bailian-in-langchain.md) 的示例仍使用旧域名 `dashscope.aliyuncs.com`，而 Chat/Responses/Vision/Embedding 文档已切换为专属域名。两者均可用，新接入建议直接使用专属域名。

### API Key 与地域绑定

- API Key 按地域创建、按地域绑定。**跨地域调用会被鉴权拒绝**：例如用北京 Key 调用弗吉尼亚 endpoint，返回 HTTP 401、错误码 `invalid_api_key`（表示地域不匹配，而非 Key 失效）。
- 遇到 404 / 401 / 403 / 连接失败时，优先检查 `base_url` 与 API Key 的地域是否一致。
- 推荐将 Key 配置到环境变量 `DASHSCOPE_API_KEY`，避免硬编码泄露。

## 支持的模型

- **Chat**：Qwen 大语言模型（商业版/开源版）、Qwen-VL、Qwen-Coder、Qwen-Omni，以及 DeepSeek、Kimi、GLM、MiniMax 等三方模型。三方直供模型仅在华北2（北京）可用，且需先在控制台开通对应服务。
- **Responses**：qwen4-max、qwen3.8/3.7/3.6/3.5 系列、deepseek-v4 系列、glm-5.x、kimi-k3 等（完整列表见原文）。非列表内的百炼直供文本模型仅支持基础兼容能力，Agent 能力（内置工具等）受限。
- **Vision**：Qwen-VL、Qwen-OCR，各地域可用模型有差异，以控制台模型市场为准。
- **Embedding**：qwen3.7-text-embedding（默认 1024 维，可选 256–2560）、qwen3.7-text-embedding-flash、text-embedding-v1~v4。多模态 Embedding 模型（qwen3-vl-embedding 等）**不支持** [OpenAI 兼容接口](../concepts/openai-compatible-api.md)，需走 DashScope 接口。
- **Batch**：北京地域覆盖千问 Max/Plus/Flash/Long、多模态与向量模型；新加坡地域仅部分模型（qwen3.8-max、qwen-max、qwen3.7-plus、qwen-plus 等）。

## 关键参数与使用方式

### Chat / Vision

标准 OpenAI SDK 用法，最小改动示例：

```python
from openai import OpenAI
import os

client = OpenAI(
    api_key=os.getenv("DASHSCOPE_API_KEY"),
    base_url="https://{WorkspaceId}.cn-beijing.maas.aliyuncs.com/compatible-mode/v1",
)
completion = client.chat.completions.create(
    model="qwen4-max",
    messages=[{"role": "user", "content": "你是谁？"}],
    stream=True,
    stream_options={"include_usage": True},  # 流式最后一帧返回 token 用量
)
```

Vision 调用将 `content` 改为结构化数组，混合 `text` 与 `image_url`（支持 URL 或 Base64）即可，模型换为 `qwen3-vl-plus` 等。

### Responses

作为 Chat Completions 的演进版本，适合 Agent 场景：

- `input` 可直接传字符串，也兼容消息数组；
- 内置联网搜索、网页抓取、代码解释器、文搜图/图搜图等工具；
- 传 `previous_response_id` 即可延续上下文，无需手动拼消息历史；
- 配合 Conversations API（`client.conversations.create/retrieve/update`）可实现跨设备、跨会话的上下文持久化。会话初始 `items` 最多 20 条，`metadata` 最多 16 对键值（key ≤64 字符，value ≤512 字符），更新 metadata 会**完全覆盖**原值。

> **注意**：Responses 与 Conversations 的旧版路径 `/api/v2/apps/protocols/compatible-mode/v1/...` 已停止维护（Responses）或即将停止维护（Conversations），请迁移至 `/compatible-mode/v1/responses` 和 `/compatible-mode/v1/conversations`。

### File

`purpose` 决定文件用途与限制：

| purpose | 用途 | 格式 | 单文件上限 |
| --- | --- | --- | --- |
| `file-extract` | Qwen-Long / Qwen-Doc-Turbo 文档问答 | TXT、DOCX、PDF、XLSX、EPUB、MOBI、MD、CSV、JSON、图片 | 150 MB |
| `batch` | Batch 任务输入 | JSONL | 500 MB |
| `fine-tune` | 模型调优数据集 | JSONL | 300 MB |

存储配额：最多 **10000 个文件、总量 100 GB**，无有效期限制；达到上限后需删除旧文件才能继续上传。文件 ID 可复用，无需重复上传。

### Batch（文件输入）

流程：上传 JSONL → `client.batches.create(input_file_id=..., endpoint=..., completion_window="24h")` → 轮询 `batches.retrieve` → 下载 `output_file_id` / `error_file_id` 结果。

- JSONL 每行的 `url` 必须与创建任务时的 `endpoint` 一致：普通模型 `/v1/chat/completions`，向量模型 `/v1/embeddings`，测试模型 `/v1/chat/ds-test`。
- 提供 `batch-test-model` 用于全链路验证：跳过推理直接返回固定成功响应，不计费；限制文件 ≤1 MB、≤100 行，最大并行任务 2 个。
- Batch 场景下 qwen4 / qwen3.8 / 3.7 / 3.6 / 3.5 系列单次请求上下文最大 **256K** token；omni 模型不支持语音输出。

### Batch Chat

保持同步调用方式，仅换端点即可获得批量折扣：

```python
client = OpenAI(
    api_key=os.getenv("DASHSCOPE_API_KEY"),
    base_url="https://batch.dashscope.aliyuncs.com/compatible-mode/v1",
).with_options(timeout=1800.0)  # 超时 60–3600 秒，默认 3600 秒
```

请求排队后一次性返回完整结果，超时则断开并返回错误。仅支持单请求；多请求批量请用文件输入的 Batch API。

### Embedding

```python
completion = client.embeddings.create(
    model="text-embedding-v4",
    input="待向量化文本",
    dimensions=1024,          # 仅 v3/v4 及 qwen3.7 系列支持指定维度
    encoding_format="float",
)
```

各模型的最大行数（10–25 行）与单行 token 上限（2048–128000）不同，详见 [OpenAI Embedding接口兼容](../../raw/model-api-reference/toolkits-and-frameworks/embedding-interfaces-compatible-with-openai.md)。

### LangChain

三种接入路径，按需选择：

- **`langchain_openai.ChatOpenAI`**（Python/JS）：走 [OpenAI 兼容接口](../concepts/openai-compatible-api.md)，仅支持兼容模式覆盖的模型；
- **`langchain_community.ChatTongyi` / `ChatAlibabaTongyi`**（Python/JS）：走 DashScope 原生接口，支持全部文本生成模型及部署后的模型；
- **LangChain4j**（Java）：`langchain4j-open-ai` 依赖，Plain Java 或 Spring Boot 均可。

## 限制与注意事项

- **思考模式**：qwen4、qwen3.8、qwen3.7、qwen3.6、qwen3.5 系列默认开启思考模式，会产生额外思考 token 成本。建议显式设置 `enable_thinking`（true/false）。在 Batch 的 JSONL 请求体中，`enable_thinking` 是 `body` 顶层参数，须与 `model` 同级，**不能放在 `extra_body` 中**。
- **稀疏向量**：[OpenAI 兼容接口](../concepts/openai-compatible-api.md)不支持稀疏向量输出。对 `text-embedding-v4` 传入 `output_type=sparse` 会返回 HTTP 200 但 embedding 为空（静默失败），如需稀疏向量请调用 DashScope 接口。
- **Java 版本**：LangChain4j 1.0.0-beta3 要求 Java 17+，Java 11 编译会报 `Unsupported class file major version 61`。
- **地域差异**：三方直供模型仅限北京地域；Vision、Batch 各地域支持的模型列表不同，接入前以控制台为准。
- **折扣时效**：Batch Chat 的 5 折为官网限时优惠，Batch File 的 50% 计费为常态定价，成本核算时注意区分。

## 来源文档

- [工具包/框架](../../raw/model-api-reference/toolkits-and-frameworks.md) · [官网](https://help.aliyun.com/zh/model-studio/toolkits-and-frameworks)
- [OpenAI Chat接口兼容](../../raw/model-api-reference/toolkits-and-frameworks/compatibility-of-openai-with-dashscope.md) · [官网](https://help.aliyun.com/zh/model-studio/compatibility-of-openai-with-dashscope)
- [OpenAI Responses接口兼容](../../raw/model-api-reference/toolkits-and-frameworks/compatibility-with-openai-responses-api.md) · [官网](https://help.aliyun.com/zh/model-studio/compatibility-with-openai-responses-api)
- [OpenAI Vision接口兼容](../../raw/model-api-reference/toolkits-and-frameworks/qwen-vl-compatible-with-openai.md) · [官网](https://help.aliyun.com/zh/model-studio/qwen-vl-compatible-with-openai)
- [OpenAI文件接口兼容](../../raw/model-api-reference/toolkits-and-frameworks/openai-file-interface.md) · [官网](https://help.aliyun.com/zh/model-studio/openai-file-interface)
- [OpenAI兼容-Batch（文件输入）](../../raw/model-api-reference/toolkits-and-frameworks/batch-interfaces-compatible-with-openai.md) · [官网](https://help.aliyun.com/zh/model-studio/batch-interfaces-compatible-with-openai)
- [OpenAI兼容-Batch Chat](../../raw/model-api-reference/toolkits-and-frameworks/openai-compatible-batch-chat.md) · [官网](https://help.aliyun.com/zh/model-studio/openai-compatible-batch-chat)
- [OpenAI Embedding接口兼容](../../raw/model-api-reference/toolkits-and-frameworks/embedding-interfaces-compatible-with-openai.md) · [官网](https://help.aliyun.com/zh/model-studio/embedding-interfaces-compatible-with-openai)
- [在LangChain中使用阿里云百炼](../../raw/model-api-reference/toolkits-and-frameworks/use-bailian-in-langchain.md) · [官网](https://help.aliyun.com/zh/model-studio/use-bailian-in-langchain)
- [OpenAI Conversations接口兼容](../../raw/model-api-reference/toolkits-and-frameworks/openai-compatible-conversations.md) · [官网](https://help.aliyun.com/zh/model-studio/openai-compatible-conversations)


