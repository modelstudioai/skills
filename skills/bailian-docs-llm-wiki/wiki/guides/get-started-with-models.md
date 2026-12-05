# get started with models

百炼模型服务提供文本、视觉、语音、全模态与向量模型的统一 API，兼容 OpenAI（Chat Completions / Responses）与 Anthropic Messages 协议。本文汇总开发者接入所需的核心信息：可用模型与能力、关键参数、调用方式、地域与域名选择，以及限流和常见错误处理。完整入口索引见 [开始使用](../../raw/model-user-guide/get-started-with-models.md)。

## 1. 支持的模型与功能

按模态划分的主要类别（详见 [选择模型](../../raw/model-user-guide/get-started-with-models/models.md)）：

| 类别 | 能力 | 代表模型 |
| --- | --- | --- |
| 文本生成 | 对话、推理、编程、工具调用 | `qwen4-max`、`qwen3.7-plus`、`qwen3.8-flash`、`deepseek-v4-pro-0813`、`kimi-k3`、`glm-5.3`、`MiniMax/MiniMax-M4` |
| 视觉理解 | 图片/视频内容分析，返回文本或结构化结果 | `qwen4-max`、`qwen3.7-plus`、`qwen3.8-omni-flash` |
| 决策模型 | 一次前向完成分类、是非判断与评分，返回概率分布与置信度 | `decision-model` |
| 图像与视频生成 | 文生图/视频、图生视频、视频编辑 | `qwen-image-3.0-pro`、`wan2.7-image-pro`、`wan3.0-video`、`happyhorse-1.1-t2v/i2v/r2v` |
| 3D 生成 | 文生 3D、图生 3D | `Tripo/Tripo-H3.1`、`Tripo/Tripo-P1.0` |
| 世界模型 | 世界探索、实时导演、角色演绎（部分邀测） | `happyoyster-1.0-adventure/directing/acting` |
| 语音识别 | 实时流式、非实时、录音文件转写 | `qwen-audio-3.1-asr-flash-streaming`、`...-filetrans` |
| 语音合成 / 音频生成 | TTS、场景声音生成、音频打标 | `qwen-audio-3.1-tts-plus/flash/next`、`qwen-audio-3.1-captioner` |
| 语音转语音 | 端到端双工语音对话，无需分别调 ASR/TTS | `qwen-audio-3.1-live`、`qwen3.8-omni-flash-realtime` |
| 向量与重排序 | 文本/图文向量化 + rerank | `qwen3.7-text-embedding-flash` 等 |

### 旗舰模型 qwen4-max

[qwen4-max（最新模型）](../../raw/model-user-guide/get-started-with-models/qwen4-max.md) 为 MoE 架构多模态模型，输入支持文本、图像、视频，输出文本。支持深度思考、并行工具调用、Function Calling、联网搜索、前缀补全、结构化输出（JSON Object / JSON Schema）、显式与隐式缓存、思维链摘要与加密。不支持模型调优与独立部署；批量推理仅华北2（北京）支持。

上下文与长度限制：

| 项 | Token |
| --- | --- |
| 上下文长度 | 1,000,000 |
| 最大输入 / 输出（非思考） | 991,808 / 131,072 |
| 最大输入 / 输出（思考模式） | 983,616 / 262,144 |
| 最大思维链长度 | 262,144 |

> **注意**：`qwen4-max-preview` 已下线，原模型 ID 请求自动路由至 `qwen4-max` 并按标准价格计费，预览期限时折扣不再适用。存量代码建议直接改为 `qwen4-max`。

## 2. 关键参数

以 qwen4-max 为例的默认值（其他模型请查各自模型页）：

| 参数 | 默认值 | 取值约束 |
| --- | --- | --- |
| `enable_thinking` | `true` | 非流式调用必须设为 `false` |
| `reasoning_effort` | `high` | `low` / `high` / `xhigh` |
| `thinking_budget` | 131072 | 正整数且 ≤ 最大思维链长度 |
| `max_completion_tokens` | 262144（思考）/ 131072（非思考） | — |
| `temperature` | 1.0（思考）/ 0.7（非思考） | `[0.0, 2.0)` |
| `top_p` | 0.95（思考）/ 0.8（非思考） | `(0.0, 1.0]` |
| `top_k` | 20 | ≥ 0 |
| `presence_penalty` | 0.0（思考）/ 1.5（非思考） | `[-2.0, 2.0]` |
| `repetition_penalty` | 1.0 | > 0 |
| `n` | 1 | `[1, 4]` |
| `seed` | — | DashScope 协议下 `[0, 9223372036854775807]` |

思考强度在不同协议中的参数名与映射：

