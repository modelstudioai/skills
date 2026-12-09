# model experience text generation model

百炼平台的文本生成模型支持通过自然语言提示词生成连贯文本，同时千问 Plus、Max、Flash 系列已原生支持图像和视频输入，无需单独选用 VL 模型。开发者可通过 [OpenAI 兼容接口](../concepts/openai-compatible-interface.md)或 DashScope SDK 调用模型，结合深度思考、工具调用、结构化输出等能力完成从内容创作到复杂推理的各类任务。

## 支持的模型与选型

### 通用模型

根据 [文本生成与视觉理解](../../raw/model-user-guide/model-experience/text-generation-model.md) 的推荐：

| 定位 | 模型 | 适用场景 |
|------|------|----------|
| 效果优先 | `qwen4-max` | 高要求推理与理解任务 |
| 均衡之选 | `qwen3.7-plus` | 兼顾能力与成本 |
| 成本优先 | `qwen3.8-flash` | 大规模调用、对延迟敏感的场景 |

第三方模型方面，长程编程可选 `kimi-k3`，编程与智能体任务可选 `glm-5.3`。

### 领域专项模型

针对特定任务优化的模型包括：

- **翻译**（Qwen-MT）：支持 92 个语种互译，提供术语干预和记忆库能力
- **长文档**（Qwen-Long）：1000 万 Token 上下文，通过文件上传引用处理超长文档
- **角色扮演**（Qwen-Character）：面向虚拟社交、游戏 NPC 等拟人化对话
- **数据挖掘**（Qwen-Doc-Turbo）：信息抽取、分类打标、摘要生成及 PPT 生成
- **深入研究**（Qwen-Deep-Research）：自动规划研究步骤并生成结构化报告
- **对话分析**（通义晓蜜）：对话质检、满意度判定、场景分类
- **界面交互**（GUI-Plus）：基于截图解析用户意图并输出 GUI 操作指令
- **文字提取**（Qwen-OCR）：多语言 OCR、表格解析、公式识别

> **注意**：[代码能力（Qwen-Coder）](../../raw/model-user-guide/model-experience/text-generation-model/specialized-models/qwen-coder.md) 文档明确建议使用最新通用模型替代 Qwen-Coder 系列，新项目应优先考虑 `qwen4-max` 或 `qwen3.7-plus`。

## 核心功能与关键参数

### 消息结构

请求由 `messages` 数组构成，每条消息包含 `role` 和 `content`：

```json
[
  {"role": "system", "content": "你是一个有帮助的助手。"},
  {"role": "user", "content": "请解释量子计算的基本原理。"}
]
```

API 是无状态的，多轮对话需在每次请求中显式传入完整历史消息。可结合截断、摘要等策略管理上下文长度。

### 深度思考

通过 `enable_thinking` 参数控制模型是否在回复前进行逐步推理。根据 [深度思考](../../raw/model-user-guide/model-experience/text-generation-model/deep-thinking.md)，模型分为两种模式：

- **混合思考模式**：可按请求开启/关闭，设置 `enable_thinking: true/false`
- **仅思考模式**：始终进行推理，无法关闭

```python
completion = client.chat.completions.create(
    model="qwen4-max",
    messages=[{"role": "user", "content": "9.9和9.11谁大"}],
    extra_body={"enable_thinking": True},
    stream=True,
    stream_options={"include_usage": True}
)
```

思考过程通过 `reasoning_content` 字段返回，最终回答在 `content` 字段。`qwen4-max` 还支持思维链摘要与加密（`thinking_display="summarized"`），用于多轮对话中恢复历史思考而不暴露完整推理过程。

### 流式输出

设置 `stream=True` 开启 SSE 流式返回，正文位于 `choices[0].delta.content`，以 `data: [DONE]` 结束。设置 `stream_options={"include_usage": true}` 可在最后一个数据块获取 Token 消耗信息。

