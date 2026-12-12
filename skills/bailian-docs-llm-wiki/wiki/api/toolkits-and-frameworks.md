# toolkits and frameworks

百炼在 DashScope 原生接口之外，提供一套 **OpenAI 兼容接口**（Chat、Responses、Vision、File、Batch、Embedding、Conversations）以及 **LangChain / LangChain4j** 集成方式。开发者只需替换 `base_url`、`api_key`、`model` 三个参数，即可把现有 OpenAI 代码或框架代码迁移到百炼。本页汇总各兼容接口的模型覆盖、关键参数、调用方式与已知限制，细节以各原始文档为准。

## 接口与框架总览

| 能力 | 端点 / 入口 | 说明 | 文档 |
| --- | --- | --- | --- |
| Chat Completions | `/compatible-mode/v1/chat/completions` | 通用文本对话，覆盖面最广 | [OpenAI Chat接口兼容](../../raw/model-api-reference/toolkits-and-frameworks/compatibility-of-openai-with-dashscope.md) |
| Responses | `/compatible-mode/v1/responses` | Chat 的演进版，内置工具 + 服务端上下文管理 | [OpenAI Responses接口兼容](../../raw/model-api-reference/toolkits-and-frameworks/compatibility-with-openai-responses-api.md) |
| Vision | `/compatible-mode/v1/chat/completions` | 图像/视频理解，`content` 用结构化数组 | [OpenAI Vision接口兼容](../../raw/model-api-reference/toolkits-and-frameworks/qwen-vl-compatible-with-openai.md) |
| Embedding | `/compatible-mode/v1/embeddings` | 文本向量化 | [OpenAI Embedding接口兼容](../../raw/model-api-reference/toolkits-and-frameworks/embedding-interfaces-compatible-with-openai.md) |
| File | `/compatible-mode/v1/files` | 上传文档/Batch/调优文件，返回 `file_id` | [OpenAI文件接口兼容](../../raw/model-api-reference/toolkits-and-frameworks/openai-file-interface.md) |
| Batch（文件输入） | `/compatible-mode/v1/batches` | JSONL 异步批量任务，成本 50% | [OpenAI兼容-Batch（文件输入）](../../raw/model-api-reference/toolkits-and-frameworks/batch-interfaces-compatible-with-openai.md) |
| Batch Chat | `batch.dashscope.aliyuncs.com/compatible-mode/v1/chat/completions` | 单请求同步长等待，成本 50% | [OpenAI兼容-Batch Chat](../../raw/model-api-reference/toolkits-and-frameworks/openai-compatible-batch-chat.md) |
| Conversations | `/compatible-mode/v1/conversations` | 服务端会话存储，配合 Responses 自动注入历史 | [OpenAI Conversations接口兼容](../../raw/model-api-reference/toolkits-and-frameworks/openai-compatible-conversations.md) |
| LangChain | `ChatOpenAI` / `ChatTongyi` / LangChain4j | Python、JavaScript、Java | [在LangChain中使用阿里云百炼](../../raw/model-api-reference/toolkits-and-frameworks/use-bailian-in-langchain.md) |

目录索引见 [工具包/框架](../../raw/model-api-reference/toolkits-and-frameworks.md)。

## 接入配置

### 三要素

```python
client = OpenAI(
    api_key=os.getenv("DASHSCOPE_API_KEY"),
    base_url="https://{WorkspaceId}.cn-beijing.maas.aliyuncs.com/compatible-mode/v1",
)
# model 换成百炼模型名，如 qwen4-max / qwen-plus / qwen3-vl-plus / text-embedding-v4
```

`{WorkspaceId}` 为业务空间 ID，在控制台**业务空间详情**页查看。

### 地域与域名

| 地域 | base_url 主机部分 |
| --- | --- |
| 华北2（北京） | `{WorkspaceId}.cn-beijing.maas.aliyuncs.com` |
| 新加坡 | `{WorkspaceId}.ap-southeast-1.maas.aliyuncs.com` |
| 中国香港 | `{WorkspaceId}.cn-hongkong.maas.aliyuncs.com` |
| 美国（弗吉尼亚） | `{WorkspaceId}.us-east-1.maas.aliyuncs.com` |
| 德国（法兰克福） | `{WorkspaceId}.eu-central-1.maas.aliyuncs.com` |
| 日本（东京） | `{WorkspaceId}.ap-northeast-1.maas.aliyuncs.com` |

