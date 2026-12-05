# get started with models

百炼提供千问系列及第三方模型的统一 API 服务，覆盖文本生成、视觉理解、图像/视频生成、语音与向量等模态，兼容 OpenAI（Chat Completions / Responses）与 Anthropic Messages 协议。本文汇总开发者接入所需的核心信息：模型选型、地域与域名、关键参数、限流规则与常见错误处理。完整入口索引见 [开始使用](../../raw/model-user-guide/get-started-with-models.md)。

## 1. 支持的模型与能力

按模态分类的主要模型（详见 [选择模型](../../raw/model-user-guide/get-started-with-models/models.md)）：

| 类别 | 代表模型 | 说明 |
| --- | --- | --- |
| 文本生成 | `qwen4-max`、`qwen3.7-plus`、`qwen3.8-flash`、`deepseek-v4-pro-0813`、`deepseek-v4.1-flash`、`kimi-k3`、`glm-5.3`、`MiniMax-M4` | max 面向复杂推理与编程，plus 均衡，flash 低成本高吞吐 |
| 视觉理解 | `qwen4-max`、`qwen3.7-plus`、`qwen3.8-omni-flash`、`kimi/kimi-k3` | 输入图片/视频，输出文本或结构化结果 |
| 决策模型 | `decision-model` | 一次前向完成分类、是非判断与评分，返回概率分布与置信度 |
| 图像/视频生成 | `qwen-image-3.0-pro`、`wan2.7-image-pro`、`wan3.0-video`、`happyhorse-1.1-t2v/i2v/r2v` | 文生图、文生视频、图生视频、视频编辑 |
| 3D 生成 | `Tripo/Tripo-H3.1`、`Tripo/Tripo-P1.0` | 文生 3D、图生 3D |
| 世界模型 | `happyoyster-1.0-adventure/directing/acting` | 实时交互；`acting` 为邀测 |
| 语音识别 | `qwen-audio-3.1-asr-flash-message/streaming/flash/filetrans` | 实时与非实时转写 |
| 语音合成/音频生成 | `qwen-audio-3.1-tts-plus/flash/next`、`qwen-audio-3.1-captioner` | TTS、场景声音生成、音频打标 |
| 语音转语音 | `qwen-audio-3.1-live`、`qwen-audio-3.1-realtime-plus/flash`、`qwen3.5-omni-plus` | 端到端语音对话，无需分别调用 ASR/TTS |
| 向量与重排序 | `qwen3.7-text-embedding-flash` 等 | 文本/图文向量化，配合 rerank 提升检索精度 |

### 旗舰模型 qwen4-max

[qwen4-max（最新模型）](../../raw/model-user-guide/get-started-with-models/qwen4-max.md) 采用 MoE 架构，输入支持文本、图像、视频，输出文本。支持深度思考、Function Calling（含并行工具调用）、联网搜索、前缀补全、结构化输出（JSON Object / JSON Schema）、显式与隐式缓存、思维链摘要与加密。**不支持模型调优与模型部署**。

上下文与长度限制：

| 参数 | Token 数 |
| --- | --- |
| 上下文长度 | 1,000,000 |
| 最大输入 / 输出（非思考） | 991,808 / 131,072 |
| 最大输入 / 输出（思考模式） | 983,616 / 262,144 |
| 最大思维链长度 | 262,144 |

> **注意**：`qwen4-max-preview` 已下线，原模型 ID 的请求自动路由至 `qwen4-max` 并按标准价格计费，预览期限时折扣不再适用。存量代码建议直接改为 `qwen4-max`。

## 2. 快速调用

### 前置准备

1. 在对应地域控制台创建 API Key，写入环境变量 `DASHSCOPE_API_KEY`。
2. 确定地域与服务部署范围，获取业务空间专属域名（API Key 创建弹窗或业务空间管理页的 **API Host**）。
3. 选择协议与 Base URL（以华北2北京为例，`{WorkspaceId}` 替换为业务空间 ID）：

| 协议 | Base URL |
| --- | --- |
| OpenAI Chat Completions / Responses | `https://{WorkspaceId}.cn-beijing.maas.aliyuncs.com/compatible-mode/v1` |
| Anthropic Messages | `https://{WorkspaceId}.cn-beijing.maas.aliyuncs.com/apps/anthropic` |
| DashScope 原生 | `https://{WorkspaceId}.cn-beijing.maas.aliyuncs.com/api/v1` |

### 示例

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

Responses 接口使用 `input` 字段替代 `messages`，读取 `response.output_text`；Anthropic Messages 必须传 `max_tokens`。多语言 SDK 示例（Java / Go / C# / Ruby / PHP）见 [模型服务概览](../../raw/model-user-guide/get-started-with-models/what-is-model-studio.md)。

## 3. 关键参数

### 通用采样参数取值范围