> **注意**：Qwen3 开源版、Qwen3.5-Omni 和 Qwen3-Omni-Flash 仅支持流式输出方式调用，不支持非流式请求。

### 结构化输出

通过 `response_format` 参数确保输出为有效 JSON：

- **JSON Object 模式**：`{"type": "json_object"}`，提示词中必须包含 "JSON" 关键词
- **JSON Schema 模式**：`{"type": "json_schema", "json_schema": {..., "strict": true}}`，精确控制输出结构

JSON Schema 模式仅部分模型支持；JSON Object 模式覆盖大部分千问及第三方模型。标注为"非思考模式"的模型需关闭思考才能使用结构化输出。

### 工具调用

平台提供多种内置工具和自定义工具接入方式：

| 工具 | 启用方式 | 说明 |
|------|----------|------|
| Function Calling | `tools` 中定义函数 | 对接自定义 API 和业务接口 |
| 联网搜索 | `enable_search: true` 或 `web_search` 工具 | 获取实时信息 |
| 网页抓取 | `web_extractor` + `web_search` 工具 | 访问指定 URL 提取内容 |
| 代码解释器 | `enable_code_interpreter: true` 或 `code_interpreter` 工具 | 沙箱执行 Python 代码 |
| 文搜图 | `web_search_image` 工具 | 根据文本描述搜索图片 |
| 图搜图 | `image_search` 工具 | 根据图片搜索相似图片 |
| 知识检索 | `file_search` 工具 + `vector_store_ids` | 从私有知识库检索 |
| MCP | `mcp` 工具配置 | 接入外部 MCP Server |
| PDF 理解 | `file` 类型内容块 | 解析 PDF 中的文字与图片 |

网页抓取必须同时开启联网搜索，且需开启思考模式。文搜图、图搜图、知识检索、MCP 仅支持通过 Responses API 调用。

### 上下文缓存

根据 [上下文缓存（Context Cache）](../../raw/model-user-guide/model-experience/text-generation-model/context-cache.md)，缓存分为两种模式：

- **隐式缓存**：自动识别公共前缀，无需配置，命中部分按输入单价 20% 计费
- **显式缓存**：通过 `cache_control` 或 `prompt_cache_breakpoint` 标记创建确定性缓存，创建费用约 125%，命中费用约 10%

两者互斥，单次请求只能应用一种。缓存最少 1024 Token，显式缓存默认有效期 5 分钟（命中后重置）。`qwen4-max` 和 `kimi-k3` 系列支持 1 小时 TTL 及自动缓存进阶用法。

### 指定前缀续写（Partial Mode）

将最后一条消息设为 `role: "assistant"` 并添加 `"partial": true`，模型从该前缀继续生成，适用于代码补全和文本续写场景。

## 使用方式

### 前提条件

1. 获取对应地域的 API Key 并配置为环境变量 `DASHSCOPE_API_KEY`
2. 安装 OpenAI SDK 或 DashScope SDK
3. 确认业务空间 ID（WorkspaceId）

### 基本调用示例

```python
import os
from openai import OpenAI

client = OpenAI(
    api_key=os.getenv("DASHSCOPE_API_KEY"),
    base_url="https://{WorkspaceId}.cn-beijing.maas.aliyuncs.com/compatible-mode/v1",
)

completion = client.chat.completions.create(
    model="qwen4-max",
    messages=[
        {"role": "system", "content": "You are a helpful assistant."},
        {"role": "user", "content": "你好"}
    ],
    stream=True,
    stream_options={"include_usage": True}
)

for chunk in completion:
    if chunk.choices:
        print(chunk.choices[0].delta.content or "", end="")
```

### 图像输入

在 `content` 中使用数组格式，混合 `image_url` 和 `text` 类型：

```python
messages=[{
    "role": "user",
    "content": [
        {"type": "image_url", "image_url": {"url": "https://example.com/image.jpg"}},
        {"type": "text", "text": "描述这张图片"}
    ]
}]
```

