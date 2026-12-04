# toolkits and frameworks

阿里云百炼提供与 OpenAI 兼容的接口体系，覆盖 Chat Completions、Responses、Vision、Embedding、Files、Batch、Conversations 等能力，开发者只需调整 `api_key`、`base_url` 和 `model` 三个参数即可将现有 OpenAI 代码迁移至百炼。同时支持通过 LangChain（Python / JavaScript / Java）等主流框架集成百炼模型。本页汇总各接口的适用范围、关键配置与注意事项。

## 接口总览与支持的模型

| 接口 | 用途 | 主要支持模型 |
| --- | --- | --- |
| Chat Completions | 文本对话、function call、[流式输出](../concepts/streaming-output.md) | Qwen 商业版/开源版、Qwen-VL、Qwen-Coder、Qwen-Omni、Qwen-Math、DeepSeek、Kimi、GLM、MiniMax |
| Responses | Agent 原生能力、内置工具、上下文托管 | qwen4-max、qwen3.8/3.7/3.6/3.5 系列、deepseek-v4 系列、glm-5.x、kimi-k3 等 |
| Vision | 图像理解 | Qwen-VL、QVQ、Qwen-OCR |
| Embedding | 文本向量化 | text-embedding-v1~v4、qwen3.7-text-embedding(-flash) |
| Files | 文件上传/查询/删除 | Qwen-Long、Qwen-Doc-Turbo、Batch、fine-tune |
| Batch File / Batch Chat | 低成本批量推理（5 折） | 千问 Max/Plus/Flash/Long、多模态、向量模型 |
| Conversations | 跨设备会话持久化 | 配合 Responses API 使用 |

详细模型清单见 [OpenAI Chat接口兼容](../../raw/model-api-reference/toolkits-and-frameworks/compatibility-of-openai-with-dashscope.md) 与 [OpenAI Responses接口兼容](../../raw/model-api-reference/toolkits-and-frameworks/compatibility-with-openai-responses-api.md)。

限制要点：

- **Qwen-Audio 不支持 OpenAI 兼容协议**，仅支持 DashScope 协议。
- 三方直供模型（硅基流动 DeepSeek、月之暗面 Kimi 等）仅在华北2（北京）可用，且需先在控制台开通对应服务。
- Responses API 中，非列表内的百炼直供文本模型仅有基础兼容能力，内置工具等 Agent 能力受限。
- 多模态 Embedding（qwen3-vl-embedding、tongyi-embedding-vision 系列）不支持 [OpenAI 兼容接口](../concepts/openai-compatible-api.md)。
- QVQ 模型仅支持[流式输出](../concepts/streaming-output.md)。

## 服务端点与鉴权

### BASE_URL

推荐使用业务空间专属域名（性能与稳定性更优），`{WorkspaceId}` 在控制台「业务空间详情」页查看：

```text
北京：      https://{WorkspaceId}.cn-beijing.maas.aliyuncs.com/compatible-mode/v1
新加坡：    https://{WorkspaceId}.ap-southeast-1.maas.aliyuncs.com/compatible-mode/v1
弗吉尼亚：  https://{WorkspaceId}.us-east-1.maas.aliyuncs.com/compatible-mode/v1
东京：      https://{WorkspaceId}.ap-northeast-1.maas.aliyuncs.com/compatible-mode/v1
法兰克福：  https://{WorkspaceId}.eu-central-1.maas.aliyuncs.com/compatible-mode/v1   # Responses
中国香港：  https://{WorkspaceId}.cn-hongkong.maas.aliyuncs.com/compatible-mode/v1     # Responses
```

HTTP 调用时在 base_url 后追加具体路径，如 `/chat/completions`、`/responses`、`/embeddings`、`/files`、`/conversations`。

> **注意**：旧域名 `https://dashscope.aliyuncs.com` / `https://dashscope-intl.aliyuncs.com` 仍可用，但官方建议迁移至专属域名；[OpenAI文件接口兼容](../../raw/model-api-reference/toolkits-and-frameworks/openai-file-interface.md)、[OpenAI兼容-Batch（文件输入）](../../raw/model-api-reference/toolkits-and-frameworks/batch-interfaces-compatible-with-openai.md) 及 LangChain 文档中的示例仍使用旧域名，实际开发时请以新域名为准。

> **注意**：Responses 与 Conversations 的旧版路径 `/api/v2/apps/protocols/compatible-mode/v1/...` 已停止维护或即将下线，必须迁移到 `/compatible-mode/v1/responses`、`/compatible-mode/v1/conversations`。

