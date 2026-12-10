# toolkits and frameworks

百炼提供一组与 OpenAI 接口规范兼容的 API（Chat、Responses、Vision、Embedding、File、Batch、Conversations），以及 LangChain 等开发框架的接入方式。开发者只需替换 `api_key`、`base_url` 和 `model` 三个参数，即可将现有 OpenAI 代码迁移到百炼。本页汇总各兼容接口的适用模型、关键参数、调用方式与限制。

## 接口一览

| 接口 | 路径（相对 `base_url`） | 主要用途 | 参考文档 |
| --- | --- | --- | --- |
| Chat Completions | `/chat/completions` | 文本/多模态对话，最通用的迁移入口 | [OpenAI Chat接口兼容](../../raw/model-api-reference/toolkits-and-frameworks/compatibility-of-openai-with-dashscope.md) |
| Responses | `/responses` | Agent 原生能力、内置工具、上下文托管 | [OpenAI Responses接口兼容](../../raw/model-api-reference/toolkits-and-frameworks/compatibility-with-openai-responses-api.md) |
| Vision | `/chat/completions` | 图像理解、OCR（Qwen-VL / Qwen-OCR） | [OpenAI Vision接口兼容](../../raw/model-api-reference/toolkits-and-frameworks/qwen-vl-compatible-with-openai.md) |
| Embeddings | `/embeddings` | 文本向量化 | [OpenAI Embedding接口兼容](../../raw/model-api-reference/toolkits-and-frameworks/embedding-interfaces-compatible-with-openai.md) |
| Files | `/files` | 上传文档/批量任务/调优数据集 | [OpenAI文件接口兼容](../../raw/model-api-reference/toolkits-and-frameworks/openai-file-interface.md) |
| Batch（文件输入） | `/batches` | 异步大批量离线推理 | [OpenAI兼容-Batch（文件输入）](../../raw/model-api-reference/toolkits-and-frameworks/batch-interfaces-compatible-with-openai.md) |
| Batch Chat | `batch.dashscope.aliyuncs.com` 上的 `/chat/completions` | 单请求同步批量推理（低成本） | [OpenAI兼容-Batch Chat](../../raw/model-api-reference/toolkits-and-frameworks/openai-compatible-batch-chat.md) |
| Conversations | `/conversations` | 会话持久化，配合 Responses 自动注入历史 | [OpenAI Conversations接口兼容](../../raw/model-api-reference/toolkits-and-frameworks/openai-compatible-conversations.md) |
| LangChain | — | 框架集成（Python / JS / Java） | [在LangChain中使用阿里云百炼](../../raw/model-api-reference/toolkits-and-frameworks/use-bailian-in-langchain.md) |

## 服务地址与鉴权

### base_url

推荐使用业务空间专属域名（`{WorkspaceId}` 为业务空间 ID，在控制台**业务空间详情**页查看）：

```
北京：      https://{WorkspaceId}.cn-beijing.maas.aliyuncs.com/compatible-mode/v1
新加坡：    https://{WorkspaceId}.ap-southeast-1.maas.aliyuncs.com/compatible-mode/v1
弗吉尼亚：  https://{WorkspaceId}.us-east-1.maas.aliyuncs.com/compatible-mode/v1
东京：      https://{WorkspaceId}.ap-northeast-1.maas.aliyuncs.com/compatible-mode/v1
法兰克福：  https://{WorkspaceId}.eu-central-1.maas.aliyuncs.com/compatible-mode/v1
中国香港：  https://{WorkspaceId}.cn-hongkong.maas.aliyuncs.com/compatible-mode/v1
```

HTTP 直调时在 `base_url` 后拼接具体路径，例如 `POST .../compatible-mode/v1/chat/completions`。

> **注意**：各地域覆盖并不一致。Chat/Vision 文档列出北京、新加坡、弗吉尼亚、东京四地；Responses 额外列出法兰克福与中国香港；Conversations 与 Batch（文件输入）目前仅文档化了北京与新加坡。以控制台实际可用地域为准。

> **注意**：域名迁移在各文档中进度不同。Chat、Responses、Vision、Embedding、Conversations 已改用 `{WorkspaceId}.*.maas.aliyuncs.com`，而 File、Batch、LangChain 文档示例仍使用旧域名 `https://dashscope.aliyuncs.com`（新加坡 `dashscope-intl.aliyuncs.com`）。旧域名仍可用，但新代码建议直接使用专属域名。

