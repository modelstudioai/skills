# preparations

调用百炼模型 API 前，需要完成三项准备：获取并配置 API Key、选择与计费方案匹配的 Base URL、安装对应语言的 SDK。本页汇总这三步的关键参数、限制与常见错误处理方式，作为接入前的检查清单。完整入口见 [使用 API](../../raw/model-api-reference/preparations.md)。

## 支持的接入方式

| 方式 | 语言/协议 | 说明 |
| --- | --- | --- |
| DashScope SDK | Python（≥3.9）、Java | 原生接口，覆盖文本、多模态、语音、向量、排序、图像/视频生成等全部能力域 |
| OpenAI SDK | Python、Node.js、Java（≥8）、Go（≥1.22） | 走 [OpenAI 兼容接口](../concepts/openai-compatible-api.md) `/compatible-mode/v1` |
| Anthropic 兼容 | HTTP | 路径 `/apps/anthropic` |
| AOQ SDK | Realtime API | 实时语音/多模态模型专用，需单独下载 |

安装命令（详见 [安装SDK](../../raw/model-api-reference/preparations/install-sdk.md)）：

```bash
pip install -U openai                    # OpenAI Python
pip install -U "dashscope>=2.0.1"        # DashScope Python 2.0
npm install --save openai                # Node.js
go get 'github.com/openai/openai-go/v3'  # Go
```

Java 通过 Maven/Gradle 引入 `com.alibaba:dashscope-sdk-java` 或 `com.openai:openai-java`（推荐 3.5.0）。

> **注意**：文档示例均基于 DashScope Python SDK 2.0（需 ≥2.0.1）。1.x 已进入冻结维护，只修缺陷不增功能；1.x 与 2.0 在同一 `dashscope` 包内并存，存量项目可逐步迁移，对照表见 [DashScope Python SDK 1.x 历史用法参考](../../raw/model-api-reference/preparations/dashscope-1x-legacy-reference.md)。Assistants / Threads / Runs 系列 API 已随 1.x 下线，服务端不再支持。

## 关键参数

### API Key

在目标地域的控制台 API Key 页面创建，创建时需指定归属账号（主账号或 RAM 用户）、归属业务空间、权限范围。新版 Key 仅在创建成功时完整显示一次，关闭弹窗后只能重置或重建。

推荐配置到环境变量 `DASHSCOPE_API_KEY`：

```bash
# Linux/macOS 永久生效
echo "export DASHSCOPE_API_KEY='<YOUR_API_KEY>'" >> ~/.bashrc && source ~/.bashrc
# Windows CMD 永久生效（需重开窗口）
setx DASHSCOPE_API_KEY "<YOUR_API_KEY>"
```

也可用 systemd `EnvironmentFile`（文件权限设为 600）注入后台服务。第三方工具（Chatbox、Cline、Claude Code）中直接填写 API Key + Base URL + 模型名三要素即可。完整步骤见 [获取与配置 API Key](../../raw/model-api-reference/preparations/get-api-key.md)。

### Base URL

Base URL 必须与同一计费方案的 API Key 配套，否则返回 401。按量付费下有三类域名：

| 类型 | 形态 | 适用场景 |
| --- | --- | --- |
| Dashscope 共享域名 | `dashscope.aliyuncs.com` 等 | 存量调用，支持跨业务空间 Key |
| 业务空间专属域名 | `{WorkspaceId}.{region}.maas.aliyuncs.com` | 生产推荐，更高吞吐、更低时延、空间级流量隔离；仅限本空间 Key |
| 试用域名 | `trial.{region}.maas.aliyuncs.com` | 临时验证，限流值较小 |

路径后缀决定协议：OpenAI 兼容 `/compatible-mode/v1`、Anthropic 兼容 `/apps/anthropic`、DashScope 原生 `/api/v1`。北京地域示例：

- `https://dashscope.aliyuncs.com/compatible-mode/v1`
- `https://{WorkspaceId}.cn-beijing.maas.aliyuncs.com/api/v1`

Token Plan（`token-plan.cn-beijing.maas.aliyuncs.com`）与 Coding Plan（`coding.dashscope.aliyuncs.com`）使用各自的专属 API Key，**仅限 Claude Code、Codex 等 AI 工具交互式使用，不能用于后端服务**。各地域完整域名见 [Base URL总览](../../raw/model-api-reference/preparations/base-url.md)。

### 常用请求参数约束

- `max_tokens`：取值 `[1, 模型最大输出 Token 数]`。
- `enable_thinking=true`：仅支持流式调用，且 `incremental_output` 必须为 `true`；非流式调用须置 `false`。
- `thinking_budget`：正整数，不超过该模型的最大思维链长度。
- `enable_search`：仅部分模型支持联网搜索，不支持的模型传 `true` 会报 `InvalidParameter`。
- 输入 Token 数不得超过模型上下文上限，且需为输出预留空间。

## 使用方式