### API 协议选择

- **OpenAI 兼容 Chat Completions**：最广泛支持，适合大多数场景
- **OpenAI 兼容 Responses**：支持更多内置工具（文搜图、图搜图、知识检索、MCP），多轮对话更便捷
- **DashScope**：部分专项模型（如 Qwen-Deep-Research）仅支持此协议
- **Anthropic 兼容 Messages**：面向 Claude Code 等客户端

## 限制和注意事项

- **地域绑定**：API Key 与地域强绑定，`base_url` 必须与 API Key 地域一致。Qwen-Long、Qwen-Doc-Turbo、Qwen-Deep-Research、GUI-Plus、通义晓蜜仅限北京地域
- **无状态 API**：服务端不保存对话历史，多轮对话需客户端维护完整 `messages` 数组
- **非标准参数传递**：`enable_thinking`、`enable_search`、`translation_options` 等非 OpenAI 标准参数，Python SDK 需通过 `extra_body` 传入，Node.js SDK 作为顶层参数传入
- **翻译模型约束**：Qwen-MT 的 `messages` 有且仅有一条 `role: "user"` 的消息，不支持多轮对话格式
- **批量推理**：大量离线请求可使用批量推理降低成本，但不保证即时返回
- **Partial Mode 限制**：暂不支持 DashScope Java SDK
- **代码解释器限制**：Chat Completions 和 DashScope 仅支持 `qwen3.5-plus` 和 `qwen3-max`（思考模式），且仅支持流式输出；如需获取执行的代码详情，应使用 Responses API

## 来源文档

