# preparations

调用百炼模型 API 前，需要完成三项准备：获取并配置 API Key、选择与地域/计费方案匹配的 Base URL、安装对应语言的 SDK。本页汇总这些前置步骤的关键信息、参数限制与常见坑点，具体接口用法请进入各模型的 API 参考页。整体入口见 [使用 API](../../raw/model-api-reference/preparations.md)。

## 一、准备工作总览

| 步骤 | 产出 | 参考文档 |
| --- | --- | --- |
| 1. 获取 API Key | `sk-` 前缀密钥，绑定地域 + 业务空间 | [获取与配置 API Key](../../raw/model-api-reference/preparations/get-api-key.md) |
| 2. 确定 Base URL | 与地域、计费方案配套的接入域名 | [Base URL总览](../../raw/model-api-reference/preparations/base-url.md) |
| 3. 安装 SDK | DashScope SDK 或 OpenAI 兼容 SDK | [安装SDK](../../raw/model-api-reference/preparations/install-sdk.md) |
| 4.（可选）排障工具 | SDK Expert CLI、错误码速查 | [DashScope SDK Expert](../../raw/model-api-reference/preparations/dashscope-sdk-expert.md)、[错误码](../../raw/model-api-reference/preparations/error-code.md) |

**核心约束：API Key、地域、Base URL、计费方案四者必须匹配，跨地域或跨计费方案混用会返回 401。**

## 二、获取与配置 API Key

### 创建流程

1. 进入目标地域的 API Key 页面（如华北2（北京）），单击**创建 API Key**。
2. 配置三项属性：
   - **归属账号**：主账号，或 RAM 用户（用于权责独立）。
   - **归属业务空间**：默认业务空间可调用全部标准模型；子业务空间只能调用已授权模型。
   - **权限**：`全部`（推荐）或 `自定义`（IP 白名单 + 访问模型范围）。
3. **创建成功后立即复制保存**。新版 API Key 仅在创建时完整显示一次，关闭弹窗后只能看到脱敏值，遗失只能重置或重建。

创建操作需**超级管理员**或**业务空间管理员**角色。自动化管理可调用 ModelStudio OpenAPI（`CreateApiKey` / `ListApiKeys`），使用 AccessKey 鉴权，RAM 用户需 `AliyunBailianFullAccess` 或含 `modelstudio:CreateApiKey` 的自定义策略——该权限与控制台角色相互独立。

### 配置到环境变量

推荐统一使用环境变量名 `DASHSCOPE_API_KEY`，SDK 会自动读取。

```bash
# Linux / macOS 临时生效
export DASHSCOPE_API_KEY='<YOUR_API_KEY>'

# Linux 永久生效
echo "export DASHSCOPE_API_KEY='<YOUR_API_KEY>'" >> ~/.bashrc && source ~/.bashrc
```

```powershell
# Windows PowerShell 永久生效（需重开窗口）
[Environment]::SetEnvironmentVariable("DASHSCOPE_API_KEY", "<YOUR_API_KEY>", [EnvironmentVariableTarget]::User)
```

后台服务部署建议用 systemd `EnvironmentFile` 加载密钥文件，并 `chmod 600` 限制读取权限。第三方客户端（Chatbox、Cline、Claude Code 等）则需在界面中同时填入 API Key、Base URL 和模型名。

> **注意**：不要在浏览器、移动应用等不可信客户端中使用长期 API Key，改用临时 API Key（最长 1800 秒）。详见 [获取与配置 API Key](../../raw/model-api-reference/preparations/get-api-key.md)。

### 关键限制

| 项目 | 限制 |
| --- | --- |
| API Key 数量 | 账号 + 地域维度最多 50 个（不按业务空间计） |
| 业务空间数量 | 单主账号最多 20 个（含默认业务空间） |
| 自定义权限可选模型 | 最多 30 个，且限于该业务空间已授权模型 |
| IP 白名单 | 最多 50 个地址/网段，英文逗号分隔；IPv6 仅华北2（北京）支持 |
| 有效期 | 长期 Key 无失效时间；临时 Key 最长 1800 秒 |

### 生命周期注意事项

- **主动删除**：立即失效、不可恢复。
- **移出业务空间**：Key 失效，重新加入后恢复。
- **删除 RAM 用户**：2026-03-25 之前创建的 Key 会被级联删除且不可恢复；该日期及之后创建的 Key 不受影响。
- **异步任务**：删除 Key 不会终止其已提交的异步任务，任务仍会执行并计费，需手动终止。
- **调优模型**：只能用其所在业务空间的 API Key 调用。

