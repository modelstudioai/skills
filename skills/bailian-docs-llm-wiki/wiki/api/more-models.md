# more models

百炼平台除通用文本生成模型外，还提供面向特定任务的专用模型集合，包括意图理解、深入研究、文字提取（OCR）和界面交互（GUI 自动化）。这些模型的调用方式与通用模型基本一致（[OpenAI 兼容接口](../concepts/openai-compatible-api.md)或 DashScope API），但在参数、地域支持和 SDK 兼容性上各有差异。本文汇总各模型的接入要点，详细参数请查阅对应原始文档。

## 支持的模型

根据 [更多模型](../../raw/model-api-reference/more-models.md) 的目录，当前包含四类：

| 模型 | 用途 | 调用方式 |
| --- | --- | --- |
| `tongyi-intent-detect-v3` | 百毫秒级意图识别与工具选择 | OpenAI 兼容 / DashScope Python SDK |
| `qwen-deep-research` | 联网深度研究报告生成 | 仅 DashScope Python SDK |
| `qwen3.5-ocr`、`qwen-vl-ocr` 系列 | 图像文字提取与结构化信息抽取 | OpenAI 兼容 / DashScope |
| `gui-plus`（含 `gui-plus-2026-02-26`） | GUI 截图理解与操作指令生成 | OpenAI 兼容 / DashScope |

### 意图理解

`tongyi-intent-detect-v3` 上下文长度 8,192 Token，最大输出 1,024 Token；输入 0.4 元/百万 Token，输出 1 元/百万 Token，开通后 90 天内有 100 万 Token 免费额度。支持两种模式，均通过 System Message 控制：

- **意图 + 函数调用**：System Message 中放入 JSON 格式的工具列表，并以 `Response in INTENT_MODE.` 结尾。响应为 `<tags>...</tags><tool_call>...</tool_call><content>...</content>` 结构，需自行用正则解析（原文提供了 `parse_text` 参考实现）。
- **仅意图分类**：System Message 中放入 `{"意图名": "描述"}` 字典，要求模型只回复选中的 tag。

完整示例见 [意图理解能力](../../raw/model-api-reference/more-models/intent-detect-capability.md)。

> **注意**：该文档末尾的说明中出现了 `Understanding.call(model='opennlu-v1', ...)` 的旧版用法，与正文推荐的 `tongyi-intent-detect-v3` + chat completions 调用方式不一致，属于遗留接口，新接入请以正文示例为准。

### Qwen-Deep-Research

采用**两阶段调用**流程：

1. **反问确认**：传入宽泛的研究主题，模型流式返回澄清式问题。
2. **深入研究**：将第一步的问题作为 `assistant` 消息回传，再追加一条 `user` 消息回答澄清问题，模型执行研究规划 → 网络搜索 → 报告生成。

关键参数：

- `output_format`：`model_detailed_report`（默认，约 6000 Token 详尽报告）或 `model_summary_report`（约 1500–2000 Token 摘要）。
- 响应中 `message.phase` 标识阶段：`answer` / `ResearchPlanning` / `WebResearch` / `KeepAlive`；`extra.deep_research.research` 携带搜索轮次（1–15）、`references`（回答阶段引用）与 `webSites`（搜索阶段来源）。
- `finished` / `finish_reason` 用于判断流式输出是否结束。

请求体与响应字段详见 [Qwen-Deep-Research API 参考](../../raw/model-api-reference/more-models/qwen-deep-research-api.md)。

> **注意**：该模型**仅支持华北2（北京）地域**，且**仅支持 Python DashScope SDK**，不支持 Java SDK 与 [OpenAI 兼容接口](../concepts/openai-compatible-api.md)——这与其他 [more](more.md) models 的接入方式不同，请勿套用通用调用模板。

### Qwen-OCR

通过 `messages` 中的 `image_url`（URL 或 Base64 Data URL）传入图像，`text` 字段传入抽取 Prompt；不传 Prompt 时默认提取图中全部文本。可配合 Prompt 要求以 JSON 输出结构化字段（如票据信息抽取）。

像素阈值与模型版本相关：

| 模型 | 每 Token 像素 | min_pixels 默认 | max_pixels 默认 / 上限 | max_tokens |
| --- | --- | --- | --- | --- |
| `qwen3.5-ocr`、`qwen-vl-ocr-2025-11-20` | 32×32 | 3072 | 8,388,608 / 30,720,000 | `qwen3.5-ocr` 为 32768 |
| `qwen-vl-ocr` 及更早版本 | 28×28 | 3136 | 6,422,528 / 23,520,000 | `qwen-vl-ocr` 为 4096（4097–8192 需联系商务申请） |

另支持 `logprobs` / `top_logprobs`（0–5）返回 Token 对数概率。采样参数（`temperature=0.01`、`top_p=0.001`、`top_k=1` 等）建议保持默认。详见 [Qwen-OCR API参考](../../raw/model-api-reference/more-models/qwen-vl-ocr-api-reference.md)。

