# model experience text generation model

百炼平台的文本生成模型支持通过自然语言提示词生成连贯文本，同时千问 Plus、Max、Flash 系列已原生支持图像和视频输入，无需单独选用 VL 模型。平台提供深度思考、工具调用、结构化输出、上下文缓存等进阶能力，覆盖从简单问答到复杂 Agent 工作流的多种场景。开发者可通过 [OpenAI 兼容接口](../concepts/openai-compatible-api.md)或 DashScope 接口接入，按 Token 用量计费。

## 支持的模型与选型

### 通用模型

| 定位 | 推荐模型 | 适用场景 |
|------|----------|----------|
| 效果优先 | `qwen4-max` | 推理和理解要求高的任务 |
| 均衡之选 | `qwen3.7-plus` | 兼顾能力与成本 |
| 成本优先 | `qwen3.8-flash` | 大规模调用、对延迟敏感 |

第三方模型方面，长程编程可选 `kimi-k3`，编程与智能体任务可选 `glm-5.3`。详见[文本生成与视觉理解](../../raw/model-user-guide/model-experience/text-generation-model.md)。

### 领域专项模型

针对特定任务优化的模型包括：

- **翻译**（Qwen-MT）：支持 92 个语种互译，提供术语干预和记忆库能力
- **长文档**（Qwen-Long）：1000 万 Token 上下文，通过文件上传引用处理超长文档
- **角色扮演**（Qwen-Character）：面向虚拟社交、游戏 NPC 等拟人化对话
- **数据挖掘**（Qwen-Doc-Turbo）：信息抽取、分类打标、摘要生成及 PPT 生成
- **深入研究**（Qwen-Deep-Research）：自动规划研究步骤并生成结构化报告
- **对话分析**（通义晓蜜）：对话质检、满意度判定、场景分类
- **界面交互**（GUI-Plus）：基于截图解析用户意图并输出 GUI 操作指令
- **文字提取**（Qwen-OCR）：扫描文档、表格、票据的文字识别与结构化提取

> **注意**：Qwen-Coder 文档已标注"推荐使用最新的通用模型替代 Qwen-Coder 模型"，新项目建议直接使用 `qwen4-max` 或 `qwen3.7-plus` 处理代码任务。参见[代码能力（Qwen-Coder）](../../raw/model-user-guide/model-experience/text-generation-model/specialized-models/qwen-coder.md)。

## 核心功能与关键参数

### 基本调用结构

