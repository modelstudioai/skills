# get started with models model list text generation

百炼平台提供丰富的文本生成模型，涵盖通义千问（Qwen）系列及多家第三方厂商模型。开发者可根据任务需求、性能要求和成本预算选择合适的模型，通过统一的 API 接口进行调用。本文汇总平台当前支持的所有文本生成模型及其分类，帮助开发者快速定位所需模型。

## 支持的模型总览

完整的模型列表及详细参数说明请参考 [文本生成](../../raw/model-user-guide/get-started-with-models/model-studio-model-list/model-list-text-generation.md)。

### Qwen 商业模型（按能力分级）

| 级别 | 模型名称 | 适用场景 |
|------|---------|---------|
| Max（旗舰） | `qwen3.8-max`、`qwen3.7-max`、`qwen-max` | 复杂推理、高质量创作 |
| Plus（均衡） | `qwen3.7-plus`、`qwen3.6-plus`、`qwen3.5-plus`、`qwen-plus` | 通用对话、内容生成 |
| Flash（高速） | `qwen3.8-flash`、`qwen3.7-flash`、`qwen3.6-flash`、`qwen3.5-flash`、`qwen-flash` | 低延迟、高吞吐场景 |

### Qwen 专项模型

| 模型名称 | 用途 |
|---------|------|
| `qwen-long` | 长文本处理 |
| `qwen3-coder-flash` | 代码生成 |
| `qwen-mt-uni` / `qwen-mt-plus` / `qwen-mt-flash` / `qwen-mt-lite` | 机器翻译 |
| `qwen-doc-turbo` | 文档理解与处理 |
| `qwen-deep-research` | 深度研究 |
| `qwen-plus-character` / `qwen-plus-character-ja` / `qwen-flash-character` | 角色扮演 |
| `tongyi-intent-detect-v3` | 意图识别 |
| `tongyi-xiaomi-analysis-flash` / `tongyi-xiaomi-analysis-pro` | 分析任务 |

### Qwen 开源模型

平台同时托管了多个规格的 Qwen 开源模型，包括 MoE 和 Dense 架构：

- **MoE 架构**：`qwen4-35b-a3b`、`qwen3.8-2.4t-a95b`、`qwen3.6-35b-a3b`、`qwen3.5-122b-a10b`、`qwen3.5-35b-a3b`、`qwen3.5-397b-a17b`
- **Dense 架构**：`qwen3.8-27b`、`qwen3.6-27b`、`qwen3.5-27b`

> **注意**：模型名称中的数字含义——如 `35b-a3b` 表示总参数 35B、激活参数 3B（MoE），`27b` 表示全量 27B 参数（Dense）。选择时需关注实际推理资源消耗而非仅看总参数量。

### 第三方模型

#### DeepSeek 系列

| 模型 | 说明 |
|------|------|
| `deepseek-v4-pro` | DeepSeek V4 旗舰 |
| `deepseek-v4.1-flash` | DeepSeek V4.1 高速版 |
| `deepseek-r1-distill-qwen-1.5b` | R1 蒸馏小模型 |

另有多个供应商托管版本（前缀 `vanchin/`、`siliconflow/`），如 `vanchin/deepseek-v3.2-think`、`siliconflow/deepseek-v3.1-terminus` 等。

#### Kimi（月之暗面）系列

`kimi-k3.1-pro`、`kimi-k3`、`kimi-k2.7-code`、`kimi-k2.6`、`kimi-k2.5`

部分模型有高速版本（如 `kimi/kimi-k2.7-code-highspeed`、`kimi/kimi-k3.1-pro-highspeed`）。

#### GLM（智谱）系列

`glm-5.4`、`glm-5.3`、`glm-5.2-fast-preview`、`glm-5.2`、`glm-5.1`、`glm-5`

另有 `ZHIPU/` 前缀的官方托管版本，包含 Flash 和 FlashX 变体。