1. 确认地域 → 在该地域创建 API Key → 配置环境变量。
2. 按计费方案与场景选定 Base URL（生产优先业务空间专属域名）。
3. 安装 SDK，发起首次调用验证连通性与鉴权。
4. 失败时按 HTTP 状态码定位：401 鉴权、403 权限/欠费、404 模型或路径不存在、429 限流或额度、400 参数、5xx 服务端。排查表与逐条解决方案见 [错误码](../../raw/model-api-reference/preparations/error-code.md)。

排障辅助工具：DashScope Python SDK（≥1.27.3）内置 SDK Expert CLI，可用自然语言生成校验过版本的代码，或贴报错/文件路径自动诊断修复。

```bash
pip install -U "dashscope[acli]"   # 多模态或非通义模型用 dashscope[acli-all]
dashscope                          # 进入交互式会话
dashscope expert "这段 Throttling.RateQuota 报错怎么修"
```

常用 skill：`api-doc`、`sdk-example`、`error-code`、`diagnose`、`explain-code`。用法见 [DashScope SDK Expert](../../raw/model-api-reference/preparations/dashscope-sdk-expert.md)。

## 限制和注意事项

**API Key 配额**

- 数量：账号 + 地域维度最多 50 个（不按业务空间限制）；单主账号最多 20 个业务空间（含默认）。
- 自定义权限可选模型最多 30 个，且限于该业务空间已授权的模型。
- IP 白名单最多 50 个地址或网段，IPv6 仅华北2（北京）支持。
- 长期 Key 无失效时间；临时 API Key 最长 1800 秒。

**安全**

- 禁止在浏览器、移动应用等客户端或不可信环境中使用长期 API Key，改用临时 Key。
- 提交工单或日志前，移除 API Key、Authorization、URL 签名参数并对业务数据脱敏。
- SDK Expert 的 `diagnose` 会把代码内容发送给模型推理，敏感代码慎用；它必须联网且消耗 token 计费。

**生命周期**

- 删除 API Key 立即失效且不可恢复，但已关联的异步任务仍会继续执行并计费——需手动终止。
- RAM 用户被移出业务空间后其 Key 失效，重新加入可恢复。
- 调优后的模型只能用其所在业务空间的 API Key 调用。

**地域与权限**

- 各地域的接入域名、API Key、模型列表相互独立，不能跨地域混用。
- 创建 API Key 需超级管理员或业务空间管理员角色；通过 ModelStudio OpenAPI 自动化管理则走 RAM 策略（如 `AliyunBailianFullAccess`），两套权限体系相互独立。
- 推理日志（用于回查 Request ID）需先开通，仅支持华北2（北京）、新加坡、美国（弗吉尼亚）的部分模型，分钟级延迟且不可追溯开通前的记录。

> **注意**：RAM 用户删除对 API Key 的影响以创建时间划分——2026 年 3 月 25 日前创建的 Key 与 RAM 用户绑定，删除用户会级联删除且不可恢复；该日期及之后创建的 Key 不受影响。删除 RAM 用户前请先确认名下 Key 的使用情况。

> **注意**：1.x 与 2.0 存在行为差异，迁移时不能只改接口名：2.0 失败默认抛 `DashScopeError`（1.x 需自查 `status_code`）；2.0 流式一律增量（1.x 默认全量重放）；2.0 `jobs.wait` 默认 24 小时预算并在 FAILED 时抛异常（1.x 无限等待）；响应结构由 `response.output.*` 扁平化为 `response.*`；签名外的模型专属参数需改走 `parameters={...}`。另外 1.x `VideoSynthesis.extend_prompt` 默认 `True`，2.0 改名为 `prompt_extend` 且缺省由服务端决定，依赖旧默认值的调用需显式传参。

## 来源文档

- [错误码](../../raw/model-api-reference/preparations/error-code.md) · [官网](https://help.aliyun.com/zh/model-studio/error-code)
- [使用 API](../../raw/model-api-reference/preparations.md) · [官网](https://help.aliyun.com/zh/model-studio/preparations)
- [获取与配置 API Key](../../raw/model-api-reference/preparations/get-api-key.md) · [官网](https://help.aliyun.com/zh/model-studio/get-api-key)
- [安装SDK](../../raw/model-api-reference/preparations/install-sdk.md) · [官网](https://help.aliyun.com/zh/model-studio/install-sdk)
- [DashScope SDK Expert](../../raw/model-api-reference/preparations/dashscope-sdk-expert.md) · [官网](https://help.aliyun.com/zh/model-studio/dashscope-sdk-expert)
- [DashScope Python SDK 1.x 历史用法参考](../../raw/model-api-reference/preparations/dashscope-1x-legacy-reference.md) · [官网](https://help.aliyun.com/zh/model-studio/dashscope-1x-legacy-reference)
- [Base URL总览](../../raw/model-api-reference/preparations/base-url.md) · [官网](https://help.aliyun.com/zh/model-studio/base-url)


