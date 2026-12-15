# get started with models model list visual understanding

百炼平台视觉理解模型系列涵盖通用多模态交互、专用 OCR 识别及 GUI 智能体三大方向。开发者可根据任务复杂度选择支持视频与长上下文理解的 `qwen3-vl-plus`，或针对文档解析优化的 `qwen-vl-ocr` / `qwen3.5-ocr`，以及面向界面自动化操作的 `gui-plus`。各模型在输入模态、上下文长度及地域部署能力上存在显著差异，需结合业务场景进行选型。

## 支持的模型与核心功能

视觉理解模型列表主要包含以下四类模型，各自侧重不同的应用场景：

1.  **qwen3-vl-plus**：Qwen3 系列旗舰视觉模型，支持 Text/Image/Video 输入。具备思考模式与非思考模式融合能力，在视觉 Coding、空间感知及超长视频理解方面表现优异，适用于复杂的多模态推理任务 [qwen3-vl-plus](../../raw/model-user-guide/get-started-with-models/model-studio-model-list/model-list-visual-understanding/qwen3-vl-plus.md)。
2.  **qwen-vl-ocr**：基于 Qwen-VL 训练的专用 OCR 模型，聚焦图文识别、解析与处理。当前版本等同于快照 `qwen-vl-ocr-2025-11-20`，仅支持 Text/Image 输入，不支持 Function Calling 和结构化输出 [qwen-vl-ocr](../../raw/model-user-guide/get-started-with-models/model-studio-model-list/model-list-visual-understanding/qwenvl-ocr.md)。
3.  **qwen3.5-ocr**：Qwen3.5 系列最新 OCR 模型，在真实场景业务卡证（如身份证、驾驶证）抽取及文本定位上效果显著提升。目前仅在华北2（北京）区域提供完整能力支持 [qwen3.5-ocr](../../raw/model-user-guide/get-started-with-models/model-studio-model-list/model-list-visual-understanding/qwen3-5-ocr.md)。
4.  **gui-plus**：图形界面交互基础模型，专为手机端与电脑端 UI 理解设计。支持跨平台界面理解、多步任务规划及精细化动作执行，适合构建视觉智能体 [gui-plus](../../raw/model-user-guide/get-started-with-models/model-studio-model-list/model-list-visual-understanding/gui-plus.md)。

> **注意**：不同模型对“结构化输出”和“Function Calling”的支持情况差异较大。例如 `qwen3-vl-plus` 在北京区域支持这两项功能，而 `qwen-vl-ocr` 和 `gui-plus`（非快照版）均不支持。若业务依赖工具调用或 JSON 格式返回，请优先确认所选模型在目标部署区域的能力矩阵。

## 关键参数与上下文限制

各模型的上下文窗口大小直接影响可处理的图像分辨率、视频时长及 Prompt 长度。以下是主要模型的参数对比：

| 模型名称 | 最大输入长度 (Tokens) | 最大输出长度 (Tokens) | 上下文总长度 (Tokens) | 特殊说明 |
| :--- | :--- | :--- | :--- | :--- |
| **qwen3-vl-plus** | 260,096 | 32,768 | 262,144 | 思考模式下最大思维链长度为 81,920 |
| **qwen-vl-ocr** | 30,000 | 8,192 | 38,192 | 快照版本 `qwen-vl-ocr-2025-11-20` 参数一致 |
| **qwen3.5-ocr** | 49,152 | 16,384 | 65,536 | 相比 qwen-vl-ocr 上下文容量提升约 70% |
| **gui-plus** | 254,976 | 32,768 | 256,000 | 快照版 `gui-plus-2026-02-26` 支持思考模式 |

*   **视频理解**：仅 `qwen3-vl-plus` 明确支持 Video 输入模态，其他 OCR 及 GUI 模型主要面向静态图像或截图分析。
*   **思考模式**：`qwen3-vl-plus` 和 `gui-plus-2026-02-26` 支持思考模式，此时输入长度限制会有所调整（如 `qwen3-vl-plus` 思考模式下最大输入为 258,048）。

## 使用方式与部署区域

