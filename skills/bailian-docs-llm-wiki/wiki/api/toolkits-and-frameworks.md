# toolkits and frameworks

阿里云百炼提供一套与 OpenAI 协议兼容的接口（Chat Completions、Responses、Conversations、Vision、Embeddings、Files、Batch），以及 LangChain / LangChain4j 等主流框架的接入方式。开发者只需替换 `api_key`、`base_url` 和 `model` 三个参数，即可将现有 OpenAI 代码迁移到百炼；需要 DashScope 独有能力（如 Qwen-Audio、多模态向量、稀疏向量）时则必须走 DashScope 原生协议。本页汇总各兼容接口的适用范围、关键参数、调用方式与已知限制。

## 接口与框架总览

| 能力 | 路径（相对 `base_url`） | 说明文档 |
| --- | --- | --- |
| Chat Completions | `/chat/completions` | [OpenAI Chat接口兼容](../../raw/model-api-reference/toolkits-and-frameworks/compatibility-of-openai-with-dashscope.md) |
| Responses（Agent 原生） | `/responses` | [OpenAI Responses接口兼容](../../raw/model-api-reference/toolkits-and-frameworks/compatibility-with-openai-responses-api.md) |
| Conversations（会话持久化） | `/conversations` | [OpenAI Conversations接口兼容](../../raw/model-api-reference/toolkits-and-frameworks/openai-compatible-conversations.md) |
| Vision（图像理解） | `/chat/completions` | [OpenAI Vision接口兼容](../../raw/model-api-reference/toolkits-and-frameworks/qwen-vl-compatible-with-openai.md) |
| Embeddings | `/embeddings` | [OpenAI Embedding接口兼容](../../raw/model-api-reference/toolkits-and-frameworks/embedding-interfaces-compatible-with-openai.md) |
| Files | `/files` | [OpenAI文件接口兼容](../../raw/model-api-reference/toolkits-and-frameworks/openai-file-interface.md) |
| Batch（文件输入，异步） | `/batches` | [OpenAI兼容-Batch（文件输入）](../../raw/model-api-reference/toolkits-and-frameworks/batch-interfaces-compatible-with-openai.md) |
| Batch Chat（单请求，同步） | `batch.dashscope.aliyuncs.com` 下的 `/chat/completions` | [OpenAI兼容-Batch Chat](../../raw/model-api-reference/toolkits-and-frameworks/openai-compatible-batch-chat.md) |
| LangChain / LangChain4j | 复用 OpenAI 兼容或 DashScope 通道 | [在LangChain中使用阿里云百炼](../../raw/model-api-reference/toolkits-and-frameworks/use-bailian-in-langchain.md) |

## 服务地址与鉴权

### BASE_URL

业务空间专属域名格式：`https://{WorkspaceId}.<region>.maas.aliyuncs.com/compatible-mode/v1`，`{WorkspaceId}` 在控制台**业务空间详情**页查看。

| 地域 | region 片段 | Chat | Responses |
| --- | --- | --- | --- |
| 华北2（北京） | `cn-beijing` | ✅ | ✅ |
| 新加坡 | `ap-southeast-1` | ✅ | ✅ |
| 美国（弗吉尼亚） | `us-east-1` | ✅ | ✅ |
| 日本（东京） | `ap-northeast-1` | ✅ | ✅ |
| 德国（法兰克福） | `eu-central-1` | 文档未列出 | ✅ |
| 中国香港 | `cn-hongkong` | 文档未列出 | ✅ |

> **注意**：[OpenAI Chat接口兼容](../../raw/model-api-reference/toolkits-and-frameworks/compatibility-of-openai-with-dashscope.md) 只列出北京、弗吉尼亚、新加坡、东京四个地域，而 Responses 文档额外列出法兰克福与中国香港。地域可用性以控制台模型市场为准。

> **注意**：Files、Batch（文件输入）与 LangChain 文档中的示例仍使用旧域名 `https://dashscope.aliyuncs.com/compatible-mode/v1`（新加坡 `dashscope-intl`）。旧域名仍可用，但官方建议迁移到业务空间专属域名以获得更好的性能与稳定性；Batch Chat 目前仅给出 `https://batch.dashscope.aliyuncs.com/compatible-mode/v1`，未提供专属域名版本。

### API Key

- 建议配置到环境变量 `DASHSCOPE_API_KEY`，避免硬编码。
- **API Key 按地域绑定**：用北京 Key 调用弗吉尼亚 endpoint 会返回 HTTP 401，`code=invalid_api_key`、`message=Incorrect API key provided`。这表示地域不匹配，而非 Key 失效。
- 排查 404/401/403/连接失败时，依次核对：endpoint 地域、Key 所属地域、`base_url` 是否带 `/compatible-mode/v1`、模型是否在该地域上线。

## 支持的模型