### API Key 与地域绑定

API Key 按地域绑定：调用某地域 endpoint 必须使用该地域控制台创建的 Key。跨地域调用会返回 HTTP 401，`code=invalid_api_key`、`message=Incorrect API key provided`——这表示地域不匹配，而非 Key 失效。建议将 Key 写入环境变量 `DASHSCOPE_API_KEY`，避免硬编码。

排查 404 / 401 / 403 / 连接失败时，依次检查：base_url 地域 → API Key 所属地域 → 模型名是否在该地域可用 → 路径是否为新版路径。

## 支持的模型

- **Chat**：Qwen 大语言模型（商业版/开源版）、Qwen-VL、Qwen-Coder、Qwen-Omni，以及 DeepSeek、Kimi、GLM、MiniMax 等三方模型。三方直供模型仅在华北2（北京）可用，且需先在控制台模型广场开通对应服务（详见 [OpenAI Chat接口兼容](../../raw/model-api-reference/toolkits-and-frameworks/compatibility-of-openai-with-dashscope.md)）。
- **Responses**：`qwen4-max`、`qwen3.8-*`、`qwen3.7-*`、`qwen3.6-*`、`qwen3.5-*` 系列，以及 `deepseek-v4.1-flash`、`deepseek-v4-pro`、`glm-5.3`、`glm-5.2`、`kimi-k3` 等。列表外的百炼直供文本模型仅有基础兼容能力，内置工具等 Agent 能力受限。
- **Vision**：Qwen-VL、Qwen-OCR（如 `qwen3-vl-plus`、`qwen-vl-ocr`），各地域可用模型有差异。
- **Embedding**：`qwen3.7-text-embedding`、`qwen3.7-text-embedding-flash`、`text-embedding-v1~v4`。多模态 Embedding（`qwen3-vl-embedding`、`tongyi-embedding-vision` 系列）**不支持** [OpenAI 兼容接口](../concepts/openai-compatible-api.md)，需走 DashScope 原生接口。
- **File**：文件 ID 可用于 Qwen-Long 长文档问答、Qwen-Doc-Turbo 数据提取，以及批量推理输入。
- **Batch**：北京地域覆盖 Max/Plus/Flash/Long、多模态、Omni 与向量模型；新加坡仅 `qwen3.8-max`、`qwen-max`、`qwen3.7-plus`、`qwen-plus` 等少量模型。

## 关键参数

### Chat / Vision

| 参数 | 说明 |
| --- | --- |
| `model` | 模型名称，如 `qwen4-max`、`qwen3-vl-plus` |
| `messages` | 消息数组；视觉输入用 `content` 列表混合 `{"type":"text"}` 与 `{"type":"image_url"}` |
| `stream` | `true` 开启流式 |
| `stream_options` | `{"include_usage": true}` 在最后一个 chunk 输出 token 用量 |

图像可通过公网 URL 或 `data:image/jpeg;base64,...` 传入。

### Responses

- `input`：可直接传字符串，也兼容 Chat 格式消息数组。
- `previous_response_id`：传入上一轮响应 ID 即可延续上下文，无需自行拼接历史。
- 内置工具：联网搜索、网页抓取、代码解释器、文搜图、图搜图等。
- 输出结构为 `output` 数组，含 `reasoning`（思考摘要）与 `message`（`output_text`）；SDK 可用 `response.output_text` 直接取文本。
- `usage` 中区分 `input_tokens` / `output_tokens`，并含 `cached_tokens`、`reasoning_tokens` 明细。

### Embedding

| 模型 | 可选维度 | 最大行数 | 单行最大 Token |
| --- | --- | --- | --- |
| qwen3.7-text-embedding | 2560/2048/1536/1024(默认)/768/512/256 | 20 | 128,000 |
| qwen3.7-text-embedding-flash | 1024(默认)/768/512/256 | 20 | 128,000 |
| text-embedding-v4 | 2048/1536/1024(默认)/768/512/256/128/64 | 10 | 8,192 |
| text-embedding-v3 | 1024(默认)/768/512/256/128/64 | 10 | 8,192 |
| text-embedding-v1/v2 | 1536（固定） | 25 | 2,048 |

调用参数：`input`（字符串或数组）、`dimensions`（指定维度）、`encoding_format="float"`。

