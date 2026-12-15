# OpenAI 兼容接口

OpenAI 兼容接口是阿里云百炼平台提供的一套标准化 API 协议，允许开发者直接使用 OpenAI SDK 或 HTTP 请求调用 Qwen 系列及第三方大模型。通过仅修改 `base_url`、`api_key` 和 `model` 参数，即可实现现有应用的低成本迁移与集成。

## 核心应用场景

在百炼平台中，OpenAI 兼容接口覆盖了从基础对话到复杂智能体构建的全场景需求：

1.  **文本生成与多轮对话**
    *   **Chat Completions**：标准 `/chat/completions` 端点，适用于传统的单轮或多轮对话场景，支持流式输出。
    *   **Responses API**：演进版接口（`/responses`），内置联网搜索、代码解释器等 Agent 原生工具，并通过 `previous_response_id` 自动管理上下文历史，简化了状态维护逻辑。

2.  **多模态理解**
    *   支持 Qwen-VL、Qwen-Omni 等模型。通过在 `messages` 的 `content` 字段中传入 `image_url`、`video_url` 或 `input_audio`，实现图像分析、视频摘要及音频转写等功能。

3.  **向量化与检索增强 (RAG)**
    *   通过 Embedding 接口（如 `text-embedding-v4`）将文本转换为向量，用于构建语义检索系统。注意：多模态 Embedding 模型暂不支持此兼容接口。

4.  **文件处理与批量推理**
    *   **File API**：上传文档以支持长上下文问答（如 Qwen-Long）。
    *   **Batch API**：支持异步批量推理任务，费用仅为实时调用的 50%，适合大规模离线数据处理。

5.  **智能体 (Agents) 开发**
    *   通过 Agents API 创建和管理具备工具调用能力的智能体，支持会话持久化、环境沙箱配置及密钥库管理。

6.  **框架集成**
    *   原生支持 LangChain、LlamaIndex 等主流应用开发框架，只需配置对应的 OpenAI 兼容客户端即可接入百炼服务。

## 关键配置与参数

使用 OpenAI 兼容接口时，需重点配置以下三个核心参数：

### 1. Base URL (接入地址)
百炼推荐优先使用**业务空间专属域名**以提升稳定性和性能。

*   **推荐格式**：`https://{WorkspaceId}.{Region}.maas.aliyuncs.com/compatible-mode/v1`
*   **地域映射示例**：
    *   北京：`cn-beijing`
    *   新加坡：`ap-southeast-1`
    *   弗吉尼亚：`us-east-1`
    *   东京：`ap-northeast-1`
*   **旧域名说明**：`dashscope.aliyuncs.com` 仍可用但不再支持新特性，建议尽快迁移至上述新域名。

### 2. API Key
*   必须使用阿里云百炼控制台生成的 API Key。
*   建议在环境变量中配置为 `DASHSCOPE_API_KEY`，并在初始化客户端时读取，避免硬编码泄露风险。

### 3. Model Name
*   替换为百炼支持的模型名称，例如：
    *   旗舰文本模型：`qwen-max`, `qwen-plus`, `qwen-turbo`
    *   最新模型：`qwen4-max`, `qwen3.8-flash`
    *   多模态模型：`qwen-vl-max`, `qwen-omni-turbo`
    *   第三方模型：`deepseek-v3`, `kimi-k2` 等（需确认地域可用性）

### 常用高级参数
*   **messages / input**：传递上下文信息。Responses API 支持更简化的 `EasyInputMessage` 格式。
*   **tools**：定义函数调用或启用内置工具（如 `web_search`, `code_interpreter`）。
*   **reasoning.effort**：控制思考强度（`low`, `high`, `xhigh`），适用于支持深度思考的模型。
*   **max_tokens**：限制输出长度。部分模型该参数同时限制回复内容和思维链长度。

## 快速开始示例

### Python (OpenAI SDK)

```python
import os
from openai import OpenAI

# 初始化客户端
client = OpenAI(
    api_key=os.getenv("DASHSCOPE_API_KEY"),
    # 请替换 {WorkspaceId} 为您的实际业务空间 ID
    base_url="https://{WorkspaceId}.cn-beijing.maas.aliyuncs.com/compatible-mode/v1",
)

# 调用 Chat Completions
completion = client.chat.completions.create(
    model="qwen-plus",
    messages=[{"role": "user", "content": "你好，请介绍一下百炼平台"}]
)
print(completion.choices[0].message.content)

# 调用 Responses API (带内置工具)
response = client.responses.create(
    model="qwen-max",
    input="今天北京的天气怎么样？",
    tools=[{"type": "web_search"}]
)
print(response.output_text)
```

### CLI 命令行 (`bl`)

百炼 CLI 也封装了 OpenAI 兼容能力，可直接在终端调用：

```bash
# 文本对话
bl text chat --model qwen-plus --prompt "你好"

# 指定工作空间和地域
bl text chat --workspace-id <your_workspace_id> --region cn-beijing --model qwen-max --prompt "解释量子计算"
```

## 注意事项与限制

1.  **三方模型地域限制**：DeepSeek、Kimi 等三方直供模型通常仅在中国站华北2（北京）地域可用，且需在控制台开通授权。
2.  **限流策略**：百炼采用动态与静态结合的限流机制。同步请求受 TPM/RPM 限制，超出可能返回 429 错误；异步批量任务则进入排队状态。
3.  **Beta Header**：虽然部分 OpenAI 客户端可能发送 `OpenAI-Beta: agents=v1`，但百炼 Agents API 不依赖此 Header，鉴权完全由 `Authorization` 和工作空间路由决定。
4.  **错误排查**：遇到 API 错误时，请保留响应头中的 `x-request-id` 以便提交工单查询。

## 关联主题页

- [qwen api reference](../api/qwen-api-reference.md)
- [toolkits and frameworks](../api/toolkits-and-frameworks.md)
- [openai compatible agents api](../api/openai-compatible-agents-api.md)
- [get started with models](../guides/get-started-with-models.md)
- [cli capabilities](../guides/cli-capabilities.md)


