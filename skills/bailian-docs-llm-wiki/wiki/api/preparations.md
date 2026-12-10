# preparations

调用百炼模型 API 前的准备工作包括三件事：获取并配置 API Key、选择与 Key 匹配的 Base URL、安装对应语言的 SDK。本页汇总这三步的关键参数、配额限制与常见排障入口，并说明 DashScope Python SDK 1.x 与 2.0 的差异，供开发者快速完成接入。完整入口索引见 [使用 API](../../raw/model-api-reference/preparations.md)。

## 准备流程

1. 在目标地域的控制台创建 API Key（`sk-` 前缀），并保存到环境变量。
2. 按计费方案与地域选择 Base URL（OpenAI 兼容 / Anthropic 兼容 / DashScope 原生）。
3. 安装 SDK（DashScope 官方 SDK 或 OpenAI 官方 SDK）。
4. 发起首次调用，失败时按错误码排查。

## 获取与配置 API Key

详见 [获取与配置 API Key](../../raw/model-api-reference/preparations/get-api-key.md)。

**创建要点**

- 每个地域有独立的接入域名、API Key 和模型列表，**不能跨地域混用**。
- 创建时需选择：归属账号（主账号或 RAM 用户）、归属业务空间、权限（全部 / 自定义）。
- 创建需超级管理员或业务空间管理员角色；无法创建时联系管理员。
- 新版 API Key **仅在创建成功时完整显示一次**，关闭弹窗后只能看到脱敏值，未保存只能重置或重建。
- 可通过 ModelStudio OpenAPI（`CreateApiKey`、`ListApiKeys`）自动化管理，需 AccessKey 及 `AliyunBailianFullAccess` 或含 `modelstudio:CreateApiKey` 的自定义策略。

**配置到环境变量**（推荐，避免硬编码）

```bash
# Linux / macOS 临时生效
export DASHSCOPE_API_KEY='<YOUR_API_KEY>'

# Linux 永久生效
echo "export DASHSCOPE_API_KEY='<YOUR_API_KEY>'" >> ~/.bashrc && source ~/.bashrc
```

```powershell
# Windows PowerShell（当前用户永久）
[Environment]::SetEnvironmentVariable("DASHSCOPE_API_KEY", "<YOUR_API_KEY>", [EnvironmentVariableTarget]::User)
```

Windows 也可用 `setx`（CMD 永久）或系统属性界面配置；配置后需重启已打开的终端 / IDE 才生效。后台服务场景建议用 systemd 的 `EnvironmentFile` 加载密钥文件，并将文件权限设为 `600`。

> **注意**：不要在浏览器、移动应用等客户端或不可信环境中使用长期有效的 API Key，改用临时 API Key（最长 1800 秒）。

**权限模型**

- API Key 默认可调用其归属业务空间已授权的全部模型，无需按文生文 / 文生图 / 语音等分别建 Key。
- 自定义权限可限制 IP 白名单与可访问模型范围。
- 调优后的模型只能用其所在业务空间的 API Key 调用。
- 调用失败先查业务空间模型授权，再查该 Key 的模型范围与 IP 白名单。

## Base URL 选择

Base URL 必须与**同一计费方案、同一地域**的 API Key 配套，否则返回 401。完整域名表见 [Base URL总览](../../raw/model-api-reference/preparations/base-url.md)。

| 方案 | 域名形态（北京为例） | 适用场景 |
| --- | --- | --- |
| DashScope 共享域名 | `https://dashscope.aliyuncs.com/compatible-mode/v1` | 存量调用，支持跨业务空间 Key |
| 业务空间专属域名 | `https://{WorkspaceId}.cn-beijing.maas.aliyuncs.com/compatible-mode/v1` | 生产推荐，更高吞吐、更低时延、空间级流量隔离；仅限本空间 Key |
| 试用域名 | `https://trial.cn-beijing.maas.aliyuncs.com/compatible-mode/v1` | 临时验证，限流值较小 |
| Token Plan | `https://token-plan.cn-beijing.maas.aliyuncs.com/compatible-mode/v1` | 仅 Claude Code / Codex 等工具交互式使用 |
| Coding Plan | `https://coding.dashscope.aliyuncs.com/v1` | 仅 AI 编码工具交互式使用 |

路径规则：

- OpenAI 兼容：`/compatible-mode/v1`
- Anthropic 兼容：`/apps/anthropic`
- DashScope 原生：把域名后的路径替换为 `/api/v1`

> **注意**：Token Plan 与 Coding Plan 的 Base URL **不能用于后端服务**，且必须使用各自订阅页面的专属 API Key，与普通按量付费 Key 不通用。

> **注意**：[获取与配置 API Key](../../raw/model-api-reference/preparations/get-api-key.md) 中第三方工具示例仍以 DashScope 共享域名 `dashscope.aliyuncs.com` 为准，而 [Base URL总览](../../raw/model-api-reference/preparations/base-url.md) 已建议生产环境迁移至业务空间专属域名。新接入优先使用专属域名。

## 安装 SDK

