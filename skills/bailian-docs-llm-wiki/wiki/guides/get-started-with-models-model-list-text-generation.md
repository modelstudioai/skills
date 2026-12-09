# get started with models model list text generation

百炼平台提供丰富的文本生成模型，涵盖通义千问（Qwen）系列及多家第三方厂商模型。开发者可根据任务复杂度、延迟要求和成本预算选择合适的模型，通过统一的 API 接口进行调用。本文汇总当前可用的文本生成模型列表及其分类，帮助快速定位所需模型。

## 支持的模型概览

根据 [文本生成](../../raw/model-user-guide/get-started-with-models/model-studio-model-list/model-list-text-generation.md) 文档，平台当前支持以下主要模型系列：

### Qwen 商业模型（按能力分级）

| 级别 | 模型名称 | 适用场景 |
|------|----------|----------|
| Max（旗舰） | qwen3.8-max, qwen3.7-max, qwen-max | 复杂推理、高难度任务 |
| Plus（均衡） | qwen3.7-plus, qwen3.6-plus, qwen3.5-plus, qwen-plus | 通用对话、中等复杂度任务 |
| Flash（轻量） | qwen3.8-flash, qwen3.7-flash, qwen3.6-flash, qwen3.5-flash, qwen-flash | 低延迟、高吞吐场景 |

### Qwen 专用模型

- **角色扮演**：qwen-plus-character、qwen-plus-character-ja（日语）、qwen-flash-character
- **长文本处理**：qwen-long
- **代码生成**：qwen3-coder-flash
- **翻译**：qwen-mt-uni、qwen-mt-plus、qwen-mt-flash、qwen-mt-lite
- **文档理解**：qwen-doc-turbo
- **深度研究**：qwen-deep-research
- **意图识别**：tongyi-intent-detect-v3
- **分析类**：tongyi-xiaomi-analysis-flash、tongyi-xiaomi-analysis-pro

### Qwen 开源模型

包括多种参数规模的稠密和 MoE 架构模型：

- qwen4-35b-a3b、qwen3.8-2.4t-a95b、qwen3.8-27b
- qwen3.6-27b、qwen3.6-35b-a3b
- qwen3.5-122b-a10b、qwen3.5-27b、qwen3.5-35b-a3b、qwen3.5-397b-a17b

> **注意**：模型名称中的 `a` 后缀（如 `35b-a3b`）表示 MoE 架构，前者为总参数量，后者为激活参数量。选择时需关注实际推理资源消耗而非总参数量。

### 第三方模型

| 厂商 | 代表模型 |
|------|----------|
| DeepSeek | deepseek-v4-pro, deepseek-v4.1-flash, deepseek-r1-distill-qwen-1.5b |
| Kimi (Moonshot) | kimi-k3.1-pro, kimi-k3, kimi-k2.7-code, kimi-k2.6, kimi-k2.5 |
| GLM (智谱) | glm-5.4, glm-5.3, glm-5.2, glm-5.1, glm-5 |
| MiniMax | MiniMax-M4, MiniMax-M3.1-Flash, MiniMax-M3, MiniMax-M2.7, MiniMax-M2.5 |
| Xiaomi MiMo | mimo-v2.6-pro-ultraspeed, mimo-v2.5-pro |
| StepFun | step-3.7-flash, step-5, step-5-preview |

此外还有通过不同推理服务商提供的模型变体（带命名空间前缀），如 `vanchin/deepseek-v3.2-think`、`siliconflow/deepseek-v3.1-terminus`、`ZHIPU/GLM-5.3-Flash`、`kimi/kimi-k2.7-code-highspeed` 等。

## 使用方式

所有文本生成模型通过百炼统一 API 调用，基本流程：

1. 获取 API Key
2. 指定 `model` 参数为目标模型名称（如 `qwen-plus`、`deepseek-v4-pro`）
3. 构造 messages 请求体，发送 HTTP 请求或使用 SDK

```python
from openai import OpenAI

client = OpenAI(
    api_key="your-api-key",
    base_url="https://dashscope.aliyuncs.com/compatible-mode/v1"
)

response = client.chat.completions.create(
    model="qwen-plus",  # 替换为目标模型名称
    messages=[{"role": "user", "content": "你好"}]
)
```

带命名空间前缀的第三方模型（如 `siliconflow/deepseek-v3.2`）在调用时需使用完整名称作为 `model` 参数值。

## 关键参数与选型建议

根据 [文本生成](../../raw/model-user-guide/get-started-with-models/model-studio-model-list/model-list-text-generation.md) 模型列表，选型时关注以下维度：

- **任务复杂度**：Max > Plus > Flash；复杂推理优先选 Max 或 DeepSeek-R1 系列
- **响应速度**：Flash 系列和带 `highspeed`/`ultraspeed` 后缀的模型针对低延迟优化
- **上下文长度**：长文档场景选用 qwen-long 或 qwen-doc-turbo
- **特定领域**：翻译用 qwen-mt 系列，代码用 qwen3-coder-flash 或 kimi-k2.7-code，角色扮演用 character 系列
- **成本控制**：开源小参数模型（如 qwen3.5-27b）和 Flash 级别模型成本较低

## 限制和注意事项

> **注意**：同一模型可能存在多个推理服务商版本（如 `deepseek-v4-pro` 与 `vanchin/deepseek-v4-pro`），其计费、限流和可用性可能不同，请根据实际需求选择。

- 各模型的具体上下文窗口、最大输出 token 数、支持的功能（如 tool call、streaming）需查阅对应模型的详情页
- 部分模型带有 `preview` 后缀，表示预览版本，接口和行为可能变更
- 模型列表持续更新，建议定期查阅 [文本生成](../../raw/model-user-guide/get-started-with-models/model-studio-model-list/model-list-text-generation.md) 获取最新可用模型信息

## 来源文档

- [文本生成](../../raw/model-user-guide/get-started-with-models/model-studio-model-list/model-list-text-generation.md) · [官网](https://help.aliyun.com/zh/model-studio/model-list-text-generation)


