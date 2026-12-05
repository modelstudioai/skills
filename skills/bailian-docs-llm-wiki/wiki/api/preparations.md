# preparations

调用百炼模型 API 前，需要完成三项准备：获取并配置 API Key、选择与地域和计费方案匹配的 Base URL、安装对应语言的 SDK。本页汇总这些前置步骤的关键参数、限制与常见排障入口，适用于通过 HTTP、[OpenAI 兼容接口](../concepts/openai-compatible-interface.md)或 DashScope SDK 接入的开发者。整体流程见 [使用 API](../../raw/model-api-reference/preparations.md)。

## 一、获取与配置 API Key

### 创建

在目标地域的控制台 API Key 页面创建（如华北2（北京））。**每个地域有独立的接入域名、API Key 和模型列表，不能跨地域混用。** 创建时需确认三个选项：

| 选项 | 说明 |
| --- | --- |
| 归属账号 | 主账号，或 RAM 用户（`username@<AccountAlias>.onaliyun.com`），用于权责隔离 |
| 归属业务空间 | 默认业务空间可调用全部标准模型；子业务空间仅能调用已授权模型 |
| 权限 | `全部`（推荐）或 `自定义`（限定可访问 IP 与模型范围） |

创建需具备超级管理员或业务空间管理员角色。新版 API Key **仅在创建成功时完整显示一次**，关闭弹窗后只能看到脱敏值，未保存则只能重置或重建。自动化管理可调用 ModelStudio OpenAPI（`CreateApiKey`、`ListApiKeys`），使用 AccessKey 鉴权，RAM 用户需 `AliyunBailianFullAccess` 或含 `modelstudio:CreateApiKey` 的自定义策略。详见 [获取与配置 API Key](../../raw/model-api-reference/preparations/get-api-key.md)。

> **注意**：部分旧版 API Key 仍可在列表中直接复制完整明文，以列表是否提供复制入口为准；不要依赖该行为编写运维流程。

### 配置到环境变量

SDK 与 cURL 示例统一读取 `DASHSCOPE_API_KEY`：

```bash
# Linux / macOS 临时生效
export DASHSCOPE_API_KEY='<YOUR_API_KEY>'

# Linux 永久生效
echo "export DASHSCOPE_API_KEY='<YOUR_API_KEY>'" >> ~/.bashrc && source ~/.bashrc
```

```powershell
# Windows PowerShell（当前会话）
$env:DASHSCOPE_API_KEY = "<YOUR_API_KEY>"
# 永久（需新开窗口生效）
[Environment]::SetEnvironmentVariable("DASHSCOPE_API_KEY", "<YOUR_API_KEY>", [EnvironmentVariableTarget]::User)
```

Windows CMD 用 `set`（临时）/ `setx`（永久）；systemd 后台服务建议用 `EnvironmentFile` 加载密钥文件并 `chmod 600`。第三方客户端（Chatbox、Cline、Claude Code）中除 API Key 外还需填写 Base URL 与模型名。

**禁止在浏览器、移动应用等不可信环境使用长期 API Key**，改用临时 API Key（最长 1800 秒）。

### 时效性与配额

- API Key 本身无失效时间；删除后立即失效且不可恢复。
- 数量：账号 + 地域维度最多 **50 个**（不按业务空间限制）；单主账号最多 **20 个**业务空间（含默认）。
- 自定义权限可选模型最多 **30 个**，且限于该业务空间已授权模型。
- IP 白名单最多 **50 个**地址/网段，英文逗号分隔；IPv6 仅华北2（北京）支持。
- RAM 用户被移出业务空间后其 Key 失效，重新加入即恢复。
- 删除 API Key **不会终止已提交的异步任务**，任务仍会执行并计费，需手动终止。

> **注意**：RAM 用户删除时的级联行为按创建时间分界——2026 年 3 月 25 日**之前**创建的 API Key 随 RAM 用户删除而不可恢复地删除；该日期**及之后**创建的不再级联，删除 RAM 用户后仍有效。清理账号前务必核对 Key 的创建时间。

调优后部署的模型只能用其所在业务空间的 API Key 调用。若 Key 无法调用目标模型，排查顺序为：业务空间模型授权 → Key 的自定义模型范围 → IP 白名单。

## 二、选择 Base URL

Base URL 必须与**同一计费方案**的 API Key 配套，否则返回 401。路径后缀决定协议：`/compatible-mode/v1`（OpenAI 兼容）、`/apps/anthropic`（Anthropic 兼容）、`/api/v1`（DashScope 原生）。

