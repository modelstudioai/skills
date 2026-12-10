# preparations

调用百炼模型 API 前的准备工作包括：获取并配置 API Key、选择与计费方案匹配的 Base URL、安装 SDK，以及了解错误码的排查方式。本页汇总这些前置步骤的关键信息，供开发者快速完成接入准备；各步骤的完整说明见对应原始文档。

## 支持的接入方式与能力范围

| 接入方式 | 语言/协议 | 说明 |
| --- | --- | --- |
| DashScope SDK | Python（≥3.9）、Java | 官方 SDK，覆盖文本生成、多模态、语音、向量、重排序、图像/视频生成、应用调用等全部能力域 |
| OpenAI SDK | Python、Node.js、Java（Java 8+）、Go（1.22+） | 通过 [OpenAI 兼容接口](../concepts/openai-compatible-api.md)调用，Base URL 路径为 `/compatible-mode/v1` |
| Anthropic 兼容接口 | — | Base URL 路径为 `/apps/anthropic` |
| DashScope 原生 HTTP | cURL / 任意 HTTP 客户端 | Base URL 路径为 `/api/v1` |
| AOQ SDK | Realtime API | 实时语音/多模态模型专用，需单独下载 |

SDK 安装命令与版本要求见 [安装SDK](../../raw/model-api-reference/preparations/install-sdk.md)。DashScope Python SDK 示例均基于 2.0 编写，需安装 `dashscope>=2.0.1`；1.x 与 2.0 同包并存，存量项目可逐步迁移。

## 关键参数

### API Key

- **环境变量名**：`DASHSCOPE_API_KEY`（Linux/macOS/Windows 通用）。
- **归属维度**：账号 + 地域 + 业务空间。各地域的 API Key、接入域名、模型列表相互独立，**不能跨地域混用**。
- **权限**：默认（"全部"）可调用归属业务空间已授权的全部模型，无需按文生文/文生图/语音分别建 Key；选择"自定义"可限制访问模型范围与 IP 白名单。
- **明文只显示一次**：新版 API Key 仅在创建成功的弹窗中完整展示，关闭后列表只有脱敏值，未保存只能重置或重建。
- **自动化管理**：可通过 ModelStudio OpenAPI（`CreateApiKey`、`ListApiKeys` 等）创建管理，使用主账号或 RAM 用户 AccessKey 调用，RAM 用户需 `AliyunBailianFullAccess` 或含 `modelstudio:CreateApiKey` 的自定义策略。

详细流程与操作系统级配置示例见 [获取与配置 API Key](../../raw/model-api-reference/preparations/get-api-key.md)。

### Base URL

Base URL 必须与**同一计费方案**的 API Key 配套使用，否则返回 401。按量付费下有三类域名：

| 类型 | 形态 | 适用场景 |
| --- | --- | --- |
| Dashscope 共享域名 | `dashscope.aliyuncs.com` 等 | 历史中心化域名，支持跨业务空间 Key，建议迁移 |
| 业务空间专属域名 | `{WorkspaceId}.{region}.maas.aliyuncs.com` | 生产环境推荐，更高吞吐、更低时延、空间级流量隔离；仅限本空间 Key |
| 试用域名 | `trial.{region}.maas.aliyuncs.com` | 临时测试验证，限流值较小 |

Token Plan（`token-plan.cn-beijing.maas.aliyuncs.com`）与 Coding Plan（`coding.dashscope.aliyuncs.com`）使用各自的专属 API Key，**仅限 Claude Code、Codex 等 AI 工具交互式使用，不能用于后端服务**。完整地域对照表见 [Base URL总览](../../raw/model-api-reference/preparations/base-url.md)。

### 常用请求参数约束

- `stream`：部分模型仅支持流式输出，非流式调用会报 `InvalidParameter`。
- `enable_thinking`：思考模式仅支持流式；非流式调用须设为 `false`。开启时 `incremental_output` 必须为 `true`。
- `thinking_budget`：正整数，且不超过该模型的最大思维链长度。
- `max_tokens`：取值范围 `[1, 模型最大输出 Token 数]`。
- `enable_search`：仅部分模型支持联网搜索，不支持的模型传 `true` 会报错。

## 使用方式

### 1. 获取并配置 API Key

在目标地域控制台的 API Key 页面创建 Key，选择归属账号（主账号或 RAM 用户）、归属业务空间与权限，创建后立即复制保存。随后配置到环境变量：

```bash
# Linux / macOS 临时生效
export DASHSCOPE_API_KEY='<YOUR_API_KEY>'

# Windows CMD 永久生效（需新开窗口）
setx DASHSCOPE_API_KEY "<YOUR_API_KEY>"
```

后台服务部署建议使用 systemd `EnvironmentFile` 加载密钥文件，并将文件权限设为 `600`。

### 2. 安装 SDK

```bash
pip install -U openai                    # OpenAI Python SDK
pip install -U "dashscope>=2.0.1"        # DashScope Python SDK 2.0
npm install --save openai                # Node.js
go get 'github.com/openai/openai-go/v3'  # Go
```

Java 通过 Maven/Gradle 引入 `com.alibaba:dashscope-sdk-java` 或 `com.openai:openai-java`（推荐 `3.5.0`）。

### 3. 发起调用

DashScope 2.0 通过 `Client` 构造参数配置鉴权，优先级为：构造参数 > `dashscope.settings` > 环境变量 > `~/.dashscope/config.toml`。

```python
import os, dashscope
client = dashscope.Client(
    api_key=os.getenv("DASHSCOPE_API_KEY"),
    workspace="{WorkspaceId}",
    region="cn-beijing",
)
resp = client.chat.completions.create(model="qwen-plus", messages=messages)
print(resp.choices[0].message.content)
```

