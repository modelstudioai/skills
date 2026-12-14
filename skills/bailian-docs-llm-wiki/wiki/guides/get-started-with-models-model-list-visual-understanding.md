# get started with models model list visual understanding

百炼平台提供多款视觉理解模型，涵盖通用[多模态交互](../concepts/multimodal-interaction.md)、专业 OCR 识别及 GUI 自动化操作等场景。开发者可根据任务需求选择 `qwen3-vl-plus` 进行复杂视频与图像推理，或使用 `qwen-vl-ocr`、`qwen3.5-ocr` 处理文档解析，以及通过 `gui-plus` 实现图形界面智能体交互。各模型在输入模态支持、上下文长度及地域部署能力上存在显著差异，需结合具体业务限制进行选择。

## 支持的模型与核心功能

根据 [视觉理解](../../raw/model-user-guide/get-started-with-models/model-studio-model-list/model-list-visual-understanding.md) 列表，当前主要包含以下四类模型：

1.  **qwen3-vl-plus**：Qwen3 系列旗舰视觉模型，支持 Text、Image 和 Video 输入。具备思考模式与非思考模式融合能力，擅长视觉 Coding、空间感知及超长视频理解，适用于需要深度多模态推理的场景。
2.  **qwen-vl-ocr**：基于 Qwen-VL 训练的专用 OCR 模型，聚合图文识别、解析与处理能力。其快照版本 `qwen-vl-ocr-2025-11-20` 在文档解析和文字定位上进行了全面升级，大幅降低幻觉并优化端到端时延。
3.  **qwen3.5-ocr**：Qwen3.5 系列最新 OCR 模型，重点强化真实场景下的业务卡证（如身份证、驾驶证）抽取效果，在关键信息提取方面表现优异。
4.  **gui-plus**：针对手机端与电脑端图形界面理解的专用模型，支持跨应用复杂任务规划与精细化动作执行，性能优于开源同类模型。其快照版本 `gui-plus-2026-02-26` 进一步支持了工具调用（Function Calling）。

## 关键参数对比

不同模型在上下文窗口、输入模态及高级特性支持上差异较大，以下是核心参数概览：

| 模型名称 | 输入模态 | 最大上下文长度 | Function Calling | 结构化输出 | 批量推理 (北京) |
| :--- | :--- | :--- | :--- | :--- | :--- |
| **qwen3-vl-plus** | Text, Image, Video | 262,144 | 支持 | 支持 | 支持 |
| **qwen-vl-ocr** | Text, Image | 38,192 | 不支持 | 不支持 | 支持 |
| **qwen3.5-ocr** | Image | 65,536 | 不支持 | 不支持 | 不支持 |
| **gui-plus** | Text, Image | 256,000 | 不支持* | 不支持 | 不支持 |

*\*注：`gui-plus` 基础版不支持 Function Calling，但快照版 `gui-plus-2026-02-26` 支持。*

> **注意**：关于 `qwen-vl-ocr` 的输入模态，主模型描述为支持 Text 和 Image，但在部分海外区域（如新加坡、德国、美国）的快照版本 `qwen-vl-ocr-2025-11-20` 中，仅明确列出支持 Image 输入。若需在海外区域使用纯文本指令配合图片，请优先验证 API 兼容性或选择 `qwen3-vl-plus`。

## 使用方式与地域限制

### 1. 模型选型建议
*   **通用视觉问答/视频分析**：首选 [qwen3-vl-plus](../../raw/model-user-guide/get-started-with-models/model-studio-model-list/model-list-visual-understanding/qwen3-vl-plus.md)。该模型在北京、新加坡、法兰克福、弗吉尼亚及中国香港均有部署，且支持 Cache 缓存以优化长上下文成本。
*   **高精度文档/卡证识别**：推荐 [qwen3.5-ocr](../../raw/model-user-guide/get-started-with-models/model-studio-model-list/model-list-visual-understanding/qwen3-5-ocr.md) 或 [qwen-vl-ocr](../../raw/model-user-guide/get-started-with-models/model-studio-model-list/model-list-visual-understanding/qwenvl-ocr.md)。`qwen3.5-ocr` 目前仅在华北2（北京）提供服务，适合对国内证件识别有强需求的场景；`qwen-vl-ocr` 全球多区域可用，但需注意各地限流差异。
*   **GUI 自动化/Agent 开发**：使用 [gui-plus](../../raw/model-user-guide/get-started-with-models/model-studio-model-list/model-list-visual-understanding/gui-plus.md)。若需模型自主调用工具完成任务，请务必指定快照版本 `gui-plus-2026-02-26`。

