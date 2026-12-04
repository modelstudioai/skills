# API Key 与鉴权

API Key 是百炼平台调用模型推理、模型生产、文件管理等业务接口的身份凭证，统一以 `Authorization: Bearer <API-Key>` 请求头传递；管理类 OpenAPI（如 API Key 管理、Token Plan 席位管理）则使用阿里云 AccessKey 签名鉴权。两套鉴权体系相互独立，不能混用。

## 核心规则

理解百炼鉴权，只需抓住三条约束：

1. **Key 与地域绑定**：每个地域有独立的接入域名、API Key 和模型列表，不能跨地域混用。
2. **Key 与业务空间绑定**：API Key 的调用权限完全由归属业务空间决定，同一空间内的 Key 权限相同，无需按模型类型（文生文/文生图/语音）分别创建。
3. **Key 与计费方案、Base URL 三者必须配套**：错配会返回 401，或意外走按量付费产生额外扣费。

## 不同场景中的使用

### 模型推理调用（按量付费）

标准场景。使用百炼通用 API Key（`sk-` 前缀），配合按量付费的 Base URL 发起 OpenAI 兼容、Anthropic 兼容或 DashScope 原生调用。

- 生产环境推荐使用**业务空间专属域名** `https://{WorkspaceId}.{region}.maas.aliyuncs.com`，仅接受本空间的 Key。
- 中心化共享域名 `dashscope.aliyuncs.com` 支持跨业务空间 Key。
- 试用域名限流值较小，仅供临时测试。

### 第三方客户端与开发工具

Chatbox、Cline、Claude Code、Cursor、Codex 等工具接入只需三项：**API Key + Base URL + 模型 ID**，三者必须属于同一计费方案。

- Claude Code 通过 `ANTHROPIC_AUTH_TOKEN` / `ANTHROPIC_BASE_URL` 配置。
- Codex 通过 `env_key` 指向存放 Key 的环境变量，`wire_api` 决定协议（Token Plan / 按量计费用 `responses`，Coding Plan 用 `chat`）。
- Anthropic 协议工具必须使用 `/apps/anthropic` 路径，配成 `/v1` 会返回 `404 status code (no body)`。

### Token Plan 与 Coding Plan

订阅制套餐使用**专属 API Key**（`sk-sp-` 前缀）与专属 Base URL，与按量付费的 `sk-` + `dashscope.aliyuncs.com` 完全隔离。

- Token Plan：`https://token-plan.cn-beijing.maas.aliyuncs.com/...`，按 Credits 计量。
- Coding Plan：`https://coding.dashscope.aliyuncs.com/...`，按请求次数计量，**仅限交互式编程工具，禁止 API 脚本调用**。
- 两者均不能用于后端服务；误用按量付费域名产生的费用无法用 Credits 事后抵扣或退款。
- Token Plan 个人版 Standard / Pro 附赠的 Harness 权益是个例外：它使用百炼通用 API Key（`sk-`）调用，独立计量。

### 模型生产（调优、部署、路由）

`/api/v1/fine-tunes`、`/api/v1/deployments` 等接口同样使用 `Authorization: Bearer sk-xxxx`。

- 调优后部署的模型**只能用其所在业务空间的 Key 调用**，且仅支持 DashScope 方式，不支持 OpenAI 兼容方式。
- DTU 部署必须使用业务空间专属域名及该空间的 API Key。
- 指定子业务空间可加请求头 `X-DashScope-WorkSpace: <workspace-id>`。
- RAM 子账号需额外授予训练、部署权限。

### 文件管理与异步任务

- 文件接口 `/api/v1/files` 使用 `Authorization: Bearer ${DASHSCOPE_API_KEY}`；文件对象中含 `api_key_id` 字段标识上传者。
- 异步任务查询可查询**同一主账号下任意 API Key** 提交的任务，但不能跨主账号查询。
- Key 被删除后，其关联的未执行/未完成异步任务仍会继续执行并计费，需手动终止。

### 管理类 OpenAPI（AccessKey 鉴权）

