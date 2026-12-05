# toolkits and frameworks

百炼提供一组与 OpenAI 接口规范兼容的 API（Chat、Responses、Vision、File、Batch、Embedding、Conversations），以及对 LangChain / LangChain4j 的集成支持。开发者只需替换 `api_key`、`base_url` 和 `model` 三个参数，即可将现有 OpenAI 代码迁移到百炼；需要 DashScope 独有能力（如 Qwen-Audio、稀疏向量）时则改用原生协议或 `ChatTongyi`。完整入口清单见 [工具包/框架](../../raw/model-api-reference/toolkits-and-frameworks.md)。

## 接口能力总览

| 接口 | HTTP 路径（相对 base_url） | 主要用途 |
| --- | --- | --- |
| Chat Completions | `/chat/completions` | 文本对话、Function Calling、流式输出 |
| Responses | `/responses` | Agent 原生能力：内置工具、字符串输入、`previous_response_id` 续接 |
| Vision | `/chat/completions`（多模态 content） | 图像/视频理解、OCR |
| File | `/files` | 上传文档、Batch 输入文件、调优数据集 |
| Batch（文件输入） | `/batches` | 异步批量任务，费用为实时调用 50% |
| Batch Chat | `batch.dashscope.aliyuncs.com` + `/chat/completions` | 单请求同步批量推理，限时 5 折 |
| Embedding | `/embeddings` | 文本向量化 |
| Conversations | `/conversations` | 服务端会话存储，配合 Responses 自动注入上下文 |

## 服务地址与鉴权

### base_url

推荐使用业务空间专属域名，`{WorkspaceId}` 在控制台「业务空间详情」页查看：

```text
北京：      https://{WorkspaceId}.cn-beijing.maas.aliyuncs.com/compatible-mode/v1
新加坡：    https://{WorkspaceId}.ap-southeast-1.maas.aliyuncs.com/compatible-mode/v1
弗吉尼亚：  https://{WorkspaceId}.us-east-1.maas.aliyuncs.com/compatible-mode/v1
东京：      https://{WorkspaceId}.ap-northeast-1.maas.aliyuncs.com/compatible-mode/v1
法兰克福：  https://{WorkspaceId}.eu-central-1.maas.aliyuncs.com/compatible-mode/v1   # Responses
中国香港：  https://{WorkspaceId}.cn-hongkong.maas.aliyuncs.com/compatible-mode/v1     # Responses
```

旧域名 `https://dashscope.aliyuncs.com/compatible-mode/v1`（北京）与 `https://dashscope-intl.aliyuncs.com/compatible-mode/v1`（新加坡）仍可用，但官方建议迁移。各地域覆盖范围不一致：Chat/Vision 文档列出北京、新加坡、弗吉尼亚、东京四地，[OpenAI Responses接口兼容](../../raw/model-api-reference/toolkits-and-frameworks/compatibility-with-openai-responses-api.md) 额外提供法兰克福与中国香港，Conversations 目前仅北京与新加坡。

> **注意**：Responses 与 Conversations 的旧版路径 `/api/v2/apps/protocols/compatible-mode/v1/...` 已停止维护（Conversations 标注为「即将停止维护」），请统一迁移到 `/compatible-mode/v1/responses`、`/compatible-mode/v1/conversations`。

### API Key

- API Key **按地域绑定**：调用某地域 endpoint 必须使用该地域创建的 Key。跨地域调用返回 HTTP 401、`invalid_api_key`、`Incorrect API key provided`，这不代表 Key 失效或权限不足。
- 推荐通过环境变量 `DASHSCOPE_API_KEY` 注入，避免硬编码泄露。
- 遇到 404 / 401 / 403 / 连接失败时，依次核对：endpoint 地域、Key 所属地域、`base_url` 是否带 `/compatible-mode/v1`、模型名是否在该地域上线。

## 支持的模型

- **Chat**：Qwen 商业版与开源版、Qwen-VL、Qwen-Coder、Qwen-Omni、Qwen-Math，以及 DeepSeek、Kimi、GLM、MiniMax。三方直供模型仅在华北2（北京）可用，且需先在控制台开通对应服务（搜索模型 → 模型卡片 → 立即开通 → 确认授权）。详见 [OpenAI Chat接口兼容](../../raw/model-api-reference/toolkits-and-frameworks/compatibility-of-openai-with-dashscope.md)。
- **Responses**：qwen4-max、qwen4-35b-a3b、qwen3.8/3.7/3.6/3.5 系列（max/plus/flash/omni）、deepseek-v4 系列、glm-5.x、kimi-k3 等。列表外的百炼直供文本模型仅有基础兼容能力，内置工具等 Agent 能力受限。
- **Vision**：Qwen-VL、QVQ、Qwen-OCR，各地域可用模型有差异，以控制台模型市场为准。
- **Embedding**：qwen3.7-text-embedding(-flash)、text-embedding-v1~v4。
- **Batch**：北京地域覆盖千问 Max/Plus/Flash/Long、开源模型、多模态与向量模型；新加坡仅 qwen3.8-max、qwen-max、qwen3.7-plus、qwen-plus 等少量模型。

