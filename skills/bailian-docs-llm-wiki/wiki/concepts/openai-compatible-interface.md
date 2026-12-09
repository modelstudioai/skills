# OpenAI 兼容接口

OpenAI 兼容接口是百炼平台提供的一组遵循 OpenAI API 规范的 HTTP 端点，路径统一以 `/compatible-mode/v1` 开头。开发者只需替换 `api_key`、`base_url` 和 `model` 三个参数，即可将现有基于 OpenAI SDK 的代码迁移到百炼服务，调用 Qwen 系列及第三方模型。

## 接口清单与适用场景

| 接口 | 端点路径 | 典型用途 |
| --- | --- | --- |
| Chat Completions | `/compatible-mode/v1/chat/completions` | 文本对话、工具调用（Function Calling）、流式输出；迁移成本最低 |
| Responses | `/compatible-mode/v1/responses` | Agent 原生能力：内置联网搜索/代码解释器、服务端托管上下文 |
| Vision | 同 Chat，`content` 传 `image_url` / `video` | 图像与视频理解（Qwen-VL、Qwen-OCR） |
| Embedding | `/compatible-mode/v1/embeddings` | 文本向量化，用于检索、聚类 |
| Files | `/compatible-mode/v1/files` | 文档问答、批量输入、调优数据集上传 |
| Batch（文件输入） | `/compatible-mode/v1/batches` | 异步大批量推理，费用为实时调用的 50% |
| Batch Chat | `https://batch.dashscope.aliyuncs.com/compatible-mode/v1` | 单请求同步批量推理，限时 5 折 |
| Conversations | `/compatible-mode/v1/conversations` | 服务端会话存储，配合 Responses 使用 |
| Agents | `/compatible-mode/v1/agents` 等 | 创建 Agent、管理 Session、托管运行环境（当前仅北京地域） |

此外还有两类特殊入口：

- **应用调用**：已发布的智能体/工作流应用可通过 Responses 协议调用，`base_url` 为 `https://dashscope.aliyuncs.com/api/v2/apps/agent/{APP_ID}/compatible-mode/v1/`，支持同步与异步（`background=true`）模式，仅限华北2（北京）。
- **订阅套餐**：Token Plan 与 Coding Plan 各有专属 Base URL（见下文），API Key 与按量付费不互通。

## 接入地址与鉴权

### Base URL

推荐使用业务空间专属域名（超时 3600 秒，优于 DashScope 域名的 600 秒）：

```
https://{WorkspaceId}.{region}.maas.aliyuncs.com/compatible-mode/v1
```

`{WorkspaceId}` 在控制台「业务空间详情」页查看。支持地域：`cn-beijing`、`ap-southeast-1`、`us-east-1`、`eu-central-1`、`ap-northeast-1`、`cn-hongkong`。**各地域的 API Key、模型列表和域名不能跨地域混用。**

不同计费方案的 Base URL 相互隔离，必须与对应 API Key 配套使用：

| 计费方案 | API Key 前缀 | OpenAI 兼容 Base URL |
| --- | --- | --- |
| 按量付费 | `sk-` | `https://{WorkspaceId}.cn-beijing.maas.aliyuncs.com/compatible-mode/v1` |
| Token Plan | `sk-sp-` | `https://token-plan.cn-beijing.maas.aliyuncs.com/compatible-mode/v1` |
| Coding Plan | `sk-sp-` | `https://coding.dashscope.aliyuncs.com/v1` |

> **注意**：混用 Key 与 Base URL 会导致 401/403 鉴权错误或意外走按量计费通道扣费。旧域名 `dashscope.aliyuncs.com` 仍可用但不再推荐，自 2026 年 9 月 30 日起不再支持新特性；Responses 的旧路径 `/api/v2/apps/protocols/compatible-mode/v1/responses` 已停止维护，须迁移至 `/compatible-mode/v1/responses`。

### 鉴权

所有请求通过 HTTP Header 携带 API Key：

```
Authorization: Bearer $DASHSCOPE_API_KEY
```

建议将 Key 配置到环境变量，不要写入代码仓库或日志。Agents API 可选发送 `OpenAI-Beta: agents=v1` 以兼容 OpenAI Agents 客户端。

## 快速开始

