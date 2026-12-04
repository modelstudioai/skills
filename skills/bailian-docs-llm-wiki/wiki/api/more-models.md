# more models

百炼平台的「更多模型」分类收录了面向特定任务的专用模型，包括机器翻译（Qwen-MT）、意图理解（tongyi-intent-detect-v3）、深入研究（Qwen-Deep-Research）、文字提取（Qwen-OCR）和界面交互（GUI-Plus）。这些模型大多通过 [OpenAI 兼容接口](../concepts/openai-compatible-interface.md)或 DashScope API 调用，但各自在支持地域、调用方式和参数上有差异，本文汇总其核心用法与限制。模型清单参见 [更多模型](../../raw/model-api-reference/more-models.md)。

## 支持的模型一览

| 模型 | 用途 | 调用方式 | 支持地域 |
| --- | --- | --- | --- |
| `qwen-mt-plus` | 机器翻译，支持术语干预、翻译记忆 | OpenAI 兼容 / DashScope | 北京、新加坡、美国（弗吉尼亚） |
| `tongyi-intent-detect-v3` | 意图识别 + 函数调用选择 | OpenAI 兼容 / DashScope | 北京等（业务空间域名） |
| `qwen-deep-research` | 两阶段深度研究报告生成 | 仅 Python DashScope SDK / HTTP | **仅华北2（北京）** |
| `qwen3.5-ocr`、`qwen-vl-ocr-*` | 图像文字提取、结构化信息抽取 | OpenAI 兼容 / DashScope | 北京、新加坡、美国（弗吉尼亚） |
| `gui-plus`（含 `gui-plus-2026-02-26`） | GUI 截图理解与操作指令生成 | OpenAI 兼容 / DashScope | 北京、新加坡 |

> **注意**：[更多模型](../../raw/model-api-reference/more-models.md) 的目录页仅列出意图理解、Qwen-Deep-Research、Qwen-OCR、GUI-Plus 四项，未包含 Qwen-MT，但 [Qwen-MT API参考](../../raw/model-api-reference/more-models/qwen-mt-api.md) 实际位于同一目录下，目录页可能未及时更新。

## 通用接入方式

所有模型均要求先获取 API Key 并配置到环境变量 `DASHSCOPE_API_KEY`。**各地域的 API Key 不通用**。

推荐使用业务空间专属域名（性能与稳定性更好，旧域名 `dashscope.aliyuncs.com` / `dashscope-intl.aliyuncs.com` 仍可用）：

```text
# OpenAI 兼容 base_url（以北京为例）
https://{WorkspaceId}.cn-beijing.maas.aliyuncs.com/compatible-mode/v1

# DashScope base_http_api_url
https://{WorkspaceId}.cn-beijing.maas.aliyuncs.com/api/v1
```

`{WorkspaceId}` 为业务空间 ID，可在百炼控制台「业务空间详情」页面查看。新加坡地域将 `cn-beijing` 替换为 `ap-southeast-1`，弗吉尼亚地域替换为 `us-east-1`。

非 OpenAI 标准参数（如 `translation_options`、`top_k`、`enable_thinking`）通过 Python OpenAI SDK 调用时须放入 `extra_body`；Node.js SDK 或 HTTP 调用时作为顶层参数传递。

## Qwen-MT：机器翻译

详见 [Qwen-MT API参考](../../raw/model-api-reference/more-models/qwen-mt-api.md)。待翻译文本放在 User Message 中，通过 `translation_options` 控制翻译行为：

| 参数 | 说明 |
| --- | --- |
| `source_lang` | 源语言，如 `"Chinese"`，支持 `"auto"` 自动检测 |
| `target_lang` | 目标语言，如 `"English"` |
| `terms` | 术语干预列表，每项含 `source`/`target`，强制指定术语译法 |
| `tm_list` | 翻译记忆列表，提供参考句对引导译文风格 |

