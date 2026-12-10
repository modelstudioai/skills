# get started with models

阿里云百炼（Model Studio）提供通义千问系列及第三方模型的统一 API 服务，覆盖文本生成、视觉理解、图像/视频/3D 生成、语音与全模态等场景。开发者可通过 OpenAI 兼容、Anthropic 兼容或 DashScope 原生协议调用模型，只需准备 API Key、选择地域与接入域名、指定模型 ID 即可发起请求。本页汇总模型选型、关键参数、调用方式与限流/错误处理要点。

## 支持的模型与能力

按模态与任务类型划分，主要模型族如下（完整清单见 [选择模型](../../raw/model-user-guide/get-started-with-models/models.md)）：

| 类别 | 典型模型 | 说明 |
| --- | --- | --- |
| 文本生成 | `qwen4-max`、`qwen3.7-plus`、`qwen3.8-flash`、`deepseek-v4-pro-0813`、`kimi-k3.1-pro`、`glm-5.4`、`MiniMax/MiniMax-M4` | 复杂推理/编程选 max，均衡选 plus，低延迟低成本选 flash |
| 视觉理解 | `qwen4-max`、`qwen3.7-plus`、`qwen3.8-omni-flash` | 输入图片/视频，输出文本或结构化结果 |
| 结构化决策 | `decision-model` | 一次前向完成分类、是非判断与评分，返回概率分布与置信度 |
| 图像/视频生成 | `qwen-image-3.0-pro`、`wan2.7-image-pro`、`happywan`、`happywan-prime` | 文生/图生，支持编辑与参考；视频为异步任务 |
| 3D 生成 | `Tripo/Tripo-H3.1`、`Tripo/Tripo-P1.0` | 文生 3D、图生 3D |
| 世界模型 | `happyoyster-1.0-adventure` / `-directing` / `-acting` | 世界探索、实时导演、角色演绎（acting 为邀测） |
| 语音识别 | `qwen-audio-3.1-asr-flash`（含 `-streaming`、`-message`、`-filetrans`） | 实时与非实时（录音文件）转写 |
| 语音合成/生成 | `qwen-audio-3.1-tts-plus`、`-tts-flash`、`-tts-next` | TTS 及人声/音效/环境音生成 |
| 音频理解与打标 | `qwen-audio-3.1-understanding`、`qwen-audio-3.1-captioner` | 音频问答、时间标记与声学场景描述 |
| 语音转语音 | `qwen-audio-3.1-live`、`-realtime-plus`、`qwen3.8-omni-flash-realtime` | 端到端双工语音对话，无需分别调用 ASR/TTS |

旗舰模型 `qwen4-max` 为 MoE 架构多模态模型：输入文本/图像/视频，输出文本；支持流式、深度思考、并行工具调用、Function Calling、联网搜索、结构化输出（JSON Object / JSON Schema）、显式与隐式缓存；不支持模型调优与独立部署。详见 [qwen4-max（最新模型）](../../raw/model-user-guide/get-started-with-models/qwen4-max.md)。

> **注意**：`qwen4-max-preview` 已下线，原模型 ID 的请求自动路由至 `qwen4-max` 并按其标准价格计费，预览期限时折扣不再适用。另外，[选择模型](../../raw/model-user-guide/get-started-with-models/models.md) 的推荐位仍以 `qwen3.7-plus`/`qwen3.8-flash` 为主，而限流文档中出现 `qwen3.8-max` 等型号，模型清单更新节奏不一致，实际可用模型请以控制台模型市场为准。

## 使用方式

### 1. 准备 API Key 与接入地址

每个地域有独立的 API Key、接入域名和模型列表，**不能跨地域混用**。推荐使用业务空间专属域名 `{WorkspaceId}.{region}.maas.aliyuncs.com`（并发承载更高、超时 3600 秒、支持 HTTP/SSE/WebSocket/WebRTC/AOQ）。三类域名对比与各地域接入信息见 [地域和服务部署范围](../../raw/model-user-guide/get-started-with-models/regions.md)。

