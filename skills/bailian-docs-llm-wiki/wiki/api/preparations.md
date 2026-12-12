# preparations

调用百炼模型 API 前的准备工作，包括获取与配置 API Key、选择 Base URL、安装 SDK，以及错误码排查与 SDK 版本迁移。本页汇总接入前置条件、关键配置项与常见限制，帮助开发者在第一次调用前完成环境搭建。完整入口见 [使用 API](../../raw/model-api-reference/preparations.md)。

## 支持的接入方式与能力

| 接入方式 | 说明 | 适用场景 |
| --- | --- | --- |
| DashScope 原生 API/SDK | Python、Java 官方 SDK，路径为 `/api/v1` | 需要百炼特有能力（多模态、语音、异步任务、应用调用） |
| OpenAI 兼容接口 | 路径为 `/compatible-mode/v1`，可用 OpenAI 官方 Python/Node.js/Java/Go SDK | 已有 OpenAI 生态代码，快速迁移 |
| Anthropic 兼容接口 | 路径为 `/apps/anthropic` | Claude Code 等工具接入 |
| 第三方客户端 | Chatbox、Cline、Claude Code 等，填入 API Key + Base URL + 模型名 | 交互式使用与验证 |

覆盖的能力域包括文本生成、多模态对话、图像/视频生成、语音合成与识别、文本向量与重排序、智能体应用、文件与模型管理等，具体接口对照见 [DashScope Python SDK 1.x 历史用法参考](../../raw/model-api-reference/preparations/dashscope-1x-legacy-reference.md)。

## 关键配置项

### 1. API Key

在**目标地域**的 API Key 页面创建，创建时需确认三项配置：

- **归属账号**：主账号或 RAM 用户（`username@<AccountAlias>.onaliyun.com`）。
- **归属业务空间**：默认业务空间或子业务空间，决定可调用的模型范围。
- **权限**：`全部`（默认，可调用该业务空间已授权模型）或 `自定义`（IP 白名单 + 访问模型范围）。

新版 API Key **仅在创建成功时完整显示一次**，关闭弹窗后只能重置或重建。创建需超级管理员或业务空间管理员权限。也可通过 ModelStudio OpenAPI（`CreateApiKey`、`ListApiKeys`）自动化管理，此时使用阿里云 AccessKey 鉴权，RAM 权限体系与控制台角色相互独立。详见 [获取与配置 API Key](../../raw/model-api-reference/preparations/get-api-key.md)。

### 2. Base URL

Base URL 必须与**同一计费方案、同一地域**的 API Key 配套，否则返回 401。按量付费下有三类域名：

| 域名类型 | 形态（北京为例） | 特点 |
| --- | --- | --- |
| DashScope 共享域名 | `https://dashscope.aliyuncs.com/compatible-mode/v1` | 支持跨业务空间 Key，建议迁移 |
| 业务空间专属域名 | `https://{WorkspaceId}.cn-beijing.maas.aliyuncs.com/compatible-mode/v1` | 推荐生产使用，仅限本空间 Key，吞吐更高 |
| 试用域名 | `https://trial.cn-beijing.maas.aliyuncs.com/compatible-mode/v1` | 临时验证，限流值较小 |

同一域名下切换协议只需替换路径：OpenAI 兼容 `/compatible-mode/v1`、Anthropic 兼容 `/apps/anthropic`、DashScope 原生 `/api/v1`。地域覆盖：北京、新加坡、美国（弗吉尼亚）、中国香港（共享域名）；专属域名另支持东京、法兰克福。Token Plan / Coding Plan 使用各自的专属 Key 与域名，**仅限 AI 工具交互式使用，不能用于后端服务**。完整表见 [Base URL总览](../../raw/model-api-reference/preparations/base-url.md)。

### 3. 环境变量

推荐将 Key 写入环境变量而非硬编码：

```bash
# Linux / macOS 临时生效
export DASHSCOPE_API_KEY='<YOUR_API_KEY>'
# 永久生效（追加到 ~/.bashrc 或 ~/.zshrc 后 source）
echo "export DASHSCOPE_API_KEY='<YOUR_API_KEY>'" >> ~/.bashrc && source ~/.bashrc
```

```powershell
# Windows PowerShell（当前会话）
$env:DASHSCOPE_API_KEY = "<YOUR_API_KEY>"
# 永久（需新开窗口生效）
[Environment]::SetEnvironmentVariable("DASHSCOPE_API_KEY", "<YOUR_API_KEY>", [EnvironmentVariableTarget]::User)
```

