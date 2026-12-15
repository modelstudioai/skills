# model experience text generation model

百炼平台的文本生成模型（如 Qwen Plus、Max、Flash 系列）不仅支持纯文本交互，还具备强大的多模态理解能力，可直接处理图像和视频输入。这些模型通过统一的接口提供深度思考、工具调用、结构化输出及长上下文处理等核心功能，开发者可根据对效果、成本和响应速度的不同需求灵活选择模型与配置参数。

## 支持的模型与核心功能

### 通用模型选型
Qwen 系列主力模型均支持文本、图像和视频输入，并以文本回答。无需因输入包含多媒体内容而切换至专门的 VL 模型。
*   **效果优先**：`qwen4-max`，适合高难度推理和复杂理解任务。
*   **均衡之选**：`qwen3.7-plus`，兼顾性能与成本。
*   **成本优先**：`qwen3.8-flash`，适合高频、低延迟场景，使用前需确认效果满足业务需求。

此外，平台也支持第三方模型如 `kimi-k3`（长程编程）和 `glm-5.3`（智能体任务）。具体模型的输入模态限制和地域可用性请查阅对应文档。

### 关键特性
1.  **深度思考 (Deep Thinking)**：模型在回答前进行逐步推理，显著提升逻辑推理、数学计算等复杂任务的准确性。可通过 `enable_thinking` 参数控制开启或关闭（混合模式），部分模型仅支持强制思考模式。详见 [深度思考](../../raw/model-user-guide/model-experience/text-generation-model/deep-thinking.md)。
2.  **视觉理解**：支持单图或多图输入，适用于图像描述、视觉问答、物体定位等任务。视频输入同样支持，模型可分析画面内容并结合文字指令完成任务。详见 [图像与视频理解](../../raw/model-user-guide/model-experience/text-generation-model/vision.md)。
3.  **工具调用 (Tool Calls)**：
    *   **Function Calling**：对接自定义函数或业务 API。
    *   **内置工具**：包括联网搜索 (`web_search`)、网页抓取 (`web_extractor`)、代码解释器 (`code_interpreter`)、文搜图/图搜图、知识检索 (`file_search`) 以及 MCP 协议支持。
    *   **注意**：启用网页抓取时通常必须同时开启联网搜索工具；代码解释器在 Chat Completions API 中仅支持特定模型且需开启思考模式。
4.  **结构化输出**：确保模型输出标准 JSON 格式，避免解析错误。支持 JSON Object 模式（保证是合法 JSON）和 JSON Schema 模式（严格遵循指定结构）。详见 [结构化输出](../../raw/model-user-guide/model-experience/text-generation-model/qwen-structured-output.md)。
5.  **专项模型**：针对特定场景优化的模型，如 Qwen-Long（超长文档）、Qwen-MT（翻译）、Qwen-Coder（代码）、Qwen-Character（角色扮演）等。

## 使用方式与关键参数

### API 调用基础
所有模型调用均需配置 API Key。推荐使用 [OpenAI 兼容接口](../concepts/openai-compatible-interface.md)或 DashScope SDK。
*   **消息结构**：请求由 `messages` 数组构成，包含 `system`（可选，设定角色）、`user`（用户输入）和 `assistant`（历史回复）角色。
*   **多轮对话**：API 是无状态的，需在每次请求中显式传入完整的历史对话消息以维持上下文。

### 常用参数示例
*   **流式输出**：设置 `stream=True` 以实时接收生成片段，提升用户体验并避免超时。若需获取 Token 消耗统计，需设置 `stream_options={"include_usage": True}`。
*   **Partial Mode (前缀续写)**：用于代码补全或文本续写。将最后一条消息的 `role` 设为 `assistant`，并在其 `content` 中提供前缀，同时设置 `"partial": true"`。
*   **思维链摘要与加密**：对于 `qwen4-max`，可开启 `thinking_display="summarized"` 返回思维链摘要，并通过 `preserve_thinking=true` 回传密文以在多轮对话中恢复历史思考状态。

