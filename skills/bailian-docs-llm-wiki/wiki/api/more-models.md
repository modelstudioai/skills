# more models

百炼平台提供一系列面向垂直场景的专用模型，包括 OCR 文本识别、意图理解、GUI 界面交互和深度研究等能力。这些模型均通过统一的 [OpenAI 兼容接口](../concepts/openai-compatibility.md)或 DashScope SDK 调用，支持多地域部署与精细化参数控制，适用于对准确性、响应时延或领域适配性有明确要求的生产场景。

## 支持的模型/功能

当前 `more models` 类别下已开放以下专用模型：

- **OCR 识别类**：`qwen3.5-ocr`、`qwen-vl-ocr-2025-11-20`、`qwen-vl-ocr` 等，专用于图像中文字提取与结构化信息抽取，支持 `min_pixels`/`max_pixels` 动态缩放控制图像分辨率。详见 [Qwen-OCR API参考](../../raw/model-api-reference/more-models/qwen-vl-ocr-api-reference.md)。
- **意图理解类**：`tongyi-intent-detect-v3`，毫秒级响应，支持两种模式：① 同时输出意图标签与[函数调用](../concepts/function-calling.md) JSON（需在 system prompt 中声明 `Response in INTENT_MODE.`）；② 仅输出预定义意图标签（需声明 `just reply with the chosen tag.`）。详见 [意图理解能力](../../raw/model-api-reference/more-models/intent-detect-capability.md)。
- **GUI 交互类**：`gui-plus`，面向桌面自动化任务，支持图文多模态输入与工具调用（如 `computer_use`），可选启用思考链（`enable_thinking`）返回推理过程。详见 [GUI-Plus API参考](../../raw/model-api-reference/more-models/gui-plus-interface-interaction-model.md)。
- **深度研究类**：`qwen-deep-research`，仅支持华北2（北京）地域，采用两阶段工作流（反问确认 → 深入研究），自动执行网络搜索、信息整合与报告生成，支持 `model_detailed_report` 与 `model_summary_report` 两种输出格式。详见 [Qwen-Deep-Research API 参考](../../raw/model-api-reference/more-models/qwen-deep-research-api.md)。

> **注意**：文档 1 和文档 3 均提及 `min_pixels` 默认值，但文档 1 对 `qwen3.5-ocr` 标注为 `3072`，而文档 3 对 `gui-plus` 标注为 `3136`；二者模型架构不同，该差异属合理设计，非矛盾信息。但需注意：文档 4 明确指出 `qwen-deep-research` **不支持 [OpenAI 兼容接口](../concepts/openai-compatibility.md)**，仅支持 DashScope SDK，而文档 1、2、3 均提供 OpenAI 兼容调用方式——此为关键能力边界，开发者须严格遵循。

## 关键参数

| 参数 | 适用模型 | 说明 | 默认值 |
|------|----------|------|--------|
| `min_pixels` / `max_pixels` | `qwen3.5-ocr`, `qwen-vl-ocr-*`, `gui-plus` | 图像像素阈值控制缩放行为。`gui-plus` 还受 `vl_high_resolution_images` 影响（见下表） | `qwen3.5-ocr`: 3072 / 8388608；`gui-plus`: 3136 / 1003520（`vl_high_resolution_images=false`） |
| `vl_high_resolution_images` | `gui-plus` | 是否启用高分辨率图像处理（固定上限 12845056 像素） | `false` |
| `enable_thinking` | `gui-plus-2026-02-26` | 是否返回 `reasoning_content` 字段（仅该版本支持） | `false` |
| `output_format` | `qwen-deep-research` | 报告输出粒度：`model_detailed_report`（~6000 Token）或 `model_summary_report`（~1500–2000 Token） | `model_detailed_report` |
| `stream` + `stream_options.include_usage` | 全部 | 流式响应时是否在末尾数据块返回 token 消耗 | `false` |

