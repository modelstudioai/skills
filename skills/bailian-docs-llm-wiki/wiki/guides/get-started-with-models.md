# get started with models

百炼（Model Studio）提供文本、视觉、语音、全模态与向量模型的 API 服务，可通过 OpenAI、Anthropic 兼容接口或 DashScope 原生接口直接调用。开发者接入的标准路径是：确定地域与服务部署范围 → 获取该地域的 API Key 与接入域名 → 选择模型并调用。本页汇总入门所需的模型清单、关键参数、调用方式与限制，细节以 [开始使用](../../raw/model-user-guide/get-started-with-models.md) 下的各子文档为准。

## 1. 支持的模型与能力

按模态与任务类型选择模型，完整清单见 [选择模型](../../raw/model-user-guide/get-started-with-models/models.md)。

| 类别 | 典型模型 | 说明 |
| --- | --- | --- |
| 文本生成 | `qwen4-max`、`qwen3.7-plus`、`qwen3.8-flash`、`deepseek-v4-pro-0813`、`kimi-k3.1-pro`、`glm-5.4`、`MiniMax/MiniMax-M4` | 复杂推理/编程选 max，均衡选 plus，低成本低延迟选 flash |
| 视觉理解 | `qwen4-max`、`qwen3.7-plus`、`qwen3.8-omni-flash` | 图片/视频内容分析，输出文本或结构化结果 |
| 结构化决策 | `decision-model` | 一次前向完成分类、是非判断与评分，返回概率分布与置信度 |
| 图像/视频生成 | `qwen-image-3.0-pro`、`wan2.7-image-pro`、`happywan`、`happywan-prime` | 异步任务，按并发额度限流 |
| 3D / 世界模型 | `Tripo/Tripo-H3.1`、`happyoyster-1.0-adventure/directing/acting` | 部分能力为邀测 |
| 语音识别 | `qwen-audio-3.1-asr-flash`（非实时）、`-streaming`/`-message`（实时）、`-filetrans`（录音文件） | 按实时性与输入形态选型 |
| 语音合成/音频 | `qwen-audio-3.1-tts-plus`/`-flash`、`-understanding`、`-captioner`、`-tts-next` | 合成、音频理解、音频打标、场景音生成 |
| 语音转语音 | `qwen-audio-3.1-live`、`-realtime-plus`、`qwen3.8-omni-flash-realtime` | 端到端语音对话，无需自行串联 ASR+TTS |

旗舰模型 `qwen4-max` 的能力细节见 [qwen4-max（最新模型）](../../raw/model-user-guide/get-started-with-models/qwen4-max.md)：输入文本/图像/视频、输出文本；支持流式、深度思考、Function Calling 与并行工具调用、联网搜索、结构化输出（JSON Object / JSON Schema）、显式与隐式缓存、前缀补全；**不支持模型调优与模型部署**，批量推理仅华北2（北京）支持。

## 2. 接入准备：地域、域名与 API Key

参见 [地域和服务部署范围](../../raw/model-user-guide/get-started-with-models/regions.md)。

- **地域**决定接入点与数据存储位置（`cn-beijing`、`ap-southeast-1`、`eu-central-1`、`ap-northeast-1`、`cn-hongkong`、`us-east-1`）。
- **服务部署范围**决定推理执行位置，有合规要求时选特定地理边界（如欧盟、日本、美国），无要求时选全球（资源池更大）。海外地域通过**业务空间（Workspace）**选择部署范围，调用前需先创建业务空间。
- **接入域名**影响并发上限与超时。三类域名对比：

| 对比项 | 业务空间专属域名（推荐） | DashScope 域名 | 试用域名 |
| --- | --- | --- | --- |
| 格式 | `{WorkspaceId}.{region}.maas.aliyuncs.com` | `dashscope.aliyuncs.com`（北京） | `trial.{region}.maas.aliyuncs.com` |
| 鉴权范围 | 仅当前业务空间 | 所有业务空间 | 所有业务空间 |
| 请求超时 | 3600 秒 | 600 秒 | 600 秒 |
| 协议 | HTTP、SSE、WebSocket、WebRTC、AOQ | HTTP、SSE、WebSocket | HTTP、SSE |
| SLA | 99.9% | 99.9% | 不提供 |