- 旧域名 `dashscope.aliyuncs.com`（北京）、`dashscope-intl.aliyuncs.com`（新加坡）仍可用，官方建议迁移到业务空间专属域名。
- **API Key 按地域绑定**：跨地域调用会返回 HTTP 401，`code=invalid_api_key`、`message=Incorrect API key provided`。这不是 Key 失效，而是 Key 与 endpoint 地域不匹配。排查 404/401/403 时优先核对地域、路径与 Key。

> **注意**：各文档的地域覆盖不一致。[OpenAI Responses接口兼容](../../raw/model-api-reference/toolkits-and-frameworks/compatibility-with-openai-responses-api.md) 列出 6 个地域（含法兰克福、中国香港），而 [OpenAI Chat接口兼容](../../raw/model-api-reference/toolkits-and-frameworks/compatibility-of-openai-with-dashscope.md) 与 [OpenAI Vision接口兼容](../../raw/model-api-reference/toolkits-and-frameworks/qwen-vl-compatible-with-openai.md) 的 base_url 列表只列出北京、新加坡、东京、弗吉尼亚。以控制台实际可用 endpoint 为准。

> **注意**：域名迁移进度在各文档间不同步。Chat / Responses / Vision / Embedding / Conversations 已改用 `{WorkspaceId}.<region>.maas.aliyuncs.com`，但 [OpenAI文件接口兼容](../../raw/model-api-reference/toolkits-and-frameworks/openai-file-interface.md)、[OpenAI兼容-Batch（文件输入）](../../raw/model-api-reference/toolkits-and-frameworks/batch-interfaces-compatible-with-openai.md) 和 [在LangChain中使用阿里云百炼](../../raw/model-api-reference/toolkits-and-frameworks/use-bailian-in-langchain.md) 的示例仍使用 `https://dashscope.aliyuncs.com/compatible-mode/v1`。Batch Chat 使用独立域名 `batch.dashscope.aliyuncs.com`，不要与实时推理域名混用。

## 支持的模型

### Chat

Qwen 大语言模型（商业版/开源版）、Qwen-VL、Qwen-Coder、Qwen-Omni，以及 DeepSeek、Kimi、GLM、MiniMax 等三方模型（含阿里云直供与厂商直供）。

- 三方直供模型**仅中国站华北2（北京）可用**，且需先在控制台开通对应服务（搜索模型 → 模型卡片 → 立即开通 → 确认授权）。

### Responses

覆盖 `qwen4-max`、`qwen3.8-*`、`qwen3.7-*`、`qwen3.6-*`、`qwen3.5-*` 系列，以及 `deepseek-v4.1-flash`、`deepseek-v4-pro`、`glm-5.3`、`glm-5.2`、`kimi-k3` 等。完整清单见原文。

- **不在列表中的百炼直供文本生成模型仅具备基础兼容能力**，Agent 能力（内置工具等）受限。
- `qwen3.8-omni-flash` 可用于音视频输入 → 文本输出。

### Vision

Qwen-VL、Qwen-OCR（示例模型 `qwen3-vl-plus`）。各地域可用模型有差异，以控制台模型市场为准。

### Embedding

| 模型 | 向量维度 | 最大行数 | 单行最大 Token |
| --- | --- | --- | --- |
| qwen3.7-text-embedding | 2560/2048/1536/1024(默认)/768/512/256 | 20 | 128,000 |
| qwen3.7-text-embedding-flash | 1024(默认)/768/512/256 | 20 | 128,000 |
| text-embedding-v4 | 2048/1536/1024(默认)/768/512/256/128/64 | 10 | 8,192 |
| text-embedding-v3 | 1024(默认)/768/512/256/128/64 | 10 | 8,192 |
| text-embedding-v2 / v1 | 1536 | 25 | 2,048 |

多模态 Embedding（`qwen3-vl-embedding`、`tongyi-embedding-vision` 系列）**不支持** OpenAI 兼容接口，需走 DashScope 多模态向量接口。

### Batch（两种形态均支持）

- 文本生成：`qwen4-max`、`qwen3.8-max/flash`、`qwen3.7-max/plus/flash`、`qwen3.6-plus/flash`、`qwen3.5-plus/flash`、`qwen-plus`、`qwen-flash`；文件输入方式额外支持 `qwen-plus-latest`、`qwen-long`。
- 多模态：上述 Max/Plus/Flash 系列 + `qwen3-vl-plus`、`qwen-vl-ocr`（仅文件输入）、`qwen3.5-omni-plus/flash`。
- 向量：`text-embedding-v1~v4`、`qwen3.7-text-embedding`、`qwen3.7-text-embedding-flash`（仅文件输入）。
- 新加坡地域 Batch 模型范围明显更小（如 `qwen3.8-max`、`qwen-max`、`qwen3.7-plus`、`qwen-plus`）。

