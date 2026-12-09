# preparations

调用百炼模型 API 前，需要完成三项准备：获取并配置 API Key、选择与计费方案匹配的 Base URL、安装对应语言的 SDK。本页汇总这些前置步骤的关键参数、限制与常见坑点，具体接口用法请查阅各模型的 API 参考。

## 准备工作清单

| 步骤 | 产出 | 参考文档 |
| --- | --- | --- |
| 1. 获取 API Key | `sk-` 前缀密钥，绑定地域 + 业务空间 | [获取与配置 API Key](../../raw/model-api-reference/preparations/get-api-key.md) |
| 2. 确定 Base URL | 与 API Key 同地域、同计费方案的接入域名 | [Base URL总览](../../raw/model-api-reference/preparations/base-url.md) |
| 3. 安装 SDK | DashScope SDK 或 OpenAI 兼容 SDK | [安装SDK](../../raw/model-api-reference/preparations/install-sdk.md) |
| 4.（可选）排障工具 | SDK Expert CLI、错误码手册 | [DashScope SDK Expert](../../raw/model-api-reference/preparations/dashscope-sdk-expert.md)、[错误码](../../raw/model-api-reference/preparations/error-code.md) |

## 一、API Key

### 创建要点

在目标地域的 API Key 页面创建（如华北2（北京）），需**超级管理员**或**业务空间管理员**角色。创建时三个选项：

- **归属账号**：主账号，或 RAM 用户（用于权责独立、精细化访问控制）。
- **归属业务空间**：默认业务空间可调用该空间部署范围内的全部标准模型；子业务空间仅能调用已获授权的模型。**调优后的模型只能用其所在业务空间的 API Key 调用。**
- **权限**：`全部`（推荐）或 `自定义`（IP 白名单 + 访问模型范围）。

新版 API Key **仅在创建成功时完整显示一次**，关闭弹窗后只能看到脱敏值，未保存则只能重置或重建。

> **注意**：部分旧版 API Key 仍可在列表中直接复制完整明文，以列表是否提供复制入口为准，不要按"一律不可再查看"来设计运维流程。

自动化管理可调用 ModelStudio OpenAPI（`CreateApiKey`、`ListApiKeys`），使用 AccessKey 鉴权，RAM 用户需 `AliyunBailianFullAccess` 或含 `modelstudio:CreateApiKey` 的自定义策略——该路径的 RAM 权限与控制台创建所需的管理员角色相互独立。

### 关键限制

| 项 | 限制 |
| --- | --- |
| API Key 数量 | 账号 + 地域维度最多 50 个（不按业务空间限制） |
| 业务空间数量 | 单主账号最多 20 个（含默认业务空间） |
| 自定义权限可选模型 | 最多 30 个，限于该业务空间已授权模型 |
| IP 白名单 | 最多 50 个地址/网段，英文逗号分隔；IPv6 仅华北2（北京）支持 |
| 有效期 | 长期 Key 无失效时间；临时 API Key 最长 1800 秒 |

### 生命周期注意事项

- **删除即失效且不可恢复**；但已关联的异步任务仍会继续执行并计费，需手动终止。
- RAM 用户被移出业务空间 → Key 失效，重新加入后恢复。
- 在 RAM 控制台删除账号/角色：**2026-03-25 之前**创建的 Key 级联删除且不可恢复；**该日期及之后**创建的 Key 不受影响。删除 RAM 用户前务必确认其名下 Key 的使用情况。
- 禁止在浏览器、移动应用等不可信环境使用长期 Key，改用临时 API Key。

### 配置到环境变量

推荐统一使用 `DASHSCOPE_API_KEY`：

```bash
# Linux / macOS 临时会话
export DASHSCOPE_API_KEY='<YOUR_API_KEY>'

# Linux 永久
echo "export DASHSCOPE_API_KEY='<YOUR_API_KEY>'" >> ~/.bashrc && source ~/.bashrc
```

```powershell
# Windows PowerShell（当前用户永久，需重开窗口生效）
[Environment]::SetEnvironmentVariable("DASHSCOPE_API_KEY", "<YOUR_API_KEY>", [EnvironmentVariableTarget]::User)
```

