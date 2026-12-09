# more models

百炼平台除通用文本生成模型外，还提供一组面向特定任务的专用模型，包括意图理解、机器翻译、深入研究、文字提取（OCR）和界面交互（GUI 自动化）。这些模型大多兼容 OpenAI Chat Completions 接口，可通过 OpenAI SDK、DashScope SDK 或 HTTP 直接调用，但在支持地域、调用方式和参数上各有差异。本页汇总各模型的接入要点与限制，便于开发者快速选型和集成。

## 支持的模型总览

| 能力 | 模型名称 | 调用方式 | 支持地域 |
| --- | --- | --- | --- |
| 意图理解 | `tongyi-intent-detect-v3` | OpenAI 兼容 / DashScope Python SDK | 北京、新加坡等 |
| 机器翻译 | `qwen-mt-plus` | OpenAI 兼容 / DashScope | 北京、新加坡、美国（弗吉尼亚） |
| 深入研究 | `qwen-deep-research` | **仅** DashScope Python SDK / HTTP | **仅**华北2（北京） |
| 文字提取 | `qwen3.5-ocr`、`qwen-vl-ocr-2025-11-20`、`qwen-vl-ocr` 等 | OpenAI 兼容 / DashScope | 北京、新加坡、美国（弗吉尼亚） |
| 界面交互 | `gui-plus`、`gui-plus-2026-02-26` | OpenAI 兼容 / DashScope | 北京 |

入口索引见 [更多模型](../../raw/model-api-reference/more-models.md)。

> **注意**：[更多模型](../../raw/model-api-reference/more-models.md) 的目录页未列出 Qwen-MT，但 [Qwen-MT API参考](../../raw/model-api-reference/more-models/qwen-mt-api.md) 实际位于同一目录下，属于该分类的一部分，目录可能未及时更新。

## 通用接入方式

所有模型均需先获取 API Key 并配置到环境变量 `DASHSCOPE_API_KEY`。各地域 API Key 不通用。

推荐使用业务空间专属域名（性能与稳定性更好，旧域名 `dashscope.aliyuncs.com` / `dashscope-intl.aliyuncs.com` 仍可用）：

- 北京：`https://{WorkspaceId}.cn-beijing.maas.aliyuncs.com/compatible-mode/v1`
- 新加坡：`https://{WorkspaceId}.ap-southeast-1.maas.aliyuncs.com/compatible-mode/v1`
- 美国（弗吉尼亚）：`https://{WorkspaceId}.us-east-1.maas.aliyuncs.com/compatible-mode/v1`

`{WorkspaceId}` 为业务空间 ID，可在百炼控制台「业务空间详情」查看。DashScope 原生 HTTP 路径为 `/api/v1/services/aigc/text-generation/generation`。

非 OpenAI 标准参数（如 `top_k`、`enable_thinking`、`translation_options`）在 Python OpenAI SDK 中需放入 `extra_body`；Node.js SDK 与 HTTP 调用则作为顶层参数传递。

## 意图理解（tongyi-intent-detect-v3）

百毫秒级解析用户意图并选择工具，适合 Agent 路由、意图分类场景。详见 [意图理解能力](../../raw/model-api-reference/more-models/intent-detect-capability.md)。

**规格与计费**：上下文 8,192 Token，最大输入 8,192，最大输出 1,024；输入 0.4 元/百万 Token，输出 1 元/百万 Token；开通后 90 天内有 100 万 Token 免费额度。

**两种工作模式**（通过 System Message 切换）：

1. **意图 + 函数调用**：System Message 中嵌入 JSON 格式的工具列表，并以 `Response in INTENT_MODE.` 结尾。响应为带标签的文本：

   ```text
   <tags>[function call, json response]</tags><tool_call>[{"name": "get_current_weather", "arguments": {"location": "杭州市"}}]</tool_call><content></content>
   ```

   需用正则自行解析 `<tags>`、`<tool_call>`、`<content>` 三段内容（原文提供了 `parse_text` 参考实现），**不是**标准的 `tool_calls` 字段。