## 关键参数

| 参数 | 适用接口 | 说明 |
| --- | --- | --- |
| `model` | 全部 | 百炼模型名，非 OpenAI 模型名 |
| `messages` | Chat / Vision / Batch Chat | 消息数组；Vision 的 `content` 为 `[{type:"text"...},{type:"image_url"...}]` |
| `input` | Responses / Embedding | Responses 支持字符串或 Chat 格式数组；Embedding 支持字符串或字符串数组 |
| `stream` / `stream_options={"include_usage":True}` | Chat / Vision | 流式输出，并在最后一个 chunk 返回 token 用量 |
| `enable_thinking` | Chat / Batch | `qwen4`、`qwen3.8/3.7/3.6/3.5` 系列**默认开启思考**；建议显式设置。JSONL 中须放在 `body` 顶层、与 `model` 同级，**不能放进 `extra_body`** |
| `previous_response_id` | Responses | 传入上一轮响应 ID，免手工拼接历史 |
| `conversation` | Responses + Conversations | 绑定会话，自动注入历史上下文 |
| `dimensions` / `encoding_format` | Embedding | 指定向量维度 / 编码格式（`float`） |
| `purpose` | File | `file-extract`（文档问答）、`batch`（批量输入）、`fine-tune`（调优数据集） |
| `input_file_id` / `endpoint` / `completion_window` | Batch 文件输入 | `endpoint` 必须与 JSONL 中 `url` 一致；`completion_window="24h"` |
| `items` / `metadata` | Conversations | 初始消息最多 20 条；metadata 最多 16 对，key ≤64 字符、value ≤512 字符 |
| SDK `timeout` | Batch Chat | 60–3600 秒，默认 3600 秒 |

## 使用方式

### Chat（OpenAI SDK）

```python
completion = client.chat.completions.create(
    model="qwen4-max",
    messages=[{"role": "system", "content": "You are a helpful assistant."},
              {"role": "user", "content": "你是谁？"}],
    stream=True,
    stream_options={"include_usage": True},
)
for chunk in completion:
    print(chunk.model_dump_json())
```

### Responses

```python
response = client.responses.create(model="qwen4-max", input="你能做些什么？")
print(response.output_text)
```

相较 Chat Completions 的差异：内置联网搜索、网页抓取、代码解释器、文搜图/图搜图等工具；输入可为纯字符串；通过 `previous_response_id` 简化上下文管理。响应 `output` 为数组，可能包含 `type:"reasoning"`（思考摘要）与 `type:"message"` 两类元素，`usage.output_tokens_details.reasoning_tokens` 单独统计思考 token。

### Vision

```python
messages=[{"role": "user", "content": [
    {"type": "text", "text": "这是什么"},
    {"type": "image_url", "image_url": {"url": "https://.../dog_and_girl.jpeg"}},
]}]
```

图片支持公网 URL 与 Base64（`data:image/jpeg;base64,...`）。

### Embedding

```python
completion = client.embeddings.create(
    model="text-embedding-v4",
    input="衣服的质量杠杠的……",
    dimensions=1024,
    encoding_format="float",
)
```

> **注意**：[OpenAI Embedding接口兼容](../../raw/model-api-reference/toolkits-and-frameworks/embedding-interfaces-compatible-with-openai.md) 示例注释写"`dimensions` 仅 text-embedding-v3 及 v4 支持"，但同文档模型表格显示 `qwen3.7-text-embedding` 与 `qwen3.7-text-embedding-flash` 同样支持多维度输出，该注释已过时。

### File + Batch（文件输入）

流程：上传 JSONL → 创建任务 → 轮询状态 → 下载结果/错误文件。

```python
file_object = client.files.create(file=Path("test_model.jsonl"), purpose="batch")
batch = client.batches.create(
    input_file_id=file_object.id,
    endpoint="/v1/chat/completions",   # 向量填 /v1/embeddings；测试模型填 /v1/chat/ds-test
    completion_window="24h",
)
batch = client.batches.retrieve(batch_id=batch.id)   # status / output_file_id / error_file_id
client.files.content(batch.output_file_id).write_to_file("result.jsonl")
```

