# get started with models model list text generation

本页整理百炼（Model Studio）文本生成类目下可调用的模型清单与调用约定。原始文档 [文本生成](../../raw/model-user-guide/get-started-with-models/model-studio-model-list/model-list-text-generation.md) 是一个模型索引页，按系列列出了约 90 个模型 ID，涵盖通义千问商业版/开源版、场景专用模型（翻译、代码、长文本、角色扮演等）以及 DeepSeek、Kimi、GLM、MiniMax、StepFun 等第三方模型。每个模型 ID 对应一个独立子页面，具体的上下文长度、计费、限流与参数支持情况需查阅对应子页面。

## 支持的模型

### 通义千问商业版（通用对话/推理）

按能力档位分为 max（最强）、plus（均衡）、flash（高速低价）三条线，每条线同时提供**带版本号的快照名**与**不带版本号的滚动名**。

| 档位 | 快照模型 ID | 滚动模型 ID |
| --- | --- | --- |
| max | `qwen3.8-max`、`qwen3.7-max` | `qwen-max` |
| plus | `qwen3.7-plus`、`qwen3.6-plus`、`qwen3.5-plus` | `qwen-plus` |
| flash | `qwen3.8-flash`、`qwen3.7-flash`、`qwen3.6-flash`、`qwen3.5-flash` | `qwen-flash` |

选型建议：复杂推理/Agent 编排选 max；日常业务主力选 plus；高并发、分类抽取、简单改写选 flash。生产环境建议锁定快照版本，避免滚动名指向变更导致输出漂移。

### 场景专用模型

| 场景 | 模型 ID |
| --- | --- |
| 角色扮演 / 拟人对话 | `qwen-plus-character`、`qwen-plus-character-ja`（日语）、`qwen-flash-character` |
| 超长文本 / 文档问答 | `qwen-long` |
| 代码生成 | `qwen3-coder-flash` |
| 机器翻译 | `qwen-mt-uni`、`qwen-mt-plus`、`qwen-mt-flash`、`qwen-mt-lite` |
| 文档处理 | `qwen-doc-turbo` |
| 深度研究（多轮检索+报告） | `qwen-deep-research` |
| 意图识别 | `tongyi-intent-detect-v3` |
| 分析类任务 | `tongyi-xiaomi-analysis-flash`、`tongyi-xiaomi-analysis-pro` |

> **注意**：`vanchin/deepseek-ocr` 虽被列在文本生成清单中，但属于 OCR 类能力，输入输出约定与纯文本对话模型不同，接入前务必确认其子页面的消息格式要求。

### 通义千问开源版

 Dense 与 MoE 两类，命名中 `aXXb` 表示激活参数量：

- MoE：`qwen4-35b-a3b`、`qwen3.8-2.4t-a95b`、`qwen3.6-35b-a3b`、`qwen3.5-122b-a10b`、`qwen3.5-35b-a3b`、`qwen3.5-397b-a17b`
- Dense：`qwen3.8-27b`、`qwen3.6-27b`、`qwen3.5-27b`

### 第三方模型（无厂商前缀）

| 系列 | 模型 ID |
| --- | --- |
| DeepSeek | `deepseek-v4-pro`、`deepseek-v4.1-flash`、`deepseek-r1-distill-qwen-1.5b` |
| Kimi | `kimi-k3.1-pro`、`kimi-k3`、`kimi-k2.7-code`、`kimi-k2.6`、`kimi-k2.5` |
| GLM | `glm-5.4`、`glm-5.3`、`glm-5.2-fast-preview`、`glm-5.2`、`glm-5.1`、`glm-5` |
| MiniMax | `MiniMax/MiniMax-M4`、`MiniMax/MiniMax-M3.1-Flash`、`MiniMax/MiniMax-M3`、`MiniMax/MiniMax-M2.7`、`MiniMax-M2.5` |

### 第三方模型（带厂商/渠道前缀）

| 前缀 | 模型 ID |
| --- | --- |
| `vanchin/` | `deepseek-v4-pro`、`deepseek-v4.1-flash`、`deepseek-v3.2-think`、`deepseek-v3.1-terminus`、`deepseek-v3`、`deepseek-r1`、`deepseek-ocr` |
| `siliconflow/` | `deepseek-v3.2`、`deepseek-v3.1-terminus`、`deepseek-v3-0324`、`deepseek-r1-0528` |
| `ZHIPU/` | `GLM-5.4`、`GLM-5.3`、`GLM-5.3-Flash`、`GLM-5.3-FlashX`、`GLM-5.2`、`GLM-5.1`、`GLM-5` |
| `kimi/` | `kimi-k3.1-pro`、`kimi-k3.1-pro-highspeed`、`kimi-k3`、`kimi-k2.7-code`、`kimi-k2.7-code-highspeed`、`kimi-k2.6` |
| `MiniMax/` | `MiniMax-M2.5`、`MiniMax-M2.1` |
| `xiaomi/` | `mimo-v2.6-pro-ultraspeed`、`mimo-v2.5-pro` |
| `stepfun/` | `step-5`、`step-5-preview`、`step-3.7-flash` |
| `antdigital/` | `Ling-3.1-flash`、`ling-3.2-air` |
| `unisound/` | `unisound-u2` |
| `Xing/` | `Xing4.1-Preview` |

