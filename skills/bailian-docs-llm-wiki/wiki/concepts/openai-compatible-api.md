# OpenAI 兼容接口

OpenAI 兼容接口是百炼平台提供的一组与 OpenAI API 协议对齐的调用入口，开发者只需修改 `base_url`、`api_key` 和 `model` 三项配置，即可用现有 OpenAI SDK 或任何支持自定义 OpenAI 端点的客户端调用百炼模型。它覆盖 Chat Completions、Responses、Vision、File、Batch、Embedding、Conversations 等场景，与 Anthropic 兼容 Messages、原生 DashScope API 共享同一套模型与 API Key 体系。

## 在百炼平台中的使用场景

### 1. 通用文本与多模态对话（Chat Completions）

最常用的入口，端点为 `/compatible-mode/v1/chat/completions`。适合已有 OpenAI SDK 代码的项目直接迁移，支持 Qwen 商业版/开源版、Qwen-VL、Qwen-Coder、Qwen-Omni、Qwen-Math，以及 DeepSeek、Kimi、GLM、MiniMax 等第三方模型。

多模态输入通过 `messages[].content` 数组的 `type` 区分：`text`、`image_url`、`input_audio`、`video`（图片列表）、`video_url`（视频文件）。

### 2. Agent 与服务端上下文管理（Responses）

端点 `/compatible-mode/v1/responses`，用于需要内置工具（联网搜索、代码解释器等）和服务端会话状态的场景。共四个接口：创建响应、获取响应、删除响应、获取输入项列表。

输入字段为 `input`（可直接传字符串或消息数组），元素类型为 `input_text` / `input_image` / `input_file` / `input_audio` / `input_video`，角色支持 `user`、`assistant`、`system`、`developer`。

> **注意**：Responses 有明确的模型清单（`qwen4-max`、`qwen4-35b-a3b`、`qwen3.8-*`、`qwen3.7-*`、`qwen3.6-*`、`qwen3.5-*` 及部分 `deepseek-v4*`、`glm-5.x`、`kimi-k3*`）。清单外的直供文本模型仅有基础兼容能力，Agent 内置工具能力受限。旧路径 `/api/v2/apps/protocols/compatible-mode/v1/responses` 已停止维护，必须改用新路径。

### 3. 周边能力接口

| 接口 | 用途 |
| --- | --- |
| Vision | 视觉理解，适用于 Qwen-VL 等多模态模型 |
| File | 文件上传与管理 |
| Batch（文件输入） | 基于文件的批量推理任务 |
| Batch Chat | 批量对话请求 |
| Embedding | 文本向量化，仅适用于向量化模型 |
| Conversations | 会话管理 |

两种 Batch 模式适用场景不同，需按业务选择；各接口支持的模型列表也不一致。

### 4. 专用模型的复用入口

意图理解（`tongyi-intent-detect-v3`）、机器翻译（`qwen-mt-plus`）、文字提取（`qwen3.5-ocr`、`qwen-vl-ocr` 系列）、GUI 界面交互（`gui-plus`）均复用 `chat/completions` 形态，通过专属参数扩展能力：

- **意图理解**：靠 System Message 切换模式，无需额外字段。输出为带 `<tags>` / `<tool_call>` / `<content>` 标签的**纯文本**，不是标准 `tool_calls` 字段，需自行正则解析。
- **机器翻译**：核心参数 `translation_options`，待译文本放在最后一条 User Message。
- **OCR**：`min_pixels` / `max_pixels`、`output_format` 等。

深度研究（`qwen-deep-research`）**不支持** OpenAI 兼容协议，仅能走 DashScope。

### 5. AI 编程工具与智能体接入

Qoder、Codex、Qwen Code、OpenCode、Trae 等大多数工具走 OpenAI 兼容地址；Claude Code 等基于 Anthropic 协议的工具需改用 Anthropic 兼容地址。只要工具支持自定义 OpenAI 兼容端点，即使不在官方列表中通常也能接入。

图像生成、视频生成、语音合成/识别、实时语音等能力**不在** OpenAI 兼容协议覆盖范围内，需通过 Slash Command / Skill / Agent 调用各自的原生接口。

### 6. 框架集成

LangChain 可通过配置百炼的兼容端点，在 Chain / Agent 工作流中直接调用平台模型。

## 关键参数与配置