### GUI-Plus

面向 GUI 自动化：输入屏幕截图 + 任务指令，模型输出 `computer_use` 工具调用（`left_click`、`type`、`key`、`scroll`、`terminate`、`answer` 等 action），由客户端在真实环境中执行。System Message 中需按原文模板声明工具 schema 与屏幕分辨率（示例为 1000×1000）。

关键参数：

- `vl_high_resolution_images`：`true` 时像素上限固定为 12,845,056 并忽略 `max_pixels`；`false`（默认）时 `max_pixels` 默认 1,003,520、上限 12,845,056。
- `enable_thinking`：仅 `gui-plus-2026-02-26` 为混合思考模型，开启后思考内容经 `reasoning_content` 返回。非 OpenAI 标准参数，Python SDK 需放入 `extra_body`。
- 采样默认值偏确定性：`temperature=0.01`、`top_p=0.01`、`top_k=1`、`presence_penalty=1.5`。

完整参数与多轮示例见 [GUI-Plus API参考](../../raw/model-api-reference/more-models/gui-plus-interface-interaction-model.md)。

## 使用方式

1. 获取对应地域的 API Key 并配置到环境变量 `DASHSCOPE_API_KEY`，按需安装 OpenAI 或 DashScope SDK。
2. 推荐使用业务空间专属域名（`{WorkspaceId}` 在控制台业务空间详情页查看）：
   - 华北2（北京）：`https://{WorkspaceId}.cn-beijing.maas.aliyuncs.com`
   - 新加坡：`https://{WorkspaceId}.ap-southeast-1.maas.aliyuncs.com`
   - 美国（弗吉尼亚，仅 Qwen-OCR 文档列出）：`https://{WorkspaceId}.us-east-1.maas.aliyuncs.com`
   - OpenAI 兼容路径追加 `/compatible-mode/v1`；DashScope 文本生成路径为 `/api/v1/services/aigc/text-generation/generation`。
3. 旧域名 `dashscope.aliyuncs.com` / `dashscope-intl.aliyuncs.com` 仍可用，但官方建议迁移。

最小示例（Qwen-OCR，OpenAI 兼容）：

```python
from openai import OpenAI
import os

client = OpenAI(
    api_key=os.getenv("DASHSCOPE_API_KEY"),
    base_url="https://{WorkspaceId}.cn-beijing.maas.aliyuncs.com/compatible-mode/v1",
)
completion = client.chat.completions.create(
    model="qwen3.5-ocr",
    messages=[{"role": "user", "content": [
        {"type": "image_url", "image_url": {"url": "https://example.com/doc.jpg"}},
        {"type": "text", "text": "提取图中全部文字，以 JSON 输出关键字段"},
    ]}],
)
print(completion.choices[0].message.content)
```

## 限制和注意事项

- **地域与 API Key 绑定**：各地域 API Key 不通用；Qwen-Deep-Research 仅限北京地域。
- **SDK 兼容性差异**：Qwen-Deep-Research 不支持 [OpenAI 兼容接口](../concepts/openai-compatible-api.md)和 Java SDK；意图理解的 dashscope CLI 不支持相关子命令，需用 Python SDK。
- **非标准参数传递**：`top_k`、`enable_thinking` 等在 Python OpenAI SDK 中须放入 `extra_body`；Node.js SDK / HTTP 调用则作为顶层参数。
- **stop 数组**：不可混用字符串与 `token_id`。
- **输出截断**：`max_tokens` 超过模型上限会被截断或报错，`qwen-vl-ocr` 提升输出上限需商务申请。

> **注意**：GUI-Plus 文档中 `max_tokens` 的说明链接指向了 Qwen-OCR 的"模型选型"章节，疑为文档复制遗留错误，实际最大输出长度应以 GUI-Plus 自身的模型说明为准。

> **注意**：各文档列出的可用地域不完全一致（Qwen-OCR 含弗吉尼亚地域，意图理解与 GUI-Plus 仅提及北京和新加坡），跨地域部署前请以控制台实际可选模型列表为准。

## 来源文档

- [Qwen-Deep-Research API 参考](../../raw/model-api-reference/more-models/qwen-deep-research-api.md) · [官网](https://help.aliyun.com/zh/model-studio/qwen-deep-research-api)
- [意图理解能力](../../raw/model-api-reference/more-models/intent-detect-capability.md) · [官网](https://help.aliyun.com/zh/model-studio/intent-detect-capability)
- [更多模型](../../raw/model-api-reference/more-models.md) · [官网](https://help.aliyun.com/zh/model-studio/more-models)
- [GUI-Plus API参考](../../raw/model-api-reference/more-models/gui-plus-interface-interaction-model.md) · [官网](https://help.aliyun.com/zh/model-studio/gui-plus-interface-interaction-model)
- [Qwen-OCR API参考](../../raw/model-api-reference/more-models/qwen-vl-ocr-api-reference.md) · [官网](https://help.aliyun.com/zh/model-studio/qwen-vl-ocr-api-reference)


