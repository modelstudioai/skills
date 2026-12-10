# more models

百炼「更多模型」是一组面向特定任务的专用模型集合，覆盖意图理解、机器翻译、OCR 文字提取、深度研究和 GUI 界面交互等场景。这些模型大多复用 `chat/completions` 接口协议，通过模型名与少量专用参数（如 `translation_options`、`min_pixels`、`output_format`）区分能力，但在支持地域、SDK 类型和调用流程上存在差异。本文汇总各模型的接入方式、关键参数与已知限制，细节以各原始 API 文档为准。

## 模型总览

| 能力 | 模型名 | 接口 | 参考文档 |
| --- | --- | --- | --- |
| 意图理解 / 工具选择 | `tongyi-intent-detect-v3` | OpenAI 兼容、DashScope | [意图理解能力](../../raw/model-api-reference/more-models/intent-detect-capability.md) |
| 机器翻译 | `qwen-mt-plus` 等 | OpenAI 兼容、DashScope | [Qwen-MT API参考](../../raw/model-api-reference/more-models/qwen-mt-api.md) |
| 文字提取（OCR） | `qwen3.5-ocr`、`qwen-vl-ocr-2025-11-20`、`qwen-vl-ocr` 等 | OpenAI 兼容、DashScope | [Qwen-OCR API参考](../../raw/model-api-reference/more-models/qwen-vl-ocr-api-reference.md) |
| 深入研究 | `qwen-deep-research` | 仅 DashScope（Python SDK） | [Qwen-Deep-Research API 参考](../../raw/model-api-reference/more-models/qwen-deep-research-api.md) |
| 界面交互（GUI 自动化） | `gui-plus`、`gui-plus-2026-02-26` | OpenAI 兼容、DashScope | [GUI-Plus API参考](../../raw/model-api-reference/more-models/gui-plus-interface-interaction-model.md) |

> **注意**：目录页 [更多模型](../../raw/model-api-reference/more-models.md) 仅列出意图理解、Qwen-Deep-Research、Qwen-OCR、GUI-Plus 四项，未收录 Qwen-MT，但 Qwen-MT 的 API 文档实际位于同一目录下。以各模型 API 文档为准，目录页可能滞后。

## 接入方式与地域

前提条件统一为：获取 API Key → 配置到环境变量 `DASHSCOPE_API_KEY` → 安装对应 SDK。各地域 API Key 不通用。

推荐使用业务空间专属域名（`{WorkspaceId}` 在控制台「业务空间详情」查看），旧域名 `dashscope.aliyuncs.com` / `dashscope-intl.aliyuncs.com` 仍可用：

| 地域 | OpenAI 兼容 base_url |
| --- | --- |
| 华北2（北京） | `https://{WorkspaceId}.cn-beijing.maas.aliyuncs.com/compatible-mode/v1` |
| 新加坡 | `https://{WorkspaceId}.ap-southeast-1.maas.aliyuncs.com/compatible-mode/v1` |
| 美国（弗吉尼亚） | `https://{WorkspaceId}.us-east-1.maas.aliyuncs.com/compatible-mode/v1` |

DashScope 原生 HTTP 路径为 `/api/v1/services/aigc/text-generation/generation`，Python SDK 可通过 `dashscope.base_http_api_url` 或 `dashscope.Client(workspace=..., region=...)` 指定。

- Qwen-MT、Qwen-OCR：北京、新加坡、弗吉尼亚三地域。
- Qwen-Deep-Research：**仅**华北2（北京）。
- GUI-Plus：文档仅给出北京地域 endpoint。

## 各模型关键参数与用法

### 意图理解（tongyi-intent-detect-v3）

上下文 8,192 Token，最大输出 1,024 Token；输入 0.4 元/百万 Token，输出 1 元/百万 Token，开通后 90 天内有 100 万 Token 免费额度。

两种工作模式均由 System Message 控制：

- **意图 + 函数调用**：System Message 中注入工具 JSON 数组，并以 `Response in INTENT_MODE.` 结尾。返回形如 `<tags>...</tags><tool_call>[{"name":...,"arguments":{...}}]</tool_call><content>...</content>`，需自行用正则解析（文档提供了 `parse_text` 实现）。
- **仅意图分类**：System Message 中注入 `{"意图标签": "描述"}` 字典，要求 `Just reply with the chosen tag.`，模型直接返回标签字符串。

