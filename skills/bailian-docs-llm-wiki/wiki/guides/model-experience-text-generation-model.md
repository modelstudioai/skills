# model experience text generation model

百炼平台的文本生成模型（如 Qwen Plus、Max、Flash 系列）支持文本、图像及视频的多模态输入，并以文本形式输出结果。开发者可通过 [OpenAI 兼容接口](../concepts/openai-compatible-interface.md)或 DashScope SDK 调用这些模型，实现聊天机器人、内容创作、视觉理解及复杂推理任务，无需为不同模态切换专用模型。

## 支持的模型与功能选型

根据任务对效果、成本和速度的需求，可选择不同的通用模型：
*   **效果优先**：`qwen4-max`，适合高难度推理和复杂理解任务。
*   **均衡之选**：`qwen3.7-plus`，兼顾能力与成本。
*   **成本优先**：`qwen3.8-flash`，适合高频、低延迟场景，使用前需确认效果满足需求。

此外，平台提供针对特定场景优化的领域模型，如 `Qwen-Long`（超长文档处理）、`Qwen-MT`（多语言翻译）、`Qwen-Coder`（代码生成）等。若偏好第三方模型，长程编程可选 `kimi-k3`，智能体任务可选 `glm-5.3`。具体模型列表及地域可用性请参见 [文本生成与视觉理解](../../raw/model-user-guide/model-experience/text-generation-model.md)。

## 关键参数与核心概念

### 消息结构 (Messages)
API 输入由 `messages` 数组构成，每条消息包含角色 (`role`) 和内容 (`content`)：
*   **System Message**：设定模型角色和行为准则（可选但建议设置）。
*   **User Message**：用户指令或问题。
*   **Assistant Message**：历史回复，用于维持多轮对话上下文。

### 深度思考 (Deep Thinking)
对于逻辑推理、数学计算等复杂任务，可开启深度思考模式。通过设置 `enable_thinking: true`（[OpenAI 兼容接口](../concepts/openai-compatible-interface.md)需放入 `extra_body`），模型会在回答前生成思维链 (`reasoning_content`)。部分模型（如 Qwen3 开源版、Omni 系列）仅支持[流式输出](../concepts/streaming-output.md)方式调用深度思考。详见 [深度思考](../../raw/model-user-guide/model-experience/text-generation-model/deep-thinking.md)。

### 结构化输出 (Structured Output)
为确保输出符合程序解析要求，可设置 `response_format`：
*   **JSON Object 模式**：确保输出为标准 JSON，提示词中必须包含 "JSON" 关键词。
*   **JSON Schema 模式**：严格遵循指定结构，适用于需要精确字段控制的场景。
注意：并非所有模型都支持 JSON Schema 模式，且部分模型仅在非思考模式下支持结构化输出。详见 [结构化输出](../../raw/model-user-guide/model-experience/text-generation-model/qwen-structured-output.md)。

### 上下文缓存 (Context Cache)
为降低重复输入的成本并提升响应速度，可使用上下文缓存：
*   **显式缓存**：主动标记缓存断点，命中率高，有效期默认 5 分钟。创建缓存 Token 按标准单价的 125% 计费，命中后仅需支付 10%。
*   **隐式缓存**：系统自动识别公共前缀，无需配置，但不保证命中。命中部分通常按输入 Token 单价的 20% 计费。
两者互斥，单个请求只能应用一种模式。详见 [上下文缓存（Context Cache）](../../raw/model-user-guide/model-experience/text-generation-model/context-cache.md)。

## 使用方式

### API 调用准备
1.  **获取 API Key**：在百炼控制台获取并配置环境变量 `DASHSCOPE_API_KEY`。
2.  **选择接入地址**：根据业务空间所在地域（如华北2-北京）配置 `base_url`。例如：`https://{WorkspaceId}.cn-beijing.maas.aliyuncs.com/compatible-mode/v1`。