JSONL 每行一个请求：

```json
{"custom_id":"1","method":"POST","url":"/v1/chat/completions","body":{"model":"qwen3-vl-plus","enable_thinking":false,"messages":[...]}}
```

- 文件 ID 可复用：内容不变时无需重复上传，`client.files.list(purpose="batch")` 可查询已上传文件。
- 上线前用 `batch-test-model` 做全链路验证：跳过推理直接返回固定成功响应，不产生推理费用。

### Batch Chat（同步长等待）

只改 `base_url` 即可从实时推理切到批量推理，调用方式与实时 API 完全一致：

```python
client = OpenAI(
    api_key=os.getenv("DASHSCOPE_API_KEY"),
    base_url="https://batch.dashscope.aliyuncs.com/compatible-mode/v1",
).with_options(timeout=1800.0)   # 最长 3600 秒
```

请求进入队列后连接保持，处理完成一次性返回完整结果；超过最长等待时间则断开并返回超时错误。Java / Node.js / Go 通过各自 SDK 的 `timeout` 配置，详见 [OpenAI兼容-Batch Chat](../../raw/model-api-reference/toolkits-and-frameworks/openai-compatible-batch-chat.md)。

### Conversations

```python
conversation = client.conversations.create(
    metadata={"topic": "demo"},
    items=[{"type": "message", "role": "system", "content": "……"}],
)
# 后续：client.conversations.retrieve / update / delete
```

- `items[].type` 仅支持 `message`；`role` 取 `user`/`assistant`/`system`/`developer`，`system` 与 `developer` 指令优先级高于 `user`。
- Update 接口的 `metadata` 会**完全覆盖**原有元数据。
- 响应 `created_at` 为**毫秒**级 Unix 时间戳（与 Chat/Responses 的秒级 `created`/`created_at` 不同）。

### LangChain / LangChain4j

| 语言 | OpenAI 兼容路径 | DashScope 原生路径 |
| --- | --- | --- |
| Python | `langchain_openai.ChatOpenAI`（`base_url` + `api_key`） | `langchain_community.chat_models.tongyi.ChatTongyi`（`dashscope_api_key`） |
| JavaScript | `@langchain/openai` 的 `ChatOpenAI`（`configuration.baseURL`） | `@langchain/community` 的 `ChatAlibabaTongyi`（`alibabaApiKey`） |
| Java | `dev.langchain4j:langchain4j-open-ai`，`OpenAiChatModel.builder().baseUrl(...)` | — |

- OpenAI 路径只覆盖兼容模式支持的模型；DashScope 路径支持**全部文本生成模型**，包括自行部署的模型。
- LangChain4j `1.0.0-beta3` 需 **Java 17+**，Java 11 编译会报 `Unsupported class file major version 61`。

> **注意**：[在LangChain中使用阿里云百炼](../../raw/model-api-reference/toolkits-and-frameworks/use-bailian-in-langchain.md) 的 JavaScript DashScope 示例存在代码缺陷：重复声明 `const qwenPlus`，并调用了未定义的 `qwenTurbo`，直接复制无法运行；同时其 `base_url` 仍为旧域名，建议按上文替换为业务空间专属域名。

## 限制与注意事项

**上下文与思考模式**
- Batch 场景下 `qwen4-max`、`qwen3.8/3.7/3.6/3.5` 主要型号单请求上下文最大 **256K**；`qwen3.5-omni-plus/flash` **不支持语音输出**。
- 思考模式默认开启会产生额外 reasoning token，直接抬高成本；批量任务务必显式设置 `enable_thinking`。

**文件配额（[OpenAI文件接口兼容](../../raw/model-api-reference/toolkits-and-frameworks/openai-file-interface.md)）**
- 存储空间：最多 **10,000 个文件**、总量 **100 GB**，暂无有效期限制；达到任一上限后上传失败，需删除文件释放配额。
- 单文件上限：`file-extract` **150 MB**（TXT/DOCX/PDF/XLSX/EPUB/MOBI/MD/CSV/JSON 及 BMP/PNG/JPG/GIF/PDF 扫描件）；`batch` **500 MB**（JSONL）；`fine-tune` **300 MB**（JSONL）。
- `file_id` 可用于 Qwen-Long 长文档问答、Qwen-Doc-Turbo 数据提取、批量推理输入。

**Batch 测试模型限制**
- `batch-test-model`：文件 ≤ **1 MB**、≤ **100 行**，最大并行任务 **2 个**。

