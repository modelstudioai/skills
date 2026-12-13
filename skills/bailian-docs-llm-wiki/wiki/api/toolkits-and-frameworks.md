# toolkits and frameworks

阿里云百炼提供一组与 OpenAI 接口规范兼容的 API（Chat、Responses、Vision、File、Batch、Embedding、Conversations），以及对 LangChain / LangChain4j 等开发框架的接入支持。开发者只需替换 `api_key`、`base_url` 和 `model` 三个参数，即可将现有 OpenAI 代码迁移到百炼；需要智能体原生能力（内置工具、服务端上下文管理）时可使用 Responses + Conversations 组合。本页汇总各兼容接口的适用范围、关键参数、调用方式与已知限制，接口清单见 [工具包/框架](../../raw/model-api-reference/toolkits-and-frameworks.md)。

## 接口一览

| 接口 | 路径（相对 `base_url`） | 用途 | 参考文档 |
| --- | --- | --- | --- |
| Chat Completions | `POST /chat/completions` | 文本/多模态对话，流式与非流式 | [OpenAI Chat接口兼容](../../raw/model-api-reference/toolkits-and-frameworks/compatibility-of-openai-with-dashscope.md) |
| Responses | `POST /responses` | 内置工具、简化上下文管理 | [OpenAI Responses接口兼容](../../raw/model-api-reference/toolkits-and-frameworks/compatibility-with-openai-responses-api.md) |
| Vision | `POST /chat/completions` | 图像理解、OCR（`image_url` 内容块） | [OpenAI Vision接口兼容](../../raw/model-api-reference/toolkits-and-frameworks/qwen-vl-compatible-with-openai.md) |
| Files | `POST /files`、`GET /files`、`DELETE /files/{id}` | 文档问答、Batch 输入、调优数据集 | [OpenAI文件接口兼容](../../raw/model-api-reference/toolkits-and-frameworks/openai-file-interface.md) |
| Batch（文件输入） | `POST /batches` 等 | 异步批量任务，成本为实时调用 50% | [OpenAI兼容-Batch（文件输入）](../../raw/model-api-reference/toolkits-and-frameworks/batch-interfaces-compatible-with-openai.md) |
| Batch Chat | `POST /chat/completions`（独立域名） | 单请求同步批量推理，长连接等待 | [OpenAI兼容-Batch Chat](../../raw/model-api-reference/toolkits-and-frameworks/openai-compatible-batch-chat.md) |
| Embeddings | `POST /embeddings` | 文本向量化 | [OpenAI Embedding接口兼容](../../raw/model-api-reference/toolkits-and-frameworks/embedding-interfaces-compatible-with-openai.md) |
| Conversations | `/conversations`、`/conversations/{id}` | 服务端会话存储，配合 Responses | [OpenAI Conversations接口兼容](../../raw/model-api-reference/toolkits-and-frameworks/openai-compatible-conversations.md) |
| LangChain | — | 框架集成（ChatOpenAI / ChatTongyi / LangChain4j） | [在LangChain中使用阿里云百炼](../../raw/model-api-reference/toolkits-and-frameworks/use-bailian-in-langchain.md) |

## 接入配置

### 前提条件

1. 开通百炼模型服务并获取 API Key，建议配置到环境变量 `DASHSCOPE_API_KEY`，避免硬编码。
2. 安装 SDK：`pip install -U openai`（Node.js：`npm install openai`；Java 使用 `com.openai` 官方 SDK）。
3. 使用第三方直供模型（SiliconFlow DeepSeek、月之暗面 Kimi 等）前，需在控制台模型广场开通并确认授权。

### base_url 与地域

推荐使用业务空间专属域名 `https://{WorkspaceId}.<region>.maas.aliyuncs.com/compatible-mode/v1`，`{WorkspaceId}` 在控制台**业务空间详情**页查看。

