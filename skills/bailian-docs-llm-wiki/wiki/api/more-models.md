# more models

百炼平台提供一系列面向特定任务优化的专用模型，涵盖意图理解、界面交互、深度研究和OCR文字识别等场景。这些模型通过统一API接口调用，支持OpenAI兼容模式与DashScope原生SDK，适用于需要高精度、低延迟或结构化输出的生产环境。所有模型均需配置业务空间专属域名以获得最佳性能。

## 支持的模型/功能

- **意图理解**：`tongyi-intent-detect-v3` 模型支持毫秒级意图识别与[函数调用](../concepts/function-calling.md)生成，适用于对话路由、工具编排等场景。其能力详见 [意图理解能力](../../raw/model-api-reference/more-models/intent-detect-capability.md)。
- **界面交互**：`gui-plus` 系列模型（如 `gui-plus-2026-02-26`）专为GUI自动化设计，支持图像输入、鼠标键盘操作指令生成及混合思考模式，适用于RPA与智能代理开发。
- **深度研究**：`qwen-deep-research` 模型提供两阶段研究流程（反问确认 → 深入分析），自动执行网络搜索、信息整合与报告生成，当前**仅支持华北2（北京）地域**，且**不支持OpenAI兼容接口**，详见 [Qwen-Deep-Research API 参考](../../raw/model-api-reference/more-models/qwen-deep-research-api.md)。
- **OCR文字识别**：`qwen3.5-ocr`、`qwen-vl-ocr-2025-11-20` 等模型支持多分辨率图像文本提取，可自定义Prompt进行结构化字段抽取（如车票、合同关键信息），详见 [Qwen-OCR API参考](../../raw/model-api-reference/more-models/qwen-vl-ocr-api-reference.md)。

> **注意**：文档2（GUI-Plus）与文档4（Qwen-OCR）均提及 `vl_high_resolution_images` 参数，但文档2称其默认值为 `false`，而文档4未定义该参数——该参数**仅对 GUI-Plus 有效**，Qwen-OCR 不支持；Qwen-OCR 使用 `min_pixels`/`max_pixels` 控制图像缩放，二者不可混用。

## 关键参数

| 参数 | 适用模型 | 说明 |
|--------|-----------|------|
| `model` | 全部 | 必填。值为具体模型名，如 `tongyi-intent-detect-v3`、`gui-plus`、`qwen-deep-research`、`qwen3.5-ocr`。 |
| `messages` | 全部 | 必填。`user` 消息中图像需用 `image_url` 类型传入；意图模型要求 `system` 消息含 `Response in INTENT_MODE.` 或意图标签列表。 |
| `base_url` / `workspace` + `region` | 全部 | **必须使用业务空间专属域名**（如 `https://{WorkspaceId}.cn-beijing.maas.aliyuncs.com`），旧域名 `dashscope.aliyuncs.com` 已不推荐。详见 [意图理解能力](../../raw/model-api-reference/more-models/intent-detect-capability.md) 中的迁移说明。 |
| `vl_high_resolution_images` | `gui-plus` 专属 | 布尔值，默认 `false`。启用后图像像素上限固定为 `12845056`，忽略 `max_pixels`。 |
| `output_format` | `qwen-deep-research` 专属 | 可选 `model_detailed_report`（默认，~6000 Token）或 `model_summary_report`（~1500–2000 Token）。 |
| `enable_thinking` | `gui-plus-2026-02-26` 专属 | 布尔值，开启后返回 `reasoning_content` 字段；需通过 `extra_body` 传入（Python SDK）。 |
| `min_pixels` / `max_pixels` | `gui-plus`, `qwen3.5-ocr` 等视觉模型 | 控制图像缩放阈值，单位为像素；不同模型的Token-像素换算关系不同（如 `qwen3.5-ocr`: `32×32`/Token），详见各模型文档。 |

## 使用方式

- **意图理解模型**：  
  - 若需[函数调用](../concepts/function-calling.md)，`system` 消息中必须包含 `Response in INTENT_MODE.` 和 JSON 格式工具定义；响应需用正则解析 `<tags>`/<tool_call>/`<content>` 结构。  
  - 若只需意图分类，`system` 消息中指定标签字典并要求“仅回复所选标签”。  

- **GUI-Plus 模型**：  
  - `user` 消息 `content` 为数组，含 `text`（指令）和 `image_url`（截图）；支持 `min_pixels`/`max_pixels` 调整图像分辨率。  
  - 流式调用时，`stream_options.include_usage=true` 可在末块获取 Token 消耗。  

- **Qwen-Deep-Research 模型**：  
  - **必须分两步调用**：第一步传入宽泛主题，解析模型反问内容；第二步将用户澄清、原始问题与反问内容共同作为 `messages` 输入。  
  - **仅支持 DashScope Python SDK**，不支持 OpenAI 接口或 Java SDK。  

- **Qwen-OCR 模型**：  
  - `user` 消息中 `text` 字段可覆盖默认Prompt（如指定JSON格式提取车票字段）；`image_url.url` 支持 HTTP URL 或 Base64 Data URL。  
  - `max_tokens` 默认值因模型而异（`qwen3.5-ocr`: 32768；`qwen-vl-ocr`: 4096），超限需商务申请。  

## 限制和注意事项

- **地域限制**：`qwen-deep-research` 仅支持华北2（北京）地域；其他模型在华北2、新加坡、美国（弗吉尼亚）等地域可用，但需匹配对应 `base_url`（如弗吉尼亚用 `us-east-1.maas.aliyuncs.com`）。  
- **协议限制**：`qwen-deep-research` **不支持 [OpenAI 兼容接口](../concepts/openai-compatibility.md)**，仅可通过 DashScope Python SDK 调用；GUI-Plus 和 OCR 支持 OpenAI 兼容模式。  
- **流式响应差异**：`qwen-deep-research` 的流式响应包含 `phase`（如 `WebResearch`）、`status`（如 `streamingQueries`）等阶段字段，需按 `phase` 解析内容；其他模型流式响应为标准 OpenAI chunk 格式。  
- **成本与配额**：`tongyi-intent-detect-v3` 提供 100 万 Token 免费额度（开通后90天内），详见 [意图理解能力](../../raw/model-api-reference/more-models/intent-detect-capability.md) 表格。  
- **图像处理**：`gui-plus` 与 `qwen-vl-ocr` 均支持 `min_pixels`/`max_pixels`，但 `gui-plus` 还额外支持 `vl_high_resolution_images`；二者参数不可交叉使用。

## 来源文档

- [意图理解能力](../../raw/model-api-reference/more-models/intent-detect-capability.md)
- [GUI-Plus API参考](../../raw/model-api-reference/more-models/gui-plus-interface-interaction-model.md)
- [Qwen-Deep-Research API 参考](../../raw/model-api-reference/more-models/qwen-deep-research-api.md)
- [Qwen-OCR API参考](../../raw/model-api-reference/more-models/qwen-vl-ocr-api-reference.md)


