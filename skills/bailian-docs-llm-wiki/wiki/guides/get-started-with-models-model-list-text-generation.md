# get started with models model list text generation

本页整理百炼（Model Studio）文本生成类目下可调用的模型清单，来源于索引页 [文本生成](../../raw/model-user-guide/get-started-with-models/model-studio-model-list/model-list-text-generation.md)。清单覆盖通义千问商业版与开源版、以及 DeepSeek、Kimi、GLM、MiniMax、StepFun、MiMo、Ling 等第三方模型，共近 90 个模型 ID。该索引页本身只给出模型名称与详情页入口，上下文长度、计费、限流等规格需进入对应模型子页查看。

## 一、模型清单

### 1. 通义千问商业版（通用对话）

按能力/成本分档，同一档位存在多个版本快照与不带版本号的稳定别名：

| 档位 | 模型 ID |
| --- | --- |
| Max（最强能力） | `qwen3.8-max`、`qwen3.7-max`、`qwen-max` |
| Plus（均衡） | `qwen3.7-plus`、`qwen3.6-plus`、`qwen3.5-plus`、`qwen-plus` |
| Flash（高速低价） | `qwen3.8-flash`、`qwen3.7-flash`、`qwen3.6-flash`、`qwen3.5-flash`、`qwen-flash` |

### 2. 通义千问场景专用模型

| 场景 | 模型 ID |
| --- | --- |
| 角色扮演 / 拟人对话 | `qwen-plus-character`、`qwen-plus-character-ja`（日语）、`qwen-flash-character` |
| 长文本 / 长文档 | `qwen-long`、`qwen-doc-turbo` |
| 代码生成 | `qwen3-coder-flash` |
| 机器翻译 | `qwen-mt-uni`、`qwen-mt-plus`、`qwen-mt-flash`、`qwen-mt-lite` |
| 深度研究（多轮检索推理） | `qwen-deep-research` |
| 意图识别 | `tongyi-intent-detect-v3` |
| 分析类专用 | `tongyi-xiaomi-analysis-flash`、`tongyi-xiaomi-analysis-pro` |

### 3. 通义千问开源版

命名中携带参数量信息，`aXb` 表示 MoE 的激活参数量：

- `qwen4-35b-a3b`
- `qwen3.8-2.4t-a95b`、`qwen3.8-27b`
- `qwen3.6-27b`、`qwen3.6-35b-a3b`
- `qwen3.5-27b`、`qwen3.5-35b-a3b`、`qwen3.5-122b-a10b`、`qwen3.5-397b-a17b`

### 4. 第三方模型（百炼托管，无厂商前缀）

- DeepSeek：`deepseek-v4-pro`、`deepseek-v4.1-flash`、`deepseek-r1-distill-qwen-1.5b`
- Kimi：`kimi-k3.1-pro`、`kimi-k3`、`kimi-k2.7-code`、`kimi-k2.6`、`kimi-k2.5`
- GLM：`glm-5.4`、`glm-5.3`、`glm-5.2`、`glm-5.2-fast-preview`、`glm-5.1`、`glm-5`
- MiniMax：`MiniMax-M2.5`

### 5. 第三方厂商/渠道直供（带命名空间前缀）

模型 ID 形如 `<厂商或渠道>/<模型名>`，调用时必须完整传入前缀：

| 前缀 | 模型 |
| --- | --- |
| `ZHIPU/` | `GLM-5.4`、`GLM-5.3`、`GLM-5.3-Flash`、`GLM-5.3-FlashX`、`GLM-5.2`、`GLM-5.1`、`GLM-5` |
| `kimi/` | `kimi-k3.1-pro`、`kimi-k3.1-pro-highspeed`、`kimi-k3`、`kimi-k2.7-code`、`kimi-k2.7-code-highspeed`、`kimi-k2.6` |
| `MiniMax/` | `MiniMax-M4`、`MiniMax-M3.1-Flash`、`MiniMax-M3`、`MiniMax-M2.7`、`MiniMax-M2.5`、`MiniMax-M2.1` |
| `siliconflow/` | `deepseek-v3.2`、`deepseek-v3.1-terminus`、`deepseek-v3-0324`、`deepseek-r1-0528` |
| `vanchin/` | `deepseek-v4-pro`、`deepseek-v4.1-flash`、`deepseek-v3.2-think`、`deepseek-v3.1-terminus`、`deepseek-v3`、`deepseek-r1`、`deepseek-ocr` |
| `stepfun/` | `step-5`、`step-5-preview`、`step-3.7-flash` |
| `xiaomi/` | `mimo-v2.6-pro-ultraspeed`、`mimo-v2.5-pro` |
| `antdigital/` | `Ling-3.1-flash`、`ling-3.2-air` |
| `unisound/` | `unisound-u2` |
| `Xing/` | `Xing4.1-Preview` |

