# OpenAI 兼容接口

OpenAI 兼容接口是百炼平台提供的一组与 OpenAI API 协议对齐的服务端点，开发者只需修改 `api_key`、`base_url` 和 `model` 三个参数，即可将现有基于 OpenAI SDK 的代码无缝迁移至百炼，调用 Qwen 系列及第三方模型。该接口体系覆盖 Chat Completions、Responses、Vision、Embedding、Files、Batch、Conversations 等能力，是百炼平台上迁移成本最低、生态兼容性最广的接入方式。

---

## 接口族与支持范围

| 接口 | 用途 | 主要支持模型 |
|------|------|-------------|
| **Chat Completions** | 文本对话、function calling、[流式输出](streaming-output.md) | Qwen 商业版/开源版、Qwen-VL、Qwen-Coder、DeepSeek、Kimi、GLM、MiniMax 等 |
| **Responses** | Agent 原生能力、内置工具（联网搜索、代码解释器）、上下文自动托管 | qwen4-max、qwen3.8/3.7/3.6/3.5 系列、deepseek-v4、glm-5.x、kimi-k3 等 |
| **Vision** | 图像理解 | Qwen-VL、QVQ、Qwen-OCR |
| **Embedding** | 文本向量化 | text-embedding-v1~v4、qwen3.7-text-embedding(-flash) |
| **Files** | 文件上传/查询/删除 | Qwen-Long、Qwen-Doc-Turbo、Batch、fine-tune |
| **Batch** | 低成本批量推理（5 折） | 千问 Max/Plus/Flash/Long、多模态、向量模型 |
| **Conversations** | 跨设备会话持久化 | 配合 Responses API 使用 |
| **Images** | 图像生成（部分新模型） | Qwen-Image 系列 |

**不支持 OpenAI 兼容接口的例外**：Qwen-Audio（仅 DashScope）、多模态 Embedding（qwen3-vl-embedding 等）、qwen-deep-research（仅 Python DashScope SDK）。

---

## 服务端点与鉴权

### Base URL

路径统一为 `/compatible-mode/v1`，后接具体资源路径（如 `/chat/completions`、`/responses`、`/embeddings`）。

**推荐使用业务空间专属域名**（更高吞吐、流量隔离）：

```
https://{WorkspaceId}.<region>.maas.aliyuncs.com/compatible-mode/v1
```

各地域示例：

| 地域 | 域名后缀 |
|------|---------|
| 华北2（北京） | `cn-beijing.maas.aliyuncs.com` |
| 新加坡 | `ap-southeast-1.maas.aliyuncs.com` |
| 美国（弗吉尼亚） | `us-east-1.maas.aliyuncs.com` |
| 东京 | `ap-northeast-1.maas.aliyuncs.com` |
| 法兰克福 | `eu-central-1.maas.aliyuncs.com` |

`{WorkspaceId}` 在控制台「业务空间详情」页获取。旧域名 `dashscope.aliyuncs.com/compatible-mode/v1` 仍可用但建议迁移。

**不同计费方案的 Base URL 不同**：

| 方案 | Base URL（以北京为例） |
|------|----------------------|
| 按量计费 | `https://{WorkspaceId}.cn-beijing.maas.aliyuncs.com/compatible-mode/v1` |
| Token Plan | `https://token-plan.cn-beijing.maas.aliyuncs.com/compatible-mode/v1` |
| Coding Plan | `https://coding.dashscope.aliyuncs.com/v1` |

> Token Plan / Coding Plan 仅限 AI 编程工具交互式使用，不能用于后端服务。三种方案的 API Key **互不通用**。

### API Key

- 在目标地域控制台创建，`sk-` 前缀，推荐存入环境变量 `DASHSCOPE_API_KEY`。
- **API Key 按地域绑定**：Key 必须与 Base URL 属于同一地域，否则返回 HTTP 401（`invalid_api_key`），此错误表示地域不匹配而非 Key 失效。
- 账号 + 地域维度最多 50 个 Key；客户端不可信环境请使用临时 API Key（最长 1800 秒）。

---

## 核心参数

### 标准参数（Chat Completions）

