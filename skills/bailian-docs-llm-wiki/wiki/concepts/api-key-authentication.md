# API Key 鉴权与认证

API Key 是百炼平台面向模型推理与应用调用的主要身份凭证，形如 `sk-xxx`，通过 HTTP Header `Authorization: Bearer <API_KEY>` 携带。每个 Key 绑定特定的**地域 + 业务空间 + 计费方案**，三者与 Base URL 必须严格匹配，否则返回 401/403。管理类接口（组件 CRUD、Token Plan 运维等）则使用阿里云 AccessKey 签名鉴权，两套体系不可混用。

## 一、两类鉴权体系的边界

| 维度 | API Key（Bearer Token） | AccessKey（ACS3-HMAC-SHA256 / RPC 签名） |
| --- | --- | --- |
| 适用接口 | 模型推理、应用调用（Flow Agent）、Managed Agents、MCP API、Skill API、临时 Key 生成 | Prompt 模板 / 长期记忆等组件管理、ModelStudio OpenAPI（`CreateApiKey` / `ListApiKeys`）、Token Plan 全部接口、BssOpenApi 席位购买 |
| 传递方式 | `Authorization: Bearer sk-xxx` | `ALIBABA_CLOUD_ACCESS_KEY_ID` / `_SECRET` + 签名头 |
| 权限来源 | 控制台创建时配置的归属账号、业务空间、自定义权限 | RAM 策略（如 `AliyunBailianFullAccess`、`modelstudio:CreateApiKey`、`bssapi:*`） |
| 典型 Endpoint | `dashscope.aliyuncs.com`、`{WorkspaceId}.{region}.maas.aliyuncs.com` | `bailian.{regionId}.aliyuncs.com`、`modelstudio.cn-beijing.aliyuncs.com`、`business.aliyuncs.com` |

> **注意**：Token Plan API **只支持 AccessKey**，不接受 Bearer Token；反之模型推理接口只认 API Key。自动化创建 Key 的 RAM 权限与控制台角色（超级管理员 / 业务空间管理员）相互独立，需分别授予。

## 二、Key 的类型与前缀

| 前缀 | 类型 | 获取位置 | 有效期 |
| --- | --- | --- | --- |
| `sk-` | 按量计费长期 Key | 目标地域 API Key 页面 | 无失效时间 |
| `sk-sp-` | Token Plan / Coding Plan 专属 Key | 订阅页（个人版）或分配坐席后获取（团队版） | 随订阅状态 |
| `st-` | 临时 Key | 后端调用 `POST /api/v1/tokens` 生成 | 1～1800 秒，默认 60 秒 |

新版 Key **仅在创建时完整显示一次**，关闭弹窗后只能看到脱敏值，遗失只能重置或重建。

## 三、各场景中的使用方式

### 模型 API 调用（preparations）
四者匹配是硬约束：**API Key、地域、Base URL、计费方案**。路径后缀决定协议——`/compatible-mode/v1`（OpenAI 兼容）、`/apps/anthropic`（Anthropic 兼容）、`/api/v1`（DashScope 原生）。生产推荐业务空间专属域名 `https://{WorkspaceId}.cn-beijing.maas.aliyuncs.com/...`，仅限本空间 Key；共享域名 `dashscope.aliyuncs.com` 支持跨业务空间 Key。

### 应用调用（Flow Agent API）
智能体 / 工作流应用走 DashScope 网关，Bearer 鉴权；子业务空间通过 Header `X-DashScope-WorkSpace` 传递。Responses API 复用 OpenAI SDK，把 `api_key` 设为百炼 Key、`base_url` 指向 `/api/v2/apps/agent/{APP_ID}/compatible-mode/v1`。

### Managed Agents / MCP / Skill API
统一使用工作空间级 Endpoint `https://{workspace_id}.cn-beijing.maas.aliyuncs.com/api/v1/{agentstudio|mcp/servers|skills}`，一个 Key 可访问其归属工作空间下的全部资源。身份信息缺失或无效时分别返回 `403 AccessDenied`（MCP）、`401 WORKSPACE_ID_ILLEGAL`（Skill）。

### 第三方工具接入（Chat Client / Coding Plan）
在 Claude Code、Cline、Chatbox、Cherry Studio 等工具中需同时填入 **API Key + Base URL + 模型名**三项。Coding Plan 的 `sk-sp-` Key 与 `coding.dashscope.aliyuncs.com` 端点自成一套，与按量计费的 `sk-` + `dashscope.aliyuncs.com` **不互通**，混用会走按量通道扣费或报 401/403。

### 不可信客户端（临时 Key）
浏览器、移动 App 禁止内置长期 Key。由后端持长期 Key 调用生成接口，把 `st-` Key 下发前端：