```python
system_prompt = f"""You are Qwen, created by Alibaba Cloud. You are a helpful assistant. You may call one or more tools to assist with the user query. The tools you can use are as follows:
{json.dumps(tools, ensure_ascii=False)}
Response in INTENT_MODE."""
```

> **注意**：[意图理解能力](../../raw/model-api-reference/more-models/intent-detect-capability.md) 中残留了旧模型 `opennlu-v1` 与 `dashscope.Understanding.call(sentence=..., labels=...)` 的示例，与正文主推的 `tongyi-intent-detect-v3` + `chat.completions` 用法不一致，属于历史信息，新接入请勿使用。

### 机器翻译（Qwen-MT）

通过 `translation_options` 控制翻译行为；Python SDK 需放入 `extra_body`，Node.js/HTTP 作为顶层参数。

| 字段 | 说明 |
| --- | --- |
| `source_lang` | 源语言，如 `Chinese`，可设 `auto` 自动检测 |
| `target_lang` | 目标语言，如 `English` |
| `terms` | 术语干预，`[{"source": "...", "target": "..."}]` |
| `tm_list` | 翻译记忆，提供平行句对作为参考 |

待翻译文本放在 User Message 的 `content` 中，无需额外提示词。

### 文字提取（Qwen-OCR）

User Message 的 `content` 为数组，元素 `type` 取 `text` 或 `image_url`；图片支持 URL 或 Base64 Data URL。不传 `text` 时使用默认 Prompt（输出图中全部文本，不含额外描述）；传入自定义 Prompt 可做票据/证照等结构化字段抽取。

图像分辨率参数按模型分档：

| 模型 | 每 Token 像素 | `min_pixels` 默认/最小 | `max_pixels` 默认 | `max_pixels` 上限 |
| --- | --- | --- | --- | --- |
| `qwen3.5-ocr`、`qwen-vl-ocr-2025-11-20` | 32×32 | 3072 | 8388608 | 30720000 |
| `qwen-vl-ocr` 及更早版本 | 28×28 | 3136 | 6422528 | 23520000 |

`max_tokens`：`qwen3.5-ocr` 默认与上限均为 32768；`qwen-vl-ocr` 默认与上限为 4096，需提升至 4097~8192 时须联系商务经理申请（提供主账号 ID、图像类型、模型名、预计 QPS 等）。

采样参数默认值偏确定性：`temperature=0.01`、`top_p=0.001`、`top_k=1`、`repetition_penalty=1.0`、`presence_penalty=0.0`，OCR 场景建议保持默认。另支持 `logprobs`/`top_logprobs`（0~5）、`seed`、`stop`、`stream` 与 `stream_options.include_usage`。

### 深入研究（qwen-deep-research）

两阶段调用流程：

1. **反问确认**：传入宽泛的研究主题，模型返回澄清式问题。
2. **深入研究**：将第一步的 assistant 回复作为对话历史回传，再追加一条 user 消息回答澄清问题，模型输出研究报告。

`output_format` 可选 `model_detailed_report`（默认，约 6000 Token）或 `model_summary_report`（约 1500–2000 Token）。

流式响应中 `output.message.phase` 标识阶段：`answer`（反问/回答）、`ResearchPlanning`（研究规划）、`WebResearch`（网络搜索）、`KeepAlive`（连接保持）；`status` 取 `typing`、`finished`、`streamingQueries`、`streamingWebResult`、`WebResultFinished`。引用信息位于 `extra.deep_research.research`：搜索轮次 `id` 取值 1–15，`references`（回答阶段的引用）与 `webSites`（搜索阶段的参考网页）包含 `title`、`url`、`description`、`index_number` 等字段。

> **注意**：[Qwen-Deep-Research API 参考](../../raw/model-api-reference/more-models/qwen-deep-research-api.md) 声明「仅支持 Python DashScope SDK，暂不支持 Java SDK 与 [OpenAI 兼容接口](../concepts/openai-compatible-api.md)」，但同页又给出了 curl（`X-DashScope-SSE: enable`）示例；此外第二步示例调用 `Generation.call` 时未传 `stream=True` 却按流式迭代。实际接入建议显式设置 `stream=True`，并以 SDK 实测行为为准。

### 界面交互（GUI-Plus）