**每个地域的接入域名、API Key 和模型列表不能跨地域混用**，否则会返回 401 `InvalidApiKey`。

迁移到业务空间专属域名只需替换 Base URL 中的域名，无需改业务逻辑：

- OpenAI 兼容：`https://dashscope.aliyuncs.com/compatible-mode/v1` → `https://llm-xxx.cn-beijing.maas.aliyuncs.com/compatible-mode/v1`
- DashScope：`.../api/v1` 同理替换
- Anthropic 兼容：`.../apps/anthropic` 同理替换

> **注意**：DashScope 域名自 2026 年 9 月 30 日起不再支持新特性，存量业务建议尽快迁移；试用域名不建议用于生产。

> **注意**：美国（弗吉尼亚）部署模式已升级，带 `-us` 后缀的模型需切换；但 [限流](../../raw/model-user-guide/get-started-with-models/rate-limit.md) 中仍列有 `happywan-prime-us`，接入前请以控制台该地域的可用模型列表为准。

## 3. 使用方式

[模型服务概览](../../raw/model-user-guide/get-started-with-models/what-is-model-studio.md) 提供 curl / Python / JavaScript / Java / Go / C# / Ruby 等语言的完整示例，支持三种协议：

| 协议 | 路径（业务空间专属域名下） | 入口方法 |
| --- | --- | --- |
| OpenAI Responses | `/compatible-mode/v1/responses` | `client.responses.create` |
| OpenAI Chat Completions | `/compatible-mode/v1/chat/completions` | `client.chat.completions.create` |
| Anthropic Messages | `/apps/anthropic/v1/messages` | `client.messages.create`（`max_tokens` 必填） |

最小可用示例（Python，OpenAI 兼容）：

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

要点：
- `{WorkspaceId}` 需替换为实际业务空间 ID（形如 `llm-xxx`），可在 API Key 创建弹窗或业务空间管理页复制 **API Host**。
- API Key 建议通过环境变量 `DASHSCOPE_API_KEY` 注入，不要硬编码。
- Anthropic SDK 的 `base_url` 只到 `/apps/anthropic`，不带 `/v1/messages`。

## 4. 关键参数

### 4.1 通用取值范围（越界会返回 400 InvalidParameter）

| 参数 | 合法范围 |
| --- | --- |
| `temperature` | `[0.0, 2.0)`，Float |
| `top_p` | `(0.0, 1.0]`，Float |
| `top_k` | `>= 0` |
| `repetition_penalty` | `> 0.0` |
| `presence_penalty` | `[-2.0, 2.0]` |
| `n` | `[1, 4]` |
| `seed`（DashScope） | `[0, 9223372036854775807]` |
| `max_tokens` | `[1, 模型最大输出 Token]` |
| 输入长度 | 不超过模型最大输入 Token（含历史消息） |

### 4.2 qwen4-max 上下文与默认值

| 项 | 值 |
| --- | --- |
| 上下文长度 | 1,000,000 |
| 最大输入 / 输出 | 991,808 / 131,072 |
| 思考模式下最大输入 / 输出 | 983,616 / 262,144 |
| 最大思维链长度 | 262,144 |

默认参数：`enable_thinking=true`、`preserve_thinking=true`、`reasoning_effort=high`、`thinking_budget=131072`、`top_k=20`、`repetition_penalty=1.0`；`temperature` 思考 1.0 / 非思考 0.7，`top_p` 思考 0.95 / 非思考 0.8，`presence_penalty` 思考 0.0 / 非思考 1.5。