> **注意**：`top_k`、`repetition_penalty`、`presence_penalty` 等非 OpenAI 标准参数，在 Python SDK 中必须置于 `extra_body` 对象内（如 `extra_body={"top_k": 5}`），否则将被忽略。文档 1 和文档 3 均强调此约束，但文档 2 的示例代码未体现，实际调用时需自行补全。

## 使用方式

- **通用前提**：所有模型均需配置有效的 API Key（[获取与配置 API Key](../preparations/get-api-key.md)），并设置对应地域的 `base_url` 或 `workspace` + `region`。强烈建议迁移至业务空间专属域名（如 `https://{WorkspaceId}.cn-beijing.maas.aliyuncs.com`），以获得更高稳定性与性能 —— 此要求在 [Qwen-OCR API参考](../../raw/model-api-reference/more-models/qwen-vl-ocr-api-reference.md)、[意图理解能力](../../raw/model-api-reference/more-models/intent-detect-capability.md) 和 [GUI-Plus API参考](../../raw/model-api-reference/more-models/gui-plus-interface-interaction-model.md) 中均被列为 **重要** 提示。
- **调用协议**：
  - `qwen3.5-ocr`、`tongyi-intent-detect-v3`、`gui-plus`：支持 [OpenAI 兼容接口](../concepts/openai-compatibility.md)（`/compatible-mode/v1/chat/completions`）与 DashScope SDK。
  - `qwen-deep-research`：**仅支持 DashScope SDK**（`dashscope.Generation.call`），且 endpoint 为 `/api/v1/services/aigc/text-generation/generation`，不兼容 OpenAI 接口 —— 此限制在 [Qwen-Deep-Research API 参考](../../raw/model-api-reference/more-models/qwen-deep-research-api.md) 中明确声明。
- **消息结构**：
  - OCR 与 GUI 模型：`messages` 中 `user` 角色内容支持 `text` + `image_url` 混合数组；
  - 意图模型：`system` 消息需携带特定指令模板（`Response in INTENT_MODE.` 或 `just reply with the chosen tag.`）；
  - Deep Research 模型：必须分两步调用，第二步需将第一步的 `assistant` 回复作为历史上下文传入。

## 限制和注意事项

- **地域限制**：`qwen-deep-research` 仅支持华北2（北京）地域；其余模型在华北2（北京）、新加坡、美国（弗吉尼亚）等多地可用，但需使用对应地域的 `base_url` 或 `region` 配置。
- **协议限制**：`qwen-deep-research` 不支持 OpenAI 兼容接口，强行使用 `/compatible-mode/v1` 将返回错误；其他模型虽支持双协议，但 DashScope SDK 对 `tongyi-intent-detect-v3` 的 `parse_text` 工具解析逻辑更健壮（见 [意图理解能力](../../raw/model-api-reference/more-models/intent-detect-capability.md) 中的正则解析示例）。
- **图像参数一致性**：`min_pixels`/`max_pixels` 的取值范围与默认值因模型而异（如 `qwen3.5-ocr` 与 `qwen-vl-ocr` 的像素/Token 换算系数不同），不可跨模型复用相同数值，须查阅对应模型文档。
- **流式响应处理**：所有模型在 `stream=true` 时，客户端必须按 SSE 协议逐块读取，并自行拼接 `content`；`qwen-deep-research` 的流式响应还包含 `phase`、`status` 等阶段字段，需解析 `output.message.phase` 判断当前处理阶段（如 `WebResearch`、`answer`）。
- **免费额度**：`tongyi-intent-detect-v3` 提供开通后 90 天内 100 万 Token 免费额度（见 [意图理解能力](../../raw/model-api-reference/more-models/intent-detect-capability.md) 表格），其他模型未在原始文档中声明免费额度。

## 来源文档

- [Qwen-OCR API参考](../../raw/model-api-reference/more-models/qwen-vl-ocr-api-reference.md)
- [意图理解能力](../../raw/model-api-reference/more-models/intent-detect-capability.md)
- [GUI-Plus API参考](../../raw/model-api-reference/more-models/gui-plus-interface-interaction-model.md)
- [Qwen-Deep-Research API 参考](../../raw/model-api-reference/more-models/qwen-deep-research-api.md)


