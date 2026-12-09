# get started with models model list text generation

百炼平台提供丰富的文本生成模型，涵盖通义千问（Qwen）系列及多家第三方厂商模型。开发者可根据任务复杂度、延迟要求和成本预算选择合适的模型，通过统一的 API 接口进行调用。本页汇总当前可用的文本生成模型列表及其分类，帮助快速定位所需模型。

## 支持的模型概览

完整的模型清单参见 [文本生成](../../raw/model-user-guide/get-started-with-models/model-studio-model-list/model-list-text-generation.md)。以下按系列和用途进行分类说明。

### Qwen 商业模型（按能力分级）

| 级别 | 代表模型 | 适用场景 |
|------|---------|---------|
| **Max** | qwen3.8-max, qwen3.7-max, qwen-max | 复杂推理、高难度任务 |
| **Plus** | qwen3.7-plus, qwen3.6-plus, qwen3.5-plus, qwen-plus | 平衡性能与成本的通用任务 |
| **Flash** | qwen3.8-flash, qwen3.7-flash, qwen3.6-flash, qwen3.5-flash, qwen-flash | 低延迟、高吞吐场景 |

### Qwen 专用模型

- **角色扮演**：qwen-plus-character、qwen-plus-character-ja（日语）、qwen-flash-character
- **长文本处理**：qwen-long
- **代码生成**：qwen3-coder-flash
- **翻译**：qwen-mt-uni、qwen-mt-plus、qwen-mt-flash、qwen-mt-lite
- **文档理解**：qwen-doc-turbo
- **深度研究**：qwen-deep-research
- **意图识别**：tongyi-intent-detect-v3
- **分析类**：tongyi-xiaomi-analysis-flash、tongyi-xiaomi-analysis-pro

### Qwen 开源 / 参数规模标注模型

包括 MoE 架构和 Dense 架构两类，详见 [文本生成](../../raw/model-user-guide/get-started-with-models/model-studio-model-list/model-list-text-generation.md)：

- **MoE**：qwen4-35b-a3b、qwen3.8-2.4t-a95b、qwen3.6-35b-a3b、qwen3.5-122b-a10b、qwen3.5-35b-a3b、qwen3.5-397b-a17b
- **Dense**：qwen3.8-27b、qwen3.6-27b、qwen3.5-27b

### 第三方模型

| 厂商 | 模型示例 |
|------|---------|
| **DeepSeek** | deepseek-v4-pro, deepseek-v4.1-flash, deepseek-r1-distill-qwen-1.5b |
| **Kimi (Moonshot)** | kimi-k3.1-pro, kimi-k3, kimi-k2.7-code, kimi-k2.6, kimi-k2.5 |
| **GLM (智谱)** | glm-5.4, glm-5.3, glm-5.2, glm-5.1, glm-5 |
| **MiniMax** | MiniMax-M4, MiniMax-M3.1-Flash, MiniMax-M3, MiniMax-M2.7, MiniMax-M2.5 |
| **小米 MiMo** | mimo-v2.6-pro-ultraspeed, mimo-v2.5-pro |
| **阶跃星辰** | step-3.7-flash, step-5, step-5-preview |
| **云知声** | unisound-u2 |
| **蚂蚁数科** | Ling-3.1-flash |
| **Xing** | Xing4.1-Preview |

> **注意**：部分第三方模型同时存在平台托管版本和厂商直供版本（带命名空间前缀如 `vanchin/`、`siliconflow/`、`ZHIPU/`、`kimi/`、`MiniMax/`）。两者在计费方式、速率限制和可用功能上可能存在差异，接入前请确认具体版本的参数说明。

## 关键参数

调用文本生成模型时，核心请求参数包括：

- **model**（必填）：模型标识符，如 `qwen-plus`、`deepseek-v4-pro`、`kimi/kimi-k3.1-pro`
- **messages**（必填）：对话消息列表，包含 `role`（system/user/assistant）和 `content`
- **temperature**：采样温度，值越高输出越随机，通常范围 0–2
- **top_p**：核采样概率阈值
- **max_tokens**：最大输出 token 数
- **stream**：是否启用流式输出（布尔值）
- **stop**：停止序列

不同模型支持的参数范围可能不同，具体以各模型详情页为准。

## 使用方式

百炼文本生成模型兼容 OpenAI Chat Completions API 格式，基本调用流程：

1. 获取 API Key（在百炼控制台创建）
2. 设置 base_url 为百炼 endpoint
3. 指定 `model` 为目标模型名称
4. 构造 `messages` 发送请求

```python
from openai import OpenAI

client = OpenAI(
    api_key="your-api-key",
    base_url="https://dashscope.aliyuncs.com/compatible-mode/v1"
)

response = client.chat.completions.create(
    model="qwen-plus",
    messages=[{"role": "user", "content": "你好"}]
)
print(response.choices[0].message.content)
```

带命名空间的第三方模型（如 `kimi/kimi-k3.1-pro`）使用相同的调用方式，仅 `model` 字段不同。

## 限制和注意事项

- **上下文长度**：各模型支持的最大上下文窗口不同，从数千到数十万 token 不等，超出限制会报错或截断。
- **速率限制**：每个模型有独立的 QPM/TPM 配额，高并发场景需提前申请提额。
- **模型版本迭代**：不带版本号的别名（如 `qwen-max`、`qwen-plus`）会指向最新稳定版本，生产环境建议锁定具体版本号以保证行为一致性。
- **第三方模型可用性**：带厂商前缀的模型由对应供应商提供服务，SLA 和故障恢复策略可能与平台自有模型不同。
- **功能差异**：并非所有模型都支持 function calling、vision 等高级功能，需查阅 [文本生成](../../raw/model-user-guide/get-started-with-models/model-studio-model-list/model-list-text-generation.md) 中各模型的详情页面确认。

## 来源文档

- [文本生成](../../raw/model-user-guide/get-started-with-models/model-studio-model-list/model-list-text-generation.md) · [官网](https://help.aliyun.com/zh/model-studio/model-list-text-generation)