| 地域 | 地域 ID | 业务空间专属域名 |
| --- | --- | --- |
| 华北2（北京） | `cn-beijing` | `{WorkspaceId}.cn-beijing.maas.aliyuncs.com` |
| 新加坡 | `ap-southeast-1` | `{WorkspaceId}.ap-southeast-1.maas.aliyuncs.com` |
| 美国（弗吉尼亚） | `us-east-1` | `{WorkspaceId}.us-east-1.maas.aliyuncs.com` |
| 德国（法兰克福） | `eu-central-1` | `{WorkspaceId}.eu-central-1.maas.aliyuncs.com` |
| 日本（东京） | `ap-northeast-1` | `{WorkspaceId}.ap-northeast-1.maas.aliyuncs.com` |
| 中国香港 | `cn-hongkong` | `{WorkspaceId}.cn-hongkong.maas.aliyuncs.com` |

- **地域**决定接入点与数据存储位置；**服务部署范围**决定推理执行位置（有合规要求选特定地理边界，否则选全球以获得更大资源池）。
- 新加坡、法兰克福、东京、中国香港、弗吉尼亚需先在业务空间管理页创建业务空间并选择部署范围。
- 从 DashScope 域名迁移只需替换 Base URL 中的域名，无需改业务代码：`/compatible-mode/v1`、`/api/v1`、`/apps/anthropic` 路径保持不变。

> **注意**：DashScope 域名（`dashscope.aliyuncs.com`）自 2026 年 9 月 30 日起不再支持新特性，请求超时仅 600 秒；试用域名不提供 SLA，不建议用于生产。美国（弗吉尼亚）地域带 `-us` 后缀的模型属于旧部署模式，需尽快按升级公告切换。

### 2. 发起调用

三种协议入口（以北京地域为例，`{WorkspaceId}` 替换为业务空间 ID，Key 从环境变量 `DASHSCOPE_API_KEY` 读取）：

| 协议 | 路径 |
| --- | --- |
| OpenAI Chat Completions | `/compatible-mode/v1/chat/completions` |
| OpenAI Responses | `/compatible-mode/v1/responses` |
| Anthropic Messages | `/apps/anthropic/v1/messages` |
| DashScope 原生 | `/api/v1/...` |

```bash
curl "https://{WorkspaceId}.cn-beijing.maas.aliyuncs.com/compatible-mode/v1/chat/completions" \
  -H "Authorization: Bearer $DASHSCOPE_API_KEY" \
  -H "Content-Type: application/json" \
  -d '{
    "model": "qwen4-max",
    "messages": [{"role": "user", "content": "你是谁？"}]
  }'
```

```python
import os
from openai import OpenAI

client = OpenAI(
    api_key=os.environ["DASHSCOPE_API_KEY"],
    base_url="https://{WorkspaceId}.cn-beijing.maas.aliyuncs.com/compatible-mode/v1",
)
resp = client.chat.completions.create(
    model="qwen4-max",
    messages=[{"role": "user", "content": "你是谁？"}],
)
print(resp.choices[0].message.content)
```

Anthropic SDK 的 `base_url` 使用 `https://{WorkspaceId}.cn-beijing.maas.aliyuncs.com/apps/anthropic`，且 `max_tokens` 为必填。更多语言示例（Java/Go/C#/Ruby/PHP）见 [模型服务概览](../../raw/model-user-guide/get-started-with-models/what-is-model-studio.md)。

## 关键参数

### 通用采样与输出参数（取值范围来自错误码约束）

| 参数 | 合法范围 | 说明 |
| --- | --- | --- |
| `max_tokens` | `[1, 模型最大输出 Token]` | 超限报 `Range of max_tokens should be [1, xxx]` |
| `temperature` | `[0.0, 2.0)` | 必须为浮点数 |
| `top_p` | `(0.0, 1.0]` | 必须为浮点数 |
| `top_k` | `>= 0` | — |
| `repetition_penalty` | `> 0.0` | DashScope 协议 |
| `presence_penalty` | `[-2.0, 2.0]` | — |
| `n` | `[1, 4]` | 候选数量 |
| `seed` | `[0, 9223372036854775807]` | DashScope 协议 |
| `enable_thinking` | `true` / `false` | 思考模式开关，非流式调用必须为 `false` |
| `thinking_budget` | `(0, 模型最大思维链长度]` | 思维链 Token 上限 |
| `incremental_output` | 思考模式下必须 `true` | 增量流式输出 |
| `enable_search` | 仅部分模型支持 | 不支持时报 `This model does not support enable_search.` |