- OpenAI Chat Completions / DashScope：`reasoning_effort`
- OpenAI Responses：`reasoning.effort`
- Anthropic Messages：`output_config.effort`
- 兼容映射：`minimal → low`、`medium → high`、`max → xhigh`

开启思考模式时必须使用流式输出，且 `incremental_output=true`（DashScope 协议）。

## 3. 使用方式

### 3.1 前置准备

1. 在目标地域控制台创建 API Key，写入环境变量 `DASHSCOPE_API_KEY`。
2. 获取业务空间专属域名（API Key 创建弹窗或业务空间管理页的 **API Host**）。
3. 确认目标模型在该地域可用——各地域的 API Key、域名与模型列表**不能跨地域混用**。

### 3.2 三种协议端点

以华北2（北京）、`{WorkspaceId}` 为业务空间 ID 为例：

| 协议 | Base URL / 端点 |
| --- | --- |
| OpenAI Chat Completions | `https://{WorkspaceId}.cn-beijing.maas.aliyuncs.com/compatible-mode/v1/chat/completions` |
| OpenAI Responses | `https://{WorkspaceId}.cn-beijing.maas.aliyuncs.com/compatible-mode/v1/responses` |
| Anthropic Messages | `https://{WorkspaceId}.cn-beijing.maas.aliyuncs.com/apps/anthropic/v1/messages` |
| DashScope 原生 | `https://{WorkspaceId}.cn-beijing.maas.aliyuncs.com/api/v1` |

### 3.3 最小示例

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

官方 SDK 覆盖 curl、Python、JavaScript/TypeScript、Java、Go、C#、Ruby（Anthropic 协议另含 PHP），完整示例见 [模型服务概览](../../raw/model-user-guide/get-started-with-models/what-is-model-studio.md)。

### 3.4 地域与接入域名

地域决定接入点与数据存储位置，服务部署范围决定推理执行位置（有合规要求选特定地理边界，无要求选全球以获得更大资源池）。可用地域：华北2（北京）`cn-beijing`、新加坡 `ap-southeast-1`、德国（法兰克福）`eu-central-1`、日本（东京）`ap-northeast-1`、中国香港 `cn-hongkong`、美国（弗吉尼亚）`us-east-1`。

三类域名对比（详见 [地域和服务部署范围](../../raw/model-user-guide/get-started-with-models/regions.md)）：

| 对比项 | 业务空间专属（推荐） | DashScope | 试用 |
| --- | --- | --- | --- |
| 格式 | `{WorkspaceId}.{region}.maas.aliyuncs.com` | `dashscope.aliyuncs.com` 等 | `trial.{region}.maas.aliyuncs.com` |
| 鉴权范围 | 仅当前业务空间 | 所有业务空间 | 所有业务空间 |
| 请求超时 | 3600 秒 | 600 秒 | 600 秒 |
| 协议 | HTTP/SSE/WebSocket/WebRTC/AOQ | HTTP/SSE/WebSocket | HTTP/SSE |
| SLA | 99.9% | 99.9% | 无 |

迁移只需替换 Base URL 中的域名，无需改业务逻辑代码。

> **注意**：DashScope 域名自 2026 年 9 月 30 日起不再支持新特性，生产环境应迁移至业务空间专属域名。美国（弗吉尼亚）地域部署模式已升级，使用带 `-us` 后缀模型 ID 的应用需尽快切换。

功能地域差异要点：批量推理、模型告警、应用开发仅部分地域支持（应用开发仅华北2北京）；模型调优在新加坡仅支持 SFT，DPO/CPT/RL/OPD、数据集挂载与模型压缩仅华北2（北京）可用。

## 4. 限流

限流按**主账号维度**合并计算，账号下所有 RAM 子账号、业务空间与 API Key 共享额度；不同模型额度相互独立。规则详见 [限流](../../raw/model-user-guide/get-started-with-models/rate-limit.md)。

- **动态限流（软限流）**：主流生成模型（如 `qwen4-max`、`qwen3.8-flash`、`deepseek-v4-pro-0813`、`kimi-k3`）的 TPM 随百炼月消费档位按月调整。达到限流值不会立即拒绝，资源充裕时实际可用 TPM 可高于标称值。档位按自然月账单测算，每月 10 日通知、15 日生效至次月 15 日，只升不降。
- **静态限流**：其余模型固定 RPM/TPM，且可能按秒级 RPS（RPM/60）、TPS（TPM/60）执行，短时爆发即使未超分钟上限也会被拒；超限返回 429，通常一分钟内恢复。

