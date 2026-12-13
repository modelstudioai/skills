# preparations

调用百炼模型 API 前的准备工作包括：获取并配置 API Key、选择与计费方案匹配的 Base URL、安装对应语言的 SDK，以及了解常见错误码的排查方式。本页汇总这些前置步骤的关键配置、参数与限制，帮助开发者快速完成首次可用调用。完整入口目录见 [使用 API](../../raw/model-api-reference/preparations.md)。

## 准备流程

1. 在目标地域控制台创建 API Key（需超级管理员或业务空间管理员权限）。
2. 将 API Key 配置到环境变量 `DASHSCOPE_API_KEY`，或填入第三方客户端。
3. 按计费方案（按量付费 / Token Plan / Coding Plan）与地域选择 Base URL。
4. 安装 DashScope SDK 或 OpenAI 兼容 SDK。
5. 发起首次请求，失败时按错误码排查。

## 获取与配置 API Key

详见 [获取与配置 API Key](../../raw/model-api-reference/preparations/get-api-key.md)。

### 创建要点

- **地域隔离**：每个地域有独立的接入域名、API Key 与模型列表，**不能跨地域混用**。
- **归属账号**：主账号或 RAM 用户（`username@<AccountAlias>.onaliyun.com`）。
- **归属业务空间**：默认业务空间可调用该空间部署范围内的所有标准模型；子业务空间的 Key 只能调用已授权模型。**调优后部署的模型只能用其所在业务空间的 API Key 调用。**
- **权限**：`全部`（默认）或 `自定义`（IP 白名单 + 可访问模型范围）。
- **明文只显示一次**：新版 API Key 仅在创建成功弹窗中完整展示，关闭后只能重置或重建。
- **自动化管理**：可通过 ModelStudio OpenAPI（`CreateApiKey`、`ListApiKeys`）创建，调用方需 `AliyunBailianFullAccess` 或含 `modelstudio:CreateApiKey` 的自定义策略；该 RAM 权限与控制台角色相互独立。

### 环境变量配置

```bash
# Linux / macOS：临时会话
export DASHSCOPE_API_KEY='<YOUR_API_KEY>'

# Linux：永久（追加到 ~/.bashrc；macOS 用 ~/.zshrc 或 ~/.bash_profile）
echo "export DASHSCOPE_API_KEY='<YOUR_API_KEY>'" >> ~/.bashrc && source ~/.bashrc
```

```powershell
# Windows PowerShell：当前用户永久生效（需新开窗口）
[Environment]::SetEnvironmentVariable("DASHSCOPE_API_KEY", "<YOUR_API_KEY>", [EnvironmentVariableTarget]::User)
# 当前会话
$env:DASHSCOPE_API_KEY = "<YOUR_API_KEY>"
```

Windows CMD 使用 `setx DASHSCOPE_API_KEY "<YOUR_API_KEY>"`（永久）或 `set "DASHSCOPE_API_KEY=<YOUR_API_KEY>"`（会话）。后台服务建议用 systemd 的 `EnvironmentFile` 加载密钥文件，并 `chmod 600` 限制读取权限。

> **注意**：不要在浏览器、移动端等客户端或不可信环境中使用长期有效的 API Key，改用临时 API Key（最长 1800 秒）。

### 关键配额与时效

| 项目 | 限制 |
| --- | --- |
| API Key 数量 | 账号 + 地域维度最多 50 个（不按业务空间限制） |
| 业务空间数量 | 单主账号最多 20 个（含默认业务空间） |
| 自定义权限可选模型 | 最多 30 个，且限于该业务空间已授权模型 |
| IP 白名单 | 最多 50 个地址/网段，英文逗号分隔；IPv6 仅华北2（北京）支持 |
| 有效期 | 长期 Key 无失效时间；临时 Key 最长 1800 秒 |

生命周期要点：

