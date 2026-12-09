# toolkits and frameworks

阿里云百炼提供与 OpenAI 兼容的系列接口（Chat、Responses、Vision、File、Batch、Embedding、Conversations），并支持通过 LangChain / LangChain4j 等主流框架接入。开发者只需替换 `api_key`、`base_url` 和 `model` 三个参数，即可将现有 OpenAI 代码迁移到百炼服务。本页汇总各接口的适用范围、关键参数与常见限制，便于快速选型和排错。

## 接口总览

| 接口 | 用途 | 主要入口 |
| --- | --- | --- |
| Chat Completions | 文本对话、工具调用、流式输出 | `/compatible-mode/v1/chat/completions` |
| Responses | Agent 原生能力、内置工具、上下文托管 | `/compatible-mode/v1/responses` |
| Vision | 图像/视频理解（Qwen-VL、Qwen-OCR） | 同 Chat，`content` 传 `image_url` |
| Files | 文档问答、批量输入、调优数据集上传 | `/compatible-mode/v1/files` |
| Batch（文件输入） | 异步大批量推理，费用为实时调用 50% | `/compatible-mode/v1/batches` |
| Batch Chat | 单请求同步批量推理，限时 5 折 | `https://batch.dashscope.aliyuncs.com/compatible-mode/v1` |
| Embedding | 文本向量化 | `/compatible-mode/v1/embeddings` |
| Conversations | 服务端会话存储，配合 Responses 使用 | `/compatible-mode/v1/conversations` |
| LangChain | Python / JS / Java 框架集成 | `langchain_openai`、`langchain-community`、LangChain4j |

完整目录见 [工具包/框架](../../raw/model-api-reference/toolkits-and-frameworks.md)。

## 支持的模型与功能

### Chat Completions

据 [OpenAI Chat接口兼容](../../raw/model-api-reference/toolkits-and-frameworks/compatibility-of-openai-with-dashscope.md)，支持 Qwen 大语言模型（商业版、开源版）、Qwen-VL、Qwen-Coder、Qwen-Omni，以及 DeepSeek、Kimi、GLM、MiniMax 等三方模型。

> **注意**：三方直供模型（硅基流动、月之暗面、快手万擎、稀宇科技等）**仅在中国站华北2（北京）地域可用**，且需先在百炼控制台开通对应服务并完成授权，否则调用会失败。

### Responses

[OpenAI Responses接口兼容](../../raw/model-api-reference/toolkits-and-frameworks/compatibility-with-openai-responses-api.md) 是 Chat Completions 的演进版本，差异点：

- **内置工具**：联网搜索、网页抓取、代码解释器、文搜图、图搜图；
- **灵活输入**：`input` 可直接传字符串，也兼容 messages 数组；
- **上下文托管**：传 `previous_response_id` 即可续接上一轮，无需自行拼接历史。

支持 `qwen4-max`、`qwen3.8-*`、`qwen3.7-*`、`qwen3.6-*`、`qwen3.5-*` 系列，以及 `deepseek-v4-pro`、`deepseek-v4.1-flash`、`glm-5.3`、`glm-5.2`、`kimi-k3` 等。非列表内的百炼直供文本模型仅有基础兼容能力，Agent 能力受限。

### Vision / Embedding

- Vision：Qwen-VL、Qwen-OCR，各地域可用模型不同，以控制台模型市场为准。示例见 [OpenAI Vision接口兼容](../../raw/model-api-reference/toolkits-and-frameworks/qwen-vl-compatible-with-openai.md)。
- Embedding：`qwen3.7-text-embedding`（默认 1024 维，可选 256–2560，单行最大 128K token，最多 20 行）、`qwen3.7-text-embedding-flash`、`text-embedding-v4/v3`（单行 8192 token，最多 10 行）、`text-embedding-v2/v1`（1536 维，2048 token，最多 25 行）。详见 [OpenAI Embedding接口兼容](../../raw/model-api-reference/toolkits-and-frameworks/embedding-interfaces-compatible-with-openai.md)。

