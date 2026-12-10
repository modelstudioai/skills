# get started with models model list text generation

本页整理百炼（Model Studio）文本生成类目下可调用的模型清单，来源于官方索引页 [文本生成](../../raw/model-user-guide/get-started-with-models/model-studio-model-list/model-list-text-generation.md)。清单同时包含通义千问系列（商业版、场景专用版、开放权重规格）与第三方模型（DeepSeek、Kimi、GLM、MiniMax、MiMo、Step、Ling 等），每个条目对应一个独立的模型详情页。该索引本身只给出模型名与详情页链接，不包含上下文长度、价格、限流等具体规格。

## 支持的模型

以下分组依据 [文本生成](../../raw/model-user-guide/get-started-with-models/model-studio-model-list/model-list-text-generation.md) 中的条目顺序与命名归纳，模型 ID 需按原文原样传入。

### 通义千问商业版（通用对话/生成）

| 档位 | 模型 ID |
| --- | --- |
| max | `qwen3.8-max`、`qwen3.7-max`、`qwen-max` |
| plus | `qwen3.7-plus`、`qwen3.6-plus`、`qwen3.5-plus`、`qwen-plus` |
| flash | `qwen3.8-flash`、`qwen3.7-flash`、`qwen3.6-flash`、`qwen3.5-flash`、`qwen-flash` |

不带小数版本号的 `qwen-max` / `qwen-plus` / `qwen-flash` 为系列入口名，带版本号的为指定版本；两者的能力与快照策略需在各自详情页确认。

### 场景专用模型

- 角色扮演：`qwen-plus-character`、`qwen-plus-character-ja`（日语）、`qwen-flash-character`
- 长文本：`qwen-long`
- 代码：`qwen3-coder-flash`
- 机器翻译：`qwen-mt-uni`、`qwen-mt-plus`、`qwen-mt-flash`、`qwen-mt-lite`
- 文档处理：`qwen-doc-turbo`
- 深度研究：`qwen-deep-research`
- 意图识别：`tongyi-intent-detect-v3`
- 分析类：`tongyi-xiaomi-analysis-flash`、`tongyi-xiaomi-analysis-pro`

### 通义千问开放权重规格

`qwen4-35b-a3b`、`qwen3.8-2.4t-a95b`、`qwen3.8-27b`、`qwen3.6-27b`、`qwen3.6-35b-a3b`、`qwen3.5-122b-a10b`、`qwen3.5-27b`、`qwen3.5-35b-a3b`、`qwen3.5-397b-a17b`

命名中的 `b` 表示参数量级，`a*b` 形式表示 MoE 激活参数规模（如 `35b-a3b`），可用于粗判推理成本，但实际计费与上下文上限仍以详情页为准。

### DeepSeek

- 平台入口：`deepseek-v4-pro`、`deepseek-v4.1-flash`、`deepseek-r1-distill-qwen-1.5b`
- 带渠道前缀：`vanchin/deepseek-v3.2-think`、`vanchin/deepseek-ocr`、`vanchin/deepseek-r1`、`vanchin/deepseek-v3`、`vanchin/deepseek-v3.1-terminus`、`vanchin/deepseek-v4-pro`、`vanchin/deepseek-v4.1-flash`、`siliconflow/deepseek-v3.1-terminus`、`siliconflow/deepseek-v3.2`、`siliconflow/deepseek-v3-0324`、`siliconflow/deepseek-r1-0528`

### Kimi（Moonshot）

- 平台入口：`kimi-k3.1-pro`、`kimi-k3`、`kimi-k2.7-code`、`kimi-k2.6`、`kimi-k2.5`
- 带渠道前缀：`kimi/kimi-k3.1-pro`、`kimi/kimi-k3.1-pro-highspeed`、`kimi/kimi-k3`、`kimi/kimi-k2.7-code`、`kimi/kimi-k2.7-code-highspeed`、`kimi/kimi-k2.6`

### GLM（智谱）

- 平台入口：`glm-5.4`、`glm-5.3`、`glm-5.2`、`glm-5.2-fast-preview`、`glm-5.1`、`glm-5`
- 带渠道前缀：`ZHIPU/GLM-5.4`、`ZHIPU/GLM-5.3`、`ZHIPU/GLM-5.3-Flash`、`ZHIPU/GLM-5.3-FlashX`、`ZHIPU/GLM-5.2`、`ZHIPU/GLM-5.1`、`ZHIPU/GLM-5`

### MiniMax

`MiniMax/MiniMax-M4`、`MiniMax/MiniMax-M3.1-Flash`、`MiniMax/MiniMax-M3`、`MiniMax/MiniMax-M2.7`、`MiniMax/MiniMax-M2.5`、`MiniMax/MiniMax-M2.1`、`MiniMax-M2.5`

### 其他第三方

`xiaomi/mimo-v2.6-pro-ultraspeed`、`xiaomi/mimo-v2.5-pro`、`stepfun/step-5`、`stepfun/step-5-preview`、`stepfun/step-3.7-flash`、`unisound/unisound-u2`、`antdigital/Ling-3.1-flash`、`antdigital/ling-3.2-air`、`Xing/Xing4.1-Preview`

