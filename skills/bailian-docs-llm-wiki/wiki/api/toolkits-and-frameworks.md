# toolkits and frameworks

百炼提供一组与 OpenAI 接口规范兼容的 API（Chat、Responses、Vision、Embedding、File、Batch、Conversations），以及对 LangChain / LangChain4j 的集成支持。开发者只需替换 `api_key`、`base_url` 和 `model` 三个参数，即可将现有 OpenAI 代码迁移到百炼；需要 DashScope 独有能力（如 Qwen-Audio、稀疏向量）时则改用 DashScope 协议或 `ChatTongyi`。本页汇总各接口的适用范围、关键参数与限制，详细字段说明见 [工具包/框架](../../raw/model-api-reference/toolkits-and-frameworks.md) 下的各子文档。

## 接口一览

| 接口 | 路径（相对 base_url） | 主要用途 |
| --- | --- | --- |
| Chat Completions | `/chat/completions` | 文本对话、工具调用、[流式输出](../concepts/streaming-output.md) |
| Responses | `/responses` | Agent 原生能力、内置工具、上下文托管 |
| Vision | `/chat/completions`（多模态 content） | 图像/视频理解、OCR |
| Embeddings | `/embeddings` | 文本向量化 |
| Files | `/files` | 文档问答输入、Batch 输入、调优数据集 |
| Batch（文件输入） | `/batches` | 异步大批量推理，费用为实时调用 50% |
| Batch Chat | `/chat/completions`（batch 域名） | 单请求同步批量推理，限时 5 折 |
| Conversations | `/conversations` | 服务端会话存储，配合 Responses 使用 |

## 服务地址与鉴权

### BASE_URL

推荐使用业务空间专属域名（性能与稳定性更好），`{WorkspaceId}` 在控制台**业务空间详情**页查看：

```http
北京：      https://{WorkspaceId}.cn-beijing.maas.aliyuncs.com/compatible-mode/v1
新加坡：    https://{WorkspaceId}.ap-southeast-1.maas.aliyuncs.com/compatible-mode/v1
东京：      https://{WorkspaceId}.ap-northeast-1.maas.aliyuncs.com/compatible-mode/v1
弗吉尼亚：  https://{WorkspaceId}.us-east-1.maas.aliyuncs.com/compatible-mode/v1
法兰克福：  https://{WorkspaceId}.eu-central-1.maas.aliyuncs.com/compatible-mode/v1   # 仅 Responses
中国香港：  https://{WorkspaceId}.cn-hongkong.maas.aliyuncs.com/compatible-mode/v1     # 仅 Responses
```

HTTP 直调时在 base_url 后拼接具体资源路径，例如 `POST .../compatible-mode/v1/chat/completions`。旧域名 `https://dashscope.aliyuncs.com`（北京）、`https://dashscope-intl.aliyuncs.com`（新加坡）仍可用。

> **注意**：各文档列出的地域不一致——[OpenAI Chat接口兼容](../../raw/model-api-reference/toolkits-and-frameworks/compatibility-of-openai-with-dashscope.md) 列出北京/弗吉尼亚/新加坡/东京四地，而 [OpenAI Responses接口兼容](../../raw/model-api-reference/toolkits-and-frameworks/compatibility-with-openai-responses-api.md) 额外提供法兰克福与中国香港。以所调用接口文档中的 endpoint 列表为准，不要跨接口套用地域。

### API Key 与地域绑定

API Key 按地域创建、按地域生效。用北京 Key 调用弗吉尼亚 endpoint 会返回 HTTP 401，`code=invalid_api_key`、`message=Incorrect API key provided`——这表示地域不匹配，而非 Key 失效。遇到 404/401/403 或连接失败时，依次核对：endpoint 地域 → Key 所属地域 → `{WorkspaceId}` 是否替换 → 模型是否在该地域上线。

建议将 Key 写入环境变量 `DASHSCOPE_API_KEY`，避免硬编码。

## 支持的模型

