# get started with models model list text generation

百炼平台提供了丰富的文本生成模型列表，涵盖通义千问系列、DeepSeek、Kimi、GLM 等多个主流大语言模型。开发者可根据业务场景（如通用对话、代码生成、长文档处理、角色扮演等）选择合适的模型进行调用。本文档汇总了当前支持的所有文本生成模型及其基础信息，具体参数与限制需参考各模型的独立文档。

## 支持的模型分类

根据原始文档 [文本生成](../../raw/model-user-guide/get-started-with-models/model-studio-model-list/model-list-text-generation.md)，平台支持的模型主要分为以下几类：

### 1. 通义千问 (Qwen) 系列
这是平台的核心自研模型系列，包含多个版本和专用变体：
*   **旗舰/高性能版**：`qwen3.8-max`, `qwen3.7-max`, `qwen-max`
*   **平衡版**：`qwen3.7-plus`, `qwen3.6-plus`, `qwen3.5-plus`, `qwen-plus`
*   **轻量/快速版**：`qwen3.8-flash`, `qwen3.7-flash`, `qwen3.6-flash`, `qwen3.5-flash`, `qwen-flash`
*   **专用场景**：
    *   角色对话：`qwen-plus-character`, `qwen-plus-character-ja`, `qwen-flash-character`
    *   长上下文：`qwen-long`
    *   代码生成：`qwen3-coder-flash`
    *   机器翻译：`qwen-mt-uni`, `qwen-mt-plus`, `qwen-mt-flash`, `qwen-mt-lite`
    *   文档理解：`qwen-doc-turbo`
    *   深度研究：`qwen-deep-research`
*   **开源/特定架构版**：`qwen4-35b-a3b`, `qwen3.8-2.4t-a95b`, `qwen3.8-27b`, `qwen3.6-27b`, `qwen3.6-35b-a3b`, `qwen3.5-122b-a10b`, `qwen3.5-27b`, `qwen3.5-35b-a3b`, `qwen3.5-397b-a17b`

### 2. 第三方集成模型
平台集成了多家领先 AI 厂商的模型，部分通过不同供应商接入（如 SiliconFlow, Vanchin, Zhipu, Moonshot 等）：
*   **DeepSeek 系列**：`deepseek-v4-pro`, `deepseek-v4.1-flash`, `vanchin/deepseek-v3.2-think`, `siliconflow/deepseek-v3.1-terminus`, `deepseek-r1-distill-qwen-1.5b`, `vanchin/deepseek-ocr` 以及多个由 `siliconflow` 或 `vanchin` 托管的版本。
*   **Kimi (Moonshot) 系列**：`kimi-k3.1-pro`, `kimi-k3`, `kimi-k2.7-code`, `kimi/kimi-k2.7-code-highspeed`, `kimi-k2.6`, `kimi-k2.5` 及对应的 `kimi/...` 格式模型。
*   **GLM (智谱) 系列**：`glm-5.4`, `glm-5.3`, `glm-5.2-fast-preview`, `glm-5.2`, `glm-5.1`, `glm-5` 及对应的 `ZHIPU/GLM-...` 格式模型。
*   **MiniMax 系列**：`MiniMax/MiniMax-M4`, `MiniMax/MiniMax-M3.1-Flash`, `MiniMax/MiniMax-M3`, `MiniMax/MiniMax-M2.7`, `MiniMax-M2.5` 等。
*   **其他厂商**：
    *   Xiaomi: `xiaomi/mimo-v2.6-pro-ultraspeed`, `xiaomi/mimo-v2.5-pro`
    *   StepFun: `stepfun/step-3.7-flash`, `stepfun/step-5`, `stepfun/step-5-preview`
    *   Ant Digital: `antdigital/Ling-3.1-flash`, `antdigital/ling-3.2-air`
    *   Xing: `Xing/Xing4.1-Preview`
    *   Unisound: `unisound/unisound-u2`

> **注意**：同一模型名称可能因供应商不同而存在多个条目（例如 `deepseek-v3` 既有直接列出的，也有 `vanchin/deepseek-v3` 和 `siliconflow/deepseek-v3-0324`）。在调用时请务必确认具体的 Model ID，不同供应商可能在价格、限流或细微功能上存在差异。

