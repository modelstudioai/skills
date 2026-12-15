# get started with models model list text generation

百炼平台提供了丰富的文本生成模型列表，涵盖通义千问系列、第三方主流大模型（如 DeepSeek、Kimi、GLM 等）以及特定场景优化模型。开发者可根据业务需求在性能、成本及功能特性之间进行选择，通过统一的 API 接口调用不同模型实现文本生成任务。本文档汇总了当前支持的所有文本生成模型及其分类索引。

## 支持的模型分类

根据 [文本生成](../../raw/model-user-guide/get-started-with-models/model-studio-model-list/model-list-text-generation.md) 文档，平台支持的模型主要分为以下几类：

### 1. 通义千问 (Qwen) 系列
这是平台的核心自研模型系列，包含多个版本和规格，适用于通用对话、代码生成、长文本处理等场景。
*   **旗舰与高性能版**：`qwen3.8-max`, `qwen3.7-max`, `qwen-max`
*   **平衡版**：`qwen3.7-plus`, `qwen3.6-plus`, `qwen3.5-plus`, `qwen-plus`
*   **高速低成本版**：`qwen3.8-flash`, `qwen3.7-flash`, `qwen3.6-flash`, `qwen3.5-flash`, `qwen-flash`
*   **特定能力增强**：
    *   角色扮演：`qwen-plus-character`, `qwen-plus-character-ja`, `qwen-flash-character`
    *   长上下文：`qwen-long`
    *   代码专用：`qwen3-coder-flash`
    *   翻译专用：`qwen-mt-uni`, `qwen-mt-plus`, `qwen-mt-flash`, `qwen-mt-lite`
    *   文档理解：`qwen-doc-turbo`
    *   深度研究：`qwen-deep-research`
*   **开源/小参数版本**：包括 `qwen4-35b-a3b`, `qwen3.8-2.4t-a95b`, `qwen3.8-27b` 等多种参数量级的模型，适合对延迟敏感或私有化部署参考的场景。

### 2. 第三方主流大模型
平台集成了多家头部厂商的模型，提供多样化的选择：
*   **DeepSeek 系列**：包括官方直连版本（如 `deepseek-v4-pro`, `deepseek-v4.1-flash`）以及通过合作伙伴（Vanchin, SiliconFlow）接入的版本（如 `vanchin/deepseek-r1`, `siliconflow/deepseek-v3.2`）。注意部分模型存在多源接入情况。
*   **Moonshot Kimi 系列**：涵盖 `kimi-k3.1-pro`, `kimi-k3`, `kimi-k2.7-code` 等，部分模型同时提供直接访问和通过 Moonshot 官方渠道访问的路径（如 `kimi/kimi-k3`）。
*   **智谱 GLM 系列**：包括 `glm-5.4`, `glm-5.3`, `glm-5.2-fast-preview` 等最新版本，同样存在直接访问和通过 ZHIPU 官方渠道访问的双路径。
*   **MiniMax 系列**：提供 `MiniMax-M4`, `MiniMax-M3.1-Flash`, `MiniMax-M3` 等模型。
*   **其他厂商**：包括小米 (`xiaomi/mimo-v2.6-pro-ultraspeed`)、阶跃星辰 (`stepfun/step-5`)、蚂蚁数科 (`antdigital/Ling-3.1-flash`) 等。

> **注意**：对于同一模型名称（如 `deepseek-v4-pro`），列表中可能同时存在无前缀的直接调用名和带厂商前缀（如 `vanchin/deepseek-v4-pro`）的调用名。这通常代表不同的服务提供方或路由策略，建议在具体使用前查阅对应模型的详细文档以确认计费和服务等级协议（SLA）的差异。

### 3. 垂直领域专用模型
针对特定业务场景优化的模型：
*   **意图识别**：`tongyi-intent-detect-v3`
*   **分析类**：`tongyi-xiaomi-analysis-flash`, `tongyi-xiaomi-analysis-pro`
*   **语音相关**：`unisound/unisound-u2`（虽归类于文本生成列表，但需确认其具体输入输出模态）

## 使用方式与关键参数

所有列出的模型均遵循百炼平台标准的 OpenAI-compatible API 接口规范。开发者在调用时，主要关注以下参数：

1.  **model**: 必须严格匹配上述列表中的模型 ID。例如，调用 Qwen Max 应设置 `"model": "qwen3.8-max"`。
2.  **messages**: 标准的多轮对话消息数组，支持 system, user, assistant 角色。
3.  **temperature/top_p**: 控制生成随机性的参数，不同模型可能有默认推荐值，建议参考各子模型详情页。
4.  **max_tokens**: 限制输出长度，需注意不同模型的最大上下文窗口差异（如 `qwen-long` 支持更长上下文）。

具体的模型能力边界、上下文长度限制及价格信息，请参见 [文本生成](../../raw/model-user-guide/get-started-with-models/model-studio-model-list/model-list-text-generation.md) 中链接的各个子模型文档页面。

## 限制与注意事项

*   **模型可用性动态变化**：模型列表会随平台迭代更新，新增或下线模型请以控制台实时显示为准。旧版本模型（如 `qwen-max` 早期版本）可能会逐步被新版本（如 `qwen3.8-max`）替代，建议新项目优先选用最新稳定版。
*   **第三方模型合规性**：调用 DeepSeek、Kimi、GLM 等第三方模型时，需遵守相应厂商的服务条款及内容安全规范。部分模型可能涉及数据出境或特定的隐私保护要求。
*   **命名空间区分**：带有 `/` 的模型 ID（如 `vanchin/deepseek-r1`）表示该模型由特定合作伙伴托管，其性能指标和稳定性可能与阿里云原生托管的同名模型有所不同。在选型时，若对 SLA 有严格要求，建议对比测试不同来源的同一模型。
*   **字符集支持**：虽然大多数模型支持中英文混合，但特定模型如 `qwen-plus-character-ja` 明确标注了对日语角色的优化，处理多语言复杂场景时应选择针对性更强的模型。

更多详细的模型参数配置示例及最佳实践，请参考 [文本生成](../../raw/model-user-guide/get-started-with-models/model-studio-model-list/model-list-text-generation.md) 下的具体模型指南。

## 来源文档

- [文本生成](../../raw/model-user-guide/get-started-with-models/model-studio-model-list/model-list-text-generation.md) · [官网](https://help.aliyun.com/zh/model-studio/model-list-text-generation)


