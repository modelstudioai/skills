# get started with models model list text generation

百炼平台（Model Studio）的文本生成类目汇总了可通过统一 API 调用的全部大语言模型，涵盖通义千问自研系列与 DeepSeek、Kimi、GLM、MiniMax 等第三方模型。本页按系列梳理 [文本生成](../../raw/model-user-guide/get-started-with-models/model-studio-model-list/model-list-text-generation.md) 中的模型清单，帮助开发者快速定位适合自身场景的模型 ID；各模型的上下文长度、计费与参数细节需查阅对应的模型详情页。

## 支持的模型

### 通义千问商业版（按能力档位）

| 档位 | 模型 ID | 典型定位 |
| --- | --- | --- |
| Max | `qwen3.8-max`、`qwen3.7-max`、`qwen-max` | 旗舰能力，复杂推理与高质量生成 |
| Plus | `qwen3.7-plus`、`qwen3.6-plus`、`qwen3.5-plus`、`qwen-plus` | 能力与成本均衡 |
| Flash | `qwen3.8-flash`、`qwen3.7-flash`、`qwen3.6-flash`、`qwen3.5-flash`、`qwen-flash` | 低延迟、低成本，高并发场景 |

不带版本号的 `qwen-max` / `qwen-plus` / `qwen-flash` 为稳定别名，带小数版本号的为快照版本。生产环境建议锁定快照版本以获得可预期的行为。

### 通义千问开源版（含 MoE）

- Qwen4：`qwen4-35b-a3b`
- Qwen3.8：`qwen3.8-2.4t-a95b`、`qwen3.8-27b`
- Qwen3.6：`qwen3.6-27b`、`qwen3.6-35b-a3b`
- Qwen3.5：`qwen3.5-397b-a17b`、`qwen3.5-122b-a10b`、`qwen3.5-35b-a3b`、`qwen3.5-27b`

命名中 `aXb` 表示 MoE 架构的激活参数量（如 `35b-a3b` 为总参数 35B、激活 3B），可用于估算推理成本与吞吐。

### 场景专用模型

| 场景 | 模型 ID |
| --- | --- |
| 角色扮演 | `qwen-plus-character`、`qwen-plus-character-ja`（日语）、`qwen-flash-character` |
| 超长文本 | `qwen-long` |
| 代码生成 | `qwen3-coder-flash` |
| 机器翻译 | `qwen-mt-uni`、`qwen-mt-plus`、`qwen-mt-flash`、`qwen-mt-lite` |
| 文档处理 | `qwen-doc-turbo` |
| 深度研究 | `qwen-deep-research` |
| 意图识别 | `tongyi-intent-detect-v3` |
| 分析类 | `tongyi-xiaomi-analysis-pro`、`tongyi-xiaomi-analysis-flash` |

### 第三方模型

- **DeepSeek**：`deepseek-v4-pro`、`deepseek-v4.1-flash`、`deepseek-r1-distill-qwen-1.5b`
- **Kimi（月之暗面）**：`kimi-k3.1-pro`、`kimi-k3`、`kimi-k2.7-code`、`kimi-k2.6`、`kimi-k2.5`
- **GLM（智谱）**：`glm-5.4`、`glm-5.3`、`glm-5.2`、`glm-5.2-fast-preview`、`glm-5.1`、`glm-5`
- **MiniMax**：`MiniMax/MiniMax-M4`、`MiniMax/MiniMax-M3.1-Flash`、`MiniMax/MiniMax-M3`、`MiniMax/MiniMax-M2.7`、`MiniMax-M2.5`
- **小米 MiMo**：`xiaomi/mimo-v2.6-pro-ultraspeed`、`xiaomi/mimo-v2.5-pro`
- **阶跃星辰**：`stepfun/step-5`、`stepfun/step-5-preview`、`stepfun/step-3.7-flash`

### 供应商托管渠道

同一模型可能同时存在「平台直供」和「供应商托管」两个入口，后者以厂商前缀标识，例如：

- `vanchin/deepseek-v4-pro`、`vanchin/deepseek-v4.1-flash`、`vanchin/deepseek-v3.2-think`、`vanchin/deepseek-r1`、`vanchin/deepseek-ocr`
- `siliconflow/deepseek-v3.2`、`siliconflow/deepseek-v3.1-terminus`、`siliconflow/deepseek-r1-0528`、`siliconflow/deepseek-v3-0324`
- `ZHIPU/GLM-5.4`、`ZHIPU/GLM-5.3`、`ZHIPU/GLM-5.3-Flash`、`ZHIPU/GLM-5.3-FlashX`、`ZHIPU/GLM-5.2`、`ZHIPU/GLM-5.1`、`ZHIPU/GLM-5`
- `kimi/kimi-k3.1-pro`、`kimi/kimi-k3.1-pro-highspeed`、`kimi/kimi-k3`、`kimi/kimi-k2.7-code`、`kimi/kimi-k2.7-code-highspeed`、`kimi/kimi-k2.6`
- `MiniMax/MiniMax-M2.5`、`MiniMax/MiniMax-M2.1`
- 其他：`unisound/unisound-u2`、`antdigital/Ling-3.1-flash`、`Xing/Xing4.1-Preview`

