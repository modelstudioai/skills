# get started with models

百炼平台提供多种大模型服务，涵盖文本生成、多模态理解等能力。本文档帮助开发者快速了解平台支持的模型体系、调用方式及关键限制，以便高效接入和使用模型 API。

## 支持的模型与功能

百炼平台提供丰富的模型选择，包括通义千问系列（如 qwen4-max）及其他第三方模型。完整的可用模型清单可参考 [开始使用](../../raw/model-user-guide/get-started-with-models.md) 中的模型列表部分。

主要能力包括：

- **文本生成**：对话、摘要、翻译、代码生成等
- **多模态理解**：图像、文档等输入的理解与分析
- **模型选择指导**：根据任务场景选择合适的模型规格

开发者可通过平台的「选择模型」指引，按能力维度（推理、创作、编码等）和成本维度筛选最适合的模型。

## 关键参数与使用方式

调用模型 API 时，需关注以下核心要素：

| 要素 | 说明 |
|------|------|
| **model** | 指定调用的模型 ID，如 `qwen4-max` |
| **API Key** | 通过百炼控制台获取，用于鉴权 |
| **Endpoint** | 根据部署地域选择对应的服务地址 |
| **messages** | 对话上下文，支持 system / user / assistant 角色 |

基本调用流程：

1. 在百炼控制台开通模型服务并获取 API Key
2. 确认目标模型的 model ID（参见 [开始使用](../../raw/model-user-guide/get-started-with-models.md) 中的模型列表）
3. 构造请求并通过 [OpenAI 兼容接口](../concepts/openai-compatible-interface.md)或 DashScope SDK 发起调用
4. 处理返回结果，注意错误码和限流策略

## 限制与注意事项

### 限流

每个模型对单账号有 QPM（每分钟请求数）和 TPM（每分钟 Token 数）限制。超出限额会返回限流错误，建议在客户端实现退避重试逻辑。详细的限流规则见 [开始使用](../../raw/model-user-guide/get-started-with-models.md) 中的限流章节。

### 地域与部署范围

不同模型在不同地域的可用性可能不同。调用前请确认所选模型在目标地域已部署，避免因区域不匹配导致请求失败。

### 错误处理

常见错误码包括鉴权失败、参数校验错误、模型不存在、限流等。建议对照平台错误码文档进行排查，避免盲目重试。

> **注意**：模型列表和能力会持续更新，开发时请以平台最新的模型列表为准，不要硬编码模型版本信息。

## 来源文档

- [开始使用](../../raw/model-user-guide/get-started-with-models.md) · [官网](https://help.aliyun.com/zh/model-studio/get-started-with-models)