## 关键参数与限制

原始文档 [文本生成](../../raw/model-user-guide/get-started-with-models/model-studio-model-list/model-list-text-generation.md) 仅提供了模型列表索引，**未提供**具体的上下文长度、最大输出 Token 数、输入输出价格、并发限制等详细技术参数。

| 属性 | 说明 | 来源状态 |
| :--- | :--- | :--- |
| **上下文窗口 (Context Window)** | 各模型支持的最大输入+输出 Token 总数 | 文档未提供 |
| **最大输出长度 (Max Output Tokens)** | 单次请求允许生成的最大 Token 数 | 文档未提供 |
| **输入价格 (Input Price)** | 每千 Token 的计费标准 | 文档未提供 |
| **输出价格 (Output Price)** | 每千 Token 的计费标准 | 文档未提供 |
| **RPM/TPM 限制** | 每分钟请求数/Token 数限制 | 文档未提供 |
| **Function Calling 支持** | 是否支持工具调用 | 文档未提供 |
| **多模态支持** | 是否支持图像/音频输入 | 文档未提供 |

**获取详细参数的方法**：
请点击上述列表中的具体模型链接（如 `qwen3.8-max`），进入其独立的详情页面查看完整的规格表。所有模型的具体技术细节均分散在各自的子文档中。

## 使用方式与操作流程

虽然本页面是模型列表页，但基于百炼平台的通用开发流程，以下是选择并调用文本生成模型的标准步骤：

1.  **前置条件**
    *   已注册阿里云账号并完成实名认证。
    *   已开通百炼服务并创建 API Key。
    *   已安装相应的 SDK（如 Python SDK `dashscope`）或准备 HTTP 请求环境。

2.  **选择模型**
    *   访问 [文本生成](../../raw/model-user-guide/get-started-with-models/model-studio-model-list/model-list-text-generation.md) 页面。
    *   根据业务需求（成本敏感选 Flash 系列，效果优先选 Max 系列，特定任务选 Coder/MT/Long 等专用模型）确定目标模型 ID。
    *   **验证**：记录准确的 `model` 参数值（例如 `"qwen3.8-max"` 或 `"deepseek-v4-pro"`）。

3.  **查阅模型详情**
    *   点击所选模型链接，进入详情页。
    *   **验证**：确认该模型的上下文长度、价格及特殊限制（如是否支持流式输出、是否支持 System Prompt 等）。

4.  **发起调用**
    *   使用 SDK 或 API 发送请求，将 `model` 字段设置为步骤 2 中确定的模型 ID。
    *   示例（Python）：
        ```python
        import dashscope
        from dashscope import Generation

        response = Generation.call(
            model='qwen3.8-max', # 替换为实际选择的模型ID
            prompt='你好，请介绍一下你自己'
        )
        print(response.output.text)
        ```

5.  **结果验证**
    *   检查返回状态码是否为 200。
    *   解析 `output` 字段获取生成内容。
    *   若报错，检查是否超出 TPM/RPM 限制或模型 ID 拼写错误。

## 注意事项

*   **模型命名规范**：部分第三方模型带有前缀（如 `vanchin/`, `siliconflow/`, `ZHIPU/`, `kimi/`），这通常表示不同的接入渠道或供应商。建议优先使用无前缀的官方推荐版本，除非有特定的供应商偏好。
*   **版本迭代**：列表中同时存在多个版本号（如 `qwen3.5`, `qwen3.6`, `qwen3.7`, `qwen3.8`）。通常情况下，数字越大代表越新的版本，性能可能更优，但价格和兼容性也可能不同。生产环境建议先在小流量下测试新版本。
*   **专用模型限制**：像 `qwen-mt-*`（翻译）、`qwen-coder-*`（代码）、`qwen-character-*`（角色）等专用模型，可能在通用对话能力上不如同级别的通用模型（Plus/Max），请勿混用场景。
*   **信息时效性**：模型列表更新频繁，新增或下线模型请以控制台实时显示为准。

## 来源文档

- [文本生成](../../raw/model-user-guide/get-started-with-models/model-studio-model-list/model-list-text-generation.md) · [官网](https://help.aliyun.com/zh/model-studio/model-list-text-generation)
