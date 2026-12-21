# get started with models model list text generation

百炼平台提供了丰富的文本生成模型列表，涵盖通义千问系列、DeepSeek、Kimi、GLM 等多个主流大语言模型。开发者可根据业务场景（如通用对话、代码生成、长文档处理、角色扮演等）选择合适的模型进行调用。本文档汇总了当前支持的所有文本生成模型及其基础信息，具体参数与限制需参考各模型的详细文档。

## 支持的模型分类

根据 [文本生成](../../raw/model-user-guide/get-started-with-models/model-studio-model-list/model-list-text-generation.md) 中的列表，模型主要分为以下几类：

### 1. 通义千问 (Qwen) 系列
这是平台的核心模型系列，包含不同性能与成本梯度的版本：
*   **Max/Plus/Flash 层级**：`qwen3.8-max`, `qwen3.7-max`, `qwen-max`, `qwen3.7-plus`, `qwen3.6-plus`, `qwen3.5-plus`, `qwen-plus`, `qwen3.8-flash`, `qwen3.7-flash`, `qwen3.6-flash`, `qwen3.5-flash`, `qwen-flash`。
*   **特定功能模型**：
    *   角色对话：`qwen-plus-character`, `qwen-plus-character-ja`, `qwen-flash-character`
    *   长上下文：`qwen-long`
    *   代码专用：`qwen3-coder-flash`
    *   翻译专用：`qwen-mt-uni`, `qwen-mt-plus`, `qwen-mt-flash`, `qwen-mt-lite`
    *   文档理解：`qwen-doc-turbo`
    *   深度研究：`qwen-deep-research`
*   **开源/小参数量模型**：`qwen4-35b-a3b`, `qwen3.8-2.4t-a95b`, `qwen3.8-27b`, `qwen3.6-27b`, `qwen3.6-35b-a3b`, `qwen3.5-122b-a10b`, `qwen3.5-27b`, `qwen3.5-35b-a3b`, `qwen3.5-397b-a17b`。

### 2. DeepSeek 系列
包括官方部署及第三方服务商（Vanchin, SiliconFlow）提供的版本：
*   **官方/直接接入**：`deepseek-v4-pro`, `deepseek-v4.1-flash`, `deepseek-r1-distill-qwen-1.5b`
*   **Vanchin 提供**：`vanchin/deepseek-v3.2-think`, `vanchin/deepseek-ocr`, `vanchin/deepseek-r1`, `vanchin/deepseek-v3.1-terminus`, `vanchin/deepseek-v3`, `vanchin/deepseek-v4-pro`, `vanchin/deepseek-v4.1-flash`
*   **SiliconFlow 提供**：`siliconflow/deepseek-v3.1-terminus`, `siliconflow/deepseek-r1-0528`, `siliconflow/deepseek-v3.2`, `siliconflow/deepseek-v3-0324`

### 3. Kimi (Moonshot AI) 系列
*   **直接接入**：`kimi-k3.1-pro`, `kimi-k3`, `kimi-k2.7-code`, `kimi-k2.6`, `kimi-k2.5`
*   **Moonshot 提供**：`kimi/kimi-k2.6`, `kimi/kimi-k2.7-code`, `kimi/kimi-k3`, `kimi/kimi-k3.1-pro`, `kimi/kimi-k3.1-pro-highspeed`
*   **其他变体**：`kimi/kimi-k2.7-code-highspeed`

### 4. GLM (智谱 AI) 系列
*   **直接接入**：`glm-5.4`, `glm-5.3`, `glm-5.2-fast-preview`, `glm-5.2`, `glm-5.1`, `glm-5`
*   **ZHIPU 提供**：`ZHIPU/GLM-5.3-Flash`, `ZHIPU/GLM-5.4`, `ZHIPU/GLM-5.3-FlashX`, `ZHIPU/GLM-5.3`, `ZHIPU/GLM-5.1`, `ZHIPU/GLM-5.2`, `ZHIPU/GLM-5`

### 5. MiniMax 系列
*   **直接接入**：`MiniMax/MiniMax-M4`, `MiniMax/MiniMax-M3.1-Flash`, `MiniMax/MiniMax-M3`, `MiniMax/MiniMax-M2.7`, `MiniMax-M2.5`
*   **MiniMax 提供**：`MiniMax/MiniMax-M2.1`, `MiniMax/MiniMax-M2.5`