```python
completion = client.chat.completions.create(
    model="qwen-mt-plus",
    messages=[{"role": "user", "content": "我看到这个视频后没有笑"}],
    extra_body={
        "translation_options": {
            "source_lang": "Chinese",
            "target_lang": "English"
        }
    }
)
```

## 意图理解：tongyi-intent-detect-v3

详见 [意图理解能力](../../raw/model-api-reference/more-models/intent-detect-capability.md)。上下文长度 8,192 Token，最大输出 1,024 Token；输入 0.4 元/百万 Token，输出 1 元/百万 Token，开通后 90 天内有 100 万 Token 免费额度。

两种工作模式，均由 System Message 控制：

1. **意图 + 函数调用**：System Message 中嵌入工具定义 JSON，并以 `Response in INTENT_MODE.` 结尾。响应为带 `<tags>`、`<tool_call>`、`<content>` 标签的文本，需自行用正则解析出工具名与参数（原文提供了 `parse_text` 参考实现）。
2. **仅意图分类**：System Message 中给出 `{"意图标签": "描述"}` 字典，指示模型只回复选中的标签。

```python
system_prompt = f"""You are Qwen, created by Alibaba Cloud. You are a helpful assistant. You may call one or more tools to assist with the user query. The tools you can use are as follows:
{json.dumps(tools, ensure_ascii=False)}
Response in INTENT_MODE."""
```

> **注意**：该文档末尾的说明中出现了 `Understanding.call(model='opennlu-v1', ...)` 示例，`opennlu-v1` 是旧版 NLU 模型，与正文主推的 `tongyi-intent-detect-v3` 不一致，新项目建议直接使用后者。

## Qwen-Deep-Research：深入研究

详见 [Qwen-Deep-Research API 参考](../../raw/model-api-reference/more-models/qwen-deep-research-api.md)。采用**两阶段调用流程**：

1. **反问确认**：传入宽泛的研究主题，模型流式返回澄清式问题。
2. **深入研究**：将第一步的问题作为 Assistant Message 回传，再追加一条回答聚焦方向的 User Message，模型执行研究规划 → 网络搜索 → 生成报告。

关键参数与响应字段：

- `output_format`：`model_detailed_report`（默认，约 6000 Token 详尽报告）或 `model_summary_report`（约 1500–2000 Token 摘要）。
- 响应 `message.phase` 标识阶段：`answer` / `ResearchPlanning` / `WebResearch` / `KeepAlive`；`status` 标识阶段内状态（`typing`、`streamingQueries`、`streamingWebResult` 等）。
- `extra.deep_research.research` 包含搜索轮次（`id` 取值 1–15）、`references`（回答阶段引用来源）与 `webSites`（搜索阶段参考网页），可用于溯源展示。

**限制**：仅支持华北2（北京）地域；仅支持 Python DashScope SDK 与 HTTP 调用，不支持 Java SDK 和 [OpenAI 兼容接口](../concepts/openai-compatible-interface.md)。

> **注意**：原文响应示例中的字段拼写为 `fininshed` / `fininshed_reason`，与参数说明中的 `finished` / `finished_reason` 不一致，解析响应时建议对两种拼写做兼容处理。

## Qwen-OCR：文字提取

详见 [Qwen-OCR API参考](../../raw/model-api-reference/more-models/qwen-vl-ocr-api-reference.md)。User Message 的 `content` 为数组，包含 `image_url`（URL 或 Base64 Data URL）与可选的 `text` 提示词。不传 `text` 时默认提取图中全部文本；传入自定义 Prompt 可实现票据字段抽取等结构化任务（可要求 JSON 输出）。

不同版本的像素换算与阈值不同：