Windows CMD 用 `setx`（永久）/ `set`（当前会话）；systemd 后台服务建议用 `EnvironmentFile` 加载权限为 `600` 的密钥文件。完整多平台示例见 [获取与配置 API Key](../../raw/model-api-reference/preparations/get-api-key.md)。

## 二、Base URL

**Base URL 必须与同一计费方案的 API Key 配套，否则报 401；各地域 API Key 相互独立，不能跨地域混用。**

按量付费下有三类域名：

| 类型 | 形态（OpenAI 兼容路径 `/compatible-mode/v1`） | 适用场景 |
| --- | --- | --- |
| Dashscope 共享域名 | `https://dashscope.aliyuncs.com/compatible-mode/v1` | 存量调用，支持跨业务空间 Key |
| 业务空间专属域名 | `https://{WorkspaceId}.{region}.maas.aliyuncs.com/compatible-mode/v1` | **生产推荐**，更高吞吐、更低时延、空间级流量隔离；仅限本空间 Key |
| 试用域名 | `https://trial.{region}.maas.aliyuncs.com/compatible-mode/v1` | 临时验证，限流值较小 |

路径规则：OpenAI 兼容 `/compatible-mode/v1`、Anthropic 兼容 `/apps/anthropic`、DashScope 原生 `/api/v1`。

订阅方案有独立域名与**专属 API Key**，且**仅限 Claude Code、Codex 等 AI 工具交互式使用，不能用于后端服务**：

- Token Plan：`https://token-plan.cn-beijing.maas.aliyuncs.com/compatible-mode/v1`
- Coding Plan：`https://coding.dashscope.aliyuncs.com/v1`

> **注意**：地域覆盖不一致——业务空间专属域名支持北京、新加坡、东京、法兰克福、弗吉尼亚、中国香港；而 Dashscope 共享域名表未列东京/法兰克福，试用域名仅列北京、新加坡、中国香港。选型前请以 [Base URL总览](../../raw/model-api-reference/preparations/base-url.md) 的最新表格为准。

## 三、安装 SDK

两条路线：官方 DashScope SDK（Python / Java），或 OpenAI 官方 SDK（Python / Node.js / Java / Go）走兼容接口。

```bash
# Python（需 >= 3.9）
pip install -U openai
pip install -U "dashscope>=2.0.1"

# Node.js
npm install --save openai

# Go（需 1.22+）
go get 'github.com/openai/openai-go/v3'
```

Java 通过 Maven/Gradle 引入 `com.alibaba:dashscope-sdk-java` 或 `com.openai:openai-java`（后者需 Java 8+，推荐 `3.5.0`）。实时语音/多模态 Realtime API 需改用 AOQ SDK。

### 版本选择

- 新项目直接用 **DashScope Python SDK 2.0**（≥ 2.0.1），文档示例均基于 2.0。
- **1.x 已进入冻结维护**（只修缺陷、不增功能），与 2.0 在同一 `dashscope` 包内并存，存量代码可逐步迁移。
- **Assistants / Threads / Runs 系列 API 已随 1.x 下线，服务端不再支持**，勿在新代码中使用。

迁移时的主要行为差异（详见 [DashScope Python SDK 1.x 历史用法参考](../../raw/model-api-reference/preparations/dashscope-1x-legacy-reference.md)）：

| 维度 | 1.x | 2.0 |
| --- | --- | --- |
| 客户端 | 模块级全局变量 `dashscope.api_key` | `dashscope.Client(api_key=..., workspace=..., region=...)` |
| 文本生成 | `Generation.call` | `client.chat.completions.create` |
| 错误处理 | 自查 `response.status_code` / `code` | 抛 `DashScopeError`（可用 `Client(raise_on_error=False)` 还原信封风格） |
| 响应结构 | `response.output.choices[...]` | 扁平化 `response.choices[...]`，另有 `output_text`、`job.succeeded` |
| 流式 | 默认全量重放，需 `incremental_output=True` | 一律增量（应用调用保留该开关） |
| 异步等待 | `wait` 无限等待 | `jobs.wait` 默认 24h 预算 + 指数退避，FAILED 抛异常 |
| 额外参数 | 直接透传 | 走 `parameters={...}`（图像素材走 `extra_input=`） |