### 2. 限流与配额
各模型的 RPM（每分钟请求数）和 TPM（每分钟 Tokens）限制因区域而异，开发者需根据业务峰值提前申请提额或做好重试机制：
*   **qwen3-vl-plus**：北京区 RPM 3000 / TPM 500万；弗吉尼亚区 RPM 6000 / TPM 1000万。
*   **qwen-vl-ocr**：北京区 RPM 60,000 / TPM 3000万（极高并发支持）；弗吉尼亚区 RPM 仅 60 / TPM 10万。
*   **gui-plus**：整体限流较低，北京区基础版 RPM 80 / TPM 54万；快照版 RPM 100 / TPM 54万。

### 3. 计费说明
所有模型均按 Token 计费，价格随输入长度阶梯变化（特别是 `qwen3-vl-plus`）。
*   **qwen3-vl-plus**：采用分段计价，输入 <=32k 时北京区输入价 1元/百万tokens，输出 10元/百万tokens；随着输入长度增加至 128k 以上，单价显著上升。
*   **OCR 模型**：`qwen-vl-ocr` 北京区输入 0.3元/百万tokens，输出 0.5元/百万tokens；`qwen3.5-ocr` 北京区输入 0.5元/百万tokens，输出 2元/百万tokens。
*   **Batch 优惠**：`qwen-vl-ocr` 和 `qwen3-vl-plus` 支持 Batch File 模式，通常可享受约 50% 的价格折扣，适合离线大规模数据处理。

## 限制与注意事项

1.  **地域可用性差异**：并非所有模型在所有区域都支持全部功能。例如，`qwen3-vl-plus` 在新加坡、德国和美国区域不支持 Function Calling 和批量推理，而北京区域则全量支持。部署前请确认目标区域的 [模型能力](../../raw/model-user-guide/get-started-with-models/model-studio-model-list/model-list-visual-understanding/qwen3-vl-plus.md) 表格。
2.  **快照版本稳定性**：对于生产环境，建议使用带日期的快照版本（如 `qwen-vl-ocr-2025-11-20` 或 `gui-plus-2026-02-26`），以避免主模型更新带来的行为变更风险。
3.  **视频输入限制**：仅 `qwen3-vl-plus` 原生支持 Video 输入模态。其他 OCR 和 GUI 模型主要面向静态图像或屏幕截图，处理视频需自行抽帧后传入。
4.  **缓存策略**：`qwen3-vl-plus` 支持显式缓存创建与命中，对于重复使用的长 Prompt 或固定背景图，启用缓存可大幅降低输入 Token 费用并提升响应速度。

## 来源文档

- [视觉理解](../../raw/model-user-guide/get-started-with-models/model-studio-model-list/model-list-visual-understanding.md) · [官网](https://help.aliyun.com/zh/model-studio/model-list-visual-understanding)
- [qwen-vl-ocr](../../raw/model-user-guide/get-started-with-models/model-studio-model-list/model-list-visual-understanding/qwenvl-ocr.md) · [官网](https://help.aliyun.com/zh/model-studio/qwenvl-ocr)
- [qwen3-vl-plus](../../raw/model-user-guide/get-started-with-models/model-studio-model-list/model-list-visual-understanding/qwen3-vl-plus.md) · [官网](https://help.aliyun.com/zh/model-studio/qwen3-vl-plus)
- [qwen3.5-ocr](../../raw/model-user-guide/get-started-with-models/model-studio-model-list/model-list-visual-understanding/qwen3-5-ocr.md) · [官网](https://help.aliyun.com/zh/model-studio/qwen3-5-ocr)
- [gui-plus](../../raw/model-user-guide/get-started-with-models/model-studio-model-list/model-list-visual-understanding/gui-plus.md) · [官网](https://help.aliyun.com/zh/model-studio/gui-plus)