- **Chat Completions**：Qwen 大语言模型（商业版/开源版）、Qwen-VL、Qwen-Coder、Qwen-Omni、Qwen-Math，以及 DeepSeek、Kimi、GLM、MiniMax 等三方模型。三方直供模型**仅中国站华北2（北京）可用**，且需先在控制台模型卡片上「立即开通」并确认授权。
- **Responses**：`qwen4-max`、`qwen4-35b-a3b`、`qwen3.8-*`、`qwen3.7-*`、`qwen3.6-*`、`qwen3.5-*` 系列，以及 `deepseek-v4.*`、`glm-5.3/5.2`、`kimi-k3` 等。列表外的百炼直供文本模型仅有基础兼容能力，内置工具等 Agent 能力受限。
- **Vision**：Qwen-VL、QVQ、Qwen-OCR（各地域支持范围不同）。
- **Embeddings**：`qwen3.7-text-embedding`、`qwen3.7-text-embedding-flash`、`text-embedding-v1~v4`。
- **Files**：文件 ID 可用于 Qwen-Long 长文档问答、Qwen-Doc-Turbo 数据提取、Batch 输入文件、模型调优数据集。
- **Batch**：文本生成（Max/Plus/Flash/Long/开源）、图像视频理解、`qwen-vl-ocr`、`qwen3.5-omni-plus`、向量模型；新加坡地域支持范围明显更小。

**不支持 OpenAI 兼容协议**：Qwen-Audio（仅 DashScope）、多模态 Embedding（`qwen3-vl-embedding`、`tongyi-embedding-vision` 系列）。

## 关键参数

| 参数 | 适用接口 | 说明 |
| --- | --- | --- |
| `model` | 全部 | 模型名，需与地域可用列表匹配 |
| `stream` / `stream_options={"include_usage": true}` | Chat / Vision | 流式输出； usage 在最后一个 chunk（`choices` 为空数组）中返回 |
| `tools` / `tool_choice` | Chat / Responses | Function Call；Responses 另有内置联网搜索、网页抓取、代码解释器、文搜图、图搜图 |
| `input` | Responses | 支持字符串或 Chat 格式消息数组 |
| `previous_response_id` | Responses | 传上一轮响应的**顶层 `id`**（UUID/`resp_xxx`），不是 `output[].id`（`msg_xxx`）；有效期 **7 天** |
| `items` / `metadata` | Conversations | `items` 最多 20 条，`type` 仅支持 `message`；`metadata` 最多 16 对，key ≤64 字符、value ≤512 字符，update 为**全量覆盖** |
| `dimensions` / `encoding_format` | Embeddings | 维度可选值随模型不同（如 v4 支持 2048~64） |
| `purpose` | Files | `file-extract` / `batch` / `fine-tune` |
| `input_file_id` / `endpoint` / `completion_window` | Batch | `endpoint` 必须与 JSONL 中每行的 `url` 一致：普通模型 `/v1/chat/completions`、向量 `/v1/embeddings`、测试模型 `/v1/chat/ds-test` |
| `enable_thinking` | Batch | qwen4/3.8/3.7/3.6/3.5 系列**默认开启思考**；在 JSONL 中须为 `body` 顶层参数，与 `model` 同级，**不能放进 `extra_body`** |
| 客户端 `timeout` | Batch Chat | 默认 3600 秒，可设 60–3600 秒 |

> **注意**：Embedding 文档代码注释写「`dimensions` 仅 text-embedding-v3 及 v4 支持」，但同页模型表格中 `qwen3.7-text-embedding` 系列也列出了多档可选维度。以模型表格与控制台为准，该注释疑为过时描述。

## 使用方式

### Chat Completions（流式 + usage）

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
    stream_options={"include_usage": True},
)
for chunk in completion:
    print(chunk.model_dump_json())
```

Vision 调用只需把 `content` 换成结构化数组（`{"type":"text"}` + `{"type":"image_url"}`），模型换为 `qwen3-vl-plus` 等；图片支持 URL 与 Base64。**QVQ 模型仅支持流式输出。**

### Responses + Conversations

```python
resp = client.responses.create(model="qwen4-max", input="你能做些什么？")
print(resp.output_text)

# 上下文延续：二选一
client.responses.create(model="qwen4-max", input="继续", previous_response_id=resp.id)

