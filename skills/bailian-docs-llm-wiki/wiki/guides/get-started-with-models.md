# get started with models

百炼平台提供统一的模型服务入口，支持通过 API 调用多种大语言模型完成文本生成、对话、推理等任务。本文档汇总了开始使用模型服务所需的核心信息，帮助开发者快速了解可用模型、关键参数及接入方式。

## 支持的模型与功能

百炼平台提供多种模型供开发者选择，涵盖不同能力等级和应用场景。完整的模型清单及能力说明请参考 [开始使用](../../raw/model-user-guide/get-started-with-models.md) 中的「模型列表」和「选择模型」章节。

主要模型系列包括：

- **Qwen 系列**：通义千问系列模型，包括 qwen4-max 等版本，适用于通用文本生成、多轮对话、代码生成等场景。
- 其他模型可通过模型列表页面查看具体能力描述和适用场景。

> **注意**：模型列表会持续更新，建议以平台最新的模型列表页面为准，避免依赖硬编码的模型名称。

## 关键参数

调用模型 API 时，以下参数需要重点关注：

| 参数 | 说明 |
|------|------|
| `model` | 指定调用的模型名称，如 `qwen4-max` |
| `messages` | 对话消息列表，包含 role（system/user/assistant）和 content |
| `temperature` | 控制输出随机性，值越高输出越多样 |
| `max_tokens` | 限制单次生成的最大 token 数 |
| `top_p` | 核采样参数，与 temperature 配合使用 |

具体的参数取值范围和默认值因模型而异，详见各模型的独立文档页。

## 使用方式

### 1. 了解服务概览

在接入前，建议先阅读 [开始使用](../../raw/model-user-guide/get-started-with-models.md) 中的「模型服务概览」，了解平台整体架构和服务能力边界。

### 2. 选择模型并获取 API Key

根据业务需求选择合适的模型，在百炼控制台创建 API Key 用于鉴权。

### 3. 发起 API 调用

通过 HTTP 请求或 SDK 调用模型接口，基本流程：

```python
from openai import OpenAI

client = OpenAI(
    api_key="your-api-key",
    base_url="https://dashscope.aliyuncs.com/compatible-mode/v1"
)

response = client.chat.completions.create(
    model="qwen4-max",
    messages=[
        {"role": "user", "content": "你好"}
    ]
)
print(response.choices[0].message.content)
```

### 4. 处理错误与限流

生产环境中需妥善处理错误码和限流策略，确保服务稳定性。

## 限制和注意事项

### 限流

平台对 API 调用实施限流策略，超出配额将返回限流错误。具体的 QPM（每分钟请求数）和 TPM（每分钟 token 数）限制请参考 [开始使用](../../raw/model-user-guide/get-started-with-models.md) 中的「限流」章节。建议在客户端实现重试与退避机制。

### 地域与服务部署范围

模型服务的可用性因地域而异，部分模型可能仅在特定地域提供服务。部署前请确认目标地域的支持情况，详见「地域和服务部署范围」文档。

### 错误处理

常见错误码包括但不限于：鉴权失败、参数错误、模型不存在、限流等。完整的错误码列表及处理建议见「错误码」章节。

> **注意**：不同模型的上下文长度限制、输入输出格式要求可能存在差异，切换模型时务必核对对应模型的参数约束。

## 来源文档

- [开始使用](../../raw/model-user-guide/get-started-with-models.md)