| 地域 | region 段 |
| --- | --- |
| 华北2（北京） | `cn-beijing` |
| 新加坡 | `ap-southeast-1` |
| 美国（弗吉尼亚） | `us-east-1` |
| 德国（法兰克福） | `eu-central-1` |
| 日本（东京） | `ap-northeast-1` |
| 中国香港 | `cn-hongkong` |

- **API Key 按地域绑定**：用北京 Key 调用弗吉尼亚 endpoint 会返回 HTTP 401，`code=invalid_api_key`、`message=Incorrect API key provided`。这表示地域不匹配，而非 Key 失效。
- 遇到 404 / 401 / 403 / 连接失败时，依次检查：base_url 地域、API Key 所属地域、路径是否为新版 `/compatible-mode/v1`、模型是否在该地域上线。
- Batch Chat 使用独立域名：`https://batch.dashscope.aliyuncs.com/compatible-mode/v1`。

> **注意**：各文档的域名口径不一致。Chat / Responses / Vision / Embedding / Conversations 已改用业务空间专属域名，而 [OpenAI文件接口兼容](../../raw/model-api-reference/toolkits-and-frameworks/openai-file-interface.md)、[OpenAI兼容-Batch（文件输入）](../../raw/model-api-reference/toolkits-and-frameworks/batch-interfaces-compatible-with-openai.md) 与 [在LangChain中使用阿里云百炼](../../raw/model-api-reference/toolkits-and-frameworks/use-bailian-in-langchain.md) 的示例仍使用 `https://dashscope.aliyuncs.com` / `https://dashscope-intl.aliyuncs.com`。旧域名仍可用，但新代码建议统一采用专属域名。

> **注意**：Responses 的旧路径 `/api/v2/apps/protocols/compatible-mode/v1/responses` **已停止维护**且不保证可用性；Conversations 的同构旧路径 `/api/v2/apps/protocols/compatible-mode/v1/conversations` 文档描述为**即将停止维护**。两者状态不同，但都应迁移到 `/compatible-mode/v1/...`。

## 支持的模型

### Chat / Vision

- Chat：Qwen 大语言模型（商业版、开源版）、Qwen-VL、Qwen-Coder、Qwen-Omni、DeepSeek（阿里云直供 / 硅基流动 / 快手万擎）、Kimi（阿里云直供 / 月之暗面）、GLM（阿里云直供）、MiniMax（阿里云直供 / 稀宇科技）。
- Vision：Qwen-VL、Qwen-OCR（示例模型 `qwen3-vl-plus`），各地域可用模型有差异，以控制台模型广场为准。
- 三方直供模型**仅在中国站华北2（北京）地域**可用。

### Responses

覆盖 `qwen4-max`、`qwen3.8-*`、`qwen3.7-*`、`qwen3.6-*`、`qwen3.5-*` 系列，以及 `deepseek-v4*`、`glm-5.3`、`glm-5.2`、`kimi-k3` 等。

> **注意**：不在 Responses 支持列表中的百炼直供文本模型**仅具备基础兼容能力**，内置工具等 Agent 能力受限。另外，Responses 文档的模型列表与 Chat 文档的支持范围不完全重合，选型时以对应接口文档 + 控制台为准。`qwen3.8-omni-flash` 可用于音视频输入转文本。

### Embedding

| 模型 | 向量维度 | 最大行数 | 单行最大 Token |
| --- | --- | --- | --- |
| `qwen3.7-text-embedding` | 2560 / 2048 / 1536 / 1024（默认）/ 768 / 512 / 256 | 20 | 128,000 |
| `qwen3.7-text-embedding-flash` | 1024（默认）/ 768 / 512 / 256 | 20 | 128,000 |
| `text-embedding-v4` | 2048 / 1536 / 1024（默认）/ 768 / 512 / 256 / 128 / 64 | 10 | 8,192 |
| `text-embedding-v3` | 1024（默认）/ 768 / 512 / 256 / 128 / 64 | 10 | 8,192 |
| `text-embedding-v2` / `v1` | 1536（固定） | 25 | 2,048 |