详见 [安装SDK](../../raw/model-api-reference/preparations/install-sdk.md)。可选 DashScope 官方 SDK（Python / Java）或 OpenAI 官方 SDK（Python / Node.js / Java / Go，走 [OpenAI 兼容接口](../concepts/openai-compatible-api.md)）。

| 语言 | SDK | 安装命令 / 依赖 | 环境要求 |
| --- | --- | --- | --- |
| Python | OpenAI | `pip install -U openai` | Python ≥ 3.9 |
| Python | DashScope | `pip install -U "dashscope>=2.0.1"` | Python ≥ 3.9 |
| Java | DashScope | `com.alibaba:dashscope-sdk-java` | — |
| Java | OpenAI | `com.openai:openai-java`（推荐 3.5.0） | Java 8+ |
| Node.js | OpenAI | `npm install --save openai` | — |
| Go | OpenAI | `go get github.com/openai/openai-go/v3` | Go 1.22+ |

国内网络安装失败时可切换镜像：`npm config set registry https://registry.npmmirror.com/`、`go env -w GOPROXY=https://mirrors.aliyun.com/goproxy/,direct`。

Realtime API 的实时语音 / 多模态模型需使用 AOQ SDK，不在上表范围内。

## SDK 版本与迁移

- 文档 Python 示例均基于 **DashScope Python SDK 2.0**（≥ 2.0.1）。1.x 与 2.0 在同一个 `dashscope` 包内并存，存量代码可逐步迁移。
- 1.x 已进入冻结维护（只修缺陷、不增功能）；**Assistants / Threads / Runs 系列 API 已下线，服务端不再支持**。

主要接口对照（完整表见 [DashScope Python SDK 1.x 历史用法参考](../../raw/model-api-reference/preparations/dashscope-1x-legacy-reference.md)）：

| 能力 | 1.x | 2.0 |
| --- | --- | --- |
| 文本生成 | `Generation.call` | `client.chat.completions.create` |
| 多模态对话 | `MultiModalConversation.call` | `client.multimodal.chat.create` |
| 图像 / 视频生成 | `ImageSynthesis` / `VideoSynthesis` | `client.images.*` / `client.videos.*` |
| 语音识别 / 合成 | `Transcription` / `Recognition` / `SpeechSynthesizer` | `client.audio.asr.*` / `client.audio.tts.*` |
| 向量 / 重排序 | `TextEmbedding` / `TextReRank` | `client.embeddings.create` / `client.rerank.create` |
| 智能体应用 | `Application.call` | `client.apps.completions.create` |

迁移时的行为差异（易踩坑）：

- **鉴权**：1.x 用模块级全局变量；2.0 用 `dashscope.Client(api_key=..., workspace=..., region=...)`，优先级为构造参数 > `dashscope.settings` > 环境变量 > `~/.dashscope/config.toml`。
- **错误处理**：1.x 检查 `response.status_code` / `code`；2.0 默认抛 `DashScopeError`（含 `code`、`status_code`、`request_id`、`message`），需要信封风格可传 `Client(raise_on_error=False)`。
- **流式**：1.x 默认全量重放，需 `incremental_output=True`；2.0 一律增量（`apps.completions` 仍保留该开关）。
- **异步等待**：1.x `wait` 无限等待；2.0 `jobs.wait` 默认 24 小时预算、指数退避，任务 FAILED 抛异常。
- **响应结构**：1.x 内容在 `output` 下；2.0 已扁平化（`response.choices[...]`、`resp.output_text`、`job.succeeded`）。
- **签名外参数**：2.0 为封闭具名签名，模型专属参数改走 `parameters={...}`（图像素材类走 `extra_input=`）；`VideoSynthesis.extend_prompt` 改为 `prompt_extend` 且默认由服务端决定，依赖旧默认值需显式传 `True`。

> **注意**：[DashScope SDK Expert](../../raw/model-api-reference/preparations/dashscope-sdk-expert.md) 标注要求 dashscope ≥ 1.27.3，而 [安装SDK](../../raw/model-api-reference/preparations/install-sdk.md) 的示例基线为 2.0.1+。两处版本口径不一致，实际使用请以 2.0.1+ 为准，并留意 SDK Expert 文档中的部分命令入口可能已变更。

## 辅助工具：SDK Expert

DashScope Python SDK 内置的 CLI 智能助手，可用自然语言生成可运行代码、解释错误码、读取源码定位根因。

```bash
pip install -U "dashscope[acli]"        # 多模态/非通义模型：dashscope[acli-all]
export DASHSCOPE_API_KEY=sk-xxxxxxxx
dashscope                              # 进入交互式会话
dashscope expert "如何用 SDK 开发业务"   # 一次性提问
```

常用 skill：`api-doc`（查接口）、`sdk-example`（生成示例）、`error-code`（错误码修复建议）、`diagnose`（读文件定位根因）、`explain-code`、`translate`、`update-sdk`。会话内 `/skill <名称>` 切换，`/help` 查看全部命令。

使用限制：

- 必须联网并配置有效 API Key，推理消耗 token 并按百炼计费。
- 诊断或贴附代码时，代码内容会发送给模型，敏感数据需自行脱敏。
- 改文件前生成 diff 征求确认，支持回滚；生成代码上生产前需自行审查配额、并发与错误处理。
- 仅校验 Python SDK 版本，其他语言代码不校验。