conv = client.conversations.create(metadata={"topic": "demo"}, items=[...])
```

Responses 返回体的 `output` 数组可能同时包含 `reasoning`（含 `summary_text`）与 `message`（含 `output_text`）；`usage.output_tokens_details.reasoning_tokens` 单独统计思考 token。

### Embeddings

```python
completion = client.embeddings.create(
    model="text-embedding-v4",
    input="衣服的质量杠杠的……",
    dimensions=1024,
    encoding_format="float",
)
```

> **注意**：[OpenAI 兼容接口](../concepts/openai-compatible-api.md)不支持稀疏向量。传入 `output_type=sparse` 会返回 **HTTP 200 但 embedding 为空**（静默失败），需要稀疏向量请改用 DashScope 接口。

### Batch：两种形态

**Batch Chat（同步、单请求）**——只改 `base_url` 即可从实时推理切到批量，成本约为实时调用的 50%：

```python
client = OpenAI(
    api_key=os.getenv("DASHSCOPE_API_KEY"),
    base_url="https://batch.dashscope.aliyuncs.com/compatible-mode/v1",
).with_options(timeout=1800.0)
```

请求排队期间连接保持，处理完一次性返回；超过最长等待时间则断开并返回超时错误。

**Batch File（异步、多请求）**——上传 JSONL → 创建任务 → 轮询 → 下载结果：

```python
f = client.files.create(file=Path("test_model.jsonl"), purpose="batch")
batch = client.batches.create(input_file_id=f.id, endpoint="/v1/chat/ds-test", completion_window="24h")
# 轮询 batch.status 直到 completed / failed / expired / cancelled
# 成功后下载 batch.output_file_id，失败明细在 batch.error_file_id
```

上线前建议用 `batch-test-model` 做全链路验证：跳过真实推理、返回固定成功响应、不产生推理费用。文件 ID 可复用，`client.files.list(purpose="batch")` 可查询已上传文件。

### LangChain / LangChain4j

| 通道 | Python | JavaScript | Java |
| --- | --- | --- | --- |
| OpenAI 兼容 | `langchain_openai.ChatOpenAI`（`base_url` 指向 compatible-mode） | `@langchain/openai` 的 `ChatOpenAI`（`configuration.baseURL`） | `langchain4j-open-ai` / `langchain4j-open-ai-spring-boot-starter` |
| DashScope | `langchain_community.chat_models.tongyi.ChatTongyi` | `@langchain/community` 的 `ChatAlibabaTongyi` | — |

OpenAI 通道只覆盖兼容模型列表；DashScope 通道支持全部文本生成模型，也支持部署后的自定义模型。Spring Boot 可用 `langchain4j.open-ai.chat-model.{api-key,model-name,base-url}` 配置。

> **注意**：LangChain4j `1.0.0-beta3` 需要 **Java 17+**，在 Java 11 下编译会报 `Unsupported class file major version 61`。

## 限制与注意事项

**文件与存储配额**（详见 [OpenAI文件接口兼容](../../raw/model-api-reference/toolkits-and-frameworks/openai-file-interface.md)）

| 项目 | 上限 |
| --- | --- |
| 存储空间 | 10000 个文件 / 总计 100 GB，暂无有效期限制 |
| `file-extract` 单文件 | 150 MB（TXT/DOCX/PDF/XLSX/EPUB/MOBI/MD/CSV/JSON、BMP/PNG/JPG/GIF、PDF 扫描件） |
| `batch` 单文件 | 500 MB，必须为 JSONL |
| `fine-tune` 单文件 | 300 MB，必须为 JSONL |

达到数量或容量任一上限后上传会失败，需先删除无用文件。

**Batch 相关**

- Batch 场景下 qwen4 / qwen3.8 / qwen3.7 / qwen3.6 / qwen3.5 系列单请求上下文最大 **256K**；`qwen3.5-omni-plus`、`qwen3.5-omni-flash` **不支持语音输出**。
- 默认开启思考模式会增加 token 成本，混合思考模型建议显式设置 `enable_thinking`。
- `batch-test-model` 限制：文件 ≤1 MB、≤100 行，最大并行任务 2 个。
- Batch Chat 仅支持提交单个请求；多请求请走文件输入方式。

**协议路径迁移**

> **注意**：Responses 的旧路径 `/api/v2/apps/protocols/compatible-mode/v1/responses` **已停止维护**，不再保证可用性；Conversations 的对应旧路径**即将停止维护**。两者均应迁移到 `/compatible-mode/v1/...`。

**其他**

- 各地域模型可用性与三方直供模型开通状态以控制台为准；跨地域调用务必同步更换 API Key。
- 文档中的响应示例部分标注为 `qwen3.8-max` 的历史返回，仅用于说明字段结构，实际字段以所用模型

## 来源文档

- [OpenAI Chat接口兼容](../../raw/model-api-reference/toolkits-and-frameworks/compatibility-of-openai-with-dashscope.md)
- [OpenAI Responses接口兼容](../../raw/model-api-reference/toolkits-and-frameworks/compatibility-with-openai-responses-api.md)
- [OpenAI Vision接口兼容](../../raw/model-api-reference/toolkits-and-frameworks/qwen-vl-compatible-with-openai.md)
- [OpenAI文件接口兼容](../../raw/model-api-reference/toolkits-and-frameworks/openai-file-interface.md)
- [OpenAI兼容-Batch（文件输入）](../../raw/model-api-reference/toolkits-and-frameworks/batch-interfaces-compatible-with-openai.md)
- [OpenAI兼容-Batch Chat](../../raw/model-api-reference/toolkits-and-frameworks/openai-compatible-batch-chat.md)
- [OpenAI Embedding接口兼容](../../raw/model-api-reference/toolkits-and-frameworks/embedding-interfaces-compatible-with-openai.md)
- [OpenAI Conversations接口兼容](../../raw/model-api-reference/toolkits-and-frameworks/openai-compatible-conversations.md)
- [在LangChain中使用阿里云百炼](../../raw/model-api-reference/toolkits-and-frameworks/use-bailian-in-langchain.md)