#### MiniMax 系列

`MiniMax/MiniMax-M4`、`MiniMax/MiniMax-M3.1-Flash`、`MiniMax/MiniMax-M3`、`MiniMax/MiniMax-M2.7`、`MiniMax-M2.5`

#### 其他厂商

| 前缀/模型 | 厂商 |
|-----------|------|
| `xiaomi/mimo-v2.6-pro-ultraspeed`、`xiaomi/mimo-v2.5-pro` | 小米 |
| `stepfun/step-3.7-flash`、`stepfun/step-5`、`stepfun/step-5-preview` | 阶跃星辰 |
| `unisound/unisound-u2` | 云知声 |
| `antdigital/Ling-3.1-flash` | 蚂蚁数科 |
| `Xing/Xing4.1-Preview` | Xing |

## 模型命名规则与选择建议

根据 [文本生成](../../raw/model-user-guide/get-started-with-models/model-studio-model-list/model-list-text-generation.md) 中的模型列表，可归纳以下命名规则：

1. **无前缀模型**（如 `qwen-max`、`deepseek-v4-pro`、`glm-5.4`）：由百炼平台直接托管，通常享有平台级 SLA 保障。
2. **带厂商前缀模型**（如 `vanchin/deepseek-v3`、`ZHIPU/GLM-5.3`）：由第三方供应商提供服务，计费和可用性可能不同。
3. **版本号后缀**：`-flash` 表示低延迟优化，`-pro` 表示增强能力，`-highspeed` / `-ultraspeed` 表示极致速度优化。

> **注意**：同一基础模型可能存在多个托管版本（如 `deepseek-v4-pro` 与 `vanchin/deepseek-v4-pro`），它们在推理性能、上下文长度限制和计费方式上可能有差异，接入前请查阅各模型的独立文档页确认具体参数。

## 使用方式

所有文本生成模型通过百炼统一 API 调用，基本流程：

```python
from openai import OpenAI

client = OpenAI(
    api_key="your-dashscope-api-key",
    base_url="https://dashscope.aliyuncs.com/compatible-mode/v1"
)

response = client.chat.completions.create(
    model="qwen-plus",  # 替换为目标模型名称
    messages=[
        {"role": "system", "content": "You are a helpful assistant."},
        {"role": "user", "content": "你好"}
    ]
)
print(response.choices[0].message.content)
```

关键参数因模型而异，常见参数包括：

- `model`：模型标识符，必须与列表中名称完全匹配（含前缀）
- `messages`：对话消息数组
- `temperature`：采样温度
- `max_tokens`：最大输出 token 数
- `stream`：是否启用流式输出

各模型的具体参数范围和支持特性，请查阅 [文本生成](../../raw/model-user-guide/get-started-with-models/model-studio-model-list/model-list-text-generation.md) 中对应模型的子页面。

## 限制和注意事项

1. **模型可用性**：带 `-preview` 后缀的模型为预览版，可能存在功能变更或下线风险，生产环境建议使用稳定版本。
2. **上下文长度**：不同模型支持的最大上下文窗口差异较大，长文本场景优先考虑 `qwen-long` 或明确标注大上下文的模型。
3. **第三方模型差异**：带厂商前缀的模型在 function calling、tool use 等高级功能的支持程度上可能与平台原生模型不同。
4. **并发与限流**：各模型的 QPM（每分钟请求数）和 TPM（每分钟 token 数）限制不同，高并发场景需提前确认配额。
5. **模型迭代**：无版本号的别名模型（如 `qwen-max`、`qwen-plus`）会指向最新稳定版本，底层模型可能随时更新；如需固定行为，请使用带版本号的模型标识。

## 来源文档

- [文本生成](../../raw/model-user-guide/get-started-with-models/model-studio-model-list/model-list-text-generation.md) · [官网](https://help.aliyun.com/zh/model-studio/model-list-text-generation)


