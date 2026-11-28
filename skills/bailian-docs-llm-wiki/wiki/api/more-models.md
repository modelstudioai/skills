# more models

百炼平台提供一系列面向垂直场景的专用模型，覆盖机器翻译、意图理解、OCR文字识别、深度研究与GUI界面交互等任务。这些模型通过统一的 [OpenAI 兼容接口](../concepts/openai-compatible-api.md)或 DashScope SDK 调用，支持多地域部署与精细化参数控制，适用于对准确性、结构化输出或跨模态理解有明确需求的开发者场景。

## 支持的模型/功能

当前 `more models` 类别下已开放以下专用模型：

- **Qwen-MT（机器翻译）**：支持中英等多语种高质量翻译，提供术语干预与翻译记忆能力，适用于技术文档、本地化等场景。详见 [Qwen-MT API参考](../../raw/model-api-reference/more-models/qwen-mt-api.md)。
- **tongyi-intent-detect-v3（意图理解）**：毫秒级响应，支持两种模式：① 输出结构化[函数调用](../concepts/function-calling.md)（需在 System Message 中声明 `Response in INTENT_MODE.`）；② 仅输出预定义标签（需指定 `just reply with the chosen tag.`）。该模型不返回自然语言解释，仅输出解析结果。
- **Qwen-OCR 系列（文字识别）**：包括 `qwen3.5-ocr`、`qwen-vl-ocr-2025-11-20` 等，支持图像文本提取与结构化信息抽取（如车票、合同关键字段），支持 `min_pixels`/`max_pixels` 图像分辨率控制。
- **Qwen-Deep-Research（深度研究）**：仅支持华北2（北京）地域，采用两阶段交互式流程（反问确认 → 深入研究），自动执行网络搜索、信息整合与报告生成，**暂不支持 [OpenAI 兼容接口](../concepts/openai-compatible-api.md)**，必须使用 DashScope Python SDK 调用。详见 [Qwen-Deep-Research API 参考](../../raw/model-api-reference/more-models/qwen-deep-research-api.md)。
- **GUI-Plus（界面交互）**：专为 GUI 自动化设计，支持截图理解与工具调用（如 `computer_use`），可结合 `enable_thinking` 参数返回推理过程。其图像处理参数（如 `vl_high_resolution_images`）行为与 Qwen-OCR 不同，需注意区分。

> **注意**：文档 3（Qwen-OCR）与文档 5（GUI-Plus）对 `min_pixels` 默认值描述存在差异：前者明确给出 `qwen3.5-ocr` 的默认值为 3072，后者对 `gui-plus` 仅写“默认值和最小值均为 3136”。因二者模型架构与图像 [Token](../concepts/token.md) 计算逻辑不同，此差异属合理设计，非矛盾。

## 关键参数

| 参数 | 适用模型 | 说明 | 示例/默认值 |
|------|----------|------|-------------|
| `base_url` | 所有 OpenAI 兼容模型 | 必须使用业务空间专属域名，格式为 `https://{WorkspaceId}.{region}.maas.aliyuncs.com/compatible-mode/v1`。地域支持：`cn-beijing`、`ap-southeast-1`、`us-east-1`。 | `https://{WorkspaceId}.cn-beijing.maas.aliyuncs.com/compatible-mode/v1` |
| `translation_options` | `qwen-mt-plus` | 翻译专用参数，嵌套于 `extra_body`（OpenAI SDK）或顶层（curl/DashScope）。含 `source_lang`、`target_lang`、`terms`（术语表）、`tm_list`（翻译记忆）。 | `{ "source_lang": "Chinese", "target_lang": "English" }` |
| `min_pixels` / `max_pixels` | `qwen3.5-ocr`, `gui-plus` | 控制输入图像缩放阈值（单位：像素）。注意：`qwen3.5-ocr` 基于 `32×32` [Token](../concepts/token.md) 像素比，`gui-plus` 基于 `28×28`；且 `gui-plus` 的 `max_pixels` 行为受 `vl_high_resolution_images` 开关影响。详见 [Qwen-OCR API参考](../../raw/model-api-reference/more-models/qwen-vl-ocr-api-reference.md)。 | `min_pixels=3072`, `max_pixels=8388608`（Qwen-OCR） |
| `output_format` | `qwen-deep-research` | 指定研究报告格式：`model_detailed_report`（约6000 [Token](../concepts/token.md)，默认）或 `model_summary_report`（约1500–2000 Token）。 |
| `enable_thinking` | `gui-plus-2026-02-26` | 仅该混合思考模型支持。开启后返回 `reasoning_content` 字段。需通过 `extra_body` 传入（Python SDK）。 | `extra_body={"enable_thinking": True}` |

