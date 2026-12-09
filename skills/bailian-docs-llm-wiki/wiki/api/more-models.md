# more models

百炼平台的「更多模型」是一组面向特定任务的专用模型集合，涵盖意图理解、机器翻译、文字提取（OCR）、界面交互自动化和深入研究等能力。这些模型均通过 [OpenAI 兼容接口](../concepts/openai-compatible-interface.md)或 DashScope API 调用，适合在通用对话之外构建垂直场景的应用。本文汇总各模型的接入方式、关键参数与限制，便于开发者快速选型和集成。

## 支持的模型与功能

| 能力 | 代表模型 | 说明 |
| --- | --- | --- |
| 意图理解 | `tongyi-intent-detect-v3` | 百毫秒级解析用户意图并选择工具，可输出意图标签或函数调用信息 |
| 机器翻译 | `qwen-mt-plus` | 支持术语干预、翻译记忆的多语种翻译 |
| 文字提取（OCR） | `qwen3.5-ocr`、`qwen-vl-ocr-2025-11-20`、`qwen-vl-ocr` | 从图像中提取文本，支持自定义 Prompt 结构化抽取 |
| 界面交互 | `gui-plus`、`gui-plus-2026-02-26` | 基于截图的 GUI 自动化操作（点击、输入、滚动等） |
| 深入研究 | `qwen-deep-research` | 两阶段（反问确认 + 深入研究）生成带引用的研究报告 |

各能力的入口与索引见 [更多模型](../../raw/model-api-reference/more-models.md)。

## 使用方式

### 前提条件

所有模型均需先获取并配置 API Key 到环境变量（`DASHSCOPE_API_KEY`），使用 SDK 时还需安装对应 SDK。各地域的 API Key 不通用。

### 接入域名

推荐使用业务空间专属域名（性能与稳定性更优），格式为 `https://{WorkspaceId}.<region>.maas.aliyuncs.com`，其中 `{WorkspaceId}` 为业务空间 ID：

- 华北2（北京）：`cn-beijing.maas.aliyuncs.com`
- 新加坡：`ap-southeast-1.maas.aliyuncs.com`
- 美国（弗吉尼亚）：`us-east-1.maas.aliyuncs.com`

[OpenAI 兼容接口](../concepts/openai-compatible-interface.md)的 `base_url` 追加 `/compatible-mode/v1`；DashScope 原生接口追加 `/api/v1`。旧域名 `dashscope.aliyuncs.com` / `dashscope-intl.aliyuncs.com` 仍可用。

> **注意**：不同文档对地域覆盖描述不一致。[Qwen-MT API参考](../../raw/model-api-reference/more-models/qwen-mt-api.md) 与 [Qwen-OCR API参考](../../raw/model-api-reference/more-models/qwen-vl-ocr-api-reference.md) 列出了北京、新加坡、弗吉尼亚三地域，而 [GUI-Plus API参考](../../raw/model-api-reference/more-models/gui-plus-interface-interaction-model.md) 仅给出北京地域的 `base_url`。请以各模型实际支持的地域为准。

### 意图理解

通过 System Message 控制输出模式，详见 [意图理解能力](../../raw/model-api-reference/more-models/intent-detect-capability.md)：

- **同时输出意图与函数调用**：System Message 中放入工具信息 JSON，并以 `Response in INTENT_MODE.` 结尾。响应包含 `<tags>`、`<tool_call>`、`<content>` 三段，需用正则解析出工具名与参数。
- **只输出意图标签**：System Message 中放入 `{意图: 描述}` 字典，并要求 `Just reply with the chosen tag.`，模型返回单个标签。

```python
system_prompt = f"""You are Qwen, created by Alibaba Cloud. You are a helpful assistant. You may call one or more tools to assist with the user query. The tools you can use are as follows:
{tools_string}
Response in INTENT_MODE."""
response = client.chat.completions.create(
    model="tongyi-intent-detect-v3", messages=messages)
```

### 机器翻译（Qwen-MT）

通过 `translation_options` 传入翻译配置。Python SDK 需放入 `extra_body`，Node.js/HTTP 作为顶层参数：

- `source_lang` / `target_lang`：源语言与目标语言，`source_lang` 可设为 `auto` 自动检测。
- `terms`：术语干预列表，每项含 `source` / `target`。
- `tm_list`：翻译记忆列表，提供参考译文对以对齐风格。

### 文字提取（Qwen-OCR）

User Message 的 `content` 为数组，混合 `image_url` 与 `text` 元素。未传 `text` 时使用默认 Prompt（提取全部文本）。可通过 `min_pixels` / `max_pixels` 控制图像缩放阈值。

