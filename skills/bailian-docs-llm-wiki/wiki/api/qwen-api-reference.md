# qwen api reference

百炼平台为 Qwen 系列文本生成模型提供多种 API 接口，覆盖 OpenAI 兼容、Anthropic 兼容及原生 DashScope 协议。开发者可根据现有技术栈和功能需求选择合适的接入方式，实现对话补全、工具调用、联网搜索等能力。本文汇总各接口的核心差异与使用要点，帮助快速完成集成。

## 支持的接口协议

百炼当前提供四种文本生成 API 接口，详见 [文本生成模型API参考](../../raw/model-api-reference/qwen-api-reference.md)：

| 接口 | 适用场景 | 特点 |
|------|---------|------|
| **OpenAI 兼容 Chat Completions** | 已有 OpenAI SDK 集成的项目迁移 | 与 OpenAI 客户端库直接兼容，迁移成本最低 |
| **OpenAI 兼容 Responses** | 需要内置工具（联网搜索、代码解释器、网页提取）的场景 | 自动管理对话历史，无需手动维护上下文 |
| **Anthropic 兼容 Messages** | 使用 Anthropic SDK 的项目 | 支持思考（thinking）和工具调用 |
| **DashScope** | 需要完整功能集或深度定制的场景 | 百炼原生接口，参数支持最全面 |

## 关键参数说明

各接口共享的核心参数包括：

- **model**：指定调用的模型名称（如 `qwen-plus`、`qwen-max`、`qwen-turbo` 等）。
- **messages**：对话消息列表，包含 `role`（system / user / assistant / tool）和 `content`。
- **temperature**：采样温度，控制输出随机性，取值范围通常为 `[0, 2]`。
- **top_p**：核采样概率阈值，与 temperature 二选一调整即可。
- **max_tokens**：单次生成的最大 token 数。
- **stream**：是否启用[流式输出](../concepts/streaming-output.md)（SSE），适用于实时交互场景。
- **tools**：工具/函数定义列表，用于 function calling。

> **注意**：DashScope 原生接口的参数命名和结构与 [OpenAI 兼容接口](../concepts/openai-compatible-api.md)存在差异（如使用 `input.messages` 而非顶层 `messages`），具体以各接口文档为准。关于完整的参数列表和默认值，请参阅 [文本生成模型API参考](../../raw/model-api-reference/qwen-api-reference.md) 中链接的各子文档。

## 使用方式

### 选择接口的建议

1. **快速迁移**：如果现有代码基于 OpenAI Python/Node SDK，优先使用 **Chat Completions** 接口，仅需修改 `base_url` 和 `api_key`。
2. **内置工具需求**：若需要联网搜索或代码执行且不想自行编排工具链，使用 **Responses** 接口。
3. **最大灵活性**：需要访问百炼特有参数（如增量输出控制、特定插件配置等），使用 **DashScope** 原生接口。

### 基本调用流程

```text
1. 获取 API Key（百炼控制台 → API Key 管理）
2. 设置 base_url 指向百炼端点
3. 构造请求体（model + messages + 可选参数）
4. 发送 HTTP POST 请求或通过 SDK 调用
5. 解析响应（同步返回或 SSE 流式读取）
```

各协议的端点地址、认证方式和请求/响应格式详见 [文本生成模型API参考](../../raw/model-api-reference/qwen-api-reference.md) 所引用的子页面。

## 限制和注意事项

- **接口功能不对等**：并非所有参数在所有接口中都可用。例如 Responses 接口的内置工具在 Chat Completions 中不可直接使用；DashScope 的部分高级参数在兼容接口中可能被忽略。
- **对话历史管理**：Chat Completions 和 DashScope 需要调用方自行拼接历史消息；Responses 接口自动管理，但需注意其会话生命周期和过期策略。
- **模型可用性**：不同接口支持的模型列表可能不完全一致，上线前请确认目标模型在所选接口中可用。
- **速率与配额**：所有接口共享账号级别的 RPM/TPM 限制，高并发场景需提前申请配额提升。
- **兼容性边界**：OpenAI/Anthropic 兼容接口仅覆盖对应协议的核心子集，不保证与官方 API 100% 行为一致，涉及边缘特性时请以百炼文档为准。

## 来源文档

- [文本生成模型API参考](../../raw/model-api-reference/qwen-api-reference.md)


