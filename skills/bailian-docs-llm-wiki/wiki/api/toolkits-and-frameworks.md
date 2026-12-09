# toolkits and frameworks

百炼提供一组与 OpenAI 接口规范兼容的 API（Chat、Responses、Vision、File、Batch、Embedding、Conversations），以及对 LangChain / LangChain4j 的集成支持。开发者只需替换 `api_key`、`base_url` 和 `model` 三个参数，即可将现有 OpenAI 代码迁移到百炼。本页汇总各接口的适用模型、关键参数、调用方式与限制，便于快速选型和排错。

## 接口总览

| 接口 | 用途 | 主要端点路径 |
| --- | --- | --- |
| Chat Completions | 文本/多模态对话，流式与非流式 | `/compatible-mode/v1/chat/completions` |
| Responses | Agent 原生能力、内置工具、上下文托管 | `/compatible-mode/v1/responses` |
| Vision | 图像理解（Qwen-VL / Qwen-OCR） | `/compatible-mode/v1/chat/completions` |
| File | 文件上传/查询/删除，供文档问答、Batch、调优使用 | `/compatible-mode/v1/files` |
| Batch（文件输入） | 异步批量任务，费用为实时调用 50% | `/compatible-mode/v1/batches` |
| Batch Chat | 同步单请求批量推理，保持连接等待结果 | `batch.dashscope.aliyuncs.com/compatible-mode/v1/chat/completions` |
| Embedding | 文本向量化 | `/compatible-mode/v1/embeddings` |
| Conversations | 服务端会话存储，配合 Responses 自动注入历史 | `/compatible-mode/v1/conversations` |
| LangChain | 框架集成（Python / JS / Java） | 复用上述兼容端点或 DashScope SDK |

完整目录见 [工具包/框架](../../raw/model-api-reference/toolkits-and-frameworks.md)。

## 服务地址与鉴权

### BASE_URL

推荐使用业务空间专属域名，`{WorkspaceId}` 在控制台「业务空间详情」页获取：

```text
北京：      https://{WorkspaceId}.cn-beijing.maas.aliyuncs.com/compatible-mode/v1
新加坡：    https://{WorkspaceId}.ap-southeast-1.maas.aliyuncs.com/compatible-mode/v1
弗吉尼亚：  https://{WorkspaceId}.us-east-1.maas.aliyuncs.com/compatible-mode/v1
东京：      https://{WorkspaceId}.ap-northeast-1.maas.aliyuncs.com/compatible-mode/v1
法兰克福：  https://{WorkspaceId}.eu-central-1.maas.aliyuncs.com/compatible-mode/v1   # Responses
中国香港：  https://{WorkspaceId}.cn-hongkong.maas.aliyuncs.com/compatible-mode/v1     # Responses
```

各地域覆盖范围不同：Chat/Vision 文档列出北京、新加坡、弗吉尼亚、东京四地；[OpenAI Responses接口兼容](../../raw/model-api-reference/toolkits-and-frameworks/compatibility-with-openai-responses-api.md) 额外提供法兰克福与中国香港端点。以控制台实际可用模型为准。

> **注意**：旧域名 `https://dashscope.aliyuncs.com`（北京）与 `https://dashscope-intl.aliyuncs.com`（新加坡）仍可使用，但官方建议迁移至业务空间专属域名以获得更好的性能与稳定性。部分文档（如 [OpenAI文件接口兼容](../../raw/model-api-reference/toolkits-and-frameworks/openai-file-interface.md)、[OpenAI兼容-Batch（文件输入）](../../raw/model-api-reference/toolkits-and-frameworks/batch-interfaces-compatible-with-openai.md)、LangChain 示例）中的代码仍使用旧域名，迁移时需自行替换。

### API Key 按地域绑定

API Key 与创建地域强绑定。用北京 Key 调用弗吉尼亚端点会返回 HTTP 401，错误码 `invalid_api_key`，消息 `Incorrect API key provided`——这表示地域不匹配，而非 Key 失效。遇到 404 / 401 / 403 / 连接失败时，优先核对 `base_url` 与 Key 的地域是否一致。详见 [OpenAI Chat接口兼容](../../raw/model-api-reference/toolkits-and-frameworks/compatibility-of-openai-with-dashscope.md)。

建议将 Key 写入环境变量 `DASHSCOPE_API_KEY`，避免硬编码。

## 支持的模型