- [文本生成与视觉理解](../../raw/model-user-guide/model-experience/text-generation-model.md) · [官网](https://help.aliyun.com/zh/model-studio/text-generation-model)
- [概述](../../raw/model-user-guide/model-experience/text-generation-model/text-generation.md) · [官网](https://help.aliyun.com/zh/model-studio/text-generation)
- [图像与视频理解](../../raw/model-user-guide/model-experience/text-generation-model/vision.md) · [官网](https://help.aliyun.com/zh/model-studio/vision)
- [多轮对话](../../raw/model-user-guide/model-experience/text-generation-model/multi-round-conversation.md) · [官网](https://help.aliyun.com/zh/model-studio/multi-round-conversation)
- [流式输出](../../raw/model-user-guide/model-experience/text-generation-model/stream.md) · [官网](https://help.aliyun.com/zh/model-studio/stream)
- [深度思考](../../raw/model-user-guide/model-experience/text-generation-model/deep-thinking.md) · [官网](https://help.aliyun.com/zh/model-studio/deep-thinking)
- [思维链摘要与加密](../../raw/model-user-guide/model-experience/text-generation-model/cot-summary.md) · [官网](https://help.aliyun.com/zh/model-studio/cot-summary)
- [结构化输出](../../raw/model-user-guide/model-experience/text-generation-model/qwen-structured-output.md) · [官网](https://help.aliyun.com/zh/model-studio/qwen-structured-output)
- [指定前缀续写（Partial Mode）](../../raw/model-user-guide/model-experience/text-generation-model/partial-mode.md) · [官网](https://help.aliyun.com/zh/model-studio/partial-mode)
- [上下文缓存（Context Cache）](../../raw/model-user-guide/model-experience/text-generation-model/context-cache.md) · [官网](https://help.aliyun.com/zh/model-studio/context-cache)
- [工具调用](../../raw/model-user-guide/model-experience/text-generation-model/tool-calls.md) · [官网](https://help.aliyun.com/zh/model-studio/tool-calls)
- [Function Calling](../../raw/model-user-guide/model-experience/text-generation-model/tool-calls/qwen-function-calling.md) · [官网](https://help.aliyun.com/zh/model-studio/qwen-function-calling)
- [联网搜索](../../raw/model-user-guide/model-experience/text-generation-model/tool-calls/web-search.md) · [官网](https://help.aliyun.com/zh/model-studio/web-search)
- [网页抓取](../../raw/model-user-guide/model-experience/text-generation-model/tool-calls/web-extractor.md) · [官网](https://help.aliyun.com/zh/model-studio/web-extractor)
- [代码解释器](../../raw/model-user-guide/model-experience/text-generation-model/tool-calls/qwen-code-interpreter.md) · [官网](https://help.aliyun.com/zh/model-studio/qwen-code-interpreter)
- [文搜图](../../raw/model-user-guide/model-experience/text-generation-model/tool-calls/web-search-image.md) · [官网](https://help.aliyun.com/zh/model-studio/web-search-image)
- [图搜图](../../raw/model-user-guide/model-experience/text-generation-model/tool-calls/image-search.md) · [官网](https://help.aliyun.com/zh/model-studio/image-search)
- [知识检索](../../raw/model-user-guide/model-experience/text-generation-model/tool-calls/file-search.md) · [官网](https://help.aliyun.com/zh/model-studio/file-search)
- [PDF理解](../../raw/model-user-guide/model-experience/text-generation-model/tool-calls/pdf-understanding.md) · [官网](https://help.aliyun.com/zh/model-studio/pdf-understanding)
- [MCP](../../raw/model-user-guide/model-experience/text-generation-model/tool-calls/mcp.md) · [官网](https://help.aliyun.com/zh/model-studio/mcp)
- [专项模型](../../raw/model-user-guide/model-experience/text-generation-model/specialized-models.md) · [官网](https://help.aliyun.com/zh/model-studio/specialized-models)
- [长上下文（Qwen-Long）](../../raw/model-user-guide/model-experience/text-generation-model/specialized-models/long-context-qwen-long.md) · [官网](https://help.aliyun.com/zh/model-studio/long-context-qwen-long)
- [代码能力（Qwen-Coder）](../../raw/model-user-guide/model-experience/text-generation-model/specialized-models/qwen-coder.md) · [官网](https://help.aliyun.com/zh/model-studio/qwen-coder)
- [显式缓存](../../raw/model-user-guide/model-experience/text-generation-model/explicit-cache-qwen4.md) · [官网](https://help.aliyun.com/zh/model-studio/explicit-cache-qwen4)
- [数据挖掘（Qwen-Doc-Turbo）](../../raw/model-user-guide/model-experience/text-generation-model/specialized-models/data-mining-qwen-doc.md) · [官网](https://help.aliyun.com/zh/model-studio/data-mining-qwen-doc)
- [深入研究（Qwen-Deep-Research）](../../raw/model-user-guide/model-experience/text-generation-model/specialized-models/qwen-deep-research.md) · [官网](https://help.aliyun.com/zh/model-studio/qwen-deep-research)
- [通义晓蜜对话分析（Tongyi-Xiaomi-Analysis）](../../raw/model-user-guide/model-experience/text-generation-model/specialized-models/dialogue-analysis.md) · [官网](https://help.aliyun.com/zh/model-studio/dialogue-analysis)
- [界面交互专用模型：GUI Plus](../../raw/model-user-guide/model-experience/text-generation-model/specialized-models/gui-automation.md) · [官网](https://help.aliyun.com/zh/model-studio/gui-automation)
- [文字提取（Qwen-OCR）](../../raw/model-user-guide/model-experience/text-generation-model/specialized-models/qwen-vl-ocr.md) · [官网](https://help.aliyun.com/zh/model-studio/qwen-vl-ocr)
- [角色扮演（Qwen-Character）](../../raw/model-user-guide/model-experience/text-generation-model/specialized-models/role-play.md) · [官网](https://help.aliyun.com/zh/model-studio/role-play)
- [翻译能力（Qwen-MT）](../../raw/model-user-guide/model-experience/text-generation-model/specialized-models/machine-translation.md) · [官网](https://help.aliyun.com/zh/model-studio/machine-translation)