| 模型 | 每 Token 像素 | min_pixels 默认 | max_pixels 默认 / 上限 | max_tokens |
| --- | --- | --- | --- | --- |
| `qwen3.5-ocr`、`qwen-vl-ocr-2025-11-20` | 32×32 | 3072 | 8388608 / 30720000 | qwen3.5-ocr 为 32768 |
| `qwen-vl-ocr` 及更早版本 | 28×28 | 3136 | 6422528 / 23520000 | qwen-vl-ocr 为 4096 |

其他要点：

- 图像小于 `min_pixels` 会被放大，大于 `max_pixels` 会被缩小，区间内按原图识别。
- `qwen-vl-ocr` 如需将输出提升至 4097–8192 Token，须联系商务经理申请。
- 支持 `logprobs` / `top_logprobs`（0–5）返回候选 Token 概率。
- `temperature`（默认 0.01）、`top_p`（默认 0.001）、`top_k`（默认 1）等采样参数建议保持默认，以保证提取结果的确定性。

## GUI-Plus：界面交互

详见 [GUI-Plus API参考](../../raw/model-api-reference/more-models/gui-plus-interface-interaction-model.md)。模型接收屏幕截图与任务指令，输出 GUI 操作（点击、输入、滚动等）。典型用法是在 System Message 中定义 `computer_use` 工具，声明可用动作枚举（`left_click`、`type`、`key`、`scroll`、`wait`、`terminate`、`answer` 等）及坐标参数，屏幕分辨率约定为 1000×1000。

关键参数：

- `vl_high_resolution_images`：为 `true` 时像素上限固定为 12845056 并忽略 `max_pixels`；为 `false`（默认）时由 `max_pixels` 控制（默认 1003520，最大 12845056）。
- `enable_thinking`：仅 `gui-plus-2026-02-26` 为混合思考模型，开启后思考内容经 `reasoning_content` 字段返回。
- 采样默认值偏确定性：`temperature=0.01`、`top_p=0.01`、`top_k=1`、`presence_penalty=1.5`。

> **注意**：GUI-Plus 文档中 `max_tokens` 的说明链接指向了 Qwen-OCR 的「模型选型」章节，疑为编辑遗留错误，实际最大输出长度请以 GUI-Plus 自身的模型说明为准。

## 通用限制与注意事项

- **地域隔离**：API Key 与 endpoint 按地域区分；Qwen-Deep-Research 仅限北京地域，跨地域调用会失败。
- **[流式输出](../concepts/streaming-output.md)**：多数模型支持 `stream=true`，配合 `stream_options.include_usage=true` 可在最后一个数据块获取 Token 消耗；Qwen-Deep-Research 依赖流式响应中的 `phase`/`status` 判断进度，需逐块处理。
- **停止词**：`stop` 为数组时不可混用字符串与 `token_id`。
- **采样参数**：`temperature` 与 `top_p` 建议只调整其中一个；OCR 与 GUI 类任务建议保持低随机性默认值。

## 来源文档

- [Qwen-MT API参考](../../raw/model-api-reference/more-models/qwen-mt-api.md) · [官网](https://help.aliyun.com/zh/model-studio/qwen-mt-api)
- [意图理解能力](../../raw/model-api-reference/more-models/intent-detect-capability.md) · [官网](https://help.aliyun.com/zh/model-studio/intent-detect-capability)
- [更多模型](../../raw/model-api-reference/more-models.md) · [官网](https://help.aliyun.com/zh/model-studio/more-models)
- [Qwen-Deep-Research API 参考](../../raw/model-api-reference/more-models/qwen-deep-research-api.md) · [官网](https://help.aliyun.com/zh/model-studio/qwen-deep-research-api)
- [GUI-Plus API参考](../../raw/model-api-reference/more-models/gui-plus-interface-interaction-model.md) · [官网](https://help.aliyun.com/zh/model-studio/gui-plus-interface-interaction-model)
- [Qwen-OCR API参考](../../raw/model-api-reference/more-models/qwen-vl-ocr-api-reference.md) · [官网](https://help.aliyun.com/zh/model-studio/qwen-vl-ocr-api-reference)