### qwen4-max 上下文与默认值

- 上下文长度 1,000,000 Token；最大输入 991,808（思考模式 983,616）；最大输出 131,072（思考模式 262,144）；最大思维链 262,144。
- 默认：`enable_thinking=true`、`preserve_thinking=true`、`reasoning_effort=high`、`thinking_budget=131072`、`top_k=20`、`repetition_penalty=1.0`；`temperature` 思考 1.0 / 非思考 0.7，`top_p` 思考 0.95 / 非思考 0.8，`presence_penalty` 思考 0.0 / 非思考 1.5。
- 思考强度参数按协议不同：Chat Completions 与 DashScope 用 `reasoning_effort`，Responses 用 `reasoning.effort`，Anthropic Messages 用 `output_config.effort`；可选 `low`/`high`/`xhigh`，`minimal→low`、`medium→high`、`max→xhigh`。

> **注意**：`qwen4-max` 默认开启思考模式，而思考模式仅支持流式调用（`enable_thinking=true` 时还需 `incremental_output=true`）。直接照抄非流式示例可能触发 `parameter.enable_thinking must be set to false for non-streaming calls`，需显式关闭思考或改用流式。

### 消息格式约束

- 纯文本模型的 `content` 必须是字符串，不能传数组；`content` 为必填字段。
- DashScope-HTTP 下 `messages` 需放入 `input` 对象中。
- 工具调用：带 `tool_calls` 的 assistant 消息之后，必须为每个 `tool_call_id` 追加且仅追加一条对应的 tool 消息，才能继续发送 user 消息。
- 请求体必须是合法 JSON（常见错误：多余逗号、引号/括号未闭合）。

## 限制与注意事项

### 限流

限流按**主账号**维度合并计算，账号下所有 RAM 子账号、业务空间与 API Key 共享额度；不同模型额度独立。三种形态（详见 [限流](../../raw/model-user-guide/get-started-with-models/rate-limit.md)）：

- **同步动态限流（软限流）**：主流生成模型，TPM 随百炼月消费档位按月调整。达到限流值不立即拒绝，资源充裕时可超出；资源不足时返回 429（`Too many requests.`），被拒请求不计费。未超限被拒返回 `Throttling.ResourceExhausted`，超限被拒返回 `Throttling.ServiceOverloaded`。
- **异步动态限流**：`happywan`、`happywan-prime` 按并发额度限流，超额任务排队（`PENDING` → `RUNNING`）；Prime 版额外享有每日更新的浮动并发。
- **静态限流**：其余模型固定 RPM/TPM，且可能按秒级 RPS=RPM/60、TPS=TPM/60 执行，短时爆发即使未超分钟上限也会被限流，通常一分钟内自动恢复。

档位示例（北京，`qwen4-max`）：月消费 ≤¥10 万为 500 万 TPM，¥10 万~¥100 万为 1000 万，>¥100 万为 2000 万。档位按自然月账单测算，每月 10 日通知、15 日生效至次月 15 日，只升不降。控制台「模型限额」页可查看当前档位与生效周期；额度不足可联系商务经理提额。

> **注意**：`qwen4-max` 在新加坡**国际**部署范围走动态档位（500 万/1000 万/2000 万 TPM），而**全球**部署范围在模型文档中为静态限流（RPM 30,000、TPM 500 万），两者不可混用；异步动态限流在 2026-12-08 至 12-15 灰度发布，期间数值以实际请求结果与控制台展示为准。

### 地域功能差异

批量推理、模型调优、应用开发、模型告警、高级监控并非全地域可用：批量推理与模型调优仅北京、新加坡支持；应用开发仅北京支持。新加坡的调优目前仅支持 SFT（高效训练与全参训练），DPO/CPT/RL/OPD、数据集挂载与模型压缩仅北京可用。