思考强度参数名随协议不同：Chat Completions 与 DashScope 用 `reasoning_effort`，Responses 用 `reasoning.effort`，Anthropic Messages 用 `output_config.effort`；可选值 `low`/`high`/`xhigh`，默认 `high`（`minimal→low`、`medium→high`、`max→xhigh`）。

### 4.3 思考模式与流式的强约束

- 思考模式模型**非流式调用**会报 `parameter.enable_thinking must be set to false for non-streaming calls`：需显式设 `enable_thinking=false`，或改用流式。
- 开启思考时 `incremental_output` 必须为 `true`（部分模型仅支持增量流式输出）。
- 部分模型仅支持流式（`This model only support stream mode`）。
- `thinking_budget` 必须为正整数且不超过该模型最大思维链长度。
- 不支持联网搜索的模型传 `enable_search=true` 会报错。

> **注意**：`qwen4-max` 默认 `enable_thinking=true`，直接照抄概览中的非流式示例可能触发上述 400 错误；生产代码建议显式声明 `enable_thinking` 与 `stream`。

### 4.4 消息序列约束（工具调用）

- 带 `tool_calls` 的 assistant 消息之后，必须为**每个** `tool_call_id` 追加且仅追加一条对应的 `tool` 消息，然后才能发下一条 user 消息。
- 纯文本模型的 `content` 必须是字符串，不能传 `[{"type":"text",...}]` 数组。
- DashScope HTTP 协议下 `messages` 需放入 `input` 对象内。

## 5. 限流

限流按**主账号维度**合并计算（RAM 子账号、业务空间、API Key 共享额度），不同模型额度独立。三种形态：

| 形态 | 适用模型 | 特点 |
| --- | --- | --- |
| 同步动态限流（软限流） | 主流生成模型（`qwen4-max`、`qwen3.8-max`、`qwen3.8-flash`、`deepseek-v4-pro-0813`、`kimi-k3` 等） | TPM 随百炼月消费档位按月调整；资源充裕时实际可用 TPM 可超出限流值 |
| 异步动态限流 | `happywan`、`happywan-prime`、`happywan-prime-us` | 按并发额度限流，超额任务排队（PENDING → RUNNING）；Prime 版另有每日浮动并发 |
| 静态限流 | 其余模型与地域 | 固定 RPM/TPM，可能按 RPS=RPM/60、TPS=TPM/60 秒级执行，超限返回 429，通常 1 分钟内恢复 |

档位规则：按自然月账单测算，每月 10 日通知、15 日生效至次月 15 日，只升不降。以北京为例，`qwen4-max` 在等级1（≤¥10万）/等级2/等级3 的 TPM 分别为 500 万 / 1000 万 / 2000 万。控制台**模型限额**页可查看当前档位与生效周期；额度不足可联系商务经理提额。

软限流下的错误码区分：未超限被拒返回 `Throttling.ResourceExhausted`，超限后低优先级重试被拒返回 `Throttling.ServiceOverloaded`，报错文案为 `Too many requests.`；被拒请求未交付、不计费，稍后重试即可。

> **注意**：异步动态限流于 2026 年 12 月 8 日—15 日灰度发布，文档中的并发数值为规划值，实际以控制台与请求结果为准。

> **注意**：`qwen4-max` 在新加坡**国际**部署范围走动态限流档位，而**全球**部署范围为静态限流（RPM 30,000 / TPM 5,000,000）；同一模型在不同地域与部署范围的限流形态并不一致。

## 6. 常见错误与排查

详见 [错误码](../../raw/model-user-guide/get-started-with-models/error-code-start.md)。

