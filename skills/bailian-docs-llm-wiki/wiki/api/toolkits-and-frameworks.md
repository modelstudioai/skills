# toolkits and [frameworks](frameworks.md)

阿里云百炼提供与 OpenAI 兼容的接口体系，覆盖 Chat Completions、Responses、Vision、Embedding、Batch、Conversations 和文件管理等能力。开发者只需修改 `api_key`、`base_url` 和 `model` 三个参数，即可将现有 OpenAI 应用或 LangChain 等框架迁移至百炼平台。本页汇总各兼容接口的支持范围、关键配置和使用注意事项。

## 接口总览与支持模型

| 接口 | 路径后缀 | 主要支持模型 |
|------|----------|-------------|
| Chat Completions | `/chat/completions` | Qwen 系列（商业版/开源版）、Qwen-VL、Qwen-Coder、Qwen-Omni、DeepSeek、Kimi、GLM、MiniMax |
| Responses | `/responses` | qwen4-max、qwen3.8-max、qwen3.7-max/plus/flash、deepseek-v4 系列、glm-5.x、kimi-k3 等 |
| Vision | `/chat/completions`（多模态消息） | Qwen-VL、QVQ、Qwen-OCR |
| Embedding | `/embeddings` | text-embedding-v1~v4、qwen3.7-text-embedding(-flash) |
| Batch File | `/files` + `/batches` | 文本生成、多模态、向量模型（详见下文） |
| Batch Chat | `/chat/completions`（batch 端点） | 同 Batch File 文本/多模态子集 |
| Conversations | `/conversations` | 配合 Responses API 使用 |
| Files | `/files` | Qwen-Long、Qwen-Doc-Turbo、Batch、Fine-tune |

详细模型列表参见 [OpenAI Chat接口兼容](../../raw/model-api-reference/toolkits-and-frameworks/compatibility-of-openai-with-dashscope.md) 和 [OpenAI Responses接口兼容](../../raw/model-api-reference/toolkits-and-frameworks/compatibility-with-openai-responses-api.md)。

> **注意**：Qwen-Audio 不支持 OpenAI 兼容协议，仅支持 [DashScope 原生协议](../concepts/dashscope-native-protocol.md)。多模态 Embedding 模型（如 qwen3-vl-embedding）同样不兼容 OpenAI 接口。三方直供模型（硅基流动 DeepSeek、月之暗面 Kimi 等）仅在华北2（北京）地域可用，需先在控制台开通。

## 服务端点与鉴权

### BASE_URL 配置

所有兼容接口共享统一的 base_url 格式：

```
https://{WorkspaceId}.<region>.maas.aliyuncs.com/compatible-mode/v1
```

可用地域包括：华北2（北京 `cn-beijing`）、新加坡（`ap-southeast-1`）、美国弗吉尼亚（`us-east-1`）、日本东京（`ap-northeast-1`）、德国法兰克福（`eu-central-1`）、中国香港（`cn-hongkong`）。其中 `{WorkspaceId}` 为业务空间 ID，可在百炼控制台查看。

> **注意**：旧域名 `dashscope.aliyuncs.com` / `dashscope-intl.aliyuncs.com` 仍可使用，但官方建议迁移至业务空间专属域名以获得更好的性能和稳定性。Responses API 的旧版路径 `/api/v2/apps/protocols/compatible-mode/v1/responses` 已停止维护，须迁移至 `/compatible-mode/v1/responses`。

### API Key 跨地域限制

API Key 按地域绑定，调用某地域 endpoint 必须使用该地域创建的 Key。跨地域调用会返回 HTTP 401（`invalid_api_key`），这不代表 Key 失效，而是地域不匹配。

### Batch Chat 专用端点

[OpenAI兼容-Batch Chat](../../raw/model-api-reference/toolkits-and-frameworks/openai-compatible-batch-chat.md) 使用独立端点：

```
https://batch.dashscope.aliyuncs.com/compatible-mode/v1
```

该接口保持同步调用方式，请求排队后一次性返回结果，默认超时 3600 秒，费用为实时调用的 50%。

## 关键参数与使用方式

### Chat Completions 基础调用

```python
from openai import OpenAI
import os

client = OpenAI(
    api_key=os.getenv("DASHSCOPE_API_KEY"),
    base_url="https://{WorkspaceId}.cn-beijing.maas.aliyuncs.com/compatible-mode/v1",
)
completion = client.chat.completions.create(
    model="qwen-plus",
    messages=[{"role": "user", "content": "你好"}],
    stream=True,
    stream_options={"include_usage": True}
)
for chunk in completion:
    print(chunk.model_dump_json())
```

支持 function call / tool_calls，工具定义方式与 OpenAI 一致。

### Responses API

作为 Chat Completions 的演进版本，提供内置工具（联网搜索、代码解释器、文搜图等）、字符串直接输入、以及通过 `previous_response_id` 自动管理上下文（响应 ID 有效期 7 天）。

```python
response = client.responses.create(model="qwen4-max", input="你能做些什么？")
print(response.output_text)
```

### Embedding 调用

```python
completion = client.embeddings.create(
    model="text-embedding-v4",
    input="待向量化文本",
    dimensions=1024,
    encoding_format="float"
)
```

`dimensions` 参数仅 text-embedding-v3/v4 及 qwen3.7 系列支持。[OpenAI 兼容接口](../concepts/openai-compatible-interface.md)不支持稀疏向量输出（`output_type=sparse` 会返回空结果），如需稀疏向量请使用 DashScope 原生接口。详见 [OpenAI Embedding接口兼容](../../raw/model-api-reference/toolkits-and-frameworks/embedding-interfaces-compatible-with-openai.md)。

