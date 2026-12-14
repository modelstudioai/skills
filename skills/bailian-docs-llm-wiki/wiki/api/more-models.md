# more models

百炼平台除了通用大语言模型外，还提供了一系列针对特定场景优化的专用模型，涵盖意图理解、深度研究、文字提取（OCR）及界面交互（GUI）等能力。这些模型在响应速度、专业精度或复杂任务处理上具有显著优势，开发者可根据具体业务需求选择调用。本文档汇总了这些专用模型的 API 参考信息、关键参数配置及使用限制。

## 支持的模型与功能

### 1. 意图理解模型 (Intent Detection)
该模型能够在百毫秒级时间内快速解析用户意图并选择合适的工具。主要支持 `tongyi-intent-detect-v3` 模型，具备同时输出意图标签与函数调用信息的能力。详见 [意图理解能力](../../raw/model-api-reference/more-models/intent-detect-capability.md)。

*   **核心特性**：低延迟、支持 Tool Calling、可自定义意图标签集。
*   **适用场景**：智能客服路由、Agent 工具调度、多轮对话状态管理。

### 2. Qwen-Deep-Research (深入研究模型)
专为复杂研究任务设计，通过“反问确认”和“深入研究”两阶段流程，生成结构完整、内容详尽的深度研究报告。详见 [Qwen-Deep-Research API 参考](../../raw/model-api-reference/more-models/qwen-deep-research-api.md)。

*   **核心特性**：自动规划搜索路径、引用网络来源、支持[流式输出](../concepts/streaming-output.md)研究过程。
*   **适用场景**：行业分析报告、学术文献综述、竞品调研。

### 3. Qwen-OCR (文字提取模型)
基于视觉语言模型的高精度文字提取能力，支持从图像中提取文本、表格及结构化信息。支持 `qwen3.5-ocr`、`qwen-vl-ocr-2025-11-20` 等多个版本。详见 [Qwen-OCR API参考](../../raw/model-api-reference/more-models/qwen-vl-ocr-api-reference.md)。

*   **核心特性**：高精度识别、支持 Prompt 引导提取特定字段、可控制图像分辨率阈值。
*   **适用场景**：票据识别、文档数字化、电商图片信息提取。

### 4. GUI-Plus (界面交互专用模型)
专为计算机使用代理（Computer Use Agent）设计，能够根据屏幕截图执行鼠标点击、键盘输入等操作。支持 `gui-plus` 模型。详见 [GUI-Plus API参考](../../raw/model-api-reference/more-models/gui-plus-interface-interaction-model.md)。

*   **核心特性**：像素级坐标定位、支持多种操作动作（click, type, scroll 等）、混合思考模式。
*   **适用场景**：自动化测试、RPA 流程机器人、跨应用操作辅助。

## 关键参数说明

不同模型的关键参数差异较大，以下是各模型的核心配置项：

| 模型类别 | 关键参数 | 说明 |
| :--- | :--- | :--- |
| **意图理解** | `System Message` | 必须包含 `Response in INTENT_MODE.` 以启用意图+工具调用模式；或指定标签列表以仅输出意图。 |
| **Deep-Research** | `output_format` | 可选 `model_detailed_report` (默认，约6000 Token) 或 `model_summary_report` (摘要，约1500-2000 Token)。 |
| **Qwen-OCR** | `min_pixels` / `max_pixels` | 控制输入图像的缩放阈值。新模型 (`qwen3.5-ocr`) 每 Token 对应 $32 \times 32$ 像素，旧模型为 $28 \times 28$。 |
| **GUI-Plus** | `vl_high_resolution_images` | 设为 `true` 时，固定像素上限为 12,845,056，忽略 `max_pixels` 设置，适用于高分辨率界面识别。 |

