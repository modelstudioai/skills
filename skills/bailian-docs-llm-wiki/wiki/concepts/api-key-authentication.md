# API Key 鉴权与接入配置

API Key 是百炼平台所有 API 调用的身份凭证，通过 HTTP Header `Authorization: Bearer <API_KEY>` 携带；Base URL 决定请求走哪条计费通道和哪种协议。两者必须配套使用——Key 的类型、归属地域、业务空间与 Base URL 不匹配时，轻则返回 401/403，重则意外走按量计费扣费且无法退款。

## 三套计费体系的凭证隔离

百炼存在三条独立的计费通道，各自的 API Key 前缀和 Base URL **互不相通**：

| 计费方案 | API Key 前缀 | OpenAI 兼容 Base URL（北京） | Anthropic 兼容 Base URL（北京） |
|---|---|---|---|
| 按量付费 | `sk-` | `https://{WorkspaceId}.cn-beijing.maas.aliyuncs.com/compatible-mode/v1` | `https://{WorkspaceId}.cn-beijing.maas.aliyuncs.com/apps/anthropic` |
| Token Plan | `sk-sp-` | `https://token-plan.cn-beijing.maas.aliyuncs.com/compatible-mode/v1` | `https://token-plan.cn-beijing.maas.aliyuncs.com/apps/anthropic` |
| Coding Plan | `sk-sp-`（专属） | `https://coding.dashscope.aliyuncs.com/v1` | `https://coding.dashscope.aliyuncs.com/apps/anthropic` |

按量付费另有 DashScope 共享域名 `dashscope.aliyuncs.com`（存量调用，支持跨业务空间 Key）和试用域名 `trial.{region}.maas.aliyuncs.com`（限流值较小）。DashScope 原生协议路径后缀为 `/api/v1`。

> Token Plan 和 Coding Plan 的 Key **仅限 AI 工具交互式使用，不能用于后端服务**。误用通用地址 `dashscope.aliyuncs.com` 调用套餐模型会走按量计费，已产生的费用无法用 Credits 抵扣或退款。

## 各场景中的使用方式

### 模型推理 API

调用文本、多模态、语音、向量等模型时，在目标地域控制台创建 API Key，配置环境变量后通过 SDK 或 HTTP 发起请求。生产环境优先使用业务空间专属域名（更高吞吐、空间级流量隔离），该域名仅限本空间的 Key 调用。子业务空间调用必须使用该空间自己的 Key，且需提前设置模型调用权限；调优后部署的模型仅支持 DashScope 协议，不支持 OpenAI 兼容方式。

### AI 编程工具与客户端

Claude Code、Codex、Qwen Code、Grok Build、Cherry Studio 等二十余款工具通过填写 API Key + Base URL + 模型名三要素接入。内置 Provider 的工具（Qoder、千问、OpenClaw 等）选择百炼后只需填 Key；通用工具需手动配置完整 URL。也可用百炼 CLI 一条命令完成配置：

```bash
bl config agent --agent claude-code --region cn-beijing --api-key $TOKEN_PLAN_API_KEY --model auto
```

Claude Code 必须使用 Anthropic 端点（`/apps/anthropic`），配成 `/v1` 会报 404。

### Sandbox API / MCP API / Skill API

这三类应用层接口统一使用工作空间 Endpoint，格式为 `https://{workspace_id}.cn-beijing.maas.aliyuncs.com/api/v1/...`，通过 `Authorization: Bearer <API_KEY>` 鉴权。Sandbox API 兼容 E2B 协议，E2B SDK 必填的 `X-API-Key` 字段仅满足协议格式，百炼侧不用它做业务鉴权，推荐填 `e2b_${ALIYUN_UID}`。MCP API 查询详情时返回的 `mcp_config.headers` 可能包含下游服务的 API Key，需保护响应内容。Skill API 身份信息缺失时返回 `401 WORKSPACE_ID_ILLEGAL`。

### 临时 API Key（客户端安全场景）

浏览器、移动 App 等不可信环境中，由后端持有永久 Key 换取短期凭证下发给前端：