**Embedding 兼容性坑**
- OpenAI 兼容接口**不支持稀疏向量**。对 `text-embedding-v4` 传 `output_type=sparse` 会返回 **HTTP 200 但 embedding 为空**（静默失败），需改用 DashScope 接口。
- 多模态 Embedding 模型不走兼容接口。

**Responses / Conversations 路径迁移**
- 旧路径 `/api/v2/apps/protocols/compatible-mode/v1/...` 需迁移到 `/compatible-mode/v1/...`。

> **注意**：旧路径状态描述不一致——[OpenAI Responses接口兼容](../../raw/model-api-reference/toolkits-and-frameworks/compatibility-with-openai-responses-api.md) 称旧版 responses 路径"**已经停止维护**、不再保证可用性"，而 [OpenAI Conversations接口兼容](../../raw/model-api-reference/toolkits-and-frameworks/openai-compatible-conversations.md) 称旧版 conversations 路径"**即将停止维护**"。无论哪种表述，都应立即使用新版路径。

**折扣口径**

> **注意**：[OpenAI兼容-Batch（文件输入）](../../raw/model-api-reference/toolkits-and-frameworks/batch-interfaces-compatible-with-openai.md) 将 50% 价格描述为 Batch 的固有定价，[OpenAI兼容-Batch Chat](../../raw/model-api-reference/toolkits-and-frameworks/openai-compatible-batch-chat.md) 则表述为"官网**限时** 5 折优惠"。成本测算前请以控制台计费页的实时价格为准，不要假定折扣长期有效。

**其他**
- Batch Chat **仅支持单个请求**；一次提交多请求请用文件输入方式。
- 各地域 API Key 不通用，切换 `base_url` 时必须同步更换 Key。
- 推荐将 API Key 写入环境变量 `DASHSCOPE_API_KEY`，避免硬编码泄露。
- 文档中的响应示例部分标注为"历史响应示例"（如 `qwen3.8-max`），仅用于说明字段结构，不代表当前模型的实际输出内容。

## 来源文档

- [工具包/框架](../../raw/model-api-reference/toolkits-and-frameworks.md) · [官网](https://help.aliyun.com/zh/model-studio/toolkits-and-frameworks)
- [OpenAI Responses接口兼容](../../raw/model-api-reference/toolkits-and-frameworks/compatibility-with-openai-responses-api.md) · [官网](https://help.aliyun.com/zh/model-studio/compatibility-with-openai-responses-api)
- [OpenAI Vision接口兼容](../../raw/model-api-reference/toolkits-and-frameworks/qwen-vl-compatible-with-openai.md) · [官网](https://help.aliyun.com/zh/model-studio/qwen-vl-compatible-with-openai)
- [OpenAI Chat接口兼容](../../raw/model-api-reference/toolkits-and-frameworks/compatibility-of-openai-with-dashscope.md) · [官网](https://help.aliyun.com/zh/model-studio/compatibility-of-openai-with-dashscope)
- [OpenAI兼容-Batch（文件输入）](../../raw/model-api-reference/toolkits-and-frameworks/batch-interfaces-compatible-with-openai.md) · [官网](https://help.aliyun.com/zh/model-studio/batch-interfaces-compatible-with-openai)
- [OpenAI兼容-Batch Chat](../../raw/model-api-reference/toolkits-and-frameworks/openai-compatible-batch-chat.md) · [官网](https://help.aliyun.com/zh/model-studio/openai-compatible-batch-chat)
- [OpenAI Embedding接口兼容](../../raw/model-api-reference/toolkits-and-frameworks/embedding-interfaces-compatible-with-openai.md) · [官网](https://help.aliyun.com/zh/model-studio/embedding-interfaces-compatible-with-openai)
- [OpenAI Conversations接口兼容](../../raw/model-api-reference/toolkits-and-frameworks/openai-compatible-conversations.md) · [官网](https://help.aliyun.com/zh/model-studio/openai-compatible-conversations)
- [在LangChain中使用阿里云百炼](../../raw/model-api-reference/toolkits-and-frameworks/use-bailian-in-langchain.md) · [官网](https://help.aliyun.com/zh/model-studio/use-bailian-in-langchain)
- [OpenAI文件接口兼容](../../raw/model-api-reference/toolkits-and-frameworks/openai-file-interface.md) · [官网](https://help.aliyun.com/zh/model-studio/openai-file-interface)