请求由 `messages` 数组构成，每条消息包含 `role`（system / user / assistant）和 `content`。API 无状态，多轮对话需显式传入历史消息。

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
        {"role": "system", "content": "你是一个有帮助的助手。"},
        {"role": "user", "content": "解释量子计算的基本原理"}
    ],
)
print(completion.choices[0].message.content)
```

### 流式输出

设置 `stream=True` 开启 SSE 流式返回，响应正文位于 `choices[0].delta.content`，以 `data: [DONE]` 结束。通过 `stream_options={"include_usage": True}` 在最后一个数据块获取 Token 消耗。

> **注意**：Qwen3 开源版、Qwen3.5-Omni 和 Qwen3-Omni-Flash **仅支持流式输出**，非流式调用会失败。详见[流式输出](../../raw/model-user-guide/model-experience/text-generation-model/stream.md)。

### 深度思考

通过 `extra_body={"enable_thinking": True}` 开启混合思考模式，模型先进行逐步推理再给出答案。思考过程通过 `reasoning_content` 字段返回。`qwen4-max` 还支持思维链摘要与加密（`thinking_display="summarized"`），用于在多轮对话中安全恢复历史思考。

### 结构化输出

两种模式确保输出有效 JSON：

| 模式 | 参数设置 | 特点 |
|------|----------|------|
| JSON Object | `response_format={"type": "json_object"}` | 保证有效 JSON，提示词须含"JSON"关键词 |
| JSON Schema | `response_format={"type": "json_schema", "json_schema": {..., "strict": true}}` | 严格遵循指定 Schema |

部分模型仅在非思考模式下支持结构化输出，使用前需确认兼容性。详见[结构化输出](../../raw/model-user-guide/model-experience/text-generation-model/qwen-structured-output.md)。

### 工具调用

平台提供丰富的内置工具和自定义工具接入能力：

| 工具 | 启用方式 | 说明 |
|------|----------|------|
| Function Calling | `tools` 参数定义函数 | 对接业务 API、数据库等 |
| 联网搜索 | `enable_search: true` 或 `web_search` 工具 | 获取实时信息 |
| 代码解释器 | `code_interpreter` 工具或 `enable_code_interpreter: true` | 沙箱执行 Python |
| 网页抓取 | `web_extractor` + `web_search` 工具 | 必须同时开启联网搜索 |
| 知识检索 | `file_search` 工具 + `vector_store_ids` | 从知识库检索私有数据 |
| MCP | `mcp` 工具配置 Server 信息 | 最多 10 个 MCP Server |
| PDF 理解 | `file` 类型内容块传入 PDF URL | 解析文字与图片 |
| 文搜图 / 图搜图 | `web_search_image` / `image_search` 工具 | 仅 Responses API |

> **注意**：代码解释器在 Chat Completions API 下仅支持 `qwen3.5-plus` 和 `qwen3-max`（思考模式），且必须流式调用；Responses API 支持更多模型。网页抓取必须同时添加联网搜索工具，否则返回 `InvalidParameter` 错误。

### 上下文缓存

降低重复输入的计算开销和成本：

- **隐式缓存**：自动生效，无需配置，命中部分按输入单价 20% 计费，但不保证命中
- **显式缓存**：通过 `prompt_cache_breakpoint` 或 `cache_control` 标记指定前缀，命中确定，创建费用约 125%，命中费用约 10%

两者互斥，单次请求只能应用一种。缓存前缀最少 1,024 Token。Qwen4 系列和 kimi-k3/k3.1-pro 额外支持自动缓存和 TTL 设置（5 分钟 / 1 小时）。

### 指定前缀续写（Partial Mode）

将最后一条消息设为 `role: "assistant"` 并添加 `"partial": true`，模型从该前缀继续生成，适用于代码补全和文本续写场景。

## 使用方式

### 接入准备

1. 获取对应地域的 API Key 并配置为环境变量 `DASHSCOPE_API_KEY`
2. 安装 OpenAI SDK 或 DashScope SDK
3. 确认 `base_url` 中的 `{WorkspaceId}` 替换为实际业务空间 ID，地域与 API Key 一致

### 支持的协议

- **OpenAI 兼容 Chat Completions**：最通用的接入方式
- **OpenAI 兼容 Responses**：支持更多内置工具（MCP、知识检索、图搜图等），可更便捷实现多轮对话
- **DashScope**：部分专项模型（如 Qwen-Deep-Research、Qwen-Doc-Turbo 文件 URL 方式）仅支持此协议
- **Anthropic 兼容 Messages**：面向 Claude Code 等客户端

### 在线体验

访问[百炼控制台体验中心](https://bailian.console.aliyun.com/model/experience/text)可直接选择模型、开启深度思考并查看思考过程，无需编写代码。

## 限制与注意事项

- **地域绑定**：API Key 与地域强绑定，`base_url` 必须匹配。Qwen-Long、Qwen-Doc-Turbo、Qwen-Deep-Research、GUI-Plus、通义晓蜜等专项模型仅限华北2（北京）地域
- **SDK 限制**：Qwen-Deep-Research 仅支持 DashScope Python SDK，不支持 [OpenAI 兼容接口](../concepts/openai-compatible-api.md)和 Java SDK；Partial Mode 暂不支持 DashScope Java SDK
- **Token 计费**：Qwen-Long 每次调用都将引用文件的全部 Token 计入输入；流式与非流式计费规则相同
- **多轮对话**：API 无状态，需自行维护 `messages` 数组并结合截断/摘要策略控制上下文长度
- **模型版本差异**：不同版本系列对功能的支持存在差异（如结构化输出、联网搜索策略），调用前务必查阅对应模型的功能支持表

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
- [显式缓存](../../raw/model-user-guide/model-experience/text-generation-model/explicit-cache-qwen4.md) · [官网](https://help.aliyun.com/zh/model-studio/explicit-cache-qwen4)
- [上下文缓存（Context Cache）](../../raw/model-user-guide/model-experience/text-generation-model/context-cache.md) · [官网](https://help.aliyun.com/zh/model-studio/context-cache)
- [联网搜索](../../raw/model-user-guide/model-experience/text-generation-model/tool-calls/web-search.md) · [官网](https://help.aliyun.com/zh/model-studio/web-search)
- [工具调用](../../raw/model-user-guide/model-experience/text-generation-model/tool-calls.md) · [官网](https://help.aliyun.com/zh/model-studio/tool-calls)
- [Function Calling](../../raw/model-user-guide/model-experience/text-generation-model/tool-calls/qwen-function-calling.md) · [官网](https://help.aliyun.com/zh/model-studio/qwen-function-calling)
- [网页抓取](../../raw/model-user-guide/model-experience/text-generation-model/tool-calls/web-extractor.md) · [官网](https://help.aliyun.com/zh/model-studio/web-extractor)
- [图搜图](../../raw/model-user-guide/model-experience/text-generation-model/tool-calls/image-search.md) · [官网](https://help.aliyun.com/zh/model-studio/image-search)
- [知识检索](../../raw/model-user-guide/model-experience/text-generation-model/tool-calls/file-search.md) · [官网](https://help.aliyun.com/zh/model-studio/file-search)
- [MCP](../../raw/model-user-guide/model-experience/text-generation-model/tool-calls/mcp.md) · [官网](https://help.aliyun.com/zh/model-studio/mcp)
- [PDF理解](../../raw/model-user-guide/model-experience/text-generation-model/tool-calls/pdf-understanding.md) · [官网](https://help.aliyun.com/zh/model-studio/pdf-understanding)
- [专项模型](../../raw/model-user-guide/model-experience/text-generation-model/specialized-models.md) · [官网](https://help.aliyun.com/zh/model-studio/specialized-models)
- [长上下文（Qwen-Long）](../../raw/model-user-guide/model-experience/text-generation-model/specialized-models/long-context-qwen-long.md) · [官网](https://help.aliyun.com/zh/model-studio/long-context-qwen-long)
- [代码能力（Qwen-Coder）](../../raw/model-user-guide/model-experience/text-generation-model/specialized-models/qwen-coder.md) · [官网](https://help.aliyun.com/zh/model-studio/qwen-coder)
- [翻译能力（Qwen-MT）](../../raw/model-user-guide/model-experience/text-generation-model/specialized-models/machine-translation.md) · [官网](https://help.aliyun.com/zh/model-studio/machine-translation)
- [角色扮演（Qwen-Character）](../../raw/model-user-guide/model-experience/text-generation-model/specialized-models/role-play.md) · [官网](https://help.aliyun.com/zh/model-studio/role-play)
- [数据挖掘（Qwen-Doc-Turbo）](../../raw/model-user-guide/model-experience/text-generation-model/specialized-models/data-mining-qwen-doc.md) · [官网](https://help.aliyun.com/zh/model-studio/data-mining-qwen-doc)
- [深入研究（Qwen-Deep-Research）](../../raw/model-user-guide/model-experience/text-generation-model/specialized-models/qwen-deep-research.md) · [官网](https://help.aliyun.com/zh/model-studio/qwen-deep-research)
- [通义晓蜜对话分析（Tongyi-Xiaomi-Analysis）](../../raw/model-user-guide/model-experience/text-generation-model/specialized-models/dialogue-analysis.md) · [官网](https://help.aliyun.com/zh/model-studio/dialogue-analysis)
- [文搜图](../../raw/model-user-guide/model-experience/text-generation-model/tool-calls/web-search-image.md) · [官网](https://help.aliyun.com/zh/model-studio/web-search-image)
- [界面交互专用模型：GUI Plus](../../raw/model-user-guide/model-experience/text-generation-model/specialized-models/gui-automation.md) · [官网](https://help.aliyun.com/zh/model-studio/gui-automation)
- [文字提取（Qwen-OCR）](../../raw/model-user-guide/model-experience/text-generation-model/specialized-models/qwen-vl-ocr.md) · [官网](https://help.aliyun.com/zh/model-studio/qwen-vl-ocr)
- [代码解释器](../../raw/model-user-guide/model-experience/text-generation-model/tool-calls/qwen-code-interpreter.md) · [官网](https://help.aliyun.com/zh/model-studio/qwen-code-interpreter)


