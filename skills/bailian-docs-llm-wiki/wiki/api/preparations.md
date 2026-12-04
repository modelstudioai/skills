# preparations

调用百炼模型 API 前，需要完成三项准备：获取并配置 API Key、选择与地域和计费方案匹配的 Base URL、安装对应语言的 SDK。本页汇总这些前置步骤的关键参数、限制与常见排障入口，供开发者快速接入。

## 一、获取与配置 API Key

在目标地域的控制台 API Key 页面创建 Key（`sk-` 前缀）。**各地域的接入域名、API Key 和模型列表相互独立，不能跨地域混用**。创建时需确认归属账号（主账号或 RAM 用户）、归属业务空间和权限范围；新版 API Key 仅在创建成功时完整显示一次，关闭对话框后无法再次查看明文，请立即保存。详见 [获取与配置 API Key](../../raw/model-api-reference/preparations/get-api-key.md)。

推荐将 Key 写入环境变量 `DASHSCOPE_API_KEY`，避免硬编码：

```bash
# Linux / macOS 临时生效
export DASHSCOPE_API_KEY='<YOUR_API_KEY>'

# Linux 永久生效
echo "export DASHSCOPE_API_KEY='<YOUR_API_KEY>'" >> ~/.bashrc && source ~/.bashrc
```

Windows 可用 `setx DASHSCOPE_API_KEY "<YOUR_API_KEY>"`（新会话生效）或 PowerShell 的 `[Environment]::SetEnvironmentVariable(...)`。修改永久环境变量后需重启 IDE、终端或应用才能读取到。

关键限制：

| 项目 | 限制 |
| --- | --- |
| API Key 数量 | 账号 + 地域维度最多 50 个（不按业务空间计） |
| 业务空间数量 | 单主账号最多 20 个（含默认业务空间） |
| 自定义权限可选模型 | 最多 30 个，限于该业务空间已授权模型 |
| IP 白名单 | 最多 50 个地址/网段；IPv6 仅华北2（北京）支持 |
| 有效期 | 长期 Key 无失效时间；临时 API Key 最长 1800 秒 |

权限由**归属业务空间**决定，同一空间内的 Key 权限相同，无需按模型类型分别创建 Key。调优后的模型只能用其所在业务空间的 Key 调用。客户端代码（浏览器、移动应用）等不可信环境请使用临时 API Key。

> **注意**：RAM 用户删除对 API Key 的影响以 2026 年 3 月 25 日为分界——此前创建的 Key 随 RAM 用户级联删除且不可恢复，此后创建的 Key 不受影响。另外，删除 API Key 不会终止其已关联的异步任务，任务仍会执行并计费，需手动终止。

## 二、选择 Base URL

Base URL 必须与**同一计费方案、同一地域**的 API Key 配套使用，否则返回 401。按量付费场景有三类域名，完整地域对照见 [Base URL总览](../../raw/model-api-reference/preparations/base-url.md)：

- **DashScope 共享域名**：如 `https://dashscope.aliyuncs.com/compatible-mode/v1`，支持跨业务空间 Key，可继续使用但建议迁移。
- **业务空间专属域名**：`https://{WorkspaceId}.{region}.maas.aliyuncs.com/compatible-mode/v1`，仅限本空间 Key，生产环境推荐（更高吞吐、流量隔离）。
- **试用域名**：`https://trial.{region}.maas.aliyuncs.com/compatible-mode/v1`，限流值较小，仅用于临时验证。

路径规则：OpenAI 兼容用 `/compatible-mode/v1`，Anthropic 兼容用 `/apps/anthropic`，DashScope 原生 API 用 `/api/v1`。

Token Plan（`token-plan.cn-beijing.maas.aliyuncs.com`）与 Coding Plan（`coding.dashscope.aliyuncs.com`）使用各自的专属 API Key，**仅限 Claude Code、Codex 等 AI 工具交互式使用，不能用于后端服务**。

## 三、安装 SDK

两条路线：官方 DashScope SDK（Python、Java）或 OpenAI 官方多语言 SDK（走 [OpenAI 兼容接口](../concepts/openai-compatible-api.md)）。版本要求与安装命令见 [安装SDK](../../raw/model-api-reference/preparations/install-sdk.md)。

```bash
# Python（需 >= 3.9）
pip install -U openai
pip install -U "dashscope>=2.0.1"

# Node.js
npm install --save openai

# Go（需 1.22+）
go get 'github.com/openai/openai-go/v3'
```

Java 通过 Maven/Gradle 引入 `com.alibaba:dashscope-sdk-java` 或 `com.openai:openai-java`（推荐 3.5.0，需 Java 8+）。Realtime API 的实时语音/多模态模型需使用 AOQ SDK，不在上述包内。

> **注意**：文档示例均基于 DashScope Python SDK 2.0，须安装 **2.0.1 及以上**；1.x 已进入冻结维护（只修缺陷、不增功能），Assistants / Threads / Runs 系列 API 已随 1.x 下线，服务端不再支持。1.x 与 2.0 在同一 `dashscope` 包内并存，存量项目可逐步迁移，对照表见 [DashScope Python SDK 1.x 历史用法参考](../../raw/model-api-reference/preparations/dashscope-1x-legacy-reference.md)。