> **注意**：多模态 Embedding 模型（`qwen3-vl-embedding`、`tongyi-embedding-vision` 系列）**不支持** [OpenAI 兼容接口](../concepts/openai-compatible-interface.md)，需走 DashScope 原生接口。另外，[OpenAI 兼容接口](../concepts/openai-compatible-interface.md)不支持稀疏向量：传入 `output_type=sparse` 会返回 HTTP 200 但 embedding 为空，属于静默失败，务必改用 DashScope 接口。

## 关键参数

### base_url 与地域

推荐使用业务空间专属域名（性能与稳定性更好）：

```
北京：      https://{WorkspaceId}.cn-beijing.maas.aliyuncs.com/compatible-mode/v1
新加坡：    https://{WorkspaceId}.ap-southeast-1.maas.aliyuncs.com/compatible-mode/v1
弗吉尼亚：  https://{WorkspaceId}.us-east-1.maas.aliyuncs.com/compatible-mode/v1
东京：      https://{WorkspaceId}.ap-northeast-1.maas.aliyuncs.com/compatible-mode/v1
法兰克福：  https://{WorkspaceId}.eu-central-1.maas.aliyuncs.com/compatible-mode/v1   # Responses
中国香港：  https://{WorkspaceId}.cn-hongkong.maas.aliyuncs.com/compatible-mode/v1     # Responses
```

`{WorkspaceId}` 在控制台「业务空间详情」页查看。旧域名 `dashscope.aliyuncs.com` / `dashscope-intl.aliyuncs.com` 仍可用。

> **注意**：API Key 按地域绑定。用北京 Key 调用弗吉尼亚 endpoint 会返回 HTTP 401 `invalid_api_key`（`Incorrect API key provided`），这是地域不匹配而非 Key 失效。排查 401/403/404 时优先核对 Key 与 endpoint 的地域是否一致。

> **注意**：Responses 与 Conversations 的旧路径 `/api/v2/apps/protocols/compatible-mode/v1/...` 已停止维护（Conversations 标注为「即将停止维护」），请统一迁移到 `/compatible-mode/v1/...`。

### 常用请求参数

| 参数 | 说明 |
| --- | --- |
| `model` | 模型名，如 `qwen4-max`、`qwen-plus`、`qwen3-vl-plus` |
| `stream` / `stream_options` | 流式输出；`{"include_usage": true}` 可在最后一个 chunk 返回 token 用量 |
| `enable_thinking` | 思考模式开关。`qwen4`/`qwen3.8`/`qwen3.7`/`qwen3.6`/`qwen3.5` 系列**默认开启**，会产生额外思考 token 计费 |
| `dimensions` | Embedding 向量维度，仅 `text-embedding-v3`/`v4` 及 qwen3.7 系列支持 |
| `encoding_format` | Embedding 输出格式，如 `float` |
| `purpose` | 文件用途：`file-extract` / `batch` / `fine-tune` |
| `previous_response_id` | Responses 续接上一轮响应 |
| `completion_window` | Batch 任务最长等待窗口，如 `24h` |

> **注意**：在 Batch 的 JSONL 请求体中，`enable_thinking` 必须作为 `body` 的顶层参数、与 `model` 同级传入，**不能放在 `extra_body` 里**。

## 使用方式

### OpenAI SDK（Chat）

```python
import os
from openai import OpenAI

client = OpenAI(
    api_key=os.getenv("DASHSCOPE_API_KEY"),
    base_url="https://{WorkspaceId}.cn-beijing.maas.aliyuncs.com/compatible-mode/v1",
)
completion = client.chat.completions.create(
    model="qwen4-max",
    messages=[{"role": "user", "content": "你是谁？"}],
    stream=True,
    stream_options={"include_usage": True},
)
for chunk in completion:
    print(chunk.model_dump_json())
```