2. **仅意图分类**：System Message 中给出 `{"意图标签": "描述"}` 字典，并要求 `Just reply with the chosen tag.`，模型只返回选中的标签。

> **注意**：意图理解文档中残留了旧模型 `opennlu-v1` 的 `dashscope.Understanding.call()` 示例，与当前推荐的 `tongyi-intent-detect-v3` + Chat Completions 调用方式不一致，请以新模型的示例为准。

## 机器翻译（Qwen-MT）

通过 `translation_options` 扩展参数控制翻译行为，详见 [Qwen-MT API参考](../../raw/model-api-reference/more-models/qwen-mt-api.md)：

```python
completion = client.chat.completions.create(
    model="qwen-mt-plus",
    messages=[{"role": "user", "content": "我看到这个视频后没有笑"}],
    extra_body={
        "translation_options": {
            "source_lang": "Chinese",   # 可设为 "auto" 自动检测
            "target_lang": "English",
            "terms": [{"source": "石墨烯", "target": "graphene"}],      # 术语干预
            "tm_list": [{"source": "原文句", "target": "参考译文"}]      # 翻译记忆
        }
    }
)
```

关键参数：

- `source_lang` / `target_lang`：源语言与目标语言，源语言支持 `auto`。
- `terms`：术语表，强制指定专有名词译法。
- `tm_list`：翻译记忆，提供相似句对以对齐风格与措辞。

待翻译文本放在 User Message 中，无需额外 Prompt。

## 深入研究（Qwen-Deep-Research）

自动进行网络搜索并生成研究报告，详见 [Qwen-Deep-Research API 参考](../../raw/model-api-reference/more-models/qwen-deep-research-api.md)。

**硬性限制**：仅支持华北2（北京）地域；仅支持 Python DashScope SDK 与 HTTP（SSE），不支持 Java SDK 和 [OpenAI 兼容接口](../concepts/openai-compatible-api.md)。

**两阶段调用流程**：

1. **反问确认**：传入宽泛的研究主题（User Message），模型流式返回澄清式问题。
2. **深入研究**：将「原始问题 + 模型反问（assistant）+ 用户补充回答（user）」拼成 messages 再次调用，模型执行研究并输出报告。

**关键参数与响应字段**：

- `output_format`：`model_detailed_report`（默认，约 6000 Token 详尽报告）或 `model_summary_report`（约 1500–2000 Token 摘要）。
- `message.phase`：标识当前阶段——`answer`（反问/回答）、`ResearchPlanning`（研究规划）、`WebResearch`（网络搜索）、`KeepAlive`（连接保持）。
- `extra.deep_research.research`：包含 `researchGoal`、`query`、搜索轮次 `id`（1–15）、`learningMap`；回答阶段含 `references`（引用来源），搜索阶段含 `webSites`。
- `finished` / `finish_reason`：判断流式输出是否结束（`stop` / `length`）。

建议以流式方式消费响应，并根据 `phase` 与 `status` 分别渲染各阶段进度。

## 文字提取（Qwen-OCR）

从图像中提取文字或结构化信息，详见 [Qwen-OCR API参考](../../raw/model-api-reference/more-models/qwen-vl-ocr-api-reference.md)。图像通过 `image_url`（URL 或 Base64 Data URL）传入，可在 `text` 字段自定义提取 Prompt（如按 JSON 格式抽取票据字段）；不传时默认提取图中全部文本。

**像素与 Token 换算**（影响计费和 `min_pixels`/`max_pixels` 设置）：

| 模型 | 每 Token 像素 | min_pixels 默认/最小 | max_pixels 默认 | max_pixels 上限 |
| --- | --- | --- | --- | --- |
| `qwen3.5-ocr`、`qwen-vl-ocr-2025-11-20` | 32×32 | 3072 | 8388608 | 30720000 |
| `qwen-vl-ocr` 及更早版本 | 28×28 | 3136 | 6422528 | 23520000 |

**max_tokens 限制**：