### 上下文缓存 (Context Cache)
为降低重复计算成本，支持两种缓存模式：
*   **显式缓存**：通过 `prompt_cache_breakpoint` 或 `cache_control` 标记固定前缀，命中确定，有效期通常为 5 分钟或 1 小时。创建缓存费用较高，但命中后大幅降低输入成本。
*   **隐式缓存**：系统自动识别公共前缀，无需配置，但不保证命中。
> **注意**：显式缓存与隐式缓存在单个请求中互斥，只能应用其中一种模式。Qwen4 系列和 kimi-k3 系列支持更灵活的 TTL 设置。

## 限制与注意事项

1.  **地域限制**：部分专项模型（如 Qwen-Long, Qwen-Doc-Turbo, GUI-Plus, Tongyi-Xiaomi-Analysis）目前仅支持华北2（北京）地域，需使用对应地域的 API Key。
2.  **模型兼容性差异**：
    *   **结构化输出**：JSON Schema 模式仅支持部分模型，且某些模型仅在非思考模式下支持结构化输出。
    *   **工具调用**：不同工具（如代码解释器、网页抓取）支持的模型列表不同，且在不同 API 接口（Chat Completions vs Responses）中的启用参数可能存在差异。例如，Responses API 支持更多高级工具组合。
    *   **SDK 版本**：DashScope Java SDK 2.x 与 3.0.0 版本的包路径导入有显著区别，需注意适配。
3.  **计费说明**：
    *   流式与非流式计费规则一致。
    *   显式缓存创建 Token 按输入单价的 125% 计费，命中按 10% 计费；隐式缓存命中按 20% 计费。
    *   文件上传本身不产生费用，但引用文件内容进行推理时，文件内容的 Token 数会计入每次请求的输入 Token。
4.  **最佳实践**：
    *   建议始终设置 `system` 消息以明确模型行为准则。
    *   在处理长文档时，优先使用 Qwen-Long 的文件引用机制而非直接粘贴全文，以优化上下文管理。
    *   使用 Partial Mode 时，确保前缀内容准确无误，模型将从该点开始无缝续写。

## 来源文档