安装：`pip install -U openai`。建议将 API Key 配置到环境变量 `DASHSCOPE_API_KEY`，避免硬编码泄露。

### Responses + Conversations

```python
response = client.responses.create(model="qwen4-max", input="你能做些什么？")
print(response.output_text)

conv = client.conversations.create(
    metadata={"topic": "demo"},
    items=[{"type": "message", "role": "system", "content": "角色设定..."}],
)
```

Conversations 支持 create / retrieve / update / delete，初始 `items` 最多 20 条，`metadata` 最多 16 对键值（key ≤ 64 字符，value ≤ 512 字符），update 会**完全覆盖**原有 metadata。参见 [OpenAI Conversations接口兼容](../../raw/model-api-reference/toolkits-and-frameworks/openai-compatible-conversations.md)。

### 文件上传与批量推理

流程：上传 JSONL（`purpose="batch"`）→ `client.batches.create(input_file_id=..., endpoint="/v1/chat/completions", completion_window="24h")` → 轮询 `batches.retrieve` → 下载 `output_file_id` / `error_file_id`。

- `endpoint` 必须与 JSONL 中每行的 `url` 字段一致：普通模型 `/v1/chat/completions`，向量模型 `/v1/embeddings`，测试模型 `/v1/chat/ds-test`。
- 文件 ID 可复用，内容不变时无需重复上传；`client.files.list(purpose="batch")` 可查询已有文件。
- 联调阶段可用 `batch-test-model` 做全链路验证：跳过推理直接返回固定成功响应，不产生推理费用，但文件 ≤ 1 MB、≤ 100 行，最大并行任务 2 个。

详见 [OpenAI兼容-Batch（文件输入）](../../raw/model-api-reference/toolkits-and-frameworks/batch-interfaces-compatible-with-openai.md)。

若只需单请求降本，可用 Batch Chat：把 `base_url` 换成 `https://batch.dashscope.aliyuncs.com/compatible-mode/v1`，其余代码不变，客户端保持连接同步等待结果。超时默认 3600 秒，可自定义 60–3600 秒（Python `.with_options(timeout=1800.0)`，Node.js `timeout: 1800 * 1000` 毫秒）。参见 [OpenAI兼容-Batch Chat](../../raw/model-api-reference/toolkits-and-frameworks/openai-compatible-batch-chat.md)。

### LangChain 集成

| 语言 | OpenAI 兼容路径 | DashScope 原生路径 |
| --- | --- | --- |
| Python | `langchain_openai.ChatOpenAI` | `langchain_community.chat_models.tongyi.ChatTongyi` |
| JavaScript | `@langchain/openai` 的 `ChatOpenAI` | `@langchain/community` 的 `ChatAlibabaTongyi` |
| Java | LangChain4j `langchain4j-open-ai` | — |

`ChatOpenAI` 只覆盖 OpenAI 兼容模式支持的模型；`ChatTongyi` 支持全部文本生成模型（含已部署的自定义模型）。用法见 [在LangChain中使用阿里云百炼](../../raw/model-api-reference/toolkits-and-frameworks/use-bailian-in-langchain.md)。

> **注意**：LangChain4j `1.0.0-beta3` 要求 **Java 17+**，用 Java 11 编译会报 `Unsupported class file major version 61`。

## 限制与注意事项

**存储与文件配额**（[OpenAI文件接口兼容](../../raw/model-api-reference/toolkits-and-frameworks/openai-file-interface.md)）：

- 存储空间上限：10000 个文件、总计 100 GB，暂无有效期限制；达到任一上限后新上传会失败，需先删除旧文件。
- 单文件大小：`file-extract` ≤ 150 MB（TXT/DOCX/PDF/XLSX/EPUB/MOBI/MD/CSV/JSON 及图片）；`batch` ≤ 500 MB（JSONL）；`fine-tune` ≤ 300 MB（JSONL）。
- 文件 ID 可用于 Qwen-Long 长文档问答、Qwen-Doc-Turbo 数据提取、批量推理输入。