- **Chat**：Qwen 大语言模型（商业版/开源版）、Qwen-VL、Qwen-Coder、Qwen-Omni、Qwen-Math，以及 DeepSeek、Kimi、GLM、MiniMax。三方直供模型仅在华北2（北京）可用，且需先在控制台开通对应服务（搜索模型 → 模型卡片 → 立即开通 → 确认授权）。
- **Vision**：Qwen-VL、QVQ、Qwen-OCR。各地域可用模型有差异，以控制台模型市场为准。
- **Responses**：qwen4-max、qwen4-35b-a3b、qwen3.8/3.7/3.6/3.5 系列 max/plus/flash、qwen3.8-omni-flash、部分开源规格，以及 deepseek-v4.x、glm-5.x、kimi-k3。非列表内的百炼直供文本模型仅有基础兼容能力，Agent/内置工具受限。
- **Embedding**：qwen3.7-text-embedding(-flash)、text-embedding-v4/v3/v2/v1。
- **Batch**：文本、多模态、向量模型均支持，北京地域覆盖最广（含 qwen-long、qwen-vl-ocr、qwen3.5-omni-plus、全部 embedding 模型）；新加坡仅少量 max/plus 模型。

**不支持 OpenAI 兼容协议的场景**：Qwen-Audio（仅 DashScope）、多模态 Embedding（qwen3-vl-embedding、tongyi-embedding-vision 系列）、`output_type=sparse` 稀疏向量。

## 关键参数

| 参数 | 适用接口 | 说明 |
| --- | --- | --- |
| `model` | 全部 | 模型名，需在目标地域已上线 |
| `messages` / `input` | Chat / Responses | Responses 支持直接传字符串，也兼容消息数组 |
| `stream`、`stream_options={"include_usage": true}` | Chat、Vision | [流式输出](../concepts/streaming-output.md)并在最后一个 chunk 返回 token 用量 |
| `previous_response_id` | Responses | 传入上一轮响应 ID，免手工拼接历史 |
| `conversation` | Responses + Conversations | 由服务端自动注入会话历史 |
| `enable_thinking` | Chat、Batch | qwen4/3.8/3.7/3.6/3.5 系列默认开启思考；建议显式设置 `true`/`false` 控制成本 |
| `dimensions`、`encoding_format` | Embeddings | `dimensions` 仅 text-embedding-v3/v4 及 qwen3.7 系列支持 |
| `purpose` | Files | `file-extract` / `batch` / `fine-tune` |
| `input_file_id`、`endpoint`、`completion_window` | Batch | `endpoint` 必须与 JSONL 中每行的 `url` 一致 |
| `items`、`metadata` | Conversations | 初始消息最多 20 条；metadata 最多 16 对，key ≤64 字符、value ≤512 字符 |

> **注意**：在 Batch 的 JSONL 请求体中，`enable_thinking` 是 `body` 的顶层参数，必须与 `model` 同级，**不能**放进 `extra_body`；这与实时 SDK 调用的写法不同。

## 使用方式

### OpenAI SDK（Chat）

```bash
pip install -U openai
```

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

Vision 调用沿用同一方法，把 `content` 换成 `[{"type":"text",...},{"type":"image_url","image_url":{"url":...}}]` 结构，示例见 [OpenAI Vision接口兼容](../../raw/model-api-reference/toolkits-and-frameworks/qwen-vl-compatible-with-openai.md)。QVQ 模型仅支持[流式输出](../concepts/streaming-output.md)。

### Responses

```python
response = client.responses.create(model="qwen4-max", input="你能做些什么？")
print(response.output_text)
```

内置联网搜索、网页抓取、代码解释器、文搜图/图搜图等工具；输出中可能包含 `type=reasoning` 的 summary 项，`usage.output_tokens_details.reasoning_tokens` 计入计费。Node.js、curl 用法同构。

### Embedding

```python
completion = client.embeddings.create(
    model="text-embedding-v4",
    input="衣服的质量杠杠的",
    dimensions=1024,
    encoding_format="float",
)
```

各模型的维度、最大行数与单行 Token 上限差异较大（如 qwen3.7-text-embedding 支持 20 行 × 128K Token，text-embedding-v3/v4 为 10 行 × 8192 Token），批量拼 input 前先查 [OpenAI Embedding接口兼容](../../raw/model-api-reference/toolkits-and-frameworks/embedding-interfaces-compatible-with-openai.md) 中的规格表。