- 主动删除 API Key 立即失效且不可恢复；**已提交的异步任务仍会继续执行并计费**，需手动终止。
- RAM 用户移出业务空间后 Key 失效，重新加入后恢复。
- 在 RAM 控制台删除账号/角色时，是否级联删除 Key 取决于创建时间。

> **注意**：2026 年 3 月 25 日**之前**由 RAM 用户创建的 API Key 与该用户绑定，删除 RAM 用户会同步删除且不可恢复；该日期**及之后**创建的 Key 不再级联，删除 RAM 用户后仍可用。迁移账号体系前请先确认 Key 的创建时间。

## 选择 Base URL

Base URL 必须与**同一计费方案**的 API Key 配套使用，否则返回 401。完整地域清单见 [Base URL总览](../../raw/model-api-reference/preparations/base-url.md)。

| 方案 | 域名形态（北京为例） | 适用场景 |
| --- | --- | --- |
| Dashscope 共享域名 | `https://dashscope.aliyuncs.com/compatible-mode/v1` | 存量调用，支持跨业务空间 Key |
| 业务空间专属域名 | `https://{WorkspaceId}.cn-beijing.maas.aliyuncs.com/compatible-mode/v1` | 生产推荐，更高吞吐、更低时延、空间级流量隔离；仅限本空间 Key |
| 试用域名 | `https://trial.cn-beijing.maas.aliyuncs.com/compatible-mode/v1` | 临时验证，限流值较小 |
| Token Plan | `https://token-plan.cn-beijing.maas.aliyuncs.com/compatible-mode/v1` | 仅 Claude Code / Codex 等工具交互式使用 |
| Coding Plan | `https://coding.dashscope.aliyuncs.com/v1` | 仅 AI 编码工具交互式使用 |

路径规则：

- OpenAI 兼容：`/compatible-mode/v1`（Coding Plan 为 `/v1`）
- Anthropic 兼容：`/apps/anthropic`
- DashScope 原生：把域名后的路径替换为 `/api/v1`

> **注意**：Token Plan 与 Coding Plan 的 Base URL **不能用于后端服务**，仅限 AI 工具交互式使用，且需使用对应订阅的专属 API Key，与按量付费 Key 不通用。

> **注意**：[获取与配置 API Key](../../raw/model-api-reference/preparations/get-api-key.md) 中的第三方工具示例仍使用共享域名 `dashscope.aliyuncs.com`，而 [Base URL总览](../../raw/model-api-reference/preparations/base-url.md) 建议生产环境迁移至业务空间专属域名。两者均可用，新建生产服务优先选专属域名。

## 安装 SDK

支持官方 DashScope SDK（Python / Java）与 OpenAI 官方多语言 SDK（走 [OpenAI 兼容接口](../concepts/openai-compatible-interface.md)）。详见 [安装SDK](../../raw/model-api-reference/preparations/install-sdk.md)。

| 语言 | 包 | 安装命令 / 依赖 | 运行时要求 |
| --- | --- | --- | --- |
| Python | OpenAI | `pip install -U openai` | Python ≥ 3.9 |
| Python | DashScope | `pip install -U "dashscope>=2.0.1"` | Python ≥ 3.9 |
| Java | DashScope | `com.alibaba:dashscope-sdk-java` | — |
| Java | OpenAI | `com.openai:openai-java`（推荐 3.5.0） | Java 8+ |
| Node.js | OpenAI | `npm install --save openai` | — |
| Go | OpenAI | `go get github.com/openai/openai-go/v3` | Go 1.22+ |

国内网络受限时可配置镜像：`npm config set registry https://registry.npmmirror.com/`、`go env -w GOPROXY=https://mirrors.aliyun.com/goproxy/,direct`。

## SDK 版本与迁移

文档示例均基于 **DashScope Python SDK 2.0**（≥2.0.1）。1.x 已进入冻结维护（只修缺陷、不增功能），与 2.0 在同一个 `dashscope` 包内并存，存量项目可逐步迁移，对照表见 [DashScope Python SDK 1.x 历史用法参考](../../raw/model-api-reference/preparations/dashscope-1x-legacy-reference.md)。