| 参数 | 说明 |
|------|------|
| `model` | 模型 ID，如 `qwen-plus`、`qwen-max`、`qwen-turbo`、`qwen-mt-plus` |
| `messages` | 对话消息列表，含 `role`（system/user/assistant/tool）和 `content` |
| `temperature` | 采样温度，`[0, 2]`，控制输出随机性 |
| `top_p` | 核采样概率阈值，与 temperature 二选一调整 |
| `max_tokens` | 单次生成最大 token 数 |
| `stream` | 是否启用 SSE [流式输出](streaming-output.md) |
| `tools` | 工具/函数定义列表，用于 function calling |

### 百炼扩展参数

非 OpenAI 标准参数需通过特定方式传入：

| 参数 | 说明 | 传入方式 |
|------|------|---------|
| `enable_thinking` | 开启思考模式，思考内容通过 `reasoning_content` 字段返回 | Python: `extra_body`；Node.js: 顶层参数 |
| `reasoning_effort` | 思考深度（low/medium/high/xhigh），因模型而异 | 同上 |
| `translation_options` | Qwen-MT 翻译选项（source_lang、target_lang、terms 等） | `extra_body` |
| `vl_high_resolution_images` | GUI-Plus 高分辨率模式 | `extra_body` |

---

## 典型使用场景

### 1. 快速迁移已有 OpenAI 项目

仅需三处改动即可完成迁移：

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
)
for chunk in completion:
    print(chunk.choices[0].delta.content or "", end="")
```

### 2. 统一接入第三方模型

百炼通过同一套 OpenAI 兼容接口聚合 DeepSeek、Kimi、GLM、MiniMax、Stepfun 等多家供应商，切换 `model` 即可调用不同模型，无需对接多个 API。直供供应商模型需先在控制台模型市场开通授权，且仅华北2（北京）可用。

### 3. 专用任务模型调用

意图理解（tongyi-intent-detect-v3）、GUI 自动化（gui-plus）、OCR（qwen3.5-ocr）、机器翻译（qwen-mt-plus）等专用模型均通过 OpenAI 兼容接口调用，扩展参数经 `extra_body` 传入。例如翻译：

```python
completion = client.chat.completions.create(
    model="qwen-mt-plus",
    messages=[{"role": "user", "content": "待翻译文本"}],
    extra_body={"translation_options": {
        "source_lang": "Chinese",
        "target_lang": "English",
        "terms": [{"source": "石墨烯", "target": "graphene"}]
    }}
)
```

### 4. 第三方聊天客户端与 AI 编程工具

Cursor、VS Code、Claude Code、Codex、OpenCode、Qwen Code 等工具均可通过配置 Base URL 和 API Key 接入百炼。多数工具只填 Base URL，**不要追加 `/chat/completions`**（VS Code Custom Endpoint 例外，需完整路径）。部分工具已内置百炼 provider，选择后粘贴 Key 即可。

### 5. Responses 接口——内置工具与上下文托管

需要联网搜索、代码解释器等内置工具且不想自行编排工具链时，使用 Responses 接口（`/compatible-mode/v1/responses`）。该接口自动管理对话历史，无需手动拼接 messages。配合 Conversations 接口可实现跨设备会话持久化。

### 6. LangChain 等框架集成

LangChain（Python / JavaScript / Java）可通过 OpenAI 兼容接口直接对接百炼模型，配置 `openai_api_base` 和 `openai_api_key` 即可。

---

## 限制与注意事项

- **兼容性边界**：仅覆盖 OpenAI 协议核心子集，不保证与官方 API 100% 行为一致，边缘特性以百炼文档为准。
- **功能不对等**：Responses 的内置工具在 Chat Completions 中不可用；DashScope 的部分高级参数在兼容接口中可能被忽略。
- **对话历史管理**：Chat

## 关联主题页

- [qwen api reference](../api/qwen-api-reference.md)
- [toolkits and frameworks](../api/toolkits-and-frameworks.md)
- [use chat client or development tool](../guides/use-chat-client-or-development-tool.md)
- [more models](../api/more-models.md)
- [image generation](../api/image-generation.md)
- [qwen mt translation models](../api/qwen-mt-translation-models.md)
- [preparations](../api/preparations.md)
- [use cases](../guides/use-cases.md)