## 三、选择 Base URL

按计费方案分为四类，路径后缀决定协议：`/compatible-mode/v1`（OpenAI 兼容）、`/apps/anthropic`（Anthropic 兼容）、`/api/v1`（DashScope 原生）。

| 类型 | 域名形态（北京为例） | 适用场景 |
| --- | --- | --- |
| Dashscope 共享域名 | `https://dashscope.aliyuncs.com/compatible-mode/v1` | 存量调用，支持跨业务空间 Key |
| 业务空间专属域名 | `https://{WorkspaceId}.cn-beijing.maas.aliyuncs.com/compatible-mode/v1` | **生产推荐**，更高吞吐、更低时延、流量隔离；仅限本空间 Key |
| 试用域名 | `https://trial.cn-beijing.maas.aliyuncs.com/compatible-mode/v1` | 临时验证，限流值较小 |
| Token Plan / Coding Plan | `https://token-plan.cn-beijing.maas.aliyuncs.com/...`、`https://coding.dashscope.aliyuncs.com/v1` | 仅限 Claude Code、Codex 等工具交互式使用，**不能用于后端服务**，须用各自专属 Key |

覆盖地域：共享域名支持北京、新加坡、美国（弗吉尼亚）、中国香港；专属域名额外支持日本（东京）、德国（法兰克福）。完整对照表见 [Base URL总览](../../raw/model-api-reference/preparations/base-url.md)。

> **注意**：共享域名当前仍可用，但官方建议迁移至业务空间专属域名；新项目请直接使用专属域名，避免后续二次改造。

## 四、安装 SDK

两条技术路线：**DashScope 原生 SDK**（Python / Java，覆盖全部能力域）与 **OpenAI 兼容 SDK**（Python / Node.js / Java / Go，仅覆盖兼容接口支持的模型）。

| 语言 | SDK | 安装命令 / 依赖 | 版本要求 |
| --- | --- | --- | --- |
| Python | OpenAI | `pip install -U openai` | Python ≥ 3.9 |
| Python | DashScope | `pip install -U "dashscope>=2.0.1"` | Python ≥ 3.9 |
| Java | DashScope | `com.alibaba:dashscope-sdk-java` | — |
| Java | OpenAI | `com.openai:openai-java`（推荐 3.5.0） | Java 8+ |
| Node.js | OpenAI | `npm install --save openai` | — |
| Go | OpenAI | `go get github.com/openai/openai-go/v3` | Go 1.22+ |

国内网络受限时可配置镜像：npm 用 `registry.npmmirror.com`，Go 用 `GOPROXY=https://mirrors.aliyun.com/goproxy/,direct`。实时语音/多模态 Realtime API 需另行下载 AOQ SDK，安装细节见 [安装SDK](../../raw/model-api-reference/preparations/install-sdk.md)。

### DashScope Python SDK 2.0 与 1.x

新项目一律使用 2.0；1.x 已进入冻结维护（只修缺陷、不加功能），两者在同一个 `dashscope` 包内并存，可渐进迁移。主要差异：

| 维度 | 1.x | 2.0 |
| --- | --- | --- |
| 客户端 | 模块级全局变量 `dashscope.api_key` | `dashscope.Client(api_key=..., workspace=..., region=...)` |
| 文本生成 | `Generation.call` | `client.chat.completions.create` |
| 错误处理 | 检查 `response.status_code` / `.code` | 抛 `DashScopeError`（可 `Client(raise_on_error=False)` 关闭） |
| 响应结构 | `response.output.choices[...]` | 扁平化 `response.choices[...]`，另有 `output_text` 等便捷属性 |
| 流式 | 默认全量重放，需 `incremental_output=True` | 一律增量（应用调用保留该开关） |
| 异步等待 | `wait` 无限等待 | `jobs.wait` 默认 24h 预算 + 指数退避，FAILED 抛异常 |
| 模型专属参数 | 直接透传 | 走 `parameters={...}`（图像素材走 `extra_input=`） |

> **注意**：Assistants / Threads / Runs 系列 API 已随 1.x 下线，服务端不再支持，请勿在新代码中使用。另外视频生成的 `extend_prompt`（1.x 默认 `True`）在 2.0 改名为 `prompt_extend` 且缺省由服务端决定，依赖旧默认值的调用需显式传参。完整迁移对照见 [DashScope Python SDK 1.x 历史用法参考](../../raw/model-api-reference/preparations/dashscope-1x-legacy-reference.md)。