| 参数 | 合法范围 |
| --- | --- |
| `temperature` | `[0.0, 2.0)` |
| `top_p` | `(0.0, 1.0]` |
| `top_k` | `>= 0` |
| `repetition_penalty` | `> 0.0` |
| `presence_penalty` | `[-2.0, 2.0]` |
| `n` | `[1, 4]` |
| `seed`（DashScope） | `[0, 9223372036854775807]` |
| `max_tokens` | `[1, 模型最大输出 Token 数]` |

### qwen4-max 默认值与思考控制

默认 `enable_thinking=true`、`preserve_thinking=true`、`reasoning_effort=high`、`thinking_budget=131072`；`temperature` 思考模式 1.0 / 非思考 0.7，`top_p` 0.95 / 0.8，`presence_penalty` 0.0 / 1.5。

思考强度参数名随协议不同，可选值均为 `low` / `high` / `xhigh`：

| 协议 | 参数 | 兼容映射 |
| --- | --- | --- |
| OpenAI Chat Completions / DashScope | `reasoning_effort` | `minimal`→`low`，`medium`→`high`，`max`→`xhigh` |
| OpenAI Responses | `reasoning.effort` | 同上 |
| Anthropic Messages | `output_config.effort` | `medium`→`high`，`max`→`xhigh` |

约束：思考模式仅支持流式 + 增量输出，即 `enable_thinking=true` 时必须 `stream=true` 且 `incremental_output=true`；非流式调用需显式设置 `enable_thinking=false`。`thinking_budget` 须为正整数且不超过模型最大思维链长度。

## 4. 地域、域名与功能差异

根据 [地域和服务部署范围](../../raw/model-user-guide/get-started-with-models/regions.md)：**地域**决定接入点与数据存储位置，**服务部署范围**决定推理执行位置（有合规要求选特定地理边界，否则选全球以获取更大资源池）。各地域的域名、API Key 与模型列表**不可跨地域混用**。

| 地域 | 地域 ID | 业务空间专属域名 |
| --- | --- | --- |
| 华北2（北京） | `cn-beijing` | `{WorkspaceId}.cn-beijing.maas.aliyuncs.com` |
| 新加坡 | `ap-southeast-1` | `{WorkspaceId}.ap-southeast-1.maas.aliyuncs.com` |
| 美国（弗吉尼亚） | `us-east-1` | `{WorkspaceId}.us-east-1.maas.aliyuncs.com` |
| 德国（法兰克福） | `eu-central-1` | `{WorkspaceId}.eu-central-1.maas.aliyuncs.com` |
| 日本（东京） | `ap-northeast-1` | `{WorkspaceId}.ap-northeast-1.maas.aliyuncs.com` |
| 中国香港 | `cn-hongkong` | `{WorkspaceId}.cn-hongkong.maas.aliyuncs.com` |

三种域名对比（生产环境推荐业务空间专属域名）：

| 对比项 | 业务空间专属（推荐） | DashScope | 试用域名 |
| --- | --- | --- | --- |
| 请求超时 | 3600 秒 | 600 秒 | 600 秒 |
| 协议 | HTTP/SSE/WebSocket/WebRTC/AOQ | HTTP/SSE/WebSocket | HTTP/SSE |
| 鉴权范围 | 仅当前业务空间 | 所有业务空间 | 所有业务空间 |
| RPM | 按模型区分 | 按模型区分 | 1000（主账号维度） |
| SLA | 99.9% | 99.9% | 无 |

迁移只需替换 Base URL 中的域名，无需改动业务逻辑。

> **注意**：DashScope 域名（`dashscope.aliyuncs.com`）自 2026 年 9 月 30 日起不再支持新特性，存量业务应尽快迁移至业务空间专属域名。此外，美国（弗吉尼亚）地域部署模式已升级，使用带 `-us` 后缀模型 ID 的调用需按升级公告切换。

功能可用性差异（易踩坑项）：批量推理、模型告警、模型监控（高级）仅北京与新加坡支持；应用开发仅北京支持；模型调优在北京与新加坡支持，但新加坡仅支持 SFT，DPO/CPT/RL/OPD、数据集挂载与模型压缩仅北京可用。

> **注意**：`qwen4-max` 的能力表标注北京支持批量推理、新加坡不支持，与上表"新加坡支持批量推理"并不冲突——地域级功能开关与单模型支持情况需同时满足，接入前请以目标模型的详情页为准。

## 5. 限流

参见 [限流](../../raw/model-user-guide/get-started-with-models/rate-limit.md)。核心规则：