> **注意**：
> 关于图像 Token 与像素的转换关系，[Qwen-OCR API参考](../../raw/model-api-reference/more-models/qwen-vl-ocr-api-reference.md) 指出 `qwen3.5-ocr` 和 `qwen-vl-ocr-2025-11-20` 使用 $32 \times 32$ 像素/Token，而早期模型使用 $28 \times 28$。在计算 `min_pixels` 和 `max_pixels` 时，请务必根据所选模型版本调整系数，否则可能导致图像被错误缩放从而影响识别精度。

## 使用方式

所有模型均支持通过 DashScope SDK 或 [OpenAI 兼容接口](../concepts/openai-compatible-interface.md)进行调用。

### 1. 域名迁移建议
阿里云百炼已推出业务空间专属域名，以提升稳定性和性能。建议在代码中优先使用以下格式的新域名：
*   **华北2（北京）**：`https://{WorkspaceId}.cn-beijing.maas.aliyuncs.com`
*   **新加坡**：`https://{WorkspaceId}.ap-southeast-1.maas.aliyuncs.com`

其中 `{WorkspaceId}` 可在控制台“业务空间详情”页面获取。现有通用域名 `dashscope.aliyuncs.com` 仍可用，但长期来看建议迁移。

### 2. 调用示例简述
*   **意图理解**：需在 System Prompt 中注入工具定义 JSON 字符串，并添加指令 `Response in INTENT_MODE.`。响应需通过正则解析 `<tags>`、`<tool_call>` 和 `<content>` 标签。
*   **Deep-Research**：需分两步调用。第一步发送初始问题获取澄清反问；第二步将反问内容及用户回答作为历史消息再次发送，触发深度搜索与报告生成。
*   **OCR/GUI**：在 `messages` 的 `content` 数组中传入 `image_url` 对象，并可附加 `text` 类型的 Prompt 来指导提取逻辑。

## 限制与注意事项

1.  **地域限制**：
    *   **Qwen-Deep-Research**：**仅支持华北2（北京）地域**。其他地域无法调用此模型。
    *   **GUI-Plus**：目前主要文档示例集中在华北2（北京），使用前请确认目标地域是否开通。

2.  **SDK 兼容性**：
    *   **Qwen-Deep-Research**：当前**仅支持 Python DashScope SDK**，暂不支持 Java SDK 和 [OpenAI 兼容接口](../concepts/openai-compatible-interface.md)。
    *   **意图理解**：DashScope CLI 暂不支持 `understanding` 子命令，请使用 Python SDK。

3.  **计费与额度**：
    *   `tongyi-intent-detect-v3` 提供 100万 Token 免费额度（有效期90天）。
    *   OCR 和 Deep-Research 模型通常按 Token 消耗计费，Deep-Research 因涉及多次搜索和长文本生成，单次请求成本较高，建议在生产环境中做好预算监控。

4.  **参数非标准性**：
    *   部分参数如 `top_k`、`enable_thinking`、`vl_high_resolution_images` 并非 OpenAI 标准参数。在使用 OpenAI SDK 调用时，可能需要将其放入 `extra_body` 中传递，具体请参考各模型的 API 文档细节。

## 来源文档

- [更多模型](../../raw/model-api-reference/more-models.md) · [官网](https://help.aliyun.com/zh/model-studio/more-models)
- [意图理解能力](../../raw/model-api-reference/more-models/intent-detect-capability.md) · [官网](https://help.aliyun.com/zh/model-studio/intent-detect-capability)
- [Qwen-Deep-Research API 参考](../../raw/model-api-reference/more-models/qwen-deep-research-api.md) · [官网](https://help.aliyun.com/zh/model-studio/qwen-deep-research-api)
- [Qwen-OCR API参考](../../raw/model-api-reference/more-models/qwen-vl-ocr-api-reference.md) · [官网](https://help.aliyun.com/zh/model-studio/qwen-vl-ocr-api-reference)
- [GUI-Plus API参考](../../raw/model-api-reference/more-models/gui-plus-interface-interaction-model.md) · [官网](https://help.aliyun.com/zh/model-studio/gui-plus-interface-interaction-model)