### Files + Batch（文件输入）

标准流程：上传 JSONL → 创建任务 → 轮询状态 → 下载结果/错误文件。

```python
file = client.files.create(file=Path("input.jsonl"), purpose="batch")
batch = client.batches.create(
    input_file_id=file.id,
    endpoint="/v1/chat/completions",   # 向量模型用 /v1/embeddings
    completion_window="24h",
)
# client.batches.retrieve(batch.id) → status / output_file_id / error_file_id
# client.files.content(output_file_id).write_to_file("result.jsonl")
```

JSONL 每行形如 `{"custom_id":"1","method":"POST","url":"/v1/chat/completions","body":{...}}`。文件 ID 可复用，`client.files.list(purpose="batch")` 可查询已上传文件。上线前建议用测试模型 `batch-test-model`（`url` 填 `/v1/chat/ds-test`）跑通链路：跳过真实推理、不计费，但文件 ≤1 MB、≤100 行，最多 2 个并行任务。完整流程见 [OpenAI兼容-Batch（文件输入）](../../raw/model-api-reference/toolkits-and-frameworks/batch-interfaces-compatible-with-openai.md)。

### Batch Chat（单请求同步批量）

只改 base_url 即可从实时切到批量，调用写法与实时 API 完全一致：

```python
client = OpenAI(
    api_key=os.getenv("DASHSCOPE_API_KEY"),
    base_url="https://batch.dashscope.aliyuncs.com/compatible-mode/v1",
).with_options(timeout=1800.0)   # 60–3600 秒，默认 3600
```

请求排队期间保持连接，完成后一次性返回；超时则断开并返回超时错误。仅支持单个请求，多请求请走文件输入方式，详见 [OpenAI兼容-Batch Chat](../../raw/model-api-reference/toolkits-and-frameworks/openai-compatible-batch-chat.md)。

### Conversations

`client.conversations.create(items=[...], metadata={...})` 创建会话，`retrieve` / `update`（POST 同路径，metadata 全量覆盖）管理会话，配合 Responses 实现跨设备上下文延续。目前提供北京与新加坡 endpoint，参考 [OpenAI Conversations接口兼容](../../raw/model-api-reference/toolkits-and-frameworks/openai-compatible-conversations.md)。

### LangChain / LangChain4j

两条集成路径，能力范围不同：

| 方式 | 依赖 | 覆盖模型 |
| --- | --- | --- |
| `ChatOpenAI`（langchain_openai / @langchain/openai / langchain4j-open-ai） | 走 OpenAI 兼容端点 | 仅 OpenAI 兼容列表内模型 |
| `ChatTongyi`（langchain-community + dashscope / @langchain/community） | 走 DashScope 协议 | 全部文本生成模型，含已部署的自定义模型 |

```python
from langchain_openai import ChatOpenAI
llm = ChatOpenAI(api_key=os.getenv("DASHSCOPE_API_KEY"),
                 base_url="https://{WorkspaceId}.cn-beijing.maas.aliyuncs.com/compatible-mode/v1",
                 model="qwen-plus")
```

Java 侧使用 LangChain4j（Plain Java 或 Spring Boot），注意 `1.0.0-beta3` 要求 **Java 17+**，Java 11 编译会报 `Unsupported class file major version 61`。多语言示例见 [在LangChain中使用阿里云百炼](../../raw/model-api-reference/toolkits-and-frameworks/use-bailian-in-langchain.md)。

## 限制与注意事项

**容量与配额**

- 文件存储：最多 10000 个文件、总量 ≤100 GB，无有效期；达上限后上传失败，需先删除释放配额。
- 单文件大小：`file-extract` ≤150 MB（TXT/DOCX/PDF/XLSX/EPUB/MOBI/MD/CSV/JSON 及图片、PDF 扫描件）；`batch` ≤500 MB（JSONL）；`fine-tune` ≤300 MB（JSONL）。
- Batch 场景下 qwen4/3.8/3.7/3.6/3.5 系列单次请求上下文最大 256K Token；`qwen3.5-omni-plus`/`-flash` 在 Batch 下不支持语音输出。
- Batch Chat 等待时间 60–3600 秒，默认 3600 秒。