- 多模态 Embedding（`qwen3-vl-embedding`、`tongyi-embedding-vision` 系列）**不支持** [OpenAI 兼容接口](../concepts/openai-compatible-interface.md)，需走 DashScope 多模态向量接口。
- [OpenAI 兼容接口](../concepts/openai-compatible-interface.md)**不支持稀疏向量**：传入 `output_type=sparse` 会返回 HTTP 200 但 `embedding` 为空，需改用 DashScope 接口。

> **注意**：Embedding 文档示例注释称 `dimensions` "仅 text-embedding-v3 及 v4 支持"，但同页表格显示 `qwen3.7-text-embedding` / `-flash` 同样支持多档维度，该注释已过时。

### Batch

- **Batch（文件输入）**：北京地域覆盖千问 Max/Plus/Flash/Long、多模态（含 `qwen-vl-ocr`、`qwen3.5-omni-*`）与全部 Embedding 模型；新加坡地域仅 `qwen3.8-max`、`qwen-max`、`qwen3.7-plus`、`qwen-plus` 及部分多模态模型。
- **Batch Chat**：北京地域文本生成模型 + 图像/视频理解模型（含 `qwen3-vl-plus`、`qwen3.5-omni-*`）。

## 关键参数

| 参数 | 接口 | 说明 |
| --- | --- | --- |
| `model` | 全部 | 模型名称，需在目标地域可用 |
| `messages` | Chat / Vision | 消息数组；Vision 用 `content` 数组混合 `text` 与 `image_url`（支持 URL 与 Base64） |
| `stream` / `stream_options` | Chat / Vision | `stream=True` 开启流式；`stream_options={"include_usage": True}` 在最后一帧返回 token 用量 |
| `input` | Responses | 支持纯字符串或 Chat 格式消息数组 |
| `previous_response_id` | Responses | 传上一轮响应 ID 即可续接上下文，无需自建消息历史 |
| `tools` / `tool_choice` | Responses | 内置联网搜索、网页抓取、代码解释器、文搜图、图搜图等 |
| `dimensions` / `encoding_format` | Embeddings | 指定向量维度与编码格式（`float`） |
| `purpose` | Files | `file-extract`（文档分析）/ `batch`（批量输入）/ `fine-tune`（调优数据集） |
| `input_file_id` / `endpoint` / `completion_window` | Batch | `endpoint` 必须与 JSONL 中每行的 `url` 一致；`completion_window="24h"` |
| `enable_thinking` | Batch | 混合思考模型建议显式设置；**在 JSONL 中须为 `body` 顶层参数，与 `model` 同级，不能放进 `extra_body`** |
| `items` / `metadata` | Conversations | `items` 最多 20 条，`type` 仅支持 `message`，`role` 取 `user`/`assistant`/`system`/`developer`；`metadata` 最多 16 对，key ≤ 64 字符、value ≤ 512 字符，Update 时**全量覆盖** |
| SDK `timeout` | Batch Chat | 默认 3600 秒，可设 60–3600 秒；超时断连并返回超时错误 |

## 使用方式

### Chat（OpenAI SDK）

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

### Responses（内置工具 / 上下文续接）

```python
response = client.responses.create(model="qwen4-max", input="你能做些什么？")
print(response.output_text)
# 续接：client.responses.create(model="qwen4-max", input="继续", previous_response_id=response.id)
```

响应 `output` 为数组，可能同时包含 `type=reasoning`（含 `summary`）与 `type=message`（`content[].type=output_text`）；`usage.output_tokens_details.reasoning_tokens` 给出思考 token 数。

### Embeddings

```python
completion = client.embeddings.create(
    model="text-embedding-v4",
    input="衣服的质量杠杠的，很漂亮",
    dimensions=1024,
    encoding_format="float",
)
```

### Batch（文件输入）完整链路

