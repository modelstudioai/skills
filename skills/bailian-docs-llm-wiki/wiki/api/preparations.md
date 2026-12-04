# preparations

调用百炼模型 API 前，需要完成三项准备：获取并配置 API Key、选择与地域和计费方案匹配的 Base URL、安装对应语言的 SDK。本页汇总这些前置步骤的关键信息、参数限制与常见坑点，详细操作请跳转各原始文档。

## 准备工作总览

| 步骤 | 说明 | 参考 |
| --- | --- | --- |
| 1. 获取 API Key | 在目标地域控制台创建，绑定归属账号与业务空间 | [获取与配置 API Key](../../raw/model-api-reference/preparations/get-api-key.md) |
| 2. 配置鉴权 | 写入环境变量 `DASHSCOPE_API_KEY`，或在第三方工具中填入 | 同上 |
| 3. 选择 Base URL | 按地域 + 计费方案 + 协议（OpenAI / Anthropic / DashScope 原生）选择 | [Base URL总览](../../raw/model-api-reference/preparations/base-url.md) |
| 4. 安装 SDK | DashScope SDK（Python/Java）或 OpenAI SDK（多语言） | [安装SDK](../../raw/model-api-reference/preparations/install-sdk.md) |
| 5. 熟悉错误码 | 便于自助排障与提交工单 | [错误码](../../raw/model-api-reference/preparations/error-code.md) |

入口页见 [使用 API](../../raw/model-api-reference/preparations.md)。

## API Key

### 创建要点

- **地域隔离**：每个地域有独立的接入域名、API Key 和模型列表，**不能跨地域混用**。
- **归属账号**：主账号或 RAM 用户（格式 `username@<AccountAlias>.onaliyun.com`）。
- **归属业务空间**：默认业务空间可调用所有标准模型；子业务空间只能调用已授权模型。**同一业务空间内的 API Key 权限相同**，无需为文生文、文生图、语音合成分别建 Key。
- **权限**：可选「全部」或「自定义」（IP 白名单 + 可访问模型范围）。
- **创建权限**：需超级管理员或业务空间管理员角色；通过 ModelStudio OpenAPI（`CreateApiKey`、`ListApiKeys`）自动化管理时，走的是 RAM 策略（如 `AliyunBailianFullAccess`），与控制台角色相互独立。
- **明文只显示一次**：新版 API Key 仅在创建成功弹窗中完整展示，关闭后只能看到脱敏值，未保存则只能重置或重建。

> **注意**：部分旧版 API Key 仍可在列表中直接复制完整值，以列表是否提供复制入口为准，不要据此认为所有 Key 都能二次查看。

### 数量与时效限制

| 项 | 限制 |
| --- | --- |
| API Key 数量 | 账号 + 地域维度最多 50 个（不按业务空间限制） |
| 业务空间数量 | 单个主账号最多 20 个（含默认业务空间） |
| 自定义权限可选模型 | 最多 30 个，且限于该业务空间已授权模型 |
| IP 白名单 | 最多 50 个地址/网段，英文逗号分隔；IPv6 仅华北2（北京）支持 |
| 有效期 | 长期有效，无失效时间；临时 API Key 最长 1800 秒 |

### 生命周期注意事项

- 主动删除 API Key 后**立即失效、不可恢复**；RAM 用户被移出业务空间时 Key 失效，重新加入后恢复。
- 删除 API Key **不会终止已提交的异步任务**，任务仍会执行并计费，需手动终止。
- 客户端代码（浏览器、移动应用）等不可信环境禁止使用长期 Key，改用临时 API Key。

> **注意**：RAM 用户级联删除行为按创建时间分界——2026 年 3 月 25 日**之前**创建的 API Key 会随 RAM 用户删除而同步删除且不可恢复；该日期**及之后**创建的不再级联，删除 RAM 用户后仍可用。迁移或清理账号前务必确认 Key 的创建时间。

### 配置到环境变量

推荐统一使用 `DASHSCOPE_API_KEY`，SDK 会自动读取。

```bash
# Linux / macOS 临时生效
export DASHSCOPE_API_KEY='<YOUR_API_KEY>'

# Linux 永久生效
echo "export DASHSCOPE_API_KEY='<YOUR_API_KEY>'" >> ~/.bashrc && source ~/.bashrc
```

```powershell
# Windows PowerShell 永久生效（需新开窗口）
[Environment]::SetEnvironmentVariable("DASHSCOPE_API_KEY", "<YOUR_API_KEY>", [EnvironmentVariableTarget]::User)
```

