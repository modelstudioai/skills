# more models

百炼平台除了通用大语言模型外，还提供了一系列针对特定场景优化的专用模型，包括意图理解、深度研究、文字提取（OCR）以及图形用户界面交互（GUI）。这些模型在响应速度、专业任务精度及多模态处理能力上进行了专项优化，开发者可根据具体业务需求选择调用。本文档汇总了这些专用模型的 API 参考信息、关键参数配置及使用限制。

## 支持的模型与功能

### 1. 意图理解 (Intent Detection)
该模型用于快速解析用户指令并匹配相应的工具或意图标签，适用于智能客服、Agent 路由等场景。
*   **模型名称**：`tongyi-intent-detect-v3`
*   **核心能力**：支持同时输出意图标签与函数调用（Function Call）信息，或仅输出意图分类结果。
*   **性能指标**：上下文长度 8,192 Token，最大输入 8,192 Token，最大输出 1,024 Token。
*   **详细文档**：[意图理解能力](../../raw/model-api-reference/more-models/intent-detect-capability.md)

### 2. Qwen-Deep-Research (深入研究)
专为复杂研究任务设计，通过两阶段流程（反问确认 -> 深入搜索与分析）生成结构化研究报告。
*   **模型名称**：`qwen-deep-research`
*   **适用场景**：需要全面深入分析的行业研究、学术调研等。
*   **详细文档**：[Qwen-Deep-Research API 参考](../../raw/model-api-reference/more-models/qwen-deep-research-api.md)

### 3. Qwen-OCR (文字提取)
基于视觉语言模型的高精度文字识别与结构化提取能力，支持票据、文档、电商图等场景。
*   **主要模型版本**：`qwen3.5-ocr`, `qwen-vl-ocr-2025-11-20`, `qwen-vl-ocr`
*   **核心特性**：支持自定义 Prompt 进行结构化信息提取（如 JSON 格式输出），具备高分辨率图像处理能力。
*   **详细文档**：[Qwen-OCR API参考](../../raw/model-api-reference/more-models/qwen-vl-ocr-api-reference.md)

### 4. GUI-Plus (界面交互)
专门用于理解和操作图形用户界面的模型，能够根据屏幕截图执行点击、输入、滚动等操作。
*   **模型名称**：`gui-plus` (部分版本如 `gui-plus-2026-02-26` 支持混合思考模式)
*   **核心能力**：模拟人类操作电脑/手机界面，支持鼠标键盘动作预测。
*   **详细文档**：[GUI-Plus API参考](../../raw/model-api-reference/more-models/gui-plus-interface-interaction-model.md)

## 关键参数说明

不同模型的关键参数存在差异，以下是各模型的核心配置项：

| 模型 | 关键参数 | 说明 |
| :--- | :--- | :--- |
| **意图理解** | `system_prompt` | 必须包含 `Response in INTENT_MODE.` 以启用意图+函数调用模式；或指定标签列表以启用纯意图模式。 |
| **Qwen-Deep-Research** | `output_format` | `model_detailed_report` (默认，约6000 Token) 或 `model_summary_report` (摘要，约1500-2000 Token)。 |
| **Qwen-OCR** | `min_pixels` / `max_pixels` | 控制图像缩放阈值。新版模型 (`qwen3.5-ocr`) 每 Token 对应 $32 \times 32$ 像素，旧版为 $28 \times 28$ 像素。 |
| **GUI-Plus** | `vl_high_resolution_images` | 设为 `true` 时固定像素上限为 12,845,056，忽略 `max_pixels` 设置，适用于高精度界面元素识别。 |
| **通用** | `stream` | 所有模型均支持流式输出，建议在生产环境中开启以提升用户体验。 |

> **注意**：
> *   **Qwen-Deep-Research** 的 `messages` 结构特殊，需遵循“两步走”逻辑：第一步传入初始问题获取澄清内容，第二步将澄清内容及用户回答一并传入以触发深度研究。
> *   **Qwen-OCR** 和 **GUI-Plus** 中，`temperature` 和 `top_p` 通常建议保持默认值（极低随机性），以确保提取或操作结果的准确性和可复现性。