选型时注意区分：`glm-5.4` 与 `ZHIPU/GLM-5.4`、`kimi-k3` 与 `kimi/kimi-k3` 是**不同的模型 ID**，其计费主体、限流配额与可用参数可能不一致，切换时需同步核对配置。完整对应关系见 [文本生成](../../raw/model-user-guide/get-started-with-models/model-studio-model-list/model-list-text-generation.md)。

> **注意**：原始清单中存在若干命名不一致项——`glm-5` 的详情链接指向 `glm-9.md`；`MiniMax-M2.5`（无前缀）与 `MiniMax/MiniMax-M2.5`（有前缀）并列出现；`glm-5.2-fast-preview` 的链接文件名为 `glm-5-2-fast.md`。调用时请以控制台模型广场展示的实际 model ID 为准，不要根据链接文件名推断。

## 关键参数

本页仅为模型索引，不含参数规格表。调用文本生成模型时的通用请求字段如下（具体取值范围与支持情况以各模型详情页为准）：

| 参数 | 说明 |
| --- | --- |
| `model` | 模型 ID，必须与清单中的字符串完全一致，包含厂商前缀与大小写 |
| `messages` / `prompt` | 对话消息数组或文本提示 |
| `temperature`、`top_p` | 采样控制，二者通常只需调整其一 |
| `max_tokens` | 单次输出的最大 token 数，上限受模型规格约束 |
| `stream` | 是否流式返回，长输出场景建议开启 |
| `enable_thinking` / `thinking_budget` | 思考模式开关与预算，仅部分混合推理模型支持 |
| `tools`、`tool_choice` | Function Calling，需确认目标模型支持工具调用 |
| `response_format` | 结构化输出（如 JSON），支持范围因模型而异 |

第三方托管渠道模型对 `tools`、`response_format`、思考模式等扩展参数的支持度通常低于千问自研模型，接入前应先做小规模验证。

## 使用方式

1. 在百炼控制台开通服务并创建 API Key，配置到环境变量 `DASHSCOPE_API_KEY`。
2. 从 [文本生成](../../raw/model-user-guide/get-started-with-models/model-studio-model-list/model-list-text-generation.md) 清单中确定目标模型 ID，进入其详情页确认上下文窗口、输入输出模态与计费方式。
3. 通过 [OpenAI 兼容接口](../concepts/openai-compatible-api.md)或 DashScope SDK 发起调用，仅需替换 `model` 字段即可在不同模型间切换。

```python
import os
from openai import OpenAI

client = OpenAI(
    api_key=os.getenv("DASHSCOPE_API_KEY"),
    base_url="https://dashscope.aliyuncs.com/compatible-mode/v1",
)

resp = client.chat.completions.create(
    model="qwen-plus",  # 替换为目标模型 ID，如 "ZHIPU/GLM-5.4"
    messages=[{"role": "user", "content": "用一句话解释 MoE 架构"}],
    stream=True,
)
for chunk in resp:
    if chunk.choices and chunk.choices[0].delta.content:
        print(chunk.choices[0].delta.content, end="")
```

多模型对比评测时，建议固定 `messages`、`temperature` 与 `max_tokens`，仅变更 `model`，以便横向比较输出质量与延迟。

## 限制和注意事项

- **模型 ID 严格匹配**：厂商前缀（`ZHIPU/`、`kimi/`、`siliconflow/` 等）与大小写均为 ID 的一部分，拼写错误会直接返回模型不存在错误。
- **版本策略**：无版本后缀的别名会随平台升级指向新快照，输出可能发生变化；对结果稳定性敏感的业务应使用带版本号的快照 ID。
- **preview / fast 类模型**：如 `stepfun/step-5-preview`、`glm-5.2-fast-preview`、`*-highspeed` 属于预览或加速变体，能力与 SLA 可能与正式版不同，不建议直接用于核心链路。
- **能力差异**：并非所有列出的模型都支持 Function Calling、结构化输出、思考模式或长上下文；蒸馏小模型（如 `deepseek-r1-distill-qwen-1.5b`）能力有限，仅适合轻量任务。
- **配额与地域**：不同模型（尤其是第三方托管渠道）的限流额度、可用地域和开通条件独立，需分别确认。
- **清单时效性**：模型上下线频繁，本页为快照整理，实际可用列表以控制台模型广场与官方文档为准。

## 来源文档

- [文本生成](../../raw/model-user-guide/get-started-with-models/model-studio-model-list/model-list-text-generation.md) · [官网](https://help.aliyun.com/zh/model-studio/model-list-text-generation)