### 基础调用示例 (Python/OpenAI 兼容)
```python
from openai import OpenAI
import os

client = OpenAI(
    api_key=os.getenv("DASHSCOPE_API_KEY"),
    base_url="https://{WorkspaceId}.cn-beijing.maas.aliyuncs.com/compatible-mode/v1",
)

completion = client.chat.completions.create(
    model="qwen4-max",
    messages=[
        {"role": "system", "content": "你是一个有帮助的助手"},
        {"role": "user", "content": "你好"}
    ]
)
print(completion.choices[0].message.content)
```

### 流式输出 (Streaming)
在实时应用中，设置 `stream=True` 以持续接收文本片段，避免超时并提升用户体验。流式响应的正文位于 `choices[0].delta.content`，需客户端拼接。若需查看 Token 消耗，需设置 `stream_options={"include_usage": True}`。详见 [流式输出](../../raw/model-user-guide/model-experience/text-generation-model/stream.md)。

### 工具调用 (Tool Calls)
模型支持 Function Calling 及内置工具（联网搜索、代码解释器、网页抓取等）。
*   **Function Calling**：定义外部函数接口，模型返回调用指令，应用执行后将结果回传。
*   **内置工具**：如在 Responses API 中添加 `{"type": "web_search"}` 启用联网搜索。
详见 [工具调用](../../raw/model-user-guide/model-experience/text-generation-model/tool-calls.md)。

## 限制与注意事项

> **注意**：
> *   **地域限制**：部分专项模型（如 Qwen-Long, Qwen-Doc-Turbo, GUI-Plus, Tongyi-Xiaomi-Analysis）仅支持华北2（北京）地域，需使用对应地域的 API Key。
> *   **模型兼容性**：不同模型对功能的支持存在差异。例如，`qwen4-max` 支持思维链摘要与加密，而部分旧版本模型可能不支持 JSON Schema 结构化输出。调用前请务必查阅对应模型的详细文档。
> *   **计费规则**：流式与非流式计费规则相同。中断请求时，输出 Token 仅计算服务端已生成的部分。显式缓存的创建费用高于普通输入，但命中后大幅降低后续成本。
> *   **SDK 支持**：DashScope Java SDK 暂不支持 Partial Mode（指定前缀续写）等功能，建议使用 Python 或 Node.js SDK。

## 来源文档