后台服务部署可用 systemd 的 `EnvironmentFile` 加载密钥文件，并对文件设置 `chmod 600`。

### 4. SDK 版本

```bash
pip install -U "dashscope>=2.0.1"   # DashScope Python SDK，需 Python >= 3.9
pip install -U openai               # OpenAI Python SDK
npm install --save openai           # Node.js
go get 'github.com/openai/openai-go/v3'   # Go 1.22+
```

Java 通过 Maven/Gradle 引入 `com.alibaba:dashscope-sdk-java` 或 `com.openai:openai-java`（OpenAI Java SDK 需 Java 8+，推荐 3.5.0）。详见 [安装SDK](../../raw/model-api-reference/preparations/install-sdk.md)。

## 使用方式

### 标准接入流程

1. 确定地域与业务空间 → 创建 API Key 并立即保存。
2. 按计费方案与协议选择 Base URL。
3. 配置 `DASHSCOPE_API_KEY` 环境变量（或客户端构造参数）。
4. 安装 SDK，选择模型名（如 `qwen-plus`）发起首次调用验证连通性。

### SDK 2.0 客户端构造

```python
import os, dashscope
client = dashscope.Client(
    api_key=os.getenv("DASHSCOPE_API_KEY"),
    workspace="{WorkspaceId}",
    region="cn-beijing",
)
```

配置优先级：构造参数 > `dashscope.settings` > 环境变量 > `~/.dashscope/config.toml`。2.0 失败默认抛 `DashScopeError`（含 `code`/`status_code`/`request_id`/`message`），需要 1.x 的信封式响应可传 `Client(raise_on_error=False)`。

### SDK Expert 辅助开发与排障

dashscope Python SDK 内置的 CLI 助手，可生成校验过版本的代码、解释错误码、读取源码定位根因：

```bash
pip install -U "dashscope[acli]"        # 多模态/非通义模型用 dashscope[acli-all]
dashscope                               # 进入交互式会话
dashscope expert "如何用 SDK 开发业务"    # 一次性提问
```

常用 skill：`api-doc`、`sdk-example`、`error-code`、`diagnose`、`explain-code`。例如 `/skill error-code Throttling.RateQuota`、`/skill diagnose ./gen.py`。修改文件前会生成 diff 供确认，支持回滚。注意它需联网并消耗 token 计费，贴附的代码会发送至模型推理。详见 [DashScope SDK Expert](../../raw/model-api-reference/preparations/dashscope-sdk-expert.md)。

> **注意**：[DashScope SDK Expert](../../raw/model-api-reference/preparations/dashscope-sdk-expert.md) 标注最低版本为 dashscope ≥ 1.27.3，而 [安装SDK](../../raw/model-api-reference/preparations/install-sdk.md) 要求文档示例基于 2.0.1 及以上；同时 SDK Expert 页的示例已使用 2.0 的 `dashscope.Client(...)` 写法。实际使用建议直接安装 2.0.1+，并确认 `dashscope` 与 `dashscope-agenticx` 位于同一 Python 环境。CLI 入口已从 `python -m dashscope.acli` 迁移到独立包 `dashscope-agenticx`（`agenticx expert download dashscope-sdk-expert`）。

## 限制与注意事项

### API Key 配额与生命周期

- **数量**：账号 + 地域维度最多 50 个（不按业务空间限制）；单主账号最多 20 个业务空间（含默认）。
- **自定义权限**：可选模型最多 30 个（限该空间已授权模型）；IP 白名单最多 50 个地址/网段，IPv6 仅北京地域支持。
- **有效期**：常规 API Key 无失效时间；需要时效性时使用临时 API Key（最长 1800 秒）。
- **删除**：删除后立即失效且不可恢复；但**已提交的异步任务仍会继续执行并计费**，需手动终止。
- **移出业务空间**：Key 失效，重新加入后恢复。

> **注意**：RAM 用户删除的级联行为按创建时间分界——2026 年 3 月 25 日**之前**创建的 API Key 会随 RAM 用户删除而同步删除且不可恢复；该日期**及之后**创建的不再级联，删除 RAM 用户后仍可用。存量项目升级前请核对 Key 的创建时间。

### 安全

- 禁止在浏览器、移动应用等不可信环境使用长期 API Key，改用临时 API Key。
- 提交工单或分享日志前，移除 API Key、Authorization、URL 签名参数并脱敏业务数据。

### 调用限制（易触发 400）