> **注意**：以下能力**不支持** OpenAI 兼容协议，需走 DashScope 接口：Qwen-Audio；多模态 Embedding（qwen3-vl-embedding、tongyi-embedding-vision 系列）；`text-embedding-v4` 的稀疏向量输出（`output_type=sparse` 经兼容接口会返回 HTTP 200 但 embedding 为空）。

## 关键参数

| 参数 | 说明 |
| --- | --- |
| `model` | 模型名，需在所调用地域已上线 |
| `messages` / `input` | Chat 用消息数组；Responses 支持纯字符串或消息数组 |
| `stream` / `stream_options` | `stream=True` 开启流式；`{"include_usage": true}` 在最后一个 chunk 返回 token 用量 |
| `enable_thinking` | qwen4 / qwen3.8 / 3.7 / 3.6 / 3.5 系列默认开启思考模式，建议显式设置 `true`/`false` 控制成本 |
| `previous_response_id` | Responses 续接上一轮，免手工拼接历史 |
| `dimensions` | Embedding 向量维度，仅 text-embedding-v3/v4 及 qwen3.7 系列支持 |
| `encoding_format` | Embedding 输出格式，如 `float` |
| `purpose` | File 上传用途：`file-extract` / `batch` / `fine-tune` |
| `endpoint`、`completion_window` | Batch 创建参数，`endpoint` 必须与 JSONL 中 `url` 一致，窗口如 `24h` |
| `metadata`、`items` | Conversations 元数据（≤16 对，key ≤64 字符、value ≤512 字符）与初始消息（≤20 条） |

> **注意**：在 Batch 的 JSONL 请求体中，`enable_thinking` 是 `body` 的顶层参数，必须与 `model` 同级，**不能**放进 `extra_body`。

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

### Responses + Conversations

```python
conv = client.conversations.create(metadata={"topic": "demo"})
resp = client.responses.create(model="qwen4-max", input="你能做些什么？")
print(resp.output_text)          # 后续轮次传 previous_response_id=resp.id
```

Responses 内置联网搜索、网页抓取、代码解释器、文搜图/图搜图等工具；响应 `output` 中可能同时包含 `reasoning`（思考摘要）与 `message` 两类条目，解析时不要只取 `output[0]`。

### Vision

在 `content` 中混合 `text` 与 `image_url`（URL 或 Base64）即可，参见 [OpenAI Vision接口兼容](../../raw/model-api-reference/toolkits-and-frameworks/qwen-vl-compatible-with-openai.md)。QVQ 模型**仅支持流式输出**。同一份多模态消息格式也可直接用于 `langchain_openai.ChatOpenAI`。

### File + Batch（文件输入）

流程：准备 JSONL → `files.create(purpose="batch")` → `batches.create` → 轮询 `batches.retrieve` → `files.content(output_file_id / error_file_id)` 下载结果。

```json
{"custom_id":"1","method":"POST","url":"/v1/chat/completions","body":{"model":"qwen-plus","messages":[{"role":"user","content":"你好"}]}}
```

- `endpoint` 取值：普通模型 `/v1/chat/completions`，向量模型 `/v1/embeddings`，测试模型 `/v1/chat/ds-test`。
- 联调阶段可用 `batch-test-model` 跳过真实推理验证链路：文件 ≤1 MB、≤100 行，最大并行任务 2 个，不产生推理费用。
- 文件 ID 可复用，`client.files.list(purpose="batch")` 查询已上传文件。
- 完整示例见 [OpenAI兼容-Batch（文件输入）](../../raw/model-api-reference/toolkits-and-frameworks/batch-interfaces-compatible-with-openai.md)。

### Batch Chat（单请求同步批量）

只改端点即可把实时请求切成批量：`base_url = https://batch.dashscope.aliyuncs.com/compatible-mode/v1`，其余代码不变。默认等待超时 3600 秒，可自定义 60–3600 秒（Python `.with_options(timeout=1800.0)`、Java `.timeout(Duration.ofSeconds(1800))`、Node.js `timeout: 1800 * 1000`）。超时后连接断开并返回超时错误。用法见 [OpenAI兼容-Batch Chat](../../raw/model-api-reference/toolkits-and-frameworks/openai-compatible-batch-chat.md)。

### Embedding

```python
completion = client.embeddings.create(
    model="text-embedding-v4",
    input="衣服的质量杠杠的",
    dimensions=1024,
    encoding_format="float",
)
```

各模型的维度、最大行数与单行 Token 上限差异较大（qwen3.7 系列 20 行 / 128K Token，v3/v4 为 10 行 / 8192 Token，v1/v2 为 25 行 / 2048 Token），批量拼 input 前先核对 [OpenAI Embedding接口兼容](../../raw/model-api-reference/toolkits-and-frameworks/embedding-interfaces-compatible-with-openai.md) 中的规格表。

### LangChain / LangChain4j