> **注意**：[地域和服务部署范围](../../raw/model-user-guide/get-started-with-models/regions.md) 的功能表标注新加坡支持批量推理，但同页说明与 `qwen4-max` 模型页均指出新加坡（全球部署模式）不支持批量推理；地域「支持」不代表每个模型都支持，落地前请以目标模型页的能力表为准。同页功能表将「传输安全」标为全地域支持，说明中却称新加坡全球部署不支持传输安全，存在冲突，合规场景请向官方确认。

### 常见错误与排障

按 HTTP 状态码快速定位（完整清单见 [错误码](../../raw/model-user-guide/get-started-with-models/error-code-start.md)）：

| 状态码 | 典型错误码 | 处理方向 |
| --- | --- | --- |
| 401 | `InvalidApiKey` / `invalid_api_key` | 检查 API Key 有效性，以及 Key、地域、Base URL 是否匹配 |
| 403 | `AccessDenied` / `Arrearage` | 检查权限、服务开通状态、同步/异步调用方式；欠费需充值 |
| 404 | `ModelNotFound` / `NotFound` | 检查模型名/部署名/资源 ID、模型在该地域是否可用、路径是否正确 |
| 429 | `Throttling.RateQuota` / `Throttling.AllocationQuota` | 降低频率、并发或 Token 用量；免费额度耗尽需处理额度 |
| 400 | `InvalidParameter` | 按错误消息校正参数、消息序列与请求体格式 |
| 5xx | `InternalError` / `ServiceUnavailable` | 修正输入或稍后重试 |
| 无响应 | 客户端连接错误 | 检查网络、代理与超时配置 |

排障建议：

1. 重试采用指数退避，设置最大重试次数与总耗时上限；参数/鉴权/额度类问题必须先修正再重试。
2. 创建资源或提交异步任务时若超时/断连，先用任务 ID 查询执行结果，避免重复创建；状态无法确认时停止自动重试并联系技术支持。
3. 记录 **Request ID**（UUID，位于响应 Header 或 Body）。未记录时可在「模型监控 → 日志」查询，但需主账号或授权子账号先开通推理日志，仅北京/新加坡/弗吉尼亚部分模型支持，数据有分钟级延迟且开通前的历史调用不可追溯。
4. 提交工单时提供状态码、错误码、错误消息、Request ID、发生时间与时区、地域、模型名、端点路径、SDK 版本、是否流式/异步；务必移除 API Key、Authorization 与 URL 签名参数并对业务数据脱敏。

### 计费提示

`qwen4-max` 北京地域输入 10 元/百万 Token、输出（思维链+回答）30 元/百万 Token，新用户 100 万 Token 免费额度（自开通/模型发布/申请通过较晚者起 90 天内有效）；Batch File 为 5 元 / 15 元。国际或特定地理边界部署（如新加坡国际、弗吉尼亚本地）单价更高（10.938 元 / 32.813 元），全球部署与北京同价。注意思考模式下思维链 Token 计入输出计费。

## 来源文档

- [选择模型](../../raw/model-user-guide/get-started-with-models/models.md) · [官网](https://help.aliyun.com/zh/model-studio/models)
- [开始使用](../../raw/model-user-guide/get-started-with-models.md) · [官网](https://help.aliyun.com/zh/model-studio/get-started-with-models)
- [模型服务概览](../../raw/model-user-guide/get-started-with-models/what-is-model-studio.md) · [官网](https://help.aliyun.com/zh/model-studio/what-is-model-studio)
- [错误码](../../raw/model-user-guide/get-started-with-models/error-code-start.md) · [官网](https://help.aliyun.com/zh/model-studio/error-code-start)
- [地域和服务部署范围](../../raw/model-user-guide/get-started-with-models/regions.md) · [官网](https://help.aliyun.com/zh/model-studio/regions)
- [限流](../../raw/model-user-guide/get-started-with-models/rate-limit.md) · [官网](https://help.aliyun.com/zh/model-studio/rate-limit)
- [qwen4-max（最新模型）](../../raw/model-user-guide/get-started-with-models/qwen4-max.md) · [官网](https://help.aliyun.com/zh/model-studio/qwen4-max)


