# more models

百炼平台提供一系列面向特定任务的专用模型，涵盖深度研究、OCR文字识别、GUI界面交互和意图理解等场景。这些模型通过 DashScope 或 [OpenAI 兼容接口](../concepts/openai-compatible-interface.md)调用，支持多地域部署与精细化参数控制。

## 支持的模型/功能

- **Qwen-Deep-Research**：两阶段深度研究报告生成模型，支持反问确认与深入研究流程，适用于需要结构化、长篇幅分析的场景。[Qwen-Deep-Research API 参考](../../raw/model-api-reference/more-models/qwen-deep-research-api.md)  
- **Qwen-OCR 系列（如 `qwen3.5-ocr`, `qwen-vl-ocr`）**：多模态 OCR 模型，支持图像文本提取与结构化信息抽取，兼容 OpenAI 接口。[Qwen-OCR API参考](../../raw/model-api-reference/more-models/qwen-vl-ocr-api-reference.md)  
- **GUI-Plus**：专为桌面 GUI 自动化设计的视觉语言模型，支持工具调用、屏幕理解与交互指令生成。[GUI-Plus API参考](../../raw/model-api-reference/more-models/gui-plus-interface-interaction-model.md)  
- **tongyi-intent-detect-v3**：毫秒级意图识别模型，支持[函数调用](../concepts/function-calling.md)（INTENT_MODE）与纯标签分类两种输出模式，适用于 Agent 工具路由场景。[意图理解能力](../../raw/model-api-reference/more-models/intent-detect-capability.md)

> **注意**：文档 1 明确指出 Qwen-Deep-Research **仅支持华北2（北京）地域且仅限 Python DashScope SDK**；而文档 2 和 3 均声明其模型支持 [OpenAI 兼容接口](../concepts/openai-compatible-interface.md)（含 Node.js/Python SDK）及多地域（北京、新加坡、弗吉尼亚），二者在接口兼容性上存在明确差异，开发者需按模型选型严格匹配调用方式。

## 关键参数

| 参数 | 适用模型 | 说明 | 默认值 |
|------|----------|------|--------|
| `output_format` | `qwen-deep-research` | 控制报告详略程度：`model_detailed_report`（约6000 [Token](../concepts/token.md)）或 `model_summary_report`（1500–2000 [Token](../concepts/token.md)） | `model_detailed_report` |
| `min_pixels` / `max_pixels` | `qwen3.5-ocr`, `gui-plus` | 图像预处理像素阈值，单位为像素；不同模型对应像素/[Token](../concepts/token.md) 比例不同（如 `qwen3.5-ocr`: 32×32，`qwen-vl-ocr`: 28×28） | 见各模型文档，默认值不一致 |
| `vl_high_resolution_images` | `gui-plus` | 启用高分辨率图像处理（固定上限 12845056 像素），覆盖 `max_pixels` 设置 | `false` |
| `enable_thinking` | `gui-plus-2026-02-26` | 开启混合思考模式，返回 `reasoning_content` 字段 | `false` |
| `stream_options.include_usage` | 所有支持流式的模型 | 是否在流式响应最后一个 chunk 中返回 token 消耗 | `false` |

> **注意**：文档 2 中 `qwen-vl-ocr` 的 `max_pixels` 默认值为 `6422528`，而文档 3 中 `gui-plus` 的 `max_pixels` 默认值为 `1003520`（当 `vl_high_resolution_images=false`），二者数值不同且无统一基准，使用时须以具体模型文档为准。

## 使用方式

- **地域与 endpoint 配置**：所有模型均推荐使用业务空间专属域名（如 `https://{WorkspaceId}.cn-beijing.maas.aliyuncs.com`），而非旧版 `dashscope.aliyuncs.com`。详见 [Qwen-OCR API参考](../../raw/model-api-reference/more-models/qwen-vl-ocr-api-reference.md) 和 [意图理解能力](../../raw/model-api-reference/more-models/intent-detect-capability.md)。
- **SDK 调用**：
  - Qwen-Deep-Research：**仅支持 Python DashScope SDK**，需显式设置 `dashscope.base_http_api_url` 为北京地域 URL。
  - 其余模型（OCR、GUI-Plus、intent-detect）：支持 OpenAI SDK（Python/Node.js）与 DashScope SDK，`base_url` 或 `client` 初始化需匹配地域。
- **System Message 规范**：
  - `tongyi-intent-detect-v3` 必须包含 `Response in INTENT_MODE.`（[函数调用](../concepts/function-calling.md)）或 `Just reply with the chosen tag.`（纯意图）指令，否则无法触发对应解析逻辑。
  - `gui-plus` 推荐使用 system message 定义工具 schema 以启用自动化交互。

## 限制和注意事项

- **地域限制**：Qwen-Deep-Research 严格限定于华北2（北京）地域，其他模型虽支持多地域，但各区域 endpoint 不可混用。
- **SDK 限制**：Qwen-Deep-Research 不支持 Java SDK 与 [OpenAI 兼容接口](../concepts/openai-compatible-interface.md)，此限制在 [Qwen-Deep-Research API 参考](../../raw/model-api-reference/more-models/qwen-deep-research-api.md) 中明确强调。
- **图像参数一致性**：`min_pixels`/`max_pixels` 的取值范围与默认值因模型而异（如 `qwen3.5-ocr` 与 `qwen-vl-ocr` 的像素/Token 比例不同），不可跨模型复用配置。
- **流式响应解析**：`qwen-deep-research` 的流式响应中 `phase` 字段（如 `ResearchPlanning`, `WebResearch`）和 `status` 字段（如 `typing`, `streamingQueries`）是关键状态标识，客户端需据此处理分阶段输出；而 OCR/GUI-Plus 的流式响应遵循标准 OpenAI 格式，无阶段语义。
- **免费额度**：`tongyi-intent-detect-v3` 提供 100 万 Token 免费额度（开通后 90 天内），详见 [意图理解能力](../../raw/model-api-reference/more-models/intent-detect-capability.md)。

## 来源文档

- [Qwen-Deep-Research API 参考](../../raw/model-api-reference/more-models/qwen-deep-research-api.md)
- [Qwen-OCR API参考](../../raw/model-api-reference/more-models/qwen-vl-ocr-api-reference.md)
- [GUI-Plus API参考](../../raw/model-api-reference/more-models/gui-plus-interface-interaction-model.md)
- [意图理解能力](../../raw/model-api-reference/more-models/intent-detect-capability.md)


