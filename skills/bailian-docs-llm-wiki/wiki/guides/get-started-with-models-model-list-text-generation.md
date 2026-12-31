# get started with models model list text generation

百炼平台提供了丰富的文本生成模型列表，涵盖通义千问系列、DeepSeek、Kimi、GLM 等多个主流大语言模型。开发者可根据业务场景（如通用对话、代码生成、长文档处理、角色扮演等）选择合适的模型进行调用。本文档汇总了当前支持的所有文本生成模型及其基础信息，具体参数与计费详情需参考各模型的独立文档。

## 支持的模型分类

根据 [文本生成](../../raw/model-user-guide/get-started-with-models/model-studio-model-list/model-list-text-generation.md) 提供的列表，模型主要分为以下几类：

### 1. 通义千问 (Qwen) 系列
包含 Max、Plus、Flash 等不同性能层级的版本，以及针对特定场景优化的变体。

| 模型名称 | 类型/特点 | 备注 |
| :--- | :--- | :--- |
| qwen3.8-max / qwen3.7-max / qwen-max | 旗舰版 | 最强推理能力，适合复杂任务 |
| qwen3.7-plus / qwen3.6-plus / qwen3.5-plus / qwen-plus | 平衡版 | 性能与成本均衡，适合大多数应用 |
| qwen3.8-flash / qwen3.7-flash / qwen3.6-flash / qwen3.5-flash / qwen-flash | 极速版 | 低延迟、低成本，适合高并发简单任务 |
| qwen-long | 长上下文 | 专门优化长文档理解与生成 |
| qwen3-coder-flash | 代码专用 | 针对编程场景优化 |
| qwen-mt-uni / plus / flash / lite | 翻译专用 | 多语言翻译模型 |
| qwen-doc-turbo | 文档处理 | 快速文档解析与摘要 |
| qwen-deep-research | 深度研究 | 具备联网搜索与深度分析能力 |
| qwen-plus-character / character-ja / flash-character | 角色扮演 | 优化拟人化对话体验 |
| qwen4-35b-a3b / qwen3.8-2.4t-a95b / qwen3.8-27b 等 | 开源/特定架构 | 基于不同参数量或 MoE 架构的模型 |

> **注意**：部分模型名称中包含版本号（如 `qwen3.8`），请确保在 API 调用时使用准确的模型 ID。具体可用性及最新版本请以控制台实时显示为准。

### 2. 第三方及合作模型
百炼平台集成了多家厂商的优秀模型，提供多样化的选择。

| 厂商/系列 | 代表模型 | 特点 |
| :--- | :--- | :--- |
| DeepSeek | deepseek-v4-pro, deepseek-v4.1-flash, vanchin/deepseek-r1 等 | 高性能推理与代码能力，部分由 Vanchin/SiliconFlow 托管 |
| Kimi (Moonshot) | kimi-k3.1-pro, kimi-k2.7-code, kimi/kimi-k3 等 | 超长上下文窗口，擅长阅读与分析 |
| GLM (智谱) | glm-5.4, glm-5.3, ZHIPU/GLM-5.3-Flash 等 | 综合能力强，中文语境表现优异 |
| MiniMax | MiniMax-M4, MiniMax-M3.1-Flash 等 | 情感交互与创意写作见长 |
| Xiaomi (MiMo) | xiaomi/mimo-v2.6-pro-ultraspeed 等 | 小米自研模型，侧重速度与性价比 |
| StepFun | stepfun/step-5, step-3.7-flash 等 | 阶跃星辰模型，多模态与逻辑推理 |
| Ant Digital | antdigital/Ling-3.1-flash 等 | 蚂蚁集团相关模型 |
| Unisound | unisound/unisound-u2 | 语音与大模型结合场景 |

## 关键参数与限制

原始文档 [文本生成](../../raw/model-user-guide/get-started-with-models/model-studio-model-list/model-list-text-generation.md) 仅列出了模型名称清单，**未提供**具体的上下文长度、最大输出 Token 数、输入输出价格等详细技术参数。

> **注意**：不同模型的关键参数差异巨大。例如，`qwen-long` 和 `kimi-k3` 通常支持极长的上下文窗口，而 `flash` 系列可能为了速度牺牲部分上下文长度。请务必查阅每个模型对应的子文档以获取准确的技术规格。

| 参数项 | 状态 | 说明 |
| :--- | :--- | :--- |
| 上下文长度 (Context Window) | 文档未提供 | 需查看具体模型详情页 |
| 最大输出 Token (Max Output Tokens) | 文档未提供 | 需查看具体模型详情页 |
| 输入价格 (Input Price) | 文档未提供 | 按 Token 计费，不同模型单价不同 |
| 输出价格 (Output Price) | 文档未提供 | 按 Token 计费，不同模型单价不同 |
| 免费额度 | 文档未提供 | 新用户通常有试用额度，具体见控制台 |

## 使用方式

虽然本页面为模型列表索引，但通用的接入流程如下：

1.  **前置条件**：注册阿里云账号并开通百炼服务，获取 API Key。
2.  **选择模型**：从上述列表中选择一个符合需求的模型 ID（例如 `qwen-plus`）。
3.  **API 调用**：使用 OpenAI 兼容接口或 DashScope SDK 发起请求。
    *   参考 [文本生成](../../raw/model-user-guide/get-started-with-models/model-studio-model-list/model-list-text-generation.md) 中的链接进入具体模型文档，获取详细的请求示例。
4.  **验证结果**：检查返回的 JSON 数据，确认 `content` 字段包含预期文本，并记录 `usage` 中的 Token 消耗量。

```python
# 伪代码示例，具体 SDK 用法请参考各模型文档
from dashscope import Generation

response = Generation.call(
    model='qwen-plus', # 替换为实际选择的模型 ID
    prompt='你好，请介绍一下百炼平台'
)
print(response.output.text)
```

## 注意事项

*   **模型可用性动态变化**：列表中的模型可能会随时间更新、下线或新增。建议定期访问 [文本生成](../../raw/model-user-guide/get-started-with-models/model-studio-model-list/model-list-text-generation.md) 页面获取最新信息。
*   **命名规范**：部分模型带有前缀（如 `vanchin/`, `siliconflow/`, `ZHIPU/`），这表示该模型由第三方服务商通过百炼平台代理提供，其 SLA 和计费策略可能与原生模型略有不同。
*   **版本选择**：对于 Qwen 系列，建议优先使用带明确版本号（如 `qwen3.8-max`）的模型以获得最新特性；若追求稳定性，可使用不带小版本号的别名（如 `qwen-max`），但需注意别名指向的具体版本可能会变更。

## 来源文档

- [文本生成](../../raw/model-user-guide/get-started-with-models/model-studio-model-list/model-list-text-generation.md) · [官网](https://help.aliyun.com/zh/model-studio/model-list-text-generation)