- `qwen3.5-ocr`：默认与最大均为 32768。
- `qwen-vl-ocr`：默认与最大为 4096；如需提升至 4097–8192，须联系商务经理申请（提供主账号 ID、图像类型、预计 QPS 等）。

采样参数默认值偏确定性（`temperature=0.01`、`top_p=0.001`、`top_k=1`），OCR 场景建议保持默认。另支持 `logprobs`/`top_logprobs`（0–5）、`seed`、`stop` 等通用参数。

## 界面交互（GUI-Plus）

面向 GUI 自动化：输入屏幕截图与任务指令，模型输出鼠标/键盘操作，详见 [GUI-Plus API参考](../../raw/model-api-reference/more-models/gui-plus-interface-interaction-model.md)。

- 在 System Message 中以 `<tools>` XML 标签声明 `computer_use` 工具，支持的 `action` 包括：`key`、`type`、`mouse_move`、`left_click`、`left_click_drag`、`right_click`、`double_click`、`scroll`、`wait`、`terminate`、`answer`、`interact` 等；坐标基于约定的屏幕分辨率（示例为 1000×1000）。
- `vl_high_resolution_images`（默认 `false`）：设为 `true` 时图像像素上限固定为 12845056（约 16384 Token），并忽略 `max_pixels`；为 `false` 时由 `max_pixels` 控制（默认 1003520，最大 12845056）。`min_pixels` 默认与最小值为 3136。
- `enable_thinking`：仅混合思考版本 `gui-plus-2026-02-26` 支持，开启后思考内容经 `reasoning_content` 字段返回；Python SDK 中需放入 `extra_body`。
- 默认采样参数：`temperature=0.01`、`top_p=0.01`、`presence_penalty=1.5`（用于抑制操作序列重复）。

## 限制与注意事项汇总

1. **地域与协议差异**：Qwen-Deep-Research 仅限北京地域且不支持 [OpenAI 兼容接口](../concepts/openai-compatible-api.md)；其余模型基本支持 OpenAI 兼容调用。跨地域部署前先确认模型可用性。
2. **非标准参数传递**：`translation_options`、`top_k`、`enable_thinking` 等在 Python OpenAI SDK 中必须放入 `extra_body`，否则会被忽略。
3. **响应解析**：意图理解模型返回自定义标签文本而非标准 `tool_calls`；Deep-Research 返回多阶段流式结构，均需专门的客户端解析逻辑。
4. **图像成本控制**：OCR 与 GUI-Plus 的图像 Token 消耗由像素阈值决定，合理设置 `min_pixels`/`max_pixels` 可平衡识别精度与费用。
5. **旧域名迁移**：建议统一迁移至 `{WorkspaceId}.<region>.maas.aliyuncs.com` 专属域名；旧域名当前仍可用，但新域名性能与稳定性更优。

## 来源文档

- [更多模型](../../raw/model-api-reference/more-models.md) · [官网](https://help.aliyun.com/zh/model-studio/more-models)
- [意图理解能力](../../raw/model-api-reference/more-models/intent-detect-capability.md) · [官网](https://help.aliyun.com/zh/model-studio/intent-detect-capability)
- [Qwen-MT API参考](../../raw/model-api-reference/more-models/qwen-mt-api.md) · [官网](https://help.aliyun.com/zh/model-studio/qwen-mt-api)
- [Qwen-Deep-Research API 参考](../../raw/model-api-reference/more-models/qwen-deep-research-api.md) · [官网](https://help.aliyun.com/zh/model-studio/qwen-deep-research-api)
- [Qwen-OCR API参考](../../raw/model-api-reference/more-models/qwen-vl-ocr-api-reference.md) · [官网](https://help.aliyun.com/zh/model-studio/qwen-vl-ocr-api-reference)
- [GUI-Plus API参考](../../raw/model-api-reference/more-models/gui-plus-interface-interaction-model.md) · [官网](https://help.aliyun.com/zh/model-studio/gui-plus-interface-interaction-model)


