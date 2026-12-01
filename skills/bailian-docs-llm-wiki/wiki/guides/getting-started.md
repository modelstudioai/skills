# getting started

百炼平台提供统一的 API 接口与 CLI 工具，支持快速接入大模型能力。本文档面向开发者，说明基础使用路径、关键参数含义、功能边界及常见约束。所有操作均需完成 [安装与鉴权](getting-started/installation.md) 后方可进行。

## 支持的模型/功能

当前支持调用 Qwen 系列（如 qwen-max、qwen-plus、qwen-turbo）、Yi 系列及部分第三方开源模型（通过 `model` 参数指定）。文本生成、流式响应、[函数调用](../concepts/function-calling.md)（function calling）和多轮对话上下文管理为默认启用功能。图像理解（multimodal）仅限 qwen-vl-plus 等特定模型，详见 [概览](getting-started/overview.md)。> **注意**：文档 1 中未列出具体模型列表，实际可用模型以 [快速开始](getting-started/quickstart.md) 中的 `--model` 示例为准，部分旧版文档提及的 `qwen-14b-chat` 已下线，请勿参考过时示例。

## 关键参数

- `model`: 必填，字符串，如 `"qwen-max"`；不区分大小写但建议小写  
- `input`: 必填，结构为 `{ "messages": [...] }`，`messages` 为角色（`user`/`assistant`/`system`）与内容组成的数组  
- `parameters.temperature`: 可选浮点数（0.0–2.0），默认 0.85；值越低输出越确定  
- `stream`: 布尔值，设为 `true` 启用 SSE 流式响应，需按 [快速开始](getting-started/quickstart.md) 中的解析逻辑处理 chunk  
- `tools`: 数组，用于[函数调用](../concepts/function-calling.md)，格式与 OpenAI 兼容，定义方式见 [概览](getting-started/overview.md)

## 使用方式

推荐优先使用 CLI 工具验证流程：  
```bash
bailian chat --model qwen-turbo --input '{"messages":[{"role":"user","content":"你好"}]}'
```  
API 调用需携带 `Authorization: Bearer <api_key>` 头，Endpoint 为 `https://dashscope.aliyuncs.com/api/v1/services/aigc/text-generation/generation`。完整请求示例与错误码说明请参阅 [快速开始](getting-started/quickstart.md)。

## 限制和注意事项

- 单次请求 `messages` 总 token 数上限为 32768（qwen-max）或 8192（qwen-turbo），超出将返回 `400 Bad Request`  
- 流式响应中 `delta.content` 可能为空字符串（尤其在[函数调用](../concepts/function-calling.md)场景），客户端须容错处理  
- 免费额度仅限新用户首月，配额耗尽后请求将失败，状态码为 `429`；配额详情见 [安装与鉴权](getting-started/installation.md)  
- 所有请求受地域限制：目前仅华东1（杭州）区域 endpoint 生效，其他 region 返回 `403 Forbidden`

## 来源文档

- [开始使用](../../raw/cli/getting-started.md)


