# preparations

调用百炼模型 API 前的准备工作包括：获取并配置 API Key、确认与计费方案匹配的 Base URL、安装对应语言的 SDK，以及了解常见错误码的排查方式。本页汇总这几项准备工作的关键信息、参数约束与限制，供开发者快速完成接入。Python 存量项目还需关注 DashScope SDK 1.x 与 2.0 的差异。

## 准备流程

1. 在目标地域的控制台创建 API Key（详见 [获取与配置 API Key](../../raw/model-api-reference/preparations/get-api-key.md)）。
2. 按计费方案与地域选择 Base URL（详见 [Base URL总览](../../raw/model-api-reference/preparations/base-url.md)）。
3. 将 API Key 配置到环境变量或客户端工具。
4. 安装 SDK（详见 [安装SDK](../../raw/model-api-reference/preparations/install-sdk.md)）。
5. 发起首次调用，失败时对照 [错误码](../../raw/model-api-reference/preparations/error-code.md) 排查。

## API Key

### 创建要点

- **地域独立**：每个地域有独立的接入域名、API Key 和模型列表，**不能跨地域混用**。
- **归属账号**：主账号或 RAM 用户（`username@<AccountAlias>.onaliyun.com`）。
- **归属业务空间**：API Key 的调用权限完全由归属业务空间决定，同一空间内的 Key 权限相同，无需按模型类型（文生文/文生图/语音）分别创建。调优后部署的模型只能用其所在业务空间的 Key 调用。
- **权限**：可选「全部」或「自定义」（IP 白名单 + 可访问模型范围）。
- **仅显示一次**：新版 API Key 只在创建成功时完整展示，关闭弹窗后只能重置或重建。
- **创建权限**：需超级管理员或业务空间管理员；通过 ModelStudio OpenAPI（`CreateApiKey`、`ListApiKeys`）自动化管理时，走 AccessKey + RAM 策略（如 `AliyunBailianFullAccess`），与控制台角色体系相互独立。

### 配置到环境变量

统一使用 `DASHSCOPE_API_KEY`：

```bash
# Linux / macOS 临时会话
export DASHSCOPE_API_KEY='<YOUR_API_KEY>'

# Linux 永久
echo "export DASHSCOPE_API_KEY='<YOUR_API_KEY>'" >> ~/.bashrc && source ~/.bashrc
```

```powershell
# Windows PowerShell（永久，用户级）
[Environment]::SetEnvironmentVariable("DASHSCOPE_API_KEY", "<YOUR_API_KEY>", [EnvironmentVariableTarget]::User)
```

Windows CMD 永久配置用 `setx`，临时用 `set`；systemd 等后台服务通过 `EnvironmentFile=` 加载密钥文件（建议 `chmod 600`）。

第三方工具（Chatbox、Cline、Claude Code 等）通常需要三项：API Key、Base URL、模型名称。

### 配额与时效限制

| 项目 | 限制 |
| --- | --- |
| API Key 数量 | 账号 + 地域维度最多 50 个（不按业务空间限制） |
| 业务空间数量 | 单主账号最多 20 个（含默认业务空间） |
| 自定义权限可选模型 | 最多 30 个，且限于该业务空间已授权模型 |
| IP 白名单 | 最多 50 个地址/网段，英文逗号分隔；IPv6 仅华北2（北京）支持 |
| 有效期 | 长期 Key 无失效时间；临时 API Key 最长 1800 秒 |

> **注意**：RAM 用户删除对 API Key 的影响以 **2026 年 3 月 25 日** 为分界。该日期前创建的 Key 与 RAM 用户绑定，删除 RAM 用户会级联删除且不可恢复；该日期及之后创建的 Key 不受影响。此外，Key 被删除后，其关联的未执行/未完成异步任务仍会继续执行并计费，需手动终止。

## Base URL 与接入域名

Base URL 必须与**同一计费方案**的 API Key 配套使用，否则返回 401。

| 计费方案 | 域名形态（北京示例） | 适用范围 |
| --- | --- | --- |
| 按量付费 · Dashscope 域名 | `https://dashscope.aliyuncs.com/compatible-mode/v1` | 中心化共享域名，支持跨业务空间 Key |
| 按量付费 · 业务空间专属域名 | `https://{WorkspaceId}.cn-beijing.maas.aliyuncs.com/compatible-mode/v1` | 推荐生产使用，仅限本空间 Key |
| 按量付费 · 试用域名 | `https://trial.cn-beijing.maas.aliyuncs.com/compatible-mode/v1` | 临时测试，限流值较小 |
| Token Plan | `https://token-plan.cn-beijing.maas.aliyuncs.com/compatible-mode/v1` | 仅 Claude Code / Codex 等工具交互式使用 |
| Coding Plan | `https://coding.dashscope.aliyuncs.com/v1` | 同上，不能用于后端服务 |

路径规则：

- OpenAI 兼容：`/compatible-mode/v1`
- Anthropic 兼容：`/apps/anthropic`
- DashScope 原生：将域名后路径替换为 `/api/v1`