> **注意**：[OpenAI Embedding接口兼容](../../raw/model-api-reference/toolkits-and-frameworks/embedding-interfaces-compatible-with-openai.md) 的示例注释称 `dimensions` "仅 text-embedding-v3 及 v4 支持"，但同文表格显示 `qwen3.7-text-embedding` 系列同样支持多档维度，注释已过时。

> **注意**：[OpenAI 兼容接口](../concepts/openai-compatible-api.md)不支持稀疏向量。传入 `output_type=sparse` 会返回 HTTP 200 但 `embedding` 为空，需要稀疏向量请改用 DashScope 接口。

### File

`purpose` 决定用途与限制：

| purpose | 格式 | 单文件上限 |
| --- | --- | --- |
| `file-extract` | TXT/DOCX/PDF/XLSX/EPUB/MOBI/MD/CSV/JSON，及 BMP/PNG/JPG/GIF/PDF 扫描件 | 150 MB |
| `batch` | JSONL | 500 MB |
| `fine-tune` | JSONL | 300 MB |

存储配额：最多 10,000 个文件、总量 100 GB，无有效期限制；达到任一上限后上传失败，需删除旧文件。返回的 `file-fe-xxx` / `file-batch-xxx` 可复用，`client.files.list(purpose="batch")` 可查询。

### Batch（文件输入）

JSONL 每行一个请求：`custom_id`、`method`、`url`、`body`。`batches.create` 的 `endpoint` 必须与 JSONL 中的 `url` 一致：

- 测试模型 `batch-test-model` → `/v1/chat/ds-test`
- 向量模型 → `/v1/embeddings`
- 其他模型 → `/v1/chat/completions`

`completion_window="24h"`；通过 `batches.retrieve` 轮询 `status`，再取 `output_file_id` / `error_file_id` 下载结果。费用为实时调用的 50%。

测试模型限制：文件 ≤ 1 MB、≤ 100 行，最大并行任务 2 个，不产生推理费用，适合上线前打通全链路。

### Batch Chat

只需把 `base_url` 换成 `https://batch.dashscope.aliyuncs.com/compatible-mode/v1`，其余代码与实时调用完全一致（同步返回，仅支持单请求）。默认等待超时 3600 秒，可自定义 60–3600 秒：Python `.with_options(timeout=1800.0)`、Java `.timeout(Duration.ofSeconds(1800))`、Node.js `timeout: 1800*1000`。超时后连接断开并返回超时错误。

### Batch 场景的思考模式

`qwen4`、`qwen3.8`、`qwen3.7`、`qwen3.6`、`qwen3.5` 系列默认开启思考模式，会产生额外思考 token 成本，建议显式设置 `enable_thinking`。在 Batch 的 JSONL 中，`enable_thinking` 是 `body` 的**顶层参数**，与 `model` 同级，不能放进 `extra_body`。Batch 场景下上述模型单次请求上下文最大 256K；`qwen3.5-omni-plus` / `qwen3.5-omni-flash` 不支持语音输出。

### Conversations

- `POST /conversations`：创建会话，可带 `items`（初始消息，最多 20 条，`type` 仅支持 `message`，`role` 取 `user`/`assistant`/`system`/`developer`）与 `metadata`。
- `GET /conversations/{id}`：查询会话。
- `POST /conversations/{id}`：更新 `metadata`，**完全覆盖**原有元数据。
- `metadata` 最多 16 对键值，key ≤ 64 字符，value ≤ 512 字符；`created_at` 为毫秒级时间戳。

> **注意**：旧路径 `/api/v2/apps/protocols/compatible-mode/v1/...` 已废弃。Responses 文档标注其**已停止维护**，Conversations 文档标注**即将停止维护**，两处描述不一致；无论哪种情况都应统一迁移到 `/compatible-mode/v1/...`。

## 使用方式

### OpenAI SDK（Chat，流式）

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

### Responses + 上下文延续

```python
resp = client.responses.create(model="qwen4-max", input="你能做些什么？")
print(resp.output_text)
follow = client.responses.create(
    model="qwen4-max", input="展开第一点", previous_response_id=resp.id
)
```

### LangChain 集成

两条路线，按模型覆盖范围选择（见 [在LangChain中使用阿里云百炼](../../raw/model-api-reference/toolkits-and-frameworks/use-bailian-in-langchain.md)）：

| 路线 | 依赖 | 覆盖范围 |
| --- | --- | --- |
| OpenAI 兼容 | `langchain_openai` / `@langchain/openai` / `langchain4j-open-ai` | 仅 OpenAI 兼容模式支持的模型 |
| DashScope 原生 | `langchain-community` + `dashscope` / `@langchain/community` | 全部文本生成模型，含已部署的自定义模型 |