| HTTP | 典型错误码 | 排查方向 |
| --- | --- | --- |
| 401 | `InvalidApiKey` / `invalid_api_key` | API Key 有效性，Key、地域、Base URL 是否匹配 |
| 403 | `AccessDenied` / `Arrearage` | 权限、服务开通状态、账号欠费 |
| 404 | `ModelNotFound` / `NotFound` | 模型名、部署名、资源 ID，模型在该地域是否可用，路径与调用方式 |
| 429 | `Throttling.RateQuota` / `Throttling.AllocationQuota` | 降低频率、并发或 Token 用量；免费额度耗尽 |
| 400 | `InvalidParameter` | 参数取值、JSON 格式、消息序列、流式约束 |
| 5xx | `InternalError` / `ServiceUnavailable` | 修正输入或稍后重试 |
| 无响应 | 客户端连接错误 | 网络连通性、代理、超时配置 |

排障建议：
1. 记录 **Request ID**（UUID，位于响应 Header 或 Body）；未记录时可在**模型监控 → 日志**查询（需先开通推理日志，仅北京/新加坡/弗吉尼亚部分模型支持，分钟级延迟且不可追溯开通前的记录）。
2. 重试用指数退避，设置最大重试次数与总耗时上限。
3. 创建资源/提交任务超时且状态不明时，**先查询任务 ID 的执行结果**再决定是否重提，避免重复计费。
4. 提交工单前对 API Key、Authorization、URL 签名参数与业务数据脱敏。

## 7. 限制与注意事项

- **地域功能差异**：批量推理、模型告警、模型调优、高级监控并非全地域可用；应用开发仅华北2（北京）支持。模型调优在新加坡仅支持 SFT，DPO/CPT/RL/OPD、数据集挂载与模型压缩仅北京可用。
- **部署范围差异**：同一地域内不同部署范围的能力也不同，例如新加坡全球部署模式不支持批量推理、传输安全与模型调优。

> **注意**：[地域和服务部署范围](../../raw/model-user-guide/get-started-with-models/regions.md) 的功能支持表标注新加坡"批量推理/传输安全/模型调优：支持"，但同页说明与 `qwen4-max` 模型页均标注新加坡批量推理不支持。以**具体模型 + 部署范围**的能力表为准。

- **模型下线**：`qwen4-max-preview` 已下线，原模型 ID 请求自动路由至 `qwen4-max` 并按其标准价计费，预览期限时折扣不再适用。
- **计费口径**：`qwen4-max` 北京输入 10 元 / 输出 30 元（每百万 Token，输出含思维链）；Batch File 为 5 元 / 15 元；海外本地部署范围（如新加坡国际、弗吉尼亚）单价更高（10.938 / 32.813）。新用户免费额度 100 万 Token，有效期 90 天。
- **长上下文陷阱**：控制台或 Chatbox 等客户端连续对话会携带全部历史，容易超出最大输入长度（`Range of input length should be [1, xxx]`），超限后需开启新对话或自行裁剪历史。
- **Batch API 不受限流限制**（如 `qwen3.8-max`），大批量离线任务优先走 Batch。

## 来源文档

- [模型服务概览](../../raw/model-user-guide/get-started-with-models/what-is-model-studio.md) · [官网](https://help.aliyun.com/zh/model-studio/what-is-model-studio)
- [选择模型](../../raw/model-user-guide/get-started-with-models/models.md) · [官网](https://help.aliyun.com/zh/model-studio/models)
- [开始使用](../../raw/model-user-guide/get-started-with-models.md) · [官网](https://help.aliyun.com/zh/model-studio/get-started-with-models)
- [地域和服务部署范围](../../raw/model-user-guide/get-started-with-models/regions.md) · [官网](https://help.aliyun.com/zh/model-studio/regions)
- [错误码](../../raw/model-user-guide/get-started-with-models/error-code-start.md) · [官网](https://help.aliyun.com/zh/model-studio/error-code-start)
- [限流](../../raw/model-user-guide/get-started-with-models/rate-limit.md) · [官网](https://help.aliyun.com/zh/model-studio/rate-limit)
- [qwen4-max（最新模型）](../../raw/model-user-guide/get-started-with-models/qwen4-max.md) · [官网](https://help.aliyun.com/zh/model-studio/qwen4-max)