地域覆盖差异：Dashscope 域名覆盖北京、新加坡、美国（弗吉尼亚）、中国香港；业务空间专属域名额外覆盖日本（东京）、德国（法兰克福）；试用域名仅北京、新加坡、中国香港。

> **注意**：[获取与配置 API Key](../../raw/model-api-reference/preparations/get-api-key.md) 中的示例仍使用 `dashscope.aliyuncs.com` 共享域名，而 [Base URL总览](../../raw/model-api-reference/preparations/base-url.md) 已建议生产环境迁移至业务空间专属域名（更高吞吐、更低时延、空间级流量隔离）。新接入项目优先使用专属域名。

## 安装 SDK

可选 DashScope 官方 SDK（Python / Java）或 OpenAI 官方 SDK（走 [OpenAI 兼容接口](../concepts/openai-compatible-api.md)）。

| 语言 | SDK | 安装 | 版本要求 |
| --- | --- | --- | --- |
| Python | OpenAI | `pip install -U openai` | Python ≥ 3.9 |
| Python | DashScope | `pip install -U "dashscope>=2.0.1"` | 文档示例基于 2.0 |
| Java | DashScope | `com.alibaba:dashscope-sdk-java` | — |
| Java | OpenAI | `com.openai:openai-java`（推荐 `3.5.0`） | Java 8+ |
| Node.js | OpenAI | `npm install --save openai` | — |
| Go | OpenAI | `go get github.com/openai/openai-go/v3` | Go 1.22+ |

国内网络受限时可配置镜像：`npm config set registry https://registry.npmmirror.com/`、`go env -w GOPROXY=https://mirrors.aliyun.com/goproxy/,direct`。

Realtime API（实时语音/多模态）需改用 AOQ SDK，不在上表范围内。

## DashScope Python SDK：1.x 与 2.0

1.x 已进入冻结维护（只修缺陷、不增功能），1.x 与 2.0 在同一个 `dashscope` 包内并存（2.0.1 起），可逐步迁移。**Assistants / Threads / Runs 系列 API 已随 1.x 下线，服务端不再支持。** 完整对照见 [DashScope Python SDK 1.x 历史用法参考](../../raw/model-api-reference/preparations/dashscope-1x-legacy-reference.md)。

| 能力 | 1.x | 2.0 |
| --- | --- | --- |
| 文本生成 | `Generation.call` | `client.chat.completions.create` |
| 多模态对话 | `MultiModalConversation.call` | `client.multimodal.chat.create` |
| 图像/视频生成 | `ImageSynthesis` / `VideoSynthesis` | `client.images.generate` / `client.videos.generate`（分步用 `*.jobs.*`） |
| 录音转写 / 实时识别 | `Transcription` / `Recognition` | `client.audio.asr.transcribe` / `client.audio.asr.recognize` |
| 语音合成 | `SpeechSynthesizer`（回调） | `client.audio.tts.synthesize/stream/connect` |
| 向量 / 重排 | `TextEmbedding` / `TextReRank` | `client.embeddings.create` / `client.rerank.create` |
| 应用调用 | `Application.call` | `client.apps.completions.create` |

迁移时的行为差异（易踩坑）：

- **鉴权配置**：1.x 用模块级全局变量；2.0 用 `dashscope.Client(api_key=..., workspace=..., region=...)`，优先级为 构造参数 > `dashscope.settings` > 环境变量 > `~/.dashscope/config.toml`。
- **错误处理**：1.x 检查 `response.status_code/code`；2.0 默认抛 `DashScopeError`（含 `code`/`status_code`/`request_id`/`message`），需信封风格可传 `Client(raise_on_error=False)`。
- **流式输出**：1.x 默认每帧重放全量文本；2.0 一律增量。应用调用（`apps.completions`）仍保留 `incremental_output` 开关。
- **响应结构**：1.x 内容在 `response.output.*` 下；2.0 已扁平化（`response.choices[...]`），并提供 `output_text`、`job.succeeded` 等便捷取值。
- **异步等待**：1.x `wait` 无限等待；2.0 `jobs.wait` 默认 24 小时总预算 + 指数退避，任务 FAILED 抛异常。
- **签名外参数**：2.0 为封闭具名签名，模型专属参数需走 `parameters={...}`（图像素材类走 `extra_input=`）。
- **默认值变化**：视频生成 1.x `extend_prompt` 默认 `True`，2.0 改为 `prompt_extend` 且缺省由服务端决定，依赖旧默认需显式传 `prompt_extend=True`。

> **注意**：[安装SDK](../../raw/model-api-reference/preparations/install-sdk.md) 要求示例运行环境为 `dashscope>=2.0.1`，而 [DashScope SDK Expert](../../raw/model-api-reference/preparations/dashscope-sdk-expert.md) 标注的最低版本为 `≥1.27.3`，其 skill 示例（`/skill api-doc Generation`、`/skill sdk-example TextEmbedding`）使用的是 1.x 接口名。两者版本体系不同，参考生成代码时请先确认本机安装版本与目标接口代际。