**Batch 场景限制**：

- 主流 qwen4 / qwen3.x 系列单次请求上下文最大 256K token。
- `qwen3.5-omni-plus`、`qwen3.5-omni-flash` 在 Batch 下不支持语音输出。
- 新加坡地域 Batch 支持的模型明显少于北京（仅 `qwen3.8-max`、`qwen-max`、`qwen3.7-plus`、`qwen-plus` 等），跨地域迁移前需确认模型可用性。

> **注意**：文档间存在不一致——[OpenAI兼容-Batch（文件输入）](../../raw/model-api-reference/toolkits-and-frameworks/batch-interfaces-compatible-with-openai.md) 的服务端点仍写作旧域名 `https://dashscope.aliyuncs.com/compatible-mode/v1`，而 Chat / Responses / Embedding 等文档已推荐 `{WorkspaceId}` 专属域名；同时 File 与 LangChain 文档的示例代码也仍使用旧域名。旧域名当前仍可正常使用，但新接入建议直接采用专属域名，避免后续二次迁移。

> **注意**：Batch Chat 的「5 折」为官网限时优惠，与 Batch File 固定的「实时调用 50%」定价性质不同，成本测算时请以控制台实时价格为准。

**其他**：

- 部分文档中的响应示例标注为 `qwen3.8-max` 的历史返回，仅用于说明字段结构，实际 `model` 字段以请求为准。
- 调用失败返回体中包含 `error.code` / `error.message`，可对照百炼错误码文档定位；`invalid_api_key` 优先排查地域匹配问题。

## 来源文档

- [OpenAI Chat接口兼容](../../raw/model-api-reference/toolkits-and-frameworks/compatibility-of-openai-with-dashscope.md) · [官网](https://help.aliyun.com/zh/model-studio/compatibility-of-openai-with-dashscope)
- [OpenAI Responses接口兼容](../../raw/model-api-reference/toolkits-and-frameworks/compatibility-with-openai-responses-api.md) · [官网](https://help.aliyun.com/zh/model-studio/compatibility-with-openai-responses-api)
- [工具包/框架](../../raw/model-api-reference/toolkits-and-frameworks.md) · [官网](https://help.aliyun.com/zh/model-studio/toolkits-and-frameworks)
- [OpenAI文件接口兼容](../../raw/model-api-reference/toolkits-and-frameworks/openai-file-interface.md) · [官网](https://help.aliyun.com/zh/model-studio/openai-file-interface)
- [OpenAI Vision接口兼容](../../raw/model-api-reference/toolkits-and-frameworks/qwen-vl-compatible-with-openai.md) · [官网](https://help.aliyun.com/zh/model-studio/qwen-vl-compatible-with-openai)
- [OpenAI兼容-Batch（文件输入）](../../raw/model-api-reference/toolkits-and-frameworks/batch-interfaces-compatible-with-openai.md) · [官网](https://help.aliyun.com/zh/model-studio/batch-interfaces-compatible-with-openai)
- [OpenAI Embedding接口兼容](../../raw/model-api-reference/toolkits-and-frameworks/embedding-interfaces-compatible-with-openai.md) · [官网](https://help.aliyun.com/zh/model-studio/embedding-interfaces-compatible-with-openai)
- [在LangChain中使用阿里云百炼](../../raw/model-api-reference/toolkits-and-frameworks/use-bailian-in-langchain.md) · [官网](https://help.aliyun.com/zh/model-studio/use-bailian-in-langchain)
- [OpenAI Conversations接口兼容](../../raw/model-api-reference/toolkits-and-frameworks/openai-compatible-conversations.md) · [官网](https://help.aliyun.com/zh/model-studio/openai-compatible-conversations)
- [OpenAI兼容-Batch Chat](../../raw/model-api-reference/toolkits-and-frameworks/openai-compatible-batch-chat.md) · [官网](https://help.aliyun.com/zh/model-studio/openai-compatible-batch-chat)


