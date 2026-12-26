---
source_url: https://help.aliyun.com/zh/model-studio/managed-agents-oauth-credentials
---

# 进阶：钉钉与标准第三方 OAuth 密钥使用指南

把钉钉或标准第三方 OAuth 的账号授权托管到 Vault，在 Managed Agent 会话中以员工身份调用 CLI。覆盖两种初始化模式、授权失效恢复与双账号隔离验收，示例统一用 curl。

<a id="概述"></a>

<a id="h-oauth-intro"></a>

## 概述

本篇讲 Managed Agents 的 OAuth 账号授权接入：把钉钉或标准第三方 OAuth 的账号授权托管到 Vault，在会话中以员工身份调用 CLI。覆盖两条路径：钉钉 DWS 浏览器授权（`INIT_BY_CLIENT_ID_SECRET_ID`）与标准第三方 OAuth 令牌托管（`INIT_BY_ACCESS_TOKEN`）。

Vault 的基础用法见[密钥库认证](../application-user-guide/agent-development/managed-agents/managed-agents-session/managed-agents-credential.md)；占位符注入和出网边界见[进阶：密钥库安全注入与出网网关](managed-agents-credential-security-b5df5e4f8be278e5.md)。本篇只覆盖 OAuth 账号授权从绑定到调用的最短路径，示例统一用 curl。

<a id="场景-员工把账号绑定到业务系统"></a>

<a id="h-oauth-scenario"></a>

## 场景：员工把账号绑定到业务系统

某企业已有业务系统，员工每天要在钉钉和第三方办公服务之间处理日程、待办和文档。业务系统希望智能体以员工身份调用 DWS CLI 和第三方 CLI，只读取该员工有权访问的数据，而不是使用一个共享账号。要搭这条链路，需要把几块能力串起来：

| 需求 | 用什么能力 |
| --- | --- |
| 员工绑定自己的钉钉账号 | 钉钉 DWS 浏览器授权（`INIT_BY_CLIENT_ID_SECRET_ID`） |
| 员工绑定第三方 OAuth 账号 | 业务系统 OAuth 登录 + 百炼令牌托管（`INIT_BY_ACCESS_TOKEN`） |
| 智能体以员工身份调用 CLI | 会话绑定该员工的 Vault |
| 不同员工的数据隔离 | 每个业务账号一个 Vault |
| 授权失效后恢复 | 重新绑定或更新 Credential |

端到端流程：业务登录，建或复用 Vault，创建 Credential，等 active，建 Session，调用 CLI，失效后重绑。

> **说明**
>
> 为什么每个业务账号一个 Vault？Vault 是密钥与身份凭证库，不是网盘，按业务账号隔离；同一会话绑定哪个 Vault，智能体就只能拿到该账号的凭据。Vault 不保存文件，CLI 读写的文件放在云端工作区。OAuth Token 需要自动刷新，使用 Vault 而不是会话环境变量；环境变量是明文，不能自动刷新。

<a id="准备工作"></a>

<a id="h-oauth-prereq"></a>

## 准备工作

-   一个阿里云百炼工作空间及其 ID；
-   一把 DashScope API Key（一把 Key 覆盖工作空间内全部资源）；
-   一个带 bash 工具的 Agent，以及一个云端托管环境。环境里安装目标 CLI；Agent 和环境 ID 在服务端配置一次，供全部员工共用；
-   每个业务账号一个独立的 Vault，不要把多个业务账号放进同一个 Vault；
-   业务后端保存业务账号 ID 与 Vault ID 的映射，并在绑定记录中保存 Credential ID、状态和授权过期时间。

