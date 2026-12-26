# get started with models model list text generation

百炼平台提供了丰富的文本生成模型列表，涵盖通义千问系列、DeepSeek、Kimi、GLM 等多个主流厂商的模型。开发者可根据业务场景（如通用对话、代码生成、长文档处理、角色扮演等）选择合适的模型进行调用。本文档汇总了当前支持的所有文本生成模型及其基础信息，具体参数与限制需参考各模型的独立详情页。

## 支持的模型分类

根据 [文本生成](../../raw/model-user-guide/get-started-with-models/model-studio-model-list/model-list-text-generation.md) 中的列表，模型主要分为以下几类：

### 1. 通义千问 (Qwen) 系列
包含 Max、Plus、Flash 等不同性能层级的版本，以及针对特定场景优化的变体。

| 模型名称 | 类型/特点 | 备注 |
| :--- | :--- | :--- |
| qwen3.8-max / qwen3.7-max / qwen-max | 旗舰版 | 最高智能水平，适合复杂任务 |
| qwen3.7-plus / qwen3.6-plus / qwen3.5-plus / qwen-plus | 增强版 | 平衡性能与成本 |
| qwen3.8-flash / qwen3.7-flash / qwen3.6-flash / qwen3.5-flash / qwen-flash | 极速版 | 低延迟，高并发场景 |
| qwen-long | 长上下文 | 支持超长文本输入 |
| qwen3-coder-flash | 代码专用 | 优化代码生成能力 |
| qwen-mt-uni / plus / flash / lite | 翻译专用 | 多语言互译 |
| qwen-doc-turbo | 文档理解 | 针对文档解析优化 |
| qwen-deep-research | 深度研究 | 具备联网搜索与推理能力 |
| qwen-plus-character / ja / flash-character | 角色扮演 | 优化人设一致性 |
| qwen4-35b-a3b / qwen3.8-2.4t-a95b / qwen3.8-27b 等 | 开源/特定架构 | MoE 或特定参数量模型 |

> **注意**：部分模型名称中包含版本号（如 `qwen3.8`），请确保使用最新的 API 接口定义，旧版本模型可能逐步下线。

### 2. 第三方主流大模型
百炼平台集成了多家头部 AI 公司的模型，方便开发者统一接入。

| 厂商 | 代表模型 | 特点 |
| :--- | :--- | :--- |
| DeepSeek | deepseek-v4-pro, deepseek-v4.1-flash, vanchin/deepseek-r1 等 | 高性能推理与代码能力，部分由 Vanchin/SiliconFlow 托管 |
| Kimi (Moonshot) | kimi-k3.1-pro, kimi-k2.7-code, kimi/kimi-k3 等 | 长上下文优势明显，代码能力强 |
| GLM (智谱) | glm-5.4, glm-5.3, ZHIPU/GLM-5.3-Flash 等 | 综合能力强，中文语境表现优异 |
| MiniMax | MiniMax-M4, MiniMax-M3.1-Flash 等 | 情感交互与长文本处理 |
| Xiaomi | xiaomi/mimo-v2.6-pro-ultraspeed 等 | 小米自研模型 |
| StepFun | stepfun/step-5, step-3.7-flash 等 | 阶跃星辰模型 |
| Ant Digital | antdigital/Ling-3.1-flash 等 | 蚂蚁集团 Ling 系列 |
| Xing | Xing/Xing4.1-Preview | 星环科技模型 |
| Unisound | unisound/unisound-u2 | 云知声模型 |

### 3. 垂直领域模型
| 模型名称 | 用途 |
| :--- | :--- |
| tongyi-intent-detect-v3 | 意图识别 |
| tongyi-xiaomi-analysis-flash/pro | 小爱同学相关分析模型 |

## 关键参数与限制

原始文档 [文本生成](../../raw/model-user-guide/get-started-with-models/model-studio-model-list/model-list-text-generation.md) 仅提供了模型列表链接，**未直接提供**具体的上下文长度、最大输出 Token 数、价格及 QPS 限制等详细参数。

| 属性 | 状态 | 说明 |
| :--- | :--- | :--- |
| 上下文窗口 (Context Window) | 文档未提供 | 需点击各模型链接查看具体详情页 |
| 最大输出长度 (Max Output Tokens) | 文档未提供 | 不同模型差异较大，建议查阅对应子页面 |
| 计费标准 (Price) | 文档未提供 | 通常按 Input/Output Token 计费，具体单价见控制台 |
| 速率限制 (Rate Limit) | 文档未提供 | 默认限额因账号等级和模型而异 |
| 功能支持 (Function Calling) | 文档未提供 | 多数现代模型支持，但需确认具体版本兼容性 |

> **注意**：由于本页面为索引页，所有具体技术参数必须通过访问列表中对应的 Markdown 文件（如 `model-list-text-generation/qwen3-8-max.md`）获取。请勿假设所有模型具有相同的上下文长度或价格。

## 使用方式

虽然原文档未提供代码示例，但基于百炼平台的标准操作流程，使用这些模型的一般步骤如下：

1.  **前置条件**：
    *   注册阿里云账号并开通百炼服务。
    *   获取 API Key。
    *   安装 SDK 或使用 HTTP 请求工具。

2.  **选择模型**：
    *   参考 [文本生成](../../raw/model-user-guide/get-started-with-models/model-studio-model-list/model-list-text-generation.md) 中的列表，根据需求选择模型 ID（例如 `qwen-max` 或 `deepseek-v4-pro`）。
    *   对于第三方模型，注意区分直连版本与托管版本（如 `vanchin/deepseek-r1` vs `siliconflow/deepseek-r1-0528`），后者可能涉及不同的服务商协议。

3.  **发起请求**：
    *   构造请求体，指定 `model` 字段为选定的模型 ID。
    *   设置 `messages` 数组，包含 system/user/assistant 角色内容。
    *   配置必要参数（如 `temperature`, `top_p`, `max_tokens`），具体可用参数需参照该模型的详细文档。

4.  **验证结果**：
    *   检查响应状态码是否为 200。
    *   解析返回的 `choices` 字段获取生成文本。
    *   记录 `usage` 字段以监控 Token 消耗。

## 注意事项

*   **模型命名规范**：部分模型带有前缀（如 `vanchin/`, `kimi/`, `MiniMax/`），这表示该模型由第三方供应商在百炼平台上托管。调用时务必使用完整的带前缀名称，否则可能导致找不到模型错误。
*   **版本迭代**：列表中同时存在多个版本的同一系列模型（如 `qwen3.5-plus` 和 `qwen3.6-plus`）。建议优先使用最新版本以获得更好的性能和安全性，除非有特定的兼容性要求。
*   **特殊字符处理**：在 JSON 请求中传递模型名称时，确保斜杠 `/` 等特殊字符正确转义或直接作为字符串值传递，无需额外 URL 编码（取决于 SDK 实现）。
*   **信息时效性**：模型列表更新频繁，新增或下线模型不会实时反映在所有缓存页面中。请以控制台实际可调用列表为准。

## 来源文档

- [文本生成](../../raw/model-user-guide/get-started-with-models/model-studio-model-list/model-list-text-generation.md) · [官网](https://help.aliyun.com/zh/model-studio/model-list-text-generation)
