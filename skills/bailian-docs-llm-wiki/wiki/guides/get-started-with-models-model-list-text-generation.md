# get started with models model list text generation

百炼平台提供了丰富的文本生成模型列表，涵盖通义千问系列、第三方开源及商业模型（如 DeepSeek、Kimi、GLM 等），支持从通用对话、代码生成到长文档处理等多种场景。开发者可通过 API 直接调用这些模型，具体参数与限制需参考各模型的详细文档。本文档汇总了当前可用的文本生成模型清单及其分类索引。

## 支持的模型概览

根据 [文本生成](../../raw/model-user-guide/get-started-with-models/model-studio-model-list/model-list-text-generation.md) 提供的列表，模型主要分为以下几类：

### 1. 通义千问 (Qwen) 系列
这是平台的核心模型家族，包含不同性能与成本梯度的版本：
*   **Max/Plus/Flash 层级**：`qwen3.8-max`, `qwen3.7-max`, `qwen-max`, `qwen3.7-plus`, `qwen3.6-plus`, `qwen3.5-plus`, `qwen-plus`, `qwen3.8-flash`, `qwen3.7-flash`, `qwen3.6-flash`, `qwen3.5-flash`, `qwen-flash`。
*   **特定功能模型**：
    *   角色模拟：`qwen-plus-character`, `qwen-plus-character-ja`, `qwen-flash-character`
    *   长上下文：`qwen-long`
    *   代码专用：`qwen3-coder-flash`
    *   翻译专用：`qwen-mt-uni`, `qwen-mt-plus`, `qwen-mt-flash`, `qwen-mt-lite`
    *   文档处理：`qwen-doc-turbo`
    *   深度研究：`qwen-deep-research`
*   **开源/小参数量模型**：`qwen4-35b-a3b`, `qwen3.8-2.4t-a95b`, `qwen3.8-27b`, `qwen3.6-27b`, `qwen3.6-35b-a3b`, `qwen3.5-122b-a10b`, `qwen3.5-27b`, `qwen3.5-35b-a3b`, `qwen3.5-397b-a17b`。

### 2. 第三方模型
平台集成了多家主流大模型厂商的服务，包括：
*   **DeepSeek**: `deepseek-v4-pro`, `deepseek-v4.1-flash`, `vanchin/deepseek-v3.2-think`, `siliconflow/deepseek-v3.1-terminus`, `deepseek-r1-distill-qwen-1.5b`, `vanchin/deepseek-ocr`, `siliconflow/deepseek-r1-0528`, `vanchin/deepseek-r1`, `vanchin/deepseek-v3.1-terminus`, `siliconflow/deepseek-v3.2`, `siliconflow/deepseek-v3-0324`, `vanchin/deepseek-v3`, `vanchin/deepseek-v4-pro`, `vanchin/deepseek-v4.1-flash`。
*   **Moonshot (Kimi)**: `kimi-k3.1-pro`, `kimi-k3`, `kimi-k2.7-code`, `kimi/kimi-k2.7-code-highspeed`, `kimi-k2.6`, `kimi-k2.5`, `kimi/kimi-k2.6`, `kimi/kimi-k2.7-code`, `kimi/kimi-k3`, `kimi/kimi-k3.1-pro`, `kimi/kimi-k3.1-pro-highspeed`。
*   **Zhipu AI (GLM)**: `glm-5.4`, `glm-5.3`, `glm-5.2-fast-preview`, `glm-5.2`, `glm-5.1`, `glm-5`, `ZHIPU/GLM-5.3-Flash`, `ZHIPU/GLM-5.4`, `ZHIPU/GLM-5.3-FlashX`, `ZHIPU/GLM-5.3`, `ZHIPU/GLM-5.1`, `ZHIPU/GLM-5.2`, `ZHIPU/GLM-5`。
*   **MiniMax**: `MiniMax/MiniMax-M4`, `MiniMax/MiniMax-M3.1-Flash`, `MiniMax/MiniMax-M3`, `MiniMax/MiniMax-M2.7`, `MiniMax-M2.5`, `MiniMax/MiniMax-M2.1`, `MiniMax/MiniMax-M2.5`。
*   **其他厂商**:
    *   Xiaomi: `xiaomi/mimo-v2.6-pro-ultraspeed`, `xiaomi/mimo-v2.5-pro`
    *   StepFun: `stepfun/step-3.7-flash`, `stepfun/step-5`, `stepfun/step-5-preview`
    *   Unisound: `unisound/unisound-u2`
    *   Ant Digital: `antdigital/Ling-3.1-flash`, `antdigital/ling-3.2-air`
    *   Xing: `Xing/Xing4.1-Preview`