Windows CMD 用 `setx`（永久）/ `set`（当前会话）；后台服务部署建议用 systemd `EnvironmentFile` 并将文件权限设为 `600`。各平台完整命令见 [获取与配置 API Key](../../raw/model-api-reference/preparations/get-api-key.md)。

## Base URL

Base URL 必须与**同一计费方案**的 API Key 配套，否则返回 401。路径后缀决定协议：`/compatible-mode/v1`（OpenAI 兼容）、`/apps/anthropic`（Anthropic 兼容）、`/api/v1`（DashScope 原生）。

### 按量付费

| 域名类型 | 形态（北京为例） | 适用场景 |
| --- | --- | --- |
| Dashscope 共享域名 | `https://dashscope.aliyuncs.com/compatible-mode/v1` | 存量调用，支持跨业务空间 Key |
| 业务空间专属域名 | `https://{WorkspaceId}.cn-beijing.maas.aliyuncs.com/compatible-mode/v1` | **生产推荐**，更高吞吐、更低时延、空间级流量隔离；仅限本空间 Key |
| 试用域名 | `https://trial.cn-beijing.maas.aliyuncs.com/compatible-mode/v1` | 临时测试，限流值较小 |

其他地域域名（新加坡 `dashscope-intl`、美国 `dashscope-us`、东京 `ap-northeast-1`、法兰克福 `eu-central-1` 等）见 [Base URL总览](../../raw/model-api-reference/preparations/base-url.md)。

### 订阅方案

- **Token Plan**：`https://token-plan.cn-beijing.maas.aliyuncs.com/...`
- **Coding Plan**：`https://coding.dashscope.aliyuncs.com/v1`

两者均使用各自的专属 API Key，**仅限 Claude Code、Codex 等 AI 工具交互式使用，不能用于后端服务**。

> **注意**：[获取与配置 API Key](../../raw/model-api-reference/preparations/get-api-key.md) 中给第三方工具示例的 Base URL 只列了北京的 dashscope 共享域名，容易被误当作通用地址。实际配置时必须按地域、计费方案与业务空间重新核对，专属域名不接受其他空间的 Key。

## SDK 安装

| 语言 | SDK | 安装命令 / 依赖 | 版本要求 |
| --- | --- | --- | --- |
| Python | OpenAI | `pip install -U openai` | Python ≥ 3.9 |
| Python | DashScope | `pip install -U "dashscope>=2.0.1"` | 示例基于 2.0 |
| Java | DashScope | `com.alibaba:dashscope-sdk-java` | — |
| Java | OpenAI | `com.openai:openai-java`（推荐 `3.5.0`） | Java 8+ |
| Node.js | OpenAI | `npm install --save openai` | — |
| Go | OpenAI | `go get github.com/openai/openai-go/v3` | Go 1.22+ |

国内网络受限时可配置镜像：`npm config set registry https://registry.npmmirror.com/`、`go env -w GOPROXY=https://mirrors.aliyun.com/goproxy/,direct`。实时语音/多模态 Realtime API 需改用 AOQ SDK，详见 [安装SDK](../../raw/model-api-reference/preparations/install-sdk.md)。

### 1.x 与 2.0 共存与迁移

1.x 已进入冻结维护（只修缺陷、不增功能），1.x 与 2.0 在同一个 `dashscope` 包内并存（2.0.1 起），存量项目可逐步迁移。核心差异：

| 维度 | 1.x | 2.0 |
| --- | --- | --- |
| 鉴权配置 | 模块级全局变量 `dashscope.api_key` | `dashscope.Client(api_key=..., workspace=..., region=...)` |
| 文本生成 | `Generation.call` | `client.chat.completions.create` |
| 错误处理 | 检查 `response.status_code` / `code` | 抛 `DashScopeError`（可用 `Client(raise_on_error=False)` 保留信封风格） |
| [流式输出](../concepts/streaming-output.md) | 默认全量重放，需 `incremental_output=True` | 一律增量（应用调用保留该开关） |
| 响应结构 | `response.output.choices[...]` | 扁平化 `response.choices[...]`、`resp.output_text` |
| 异步等待 | `wait` 无限等待 | `jobs.wait` 默认 24 小时预算、指数退避、FAILED 抛异常 |
| 模型专属参数 | 直接透传 | 走 `parameters={...}`（图像素材走 `extra_input=`） |

完整对照表与各能力域示例见 [DashScope Python SDK 1.x 历史用法参考](../../raw/model-api-reference/preparations/dashscope-1x-legacy-reference.md)。

> **注意**：Assistants / Threads / Runs 系列 API 已随 1.x 下线，**服务端不再支持**，新代码请勿使用。另外视频生成的 `extend_prompt`（1.x 默认 `True`）在 2.0 改名为 `prompt_extend` 且缺省由服务端决定，依赖旧默认值的调用需显式传 `prompt_extend=True`。