## SDK Expert（可选辅助工具）

`dashscope` 内置的 CLI 智能助手，用于查接口、生成示例、诊断报错。

```bash
pip install -U "dashscope[acli]"        # 多模态/非通义模型：dashscope[acli-all]
export DASHSCOPE_API_KEY=sk-xxxxxxxx
export DASHSCOPE_HTTP_BASE_URL=https://{workspace-id}.{region}.maas.aliyuncs.com/api/v1
dashscope                               # 进入交互式会话
dashscope expert "如何用 SDK 开发业务"   # 一次性提问
```

CLI 能力已独立为 `dashscope-agenticx` 包（`pip install -U dashscope-agenticx`，命令 `agenticx`）；知识包下载入口改为 `agenticx expert download dashscope-sdk-expert`。常用 skill：`api-doc`、`sdk-example`、`error-code`、`diagnose`、`explain-code`。

使用约束：必须联网并配置有效 API Key（推理消耗 token 按百炼计费）；诊断或贴附代码时代码内容会发送给模型，敏感数据需自行脱敏；修改文件前会生成 diff 供确认；不校验非 Python SDK 版本。

## 关键参数约束

调用前的参数取值需符合模型规格，否则返回 400（`InvalidParameter` 等）：

| 参数 | 约束 |
| --- | --- |
| `temperature` | `[0.0, 2.0)`，Float |
| `top_p` | `(0.0, 1.0]`，Float |
| `top_k` | ≥ 0 |
| `max_tokens` | `[1, 模型最大输出 Token 数]` |
| 输入长度 | 不超过模型最大输入 Token；需为输出预留空间 |
| `enable_thinking` | 思考模式仅支持流式；非流式调用须置 `false` |
| `thinking_budget` | 正整数且不超过模型最大思维链长度 |
| `incremental_output` | 开启思考模式或仅支持增量流式的模型必须为 `true` |
| `stream` | 部分模型仅支持流式；不支持流式的模型须置 `false` |
| `enable_search` | 仅部分模型支持联网搜索 |

多模态输入还需满足图片尺寸、文件字节大小、数量上限，以及 URL 可公网访问、Base64 完整且与图片类型一致等要求。

## 排障速查

| HTTP 状态 | 典型错误码 | 处理方向 |
| --- | --- | --- |
| 401 | `InvalidApiKey` / `invalid_api_key` | 检查 Key 有效性，以及 Key、地域、Base URL 是否匹配（含计费方案是否配套） |
| 403 | `AccessDenied` / `Arrearage` | 检查业务空间授权、服务开通状态、账户欠费 |
| 404 | `ModelNotFound` / `NotFound` | 检查模型名/部署名/资源 ID、模型在该地域是否可用、请求路径 |
| 429 | `Throttling.RateQuota` / `Throttling.AllocationQuota` | 降低频率、并发或单位时间 Token 用量；额度耗尽按对应条目处理 |
| 400 | `InvalidParameter`、`context_length_exceeded` 等 | 按错误消息修正参数与请求结构 |
| 5xx | `InternalError` / `ServiceUnavailable` | 修正输入或稍后重试 |
| 无响应 | 客户端连接错误 | 检查网络、代理、超时配置 |

重试原则：逐步延长间隔，设置最大重试次数与总耗时；创建资源/提交任务超时且状态不明时，先用任务 ID 查询结果再决定是否重提，避免重复计费。

**Request ID**：UUID 格式，位于响应 Header 或 Body，建议失败时记录。未记录时可在「模型监控」的日志页签查询，但需先开通推理日志，仅部分地域（北京、新加坡、美国弗吉尼亚）的部分模型支持，数据有分钟级延迟且开通前的调用不可追溯。

### 环境变量已设置但代码读不到 Key

常见原因：只设置了临时变量（仅当前终端会话有效）；未重启 IDE / 命令行 / 应用服务；服务由 systemd、supervisord 等托管需在配置文件中声明；使用 `sudo` 未继承环境变量（改用 `sudo -E python xx.py`）。

## 安全注意事项

- 不要在浏览器、移动应用等客户端或不可信环境中使用长期 API Key，改用临时 API Key（最长 1800 秒）。
- 提交工单或分享日志前，移除 API Key、Authorization 认证信息、URL 签名参数，并对业务数据

## 来源文档

- [获取与配置 API Key](../../raw/model-api-reference/preparations/get-api-key.md)
- [错误码](../../raw/model-api-reference/preparations/error-code.md)
- [安装SDK](../../raw/model-api-reference/preparations/install-sdk.md)
- [DashScope Python SDK 1.x 历史用法参考](../../raw/model-api-reference/preparations/dashscope-1x-legacy-reference.md)
- [DashScope SDK Expert](../../raw/model-api-reference/preparations/dashscope-sdk-expert.md)
- [Base URL总览](../../raw/model-api-reference/preparations/base-url.md)