模型名 `gui-plus`；System Message 中以 `<tools></tools>` 包裹 `computer_use` 函数定义，模型据此输出动作。支持的 `action` 包括 `key`、`type`、`mouse_move`、`left_click`、`left_click_drag`、`right_click`、`middle_click`、`double_click`、`triple_click`、`scroll`、`hscroll`、`wait`、`terminate`、`answer`、`interact`；坐标基于 1000×1000 的屏幕分辨率归一化描述。

图像参数：`min_pixels` 默认与最小值 3136；`max_pixels` 在 `vl_high_resolution_images=false` 时默认 1003520、上限 12845056；置为 `true` 时启用固定分辨率策略，像素上限固定 12845056 且忽略 `max_pixels`。

`enable_thinking` 仅对混合思考版本 `gui-plus-2026-02-26` 有效，开启后思考内容通过 `reasoning_content` 返回；Python SDK 需放入 `extra_body`。默认 `temperature=0.01`、`top_p=0.01`、`top_k=1`、`presence_penalty=1.5`。

> **注意**：GUI-Plus 的 `presence_penalty` 默认值为 1.5，而 Qwen-OCR 为 0.0；两者 `top_p` 默认值也不同（0.01 vs 0.001）。跨模型复用同一套采样配置时需注意差异。另外 [GUI-Plus API参考](../../raw/model-api-reference/more-models/gui-plus-interface-interaction-model.md) 中 `max_tokens` 的「模型选型」链接指向了 Qwen-OCR 文档，属文档链接错误，GUI-Plus 的最大输出长度请以其自身模型列表为准。

## 通用约定

- 非 OpenAI 标准参数（`top_k`、`enable_thinking`、`translation_options` 等）：Python SDK 放入 `extra_body`；Node.js SDK 与 HTTP 作为顶层参数传递。
- `stream=true` 时可用 `stream_options.include_usage=true` 在最后一个数据块获取 Token 消耗。
- `stop` 为数组时不可混用字符串与 `token_id`。
- `temperature` 与 `top_p` 建议只调整其中一个。

## 限制与注意事项

1. **地域绑定**：Qwen-Deep-Research 仅限北京地域，跨地域调用会失败；各地域 API Key 独立。
2. **SDK 支持不齐**：Deep Research 不支持 [OpenAI 兼容接口](../concepts/openai-compatible-api.md)与 Java SDK；dashscope CLI 不支持 `understanding` 子命令。
3. **输出长度限制**：意图理解最大输出仅 1024 Token；`qwen-vl-ocr` 默认 4096 Token 需申请才能提升；Deep Research 报告长度由 `output_format` 决定。
4. **解析成本**：意图理解的 INTENT_MODE 返回的是带标签的文本而非标准 `tool_calls` 结构，需要客户端正则解析后再驱动工具执行。
5. **图像开销**：`min_pixels`/`max_pixels` 直接影响图像 Token 数与计费，高分辨率策略（`vl_high_resolution_images`）会显著增加输入 Token。
6. **域名迁移**：建议迁移至业务空间专属域名以获得更好的稳定性，旧域名仍可用但示例中的 `{WorkspaceId}` 必须替换为真实业务空间 ID。

## 来源文档

- [更多模型](../../raw/model-api-reference/more-models.md) · [官网](https://help.aliyun.com/zh/model-studio/more-models)
- [意图理解能力](../../raw/model-api-reference/more-models/intent-detect-capability.md) · [官网](https://help.aliyun.com/zh/model-studio/intent-detect-capability)
- [Qwen-MT API参考](../../raw/model-api-reference/more-models/qwen-mt-api.md) · [官网](https://help.aliyun.com/zh/model-studio/qwen-mt-api)
- [Qwen-OCR API参考](../../raw/model-api-reference/more-models/qwen-vl-ocr-api-reference.md) · [官网](https://help.aliyun.com/zh/model-studio/qwen-vl-ocr-api-reference)
- [Qwen-Deep-Research API 参考](../../raw/model-api-reference/more-models/qwen-deep-research-api.md) · [官网](https://help.aliyun.com/zh/model-studio/qwen-deep-research-api)
- [GUI-Plus API参考](../../raw/model-api-reference/more-models/gui-plus-interface-interaction-model.md) · [官网](https://help.aliyun.com/zh/model-studio/gui-plus-interface-interaction-model)