- [文本生成与视觉理解](../../raw/model-user-guide/model-experience/text-generation-model.md) · [官网](https://help.aliyun.com/zh/model-studio/text-generation-model)
- [概述](../../raw/model-user-guide/model-experience/text-generation-model/text-generation.md) · [官网](https://help.aliyun.com/zh/model-studio/text-generation)
- [图像与视频理解](../../raw/model-user-guide/model-experience/text-generation-model/vision.md) · [官网](https://help.aliyun.com/zh/model-studio/vision)
- [多轮对话](../../raw/model-user-guide/model-experience/text-generation-model/multi-round-conversation.md) · [官网](https://help.aliyun.com/zh/model-studio/multi-round-conversation)
- [思维链摘要与加密](../../raw/model-user-guide/model-experience/text-generation-model/cot-summary.md) · [官网](https://help.aliyun.com/zh/model-studio/cot-summary)
- [深度思考](../../raw/model-user-guide/model-experience/text-generation-model/deep-thinking.md) · [官网](https://help.aliyun.com/zh/model-studio/deep-thinking)
- [结构化输出](../../raw/model-user-guide/model-experience/text-generation-model/qwen-structured-output.md) · [官网](https://help.aliyun.com/zh/model-studio/qwen-structured-output)
- [指定前缀续写（Partial Mode）](../../raw/model-user-guide/model-experience/text-generation-model/partial-mode.md) · [官网](https://help.aliyun.com/zh/model-studio/partial-mode)
- [显式缓存](../../raw/model-user-guide/model-experience/text-generation-model/explicit-cache-qwen4.md) · [官网](https://help.aliyun.com/zh/model-studio/explicit-cache-qwen4)
- [上下文缓存（Context Cache）](../../raw/model-user-guide/model-experience/text-generation-model/context-cache.md) · [官网](https://help.aliyun.com/zh/model-studio/context-cache)
- [工具调用](../../raw/model-user-guide/model-experience/text-generation-model/tool-calls.md) · [官网](https://help.aliyun.com/zh/model-studio/tool-calls)
- [Function Calling](../../raw/model-user-guide/model-experience/text-generation-model/tool-calls/qwen-function-calling.md) · [官网](https://help.aliyun.com/zh/model-studio/qwen-function-calling)
- [网页抓取](../../raw/model-user-guide/model-experience/text-generation-model/tool-calls/web-extractor.md) · [官网](https://help.aliyun.com/zh/model-studio/web-extractor)
- [联网搜索](../../raw/model-user-guide/model-experience/text-generation-model/tool-calls/web-search.md) · [官网](https://help.aliyun.com/zh/model-studio/web-search)
- [代码解释器](../../raw/model-user-guide/model-experience/text-generation-model/tool-calls/qwen-code-interpreter.md) · [官网](https://help.aliyun.com/zh/model-studio/qwen-code-interpreter)
- [文搜图](../../raw/model-user-guide/model-experience/text-generation-model/tool-calls/web-search-image.md) · [官网](https://help.aliyun.com/zh/model-studio/web-search-image)
- [图搜图](../../raw/model-user-guide/model-experience/text-generation-model/tool-calls/image-search.md) · [官网](https://help.aliyun.com/zh/model-studio/image-search)
- [知识检索](../../raw/model-user-guide/model-experience/text-generation-model/tool-calls/file-search.md) · [官网](https://help.aliyun.com/zh/model-studio/file-search)
- [MCP](../../raw/model-user-guide/model-experience/text-generation-model/tool-calls/mcp.md) · [官网](https://help.aliyun.com/zh/model-studio/mcp)
- [PDF理解](../../raw/model-user-guide/model-experience/text-generation-model/tool-calls/pdf-understanding.md) · [官网](https://help.aliyun.com/zh/model-studio/pdf-understanding)
- [专项模型](../../raw/model-user-guide/model-experience/text-generation-model/specialized-models.md) · [官网](https://help.aliyun.com/zh/model-studio/specialized-models)
- [长上下文（Qwen-Long）](../../raw/model-user-guide/model-experience/text-generation-model/specialized-models/long-context-qwen-long.md) · [官网](https://help.aliyun.com/zh/model-studio/long-context-qwen-long)
- [代码能力（Qwen-Coder）](../../raw/model-user-guide/model-experience/text-generation-model/specialized-models/qwen-coder.md) · [官网](https://help.aliyun.com/zh/model-studio/qwen-coder)
- [翻译能力（Qwen-MT）](../../raw/model-user-guide/model-experience/text-generation-model/specialized-models/machine-translation.md) · [官网](https://help.aliyun.com/zh/model-studio/machine-translation)
- [角色扮演（Qwen-Character）](../../raw/model-user-guide/model-experience/text-generation-model/specialized-models/role-play.md) · [官网](https://help.aliyun.com/zh/model-studio/role-play)
- [深入研究（Qwen-Deep-Research）](../../raw/model-user-guide/model-experience/text-generation-model/specialized-models/qwen-deep-research.md) · [官网](https://help.aliyun.com/zh/model-studio/qwen-deep-research)
- [数据挖掘（Qwen-Doc-Turbo）](../../raw/model-user-guide/model-experience/text-generation-model/specialized-models/data-mining-qwen-doc.md) · [官网](https://help.aliyun.com/zh/model-studio/data-mining-qwen-doc)
- [通义晓蜜对话分析（Tongyi-Xiaomi-Analysis）](../../raw/model-user-guide/model-experience/text-generation-model/specialized-models/dialogue-analysis.md) · [官网](https://help.aliyun.com/zh/model-studio/dialogue-analysis)
- [流式输出](../../raw/model-user-guide/model-experience/text-generation-model/stream.md) · [官网](https://help.aliyun.com/zh/model-studio/stream)
- [界面交互专用模型：GUI Plus](../../raw/model-user-guide/model-experience/text-generation-model/specialized-models/gui-automation.md) · [官网](https://help.aliyun.com/zh/model-studio/gui-automation)
- [文字提取（Qwen-OCR）](../../raw/model-user-guide/model-experience/text-generation-model/specialized-models/qwen-vl-ocr.md) · [官网](https://help.aliyun.com/zh/model-studio/qwen-vl-ocr)


