# OpenAI 兼容接口

OpenAI 兼容接口是阿里云百炼平台提供的一套标准化 API 协议，允许开发者直接使用 OpenAI SDK 或 HTTP 请求调用通义千问及第三方大模型。该接口旨在通过最小化代码改动（仅需调整 Base URL、API Key 和模型名称），帮助现有应用快速迁移至百炼服务，同时支持 Chat Completions、Responses、Agents 等多种交互模式。

## 应用场景与接口类型

在百炼平台中，OpenAI 兼容接口覆盖了从基础对话到复杂智能体构建的全链路需求，主要包含以下四种核心形态：

1.  **Chat Completions**：最通用的标准对话接口，适用于文本生成、多模态输入（图像、音频、视频）及常规问答场景。
2.  **Responses API**：Chat Completions 的演进版本，内置联网搜索、代码解释器等工具，自动管理对话历史，适合构建具备 Agent 能力的复杂应用。
3.  **Agents API**：面向自主执行任务的智能体开发，支持会话（Session）、环境（Environment）和密钥库（Vault）等资源管理，简化任务编排流程。
4.  **其他专用接口**：包括 Vision（视觉理解）、Embedding（向量嵌入）、File/Batch（文件处理与批量推理）等，均遵循 OpenAI 标准规范。

> **注意**：若需使用显式缓存、特定高级参数或稀疏向量输出等功能，建议改用 DashScope 原生接口。

## 关键配置与参数

### 1. 服务端点 (Base URL)
为确保稳定性与性能，生产环境强烈建议使用**业务空间专属域名**。格式如下：
`https://{WorkspaceId}.{Region}.maas.aliyuncs.com/compatible-mode/v1`

*   **常见地域**：
    *   华北2（北京）：`cn-beijing`
    *   新加坡：`ap-southeast-1`
    *   美国（弗吉尼亚）：`us-east-1`
*   **路径差异**：
    *   Chat: `/chat/completions`
    *   Responses: `/responses`
    *   Agents: `/agents` (具体子路径依资源而定)

> **迁移提示**：旧版通用域名 `dashscope.aliyuncs.com` 及旧版 Responses 路径已停止维护，请尽快迁移至新版专属域名。

### 2. 认证方式
所有请求必须通过 HTTP Header 进行身份验证：
```http
Authorization: Bearer <YOUR_API_KEY>
```
*   **API Key 来源**：需在百炼控制台对应地域创建。
*   **地域绑定**：API Key 与地域严格绑定，跨地域调用将导致 `401 InvalidApiKey` 错误。
*   **Token Plan 用户**：若使用订阅制 Token Plan，需使用以 `sk-sp-` 开头的专属 Key，并配合对应的 Base URL。

### 3. 核心请求参数
不同接口的参数命名略有差异，但逻辑一致：

| 参数 | 说明 | 备注 |
| :--- | :--- | :--- |
| `model` | **必选**。指定模型 ID | 如 `qwen-plus`, `qwen-max`, `deepseek-v3` 等。 |
| `messages` / `input` | **必选**。对话内容 | Chat 接口用 `messages` 数组；Responses 接口可用 `input` 字符串或数组。 |
| `max_tokens` | 限制输出长度 | 部分模型（如 qwen4-max）可能包含思维链长度，需注意区分。 |
| `temperature` | 采样温度 | 范围通常为 [0, 2)，具体取决于模型。 |
| `tools` | 工具定义 | Responses API 对内置工具（web_search, code_interpreter）支持更完善。 |
| `enable_thinking` | 开启深度思考 | 针对 Qwen3+ 系列模型，设为 `true` 可启用推理过程，影响 Token 消耗。 |

## 开发者接入指南

### Python SDK 示例 (Chat Completions)
只需初始化客户端时修改 `base_url` 和 `api_key`，其余代码与 OpenAI 官方示例完全一致。

```python
import os
from openai import OpenAI

client = OpenAI(
    # 替换为百炼控制台获取的 API Key
    api_key=os.getenv("DASHSCOPE_API_KEY"),
    # 替换为实际的业务空间 ID 和地域
    base_url="https://{WorkspaceId}.cn-beijing.maas.aliyuncs.com/compatible-mode/v1",
)

completion = client.chat.completions.create(
    model="qwen-plus",
    messages=[{"role": "user", "content": "你好，请介绍一下百炼平台"}]
)
print(completion.choices[0].message.content)
```

### Python SDK 示例 (Responses API - 带工具)
Responses API 简化了上下文管理，支持直接调用内置工具。

```python
response = client.responses.create(
    model="qwen3.8-max",
    input="今天北京的天气怎么样？",
    tools=[{"type": "web_search"}],  # 启用联网搜索
)
print(response.output_text)
```

### Agents API 快速开始
创建 Agent 并通过流式接收响应：

```python
# 1. 创建 Agent
agent = client.beta.agents.create(
    model="qwen3.8-max",
    name="my-agent",
    instructions="你是一个简洁的助手。"
)

# 2. 创建 Session 并流式输出
stream = client.beta.agents.sessions.create(
    agent_id=agent.id,
    environment={"type": "none"},
    input="用一句话介绍你自己。",
    stream=True
)

for event in stream:
    if event.type == "agent.session.turn.output_text.delta":
        print(event.delta, end="", flush=True)
    elif event.type == "agent.session.idle":
        break
```

## 限制与注意事项

1.  **上下文窗口**：Responses API 的最大输入上下文约为模型窗口的 80%，预留 20% 给工具调用和推理。超出部分会自动截断而不报错。
2.  **限流策略**：
    *   **同步接口**：主流模型采用动态 TPM/RPM 限流，随账号消费档位调整。达到限额后可能返回 `429 Too Many Requests`。
    *   **异步/Batch**：Batch File API 费用为实时的 50%，但非实时响应。
3.  **功能差异**：
    *   OpenAI 兼容接口**不支持**稀疏向量输出（Embedding）。
    *   部分高级特性（如显式缓存控制、特定多模态格式）仅在 DashScope 原生接口中完整支持。
4.  **错误排查**：遇到错误时，请务必保留响应头中的 `x-request-id` 以便技术支持定位问题。常见错误包括 `401`（Key 无效或地域不匹配）、`404`（模型不存在或路径错误）、`429`（触发限流）。

## 关联主题页

- [qwen api reference](../api/qwen-api-reference.md)
- [toolkits and frameworks](../api/toolkits-and-frameworks.md)
- [get started with models](../guides/get-started-with-models.md)
- [openai compatible agents api](../api/openai-compatible-agents-api.md)
- [token plan guide](../guides/token-plan-guide.md)