> **注意**：视频生成的 [prompt](../guides/prompt.md) 扩写默认值发生变化——1.x `extend_prompt` 默认 `True`，2.0 改名为 `prompt_extend` 且缺省由服务端决定。依赖旧行为的调用需显式传 `prompt_extend=True`。

> **注意**：SDK Expert 文档要求 dashscope ≥ 1.27.3 并以 1.x 风格描述能力，而安装文档已切换到 2.0.1+ 基线。两者版本号体系不同，使用 SDK Expert 前请确认本机实际安装版本（它会自行校验并提示升级）。

## 四、排障准备

### SDK Expert（可选）

dashscope Python SDK 内置的智能助手 CLI，可查接口文档、生成校验过版本的示例代码、读源码定位报错根因并生成 diff 修复。

```bash
pip install -U "dashscope[acli]"        # 多模态/非通义模型用 dashscope[acli-all]
dashscope                               # 进入交互式会话
dashscope expert "如何用 SDK 开发业务"    # 一次性提问
```

常用 skill：`api-doc`、`sdk-example`、`error-code`、`diagnose`、`explain-code`。CLI 能力由独立包 `dashscope-agenticx` 提供，也可 `pip install -U dashscope-agenticx` 后用 `agenticx` 命令。

使用前须知：需联网并消耗 token 计费；诊断时**代码内容会发送给模型推理**，敏感数据请脱敏；改文件前会生成 diff 征求确认，可回滚；生成的代码上生产前仍需自行审查配额、并发与错误处理。

### 错误码速查

| HTTP | 典型错误码 | 首要排查方向 |
| --- | --- | --- |
| 401 | `InvalidApiKey` / `invalid_api_key` | Key 是否有效，Key / 地域 / Base URL 是否匹配 |
| 403 | `AccessDenied` / `Arrearage` | 权限、服务开通状态、同步/异步调用方式、账户欠费 |
| 404 | `ModelNotFound` / `NotFound` | 模型名、部署名、资源 ID、该地域是否可用 |
| 429 | `Throttling.RateQuota` / `insufficient_quota` | 降频率/并发/Token 用量；免费额度或资源上限 |
| 400 | `InvalidParameter`、`context_length_exceeded` | 参数取值范围、输入长度、流式约束 |
| 5xx | `InternalError` / `ServiceUnavailable` | 修正输入或稍后重试 |

几个高频的参数约束：思考模式模型非流式调用需 `enable_thinking=false`，开启思考时 `incremental_output` 必须为 `true`；部分模型仅支持流式（`stream=true`）。

排障时请记录 **Request ID**（UUID，位于响应 Header 或 Body），或在**模型监控 → 日志**页签查询（需先开通推理日志，仅部分地域部分模型支持，分钟级延迟且不可追溯开通前的记录）。重试应逐步延长间隔并设置最大次数与总耗时；创建资源/提交任务超时且状态不明时，先查询执行结果再决定是否重提，避免重复计费。完整条目见 [错误码](../../raw/model-api-reference/preparations/error-code.md)。

## 来源文档

- [获取与配置 API Key](../../raw/model-api-reference/preparations/get-api-key.md) · [官网](https://help.aliyun.com/zh/model-studio/get-api-key)
- [使用 API](../../raw/model-api-reference/preparations.md) · [官网](https://help.aliyun.com/zh/model-studio/preparations)
- [错误码](../../raw/model-api-reference/preparations/error-code.md) · [官网](https://help.aliyun.com/zh/model-studio/error-code)
- [DashScope SDK Expert](../../raw/model-api-reference/preparations/dashscope-sdk-expert.md) · [官网](https://help.aliyun.com/zh/model-studio/dashscope-sdk-expert)
- [安装SDK](../../raw/model-api-reference/preparations/install-sdk.md) · [官网](https://help.aliyun.com/zh/model-studio/install-sdk)
- [DashScope Python SDK 1.x 历史用法参考](../../raw/model-api-reference/preparations/dashscope-1x-legacy-reference.md) · [官网](https://help.aliyun.com/zh/model-studio/dashscope-1x-legacy-reference)
- [Base URL总览](../../raw/model-api-reference/preparations/base-url.md) · [官网](https://help.aliyun.com/zh/model-studio/base-url)