1. 准备 JSONL，每行形如
   `{"custom_id":"1","method":"POST","url":"/v1/chat/completions","body":{"model":"qwen-plus","messages":[...]}}`
2. `client.files.create(file=Path("input.jsonl"), purpose="batch")` → 得到 `file-batch-xxx`
3. `client.batches.create(input_file_id=..., endpoint="/v1/chat/completions", completion_window="24h")`
4. 轮询 `client.batches.retrieve(batch_id)` 直到 `status` 终态
5. 用 `output_file_id` / `error_file_id` 通过 `client.files.content(...)` 下载结果与错误明细

`endpoint` 取值：普通模型 `/v1/chat/completions`，向量模型 `/v1/embeddings`，测试模型 `/v1/chat/ds-test`。文件 ID 可复用，`client.files.list(purpose="batch")` 可查询已上传文件。详见 [OpenAI兼容-Batch（文件输入）](../../raw/model-api-reference/toolkits-and-frameworks/batch-interfaces-compatible-with-openai.md)。

**联调建议**：先用 `batch-test-model` 做全链路验证，它跳过推理直接返回固定成功响应，不产生推理费用；限制为文件 ≤ 1 MB、≤ 100 行、最大并行任务 2 个。

### Batch Chat（同步单请求）

```python
client = OpenAI(
    api_key=os.getenv("DASHSCOPE_API_KEY"),
    base_url="https://batch.dashscope.aliyuncs.com/compatible-mode/v1",
).with_options(timeout=1800.0)  # 60~3600 秒
completion = client.chat.completions.create(model="qwen-plus", messages=[...])
```

Java 用 `.timeout(Duration.ofSeconds(1800))`，Node.js 用 `timeout: 1800 * 1000`（毫秒），Go 用 `context.WithTimeout`。

### LangChain

| 语言 | 集成方式 | 依赖 | 覆盖范围 |
| --- | --- | --- | --- |
| Python | `langchain_openai.ChatOpenAI` | `langchain_openai` | OpenAI 兼容模式支持的模型 |
| Python | `langchain_community.chat_models.tongyi.ChatTongyi` | `langchain-community`、`dashscope` | 全部文本生成模型，含已部署模型 |
| JavaScript | `@langchain/openai` 的 `ChatOpenAI` | `@langchain/openai @langchain/core` | OpenAI 兼容模式支持的模型 |
| JavaScript | `ChatAlibabaTongyi` | `@langchain/community @langchain/core` | 全部文本生成模型，含已部署模型 |
| Java | LangChain4j `OpenAiChatModel`（Plain Java / Spring Boot） | `dev.langchain4j:langchain4j-open-ai` | OpenAI 兼容模式支持的模型 |

```python
from langchain_openai import ChatOpenAI
chatLLM = ChatOpenAI(
    api_key=os.getenv("DASHSCOPE_API_KEY"),
    base_url="https://{WorkspaceId}.cn-beijing.maas.aliyuncs.com/compatible-mode/v1",
    model="qwen-plus",
)
print(chatLLM.invoke([{"role": "user", "content": "你是谁？"}]).content)
```

LangChain4j `1.0.0-beta3` 要求 **Java 17+**，用 Java 11 编译会报 `Unsupported class file major version 61`。

## 限制和注意事项

**文件与存储配额**（[OpenAI文件接口兼容](../../raw/model-api-reference/toolkits-and-frameworks/openai-file-interface.md)）

- 存储空间上限：10,000 个文件、总计 100 GB，暂无有效期限制；达到任一上限后上传失败，需删除文件释放配额。
- `file-extract`：单文件 ≤ 150 MB，支持 TXT/DOCX/PDF/XLSX/EPUB/MOBI/MD/CSV/JSON 及 BMP/PNG/JPG/GIF/PDF 扫描件；文件 ID 用于 Qwen-Long、Qwen-Doc-Turbo。
- `batch`：必须为 JSONL，单文件 ≤ 500 MB。
- `fine-tune`：必须为 JSONL，单文件 ≤ 300 MB。

