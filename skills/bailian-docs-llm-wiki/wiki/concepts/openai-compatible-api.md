# OpenAI 兼容接口

OpenAI 兼容接口是百炼平台提供的一组遵循 OpenAI API 协议规范的服务端点，路径统一以 `/compatible-mode/v1` 为前缀。开发者只需将现有 OpenAI SDK 的 `api_key`、`base_url` 和 `model` 三个参数替换为百炼对应值，即可调用千问、DeepSeek、GLM 等模型，无需修改业务逻辑代码。

## 覆盖的接口族

| 接口 | 端点路径（追加在 Base URL 之后） | 用途 |
|------|------|------|
| Chat Completions | `/chat/completions` | 文本对话、多模态输入、工具调用、流式输出；迁移成本最低 |
| Responses | `/responses` | Agent 原生能力：内置联网搜索、代码解释器等工具，服务端上下文托管 |
| Embedding | `/embeddings` | 文本向量化，用于语义搜索与 RAG |
| File | `/files` | 文件上传/查询/删除，供文档问答、Batch、调优使用 |
| Batch（文件输入） | `/batches` | JSONL 批量异步推理，费用为实时调用 50% |
| Batch Chat | 独立端点 | 单请求同步批量推理，限时 5 折 |
| Conversations | `/conversations` | 服务端会话管理，配合 Responses API 自动注入历史 |

Chat Completions 的多模态输入支持最完整（图片、音频、视频），Responses 则面向需要内置工具和服务端状态管理的 Agent 场景。两者的模型白名单并不完全一致，跨接口切换时以目标接口自身的模型列表为准。

## Base URL 与鉴权

### 按量计费（生产环境推荐）

```
https://{WorkspaceId}.{region}.maas.aliyuncs.com/compatible-mode/v1
```

- `{WorkspaceId}` 在控制台「业务空间详情」页获取。
- 支持地域：`cn-beijing`、`ap-southeast-1`、`us-east-1`、`eu-central-1`、`ap-northeast-1`、`cn-hongkong`。
- 鉴权方式：`Authorization: Bearer <API Key>`，API Key 通过环境变量 `DASHSCOPE_API_KEY` 配置。
- **各地域 API Key 独立，不能跨地域混用**；Base URL 必须与同一计费方案的 Key 配套，否则返回 401。

旧域名 `dashscope.aliyuncs.com`（北京）和 `dashscope-intl.aliyuncs.com`（新加坡）仍可用，但自 2026 年 9 月 30 日起不再支持新特性，建议迁移至专属域名。

### Token Plan / Coding Plan（交互式工具专用）

| 计费方案 | OpenAI 兼容 Base URL |
|----------|---------------------|
| Token Plan | `https://token-plan.cn-beijing.maas.aliyuncs.com/compatible-mode/v1` |
| Coding Plan | `https://coding.dashscope.aliyuncs.com/v1` |

这两类方案使用 `sk-sp-` 开头的专属 Key，**仅限 Claude Code、Codex 等 AI 工具交互式使用，不能用于后端服务**。Key 与 Base URL 必须严格配套——误用按量计费地址会产生额外扣费且无法用 Credits 抵扣。

## 快速接入示例

```python
import os
from openai import OpenAI

client = OpenAI(
    api_key=os.environ["DASHSCOPE_API_KEY"],
    base_url="https://{WorkspaceId}.cn-beijing.maas.aliyuncs.com/compatible-mode/v1",
)
response = client.chat.completions.create(
    model="qwen4-max",
    messages=[{"role": "user", "content": "你好"}],
)
print(response.choices[0].message.content)
```

SDK 安装：Python `pip install -U openai`，Node.js `npm install --save openai`，Go `go get github.com/openai/openai-go/v3`，Java 引入 `com.openai:openai-java`（推荐 ≥3.5.0）。

## 关键参数

### Chat Completions 核心参数

| 参数 | 说明 |
|------|------|
| `model` | 必选，模型 ID，区分大小写 |
| `messages` | 必选，角色为 `system` / `user` / `assistant`；`content` 可为字符串或数组（多模态） |
| `stream` | 部分模型仅支持流式，非流式调用会报 `InvalidParameter` |
| `max_tokens` | 取值 `[1, 模型最大输出 Token 数]` |
| `temperature` | 采样温度，范围 [0, 2) |
| `top_p` | 核采样，范围 (0, 1] |

### 思考模式参数

| 参数 | 约束 |
|------|------|
| `enable_thinking` | 开启深度思考；**仅支持流式**，非流式须设为 `false`；开启时 `incremental_output` 必须为 `true` |
| `reasoning_effort` | 思考强度：`low` / `high` / `xhigh`；不能与 `thinking_budget` 同时设置（qwen4-max） |
| `thinking_budget` | 正整数，不超过模型最大思维链长度 |

### 其他常用参数

- `enable_search`：联网搜索，仅部分模型支持，不支持的模型传 `true` 会报错。
- `detail`（图像）：`high`（默认，上限 16777216 像素）、`low` / `auto`（上限 2621440 像素）。
- Embedding 接口的 `dimension`：输出向量维度，需在模型支持范围内选择。

## 在不同场景中的使用

**直接 API 调用**：后端服务通过 OpenAI SDK 发起 HTTP 请求，适用于对话、RAG、Agent 等生产场景。推荐使用业务空间专属域名以获得更高吞吐和空间级流量隔离。

**框架集成**：LangChain、LlamaIndex（OpenAILike 模块）、Spring AI Alibaba 等框架均可通过填写百炼的 Base URL 和 API Key 接入，复用框架已有的 Chain、Index、Retriever 等抽象。

**AI 编程工具与聊天客户端**：Claude Code、Codex、Qwen Code、Cursor、Cherry Studio 等工具只要支持自定义 OpenAI 兼容端点，填入对应计费方案的 Base URL + Key + 模型 ID 即可使用。Base URL 结尾不要追加 `/chat/completions`（VS Code 的 `models[].url` 字段例外）。

**专用模型调用**：意图理解（`tongyi-intent-detect-v3`）、OCR（`qwen3.5-ocr`）、GUI 自动化（`gui-plus`）均支持 OpenAI 兼容接口。但 `qwen-deep-research` 仅支持 DashScope Python SDK，不走兼容接口。

## 常见配置问题

| 现象 | 原因 | 解决 |
|------|------|------|
| 401 | Key 与 Base URL 不配套（跨地域或跨计费方案） | 确认同地域、同方案 |
| 403 | Token Plan / Coding Plan Key 误用按量计费地址 | 切换到对应专属 Base URL |
| `InvalidParameter`（stream 相关） | 模型仅支持流式但发起了非流式请求 | 设置 `stream=true` |
| 思考模式报错 | 非流式下 `enable_thinking=true` | 改为流式或关闭思考 |

## 关联主题页

- [preparations](../api/preparations.md)
- [qwen api reference](../api/qwen-api-reference.md)
- [toolkits and frameworks](../api/toolkits-and-frameworks.md)
- [get started with models](../guides/get-started-with-models.md)
- [use chat client or development tool](../guides/use-chat-client-or-development-tool.md)
- [token plan guide](../guides/token-plan-guide.md)
- [coding plan guide](../guides/coding-plan-guide.md)
- [model experience embedding rerank model](../guides/model-experience-embedding-rerank-model.md)
- [more models](../api/more-models.md)
- [frameworks](../api/frameworks.md)


