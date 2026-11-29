# model experience

`model experience` 是百炼平台统一的模型调用抽象层，为开发者提供一致的 API 接口与参数语义，屏蔽底层模型类型（文本、视觉、语音等）和部署细节。它支持同步推理、流式响应、批量请求及上下文管理，并通过 `model_id` 路由到具体模型实例。所有能力均基于 [原文标题](../../raw/model-user-guide/model-experience.md) 定义的路由结构实现。

## 支持的模型与功能

当前 `model experience` 覆盖以下模态类别，每类对应独立的子文档说明：
- 文本生成：包括大语言模型（LLM）的补全、聊天、工具调用等，详见 [原文标题](../../raw/model-user-guide/model-experience/text-generation-model.md)  
- 视觉生成：支持图像/视频生成、编辑与理解任务，详见 [原文标题](../../raw/model-user-guide/model-experience/image-and-video-generation.md)  
- 语音处理：涵盖 TTS、ASR、语音转写与音色克隆，详见 [原文标题](../../raw/model-user-guide/model-experience/speech-and-audio.md)  
- 向量服务：提供嵌入（embedding）与重排序（rerank）能力，适用于检索增强场景  
- 全模态（Omni-modal）：支持跨文本、图像、音频的联合理解与生成（实验性，部分模型需白名单）

> **注意**：`omni-modal` 类别在 [原文标题](../../raw/model-user-guide/model-experience/omni-modal.md) 中声明为“仅限内部灰度”，但该文档发布于 2024-03，而最新控制台权限策略已开放部分客户试用——请以实际 API 返回的 `403` 错误或 `model_not_found` 提示为准，勿依赖文档中的访问限制描述。

## 关键参数

所有请求共用以下核心参数（HTTP Header 或 JSON Body）：
- `model_id`: 必填，字符串，如 `qwen-max`、`wanx-v1`、`paraformer-realtime-v1`；值必须来自平台公开模型列表  
- `input`: 必填，结构体，格式依模态而异（如文本为 `{"prompt": "..."}`，图像为 `{"image_url": "..."}`）  
- `parameters`: 可选，控制生成行为（`temperature`, `top_p`, `max_tokens` 等），**非所有模型支持全部参数**，具体以各模态子文档为准  
- `stream`: 布尔值，启用流式响应（仅部分文本/语音模型支持）

## 使用方式

1. **HTTP POST 请求**：目标 URL 为 `https://dashscope.aliyuncs.com/api/v1/services/aigc/<service_type>/completions`，其中 `<service_type>` 由 `model_id` 自动推导（无需手动指定）  
2. **认证**：通过 `Authorization: Bearer <api_key>` 传递密钥  
3. **SDK 调用**（推荐）：使用 `dashscope` Python SDK v1.20.0+ 或 `@alibabacloud/dashscope-nodejs-sdk` v2.8.0+，自动适配模态与参数校验  
4. **调试**：控制台「API Playground」中选择模型后，自动生成完整 cURL 示例与参数表单  

## 限制和注意事项

- 单次请求 `input` 总大小上限为 16 MB（视觉/语音类模型可能更低，详见对应子文档）  
- 流式响应仅返回 `event: message` 和 `data: {...}` 格式，不包含 HTTP status code；客户端需监听 `event: error` 判断失败  
- 模型版本更新可能导致 `model_id` 行为变更（如 `qwen-plus` 升级至 v2.1 后默认启用更严格的安全过滤），建议在生产环境锁定 `model_version` 参数（若支持）  
- 所有计费按 token/千图/千秒等维度拆分，**同一 `model_id` 在不同模态下计费单元不同**（例如 `qwen-vl-plus` 的文本 token 与图像 token 分开计费）

## 来源文档

- [模型调用](../../raw/model-user-guide/model-experience.md)