| 类型 | 域名形态（北京为例） | 适用场景 |
| --- | --- | --- |
| Dashscope 共享域名 | `https://dashscope.aliyuncs.com/compatible-mode/v1` | 存量调用，支持跨业务空间 Key |
| 业务空间专属域名 | `https://{WorkspaceId}.cn-beijing.maas.aliyuncs.com/compatible-mode/v1` | **生产推荐**，更高吞吐、更低时延、空间级流量隔离；仅限本空间 Key |
| 试用域名 | `https://trial.cn-beijing.maas.aliyuncs.com/compatible-mode/v1` | 临时验证，限流值较小 |
| Token Plan | `https://token-plan.cn-beijing.maas.aliyuncs.com/compatible-mode/v1` | 仅 AI 工具交互式使用 |
| Coding Plan | `https://coding.dashscope.aliyuncs.com/v1` | 仅 AI 工具交互式使用 |

其他地域 region ID：新加坡 `ap-southeast-1`、日本（东京）`ap-northeast-1`、德国（法兰克福）`eu-central-1`、美国（弗吉尼亚）`us-east-1`、中国香港 `cn-hongkong`。共享域名各地域前缀不同（`dashscope-intl`、`dashscope-us`、`cn-hongkong.dashscope`）。完整对照表见 [Base URL总览](../../raw/model-api-reference/preparations/base-url.md)。

> **注意**：Token Plan / Coding Plan 的 Base URL 与专属 API Key **不能用于后端服务**，仅供 Claude Code、Codex 等工具交互式使用；且 Coding Plan 的 OpenAI 兼容路径是 `/v1` 而非 `/compatible-mode/v1`，直接套用其他方案的拼接规则会 404。

> **注意**：共享域名官方建议迁移至业务空间专属域名，但两者当前均可用；文档中「各地域可用模型列表」并不一致（如日本、德国仅出现在专属域名表中），选型时以目标地域实际模型清单为准。

## 三、安装 SDK

两条路线：DashScope 官方 SDK（Python / Java，覆盖全部原生能力）或 OpenAI 官方 SDK（多语言，走兼容接口）。

| 语言 | 包 | 最低运行时 / 版本要求 |
| --- | --- | --- |
| Python | `pip install -U openai` | Python ≥ 3.9 |
| Python | `pip install -U "dashscope>=2.0.1"` | 文档示例基于 DashScope SDK 2.0 |
| Java | `com.alibaba:dashscope-sdk-java` | Maven / Gradle 引入最新版 |
| Java | `com.openai:openai-java`（推荐 `3.5.0`） | Java 8+ |
| Node.js | `npm install --save openai` | 失败可切换 npmmirror 源 |
| Go | `go get github.com/openai/openai-go/v3` | Go 1.22+ |

实时语音 / 多模态 Realtime API 需另行下载 AOQ SDK，不在上述包内。安装命令与后续模型入口见 [安装SDK](../../raw/model-api-reference/preparations/install-sdk.md)。

### 1.x 与 2.0 的选择

新项目直接用 2.0；1.x 已进入冻结维护（只修缺陷、不增功能），两者在同一 `dashscope` 包内并存（2.0.1 起），可逐步迁移。核心差异：

| 维度 | 1.x | 2.0 |
| --- | --- | --- |
| 客户端 | 模块级全局变量 `dashscope.api_key` | `dashscope.Client(api_key=..., workspace=..., region=...)` |
| 文本生成 | `Generation.call` | `client.chat.completions.create` |
| 错误处理 | 自查 `response.status_code` / `code` | 抛 `DashScopeError`（可 `Client(raise_on_error=False)` 关闭） |
| 响应结构 | `response.output.choices[...]` | 扁平化 `response.choices[...]`，另有 `output_text` |
| 流式 | 默认全量重放，需 `incremental_output=True` | 一律增量（应用调用保留该开关） |
| 异步等待 | `wait` 无限等待 | `jobs.wait` 默认 24h 预算、指数退避、FAILED 抛异常 |
| 模型专属参数 | 直接透传 | 走 `parameters={...}`（图像素材走 `extra_input=`） |

配置优先级（2.0）：构造参数 > `dashscope.settings` > 环境变量 > `~/.dashscope/config.toml`。完整迁移对照见 [DashScope Python SDK 1.x 历史用法参考](../../raw/model-api-reference/preparations/dashscope-1x-legacy-reference.md)。