- 输入 Token 不得超过模型上下文上限，且需为输出预留空间；控制台/Chatbox 连续对话会携带历史，超限后需开新对话。
- `max_tokens` 取值范围为 `[1, 模型最大输出 Token 数]`；`thinking_budget` 需为正整数且不超过模型最大思维链长度。
- 思考模式（`enable_thinking=true`）仅支持流式，且 DashScope 原生接口需 `incremental_output=true`；部分模型仅支持流式或仅支持增量流式。
- `enable_search` 仅在支持联网搜索的模型上可用；图片有尺寸、文件大小、数量上限，URL 需公网可访问且直接返回图片内容。

### SDK 1.x 与 2.0 差异

1.x 已进入冻结维护（只修缺陷），与 2.0 在同一个 `dashscope` 包内并存，可逐步迁移。**Assistants / Threads / Runs 系列 API 已随 1.x 下线，服务端不再支持**。主要行为差异：

| 维度 | 1.x | 2.0 |
| --- | --- | --- |
| 错误处理 | 检查 `response.status_code`/`code` | 抛 `DashScopeError` |
| 流式 | 默认全量重放，需 `incremental_output=True` | 一律增量（应用调用保留开关） |
| 异步等待 | `wait` 无限等待 | `jobs.wait` 默认 24 小时预算、指数退避、FAILED 抛异常 |
| 响应结构 | `response.output.choices[...]` | 扁平化 `response.choices[...]`，另有 `output_text`、`job.succeeded` |
| 额外参数 | 直接透传 | 走 `parameters={...}`（图像素材走 `extra_input=`） |

> **注意**：视频生成的 `extend_prompt`（1.x 默认 `True`）在 2.0 改名为 `prompt_extend` 且缺省由服务端决定，依赖旧默认值的调用必须显式传 `prompt_extend=True`。

## 错误排查

调用失败时先按 HTTP 状态码定位大类，再对照错误码处理：

| 状态码 | 典型错误码 | 处理方向 |
| --- | --- | --- |
| 401 | `InvalidApiKey` / `invalid_api_key` | Key 有效性、Key 与地域/Base URL/计费方案是否匹配 |
| 403 | `AccessDenied`、`Arrearage` | 权限、服务开通、欠费、同步/异步调用方式 |
| 404 | `ModelNotFound`、`NotFound` | 模型名/部署名/资源 ID、地域可用性、请求路径 |
| 429 | `Throttling.RateQuota`、`Throttling.AllocationQuota` | 降频率/并发/Token 用量，或处理额度耗尽 |
| 400 | `InvalidParameter` 等 | 参数取值、请求结构、模型能力约束 |
| 5xx | `InternalError`、`ServiceUnavailable` | 按条目修正输入或稍后重试 |
| 无响应 | 客户端连接错误 | 网络、代理、超时配置 |

重试策略：限流或临时错误采用逐步延长间隔的退避重试，并设置最大重试次数与总耗时；创建资源/提交任务超时且状态不明时，**先用任务 ID 查询执行结果**再决定是否重提，避免重复计费。

排障时记录 **Request ID**（UUID 格式，位于响应 Header 或 Body）。若未记录，可在控制台**模型监控 → 日志**页签查询，但需先开通推理日志，仅支持北京、新加坡、美国（弗吉尼亚）的部分模型，数据有分钟级延迟且开通前的历史不可追溯。完整错误码清单见 [错误码](../../raw/model-api-reference/preparations/error-code.md)。

## 来源文档

- [使用 API](../../raw/model-api-reference/preparations.md) · [官网](https://help.aliyun.com/zh/model-studio/preparations)
- [错误码](../../raw/model-api-reference/preparations/error-code.md) · [官网](https://help.aliyun.com/zh/model-studio/error-code)
- [获取与配置 API Key](../../raw/model-api-reference/preparations/get-api-key.md) · [官网](https://help.aliyun.com/zh/model-studio/get-api-key)
- [DashScope SDK Expert](../../raw/model-api-reference/preparations/dashscope-sdk-expert.md) · [官网](https://help.aliyun.com/zh/model-studio/dashscope-sdk-expert)
- [DashScope Python SDK 1.x 历史用法参考](../../raw/model-api-reference/preparations/dashscope-1x-legacy-reference.md) · [官网](https://help.aliyun.com/zh/model-studio/dashscope-1x-legacy-reference)
- [安装SDK](../../raw/model-api-reference/preparations/install-sdk.md) · [官网](https://help.aliyun.com/zh/model-studio/install-sdk)
- [Base URL总览](../../raw/model-api-reference/preparations/base-url.md) · [官网](https://help.aliyun.com/zh/model-studio/base-url)