> **注意**：像素与 Token 的换算随模型版本变化。`qwen3.5-ocr`、`qwen-vl-ocr-2025-11-20` 每 Token 对应 `32×32` 像素（`min_pixels` 默认 3072）；`qwen-vl-ocr` 及更早模型每 Token 对应 `28×28` 像素（`min_pixels` 默认 3136）。迁移模型时需同步调整像素参数。

### 界面交互（GUI-Plus）

在 System Message 中以 `<tools>` XML 定义 `computer_use` 工具，支持 `left_click`、`type`、`scroll`、`key`、`terminate` 等动作。关键参数：

- `vl_high_resolution_images`：为 `true` 时像素上限固定为 12845056 并忽略 `max_pixels`；为 `false` 时由 `max_pixels` 决定（默认 1003520）。
- `enable_thinking`：仅 `gui-plus-2026-02-26` 为混合思考模型，开启后思考内容通过 `reasoning_content` 返回，需放入 `extra_body`。

### 深入研究（Qwen-Deep-Research）

采用两阶段流程，详见 [Qwen-Deep-Research API 参考](../../raw/model-api-reference/more-models/qwen-deep-research-api.md)：

1. **反问确认**：发起宽泛研究主题，模型返回澄清式问题。
2. **深入研究**：将第一步问题作为 `assistant` 历史回传，用户补充聚焦方向，模型生成报告。

`output_format` 可选 `model_detailed_report`（默认，约 6000 Token）或 `model_summary_report`（约 1500–2000 Token）。流式响应通过 `phase`（`answer` / `ResearchPlanning` / `WebResearch` / `KeepAlive`）区分阶段，引用信息在 `references` / `webSites` 中返回。

> **注意**：Qwen-Deep-Research 仅支持华北2（北京）地域，且当前仅支持 Python DashScope SDK，不支持 Java SDK 与 [OpenAI 兼容接口](../concepts/openai-compatible-interface.md)，与其他模型的接入方式不同。

## 关键参数速查

| 参数 | 适用模型 | 说明 |
| --- | --- | --- |
| `translation_options` | Qwen-MT | 翻译配置（语言、术语、翻译记忆） |
| `min_pixels` / `max_pixels` | OCR、GUI-Plus | 图像缩放像素阈值 |
| `vl_high_resolution_images` | GUI-Plus | 高分辨率固定策略开关 |
| `enable_thinking` | GUI-Plus（2026-02-26） | 思考模式开关 |
| `output_format` | Deep-Research | 报告详细程度 |
| `temperature` / `top_p` / `top_k` | OCR、GUI-Plus | 采样控制，建议保持默认 |
| `stream` / `stream_options.include_usage` | 多数模型 | 流式输出及末块用量统计 |

非 OpenAI 标准参数（如 `top_k`、`enable_thinking`、`translation_options`）在 Python SDK 中须放入 `extra_body`，Node.js/HTTP 作为顶层参数传递。

## 限制与注意事项

- **上下文与输出长度**：`tongyi-intent-detect-v3` 上下文 8192、最大输出 1024 Token；OCR 各版本 `max_tokens` 上限不同（`qwen3.5-ocr` 为 32768，`qwen-vl-ocr` 默认/最大 4096，超出需联系商务申请）。
- **免费额度**：`tongyi-intent-detect-v3` 提供 100 万 Token 免费额度，有效期为百炼开通后 90 天内。
- **CLI 限制**：dashscope CLI 暂不支持 `understanding` 子命令，意图理解请使用 Python SDK。
- **参数默认值差异**：GUI-Plus 的 `presence_penalty` 默认为 1.5，而 OCR 默认为 0.0；`top_p` 默认值也不同（OCR 0.001、GUI-Plus 0.01），跨模型复用配置时需注意。
- **stop 数组约束**：不可将 `token_id` 与字符串混用于同一 `stop` 数组。

## 来源文档

- [更多模型](../../raw/model-api-reference/more-models.md) · [官网](https://help.aliyun.com/zh/model-studio/more-models)
- [意图理解能力](../../raw/model-api-reference/more-models/intent-detect-capability.md) · [官网](https://help.aliyun.com/zh/model-studio/intent-detect-capability)
- [Qwen-MT API参考](../../raw/model-api-reference/more-models/qwen-mt-api.md) · [官网](https://help.aliyun.com/zh/model-studio/qwen-mt-api)
- [Qwen-OCR API参考](../../raw/model-api-reference/more-models/qwen-vl-ocr-api-reference.md) · [官网](https://help.aliyun.com/zh/model-studio/qwen-vl-ocr-api-reference)
- [GUI-Plus API参考](../../raw/model-api-reference/more-models/gui-plus-interface-interaction-model.md) · [官网](https://help.aliyun.com/zh/model-studio/gui-plus-interface-interaction-model)
- [Qwen-Deep-Research API 参考](../../raw/model-api-reference/more-models/qwen-deep-research-api.md) · [官网](https://help.aliyun.com/zh/model-studio/qwen-deep-research-api)