两条集成路线（详见 [在LangChain中使用阿里云百炼](../../raw/model-api-reference/toolkits-and-frameworks/use-bailian-in-langchain.md)）：

| 路线 | 依赖 | 覆盖范围 |
| --- | --- | --- |
| OpenAI 兼容 | Python `langchain_openai.ChatOpenAI`；JS `@langchain/openai`；Java `langchain4j-open-ai` | 仅 OpenAI 兼容模式支持的模型 |
| DashScope 原生 | Python `langchain-community` + `dashscope`（`ChatTongyi`）；JS `@langchain/community`（`ChatAlibabaTongyi`） | 全部文本生成模型，含已部署的自定义模型 |

```python
from langchain_openai import ChatOpenAI
llm = ChatOpenAI(api_key=os.getenv("DASHSCOPE_API_KEY"),
                 base_url="https://{WorkspaceId}.cn-beijing.maas.aliyuncs.com/compatible-mode/v1",
                 model="qwen-plus")
```

Java 侧 LangChain4j 1.0.0-beta3 要求 **Java 17+**，用 Java 11 编译会报 `Unsupported class file major version 61`。

## 限制与注意事项

- **存储配额**：百炼文件空间最多 10000 个文件、总量 100 GB，暂无有效期限制；达到任一上限后上传失败，需先删除无用文件。单文件上限：`file-extract` 150 MB、`batch` 500 MB、`fine-tune` 300 MB。
- **Batch 上下文**：qwen4 / qwen3.8 / 3.7 / 3.6 / 3.5 系列在 Batch 场景下单请求上下文最大 256K Token；`qwen3.5-omni-plus`、`qwen3.5-omni-flash` 不支持语音输出。
- **思考成本**：新一代千问默认开启思考模式，会产生额外 reasoning tokens，评测/批处理场景建议显式关闭。
- **地域差异**：模型清单、endpoint 数量、三方直供模型可用性均按地域区分，切换地域时务必同时更换 API Key。
- **协议缺口**：Audio、多模态向量、稀疏向量必须走 DashScope 接口，不要在兼容接口上尝试。

> **注意**：部分文档示例仍使用旧域名 `dashscope.aliyuncs.com`（如 File、Batch、LangChain 页面），而 Chat/Responses/Vision/Embedding 页面已切换到 `{WorkspaceId}.*.maas.aliyuncs.com`。两者当前都可用，新代码建议统一采用业务空间专属域名。

> **注意**：Batch Chat 使用独立域名 `batch.dashscope.aliyuncs.com`，与 File/Batch 文件接口的域名体系不同，且原文未给出其业务空间专属域名版本；混用两种批量方案时不要直接套用同一个 `base_url`。

## 来源文档

- [OpenAI Chat接口兼容](../../raw/model-api-reference/toolkits-and-frameworks/compatibility-of-openai-with-dashscope.md) · [官网](https://help.aliyun.com/zh/model-studio/compatibility-of-openai-with-dashscope)
- [工具包/框架](../../raw/model-api-reference/toolkits-and-frameworks.md) · [官网](https://help.aliyun.com/zh/model-studio/toolkits-and-frameworks)
- [OpenAI Responses接口兼容](../../raw/model-api-reference/toolkits-and-frameworks/compatibility-with-openai-responses-api.md) · [官网](https://help.aliyun.com/zh/model-studio/compatibility-with-openai-responses-api)
- [OpenAI Vision接口兼容](../../raw/model-api-reference/toolkits-and-frameworks/qwen-vl-compatible-with-openai.md) · [官网](https://help.aliyun.com/zh/model-studio/qwen-vl-compatible-with-openai)
- [OpenAI文件接口兼容](../../raw/model-api-reference/toolkits-and-frameworks/openai-file-interface.md) · [官网](https://help.aliyun.com/zh/model-studio/openai-file-interface)
- [OpenAI兼容-Batch（文件输入）](../../raw/model-api-reference/toolkits-and-frameworks/batch-interfaces-compatible-with-openai.md) · [官网](https://help.aliyun.com/zh/model-studio/batch-interfaces-compatible-with-openai)
- [OpenAI兼容-Batch Chat](../../raw/model-api-reference/toolkits-and-frameworks/openai-compatible-batch-chat.md) · [官网](https://help.aliyun.com/zh/model-studio/openai-compatible-batch-chat)
- [OpenAI Embedding接口兼容](../../raw/model-api-reference/toolkits-and-frameworks/embedding-interfaces-compatible-with-openai.md) · [官网](https://help.aliyun.com/zh/model-studio/embedding-interfaces-compatible-with-openai)
- [OpenAI Conversations接口兼容](../../raw/model-api-reference/toolkits-and-frameworks/openai-compatible-conversations.md) · [官网](https://help.aliyun.com/zh/model-studio/openai-compatible-conversations)
- [在LangChain中使用阿里云百炼](../../raw/model-api-reference/toolkits-and-frameworks/use-bailian-in-langchain.md) · [官网](https://help.aliyun.com/zh/model-studio/use-bailian-in-langchain)