## 使用方式与地域限制

### 接入方式
1.  **[OpenAI 兼容接口](../concepts/openai-compatible-interface.md)**：
    *   **意图理解**、**Qwen-OCR**、**GUI-Plus** 均支持 OpenAI SDK 兼容模式。
    *   Base URL 示例：`https://{WorkspaceId}.cn-beijing.maas.aliyuncs.com/compatible-mode/v1`
2.  **DashScope SDK**：
    *   所有模型均支持 DashScope Python SDK。
    *   **Qwen-Deep-Research** **仅支持** DashScope Python SDK，暂不支持 Java SDK 或 [OpenAI 兼容接口](../concepts/openai-compatible-interface.md)。

### 地域可用性
*   **华北2（北京）**：所有上述模型均可用。建议使用业务空间专属域名以获得更高稳定性。
*   **新加坡**：**Qwen-OCR** 和 **GUI-Plus** 可用。**意图理解** 文档提及支持新加坡地域，但需注意 API Key 隔离。
*   **美国（弗吉尼亚）**：仅 **Qwen-OCR** 明确列出支持该地域。
*   **Qwen-Deep-Research**：**仅限华北2（北京）地域**。

> **注意**：
> 阿里云百炼已推出业务空间专属域名（如 `https://{WorkspaceId}.cn-beijing.maas.aliyuncs.com`），相比通用域名 `dashscope.aliyuncs.com` 能提供更优的性能和稳定性。虽然现有通用域名仍可使用，但强烈建议迁移至专属域名。请确保使用的 API Key 与目标地域匹配。

## 限制与注意事项

1.  **SDK 兼容性差异**：
    *   **Qwen-Deep-Research** 目前处于早期阶段，仅支持 Python DashScope SDK。若需在其他语言中使用，需自行封装 HTTP 请求或等待后续更新。
    *   **意图理解** 的 DashScope CLI 暂不支持 `understanding` 子命令，推荐使用 Python SDK 或直接调用 HTTP API。

2.  **图像分辨率处理**：
    *   **Qwen-OCR** 不同版本的像素-Token 换算比例不同（$32^2$ vs $28^2$）。在调整 `min_pixels` 和 `max_pixels` 时，务必查阅对应模型版本的换算关系，否则可能导致图像被过度压缩或放大，影响识别精度。
    *   **GUI-Plus** 在处理高分辨率屏幕时，开启 `vl_high_resolution_images` 会显著增加 Token 消耗，需权衡成本与效果。

3.  **计费与额度**：
    *   **意图理解** 提供 100万 Token 免费额度（开通后90天内有效）。
    *   **Qwen-Deep-Research** 因涉及网络搜索和多轮推理，Token 消耗较大，建议在测试阶段监控 `usage` 字段中的 `input_tokens` 和 `output_tokens`。

4.  **数据隐私与安全**：
    *   **Qwen-Deep-Research** 会执行实时网络搜索，请勿在 Prompt 中包含敏感个人信息或机密商业数据。
    *   **GUI-Plus** 接收屏幕截图，可能包含敏感 UI 信息，部署时需确保传输链路加密及存储合规。

## 来源文档

- [更多模型](../../raw/model-api-reference/more-models.md) · [官网](https://help.aliyun.com/zh/model-studio/more-models)
- [Qwen-Deep-Research API 参考](../../raw/model-api-reference/more-models/qwen-deep-research-api.md) · [官网](https://help.aliyun.com/zh/model-studio/qwen-deep-research-api)
- [意图理解能力](../../raw/model-api-reference/more-models/intent-detect-capability.md) · [官网](https://help.aliyun.com/zh/model-studio/intent-detect-capability)
- [GUI-Plus API参考](../../raw/model-api-reference/more-models/gui-plus-interface-interaction-model.md) · [官网](https://help.aliyun.com/zh/model-studio/gui-plus-interface-interaction-model)
- [Qwen-OCR API参考](../../raw/model-api-reference/more-models/qwen-vl-ocr-api-reference.md) · [官网](https://help.aliyun.com/zh/model-studio/qwen-vl-ocr-api-reference)


