# more models

百炼平台的「更多模型」分类收录了面向特定任务的专用模型，包括意图理解、GUI 界面交互、深度研究和 OCR 文字提取。这些模型针对各自场景做了专项优化，开发者可通过 [OpenAI 兼容接口](../concepts/openai-compatible-api.md)或 DashScope SDK 进行调用。本文汇总各模型的接入方式、关键参数与使用限制。

## 支持的模型一览

| 模型 | 用途 | 调用方式 | 支持地域 |
|------|------|----------|----------|
| `tongyi-intent-detect-v3` | 意图识别与工具选择 | OpenAI 兼容 / DashScope SDK | 华北2（北京）、新加坡 |
| `gui-plus` / `gui-plus-2026-02-26` | GUI 界面自动化操作 | OpenAI 兼容 / DashScope API | 华北2（北京）、新加坡 |
| `qwen-deep-research` | 多轮深度研究报告生成 | **仅** Python DashScope SDK | **仅**华北2（北京） |
| `qwen3.5-ocr` / `qwen-vl-ocr-*` | 图像文字提取（OCR） | OpenAI 兼容 / DashScope API | 华北2（北京）、新加坡、美国（弗吉尼亚） |

> **注意**：`qwen-deep-research` 当前不支持 Java SDK 与 [OpenAI 兼容接口](../concepts/openai-compatible-api.md)，且仅限华北2（北京）地域，与其他模型的接入方式存在差异。详见 [Qwen-Deep-Research API 参考](../../raw/model-api-reference/more-models/qwen-deep-research-api.md)。

## 接入域名与认证

所有模型均推荐使用业务空间专属域名，格式为：

```
https://{WorkspaceId}.<region>.maas.aliyuncs.com
```

其中 `{WorkspaceId}` 在百炼控制台「业务空间详情」页面获取。各地域对应关系：

- 华北2（北京）：`cn-beijing.maas.aliyuncs.com`
- 新加坡：`ap-southeast-1.maas.aliyuncs.com`
- 美国（弗吉尼亚）：`us-east-1.maas.aliyuncs.com`（仅 Qwen-OCR 支持）

旧域名 `dashscope.aliyuncs.com` / `dashscope-intl.aliyuncs.com` 仍可使用，但建议迁移。API Key 需提前配置到环境变量 `DASHSCOPE_API_KEY`。

## 意图理解模型

[tongyi-intent-detect-v3](../../raw/model-api-reference/more-models/intent-detect-capability.md) 可在百毫秒级完成意图解析，支持两种工作模式：

### 模式一：意图 + 函数调用（INTENT_MODE）

在 System Message 中声明 `Response in INTENT_MODE.` 并嵌入工具定义（JSON 数组），模型返回结构化标签：

```text
<tags>[function call, json response]</tags>
<tool_call>[{"name": "get_current_weather", "arguments": {"location": "杭州市"}}]</tool_call>
<content></content>
```

需自行用正则解析 `<tags>`、`<tool_call>`、`<content>` 三段内容。

### 模式二：纯意图分类

System Message 中给出意图字典（`{"intent_key": "描述", ...}`），指令为 `Just reply with the chosen tag.`，模型直接返回匹配的意图标签字符串。

**关键规格**：上下文 8,192 Token，最大输出 1,024 Token；输入 0.4 元/百万 Token，输出 1 元/百万 Token；开通后 90 天内有 100 万 Token 免费额度。

## GUI-Plus 界面交互模型

[GUI-Plus](../../raw/model-api-reference/more-models/gui-plus-interface-interaction-model.md) 接收屏幕截图与用户指令，输出鼠标/键盘操作序列（`computer_use` 工具调用），支持 `left_click`、`type`、`scroll`、`key` 等 15 种动作。

**关键参数**：

| 参数 | 说明 |
|------|------|
| `vl_high_resolution_images` | `true` 时像素上限固定为 12,845,056，忽略 `max_pixels` |
| `enable_thinking` | 仅 `gui-plus-2026-02-26` 支持混合思考模式，开启后通过 `reasoning_content` 返回推理过程 |
| `temperature` / `top_p` | 默认均为 0.01，建议保持低值以保证操作确定性 |
| `presence_penalty` | 默认 1.5（高于通用模型），用于减少重复动作 |

非 OpenAI 标准参数（`enable_thinking`、`top_k`）在 Python SDK 中需放入 `extra_body`。

## Qwen-Deep-Research 深度研究模型

该模型采用**两阶段调用**流程：

1. **反问确认**：发送宽泛研究主题 → 模型返回澄清式问题（流式）。
2. **深入研究**：将第一步的 assistant 回复与用户的细化回答拼入 messages → 模型执行多轮网络搜索并生成报告。

响应中通过 `phase` 字段标识当前阶段（`answer` → `ResearchPlanning` → `WebResearch` → `KeepAlive`），`extra.deep_research` 携带搜索引用信息。

**输出格式控制**（`output_format` 参数）：
- `model_detailed_report`（默认）：约 6,000 Token 完整报告
- `model_summary_report`：约 1,500–2,000 Token 摘要

> **注意**：文档示例中第二步调用未显式设置 `stream=True`，但实际仍需流式读取响应。建议始终启用流式以避免超时。

## Qwen-OCR 文字提取模型

[Qwen-OCR](../../raw/model-api-reference/more-models/qwen-vl-ocr-api-reference.md) 系列支持从图像中提取全部文本或按 Prompt 提取结构化字段（如票据信息）。未传 `text` 时默认提取图中所有文字。

**版本差异与像素参数**：

| 模型版本 | 每 Token 像素 | `min_pixels` 默认 | `max_pixels` 默认 | `max_tokens` 上限 |
|----------|--------------|-------------------|-------------------|-------------------|
| `qwen3.5-ocr` / `qwen-vl-ocr-2025-11-20` | 32×32 | 3,072 | 8,388,608 | 32,768（qwen3.5）/ 见选型表 |
| `qwen-vl-ocr` 及更早版本 | 28×28 | 3,136 | 6,422,528 | 4,096（可申请至 8,192） |

> **注意**：`qwen-vl-ocr` 旧版 `max_tokens` 默认仅 4,096，超出需联系商务申请；新版 `qwen3.5-ocr` 已提升至 32,768，无需额外申请。升级模型版本时请同步调整 `min_pixels` / `max_pixels` 的计算基数（28→32）。

OCR 模型还支持 `logprobs` / `top_logprobs` 参数，可返回每个输出 Token 的对数概率，适用于置信度评估场景。

## 通用注意事项

1. **采样参数**：专用模型（GUI-Plus、OCR）的 `temperature`、`top_p`、`top_k` 默认值极低，旨在保证输出确定性，一般无需调整。
2. **[流式输出](../concepts/streaming-output.md)**：所有模型均支持 `stream=true`；深度研究模型因耗时较长，强烈建议使用流式。
3. **地域隔离**：各地域 API Key 不互通，切换地域时需同时更换 Key 和域名。
4. **DashScope CLI 限制**：意图理解模型的 `understanding` 子命令暂不支持 CLI 调用，需使用 Python SDK。

## 来源文档

- [意图理解能力](../../raw/model-api-reference/more-models/intent-detect-capability.md)
- [GUI-Plus API参考](../../raw/model-api-reference/more-models/gui-plus-interface-interaction-model.md)
- [Qwen-Deep-Research API 参考](../../raw/model-api-reference/more-models/qwen-deep-research-api.md)
- [Qwen-OCR API参考](../../raw/model-api-reference/more-models/qwen-vl-ocr-api-reference.md)