完整清单以 [文本生成](../../raw/model-user-guide/get-started-with-models/model-studio-model-list/model-list-text-generation.md) 为准，上表仅为便于选型的归类整理。

## 关键参数

> **注意**：原始文档 [文本生成](../../raw/model-user-guide/get-started-with-models/model-studio-model-list/model-list-text-generation.md) 只包含模型 ID 索引，**不含任何参数、上下文长度或价格信息**。下表为文本生成模型的通用调用约定，具体默认值、取值范围与是否支持，必须逐个查阅模型子页面。

| 参数 | 说明 |
| --- | --- |
| `model` | 模型 ID，必须与清单完全一致（含前缀、大小写、版本号） |
| `messages` | 多轮消息数组，`system` / `user` / `assistant` 角色 |
| `stream` | 是否流式返回；建议配合 `stream_options.include_usage` 统计 token |
| `max_tokens` | 输出上限，不同模型上限差异大 |
| `temperature` / `top_p` | 采样控制，抽取类任务建议低温 |
| `enable_thinking` / `thinking_budget` | 思考模式开关与预算，仅部分混合推理模型支持 |
| `tools` / `tool_choice` | Function Calling，非全系模型支持 |
| `response_format` | JSON 结构化输出，支持情况按模型而定 |
| `translation_options` | 翻译模型（`qwen-mt-*`）专用，指定源/目标语言与术语干预 |

## 使用方式

推荐通过 OpenAI 兼容接口调用，便于在多个模型间切换（仅改 `model` 字段）：

```python
import os
from openai import OpenAI

client = OpenAI(
    api_key=os.getenv("DASHSCOPE_API_KEY"),
    base_url="https://dashscope.aliyuncs.com/compatible-mode/v1",
)

resp = client.chat.completions.create(
    model="qwen-plus",           # 换成清单中任意模型 ID，如 "ZHIPU/GLM-5.3"
    messages=[
        {"role": "system", "content": "你是一个简洁的技术助手。"},
        {"role": "user", "content": "用一句话说明快照版本与滚动版本的区别。"},
    ],
    stream=False,
)
print(resp.choices[0].message.content)
```

选型与接入流程：

1. 在模型广场确认模型已开通（部分第三方模型需单独同意协议/开通）。
2. 从 [文本生成](../../raw/model-user-guide/get-started-with-models/model-studio-model-list/model-list-text-generation.md) 索引进入目标模型子页面，核对上下文窗口、最大输出、是否支持思考模式/工具调用/结构化输出。
3. 先用小流量验证输出质量与延迟，再锁定快照版本上线。
4. 需要 DashScope 原生能力（如部分专用模型的自定义字段）时，改用 DashScope SDK 并参照该模型子页面的示例。

## 限制和注意事项

- **模型 ID 必须原样复制**：同一基础模型可能同时存在带前缀与不带前缀两个条目（如 `deepseek-v4-pro` 与 `vanchin/deepseek-v4-pro`、`glm-5.4` 与 `ZHIPU/GLM-5.4`、`kimi-k3` 与 `kimi/kimi-k3`），它们是不同的调用入口，计费、限流、可用区可能不同，不能互相替代。
- **前缀不代表统一规律**：清单中 `MiniMax/MiniMax-M4` 等带前缀条目与 `MiniMax-M2.5` 无前缀条目混排，且 `MiniMax/MiniMax-M2.5` 也单独存在。不要把前缀当作"自营/托管"的判定依据。
- **大小写敏感**：如 `antdigital/Ling-3.1-flash` 与 `antdigital/ling-3.2-air`、`ZHIPU/GLM-5.3-FlashX`，大小写不一致是清单原样，拼写错误会直接返回模型不存在。

> **注意**：清单中存在显示名与链接文件名不一致的情况，例如 `glm-5` 指向 `glm-9.md`、`glm-5.2-fast-preview` 指向 `glm-5-2-fast.md`。这可能是文档维护遗留问题，调用时请以模型详情页/控制台展示的 `model` 字段为准，不要根据文件名推断模型 ID。

> **注意**：本页为索引快照，模型上下线与新版本发布频率很高（清单中已出现 `preview`、`fast-preview`、`highspeed`、`ultraspeed` 等变体）。预览版模型可能不保证 SLA、随时下线或变更行为，生产环境请优先选择正式版本，并以控制台模型广场的实时列表覆盖本文清单。

- **能力不齐平**：思考模式、Function Calling、JSON 输出、缓存计费等特性并非所有模型都支持；跨厂商切换模型时需重新验证这些能力，不能假设行为一致。
- **专用模型不要当通用模型用**：`qwen-mt-*`、`tongyi-intent-detect-v3`、`qwen-doc-turbo`、`qwen-deep-research` 等有各自的输入约束与输出结构，通用 prompt 直接套用可能报错或效果劣化。
- **配额与地域**：不同模型的 QPS/TPM 限制、免费额度、是否支持批量推理与上下文缓存均独立配置，上线前按模型逐一确认。

## 来源文档

- [文本生成](../../raw/model-user-guide/get-started-with-models/model-studio-model-list/model-list-text-generation.md) · [官网](https://help.aliyun.com/zh/model-studio/model-list-text-generation)