> **注意**：SDK Expert 文档标注最低版本为 `dashscope>=1.27.3`，而安装文档要求示例基于 `>=2.0.1`。二者不冲突（同包并存），但若想同时使用 2.0 接口与 SDK Expert，安装 2.0.1 及以上版本即可。

## 五、辅助工具：SDK Expert

`dashscope` 内置的交互式 CLI 助手，可根据自然语言需求生成校验过本机 SDK 版本的可运行代码，或读取源码定位报错根因。

```bash
pip install -U "dashscope[acli]"        # 多模态/非通义模型用 dashscope[acli-all]
export DASHSCOPE_API_KEY=sk-xxxxxxxx
export DASHSCOPE_HTTP_BASE_URL=https://{workspace-id}.{region}.maas.aliyuncs.com/api/v1
dashscope                               # 进入交互式会话
dashscope expert "如何用 SDK 开发业务"    # 一次性提问
```

常用 skill：`api-doc`（查接口）、`sdk-example`（生成示例）、`error-code`（错误码解释）、`diagnose`（读文件定位根因）、`explain-code`。CLI 能力已独立为 `dashscope-agenticx` 包，可单独 `pip install -U dashscope-agenticx` 后用 `agenticx` 命令。

使用前须知：必须联网并消耗 token 计费；诊断时源码会发送至模型推理，敏感数据需自行脱敏；修改文件前会生成 diff 征求确认，支持回滚；生成的代码上生产前仍需自行审查配额、并发与错误处理。详见 [DashScope SDK Expert](../../raw/model-api-reference/preparations/dashscope-sdk-expert.md)。

## 六、调用失败时的快速排障

| HTTP 状态 | 典型错误码 | 排查方向 |
| --- | --- | --- |
| 401 | `InvalidApiKey` / `invalid_api_key` | Key 是否有效；Key、地域、Base URL、计费方案是否匹配 |
| 403 | `AccessDenied` / `Arrearage` | 业务空间模型授权、服务开通状态、账号欠费 |
| 404 | `ModelNotFound` / `NotFound` | 模型名/部署名/资源 ID、模型在该地域是否可用、请求路径 |
| 429 | `Throttling.RateQuota` / `Throttling.AllocationQuota` | 降低频率、并发或单位时间 Token 用量；检查免费额度 |
| 400 | `InvalidParameter` / `context_length_exceeded` | 参数取值范围、输入长度、流式与思考模式约束 |
| 5xx | `InternalError` / `ServiceUnavailable` | 按条目修正输入或稍后重试 |

几个高频参数约束：思考模式（`enable_thinking=true`）必须使用流式且 `incremental_output=true`；部分模型仅支持流式（`stream=true`）；`max_tokens`、`thinking_budget` 需在模型允许区间内。

重试原则：限流或临时错误采用逐步延长间隔的退避策略，并设置最大重试次数与总耗时；创建资源/提交任务超时且状态不明时，先用任务 ID 查询结果再决定是否重提，避免重复计费。提交工单请附 Request ID（UUID 格式，位于响应 Header 或 Body），也可在**模型监控 → 日志**页签查询（需先开通推理日志，仅部分地域模型支持，分钟级延迟且不可追溯开通前记录）。完整清单见 [错误码](../../raw/model-api-reference/preparations/error-code.md)。

## 来源文档

- [使用 API](../../raw/model-api-reference/preparations.md) · [官网](https://help.aliyun.com/zh/model-studio/preparations)
- [获取与配置 API Key](../../raw/model-api-reference/preparations/get-api-key.md) · [官网](https://help.aliyun.com/zh/model-studio/get-api-key)
- [错误码](../../raw/model-api-reference/preparations/error-code.md) · [官网](https://help.aliyun.com/zh/model-studio/error-code)
- [安装SDK](../../raw/model-api-reference/preparations/install-sdk.md) · [官网](https://help.aliyun.com/zh/model-studio/install-sdk)
- [DashScope Python SDK 1.x 历史用法参考](../../raw/model-api-reference/preparations/dashscope-1x-legacy-reference.md) · [官网](https://help.aliyun.com/zh/model-studio/dashscope-1x-legacy-reference)
- [DashScope SDK Expert](../../raw/model-api-reference/preparations/dashscope-sdk-expert.md) · [官网](https://help.aliyun.com/zh/model-studio/dashscope-sdk-expert)
- [Base URL总览](../../raw/model-api-reference/preparations/base-url.md) · [官网](https://help.aliyun.com/zh/model-studio/base-url)