主要接口映射：

| 能力 | 1.x | 2.0 |
| --- | --- | --- |
| 文本生成 | `Generation.call` | `client.chat.completions.create` |
| 多模态对话 | `MultiModalConversation.call` | `client.multimodal.chat.create` |
| 图像 / 视频生成 | `ImageSynthesis` / `VideoSynthesis` | `client.images.generate` / `client.videos.generate` |
| 语音识别 / 合成 | `Transcription` / `Recognition` / `SpeechSynthesizer` | `client.audio.asr.*` / `client.audio.tts.*` |
| 向量 / 重排序 | `TextEmbedding` / `TextReRank` | `client.embeddings.create` / `client.rerank.create` |
| 应用调用 | `Application.call` | `client.apps.completions.create` |

迁移必查的行为差异：

- **鉴权配置**：1.x 用模块级全局变量（`dashscope.api_key`、`dashscope.base_http_api_url`）；2.0 用 `dashscope.Client(api_key=..., workspace=..., region=...)`，优先级为 构造参数 > `dashscope.settings` > 环境变量 > `~/.dashscope/config.toml`。
- **错误处理**：1.x 检查 `response.status_code` / `code`；2.0 默认抛 `DashScopeError`（含 `code`/`status_code`/`request_id`），需信封风格可传 `Client(raise_on_error=False)`。
- **流式输出**：1.x 默认全量重放（需 `incremental_output=True`）；2.0 一律增量，仅 `apps.completions` 保留该开关。
- **异步等待**：1.x `wait` 无限等待；2.0 `jobs.wait` 默认 24 小时预算 + 指数退避，FAILED 抛异常。
- **响应结构**：1.x 内容在 `response.output.*`；2.0 已扁平化（`response.choices[...]`、`resp.output_text`、`job.succeeded`）。
- **签名外参数**：2.0 为封闭具名签名，模型专属参数改走 `parameters={...}`（图像素材类走 `extra_input=`）。
- **默认值变更**：视频生成 1.x `extend_prompt` 默认 `True`，2.0 改为 `prompt_extend` 且缺省由服务端决定，依赖旧行为需显式传 `prompt_extend=True`。

> **注意**：Assistants / Threads / Runs 系列 API 已随 1.x 下线，服务端不再支持，新代码请勿使用。

## SDK Expert（可选辅助工具）

DashScope Python SDK 内置的 CLI 智能助手，可生成校验过版本的示例代码、解释错误码、读取源码定位并修复问题。用法见 [DashScope SDK Expert](../../raw/model-api-reference/preparations/dashscope-sdk-expert.md)。

```bash
pip install -U "dashscope[acli]"        # 多模态/非通义模型：dashscope[acli-all]
dashscope                               # 进入交互式会话
dashscope expert "如何用 SDK 开发业务"   # 一次性提问
```

常用 skill：`api-doc`（查接口）、`sdk-example`（生成示例）、`error-code`（错误码修复建议）、`diagnose`（读文件定位根因）、`explain-code`、`translate`、`update-sdk`。会话内用 `/skill <名称>` 切换，`/help` 查看全部命令。

使用限制：

- 必须联网并配置有效 API Key，推理消耗 Token 并按百炼计费。
- `diagnose` 或贴附代码时源码会发送给模型，敏感代码慎用。
- 仅校验 Python SDK 版本；生成代码上生产前需自行审查配额、并发与错误处理。
- 改文件前生成 diff 供确认，支持回滚。