### 4. 借助 SDK Expert 开发与排障

DashScope Python SDK 内置 CLI 助手，可用自然语言生成校验过版本的可运行代码，或读取代码文件定位报错根因：

```bash
pip install -U "dashscope[acli]"   # 多模态/非通义模型用 dashscope[acli-all]
dashscope                          # 进入交互式会话
dashscope expert "如何用 SDK 开发业务"
```

会话内 `/skill api-doc|sdk-example|error-code|diagnose|explain-code` 切换能力域。用法与最佳实践见 [DashScope SDK Expert](../../raw/model-api-reference/preparations/dashscope-sdk-expert.md)。

### 5. 错误排查

调用失败时先按 HTTP 状态码定位方向：401 鉴权（检查 Key 有效性与 Key/地域/Base URL 是否匹配）、403 权限或欠费、404 模型或路径不存在、429 限流或额度耗尽、400 参数有误、5xx 服务端处理失败。记录响应中的 Request ID（UUID 格式，位于 Header 或 Body）便于提工单；未记录时可在**模型监控**的日志页签查询（需先开通推理日志，仅部分地域部分模型支持，数据有分钟级延迟）。完整错误码清单见 [错误码](../../raw/model-api-reference/preparations/error-code.md)。

重试原则：限流或临时错误采用逐步延长间隔的退避重试，并设置最大重试次数与总耗时；创建资源/提交任务超时且状态不明时，先用已返回的任务 ID 查询执行结果，再决定是否重提，避免重复创建。

## 限制和注意事项

**配额限制**

- API Key：账号 + 地域维度最多 50 个（不按业务空间限制）；单个主账号最多 20 个业务空间（含默认空间）。
- 自定义权限可选模型最多 30 个，且限于该业务空间已授权的模型。
- IP 白名单最多 50 个地址或网段，IPv6 仅华北2（北京）支持，批量输入用英文逗号分隔。
- 临时 API Key 最长 1800 秒。

**安全**

- 禁止在浏览器、移动应用等客户端或不可信环境中使用长期有效的 API Key，改用临时 API Key。
- 提交工单前移除 API Key、Authorization 认证信息与 URL 签名参数，并对日志中的业务数据脱敏。
- SDK Expert 的 `diagnose` 与贴附代码会将代码内容发送至模型推理，敏感代码需谨慎；其本身消耗 token 并按百炼计费，无法离线使用。

**生命周期**

- API Key 无失效时间；删除后立即失效且不可恢复。
- 删除 API Key 后，其关联的未完成异步任务仍会继续执行并产生账单，如需停止请手动终止任务。
- RAM 用户移出业务空间后其 Key 失效，重新加入后恢复。
- 调优后的模型只能用其所在业务空间的 API Key 调用。

> **注意**：RAM 用户删除对 API Key 的影响以 2026 年 3 月 25 日为分界——该日期**之前**由 RAM 用户创建的 Key 与用户绑定，删除 RAM 用户会级联删除且不可恢复；该日期**及之后**创建的 Key 不再级联，删除 RAM 用户后仍可继续使用。清理 RAM 用户前请先确认名下 Key 的使用情况。

> **注意**：旧版 API Key 可能仍能在列表中直接复制完整明文，与"新版仅显示一次"的行为不同，以列表中是否提供复制入口为准。

> **注意**：SDK 版本口径存在差异——[安装SDK](../../raw/model-api-reference/preparations/install-sdk.md) 要求示例基于 2.0（`>=2.0.1`），而 SDK Expert 标注随 1.27.3 引入。新项目应直接使用 2.0；1.x 已进入冻结维护（只修缺陷、不增功能），Assistants / Threads / Runs 系列 API 已随 1.x 下线，服务端不再支持。

> **注意**：1.x 迁移到 2.0 时除接口改名外还有行为变更：错误处理由自查 `status_code` 改为抛 `DashScopeError`（可用 `Client(raise_on_error=False)` 保留信封风格）；流式输出一律增量（1.x 默认全量重放）；`jobs.wait` 默认 24 小时预算并在 FAILED 时抛异常（1.x 无限等待）；响应结构扁平化（`response.output.choices[...]` → `response.choices[...]`）；签名外的模型专属参数需改走 `parameters={...}`。另外 `VideoSynthesis.extend_prompt`（1.x 默认 `True`）在 2.0 改名为 `prompt_extend` 且缺省由服务端决定，依赖旧默认值的调用需显式传参。对照表见 [DashScope Python SDK 1.x 历史用法参考](../../raw/model-api-reference/preparations/dashscope-1x-legacy-reference.md)。

## 来源文档

- [使用 API](../../raw/model-api-reference/preparations.md) · [官网](https://help.aliyun.com/zh/model-studio/preparations)
- [错误码](../../raw/model-api-reference/preparations/error-code.md) · [官网](https://help.aliyun.com/zh/model-studio/error-code)
- [获取与配置 API Key](../../raw/model-api-reference/preparations/get-api-key.md) · [官网](https://help.aliyun.com/zh/model-studio/get-api-key)
- [安装SDK](../../raw/model-api-reference/preparations/install-sdk.md) · [官网](https://help.aliyun.com/zh/model-studio/install-sdk)
- [Base URL总览](../../raw/model-api-reference/preparations/base-url.md) · [官网](https://help.aliyun.com/zh/model-studio/base-url)
- [DashScope SDK Expert](../../raw/model-api-reference/preparations/dashscope-sdk-expert.md) · [官网](https://help.aliyun.com/zh/model-studio/dashscope-sdk-expert)
- [DashScope Python SDK 1.x 历史用法参考](../../raw/model-api-reference/preparations/dashscope-1x-legacy-reference.md) · [官网](https://help.aliyun.com/zh/model-studio/dashscope-1x-legacy-reference)