- [文本生成与视觉理解](../../raw/model-user-guide/model-experience/text-generation-model.md) · [官网](https://help.aliyun.com/zh/model-studio/text-generation-model)
- [概述](../../raw/model-user-guide/model-experience/text-generation-model/text-generation.md) · [官网](https://help.aliyun.com/zh/model-studio/text-generation)
- [图像与视频理解](../../raw/model-user-guide/model-experience/text-generation-model/vision.md) · [官网](https://help.aliyun.com/zh/model-studio/vision)
- [流式输出](../../raw/model-user-guide/model-experience/text-generation-model/stream.md) · [官网](https://help.aliyun.com/zh/model-studio/stream)
- [深度思考](../../raw/model-user-guide/model-experience/text-generation-model/deep-thinking.md) · [官网](https://help.aliyun.com/zh/model-studio/deep-thinking)
- [思维链摘要与加密](../../raw/model-user-guide/model-experience/text-generation-model/cot-summary.md) · [官网](https://help.aliyun.com/zh/model-studio/cot-summary)
- [结构化输出](../../raw/model-user-guide/model-experience/text-generation-model/qwen-structured-output.md) · [官网](https://help.aliyun.com/zh/model-studio/qwen-structured-output)
- [指定前缀续写（Partial Mode）](../../raw/model-user-guide/model-experience/text-generation-model/partial-mode.md) · [官网](https://help.aliyun.com/zh/model-studio/partial-mode)
- [上下文缓存（Context Cache）](../../raw/model-user-guide/model-experience/text-generation-model/context-cache.md) · [官网](https://help.aliyun.com/zh/model-studio/context-cache)
- [工具调用](../../raw/model-user-guide/model-experience/text-generation-model/tool-calls.md) · [官网](https://help.aliyun.com/zh/model-studio/tool-calls)
- [显式缓存](../../raw/model-user-guide/model-experience/text-generation-model/explicit-cache-qwen4.md) · [官网](https://help.aliyun.com/zh/model-studio/explicit-cache-qwen4)
- [多轮对话](../../raw/model-user-guide/model-experience/text-generation-model/multi-round-conversation.md) · [官网](https://help.aliyun.com/zh/model-studio/multi-round-conversation)
- [网页抓取](../../raw/model-user-guide/model-experience/text-generation-model/tool-calls/web-extractor.md) · [官网](https://help.aliyun.com/zh/model-studio/web-extractor)
- [代码解释器](../../raw/model-user-guide/model-experience/text-generation-model/tool-calls/qwen-code-interpreter.md) · [官网](https://help.aliyun.com/zh/model-studio/qwen-code-interpreter)
- [文搜图](../../raw/model-user-guide/model-experience/text-generation-model/tool-calls/web-search-image.md) · [官网](https://help.aliyun.com/zh/model-studio/web-search-image)
- [图搜图](../../raw/model-user-guide/model-experience/text-generation-model/tool-calls/image-search.md) · [官网](https://help.aliyun.com/zh/model-studio/image-search)
- [知识检索](../../raw/model-user-guide/model-experience/text-generation-model/tool-calls/file-search.md) · [官网](https://help.aliyun.com/zh/model-studio/file-search)
- [MCP](../../raw/model-user-guide/model-experience/text-generation-model/tool-calls/mcp.md) · [官网](https://help.aliyun.com/zh/model-studio/mcp)
- [PDF理解](../../raw/model-user-guide/model-experience/text-generation-model/tool-calls/pdf-understanding.md) · [官网](https://help.aliyun.com/zh/model-studio/pdf-understanding)
- [专项模型](../../raw/model-user-guide/model-experience/text-generation-model/specialized-models.md) · [官网](https://help.aliyun.com/zh/model-studio/specialized-models)
- [联网搜索](../../raw/model-user-guide/model-experience/text-generation-model/tool-calls/web-search.md) · [官网](https://help.aliyun.com/zh/model-studio/web-search)
- [代码能力（Qwen-Coder）](../../raw/model-user-guide/model-experience/text-generation-model/specialized-models/qwen-coder.md) · [官网](https://help.aliyun.com/zh/model-studio/qwen-coder)
- [角色扮演（Qwen-Character）](../../raw/model-user-guide/model-experience/text-generation-model/specialized-models/role-play.md) · [官网](https://help.aliyun.com/zh/model-studio/role-play)
- [数据挖掘（Qwen-Doc-Turbo）](../../raw/model-user-guide/model-experience/text-generation-model/specialized-models/data-mining-qwen-doc.md) · [官网](https://help.aliyun.com/zh/model-studio/data-mining-qwen-doc)
- [翻译能力（Qwen-MT）](../../raw/model-user-guide/model-experience/text-generation-model/specialized-models/machine-translation.md) · [官网](https://help.aliyun.com/zh/model-studio/machine-translation)
- [通义晓蜜对话分析（Tongyi-Xiaomi-Analysis）](../../raw/model-user-guide/model-experience/text-generation-model/specialized-models/dialogue-analysis.md) · [官网](https://help.aliyun.com/zh/model-studio/dialogue-analysis)
- [文字提取（Qwen-OCR）](../../raw/model-user-guide/model-experience/text-generation-model/specialized-models/qwen-vl-ocr.md) · [官网](https://help.aliyun.com/zh/model-studio/qwen-vl-ocr)
- [Function Calling](../../raw/model-user-guide/model-experience/text-generation-model/tool-calls/qwen-function-calling.md) · [官网](https://help.aliyun.com/zh/model-studio/qwen-function-calling)
- [长上下文（Qwen-Long）](../../raw/model-user-guide/model-experience/text-generation-model/specialized-models/long-context-qwen-long.md) · [官网](https://help.aliyun.com/zh/model-studio/long-context-qwen-long)
- [深入研究（Qwen-Deep-Research）](../../raw/model-user-guide/model-experience/text-generation-model/specialized-models/qwen-deep-research.md) · [官网](https://help.aliyun.com/zh/model-studio/qwen-deep-research)
- [界面交互专用模型：GUI Plus](../../raw/model-user-guide/model-experience/text-generation-model/specialized-models/gui-automation.md) · [官网](https://help.aliyun.com/zh/model-studio/gui-automation)


