# API Key 鉴权与凭证管理

API Key 是百炼平台 DashScope 网关的核心身份凭证，用于模型推理、应用调用及资源管理接口的 Bearer Token 鉴权。它绑定特定的地域与业务空间，决定了调用者的权限范围、计费归属及安全边界；与之并行的阿里云 OpenAPI（AccessKey 签名）则用于组件管理等控制面操作，两者不可混用。

## 不同场景下的使用方式

### 1. 模型推理与应用调用
- **通用按量付费**：使用 `sk-` 前缀的长期 API Key，配合对应地域和计费方案的 Base URL 调用千问、DeepSeek 等模型或智能体/工作流应用。
- **Token Plan / Coding Plan**：必须使用专属 API Key（如 Coding Plan 为 `sk-sp-` 前缀），且仅限在 Claude Code、OpenCode 等 AI 编程工具中交互式使用，禁止后端服务直接调用。混用通用 Key 会导致认证失败或额外扣费。
- **子业务空间隔离**：调优后的模型仅能由所在业务空间的 Key 调用；标准模型需提前为该空间授权。生产环境推荐使用业务空间专属域名以获得流量隔离。

### 2. 客户端与临时访问
浏览器、移动 App 等不可信环境严禁嵌入长期 Key。应通过后端服务调用 `/api/v1/tokens` 生成临时 API Key（`st-` 前缀），有效期 1–1800 秒（默认 60 秒）。临时 Key 继承父 Key 的全部权限，到期自动失效，无法提前删除。

### 3. 资源管理 API
MCP API、Skill API、Knowledge (RAG) API 均通过工作空间级 Endpoint 访问，统一使用 `Authorization: Bearer <API_KEY>` 鉴权。注意这些接口与 Flow Agent 的组件管理接口（走阿里云 OpenAPI AccessKey 签名）属于两套独立体系。

### 4. 团队版席位管理
Token Plan 团队版以坐席为单位，每个成员分配席位后系统自动生成独立 API Key。管理员可重置 Key（原 Key 立即失效），回收席位不影响已发出的 Key 有效性，需手动重置才能阻断访问。

## 关键参数与配置

| 参数/配置项 | 说明 | 限制/备注 |
| :--- | :--- | :--- |
| `DASHSCOPE_API_KEY` | 推荐环境变量名 | SDK 默认读取；避免硬编码 |
| 权限模式 | 「全部」或「自定义」 | 自定义可配 IP 白名单（≤50条）+ 模型范围（≤30个） |
| 临时 Key 有效期 | `expire_in_seconds` | [1, 1800] 秒，默认 60 |
| Key 数量上限 | 账号 + 地域维度 | ≤50 个（不按业务空间计） |
| 明文展示 | 仅创建时完整显示一次 | 关闭弹窗后只能重置或重建 |
| RAM 用户删除级联 | 2026-03-25 分界 | 此前创建的 Key 随用户删除而销毁；此后不受影响 |
| 异步任务关联 | Key 删除后任务继续执行 | 需手动终止，否则持续计费 |

### Base URL 匹配规则

API Key 必须与同地域、同计费方案的 Base URL 配套，否则返回 401：

| 类型 | 域名示例 | 适用场景 |
| :--- | :--- | :--- |
| DashScope 共享 | `dashscope.aliyuncs.com` | 存量兼容，支持跨空间 Key |
| 业务空间专属 | `{WorkspaceId}.{region}.maas.aliyuncs.com` | 生产推荐，空间级隔离 |
| Coding Plan | `coding.dashscope.aliyuncs.com` | 仅限 AI 编程工具 |
| Token Plan | `token-plan.cn-beijing.maas.aliyuncs.com` | 仅限 AI 工具交互 |

协议路径后缀：OpenAI 兼容 `/compatible-mode/v1`、Anthropic 兼容 `/apps/anthropic`、DashScope 原生 `/api/v1`。

## 安全最佳实践

1.  **缩短暴露窗口**：客户端一律用临时 Key；服务端长期 Key 存入密钥管理服务，定期轮换，人员离岗即时回收。
2.  **最小权限原则**：一业务一 Key，启用自定义权限收窄 IP 与模型范围；高安全场景叠加 PrivateLink 私网通道。
3.  **预算止损**：为高风险 Key 设独立月度预算并开启"达额即停"（触发 429），配合监控告警及时发现异常。
4.  **泄漏处置顺序**：立即重置/删除 Key → 用量页面按 Key 分组锁定异常时段 → 审计日志确认调用行为 → ActionTrail 核查管理操作 → 轮换凭证并修复泄漏源。
5.  **存储规范**：Linux/macOS 写入 shell profile 或 systemd `EnvironmentFile`（建议 `chmod 600`）；Windows 用 `[Environment]::SetEnvironmentVariable` 或 `setx`；修改后重启终端/IDE 生效。切勿将 Key 提交至代码仓库或公开渠道。

> **注意**：新版 API Key 明文仅在创建成功时展示一次。自动化管理可通过 ModelStudio OpenAPI（`CreateApiKey`、`ListApiKeys`）实现，该路径的 RAM 权限与控制台角色相互独立。

## 关联主题页

- [preparations](../api/preparations.md)
- [more about models](../api/more-about-models.md)
- [security and compliance](../guides/security-and-compliance.md)
- [token plan personal](../guides/token-plan-personal.md)
- [token plan team edition](../guides/token-plan-team-edition.md)
- [coding plan guide](../guides/coding-plan-guide.md)
- [flow agent api](../api/flow-agent-api.md)
- [mcp api overview](../api/mcp-api-overview.md)
- [skill api overview](../api/skill-api-overview.md)
- [rag api](../api/rag-api.md)



