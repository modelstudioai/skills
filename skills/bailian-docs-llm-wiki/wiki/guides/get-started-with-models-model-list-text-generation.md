# get started with models model list text generation

百炼平台提供了丰富的文本生成模型列表，涵盖通义千问系列、DeepSeek、Kimi、GLM 等多个主流大语言模型。开发者可根据业务场景对性能、成本及特定能力（如长文本、代码生成、多模态）的需求，在 [文本生成](../../raw/model-user-guide/get-started-with-models/model-studio-model-list/model-list-text-generation.md) 中选择合适的模型进行调用。

### 支持的模型分类

根据原始文档 [文本生成](../../raw/model-user-guide/get-started-with-models/model-studio-model-list/model-list-text-generation.md)，平台支持的模型主要分为以下几类：

1.  **通义千问 (Qwen) 系列**：
    *   **旗舰/通用型**：`qwen3.8-max`, `qwen3.7-max`, `qwen-max` 等，适用于复杂推理和高精度任务。
    *   **平衡型**：`qwen3.7-plus`, `qwen-plus` 等，兼顾性能与成本。
    *   **轻量/高速型**：`qwen3.8-flash`, `qwen-flash` 等，适用于低延迟、高并发场景。
    *   **专用型**：包括长文本处理 (`qwen-long`)、角色对话 (`qwen-plus-character`)、代码生成 (`qwen3-coder-flash`) 以及翻译 (`qwen-mt-*`) 和深度研究 (`qwen-deep-research`) 等垂直领域模型。

2.  **第三方开源/商业模型**：
    *   **DeepSeek 系列**：支持原生部署及通过 Vanchin/SiliconFlow 接入的版本，如 `deepseek-v4-pro`, `deepseek-r1-distill-qwen-1.5b` 等。
    *   **Moonshot Kimi 系列**：包括 `kimi-k3.1-pro`, `kimi-k2.7-code` 等，部分模型提供高速版本 (`highspeed`)。
    *   **智谱 GLM 系列**：涵盖 `glm-5.4`, `glm-5.3` 及其 Flash 预览版，同时支持通过 ZHIPU 官方接口调用的版本。
    *   **其他厂商**：包括 MiniMax (`MiniMax-M4`), Xiaomi (`mimo-v2.6-pro-ultraspeed`), StepFun (`step-5`) 等最新发布的模型。

> **注意**：同一模型可能存在多个来源标识（例如 `deepseek-v4-pro` 既有直接列表项，也有 `vanchin/deepseek-v4-pro`）。请根据实际 API 调用时所需的 `model_id` 或供应商前缀进行选择，不同来源可能在计费策略或上下文窗口限制上存在细微差异。

### 关键参数与使用方式

虽然具体参数需参考各子模型文档，但基于 [文本生成](../../raw/model-user-guide/get-started-with-models/model-studio-model-list/model-list-text-generation.md) 的模型命名规范，开发者在选择时应关注以下维度：

*   **后缀含义**：
    *   `-max` / `-pro`：通常代表最高智能水平，适合复杂逻辑推理。
    *   `-plus`：均衡选择，适合大多数通用场景。
    *   `-flash` / `-lite` / `-turbo`：强调响应速度和低成本，适合简单问答或批量处理。
    *   `-character` / `-coder` / `-mt`：明确指向角色扮演、代码辅助或机器翻译等特定任务优化。
*   **版本迭代**：列表中包含大量版本号（如 `3.8`, `3.7`, `5.4`），建议优先选用最新版本以获得更好的基座能力和安全性修复，除非业务强依赖旧版本的特定行为。

### 限制与注意事项

1.  **模型可用性动态变化**：列表中包含 `preview`（如 `glm-5.2-fast-preview`, `step-5-preview`）标记的模型，这些模型可能处于测试阶段，API 稳定性或功能范围可能随时调整，生产环境慎用。
2.  **上下文长度差异**：尽管同属文本生成类别，`qwen-long` 与其他标准模型的上下文窗口大小可能有显著区别，请在集成前确认目标模型的最大输入 Token 数。
3.  **引用路径一致性**：所有模型详情均位于 `model-list-text-generation/` 目录下，若需获取具体模型的定价、限流阈值或详细参数说明，请务必查阅对应的子文档链接，而非仅依赖本列表页信息。

## 来源文档

- [文本生成](../../raw/model-user-guide/get-started-with-models/model-studio-model-list/model-list-text-generation.md) · [官网](https://help.aliyun.com/zh/model-studio/model-list-text-generation)