### Batch File 工作流

1. 准备 JSONL 输入文件（每行一个请求，含 `custom_id`、`method`、`url`、`body`）
2. 上传文件：`client.files.create(file=Path("input.jsonl"), purpose="batch")`
3. 创建任务：`client.batches.create(input_file_id=..., endpoint="/v1/chat/completions", completion_window="24h")`
4. 轮询状态直至 `completed`/`failed`/`expired`/`cancelled`
5. 下载结果文件

测试阶段可使用 `batch-test-model`（跳过推理，验证链路），限制 1 MB / 100 行 / 2 并发。文件上传后 ID 可复用，无需重复上传。

### 文件接口

通过 [OpenAI文件接口兼容](../../raw/model-api-reference/toolkits-and-frameworks/openai-file-interface.md) 上传文件，`purpose` 取值决定用途：

| purpose | 用途 | 单文件上限 |
|---------|------|-----------|
| `file-extract` | Qwen-Long / Qwen-Doc-Turbo 文档问答 | 150 MB |
| `batch` | 批量推理输入 | 500 MB |
| `fine-tune` | 模型调优数据集 | 300 MB |

存储空间总限额：10000 个文件 / 100 GB，无有效期限制。

### LangChain 集成

在 [在LangChain中使用阿里云百炼](../../raw/model-api-reference/toolkits-and-frameworks/use-bailian-in-langchain.md) 中提供两种接入路径：

- **ChatOpenAI**（`langchain_openai`）：通过 OpenAI 兼容端点调用，支持部分模型，Python / JS / Java（LangChain4j）均可用。
- **ChatTongyi**（`langchain-community` + `dashscope`）：通过 [DashScope 原生协议](../concepts/dashscope-native-protocol.md)调用，支持全部文本生成模型及部署后的自定义模型。

Java 开发者注意：LangChain4j 1.0.0-beta3 要求 Java 17+，低版本会报 `Unsupported class file major version 61`。

## 限制与注意事项

- **思考模式**：qwen4、qwen3.8、qwen3.7、qwen3.6、qwen3.5 系列默认开启思考模式，会产生额外 reasoning tokens。Batch 场景中 `enable_thinking` 须作为 `body` 顶层参数传入（与 `model` 同级），不能放在 `extra_body` 中。
- **Batch 上下文上限**：Batch 场景下主要模型单次请求最大支持 256K tokens；`qwen3.5-omni-plus`/`qwen3.5-omni-flash` 不支持语音输出。
- **QVQ 模型**仅支持流式输出。
- **Conversations API** 初始消息最多 20 条，metadata 最多 16 对键值对（key ≤ 64 字符，value ≤ 512 字符），update 操作会完全覆盖原有 metadata。
- **Responses API 非列表模型**仅支持基础兼容能力，Agent 能力（内置工具等）受限。

> **注意**：Batch File 文档中的服务端点仍使用旧域名 `dashscope.aliyuncs.com`，而 Chat/Vision/Embedding 等文档已推荐新域名。实际使用时建议统一采用业务空间专属域名格式，但需确认 Batch File 接口是否已完成新域名适配。

## 来源文档

- [OpenAI Chat接口兼容](../../raw/model-api-reference/toolkits-and-frameworks/compatibility-of-openai-with-dashscope.md) · [官网](https://help.aliyun.com/zh/model-studio/compatibility-of-openai-with-dashscope)
- [OpenAI Responses接口兼容](../../raw/model-api-reference/toolkits-and-frameworks/compatibility-with-openai-responses-api.md) · [官网](https://help.aliyun.com/zh/model-studio/compatibility-with-openai-responses-api)
- [OpenAI Vision接口兼容](../../raw/model-api-reference/toolkits-and-frameworks/qwen-vl-compatible-with-openai.md) · [官网](https://help.aliyun.com/zh/model-studio/qwen-vl-compatible-with-openai)
- [OpenAI兼容-Batch（文件输入）](../../raw/model-api-reference/toolkits-and-frameworks/batch-interfaces-compatible-with-openai.md) · [官网](https://help.aliyun.com/zh/model-studio/batch-interfaces-compatible-with-openai)
- [OpenAI兼容-Batch Chat](../../raw/model-api-reference/toolkits-and-frameworks/openai-compatible-batch-chat.md) · [官网](https://help.aliyun.com/zh/model-studio/openai-compatible-batch-chat)
- [OpenAI Embedding接口兼容](../../raw/model-api-reference/toolkits-and-frameworks/embedding-interfaces-compatible-with-openai.md) · [官网](https://help.aliyun.com/zh/model-studio/embedding-interfaces-compatible-with-openai)
- [OpenAI Conversations接口兼容](../../raw/model-api-reference/toolkits-and-frameworks/openai-compatible-conversations.md) · [官网](https://help.aliyun.com/zh/model-studio/openai-compatible-conversations)
- [在LangChain中使用阿里云百炼](../../raw/model-api-reference/toolkits-and-frameworks/use-bailian-in-langchain.md) · [官网](https://help.aliyun.com/zh/model-studio/use-bailian-in-langchain)
- [OpenAI文件接口兼容](../../raw/model-api-reference/toolkits-and-frameworks/openai-file-interface.md) · [官网](https://help.aliyun.com/zh/model-studio/openai-file-interface)