### 1.x → 2.0 迁移要点

- **鉴权**：模块级全局变量 `dashscope.api_key` 改为 `dashscope.Client(api_key=..., workspace=..., region=...)`；优先级为构造参数 > `dashscope.settings` > 环境变量 > `~/.dashscope/config.toml`。
- **错误处理**：由自查 `response.status_code` 改为默认抛 `DashScopeError`（含 `code`/`status_code`/`request_id`）；需信封风格可传 `Client(raise_on_error=False)`。
- **[流式输出](../concepts/streaming-output.md)**：1.x 默认每帧重放全量文本，2.0 一律增量；百炼应用调用保留 `incremental_output` 开关。
- **响应结构**：`response.output.choices[...]` 扁平化为 `response.choices[...]`，新增 `output_text`、`job.succeeded` 等便捷取值。
- **异步等待**：1.x `wait` 无限等待，2.0 `jobs.wait` 默认 24 小时预算 + 指数退避，任务 FAILED 抛异常。
- **签名外参数**：2.0 方法为封闭具名签名，模型专属参数改走 `parameters={...}`（图像素材走 `extra_input=`）。
- **默认值变化**：视频生成 `extend_prompt`（1.x 默认 `True`）改名 `prompt_extend` 且缺省由服务端决定，依赖旧默认需显式传 `True`。

## 四、辅助工具：SDK Expert

DashScope Python SDK（≥ 1.27.3）内置的 CLI 智能助手，可按自然语言需求生成校验过版本的代码，或读取源码定位报错根因。用法见 [DashScope SDK Expert](../../raw/model-api-reference/preparations/dashscope-sdk-expert.md)。

```bash
pip install -U "dashscope[acli]"        # 多模态/非通义模型用 dashscope[acli-all]
dashscope                               # 进入交互式会话
dashscope expert "用 qwen-plus 流式输出并统计 token 消耗"
```

常用 skill：`api-doc`（查接口）、`sdk-example`（生成示例）、`error-code`（错误码解释）、`diagnose`（读文件定位根因）、`explain-code`。修改文件前会生成 diff 供确认，支持回滚。

使用前需配置 `DASHSCOPE_API_KEY` 与 `DASHSCOPE_HTTP_BASE_URL`（业务空间专属域名形式）。注意：必须联网且消耗 token 计费；诊断时贴附的代码会发送给模型推理，敏感数据请自行脱敏；生成的代码上生产前需自行审查配额、并发与错误处理。

## 五、调用失败排障

按 HTTP 状态码定位方向，具体错误码与解决方案见 [错误码](../../raw/model-api-reference/preparations/error-code.md)：

| 状态码 | 典型错误码 | 排查方向 |
| --- | --- | --- |
| 401 | `InvalidApiKey` / `invalid_api_key` | Key 是否有效，Key、地域、Base URL 是否匹配 |
| 403 | `AccessDenied`、`Arrearage` | 访问权限、服务开通状态、同步/异步调用方式、账户欠费 |
| 404 | `ModelNotFound`、`NotFound` | 模型名/部署名/资源 ID、模型在该地域是否可用、请求路径 |
| 429 | `Throttling.RateQuota`、`insufficient_quota` | 降低频率、并发或单位时间 Token 用量；检查免费额度 |
| 400 | `InvalidParameter`、`context_length_exceeded` | 参数取值范围、请求结构、输入长度 |
| 5xx | `InternalError`、`ServiceUnavailable` | 修正输入或稍后重试 |
| 无响应 | 客户端连接错误 | 网络连通性、代理、超时配置 |

常见参数约束：`temperature ∈ [0.0, 2.0)`、`top_p ∈ (0.0, 1.0]`、`max_tokens ∈ [1, 模型最大输出 Token]`；思考模式模型非流式调用须设 `enable_thinking=false`，开启思考时 `incremental_output` 必须为 `true`；部分模型仅支持[流式输出](../concepts/streaming-output.md)。

重试策略：限流或临时错误采用逐步延长间隔的退避重试，并设置最大重试次数与总耗时上限。**创建资源、提交任务类请求超时且状态不明时，先用已返回的任务 ID 查询执行结果，再决定是否重提**，避免重复创建。

排障时记录 Request ID（UUID 格式，位于响应 Header 或 Body）。未记录可在控制台**模型监控 > 日志**页签查询，但需先开通推理日志，仅支持部分地域的部分模型，且开通前的历史调用不可追溯。联系技术支持时提供状态码、错误码、错误消息、Request ID、发生时间与时区、地域、模型名、端点路径、SDK 版本及是否流式/异步，并移除 API Key、Authorization 等凭证信息。

## 来源文档

- [错误码](../../raw/model-api-reference/preparations/error-code.md)
- [获取与配置 API Key](../../raw/model-api-reference/preparations/get-api-key.md)
- [安装SDK](../../raw/model-api-reference/preparations/install-sdk.md)
- [DashScope SDK Expert](../../raw/model-api-reference/preparations/dashscope-sdk-expert.md)
- [DashScope Python SDK 1.x 历史用法参考](../../raw/model-api-reference/preparations/dashscope-1x-legacy-reference.md)
- [Base URL总览](../../raw/model-api-reference/preparations/base-url.md)