> **注意**：部分模型存在多个命名变体或来自不同供应商的托管版本（例如 `deepseek-v3` 同时出现在 `vanchin/` 和 `siliconflow/` 前缀下，以及无前缀版本）。在调用时请务必确认具体的模型 ID 字符串，以避免路由错误。此外，`glm-5` 对应的链接路径为 `model-list-text-generation/glm-9.md`，可能存在文档映射不一致的情况，请以实际 API 返回为准。

## 关键参数与限制

原始文档 [文本生成](../../raw/model-user-guide/get-started-with-models/model-studio-model-list/model-list-text-generation.md) 仅提供了模型名称列表，未包含具体的技术参数表。以下是基于通用规范整理的信息状态：

| 属性 | 说明 | 数据来源状态 |
| :--- | :--- | :--- |
| **上下文长度** | 各模型支持的最大 Token 数不同（如 `qwen-long` 专为长上下文设计） | 文档未提供具体数值，需查阅子页面 |
| **最大输出长度** | 单次请求允许生成的最大 Token 数 | 文档未提供 |
| **输入模态** | 主要为纯文本；部分模型如 `vanchin/deepseek-ocr` 可能支持图像输入 | 文档未明确标注，需查阅子页面 |
| **计费模式** | 通常按 Input/Output Token 计费 | 文档未提供价格表 |
| **并发限制** | QPS 或 TPM 限制 | 文档未提供 |

由于缺乏具体参数，开发者在选型时应优先参考各模型详情页中的“规格”章节。例如，若需处理超长文档，应优先选择 `qwen-long` 或 `qwen-doc-turbo`；若需代码生成，则考虑 `qwen3-coder-flash` 或 `kimi-k2.7-code`。

## 使用方式与操作流程

虽然本页面是模型列表，但标准的使用流程如下：

1.  **前置条件**：
    *   注册阿里云账号并开通百炼服务。
    *   获取 API Key。
    *   确定业务场景所需的模型类型（参考上述分类）。

2.  **步骤**：
    *   **选择模型**：从 [文本生成](../../raw/model-user-guide/get-started-with-models/model-studio-model-list/model-list-text-generation.md) 列表中选定目标模型 ID（例如 `qwen-max` 或 `deepseek-v4-pro`）。
    *   **查阅详情**：点击列表中的链接进入子页面，获取该模型的具体参数限制、示例代码和定价信息。
    *   **发起请求**：使用 OpenAI 兼容接口或 DashScope SDK 发起 Chat Completion 请求，将选定的模型 ID 填入 `model` 字段。

3.  **验证**：
    *   检查 HTTP 响应状态码是否为 200。
    *   解析返回 JSON 中的 `choices` 字段，确认内容符合预期。
    *   监控控制台中的用量统计，确保计费正常。

## 注意事项

*   **模型迭代**：列表中包含多个版本号（如 qwen3.5, qwen3.6, qwen3.7, qwen3.8），建议优先使用最新稳定版以获得更好的性能和安全性。
*   **第三方依赖**：调用带前缀的模型（如 `vanchin/...`, `siliconflow/...`）意味着请求将由第三方服务商处理，延迟和可用性可能受其基础设施影响。
*   **文档一致性**：如发现列表中的模型名称与子页面标题不符，或参数描述冲突，请以子页面的详细技术文档为准，并向平台反馈。

## 来源文档

- [文本生成](../../raw/model-user-guide/get-started-with-models/model-studio-model-list/model-list-text-generation.md) · [官网](https://help.aliyun.com/zh/model-studio/model-list-text-generation)