完整清单与逐项详情入口见 [文本生成](../../raw/model-user-guide/get-started-with-models/model-studio-model-list/model-list-text-generation.md)。

## 二、模型 ID 与关键参数

- **`model` 参数**：调用时唯一必填的模型标识，取值即上表中的模型 ID。带 `/` 的 ID 大小写敏感（如 `ZHIPU/GLM-5.4`、`MiniMax/MiniMax-M4`、`antdigital/Ling-3.1-flash`），需原样传入。
- **稳定别名 vs 版本快照**：`qwen-max` / `qwen-plus` / `qwen-flash` 为不带版本号的别名，`qwen3.8-max` 等为具体版本。对输出一致性敏感的生产场景建议锁定具体版本。
- **其余参数**（上下文窗口、最大输入/输出 token、`temperature`、`top_p`、`enable_thinking`、思考预算、工具调用与结构化输出支持情况、单价与 QPS/TPM 限流）不在索引页给出，须查阅各模型详情页；索引页的每一条目均链接到对应子页。

> **注意**：本页面的原始索引仅包含模型名称与链接，不含任何规格数值。请勿把通用默认值（如上下文长度、思考开关默认状态）套用到全部模型，尤其是第三方厂商直供模型，其参数支持范围由厂商侧决定。

## 三、使用方式

1. 在百炼控制台开通服务并获取 API Key，配置到环境变量（如 `DASHSCOPE_API_KEY`）。
2. 从清单中选定模型 ID，填入请求体的 `model` 字段。
3. 通过 [OpenAI 兼容接口](../concepts/openai-compatible-interface.md)或 DashScope 原生接口发起 Chat Completions 请求；两类接口的 `base_url`、鉴权方式与地域 endpoint 以对应模型详情页为准。
4. 需要流式输出时开启 `stream`；使用推理型模型（如 `deepseek-r1` 系列、`*-think`、`qwen-deep-research`）时注意区分思考内容与最终回答字段。

模型 ID 的可用性与拼写请以 [文本生成](../../raw/model-user-guide/get-started-with-models/model-studio-model-list/model-list-text-generation.md) 的最新版本为准，避免硬编码已下线的快照名。

## 四、限制与注意事项

- **同名模型存在多个供给渠道**：`deepseek-v4-pro` 与 `vanchin/deepseek-v4-pro`、`glm-5.4` 与 `ZHIPU/GLM-5.4`、`kimi-k3` 与 `kimi/kimi-k3`、`MiniMax-M2.5` 与 `MiniMax/MiniMax-M2.5` 同时出现在清单中。它们是不同条目，计费、限流、参数支持可能不同，切换渠道时需重新验证。
- **前缀不可省略**：厂商直供模型去掉 `ZHIPU/`、`kimi/` 等前缀后可能命中另一个托管模型或直接报模型不存在。
- **preview / fast / highspeed 变体**：如 `glm-5.2-fast-preview`、`stepfun/step-5-preview`、`kimi/kimi-k3.1-pro-highspeed`、`ZHIPU/GLM-5.3-FlashX`，属于预览或特定性能取向版本，稳定性与生命周期通常弱于正式版，不建议用于长期生产依赖。
- **专用模型不要当通用模型用**：`qwen-mt-*`（翻译）、`tongyi-intent-detect-v3`（意图识别）、`vanchin/deepseek-ocr`（OCR）、`qwen-doc-turbo`（文档）等对输入格式有约束，通用对话请求可能返回异常或效果显著下降。

> **注意**：原始索引中存在链接与名称不一致的条目——`glm-5` 指向的文件名为 `glm-9.md`，`glm-5.2-fast-preview` 指向 `glm-5-2-fast.md`。以页面显示的**模型名**作为 `model` 取值，文件名差异疑为文档维护遗留，遇到 404 或模型不存在时请核对控制台模型广场的实际 ID。

> **注意**：清单中的版本号（如 qwen3.8、qwen4、GLM-5.4、Kimi-k3.1、DeepSeek-v4.1）更新频繁，本页为快照整理，可能滞后于线上；上线前请以 [文本生成](../../raw/model-user-guide/get-started-with-models/model-studio-model-list/model-list-text-generation.md) 原文及控制台为准。

## 来源文档

- [文本生成](../../raw/model-user-guide/get-started-with-models/model-studio-model-list/model-list-text-generation.md) · [官网](https://help.aliyun.com/zh/model-studio/model-list-text-generation)