> **注意**：Assistants / Threads / Runs 系列 API 已随 1.x 下线，**服务端不再支持**，新代码请勿使用。另 `VideoSynthesis.extend_prompt`（1.x 默认 `True`）在 2.0 改名为 `prompt_extend` 且缺省由服务端决定，依赖旧默认值的调用需显式传 `prompt_extend=True`。

## 四、辅助工具：SDK Expert

`dashscope[acli]` 提供的交互式 CLI，可按自然语言需求生成校验过本机 SDK 版本的代码，或读取源码定位报错根因。

```bash
pip install -U "dashscope[acli]"        # 多模态/非通义模型用 dashscope[acli-all]
export DASHSCOPE_HTTP_BASE_URL=https://{workspace-id}.{region}.maas.aliyuncs.com/api/v1
dashscope                               # 进入交互会话
dashscope expert "如何用 SDK 开发业务"   # 一次性提问
```

常用 skill：`api-doc`（查接口）、`sdk-example`（生成示例）、`error-code`（错误码解释）、`diagnose`（读文件定位根因）、`explain-code`。修改文件前会生成 diff 供确认，支持回滚。

限制：必须联网并配置有效 API Key，推理消耗 token 按百炼计费；贴附或诊断的代码会发送至模型，敏感数据需自行脱敏；仅校验 Python SDK 版本。用法详见 [DashScope SDK Expert](../../raw/model-api-reference/preparations/dashscope-sdk-expert.md)。

> **注意**：SDK Expert 随 SDK **1.27.3** 引入，但其 CLI 能力已独立为 `dashscope-agenticx` 包，原 `python -m dashscope.acli` 入口改为 `python -m dashscope_agenticx`（或 `agenticx`）。旧文档中的入口写法已过时；`dashscope expert` 要求两个包安装在同一 Python 环境。

## 五、调用前自检与常见错误

发起首次调用前逐项确认：API Key 有效且未删除 → Key 所属地域与 Base URL 一致 → Base URL 与计费方案匹配 → 目标模型在该地域与该业务空间已授权 → 请求路径协议后缀正确。

高频错误速查（完整列表见 [错误码](../../raw/model-api-reference/preparations/error-code.md)）：

| HTTP | 错误码 | 处理方向 |
| --- | --- | --- |
| 401 | `InvalidApiKey` / `invalid_api_key` | Key 有效性、地域与 Base URL 是否匹配 |
| 403 | `AccessDenied` / `Arrearage` | 权限、服务开通状态、账号欠费 |
| 404 | `ModelNotFound` / `NotFound` | 模型名、部署名、地域可用性、请求路径 |
| 429 | `Throttling.RateQuota` / `AllocationQuota` | 降频率与并发；额度耗尽需扩容 |
| 400 | `InvalidParameter` | 参数取值与调用方式（如思考模式需 `stream=true` 且 `incremental_output=true`） |
| 400 | `context_length_exceeded` | 缩短输入，为输出预留 Token |
| 5xx | `InternalError` / `ServiceUnavailable` | 按条目修正输入或稍后重试 |

排障要点：记录响应 Header/Body 中的 **Request ID**（UUID）；未记录时可在模型监控的日志页签查询，但需先开通推理日志，仅部分地域部分模型支持，且开通前的历史调用不可追溯。重试须逐步延长间隔并设置最大次数与总耗时；创建资源/提交任务超时且状态不明时，先用任务 ID 查询结果再决定是否重提，避免重复计费。

## 来源文档

- [使用 API](../../raw/model-api-reference/preparations.md) · [官网](https://help.aliyun.com/zh/model-studio/preparations)
- [获取与配置 API Key](../../raw/model-api-reference/preparations/get-api-key.md) · [官网](https://help.aliyun.com/zh/model-studio/get-api-key)
- [错误码](../../raw/model-api-reference/preparations/error-code.md) · [官网](https://help.aliyun.com/zh/model-studio/error-code)
- [安装SDK](../../raw/model-api-reference/preparations/install-sdk.md) · [官网](https://help.aliyun.com/zh/model-studio/install-sdk)
- [DashScope Python SDK 1.x 历史用法参考](../../raw/model-api-reference/preparations/dashscope-1x-legacy-reference.md) · [官网](https://help.aliyun.com/zh/model-studio/dashscope-1x-legacy-reference)
- [DashScope SDK Expert](../../raw/model-api-reference/preparations/dashscope-sdk-expert.md) · [官网](https://help.aliyun.com/zh/model-studio/dashscope-sdk-expert)
- [Base URL总览](../../raw/model-api-reference/preparations/base-url.md) · [官网](https://help.aliyun.com/zh/model-studio/base-url)