- **账号级别合并**：按主账号维度计算，其下所有 RAM 子账号、业务空间、API Key 的调用量合并；不同模型额度独立。可为业务空间单独设置限流值，未设置则共享账号配额。
- **动态限流（软限流）**：主流生成模型（`qwen4-max`、`qwen3.8-max`、`qwen3.8-flash`、`deepseek-v4-pro-0813`、`kimi-k3` 等）的 TPM 按百炼平台**上一自然月消费金额**分档，每月 10 日通知、15 日生效至次月 15 日，只升不降。达到限流值不会立即拒绝，资源充裕时实际 TPM 可超出该值。
- **静态限流**：其余模型固定 RPM/TPM，且可能按秒级 RPS（RPM/60）、TPS（TPM/60）执行，短时突发即使未超分钟上限也会被拒；通常一分钟内自动恢复。

qwen4-max 北京/新加坡 TPM 档位：等级1（≤¥10万）500 万 → 等级2（¥10万~¥100万）1000 万 → 等级3（>¥100万）2000 万。其他地域为静态限流，如美国（弗吉尼亚）全球范围 RPM 30,000 / TPM 500 万，弗吉尼亚范围 RPM 15,000 / TPM 300 万。

错误码区分：未超限流值却被拒返回 `Throttling.ResourceExhausted`（平台侧资源状况，被拒请求未交付、不计费）；超出限流值的请求以低优先级继续尝试，被拒返回 `Throttling.ServiceOverloaded`。两者均应稍后重试。

部分模型（如 `qwen3.8-max`、`qwen3.8-flash`、`qwen3.7-max`）通过 Batch API 调用不受限流限制。额度可在控制台**模型限额**页查看；不足时联系商务经理提额。

## 6. 错误处理与注意事项

按 [错误码](../../raw/model-user-guide/get-started-with-models/error-code-start.md) 的快速排障路径定位问题：

| HTTP | 典型错误码 | 处理方向 |
| --- | --- | --- |
| 401 | `InvalidApiKey` / `invalid_api_key` | 检查 API Key 有效性，以及 Key、地域、Base URL 三者是否匹配 |
| 403 | `AccessDenied` / `Arrearage` | 检查权限、服务开通状态、账户欠费 |
| 404 | `ModelNotFound` / `NotFound` | 检查模型名/部署名、模型在该地域是否可用、请求路径与调用方式 |
| 429 | `Throttling.*` / `insufficient_quota` | 降低频率、并发或单位时间 Token 用量；免费额度耗尽需充值 |
| 400 | `InvalidParameter` | 按错误消息修正参数、消息序列或 JSON 格式 |
| 5xx | `InternalError` / `ServiceUnavailable` | 修正输入或稍后重试 |

高频参数类错误：

- 思考模式非流式调用 → 设 `enable_thinking=false` 或改用流式。
- `incremental_output` 未设为 `true`（思考模式或仅支持增量输出的模型）。
- 输入超长 `Range of input length should be [1, xxx]` → 控制 messages Token 数；客户端连续对话会附带历史，超限后开新会话。
- 工具调用消息序列错误 → 带 `tool_calls` 的 assistant 消息必须先入队，随后每个 `tool_call_id` 都要有且仅有一条对应的 tool 消息，之后才能追加 user 消息。
- 纯文本模型的 `content` 必须是字符串，不能是数组结构。

工程实践建议：

1. 重试采用指数退避，设置最大重试次数与总耗时上限，达上限即停止。
2. 创建资源/提交任务超时且状态不明时，先用任务 ID 查询结果再决定是否重提，避免重复执行。
3. 记录响应 Header/Body 中的 **Request ID**（UUID）；未记录可在模型监控日志页查询（需先开通推理日志，仅部分地域与模型支持，数据有分钟级延迟且不可追溯开通前的记录）。
4. 提交工单前移除 API Key、Authorization 与 URL 签名参数，并对业务数据脱敏。

## 来源文档

- [开始使用](../../raw/model-user-guide/get-started-with-models.md) · [官网](https://help.aliyun.com/zh/model-studio/get-started-with-models)
- [选择模型](../../raw/model-user-guide/get-started-with-models/models.md) · [官网](https://help.aliyun.com/zh/model-studio/models)
- [模型服务概览](../../raw/model-user-guide/get-started-with-models/what-is-model-studio.md) · [官网](https://help.aliyun.com/zh/model-studio/what-is-model-studio)
- [限流](../../raw/model-user-guide/get-started-with-models/rate-limit.md) · [官网](https://help.aliyun.com/zh/model-studio/rate-limit)
- [地域和服务部署范围](../../raw/model-user-guide/get-started-with-models/regions.md) · [官网](https://help.aliyun.com/zh/model-studio/regions)
- [错误码](../../raw/model-user-guide/get-started-with-models/error-code-start.md) · [官网](https://help.aliyun.com/zh/model-studio/error-code-start)
- [qwen4-max（最新模型）](../../raw/model-user-guide/get-started-with-models/qwen4-max.md) · [官网](https://help.aliyun.com/zh/model-studio/qwen4-max)