### Base URL

推荐使用业务空间专属域名，`{WorkspaceId}` 在控制台「业务空间详情」页查看：

```text
https://{WorkspaceId}.<region>.maas.aliyuncs.com/compatible-mode/v1
```

已支持地域：`cn-beijing`（华北2·北京）、`ap-southeast-1`（新加坡）、`us-east-1`（美国·弗吉尼亚）、`eu-central-1`（德国·法兰克福）、`ap-northeast-1`（日本·东京）、`cn-hongkong`（中国香港）。

旧域名 `https://dashscope.aliyuncs.com`（北京）、`https://dashscope-intl.aliyuncs.com`（新加坡）仍可用，但建议迁移至专属域名。**各地域 API Key 不通用。**

### 计费模式对应的端点（不可混搭）

| 计费模式 | API Key | Base URL |
| --- | --- | --- |
| 按量付费 | `sk-` 开头 | `https://dashscope.aliyuncs.com/compatible-mode/v1` |
| Token Plan | `sk-sp-` 开头 | `https://token-plan.cn-beijing.maas.aliyuncs.com/compatible-mode/v1` |
| Coding Plan | Coding Plan Key | `https://coding.dashscope.aliyuncs.com/v1` |

Key 与 Base URL 必须配套：只改其一会导致 `401` / `403` 鉴权失败，或在已购套餐的情况下意外走按量计费通道扣费。排查时优先核对 Key 前缀与域名是否属于同一计费模式。

### 鉴权

```http
Authorization: Bearer <API Key>
```

建议将 Key 注入环境变量（如 `DASHSCOPE_API_KEY`、Token Plan 场景下的 `TOKEN_PLAN_API_KEY`），不要硬编码进源码、命令文件或日志。Token Plan 的 Key 仅在生成时完整显示一次。

### 请求参数

- `model`（必选）：填百炼平台的模型名（如 `qwen-plus`、`qwen-vl-max`），而非 OpenAI 原始模型名。
- `messages`：Chat 场景的消息数组，角色 `system` / `user` / `assistant`。
- `input`：Responses 场景的输入字段。
- 多模态相关：
  - `detail`：图片精度，自 Qwen4 起 Max/Plus/Flash 支持。`high` 上限 16777216 像素，`low`/`auto` 上限 2621440 像素；显式传 `max_pixels` 时以其为准。
  - `fps`：抽帧频率，范围 [0.1, 10]，默认 2.0，同时用于告知模型帧间时间间隔；MiniMax-M3 系列范围 [0.2, 5]，默认 1。

### 最小接入示例

```python
from openai import OpenAI
import os

client = OpenAI(
    api_key=os.getenv("DASHSCOPE_API_KEY"),
    base_url="https://{WorkspaceId}.cn-beijing.maas.aliyuncs.com/compatible-mode/v1",
)
resp = client.chat.completions.create(
    model="qwen-plus",
    messages=[{"role": "user", "content": "你好"}],
)
```

## 限制与注意事项

- **兼容性边界**：并非完全等价于 OpenAI 原生 API。部分高级参数（如 `logprobs`、`tools` 的具体行为）可能不支持或行为不同，需逐一确认对应子文档。
- **模型覆盖差异**：Qwen-Audio 不支持 OpenAI 兼容协议，只能走 DashScope；三方直供模型（硅基流动、月之暗面、快手万擎、稀宇科技等）仅在华北2（北京）可用，且需先在控制台开通服务。
- **地域限制**：Qwen-MT、OCR 系列限于北京、新加坡、弗吉尼亚；深度研究仅限北京且仅 DashScope。
- **遗留接口**：`opennlu-v1` 属遗留 NLU 接口，新项目统一使用 `tongyi-intent-detect-v3` + `chat.completions`。
- **版本演进**：接口能力与支持范围随平台更新变化，模型可用性以控制台模型市场和最新文档为准。

## 关联主题页

- [qwen api reference](../api/qwen-api-reference.md)
- [toolkits and frameworks](../api/toolkits-and-frameworks.md)
- [image generation](../api/image-generation.md)
- [use chat client or development tool](../guides/use-chat-client-or-development-tool.md)
- [token plan best practice](../guides/token-plan-best-practice.md)
- [preparations](../api/preparations.md)
- [more models](../api/more-models.md)