- **Chat**：Qwen 大语言模型（商业版/开源版）、Qwen-VL、Qwen-Coder、Qwen-Omni，以及 DeepSeek、Kimi、GLM、MiniMax 等三方模型。三方直供模型仅在中国站华北2（北京）可用，且需先在控制台开通对应服务并确认授权。
- **Responses**：qwen4-max、qwen3.8/3.7/3.6/3.5 系列、deepseek-v4 系列、glm-5.x、kimi-k3 等。非列表内的百炼直供文本模型仅有基础兼容能力，Agent 能力（内置工具等）受限。
- **Vision**：Qwen-VL、Qwen-OCR，各地域可用模型有差异。
- **Embedding**：qwen3.7-text-embedding(-flash)、text-embedding-v1~v4。多模态 Embedding（qwen3-vl-embedding、tongyi-embedding-vision）**不支持** [OpenAI 兼容接口](../concepts/openai-compatible-api.md)，需走 DashScope 接口。
- **Batch**：文本生成、图像视频理解、文字提取（qwen-vl-ocr）、全模态（qwen3.5-omni-plus/flash）及向量模型；新加坡地域支持范围明显小于北京。

## 关键参数

| 参数 | 说明 |
| --- | --- |
| `model` | 模型名称，需在对应接口支持列表内 |
| `messages` / `input` | Chat 用消息数组；Responses 支持直接传字符串或消息数组 |
| `stream` / `stream_options` | 流式输出；`{"include_usage": true}` 可在最后一帧返回 token 用量 |
| `previous_response_id` | Responses 专用，替代手动拼接历史消息 |
| `purpose` | File 上传用途：`file-extract` / `batch` / `fine-tune` |
| `endpoint`、`completion_window` | Batch 创建任务参数，`endpoint` 必须与 JSONL 中 `url` 字段一致 |
| `dimensions`、`encoding_format` | Embedding 向量维度与编码格式，`dimensions` 仅 v3/v4 及 qwen3.7 系列支持 |
| `enable_thinking` | 思考模式开关，qwen4/3.8/3.7/3.6/3.5 系列默认开启 |
| `metadata`、`items` | Conversations 元数据（≤16 对，key ≤64 字符、value ≤512 字符）与初始消息（≤20 条） |

> **注意**：在 Batch 的 JSONL 请求体中，`enable_thinking` 是 `body` 的顶层参数，必须与 `model` 同级，**不能**放进 `extra_body`。开启思考模式会产生额外 reasoning tokens，增加成本。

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

安装：`pip install -U openai`。Java、Node.js、Go 均可使用官方 OpenAI SDK，仅需改 `base_url` 与 Key。

### Responses + Conversations

Responses 内置联网搜索、网页抓取、代码解释器、文搜图/图搜图等工具，输入可为字符串。配合 Conversations API 可实现跨设备、跨会话的上下文延续：先 `client.conversations.create(...)` 拿到 `conv_xxx`，再在 Responses 调用中引用，无需手动同步消息列表。Conversations 提供 create / retrieve / update（update 的 `metadata` 会**完全覆盖**原值）等操作。

> **注意**：Responses 与 Conversations 的旧路径 `/api/v2/apps/protocols/compatible-mode/v1/...` 已停止维护（Responses）或即将停止维护（Conversations），不再保证可用性，请统一迁移到 `/compatible-mode/v1/...`。

### 视觉输入

沿用 Chat Completions 结构，`content` 使用数组混合 `text` 与 `image_url`：

```python
messages=[{"role": "user", "content": [
    {"type": "text", "text": "这是什么"},
    {"type": "image_url", "image_url": {"url": "https://.../dog_and_girl.jpeg"}},
]}]
```

也可通过 `langchain_openai.ChatOpenAI` 调用，用法见 [OpenAI Vision接口兼容](../../raw/model-api-reference/toolkits-and-frameworks/qwen-vl-compatible-with-openai.md)。

### 文件与批量推理

1. 上传：`client.files.create(file=Path("test.jsonl"), purpose="batch")` → 得到 `file-batch-xxx`。
2. 建任务：`client.batches.create(input_file_id=..., endpoint="/v1/chat/completions", completion_window="24h")`。
3. 轮询 `client.batches.retrieve(batch_id)`，完成后用 `output_file_id` / `error_file_id` 下载结果。

文件 ID 可复用，内容不变时无需重复上传；`client.files.list(purpose="batch")` 可查询已有文件。正式跑批前建议用测试模型 `batch-test-model`（`url` 填 `/v1/chat/ds-test`）做全链路验证，该模型跳过推理、不产生推理费用。

若只需单个请求的低成本推理，改用 Batch Chat：把 `base_url` 换成 `https://batch.dashscope.aliyuncs.com/compatible-mode/v1`，其余代码不变，客户端保持连接同步等待结果。

### LangChain 集成

两条路径可选：