### 6. 其他厂商模型
*   **小米 (Xiaomi)**：`xiaomi/mimo-v2.6-pro-ultraspeed`, `xiaomi/mimo-v2.5-pro`, `tongyi-xiaomi-analysis-flash`, `tongyi-xiaomi-analysis-pro`
*   **阶跃星辰 (StepFun)**：`stepfun/step-3.7-flash`, `stepfun/step-5`, `stepfun/step-5-preview`
*   **蚂蚁数字科技 (AntDigital)**：`antdigital/Ling-3.1-flash`, `antdigital/ling-3.2-air`
*   **星环科技 (Xing)**：`Xing/Xing4.1-Preview`
*   **UniSound**：`unisound/unisound-u2`
*   **意图识别**：`tongyi-intent-detect-v3`

> **注意**：部分模型名称存在重复或相似情况（例如 `MiniMax-M2.5` 和 `MiniMax/MiniMax-M2.5`，`kimi-k2.6` 和 `kimi/kimi-k2.6`）。这通常代表不同的服务提供方或部署方式。在调用时，请务必使用 API 中指定的确切 `model` 参数值，并查阅对应子文档以确认其具体的计费标准和能力差异。

## 关键参数与限制

原始文档 [文本生成](../../raw/model-user-guide/get-started-with-models/model-studio-model-list/model-list-text-generation.md) 仅提供了模型名称列表，未包含具体的技术参数。以下表格列出了开发者在使用前必须从各模型详情页获取的关键属性：

| 参数项 | 说明 | 来源状态 |
| :--- | :--- | :--- |
| **Context Window (上下文长度)** | 模型能处理的最大 Token 数（输入+输出） | 文档未提供，需查阅具体模型页 |
| **Max Output Tokens** | 单次请求允许生成的最大 Token 数 | 文档未提供，需查阅具体模型页 |
| **Input Price (输入价格)** | 每千 Token 的输入费用 | 文档未提供，需查阅具体模型页 |
| **Output Price (输出价格)** | 每千 Token 的输出费用 | 文档未提供，需查阅具体模型页 |
| **Supported Features** | 是否支持 Function Calling, JSON Mode, Vision 等 | 文档未提供，需查阅具体模型页 |
| **Rate Limits (限流)** | QPS 或 TPM 限制 | 文档未提供，需查阅具体模型页 |

## 使用方式与操作流程

虽然本页面为模型列表索引，但标准的开发流程如下：

1.  **选择模型**：根据业务需求（如成本敏感选 Flash 系列，效果优先选 Max 系列，代码任务选 Coder/Kimi Code 系列），从上述列表中确定目标模型 ID。
2.  **查阅详情**：点击列表中的链接进入具体模型文档（如 [qwen3.8-max](../../raw/model-user-guide/get-started-with-models/model-studio-model-list/model-list-text-generation/qwen3-8-max.md)），获取该模型的精确参数、API 端点和示例代码。
3.  **配置客户端**：在 SDK 或 HTTP 请求中设置 `model` 字段为选定的模型 ID。
4.  **发送请求**：构造符合 OpenAI 兼容格式或 DashScope 原生格式的 JSON 请求体。
5.  **验证响应**：检查返回结果中的 `usage` 字段以确认 Token 消耗，并验证内容是否符合预期。

> **注意**：由于模型迭代迅速，列表中的某些模型可能处于 Preview 阶段（如 `glm-5.2-fast-preview`, `step-5-preview`, `Xing4.1-Preview`）。预览版模型可能在稳定性、SLA 保障或接口兼容性上有所不同，生产环境使用前请仔细评估风险。

## 注意事项

*   **命名规范**：部分模型带有前缀（如 `vanchin/`, `siliconflow/`, `ZHIPU/`），这表明它们是由第三方合作伙伴通过百炼平台托管的服务。调用时需确保账户已开通相应服务商的权限。
*   **版本更新**：列表中包含多个版本号（如 qwen3.5, qwen3.6, qwen3.7, qwen3.8）。建议优先使用最新稳定版本以获得更好的性能和安全性，除非有特定的兼容性要求。
*   **特殊用途模型**：`qwen-mt-*` 专为翻译优化，`qwen-doc-turbo` 针对文档解析，`tongyi-intent-detect-v3` 用于意图识别。请勿将这些专用模型用于通用聊天场景，以免产生非预期的输出或高昂的成本。

## 来源文档

- [文本生成](../../raw/model-user-guide/get-started-with-models/model-studio-model-list/model-list-text-generation.md) · [官网](https://help.aliyun.com/zh/model-studio/model-list-text-generation)