## 错误码与排障

完整清单见 [错误码](../../raw/model-api-reference/preparations/error-code.md)。先按 HTTP 状态码定位大类：

| 状态码 | 典型错误码 | 排查方向 |
| --- | --- | --- |
| 401 | `InvalidApiKey` / `invalid_api_key` | Key 是否有效；Key、地域、Base URL 是否匹配 |
| 403 | `AccessDenied` / `Arrearage` | 权限、服务开通状态、同步/异步调用方式、账号欠费 |
| 404 | `ModelNotFound` / `NotFound` | 模型名 / 部署名 / 资源 ID、模型在该地域是否可用、请求路径 |
| 429 | `Throttling.RateQuota` / `Throttling.AllocationQuota` | 降低频率、并发或单位时间 Token 用量；额度耗尽或资源数达上限 |
| 400 | `InvalidParameter` 等 | 参数取值、请求结构、接口约束 |
| 5xx | `InternalError` / `ServiceUnavailable` | 修正输入或稍后重试 |
| 无响应 | 客户端连接错误 | 网络连通性、代理、超时配置 |

常见参数类约束：

- 思考模式模型非流式调用需 `enable_thinking=false`，或改用流式；开启思考时 `incremental_output` 必须为 `true`。
- 部分模型仅支持流式（`stream=true`）或仅支持增量输出。
- `max_tokens` ∈ [1, 模型最大输出 Token]；`thinking_budget` 为正整数且不超过模型最大思维链长度。
- 输入超长报 `context_length_exceeded` / `Range of input length should be [1, xxx]`；客户端连续对话会附带历史记录，超限后需开新会话。
- 图片类：尺寸、字节大小、数量、URL 可公网访问性、Base64 完整性均有独立错误码。

**重试策略**：限流或临时错误采用逐步延长间隔的退避重试，并设置最大重试次数与总耗时。创建资源 / 提交任务超时且状态不明时，先用已返回的任务 ID 查询结果，再决定是否重提，避免重复创建。

**Request ID**：UUID 格式，位于响应 Header 或 Body，建议失败时记录。未记录可在控制台「模型监控 → 日志」查询，但需先开通推理日志，仅部分地域部分模型支持，数据有分钟级延迟且开通前的调用不可追溯。

## 限制与注意事项

**API Key 配额**

| 项目 | 限制 |
| --- | --- |
| API Key 数量 | 账号 + 地域维度最多 50 个（不按业务空间限制） |
| 业务空间数量 | 单个主账号最多 20 个（含默认空间） |
| 自定义权限可选模型 | 最多 30 个，限于该空间已授权模型 |
| IP 白名单 | 最多 50 个地址/网段，英文逗号分隔；IPv6 仅华北2（北京）支持 |
| 临时 API Key | 最长 1800 秒 |
| 有效期 | 正式 API Key 无失效时间 |

**生命周期**

- 主动删除 API Key 后立即失效、不可恢复；主账号默认有权限，RAM 用户需具备所属业务空间的 API Key 管理权限。
- RAM 用户移出业务空间后 Key 失效，重新加入后恢复。
- 删除 API Key **不会终止已关联的异步任务**，任务仍会执行并计费；如需停止请手动终止任务。

> **注意**：RAM 用户级联删除行为按创建时间分界——2026 年 3 月 25 日**前**创建的 API Key 与 RAM 用户绑定，删除 RAM 用户会同步删除且不可恢复；该日期**及之后**创建的 Key 不受影响，继续有效。删除 RAM 用户前请确认名下 Key 的使用情况。

**其他**

- API Key、地域、Base URL、计费方案四者必须一致，任一不匹配都可能导致 401 或 403。
- 提交工单前请移除 API Key、Authorization 认证信息、URL 签名参数，并对业务数据脱敏。

## 来源文档

- [使用 API](../../raw/model-api-reference/preparations.md) · [官网](https://help.aliyun.com/zh/model-studio/preparations)
- [获取与配置 API Key](../../raw/model-api-reference/preparations/get-api-key.md) · [官网](https://help.aliyun.com/zh/model-studio/get-api-key)
- [错误码](../../raw/model-api-reference/preparations/error-code.md) · [官网](https://help.aliyun.com/zh/model-studio/error-code)
- [DashScope SDK Expert](../../raw/model-api-reference/preparations/dashscope-sdk-expert.md) · [官网](https://help.aliyun.com/zh/model-studio/dashscope-sdk-expert)
- [安装SDK](../../raw/model-api-reference/preparations/install-sdk.md) · [官网](https://help.aliyun.com/zh/model-studio/install-sdk)
- [DashScope Python SDK 1.x 历史用法参考](../../raw/model-api-reference/preparations/dashscope-1x-legacy-reference.md) · [官网](https://help.aliyun.com/zh/model-studio/dashscope-1x-legacy-reference)
- [Base URL总览](../../raw/model-api-reference/preparations/base-url.md) · [官网](https://help.aliyun.com/zh/model-studio/base-url)