- **OpenAI 兼容**：`langchain_openai.ChatOpenAI` / `@langchain/openai` / LangChain4j `OpenAiChatModel`，配置 `base_url` 指向兼容端点。仅支持 OpenAI 兼容模式覆盖的模型。
- **DashScope 原生**：`langchain_community.chat_models.tongyi.ChatTongyi` / `@langchain/community` 的 `ChatAlibabaTongyi`，支持百炼全部文本生成模型，也支持部署后的自定义模型。

依赖安装与多语言示例见 [在LangChain中使用阿里云百炼](../../raw/model-api-reference/toolkits-and-frameworks/use-bailian-in-langchain.md)。

## 限制与注意事项

**文件配额**（百炼存储空间）

- 最多 10000 个文件，总大小 ≤ 100 GB，暂无有效期限制；达到任一上限后上传失败，需先删除文件。
- 单文件上限：`file-extract` 150 MB（TXT/DOCX/PDF/XLSX/EPUB/MOBI/MD/CSV/JSON 及图片、PDF 扫描件）；`batch` 500 MB（JSONL）；`fine-tune` 300 MB（JSONL）。
- 测试模型 `batch-test-model`：文件 ≤ 1 MB、≤ 100 行，最大并行任务 2 个。

**Batch**

- Batch Chat 默认超时 3600 秒，可自定义 60–3600 秒；超时后连接断开并返回超时错误。
- Batch 场景下 qwen4-max、qwen4-35b-a3b、qwen3.8/3.7/3.6/3.5 系列及 omni 模型单次请求上下文最大 256K；`qwen3.5-omni-plus/flash` 不支持语音输出。
- `qwen4-35b-a3b` 的文件 Batch 目前仅北京地域支持。

**Embedding**

- 行数与单行 Token 上限按模型不同：qwen3.7 系列 20 行 / 128K token；v3、v4 为 10 行 / 8192 token；v1、v2 为 25 行 / 2048 token。
- 兼容接口**不支持稀疏向量**。对 `text-embedding-v4` 传 `output_type=sparse` 会返回 HTTP 200 但 embedding 为空，需改用 DashScope 接口。

**其他**

- LangChain4j 1.0.0-beta3 要求 Java 17+，低版本编译会报 `Unsupported class file major version 61`。
- 文档中的响应示例部分标注为历史模型（如 `qwen3.8-max`）的返回，仅用于说明字段结构，实际字段以所用模型为准。

## 来源文档

- [工具包/框架](../../raw/model-api-reference/toolkits-and-frameworks.md) · [官网](https://help.aliyun.com/zh/model-studio/toolkits-and-frameworks)
- [OpenAI Chat接口兼容](../../raw/model-api-reference/toolkits-and-frameworks/compatibility-of-openai-with-dashscope.md) · [官网](https://help.aliyun.com/zh/model-studio/compatibility-of-openai-with-dashscope)
- [OpenAI Responses接口兼容](../../raw/model-api-reference/toolkits-and-frameworks/compatibility-with-openai-responses-api.md) · [官网](https://help.aliyun.com/zh/model-studio/compatibility-with-openai-responses-api)
- [OpenAI文件接口兼容](../../raw/model-api-reference/toolkits-and-frameworks/openai-file-interface.md) · [官网](https://help.aliyun.com/zh/model-studio/openai-file-interface)
- [OpenAI Vision接口兼容](../../raw/model-api-reference/toolkits-and-frameworks/qwen-vl-compatible-with-openai.md) · [官网](https://help.aliyun.com/zh/model-studio/qwen-vl-compatible-with-openai)
- [OpenAI兼容-Batch Chat](../../raw/model-api-reference/toolkits-and-frameworks/openai-compatible-batch-chat.md) · [官网](https://help.aliyun.com/zh/model-studio/openai-compatible-batch-chat)
- [OpenAI Embedding接口兼容](../../raw/model-api-reference/toolkits-and-frameworks/embedding-interfaces-compatible-with-openai.md) · [官网](https://help.aliyun.com/zh/model-studio/embedding-interfaces-compatible-with-openai)
- [OpenAI兼容-Batch（文件输入）](../../raw/model-api-reference/toolkits-and-frameworks/batch-interfaces-compatible-with-openai.md) · [官网](https://help.aliyun.com/zh/model-studio/batch-interfaces-compatible-with-openai)
- [OpenAI Conversations接口兼容](../../raw/model-api-reference/toolkits-and-frameworks/openai-compatible-conversations.md) · [官网](https://help.aliyun.com/zh/model-studio/openai-compatible-conversations)
- [在LangChain中使用阿里云百炼](../../raw/model-api-reference/toolkits-and-frameworks/use-bailian-in-langchain.md) · [官网](https://help.aliyun.com/zh/model-studio/use-bailian-in-langchain)