`CreateApiKey`、`ListApiKeys`（ModelStudio）以及 Token Plan 的组织/成员/席位/Key 管理接口，使用阿里云 AccessKey 签名，**不支持** `Authorization: Bearer {API_KEY}`。

- 环境变量：`ALIBABA_CLOUD_ACCESS_KEY_ID`、`ALIBABA_CLOUD_ACCESS_KEY_SECRET`。
- ModelStudio 接口签名算法 `ACS3-HMAC-SHA256`，需携带 `x-acs-action`、`x-acs-version`、`x-acs-date`、`x-acs-content-sha256`、`x-acs-signature-nonce` 等公共头；BssOpenApi（席位购买变配）走 RPC 签名 `HMAC-SHA1`。
- RAM 策略如 `AliyunBailianFullAccess`、`AliyunTokenPlanFullAccess`，与控制台角色体系（超级管理员 / 业务空间管理员）相互独立。
- 反过来，管理 API 创建/重置得到的 Key 用于推理调用，不能用 AccessKey 签名方式调推理接口。

### 不可信客户端：临时 API Key

浏览器、移动端等环境不应下发长期 Key。由后端持永久 Key 换取短期凭证：

```bash
curl -X POST "https://{WorkspaceId}.cn-beijing.maas.aliyuncs.com/api/v1/tokens?expire_in_seconds=1800" \
  -H "Authorization: Bearer $DASHSCOPE_API_KEY"
```

临时 Key **继承签发它的全部权限**，因此签发用的永久 Key 必须先做最小权限收敛。

### 子业务空间调用

用于模型权限管控与费用分账。必须使用该子业务空间自己的 API Key——默认空间 Key 权限过大，不适合下发给 RAM 用户。调用标准模型前需为该空间授予模型调用权限；调用本空间调优部署的模型无需授权。

## 关键参数与配置

### 请求头

| 头字段 | 说明 |
| --- | --- |
| `Authorization` | `Bearer <API-Key>`，业务接口统一鉴权方式 |
| `Content-Type` | JSON 请求体需为 `application/json`；文件上传为 `multipart/form-data` |
| `X-DashScope-WorkSpace` | 指定子业务空间 ID（模型生产等场景） |

### 环境变量

统一使用 `DASHSCOPE_API_KEY`：

```bash
# Linux / macOS 临时会话
export DASHSCOPE_API_KEY='<YOUR_API_KEY>'

# Linux 永久
echo "export DASHSCOPE_API_KEY='<YOUR_API_KEY>'" >> ~/.bashrc && source ~/.bashrc
```

```powershell
# Windows PowerShell（永久，用户级）
[Environment]::SetEnvironmentVariable("DASHSCOPE_API_KEY", "<YOUR_API_KEY>", [EnvironmentVariableTarget]::User)
```

Windows CMD 永久用 `setx`、临时用 `set`；systemd 等后台服务通过 `EnvironmentFile=` 加载密钥文件（建议 `chmod 600`）。Token Plan CLI 场景另用 `TOKEN_PLAN_API_KEY`。

### Base URL 与协议路径

| 计费方案 | 域名（北京示例） | Key 前缀 |
| --- | --- | --- |
| 按量付费 · 共享域名 | `https://dashscope.aliyuncs.com` | `sk-` |
| 按量付费 · 业务空间专属 | `https://{WorkspaceId}.cn-beijing.maas.aliyuncs.com` | `sk-` |
| 按量付费 · 试用 | `https://trial.cn-beijing.maas.aliyuncs.com` | `sk-` |
| Token Plan | `https://

## 关联主题页

- [preparations](../api/preparations.md)
- [more about models](../api/more-about-models.md)
- [token plan guide](../guides/token-plan-guide.md)
- [token plan personal](../guides/token-plan-personal.md)
- [token plan api](../guides/token-plan-api.md)
- [coding plan guide](../guides/coding-plan-guide.md)
- [use chat client or development tool](../guides/use-chat-client-or-development-tool.md)
- [model production](../api/model-production.md)
- [file management api](../api/file-management-api.md)
- [security and compliance](../guides/security-and-compliance.md)