```bash
curl -X POST "https://dashscope.aliyuncs.com/api/v1/tokens?expire_in_seconds=1800" \
  -H "Authorization: Bearer $DASHSCOPE_API_KEY"
```

响应含 `token`（`st-****`）与 `expires_at`（UNIX 秒）。临时 Key **继承生成它的全部权限**（含模型 / 知识库限制），到期自动失效，无法提前删除。

## 四、关键参数与配置

### 环境变量（推荐）
统一使用 `DASHSCOPE_API_KEY`，DashScope SDK 自动读取：

```bash
export DASHSCOPE_API_KEY='<YOUR_API_KEY>'
echo "export DASHSCOPE_API_KEY='<YOUR_API_KEY>'" >> ~/.bashrc && source ~/.bashrc
```

```powershell
[Environment]::SetEnvironmentVariable("DASHSCOPE_API_KEY", "<YOUR_API_KEY>", [EnvironmentVariableTarget]::User)
```

后台服务用 systemd `EnvironmentFile` 加载并 `chmod 600`。AccessKey 对应 `ALIBABA_CLOUD_ACCESS_KEY_ID` / `ALIBABA_CLOUD_ACCESS_KEY_SECRET`。

### 创建时的三项属性
- **归属账号**：主账号或 RAM 用户（权责独立）。
- **归属业务空间**：默认空间可调全部标准模型；子空间仅能调用已授权模型。
- **权限**：`全部`（推荐）或 `自定义`（IP 白名单 + 模型范围）。

### 限额一览

| 项目 | 限制 |
| --- | --- |
| Key 数量 | 账号 + 地域维度最多 50 个（不按业务空间计） |
| 业务空间数量 | 单主账号最多 20 个（含默认空间） |
| 自定义权限可选模型 | 最多 30 个，限于该空间已授权模型 |
| IP 白名单 | 最多 50 条，英文逗号分隔；IPv6 仅华北2（北京）支持 |
| 临时 Key 有效期 | `expire_in_seconds` ∈ [1, 1800]，默认 60 |

## 五、生命周期与安全实践

**生命周期要点**
- 主动删除立即失效、不可恢复；移出业务空间后 Key 失效，重新加入可恢复。
- **2026-03-25 分界**：该日期之前创建的 Key 会随归属 RAM 用户删除而级联删除且不可恢复；该日期及之后创建的 Key 不受影响，必须单独清点回收。
- 删除 Key **不会终止已提交的异步任务**，任务仍执行并计费，需手动取消。
- 调优后部署的模型只能用其所在业务空间的 Key 调用，且仅支持 DashScope 方式。
- 新建 Key 不会自动继承旧 Key 的权限与预算配置。

**防泄漏三层策略**
1. **缩短暴露时间**：客户端用临时 Key，长期 Key 仅存服务端密钥管理服务，定期轮换、离岗回收。
2. **收窄权限范围**：一业务一 Key + 业务空间隔离 + 自定义权限（IP 白名单 / 模型范围）；高安全场景走 PrivateLink 私网域名 `{WorkspaceId}-{VpcId}.{RegionId}.maas.aliyuncs.com`。
3. **预警与止损**：为高风险 Key 设独立月度预算并开启「达到预算后立即停止」（返回 429），配合模型监控告警。

**泄漏处置顺序**：重置/删除 Key → 模型用量按 Key 分组回看（小时粒度 7 天 / 天粒度 31 天）→ 审计日志（默认开启保留 30 天，不含输入输出）与推理日志（需预先投递 SLS）→ ActionTrail 核对管理操作（北京服务名 `BailianControl`，其他地域 `SFM`）→ 轮换凭证并更新台账。

## 六、常见认证错误速查

| 报错 | 常见原因 |
| --- | --- |
| `401` | Key / 地域 / Base URL / 计费方案四者不匹配；Key 不完整或订阅过期 |
| `403 invalid api-key` | 误用其他方案的 Base URL（如 Coding Plan Key

## 关联主题页

- [preparations](../api/preparations.md)
- [managed agents api](../api/managed-agents-api.md)
- [security and compliance](../guides/security-and-compliance.md)
- [more about models](../api/more-about-models.md)
- [more](../api/more.md)
- [flow agent api](../api/flow-agent-api.md)
- [token plan api](../guides/token-plan-api.md)
- [use chat client or development tool](../guides/use-chat-client-or-development-tool.md)
- [coding plan guide](../guides/coding-plan-guide.md)
- [mcp api overview](../api/mcp-api-overview.md)
- [skill api overview](../api/skill-api-overview.md)