所有模型均由阿里云百炼提供推理服务，但不同模型在全球节点的部署能力和功能支持存在差异。

### 1. 地域部署差异
*   **qwen3-vl-plus**：覆盖最广，包括华北2（北京）、新加坡、德国（法兰克福）、美国（弗吉尼亚）及中国香港。其中仅北京区域支持批量推理（Batch Inference），海外区域大多不支持 Function Calling。
*   **qwen-vl-ocr**：支持北京、新加坡、德国、美国。北京区域支持批量推理，海外区域不支持。
*   **qwen3.5-ocr**：目前文档仅列出华北2（北京）的详细能力，建议在其他区域使用前咨询官方支持。
*   **gui-plus**：主要支持华北2（北京）。其快照版本 `gui-plus-2026-02-26` 增加了 Function Calling 支持，但仅限北京区域。

### 2. API 调用注意事项
*   **输入格式**：OCR 类模型（`qwen-vl-ocr`, `qwen3.5-ocr`）通常要求直接传入图片 URL 或 Base64 编码，配合简单的 Prompt 即可提取文字。
*   **GUI 交互**：使用 `gui-plus` 时，建议采用多轮对话形式，先让模型识别界面元素坐标，再执行点击/滑动等操作指令。
*   **缓存机制**：`qwen3-vl-plus` 支持 Cache 缓存，对于重复使用的长 Prompt 或系统指令，启用缓存可显著降低延迟和成本。其他模型暂不支持显式缓存。

## 限流与计费策略

### 限流配置 (RPM/TPM)
高并发场景下需注意各区域的速率限制，尤其是海外节点：

*   **qwen3-vl-plus**：北京区域 RPM 3000 / TPM 500万；美国区域 RPM 6000 / TPM 1000万。
*   **qwen-vl-ocr**：北京和新加坡区域拥有极高的配额（RPM 60,000 / TPM 3000万），适合大规模离线批处理；但美国区域限流较严（RPM 60）。
*   **gui-plus**：整体限流较低，北京区域 RPM 80 / TPM 54万，不适合高频实时请求，建议用于异步任务或低频交互场景。

### 计费参考
价格按每百万 Tokens 计算，且随输入长度阶梯变化。以华北2（北京）为例：

*   **qwen3-vl-plus**：输入 ≤32k 时，输入 1元/百万tokens，输出 10元/百万tokens。超过 128k 后价格翻倍。
*   **qwen-vl-ocr**：固定低价，输入 0.3元/百万tokens，输出 0.5元/百万tokens。
*   **qwen3.5-ocr**：输入 0.5元/百万tokens，输出 2元/百万tokens。
*   **gui-plus**：输入 1.5元/百万tokens，输出 4.5元/百万tokens。

> **注意**：以上价格为原价，不包含限时优惠。Batch File 模式通常享有 50% 折扣（如 `qwen3-vl-plus` Batch 输入 0.5元/百万tokens），建议在非实时任务中优先使用批量接口以降低成本。

## 来源文档

- [qwen3-vl-plus](../../raw/model-user-guide/get-started-with-models/model-studio-model-list/model-list-visual-understanding/qwen3-vl-plus.md) · [官网](https://help.aliyun.com/zh/model-studio/qwen3-vl-plus)
- [视觉理解](../../raw/model-user-guide/get-started-with-models/model-studio-model-list/model-list-visual-understanding.md) · [官网](https://help.aliyun.com/zh/model-studio/model-list-visual-understanding)
- [qwen-vl-ocr](../../raw/model-user-guide/get-started-with-models/model-studio-model-list/model-list-visual-understanding/qwenvl-ocr.md) · [官网](https://help.aliyun.com/zh/model-studio/qwenvl-ocr)
- [qwen3.5-ocr](../../raw/model-user-guide/get-started-with-models/model-studio-model-list/model-list-visual-understanding/qwen3-5-ocr.md) · [官网](https://help.aliyun.com/zh/model-studio/qwen3-5-ocr)
- [gui-plus](../../raw/model-user-guide/get-started-with-models/model-studio-model-list/model-list-visual-understanding/gui-plus.md) · [官网](https://help.aliyun.com/zh/model-studio/gui-plus)