## 模型 ID 与关键参数

### ID 命名规则

- **无厂商前缀**：百炼平台入口的模型名，如 `qwen-plus`、`glm-5.4`、`kimi-k3`。
- **`厂商/模型名` 前缀**：由对应供应商渠道提供，如 `siliconflow/...`、`vanchin/...`、`ZHIPU/...`、`kimi/...`。调用时 `model` 字段必须包含完整前缀，且大小写与原文一致（例如 `ZHIPU/GLM-5.4`、`antdigital/Ling-3.1-flash`）。
- **后缀语义**：`-flash` / `-fast` / `-lite` / `-highspeed` / `-ultraspeed` 通常表示低延迟档位；`-think` 表示推理（思考）版本；`-preview` 表示预览版，接口与行为可能变更；`-character`、`-mt`、`-coder`、`-doc` 表示场景专用。

### 需要在详情页核对的字段

[文本生成](../../raw/model-user-guide/get-started-with-models/model-studio-model-list/model-list-text-generation.md) 是纯索引，不提供任何参数取值。选型时至少需要在对应子页确认：

- 上下文窗口、最大输入 / 最大输出 token、最大思维链长度
- 是否支持思考模式及其开关参数（如 `enable_thinking` / `thinking_budget` 一类字段）
- 是否支持流式（`stream`）、工具调用（`tools` / function calling）、结构化输出（`response_format`）、联网搜索
- 采样参数支持范围（`temperature`、`top_p`、`presence_penalty` 等）与默认值
- 计费单价、免费额度、QPS/TPM 限流、地域与开通要求

> **注意**：不同厂商渠道的同名模型（如 `deepseek-v4-pro` 与 `vanchin/deepseek-v4-pro`）在参数支持、计费与限流上可能不一致，不能假设可互换；请分别以各自详情页为准。

## 使用方式

1. 在清单中确定模型 ID（含必要的厂商前缀）。
2. 打开该 ID 对应的详情页，确认上下文长度、参数支持与计费。
3. 通过 [OpenAI 兼容接口](../concepts/openai-compatible-api.md)或 DashScope SDK 调用，`model` 传入清单中的字符串。

[OpenAI 兼容接口](../concepts/openai-compatible-api.md)的通用调用形式（仅示意 `model` 取值，其余参数以模型详情页为准）：

```python
from openai import OpenAI

client = OpenAI(
    api_key="YOUR_DASHSCOPE_API_KEY",
    base_url="https://dashscope.aliyuncs.com/compatible-mode/v1",
)

resp = client.chat.completions.create(
    model="qwen-plus",          # 或 "ZHIPU/GLM-5.4"、"siliconflow/deepseek-v3.2"
    messages=[{"role": "user", "content": "你好"}],
)
print(resp.choices[0].message.content)
```

场景专用模型（翻译 `qwen-mt-*`、文档 `qwen-doc-turbo`、深度研究 `qwen-deep-research`、意图识别 `tongyi-intent-detect-v3`）通常有额外的入参约定或专用接口，不要直接套用通用 chat 请求体，需先阅读对应子页。

## 限制和注意事项

- **索引页无规格信息**：本页与原始清单均不含上下文长度、价格、限流数据，任何容量规划都必须回到模型详情页核对。
- **同名多渠道并存**：DeepSeek、Kimi、GLM、MiniMax 同时存在无前缀与带前缀版本，切换渠道等于切换模型 ID，需重新验证输出质量与参数兼容性。
- **预览版风险**：`glm-5.2-fast-preview`、`stepfun/step-5-preview`、`Xing/Xing4.1-Preview` 等预览模型可能随时调整或下线，不建议用于生产链路。
- **非纯文本能力混入**：`vanchin/deepseek-ocr` 属 OCR 类模型，虽列在文本生成清单中，但输入形态与调用方式与通用对话模型不同。

> **注意**：原始清单中存在链接与模型名不一致的情况，例如 `glm-5` 指向 `glm-9.md`、`glm-5.2-fast-preview` 指向 `glm-5-2-fast.md`、`siliconflow/deepseek-r1-0528` 指向 `deepseek-r1-by-siliconflow.md`。跳转后请以详情页标题中的实际模型 ID 为准，不要以文件名推断版本号。

> **注意**：清单中的版本号（如 `qwen3.8-*`、`glm-5.4`、`kimi-k3.1-pro`）迭代频繁，且第三方前缀大小写不统一（`antdigital/Ling-3.1-flash` 与 `antdigital/ling-3.2-air`）。建议将模型 ID 配置化，并在升级前重新拉取官方清单校验，避免硬编码导致的 `model not found` 错误。

## 来源文档

- [文本生成](../../raw/model-user-guide/get-started-with-models/model-studio-model-list/model-list-text-generation.md) · [官网](https://help.aliyun.com/zh/model-studio/model-list-text-generation)