### API Key 与跨地域调用

- API Key **按地域绑定**：调用某地域 endpoint 必须使用该地域创建的 Key，否则返回 HTTP 401（`invalid_api_key`，`Incorrect API key provided`）。此错误表示地域不匹配，而非 Key 失效。
- 推荐将 Key 配置到环境变量 `DASHSCOPE_API_KEY`，避免硬编码泄露。
- 遇到 404/401/403 或连接失败时，依次检查 base_url、Key 所属地域、模型名称。

## 核心用法

### Chat Completions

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

支持非流式、流式与 function call（多轮工具调用），用法与 OpenAI SDK 一致。

### Responses API

相较 Chat Completions 的差异：

- **内置工具**：联网搜索、网页抓取、代码解释器、文搜图、图搜图等。
- **灵活输入**：`input` 可直接传字符串，也兼容消息数组。
- **上下文托管**：传 `previous_response_id` 即可续接对话，无需手动拼历史。响应顶层 `id` 有效期 **7 天**；注意应传顶层 `id`（UUID 格式），而非 `output` 内消息的 `msg_xxx` id。

```python
response = client.responses.create(model="qwen4-max", input="你能做些什么？")
print(response.output_text)
```

### Vision

消息 `content` 使用结构化数组，`type` 为 `text` / `image_url`，图片支持 URL 与 Base64。可通过 OpenAI SDK 或 `langchain_openai` 调用，示例见 [OpenAI Vision接口兼容](../../raw/model-api-reference/toolkits-and-frameworks/qwen-vl-compatible-with-openai.md)。

### Embedding

```python
completion = client.embeddings.create(
    model="text-embedding-v4",
    input="待向量化文本",
    dimensions=1024,          # 仅 v3/v4 及 qwen3.7 系列支持指定维度
    encoding_format="float",
)
```

关键规格（详见 [OpenAI Embedding接口兼容](../../raw/model-api-reference/toolkits-and-frameworks/embedding-interfaces-compatible-with-openai.md)）：

| 模型 | 维度 | 最大行数 | 单行最大 Token |
| --- | --- | --- | --- |
| qwen3.7-text-embedding | 256~2560（默认 1024） | 20 | 128,000 |
| qwen3.7-text-embedding-flash | 256~1024（默认 1024） | 20 | 128,000 |
| text-embedding-v4 / v3 | 64~2048 / 64~1024 | 10 | 8,192 |
| text-embedding-v2 / v1 | 1536（固定） | 25 | 2,048 |

> **注意**：[OpenAI 兼容接口](../concepts/openai-compatible-api.md)不支持稀疏向量。对 `text-embedding-v4` 传入 `output_type=sparse` 会返回 HTTP 200 但 embedding 为空，需要稀疏向量请改用 DashScope 接口。

### Files 接口

通过 `purpose` 区分用途，支持 Python/Java SDK 与 HTTP：

| purpose | 用途 | 格式与大小限制 |
| --- | --- | --- |
| `file-extract` | Qwen-Long / Qwen-Doc-Turbo 文档问答 | TXT、DOCX、PDF、XLSX、EPUB、MOBI、MD、CSV、JSON 及图片，单文件 ≤ 150 MB |
| `batch` | 批量推理输入 | JSONL，单文件 ≤ 500 MB |
| `fine-tune` | 模型调优数据集 | JSONL，单文件 ≤ 300 MB |

存储配额：**最多 10,000 个文件、总量 100 GB**，无有效期限制；达到上限后需删除旧文件才能继续上传。文件 ID 可复用，可用 `client.files.list(purpose="batch")` 查询。

### 批量推理（两种方式）

**方式一：Batch File（异步文件批处理）** — 上传 JSONL → `client.batches.create(input_file_id=..., endpoint="/v1/chat/completions", completion_window="24h")` → 轮询状态 → 下载 `output_file_id` / `error_file_id`。费用为实时调用的 50%。可先用测试模型 `batch-test-model`（endpoint 为 `/v1/chat/ds-test`，文件 ≤ 1 MB / 100 行，最多 2 个并行任务，不计费）验证链路。流程详见 [OpenAI兼容-Batch（文件输入）](../../raw/model-api-reference/toolkits-and-frameworks/batch-interfaces-compatible-with-openai.md)。