**易踩的坑**

- 思考模式默认开启会显著增加 output tokens，成本敏感场景显式关闭 `enable_thinking`。
- [OpenAI 兼容接口](../concepts/openai-compatible-interface.md)传 `output_type=sparse` 会返回 HTTP 200 但 embedding 为空，属静默失败，需改用 DashScope 接口。
- Batch 任务的 `endpoint` 与 JSONL 行内 `url` 不一致会导致任务失败。
- 各地域模型清单不同，切换地域时 API Key 必须同步更换。

> **注意**：Responses 与 Conversations 的旧路径 `/api/v2/apps/protocols/compatible-mode/v1/...` 已停止维护（Conversations 文档表述为"即将停止维护"），统一迁移到 `/compatible-mode/v1/responses`、`/compatible-mode/v1/conversations`。

> **注意**：域名口径在各文档间尚未统一——Chat/Vision/Responses/Embedding/Conversations 已改用 `{WorkspaceId}.<region>.maas.aliyuncs.com`，而 [OpenAI文件接口兼容](../../raw/model-api-reference/toolkits-and-frameworks/openai-file-interface.md)、Batch（文件输入）与 LangChain 文档示例仍使用 `dashscope.aliyuncs.com` / `dashscope-intl.aliyuncs.com`。旧域名当前仍可正常使用，新接入建议直接用专属域名；Batch Chat 目前只提供 `batch.dashscope.aliyuncs.com`，不要替换为专属域名。

> **注意**：Chat 文档正文示例已使用 `qwen4-max`，但响应示例仍标注为 `qwen3.8-max` 的历史返回，仅用于说明字段结构，不代表当前模型的实际输出内容。

## 来源文档

- [工具包/框架](../../raw/model-api-reference/toolkits-and-frameworks.md) · [官网](https://help.aliyun.com/zh/model-studio/toolkits-and-frameworks)
- [OpenAI Chat接口兼容](../../raw/model-api-reference/toolkits-and-frameworks/compatibility-of-openai-with-dashscope.md) · [官网](https://help.aliyun.com/zh/model-studio/compatibility-of-openai-with-dashscope)
- [OpenAI Vision接口兼容](../../raw/model-api-reference/toolkits-and-frameworks/qwen-vl-compatible-with-openai.md) · [官网](https://help.aliyun.com/zh/model-studio/qwen-vl-compatible-with-openai)
- [OpenAI Responses接口兼容](../../raw/model-api-reference/toolkits-and-frameworks/compatibility-with-openai-responses-api.md) · [官网](https://help.aliyun.com/zh/model-studio/compatibility-with-openai-responses-api)
- [OpenAI兼容-Batch Chat](../../raw/model-api-reference/toolkits-and-frameworks/openai-compatible-batch-chat.md) · [官网](https://help.aliyun.com/zh/model-studio/openai-compatible-batch-chat)
- [OpenAI文件接口兼容](../../raw/model-api-reference/toolkits-and-frameworks/openai-file-interface.md) · [官网](https://help.aliyun.com/zh/model-studio/openai-file-interface)
- [OpenAI兼容-Batch（文件输入）](../../raw/model-api-reference/toolkits-and-frameworks/batch-interfaces-compatible-with-openai.md) · [官网](https://help.aliyun.com/zh/model-studio/batch-interfaces-compatible-with-openai)
- [OpenAI Embedding接口兼容](../../raw/model-api-reference/toolkits-and-frameworks/embedding-interfaces-compatible-with-openai.md) · [官网](https://help.aliyun.com/zh/model-studio/embedding-interfaces-compatible-with-openai)
- [OpenAI Conversations接口兼容](../../raw/model-api-reference/toolkits-and-frameworks/openai-compatible-conversations.md) · [官网](https://help.aliyun.com/zh/model-studio/openai-compatible-conversations)
- [在LangChain中使用阿里云百炼](../../raw/model-api-reference/toolkits-and-frameworks/use-bailian-in-langchain.md) · [官网](https://help.aliyun.com/zh/model-studio/use-bailian-in-langchain)