**Batch 上下文与思考模式**

- Batch 场景下 `qwen4-max`、`qwen3.8-*`、`qwen3.7-*`、`qwen3.6-*`、`qwen3.5-*`（含 omni）单次请求上下文最大 256K。
- `qwen3.5-omni-plus` / `qwen3.5-omni-flash` 在 Batch 下不支持语音输出。
- `qwen4`、`qwen3.8`、`qwen3.7`、`qwen3.6`、`qwen3.5` 系列**默认开启思考模式**，会产生额外思考 token 成本；对成本敏感时显式设置 `enable_thinking=false`。

**计费口径**

> **注意**：Batch（文件输入）文档描述费用为实时调用的 **50%**（长期机制），而 Batch Chat 文档写的是"官网**限时** 5 折优惠"。两者优惠性质不同，Batch Chat 的折扣可能随活动调整，实际以控制台计费说明为准。

**其他**

- Batch Chat 仅支持提交**单个请求**；需要一次提交多条请求请使用文件方式 Batch。
- Batch Chat 为长连接同步等待，超过最长等待时间会断连并返回超时错误，客户端超时需 ≥ 服务端等待时间。
- Conversations 的 `Update` 会**完全覆盖**原 `metadata`，增量更新需先 `Retrieve` 再合并。
- 各地域模型上线情况不同，跨地域部署前请在控制台模型广场确认；API Key 必须与 endpoint 同地域。

## 来源文档

- [工具包/框架](../../raw/model-api-reference/toolkits-and-frameworks.md) · [官网](https://help.aliyun.com/zh/model-studio/toolkits-and-frameworks)
- [OpenAI Responses接口兼容](../../raw/model-api-reference/toolkits-and-frameworks/compatibility-with-openai-responses-api.md) · [官网](https://help.aliyun.com/zh/model-studio/compatibility-with-openai-responses-api)
- [OpenAI Chat接口兼容](../../raw/model-api-reference/toolkits-and-frameworks/compatibility-of-openai-with-dashscope.md) · [官网](https://help.aliyun.com/zh/model-studio/compatibility-of-openai-with-dashscope)
- [OpenAI Vision接口兼容](../../raw/model-api-reference/toolkits-and-frameworks/qwen-vl-compatible-with-openai.md) · [官网](https://help.aliyun.com/zh/model-studio/qwen-vl-compatible-with-openai)
- [OpenAI文件接口兼容](../../raw/model-api-reference/toolkits-and-frameworks/openai-file-interface.md) · [官网](https://help.aliyun.com/zh/model-studio/openai-file-interface)
- [OpenAI Embedding接口兼容](../../raw/model-api-reference/toolkits-and-frameworks/embedding-interfaces-compatible-with-openai.md) · [官网](https://help.aliyun.com/zh/model-studio/embedding-interfaces-compatible-with-openai)
- [OpenAI兼容-Batch（文件输入）](../../raw/model-api-reference/toolkits-and-frameworks/batch-interfaces-compatible-with-openai.md) · [官网](https://help.aliyun.com/zh/model-studio/batch-interfaces-compatible-with-openai)
- [OpenAI兼容-Batch Chat](../../raw/model-api-reference/toolkits-and-frameworks/openai-compatible-batch-chat.md) · [官网](https://help.aliyun.com/zh/model-studio/openai-compatible-batch-chat)
- [在LangChain中使用阿里云百炼](../../raw/model-api-reference/toolkits-and-frameworks/use-bailian-in-langchain.md) · [官网](https://help.aliyun.com/zh/model-studio/use-bailian-in-langchain)
- [OpenAI Conversations接口兼容](../../raw/model-api-reference/toolkits-and-frameworks/openai-compatible-conversations.md) · [官网](https://help.aliyun.com/zh/model-studio/openai-compatible-conversations)