```python
import os
from openai import OpenAI

client = OpenAI(
    api_key=os.environ["DASHSCOPE_API_KEY"],
    base_url="https://{WorkspaceId}.cn-beijing.maas.aliyuncs.com/compatible-mode/v1",
)

# Chat Completions
response = client.chat.completions.create(
    model="qwen4-max",
    messages=[{"role": "user", "content": "你好"}],
)
print(response.choices[0].message.content)

# Responses
response = client.responses.create(model="qwen4-max", input="你好")
print(response.output_text)
```

框架集成方面，LangChain（`langchain_openai`）、LangChain4j 等主流框架均可通过同样的三参数替换直接接入。

## 关键参数

### Chat Completions

- `model`（必填）、`messages`（必填），角色为 `system` / `user` / `assistant`。
- 多模态输入时 `content` 为数组，`type` 取 `text`、`image_url`、`input_audio`、`video`（图片列表）、`video_url`（视频文件）。
- `image_url.detail`：默认 `high`（上限 16777216 像素），`low`/`auto` 上限 2621440 像素；显式传入 `max_pixels` 时优先级更高。注意 `max_pixels` 在 Chat 协议中与 `image_url` 同级，与 DashScope 协议位置不同。
- `fps`：视频抽帧频率，范围 [0.1, 10]，默认 2.0（MiniMax-M3/M3.1-Flash 为 [0.2, 5]、默认 1）。

### Responses

相比 Chat Completions 的核心差异：

- `input` 可直接传字符串，也兼容 messages 数组；
- 传 `previous_response_id` 即可续接上一轮对话，无需自行拼接历史；
- 支持内置工具：联网搜索、网页抓取、代码解释器、文搜图、图搜图。

### Embedding

- `dimensions`：可选维度因模型而异，如 `qwen3.7-text-embedding` 默认 1024，可选 256–2560；`text-embedding-v2/v1` 固定 1536。
- 单次行数与单行 Token 上限因模型不同（如 `qwen3.7-text-embedding` 最多 20 行、单行 128K token）。

### Agents API

- 创建 Agent：`model`（必填）、`name`、`instructions`。
- 创建 Session：`agent_id`（必填）、`environment`（`{"type": "none"}` 表示无沙箱）、`input`、`stream`。
- HTTP 201 仅表示受理，应以 `agent.session.idle` 事件判断本轮执行结束。

## 限制与注意事项

1. **模型覆盖不完全一致**：Chat Completions 覆盖最广（Qwen 商业版/开源版、Qwen-VL/Coder/Omni 及 DeepSeek、Kimi、GLM、MiniMax 等）；Responses 支持列表更窄，非列表内模型仅有基础兼容能力，Agent 能力受限。实际可用性以控制台模型市场为准。
2. **三方直供模型**（硅基流动、月之暗面、快手万擎、稀宇科技等）仅在中国站华北2（北京）可用，且需先在控制台开通对应服务。
3. **多模态 Embedding 不支持 OpenAI 兼容接口**（`qwen3-vl-embedding`、`tongyi-embedding-vision` 系列），需走 DashScope 原生接口。
4. **稀疏向量静默失败**：Embedding 接口传入 `output_type=sparse` 会返回 HTTP 200 但 embedding 为空，务必改用 DashScope 接口。
5. **Coding Plan 禁止 API 直接调用**：其 OpenAI 兼容端点仅限交互式编程工具（OpenCode、Qwen Code、Cline、Codex 等）使用，用于自动化脚本或应用后端会导致订阅暂停或 Key 封禁。
6. **非文本能力不走此协议**：图像/视频生成、语音合成/识别、实时语音等需使用 DashScope 原生接口或 WebSocket，OpenAI 兼容协议仅覆盖文本类交互。

## 关联主题页

- [qwen api reference](../api/qwen-api-reference.md)
- [toolkits and frameworks](../api/toolkits-and-frameworks.md)
- [openai compatible agents api](../api/openai-compatible-agents-api.md)
- [application call](../api/application-call.md)
- [use chat client or development tool](../guides/use-chat-client-or-development-tool.md)
- [get started with models](../guides/get-started-with-models.md)
- [vector and sort](../api/vector-and-sort.md)
- [coding plan guide](../guides/coding-plan-guide.md)
- [token plan best practice](../guides/token-plan-best-practice.md)