## 开发辅助：SDK Expert

DashScope Python SDK 内置的智能助手 CLI，可用自然语言生成校验过版本的代码、诊断报错并生成 diff 修复。

```bash
pip install -U "dashscope[acli]"        # 多模态/非通义模型用 dashscope[acli-all]
export DASHSCOPE_API_KEY=sk-xxxxxxxx
export DASHSCOPE_HTTP_BASE_URL=https://{workspace-id}.{region}.maas.aliyuncs.com/api/v1
dashscope                               # 进入交互式会话
dashscope expert "用 qwen-plus 流式输出并统计 token 消耗"
```

常用 skill：`api-doc`（查接口）、`sdk-example`（生成示例）、`error-code`（错误码解释）、`diagnose`（读文件定位根因）、`explain-code`。用法详见 [DashScope SDK Expert](../../raw/model-api-reference/preparations/dashscope-sdk-expert.md)。

使用限制：必须联网并配置有效 API Key，推理消耗 token 按百炼计费；贴附或诊断的代码会发送给模型，敏感数据需谨慎；改文件前会生成 diff 征求确认，支持回滚；非 Python 代码只生成文本、不校验版本。

> **注意**：SDK Expert 自 dashscope ≥ 1.27.3 引入，但其 CLI 能力已独立为 `dashscope-agenticx` 包，原 `python -m dashscope.acli` 入口改为 `python -m dashscope_agenticx` 或 `agenticx`。同时 [安装SDK](../../raw/model-api-reference/preparations/install-sdk.md) 要求示例代码使用 2.0.1+，两处版本下限含义不同（前者是 Expert 功能门槛，后者是示例代码基线），升级时以 2.0.1+ 为准。

## 错误排查速查

| HTTP | 典型错误码 | 处理方向 |
| --- | --- | --- |
| 401 | `InvalidApiKey` / `invalid_api_key` | 检查 Key 有效性，以及 Key、地域、Base URL 三者是否匹配 |
| 403 | `AccessDenied` / `Arrearage` | 检查业务空间授权、服务开通状态、账户欠费 |
| 404 | `ModelNotFound` / `NotFound` | 核对模型名、部署名、资源 ID 及该地域是否可用 |
| 429 | `Throttling.RateQuota` / `Throttling.AllocationQuota` | 降低频率、并发或单位时间 Token 用量；额度耗尽需扩容 |
| 400 | `InvalidParameter`、`context_length_exceeded` | 按错误消息修正参数、缩短输入并为输出预留 Token |
| 5xx | `InternalError` / `ServiceUnavailable` | 按条目修正配置或退避重试 |

几个高频参数约束：思考模式模型非流式调用需 `enable_thinking=false`；开启思考时 `incremental_output` 必须为 `true`；`thinking_budget` 须为正整数且不超过模型最大思维链长度；不支持流式的模型需 `stream=false`。

排障时记录 **Request ID**（UUID，位于响应 Header 或 Body），也可在控制台「模型监控 > 日志」查询——需先开通推理日志，仅部分地域部分模型支持，数据有分钟级延迟且开通前的历史不可追溯。重试应逐步延长间隔并设置最大次数与总耗时；创建资源/提交任务超时且状态不明时，先查询执行结果再决定是否重提，避免重复计费。完整错误码清单与联系技术支持所需信息见 [错误码](../../raw/model-api-reference/preparations/error-code.md)。

## 来源文档

- [使用 API](../../raw/model-api-reference/preparations.md) · [官网](https://help.aliyun.com/zh/model-studio/preparations)
- [获取与配置 API Key](../../raw/model-api-reference/preparations/get-api-key.md) · [官网](https://help.aliyun.com/zh/model-studio/get-api-key)
- [错误码](../../raw/model-api-reference/preparations/error-code.md) · [官网](https://help.aliyun.com/zh/model-studio/error-code)
- [安装SDK](../../raw/model-api-reference/preparations/install-sdk.md) · [官网](https://help.aliyun.com/zh/model-studio/install-sdk)
- [DashScope SDK Expert](../../raw/model-api-reference/preparations/dashscope-sdk-expert.md) · [官网](https://help.aliyun.com/zh/model-studio/dashscope-sdk-expert)
- [DashScope Python SDK 1.x 历史用法参考](../../raw/model-api-reference/preparations/dashscope-1x-legacy-reference.md) · [官网](https://help.aliyun.com/zh/model-studio/dashscope-1x-legacy-reference)
- [Base URL总览](../../raw/model-api-reference/preparations/base-url.md) · [官网](https://help.aliyun.com/zh/model-studio/base-url)