```python
from langchain_openai import ChatOpenAI
import os

llm = ChatOpenAI(
    api_key=os.getenv("DASHSCOPE_API_KEY"),
    base_url="https://{WorkspaceId}.cn-beijing.maas.aliyuncs.com/compatible-mode/v1",
    model="qwen-plus",
)
print(llm.invoke([{"role": "user", "content": "你是谁？"}]).content)
```

DashScope 路线使用 `ChatTongyi`（Python）/ `ChatAlibabaTongyi`（JS），Key 参数名为 `dashscope_api_key` / `alibabaApiKey`。Java 侧 LangChain4j `1.0.0-beta3` 要求 **Java 17+**，低版本编译会报 `Unsupported class file major version 61`。

## 限制与注意事项

1. **地域与 Key 必须匹配**，切换 `base_url` 时同步更换 API Key。
2. **三方直供模型**（SiliconFlow、月之暗面、稀宇科技等）仅北京地域可用，且需先在控制台开通授权。
3. **Responses 的 Agent 能力有模型白名单**，非列表模型只保证基础兼容。
4. **多模态 Embedding 与稀疏向量不走兼容接口**，需使用 DashScope 原生 API。
5. **Batch 两种形态不要混用**：单请求低成本用 Batch Chat（同步、超时上限 1 小时）；大批量离线用 Batch 文件接口（异步、`completion_window` 24h）。
6. **文件配额是账号级硬限制**（10,000 个 / 100 GB），长期运行的批处理任务需定期清理。
7. 文档中的响应示例多为历史模型（如 `qwen3.8-max`）的返回，仅用于说明字段结构，不代表请求示例中所填模型的实际输出。

> **注意**：Batch Chat 文档将折扣描述为"官网限时 5 折"，而 Batch 文件接口文档表述为"费用仅为实时调用的 50%"（未标注限时）。实际计费以控制台价格页为准。

## 来源文档

- [工具包/框架](../../raw/model-api-reference/toolkits-and-frameworks.md) · [官网](https://help.aliyun.com/zh/model-studio/toolkits-and-frameworks)
- [OpenAI Chat接口兼容](../../raw/model-api-reference/toolkits-and-frameworks/compatibility-of-openai-with-dashscope.md) · [官网](https://help.aliyun.com/zh/model-studio/compatibility-of-openai-with-dashscope)
- [OpenAI Responses接口兼容](../../raw/model-api-reference/toolkits-and-frameworks/compatibility-with-openai-responses-api.md) · [官网](https://help.aliyun.com/zh/model-studio/compatibility-with-openai-responses-api)
- [OpenAI Vision接口兼容](../../raw/model-api-reference/toolkits-and-frameworks/qwen-vl-compatible-with-openai.md) · [官网](https://help.aliyun.com/zh/model-studio/qwen-vl-compatible-with-openai)
- [OpenAI文件接口兼容](../../raw/model-api-reference/toolkits-and-frameworks/openai-file-interface.md) · [官网](https://help.aliyun.com/zh/model-studio/openai-file-interface)
- [OpenAI兼容-Batch（文件输入）](../../raw/model-api-reference/toolkits-and-frameworks/batch-interfaces-compatible-with-openai.md) · [官网](https://help.aliyun.com/zh/model-studio/batch-interfaces-compatible-with-openai)
- [OpenAI兼容-Batch Chat](../../raw/model-api-reference/toolkits-and-frameworks/openai-compatible-batch-chat.md) · [官网](https://help.aliyun.com/zh/model-studio/openai-compatible-batch-chat)
- [OpenAI Embedding接口兼容](../../raw/model-api-reference/toolkits-and-frameworks/embedding-interfaces-compatible-with-openai.md) · [官网](https://help.aliyun.com/zh/model-studio/embedding-interfaces-compatible-with-openai)
- [OpenAI Conversations接口兼容](../../raw/model-api-reference/toolkits-and-frameworks/openai-compatible-conversations.md) · [官网](https://help.aliyun.com/zh/model-studio/openai-compatible-conversations)
- [在LangChain中使用阿里云百炼](../../raw/model-api-reference/toolkits-and-frameworks/use-bailian-in-langchain.md) · [官网](https://help.aliyun.com/zh/model-studio/use-bailian-in-langchain)