```bash
curl -X POST "https://dashscope.aliyuncs.com/api/v1/tokens?expire_in_seconds=1800" \
  -H "Authorization: Bearer $DASHSCOPE_API_KEY"
```

返回 `st-` 前缀的临时 Key，默认有效期 60 秒，可设 1–1800 秒，到期自动失效，**无法手动提前删除**。临时 Key 继承签发它的永久 Key 的全部权限（含模型/知识库访问限制），不能用它做权限降级。需要即时止损时应处理源永久 Key。

## 关键参数与配置

### API Key 创建与存储

在目标地域控制台 API Key 页面创建，需指定归属账号（主账号或 RAM 用户）、归属业务空间、权限范围。**新版 Key 仅在创建成功时完整显示一次**，关闭弹窗后只能重置或重建。推荐配置到环境变量：

```bash
# Linux/macOS
echo "export DASHSCOPE_API_KEY='<YOUR_API_KEY>'" >> ~/.bashrc && source ~/.bashrc
# Windows CMD（需重开窗口）
setx DASHSCOPE_API_KEY "<YOUR_API_KEY>"
```

后台服务可用 systemd `EnvironmentFile`（文件权限 600）注入。禁止硬编码、放入前端产物、代码仓库、Prompt/知识库、URL 参数或日志。

### 权限收窄

Key 权限设为"自定义"后可配置：IP 白名单（最多 50 个公网出口 IP/网段，默认放通全部 IPv4）、访问模型范围（最多 30 个模型，受业务空间授权约束）。NAT/代理场景填写百炼实际看到的公网出口地址。建议一业务一 Key，生产/测试/调试环境分离。

### 地域与业务空间约束

各地域的 API Key 不通用，需按业务所在地域选择 Endpoint 与 Key。单个业务空间不能跨地域。北京地域 OpenAI 兼容 `base_url` 不含 WorkspaceId（共享域名），新加坡地域需在 URL 中包含 `{WorkspaceId}`，两者格式不一致，接入时注意区分。

### 预算与告警

可为账号/业务空间/单个 Key 设置月度预算与告警阈值。开启"达到预算后立即停止"后，预算耗尽返回 429，但存在生效延迟，延迟期间费用仍会计取；PTU 溢出与应用调用暂不支持自动停止。

## 常见鉴权错误速查

| HTTP 状态码 | 典型原因 | 处理方向 |
|---|---|---|
| 401 | Key 与 Base URL 计费方案不匹配；Key 复制不完整；订阅过期 | 核对 Key 前缀与 URL 是否配套；必要时重置 Key |
| 403 | 误用通用 Base URL 调用套餐模型；RAM 子账号未授权；模型不在支持列表 | 改用对应方案端点；检查权限与模型 ID |
| 404 | Base URL 路径与协议不匹配（如 Claude Code 用了 `/v1`） | Anthropic 工具用 `/apps/anthropic`，OpenAI 工具用 `/compatible-mode/v1` 或 `/v1` |
| 429 | 限流或额度耗尽 | 检查并发与预算配置 |

## 泄漏应急要点

疑似泄漏时立即在控制台重置或删除 Key，然后在模型用量页按 Key 分组回看异常时段（小时粒度 7 天、天粒度 31 天，数据延迟约 10 分钟）。审计日志默认保留最长 30 天但不含输入输出；推理日志需事先开启并投递 SLS，只对未来数据生效。删除 Key 不会取消已关联的异步任务，未执行完的任务仍会继续产生费用。2026 年 3 月 25 日及之后创建的 Key，删除归属 RAM 用户后不会级联删除，人员离岗时必须单独清点其名下 Key。

## 关联主题页

- [preparations](../api/preparations.md)
- [more about models](../api/more-about-models.md)
- [more](../api/more.md)
- [security and compliance](../guides/security-and-compliance.md)
- [use chat client or development tool](../guides/use-chat-client-or-development-tool.md)
- [token plan guide](../guides/token-plan-guide.md)
- [coding plan guide](../guides/coding-plan-guide.md)
- [sandbox api](../api/sandbox-api.md)
- [mcp api overview](../api/mcp-api-overview.md)
- [skill api overview](../api/skill-api-overview.md)