控制台入口：[工作空间](https://bailian.console.aliyun.com/cn-beijing/settings/workspace)、[API Key](https://bailian.console.aliyun.com/cn-beijing/model/settings/api-key)、[Managed Agents](https://bailian.console.aliyun.com/cn-beijing/managed-agent/quick-start/wizard)（Agent、环境和密钥库）。

**钉钉 DWS**

-   在[钉钉开发者后台](https://open-dev.dingtalk.com/fe/app?hash=%23%2Fcorp%2Fapp)创建企业内部应用，取得 AppKey（Client ID）和 AppSecret（Client Secret）；
-   在应用的安全设置中登记以下重定向 URL：
    -   `https://connector.aliyuncs.com/api/v1/agentstudio/vaults/oauth/callback`：接收百炼 OAuth 回调；
    -   `http://127.0.0.1`：钉钉 CLI 本地回调；
    -   `https://login.dingtalk.com`：钉钉登录页；
-   授权范围使用 `openid corpid`。如果需要读取钉钉昵称，在应用的权限管理中开通通讯录个人信息权限；
-   按需添加 API 权限。没有授予的权限对应的 DWS 能力不可用；遇到鉴权失败时再按需补充；
-   创建并发布应用版本，选择可以使用该应用的员工范围；
-   管理员在钉钉开发者平台开启组织级 CLI 访问（CLI Access Management）；
-   在环境的 npm 依赖中添加 `dingtalk-workspace-cli`，并等待环境预热完成。

**标准第三方 OAuth**

-   在第三方服务方注册应用，取得 Client ID、Client Secret、Authorization Endpoint、Token Endpoint 和所需 Scope；
-   业务系统已有 OAuth 登录链路，能够处理回调、校验 `state`、用授权码换取 Access Token 和 Refresh Token；
-   如果第三方支持 Refresh Token 轮转，记录 Refresh Token 的到期时间；不支持自动刷新时，在 Access Token 到期后重新发起授权；
-   在环境中安装目标 CLI，并确认 CLI 从哪个环境变量读取令牌、把令牌放进哪个请求头。

约定环境变量：

<a id="code-block"></a>

```bash
export AGENTSTUDIO_URL="https://{workspace_id}.cn-beijing.maas.aliyuncs.com/api/v1/agentstudio"
export DASHSCOPE_API_KEY="<你的 DashScope API Key>"
export VAULT_ID="vlt_xxx"
export CREDENTIAL_ID="vcrd_xxx"
```

> **说明**
>
> Managed Agents 当前仅 `cn-beijing` 单区域。全部请求带 `Authorization: Bearer $DASHSCOPE_API_KEY`，响应带 `x-request-id` 便于排查（响应体里也回显 `request_id` 字段）。

<a id="原理-两级模型与两种初始化模式"></a>

<a id="h-oauth-principle"></a>

## 原理：两级模型与两种初始化模式

<a id="两级模型"></a>

<a id="h-oauth-principle-model"></a>

### 两级模型

-   **Vault**：密钥与身份凭证库，按业务账号隔离。一个 Vault 可以存放多条 Credential，例如钉钉和标准第三方 OAuth 各一条。
-   **Credential**：Vault 内的一条 OAuth 凭证，包含 `secret_name`、令牌、刷新配置和出网域名。真实令牌只写入，不在查询响应中返回。

Vault 不保存文件；CLI 读写的文件放在云端工作区。

<a id="两种初始化模式"></a>

<a id="h-oauth-principle-modes"></a>

### 两种初始化模式

| 模式 | 谁获取首次令牌 | 适用场景 | 关键字段 |
| --- | --- | --- | --- |
| `INIT_BY_CLIENT_ID_SECRET_ID` | 百炼发起浏览器授权，兑换并托管令牌 | 钉钉 DWS；支持标准 OAuth 浏览器授权的服务方 | `authorization`、`refresh.client_id`、`refresh.token_endpoint` |
| `INIT_BY_ACCESS_TOKEN` | 业务系统完成 OAuth 登录并取得令牌 | 已有 OAuth 登录链路，或第三方只允许自有回调 | `access_token`、`expires_at`、`refresh` |

<a id="令牌注入与刷新"></a>

<a id="h-oauth-principle-injection"></a>

### 令牌注入与刷新

1.  智能体在 CLI 中读取 `secret_name` 对应的环境变量，拿到占位符。
2.  CLI 把占位符放进实际使用的请求头（例如 `Authorization`）。
3.  请求发往 `allowed_hosts` 中的域名时，百炼出网网关把占位符替换为真实令牌；请求体、查询参数和其他域名保持占位符。
4.  百炼按 `refresh` 配置刷新令牌；连续刷新失败时 Credential 进入 `REAUTH_REQUIRED`。

完整的占位符注入和出网边界见[进阶：密钥库安全注入与出网网关](managed-agents-credential-security-b5df5e4f8be278e5.md)。

<a id="状态与安全边界"></a>

<a id="h-oauth-principle-state"></a>

### 状态与安全边界

| 状态 | 含义 | 处理 |
| --- | --- | --- |
| `waiting_auth` | 已生成授权链接，等待员工授权 | 打开 `authorization_url` 完成授权；链接约 10 分钟有效 |
| `authorizing` | 授权流程进行中 | 继续轮询 |
| `active` | 令牌已托管，可以绑定会话 | 正常使用；关注到期时间和权限 |
| `auth_cancelled` / `auth_failed` / `auth_expired` | 授权被取消、失败或过期 | 重新发起授权或更新 Credential |
| `REAUTH_REQUIRED` | 连续刷新失败或 Refresh Token 过期 | 重新授权或更新令牌 |
| `archived` / `deleted` | Credential 已归档或删除 | 按业务需要重新创建 |

-   只有 `active` 的 Credential 会注入会话。
-   Access Token、Refresh Token 和 Client Secret 仅写入时传入，响应不返回。
-   同一 Vault 内 `secret_name` 不能重复；同一会话绑定多个 Vault 时，不同 Vault 的 `secret_name` 也不能重复或前缀相同。
-   `allowed_hosts` 按最小权限配置；不要无必要地使用 `*`。
-   授权链接只在创建或更新响应中返回；不要把它长期保存或重复使用。

<a id="操作步骤"></a>

<a id="h-oauth-steps"></a>

## 操作步骤

<a id="步骤-1-建立业务账号与-vault-的映射"></a>

<a id="h-oauth-vault"></a>

### 步骤 1 · 建立业务账号与 Vault 的映射

员工首次登录业务系统时，为该业务账号创建一个 Vault，并保存返回的 `id`：

<a id="code-block-2"></a>

```bash
curl -X POST "$AGENTSTUDIO_URL/vaults" \
  -H "Authorization: Bearer $DASHSCOPE_API_KEY" \
  -H "Content-Type: application/json" \
  -d '{
    "display_name": "员工 OAuth 密钥库",
    "metadata": {"business_user_id": "<业务账号 ID>"}
  }'
```

要点：

-   `metadata` 只放业务侧需要的键值，例如业务账号 ID；
-   再次登录时用 `GET /vaults/{vault_id}` 核对原 Vault 是否可用，复用同一个 Vault；
-   Vault 已删除或归档时，重新创建并让员工重新绑定。

<a id="步骤-2-配置钉钉应用"></a>

<a id="h-oauth-dingtalk-app"></a>

### 步骤 2 · 配置钉钉应用

按准备工作中列出的配置创建应用、登记回调、设置权限、发布版本，并开启组织级 CLI 访问。回调地址中的第一个地址由百炼使用，业务后端不需要实现钉钉回调。

<a id="步骤-3-配置-agent-与环境"></a>

<a id="h-oauth-dingtalk-agent"></a>

### 步骤 3 · 配置 Agent 与环境

在 Agent 的系统提示词中加入以下内容，让智能体统一通过 DWS CLI 操作钉钉，并在授权失效时停止操作：

<a id="code-block-3"></a>

```text
如果涉及钉钉操作，请调用 dws，每条命令都加上 --token "${DINGTALK_USER_ACCESS_TOKEN}"。
如果 DWS CLI 返回 TOKEN_VERIFIED_FAILED，请停止本次钉钉操作并提醒员工：钉钉登录授权可能已失效，请回到业务系统重新绑定后再发起新会话。
```

环境创建方式见[云端托管环境](../application-user-guide/agent-development/managed-agents/managed-agents-environment/managed-agents-cloud-hosting.md)。在 npm 依赖中加入 `dingtalk-workspace-cli`，等待环境进入可用状态后再创建会话。

<a id="步骤-4-创建钉钉-oauth-密钥"></a>

<a id="h-oauth-dingtalk-credential"></a>

### 步骤 4 · 创建钉钉 OAuth 密钥

在员工的 Vault 中创建 `env_oauth` 类型的 Credential，初始化方式选择 `INIT_BY_CLIENT_ID_SECRET_ID`：

<a id="code-block-4"></a>

```bash
curl -X POST "$AGENTSTUDIO_URL/vaults/$VAULT_ID/credentials" \
  -H "Authorization: Bearer $DASHSCOPE_API_KEY" \
  -H "Content-Type: application/json" \
  -d '{
    "display_name": "钉钉账号授权",
    "metadata": {
      "oauth_init_mode": "INIT_BY_CLIENT_ID_SECRET_ID",
      "binding": "<本地绑定流水号>"
    },
    "auth": {
      "type": "env_oauth",
      "mode": "INIT_BY_CLIENT_ID_SECRET_ID",
      "provider": "dingtalk",
      "secret_name": "DINGTALK_USER_ACCESS_TOKEN",
      "networking": {"allowed_hosts": ["*.dingtalk.com"]},
      "injection_location": {"header": true},
      "refresh": {
        "client_id": "<AppKey>",
        "token_endpoint": "https://api.dingtalk.com/v1.0/oauth2/userAccessToken",
        "token_endpoint_auth": {
          "type": "client_secret_post",
          "client_secret": "<AppSecret>"
        }
      },
      "authorization": {
        "authorization_endpoint": "https://login.dingtalk.com/oauth2/auth",
        "scope": "openid corpid",
        "pkce_enabled": false
      }
    }
  }'
```

要点：

-   `auth.provider=dingtalk`：使用钉钉 OAuth 协议适配；
-   `auth.mode=INIT_BY_CLIENT_ID_SECRET_ID`：由百炼发起浏览器授权并换取令牌；
-   `auth.injection_location.header=true`：在请求头中替换占位符；请求体与查询参数不替换；
-   `auth.secret_name=DINGTALK_USER_ACCESS_TOKEN`：会话里的环境变量名，DWS CLI 用它读取占位符；
-   `auth.networking.allowed_hosts`：只有发往 `*.dingtalk.com` 的请求才替换为真实令牌；
-   `auth.refresh`：填写 AppKey、钉钉 Token Endpoint 和 `client_secret_post`；`client_secret` 填 AppSecret，只写不回显；
-   `auth.authorization`：填写钉钉授权地址、`scope=openid corpid`，`pkce_enabled=false`；
-   `metadata`：可放本地绑定流水号，重试时凭 Credential ID 找回。

创建成功时返回 `waiting_auth` 状态，以及 `authorization_url`、`flow_id` 和 `authorization_expires_at`：

<a id="code-block-5"></a>

```json
{
  "id": "vcrd_xxx",
  "status": "waiting_auth",
  "flow_id": "voaf_xxx",
  "authorization_url": "https://login.dingtalk.com/oauth2/auth?...",
  "authorization_expires_at": "2026-12-14T07:40:17.540Z"
}
```

> **说明**
>
> `authorization_url` 只在创建或更新响应中返回；查询接口不返回该字段。授权窗口约 10 分钟，超时后需要重新发起。

<a id="步骤-5-引导员工授权并轮询状态"></a>

<a id="h-oauth-dingtalk-auth"></a>

### 步骤 5 · 引导员工授权并轮询状态

业务前端打开创建响应中的 `authorization_url`，由员工完成钉钉登录和授权。钉钉回调百炼后，百炼兑换授权码并托管令牌；业务后端不需要实现钉钉回调，也拿不到员工的 Access Token。

业务后端轮询查询 Credential 状态：

<a id="code-block-6"></a>

```bash
curl "$AGENTSTUDIO_URL/vaults/$VAULT_ID/credentials/$CREDENTIAL_ID" \
  -H "Authorization: Bearer $DASHSCOPE_API_KEY"
```

-   `waiting_auth`：等待员工授权，继续轮询；
-   `authorizing`：授权流程进行中，继续轮询；
-   `active`：授权完成，可以把 Vault 绑定到会话；
-   `auth_cancelled`、`auth_failed`、`auth_expired`：授权被取消、失败或过期，需要重新发起授权；
-   `REAUTH_REQUIRED`：连续刷新失败或 Refresh Token 过期，需要重新绑定。

只有 `active` 状态的 Credential 会注入会话。其他状态下创建的会话拿不到该令牌。

<a id="步骤-6-创建会话并调用-dws-cli"></a>

<a id="h-oauth-dingtalk-session"></a>

### 步骤 6 · 创建会话并调用 DWS CLI

创建会话时绑定该员工的 Vault：

<a id="code-block-7"></a>

```bash
curl -X POST "$AGENTSTUDIO_URL/sessions" \
  -H "Authorization: Bearer $DASHSCOPE_API_KEY" \
  -H "Content-Type: application/json" \
  -d '{
    "agent": {"type": "agent", "id": "<AGENT_ID>"},
    "environment_id": "<ENVIRONMENT_ID>",
    "vault_ids": ["<VAULT_ID>"]
  }'
```

会话创建后，通过 `POST /sessions/{session_id}/events` 发送消息，并通过 `GET /sessions/{session_id}/events/stream` 订阅事件流。智能体按系统提示调用 DWS CLI，命令行中的 `--token "$DINGTALK_USER_ACCESS_TOKEN"` 从环境变量读取占位符；请求发往 `*.dingtalk.com` 时，百炼的出网网关把占位符替换为真实令牌。

可以让智能体执行只读命令核对身份，例如查询当前钉钉账号信息。首次验证不要执行写操作。

<a id="步骤-7-授权失效后重新绑定"></a>

<a id="h-oauth-dingtalk-reauth"></a>

### 步骤 7 · 授权失效后重新绑定

出现以下任一情况时，说明钉钉授权已失效：

-   Credential 状态为 `REAUTH_REQUIRED`；
-   DWS CLI 返回 `TOKEN_VERIFIED_FAILED`。

业务后端调用[更新 Credential API](../application-api-reference/managed-agents-api/vault-api/credential-api/credential-update.md)，提交与原 Credential 相同的 `provider=dingtalk`、`mode=INIT_BY_CLIENT_ID_SECRET_ID` 和 `authorization` 配置。更新响应返回 `authorization_url` 时，打开链接完成扫码；未返回时按更新 API 的配置和状态条件排查。员工重新扫码成功并回调后，同一个 Credential 恢复为 `active`。控制台场景按控制台提示删除并重新创建；API 场景使用更新 Credential。

不要用相同的 `secret_name` 直接新建 Credential，否则会与 Vault 内的原 Credential 冲突。未完成扫码、取消授权或链接过期都不会替换原令牌。

<a id="步骤-8-业务系统完成标准-oauth-登录"></a>

<a id="h-oauth-standard-login"></a>

### 步骤 8 · 业务系统完成标准 OAuth 登录

业务系统按第三方服务方的 OAuth 流程完成登录：

1.  生成一次性 `state`，与当前业务账号和有效期绑定；
2.  跳转到第三方的 Authorization Endpoint，传入 `response_type=code`、Client ID、回调地址和 Scope；第三方支持 PKCE 时同时传入 `code_challenge`；
3.  回调地址收到授权码后校验并消费 `state`，确认发起授权的是同一个业务账号；
4.  用授权码向 Token Endpoint 换取 Access Token、Refresh Token 和有效期；
5.  把有效期换算为 RFC 3339 格式，例如 `2026-12-03T06:00:00Z`。

这一步由业务系统完成，百炼不参与第三方登录页和回调。

<a id="步骤-9-把标准-oauth-令牌托管到-vault"></a>

<a id="h-oauth-standard-credential"></a>

### 步骤 9 · 把标准 OAuth 令牌托管到 Vault

用业务账号对应的 Vault ID 创建 `env_oauth` Credential，初始化方式选择 `INIT_BY_ACCESS_TOKEN`：

<a id="code-block-8"></a>

```bash
curl -X POST "$AGENTSTUDIO_URL/vaults/$VAULT_ID/credentials" \
  -H "Authorization: Bearer $DASHSCOPE_API_KEY" \
  -H "Content-Type: application/json" \
  -d '{
    "display_name": "第三方账号授权",
    "metadata": {"oauth_init_mode": "INIT_BY_ACCESS_TOKEN"},
    "auth": {
      "type": "env_oauth",
      "mode": "INIT_BY_ACCESS_TOKEN",
      "provider": "standard",
      "secret_name": "THIRD_PARTY_ACCESS_TOKEN",
      "access_token": "<Access Token>",
      "expires_at": "<Access Token 到期时间，RFC 3339>",
      "networking": {"allowed_hosts": ["api.example.com"]},
      "injection_location": {"header": true},
      "refresh": {
        "client_id": "<Client ID>",
        "refresh_token": "<Refresh Token>",
        "expires_at": "<Refresh Token 到期时间，RFC 3339>",
        "token_endpoint": "https://api.example.com/oauth/token",
        "token_endpoint_auth": {
          "type": "client_secret_post",
          "client_secret": "<Client Secret>"
        }
      }
    }
  }'
```

要点：

-   `auth.provider=standard`：通用 OAuth 协议适配；
-   `auth.mode=INIT_BY_ACCESS_TOKEN`：百炼托管已有 Access Token；
-   `auth.secret_name=THIRD_PARTY_ACCESS_TOKEN`：会话里的环境变量名，需与 CLI 读取的变量名一致；
-   `auth.access_token` / `auth.expires_at`：第三方返回的令牌与到期时间，`INIT_BY_ACCESS_TOKEN` 模式下必填；
-   `auth.networking.allowed_hosts`：只有发往第三方 API 域名的请求才替换为真实令牌；
-   `auth.refresh`：提供后由百炼自动刷新和轮转；没有刷新材料时省略整个 `refresh`；
-   `auth.refresh.token_endpoint_auth.type`：按第三方 Token Endpoint 的要求选择 `none`、`client_secret_post` 或 `client_secret_basic`；使用 basic 或 post 时填写 `client_secret`。

创建成功后状态为 `active`。如果第三方没有返回 Refresh Token 或不支持刷新，省略整个 `refresh`；Access Token 到期后重新走 OAuth 登录并更新 Credential。

> **说明**
>
> 控制台的“自定义 OAuth 服务方”只用于托管已有 Token。如果希望由百炼发起标准 OAuth 的浏览器授权，使用 `INIT_BY_CLIENT_ID_SECRET_ID` 模式创建 Credential；标准 OAuth 需要提供 `authorization.scope`，`authorization.authorization_endpoint` 在服务端未预置时提供。

<a id="步骤-10-创建会话并调用标准-oauth-cli"></a>

<a id="h-oauth-standard-session"></a>

### 步骤 10 · 创建会话并调用标准 OAuth CLI

在环境中安装目标 CLI，并确认 CLI 从 `THIRD_PARTY_ACCESS_TOKEN`（或实际配置的 `secret_name`）读取令牌，把令牌放进请求所需的请求头（例如 `Authorization`）。创建会话时绑定该员工的 Vault，然后在消息中让智能体执行只读命令。

标准第三方 OAuth 的令牌注入机制与钉钉一致：CLI 读到占位符，请求发往 `allowed_hosts` 中的域名时，百炼替换为真实令牌。请求体、查询参数和非白名单域名不会替换。

<a id="步骤-11-令牌刷新与重新授权"></a>

<a id="h-oauth-standard-refresh"></a>

### 步骤 11 · 令牌刷新与重新授权

-   提供 `refresh` 时，百炼在 Access Token 到期前使用 Refresh Token 自动刷新；第三方轮转 Refresh Token 时，由百炼保存新值；
-   未提供 `refresh` 时，Access Token 到期后业务系统重新走 OAuth 登录，并调用[更新 Credential API](../application-api-reference/managed-agents-api/vault-api/credential-api/credential-update.md)提交新的 `access_token` 和 `expires_at`；
-   连续刷新失败或 Refresh Token 过期时，Credential 状态变为 `REAUTH_REQUIRED`。业务系统重新登录后，用 `INIT_BY_ACCESS_TOKEN` 更新同一 Credential 的令牌；不要用相同的 `secret_name` 新建 Credential。

<a id="验收-双账号隔离"></a>

<a id="h-oauth-isolation"></a>

## 验收：双账号隔离

用两个业务账号完成以下检查：

1.  为账号 A 和账号 B 各创建一个 Vault，分别绑定不同的钉钉或第三方账号；
2.  记录两个 Vault 的 `vault_id` 和 Credential 的 `credential_id`，确认两者不同；
3.  用账号 A 创建会话，让智能体查询当前账号信息；结果应与 A 绑定的账号一致；
4.  用账号 B 创建会话，重复查询；结果应与 B 绑定的账号一致；
5.  在 A 的会话中执行文件列表命令，确认看不到 B 的会话文件；同时确认 A 的会话看不到 B 的 Credential 和会话历史，反之亦然。会话使用独立沙箱；
6.  让账号 A 重新登录业务系统，确认复用原 Vault，不会因为重复登录创建新 Vault；
7.  如果原 Vault 已删除或归档，重新登录时应创建新 Vault，并让员工重新绑定。

Agent 和环境可以共享，Vault 是账号之间的隔离边界。不要把多个业务账号的 Credential 放进同一个 Vault。

<a id="小结"></a>

<a id="h-oauth-summary"></a>

## 小结

-   两条路径共用同一套 Vault、Credential 和 Session；
-   钉钉由百炼发起浏览器授权；标准第三方 OAuth 由业务系统完成 OAuth 登录并取得令牌，由百炼托管；
-   每个业务账号使用独立 Vault，会话只绑定本人 Vault，CLI 读写的文件落在云端工作区。