qwen4-max 在华北2（北京）与新加坡的 TPM 档位：等级1（月消费 ≤¥10万）500 万、等级2（¥10万~¥100万）1000 万、等级3（>¥100万）2000 万。美国（弗吉尼亚）为静态限流：全球部署范围 30,000 RPM / 5,000,000 TPM，弗吉尼亚部署范围 15,000 RPM / 3,000,000 TPM。

错误码区分：未超限流值却被拒返回 `Throttling.ResourceExhausted`（平台侧资源状况，被拒请求不计费，稍后重试）；超出限流值的请求以较低优先级继续尝试，被拒返回 `Throttling.ServiceOverloaded`。

> **注意**：[限流](../../raw/model-user-guide/get-started-with-models/rate-limit.md) 正文举例的动态限流模型写作 `qwen3.8-max`，而 [选择模型](../../raw/model-user-guide/get-started-with-models/models.md) 推荐位展示的是 `qwen3.7-plus` / `qwen3.8-flash`，两处模型清单不完全一致。实际可用模型与限额请以控制台「模型限额」页和模型市场为准。

Batch API 调用部分模型（如 `qwen3.8-max`、`qwen3.8-flash`、`qwen3.7-max`）不受限流限制，适合离线大批量任务。若 TPM 无法满足业务需求，可联系商务经理申请提额。

## 5. 常见错误与注意事项

排障入口见 [错误码](../../raw/model-user-guide/get-started-with-models/error-code-start.md)。

| HTTP | 典型错误码 | 处理方向 |
| --- | --- | --- |
| 401 | `InvalidApiKey` / `invalid_api_key` | 检查 API Key 有效性，以及 Key、地域、Base URL 三者是否匹配 |
| 403 | `AccessDenied` / `Arrearage` | 检查权限、服务开通状态、账户欠费 |
| 404 | `ModelNotFound` / `NotFound` | 检查模型名、该地域是否提供该模型、请求路径与同步/异步调用方式 |
| 429 | `Throttling.RateQuota` / `Throttling.AllocationQuota` | 降低频率、并发或单位时间 Token 用量；免费额度耗尽需充值 |
| 400 | `InvalidParameter` | 按错误消息核对参数范围与请求体格式 |
| 5xx | `InternalError` / `ServiceUnavailable` | 修正输入或稍后重试 |

高频参数类报错：

- `enable_thinking must be set to false for non-streaming calls`：思考模式必须走流式，或关闭思考。
- `The incremental_output parameter must be "true" when enable_thinking is true`：思考模式仅支持增量流式输出。
- `Range of input length should be [1, xxx]`：输入超长。使用 Chatbox 等客户端连续对话时会附带全部历史，容易超限，需开新会话。
- `messages with role "tool" must be a response to a preceeding message with "tool_calls"`：工具调用需先把首轮 assistant 消息（含 `tool_calls`）加入 `messages`，再为每个 `tool_call_id` 追加一条对应的 tool 消息，之后才能发下一条 user 消息。
- `input content must be a string`：纯文本模型不接受数组形式的 `content`。

工程实践建议：

- 重试采用指数退避，设置最大重试次数与总耗时上限；参数/鉴权/权限类错误不要盲目重试。
- 创建资源或提交异步任务时若超时断连，先用任务 ID 查询执行结果，避免重复提交。
- 记录响应 Header/Body 中的 Request ID（UUID）便于排障；也可在「模型监控 → 日志」查询，但需先开通推理日志，且仅部分地域模型支持、存在分钟级延迟、开通前记录不可追溯。
- 提交工单前移除 API Key、Authorization 与 URL 签名参数，并对业务数据脱敏。

## 来源文档

- [开始使用](../../raw/model-user-guide/get-started-with-models.md) · [官网](https://help.aliyun.com/zh/model-studio/get-started-with-models)
- [选择模型](../../raw/model-user-guide/get-started-with-models/models.md) · [官网](https://help.aliyun.com/zh/model-studio/models)
- [模型服务概览](../../raw/model-user-guide/get-started-with-models/what-is-model-studio.md) · [官网](https://help.aliyun.com/zh/model-studio/what-is-model-studio)
- [限流](../../raw/model-user-guide/get-started-with-models/rate-limit.md) · [官网](https://help.aliyun.com/zh/model-studio/rate-limit)
- [地域和服务部署范围](../../raw/model-user-guide/get-started-with-models/regions.md) · [官网](https://help.aliyun.com/zh/model-studio/regions)
- [错误码](../../raw/model-user-guide/get-started-with-models/error-code-start.md) · [官网](https://help.aliyun.com/zh/model-studio/error-code-start)
- [qwen4-max（最新模型）](../../raw/model-user-guide/get-started-with-models/qwen4-max.md) · [官网](https://help.aliyun.com/zh/model-studio/qwen4-max)