## 使用方式

- **通用前提**：所有模型均需 [获取与配置 API Key](../preparations/get-api-key.md)，并确保环境变量 `DASHSCOPE_API_KEY` 已设置。OpenAI SDK 用户需安装 `openai>=1.0.0`；DashScope 用户需安装 `dashscope`。
- **OpenAI 兼容调用**：适用于 `qwen-mt-plus`、`qwen3.5-ocr`、`gui-plus`。使用 `client.chat.completions.create()`，`model` 字段填入对应模型名，`base_url` 必须为业务空间专属地址。
- **DashScope SDK 调用**：适用于 `tongyi-intent-detect-v3` 和 `qwen-deep-research`。其中 `qwen-deep-research` **强制要求使用 DashScope Python SDK**（文档 4 明确说明“暂不支持 Java SDK 与 [OpenAI 兼容接口](../concepts/openai-compatible-api.md)”），且必须设置 `dashscope.base_http_api_url` 为 `https://{WorkspaceId}.cn-beijing.maas.aliyuncs.com/api/v1`。
- **多轮交互模式**：
  - `qwen-deep-research`：严格两阶段——先以单条 `user` 消息发起，解析模型反问后，将 `user` + `assistant`（反问） + `user`（澄清）三元组作为第二步输入。
  - `gui-plus`：支持标准多轮对话（`system`/`user`/`assistant`），`assistant` 消息内容需为纯文本，不可含图像。

## 限制和注意事项

- **地域限制**：`qwen-deep-research` 仅支持华北2（北京）地域；`qwen-mt-plus`、`qwen3.5-ocr`、`gui-plus`、`tongyi-intent-detect-v3` 均支持北京、新加坡、美国（弗吉尼亚）三地，但各地区 API Key 不互通，需分别申请。
- **协议兼容性**：`qwen-deep-research` 不支持 OpenAI 兼容接口，此为硬性限制，不可绕过。
- **图像参数陷阱**：`qwen3.5-ocr` 与 `gui-plus` 的 `min_pixels`/`max_pixels` 默认值与计算逻辑不同（前者基于 `32×32`，后者基于 `28×28`），混用会导致图像失真或报错。务必依据目标模型查阅对应文档。
- **流式响应解析**：`qwen-deep-research` 的流式响应结构特殊，需按 `phase`（如 `ResearchPlanning`、`WebResearch`）和 `status` 字段判断当前阶段，并从 `output.message.content` 或 `output.message.extra.deep_research` 中提取有效载荷，而非直接读取 `choices[0].message.content`。
- **成本与配额**：`tongyi-intent-detect-v3` 提供 100 万 Token 免费额度（开通后 90 天内），详情见其文档中的免费额度说明。

## 来源文档

- [Qwen-MT API参考](../../raw/model-api-reference/more-models/qwen-mt-api.md)
- [意图理解能力](../../raw/model-api-reference/more-models/intent-detect-capability.md)
- [Qwen-OCR API参考](../../raw/model-api-reference/more-models/qwen-vl-ocr-api-reference.md)
- [Qwen-Deep-Research API 参考](../../raw/model-api-reference/more-models/qwen-deep-research-api.md)
- [GUI-Plus API参考](../../raw/model-api-reference/more-models/gui-plus-interface-interaction-model.md)