> **注意**：SDK Expert 文档标注依赖 `dashscope ≥ 1.27.3`，且快速开始使用 1.x 风格的 `DASHSCOPE_HTTP_BASE_URL` 环境变量，而 [安装SDK](../../raw/model-api-reference/preparations/install-sdk.md) 要求示例运行环境为 2.0.1+。若同时使用两者，建议升级到 2.0.1 以上并按 2.0 的 `Client(workspace=..., region=...)` 方式配置接入地址。此外 CLI 能力已独立为 `dashscope-agenticx` 包，手动下载知识包应使用 `agenticx expert download dashscope-sdk-expert`，而非旧的 `python -m dashscope.acli`。

## 错误排查

调用失败时先按 HTTP 状态码定位大类，再对照错误码处理，完整清单见 [错误码](../../raw/model-api-reference/preparations/error-code.md)。

| 状态码 | 典型错误码 | 排查方向 |
| --- | --- | --- |
| 401 | `InvalidApiKey` / `invalid_api_key` | Key 是否有效；Key、地域、Base URL、计费方案是否匹配 |
| 403 | `AccessDenied` / `Arrearage` | 业务空间与模型授权、服务开通状态、账号欠费；同步/异步调用方式是否被接口支持 |
| 404 | `ModelNotFound` / `NotFound` | 模型名、部署名、资源 ID、地域可用性、请求路径 |
| 429 | `Throttling.RateQuota` / `Throttling.AllocationQuota` | 降低频率、并发或单位时间 Token 用量；免费额度耗尽或资源数达上限 |
| 400 | `InvalidParameter` / `context_length_exceeded` | 参数取值范围、请求结构、输入长度 |
| 5xx | `InternalError` / `ServiceUnavailable` | 修正输入或稍后重试 |
| 无响应 | 客户端连接错误 | 网络连通性、代理、超时配置 |

准备阶段高频的参数类报错：

- `enable_thinking must be set to false for non-streaming calls`：思考模式模型非流式调用需 `enable_thinking=false`，或改用流式。
- `The incremental_output parameter must be "true" when enable_thinking is true`：思考模式仅支持增量流式。
- `This model only support stream mode`：该模型只能流式调用。
- `This model does not support enable_search`：模型不支持联网搜索，需换模型。
- `Range of max_tokens should be [1, xxx]` / `context_length_exceeded`：输出与输入 Token 需同时在模型上限内，客户端连续对话会累积历史，超限后开新会话。

排障与重试建议：

- 记录响应 Header/Body 中的 **Request ID**（UUID）；未记录时可在**模型监控 > 日志**查询，但需先开通推理日志，仅部分地域/模型支持，且开通前的历史不可追溯。
- 限流或临时错误采用递增间隔重试，并设置最大重试次数与总耗时上限。
- 创建资源 / 提交任务超时且状态不明时，先用任务 ID 查询结果再决定是否重提，避免重复计费。
- 提交工单前移除 API Key、Authorization、URL 签名参数，并对业务数据脱敏。

## 来源文档

- [获取与配置 API Key](../../raw/model-api-reference/preparations/get-api-key.md) · [官网](https://help.aliyun.com/zh/model-studio/get-api-key)
- [错误码](../../raw/model-api-reference/preparations/error-code.md) · [官网](https://help.aliyun.com/zh/model-studio/error-code)
- [使用 API](../../raw/model-api-reference/preparations.md) · [官网](https://help.aliyun.com/zh/model-studio/preparations)
- [DashScope SDK Expert](../../raw/model-api-reference/preparations/dashscope-sdk-expert.md) · [官网](https://help.aliyun.com/zh/model-studio/dashscope-sdk-expert)
- [安装SDK](../../raw/model-api-reference/preparations/install-sdk.md) · [官网](https://help.aliyun.com/zh/model-studio/install-sdk)
- [DashScope Python SDK 1.x 历史用法参考](../../raw/model-api-reference/preparations/dashscope-1x-legacy-reference.md) · [官网](https://help.aliyun.com/zh/model-studio/dashscope-1x-legacy-reference)
- [Base URL总览](../../raw/model-api-reference/preparations/base-url.md) · [官网](https://help.aliyun.com/zh/model-studio/base-url)