**方式二：Batch Chat（同步单请求）** — 保持与实时 API 相同的调用方式，仅把 base_url 换成 `https://batch.dashscope.aliyuncs.com/compatible-mode/v1`，请求排队后一次性返回完整结果。默认超时 3600 秒，可自定义 60~3600 秒。同样享受 5 折。详见 [OpenAI兼容-Batch Chat](../../raw/model-api-reference/toolkits-and-frameworks/openai-compatible-batch-chat.md)。

Batch 场景共同约束：

- 千问主力系列单次请求上下文最大 **256K** Token；omni 模型不支持语音输出。
- `qwen4`、`qwen3.8/3.7/3.6/3.5` 系列**默认开启思考模式**，会产生额外思考 tokens 成本，建议显式设置 `enable_thinking`。
- JSONL 中 `enable_thinking` 是 `body` 顶层参数，须与 `model` 同级，**不能放在 `extra_body`**。

> **注意**：Batch File 与 Batch Chat 的支持模型列表不完全一致（如 Batch File 北京支持 qwen-long、向量模型与 qwen3.5-omni-plus，Batch Chat 额外列出 qwen3.5-omni-flash），且 Batch File 新加坡地域模型明显少于北京，选型前请核对对应文档的适用范围表。

### Conversations API

配合 Responses API 实现跨设备/长周期对话延续，提供 create / retrieve / update（及 items 管理）操作：

- `items`：初始消息最多 20 条，`type` 仅支持 `message`，role 支持 `user`/`assistant`/`system`/`developer`。
- `metadata`：最多 16 对键值，key ≤ 64 字符，value ≤ 512 字符；update 会**完全覆盖**原有元数据。

用法见 [OpenAI Conversations接口兼容](../../raw/model-api-reference/toolkits-and-frameworks/openai-compatible-conversations.md)。

## LangChain 集成

支持两种接入路径（详见 [在LangChain中使用阿里云百炼](../../raw/model-api-reference/toolkits-and-frameworks/use-bailian-in-langchain.md)）：

| 路径 | 依赖 | 模型覆盖 |
| --- | --- | --- |
| OpenAI 兼容（`ChatOpenAI` / `@langchain/openai` / `langchain4j-open-ai`） | `pip install langchain_openai` 等 | 仅 OpenAI 兼容模式支持的模型 |
| DashScope 原生（`ChatTongyi` / `ChatAlibabaTongyi`） | `pip install langchain-community dashscope` | 全部文本生成模型，含部署后的模型 |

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

Java 侧注意：**LangChain4j 1.0.0-beta3 要求 Java 17+**，Java 11 编译会报 `Unsupported class file major version 61`。提供 Plain Java 与 Spring Boot（`langchain4j-open-ai-spring-boot-starter` + `application.properties` 配置）两种接入方式。

## 通用注意事项

1. 安装最新版 SDK：`pip install -U openai`（报错时改用 `pip3`）。
2. 切换地域时，`base_url` 与 API Key 必须同步更换。
3. 流式调用建议开启 `stream_options={"include_usage": True}` 以获取 token 统计。
4. 生产环境不要硬编码 API Key，统一走环境变量。
5. 调用失败时参考错误码文档排查；`invalid_api_key` 优先检查 Key 与 endpoint 的地域是否一致。

## 来源文档

- [OpenAI Chat接口兼容](../../raw/model-api-reference/toolkits-and-frameworks/compatibility-of-openai-with-dashscope.md)
- [OpenAI Responses接口兼容](../../raw/model-api-reference/toolkits-and-frameworks/compatibility-with-openai-responses-api.md)
- [OpenAI Vision接口兼容](../../raw/model-api-reference/toolkits-and-frameworks/qwen-vl-compatible-with-openai.md)
- [OpenAI兼容-Batch（文件输入）](../../raw/model-api-reference/toolkits-and-frameworks/batch-interfaces-compatible-with-openai.md)
- [OpenAI文件接口兼容](../../raw/model-api-reference/toolkits-and-frameworks/openai-file-interface.md)
- [OpenAI兼容-Batch Chat](../../raw/model-api-reference/toolkits-and-frameworks/openai-compatible-batch-chat.md)
- [OpenAI Embedding接口兼容](../../raw/model-api-reference/toolkits-and-frameworks/embedding-interfaces-compatible-with-openai.md)
- [OpenAI Conversations接口兼容](../../raw/model-api-reference/toolkits-and-frameworks/openai-compatible-conversations.md)
- [在LangChain中使用阿里云百炼](../../raw/model-api-reference/toolkits-and-frameworks/use-bailian-in-langchain.md)


