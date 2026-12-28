# get started with models model list text generation

百炼平台提供了丰富的文本生成模型列表，涵盖通义千问系列、DeepSeek、Kimi、GLM 等多个主流厂商的模型。开发者可根据业务场景（如通用对话、代码生成、长文档处理、角色扮演等）选择合适的模型进行调用。本文档汇总了当前支持的所有文本生成模型及其基础信息，具体参数与限制需参考各模型的详细文档。

## 支持的模型分类

根据原始文档 [文本生成](../../raw/model-user-guide/get-started-with-models/model-studio-model-list/model-list-text-generation.md)，平台支持的模型主要分为以下几类：

### 1. 通义千问 (Qwen) 系列
这是平台的核心模型系列，包含多个版本和专用变体：
*   **旗舰/高性能版**：`qwen3.8-max`, `qwen3.7-max`, `qwen-max`
*   **平衡版**：`qwen3.7-plus`, `qwen3.6-plus`, `qwen3.5-plus`, `qwen-plus`
*   **高速/轻量版**：`qwen3.8-flash`, `qwen3.7-flash`, `qwen3.6-flash`, `qwen3.5-flash`, `qwen-flash`
*   **专用场景**：
    *   角色/情感交互：`qwen-plus-character`, `qwen-plus-character-ja`, `qwen-flash-character`
    *   长上下文：`qwen-long`
    *   代码生成：`qwen3-coder-flash`
    *   翻译：`qwen-mt-uni`, `qwen-mt-plus`, `qwen-mt-flash`, `qwen-mt-lite`
    *   文档理解：`qwen-doc-turbo`
    *   深度研究：`qwen-deep-research`
*   **开源/特定架构版**：`qwen4-35b-a3b`, `qwen3.8-2.4t-a95b`, `qwen3.8-27b`, `qwen3.6-27b`, `qwen3.6-35b-a3b`, `qwen3.5-122b-a10b`, `qwen3.5-27b`, `qwen3.5-35b-a3b`, `qwen3.5-397b-a17b`

### 2. 第三方主流大模型
平台集成了多家领先 AI 公司的模型，部分模型通过不同供应商（如 SiliconFlow, Vanchin, ZHIPU, Moonshot 等）提供：

| 厂商 | 模型名称示例 | 备注 |
| :--- | :--- | :--- |
| **DeepSeek** | `deepseek-v4-pro`, `deepseek-v4.1-flash`, `deepseek-r1-distill-qwen-1.5b` | 含原生及蒸馏版本 |
| **Moonshot (Kimi)** | `kimi-k3.1-pro`, `kimi-k3`, `kimi-k2.7-code`, `kimi-k2.6`, `kimi-k2.5` | 含代码专用版 `kimi-k2.7-code-highspeed` |
| **Zhipu AI (GLM)** | `glm-5.4`, `glm-5.3`, `glm-5.2-fast-preview`, `glm-5.2`, `glm-5.1`, `glm-5` | 含 Flash/FlashX 高速版 |
| **MiniMax** | `MiniMax-M4`, `MiniMax-M3.1-Flash`, `MiniMax-M3`, `MiniMax-M2.7`, `MiniMax-M2.5` | 含 M2.1 旧版本 |
| **Xiaomi** | `mimo-v2.6-pro-ultraspeed`, `mimo-v2.5-pro` | 小米自研模型 |
| **StepFun** | `step-3.7-flash`, `step-5`, `step-5-preview` | 阶跃星辰模型 |
| **其他** | `unisound-u2`, `Ling-3.1-flash`, `ling-3.2-air`, `Xing4.1-Preview` | 来自 Unisound, AntDigital, Xing 等 |

> **注意**：同一模型可能由不同供应商托管（例如 `deepseek-v3` 既有原生链接也有 `vanchin/deepseek-v3` 和 `siliconflow/deepseek-v3-0324`）。在选型时，请确认具体供应商版本的稳定性、价格及延迟差异。

## 关键参数与限制

原始文档 [文本生成](../../raw/model-user-guide/get-started-with-models/model-studio-model-list/model-list-text-generation.md) 仅列出了模型名称清单，**未提供**具体的上下文长度、最大输出 Token 数、输入/输出价格或并发限制等详细技术参数。

| 属性 | 状态 | 说明 |
| :--- | :--- | :--- |
| **上下文窗口 (Context Window)** | 文档未提供 | 需查阅各模型详情页（如 `qwen-long` 通常支持超长上下文，但具体数值未在列表中给出） |
| **最大输出长度** | 文档未提供 | 不同模型差异较大，建议参考具体模型文档 |
| **计费标准** | 文档未提供 | 价格随模型版本（Max/Plus/Flash）及供应商不同而变化 |
| **功能特性** | 部分可见 | 从命名可推断部分特性：<br>- `-flash`: 低延迟、低成本<br>- `-plus`: 性能与成本平衡<br>- `-max`: 最强性能<br>- `-coder`: 代码优化<br>- `-mt`: 机器翻译优化<br>- `-character`: 角色扮演优化 |

## 使用方式与操作流程

虽然本页面为模型列表索引，但基于百炼平台的通用规范，使用这些模型的标准流程如下：

1.  **前置条件**
    *   注册阿里云账号并开通百炼服务。
    *   获取 API Key。
    *   确定业务需求对应的模型类型（参考上述分类）。

2.  **选择模型**
    *   访问 [文本生成](../../raw/model-user-guide/get-started-with-models/model-studio-model-list/model-list-text-generation.md) 页面。
    *   点击目标模型链接（例如 `qwen3.8-max`），进入该模型的详情文档页。
    *   **重要**：务必在详情页查看该模型的具体参数限制、定价和示例代码，因为列表页不包含这些信息。

3.  **API 调用**
    *   使用 OpenAI 兼容接口或 DashScope SDK。
    *   在请求中指定 `model` 参数为列表中的模型 ID（如 `"qwen3.8-max"` 或 `"deepseek-v4-pro"`）。
    *   构造 messages 数组，发送请求。

4.  **验证结果**
    *   检查 HTTP 响应状态码是否为 200。
    *   解析返回的 JSON 数据，提取 `choices[0].message.content`。
    *   监控 Token 消耗情况，确保符合预期。

## 注意事项

*   **模型迭代**：列表中包含多个版本号（如 qwen3.5, qwen3.6, qwen3.7, qwen3.8），新版本通常在能力上优于旧版本，但价格和延迟可能不同。建议优先测试最新稳定版。
*   **供应商差异**：对于第三方模型（如 DeepSeek, Kimi），存在“官方直连”与“云市场/合作伙伴托管”两种形式。后者可能在网络延迟、SLA 保障上有所不同，生产环境需谨慎评估。
*   **信息缺失**：由于本页面仅为索引，所有关于 **Token 限制、精确价格、RPM/TPM 配额** 的信息必须通过点击具体模型链接获取。请勿假设所有模型具有相同的上下文长度或计费模式。

## 来源文档

- [文本生成](../../raw/model-user-guide/get-started-with-models/model-studio-model-list/model-list-text-generation.md) · [官网](https://help.aliyun.com/zh/model-studio/model-list-text-generation)
