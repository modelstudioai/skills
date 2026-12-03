# application [support](support.md)

`application support` 是百炼平台为应用层调用提供的基础服务支持能力，涵盖模型推理、功能扩展、参数配置及生命周期管理等核心环节。它面向开发者提供统一的 API 接口与 SDK 封装，支撑 Web 应用、小程序、企业系统等多端集成场景。该能力依赖平台底层模型服务与资源调度机制，需配合正确的认证与配额策略使用。

## 支持的模型/功能

- 支持调用百炼全系列大模型（如 Qwen-Max、Qwen-Plus、Qwen-Turbo）及自定义微调模型（需已部署至应用环境）  
- 提供流式响应（`stream=true`）、[函数调用](../concepts/function-calling.md)（`tools`）、多轮对话状态保持（`conversation_id`）等高级功能  
- 支持文本生成、结构化输出（JSON Schema）、图像理解（多模态模型专属）等任务类型  
- 具体模型兼容性与功能矩阵详见 [服务支持](../../raw/application-user-guide/application-support.md)

## 关键参数

| 参数名 | 类型 | 必填 | 说明 |
|--------|------|------|------|
| `model` | string | 是 | 模型 ID，如 `qwen-max`；必须与 [服务支持](../../raw/application-user-guide/application-support.md) 中列出的可用模型一致 |
| `input` | object | 是 | 输入内容，结构为 `{ "messages": [...] }`，`messages` 遵循 OpenAI 兼容格式 |
| `parameters` | object | 否 | 包含 `temperature`、`top_p`、`max_tokens` 等控制参数；详细取值范围见 [服务支持](../../raw/application-user-guide/application-support.md) |

## 使用方式

1. **API 调用**：向 `https://dashscope.aliyuncs.com/api/v1/services/aigc/text-generation/generation` 发送 POST 请求，携带 `Authorization: Bearer <api_key>`  
2. **SDK 调用（Python）**：
   ```python
   from dashscope import Generation
   response = Generation.call(model='qwen-max', input={'messages': [{'role': 'user', 'content': '你好'}]})
   ```
3. 所有请求需通过百炼控制台「应用管理」中获取的 `API Key` 认证，且应用状态须为「已发布」

## 限制和注意事项

- 单次请求最大 `input` 长度为 32768 token（具体以所选模型实际支持为准）  
- 免费额度仅限新用户首月，超出后按用量计费；配额详情参见控制台「用量中心」  
- > **注意**：原始文档中提及的 `stream=false` 默认行为已废弃，当前默认为非流式，若需流式必须显式传入 `stream=true`；该变更未在 [服务支持](../../raw/application-user-guide/application-support.md) 中同步更新，请以 [常见问题](../../raw/application-user-guide/application-support/application-faq.md) 的最新说明为准  
- 自定义模型调用前，必须完成模型部署并绑定至目标应用，否则返回 `ModelNotDeployed` 错误  
- 不支持跨地域调用（例如华东1应用不可调用华北2部署的模型）

## 来源文档

- [服务支持](../../raw/application-user-guide/application-support.md)


