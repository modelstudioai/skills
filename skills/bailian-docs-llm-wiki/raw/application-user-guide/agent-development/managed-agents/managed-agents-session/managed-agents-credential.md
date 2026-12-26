---
source_url: https://help.aliyun.com/zh/model-studio/managed-agents-credential
---

# 密钥库认证

密钥库是一个保险箱（Vault），集中管理外部服务的鉴权信息。保险箱内存放具体的密钥（API Key、Token 等），在创建会话时绑定，供 MCP 服务和技能在运行时引用。

<a id="结构"></a>

<a id="h-vault-concept"></a>

## 结构

密钥库采用两级结构：

-   **密钥库（Vault）**：保险箱容器，用于分组管理密钥。
-   **密钥（Credential）**：保险箱内的具体密钥，每条密钥包含变量名和变量值。

<a id="创建密钥库"></a>

<a id="h-vault-create"></a>

## 创建密钥库

1.  在**密钥库**页面点击**创建密钥库**。
2.  填写密钥库名称，点击**创建**。

<a id="添加密钥"></a>

<a id="h-cred-create"></a>

## 添加密钥

创建密钥库后，在密钥库详情页添加具体的密钥：

1.  点击密钥库名称进入详情页。
2.  在**密钥列表**区域点击**新建密钥**。
3.  填写以下字段：
    -   **名称**：密钥的显示名称，例如服务名称。
    -   **Credential 类型**：可选 **ENV** 或 **ENV OAuth**，详见[密钥类型](#h-cred-type)。
    -   **变量名**：供工具引用的键名，例如 `MY_API_KEY`。需满足 `^[a-zA-Z][a-zA-Z0-9_]*$`：以字母开头，仅支持字母、数字和下划线，创建后不可修改。
    -   **变量值**：环境变量类型下为实际的密钥内容。保存后控制台与接口仅回显末 4 位，明文不再回传，仅在工具调用时由后端解密注入。
    -   **替换位置**：固定为 **Authorization 请求头（Bearer）**。占位符放在哪个请求头，网关就在哪个请求头中替换为真实密钥。请求体与查询参数中的占位符不会被替换。
    -   **出网设置·限制允许的域名**：限制只有发往这些域名的请求才会被替换为真实密钥，其余域名只收到占位符。输入后按回车添加，支持 `*.example.com` 通配子域，最多 10 个域名。将出网范围设为 `*`（不受限）时对全部域名生效，需知悉风险并勾选确认。
4.  勾选共享凭据确认，点击**创建密钥**完成。

<a id="密钥类型"></a>

<a id="h-cred-type"></a>

## 密钥类型

创建密钥时，**Credential 类型**提供两种选择：

| 类型 | 说明 |
| --- | --- |
| **ENV** | 手动配置环境变量，适用于 API Key 等静态密钥 |
| **ENV OAuth** | 为 CLI / OpenAPI 配置 Token 或 OAuth 授权，出网时由网关注入并自动刷新 |

**ENV** 类型填写**变量值**即可，密钥以环境变量形式供智能体引用，请求出网时由网关替换为真实值。

**ENV OAuth** 类型需要在**OAuth 服务方**中选择一种 OAuth 服务方：

-   **钉钉 DWS**：已预置钉钉授权地址、Token Endpoint 和认证方式，无需手动填写。变量名默认预填钉钉 DWS 默认变量名，可按需修改，创建后不可修改。
-   **自定义 OAuth 服务方**：托管已有 Token 和刷新配置，不提供首次授权跳转。需手动填写 Token Endpoint、令牌端点认证方式等配置。

ENV OAuth 类型还需填写以下字段：

-   **是否有 Access Token**：选择**有**时直接填写已有 Access Token；选择**无**时通过 Client ID 与 Client Secret 换取 Token。
-   **Access Token** 与 **OAuth Client Credentials**：新增时请完整填写 Token 与客户端凭证；编辑时留空表示保留原值。
-   **Token Endpoint**：获取 Token 的地址，需为有效的 HTTPS 地址。
-   **令牌端点认证方式**：Token Endpoint 的认证方式。新增时请完整填写；编辑时留空表示保留原有客户端配置。
-   **Access Token 过期时间**、**Refresh Token 过期时间**：通过日期选择器选择，均为必填项。

> **说明**
>
> 控制台的自定义 OAuth 服务方只支持托管已有 Token。如需通过浏览器授权接入标准 OAuth 服务方，使用[创建 Credential API](../../../../application-api-reference/managed-agents-api/vault-api/credential-api/credential-create.md)的 `INIT_BY_CLIENT_ID_SECRET_ID` 模式。

通过 API 创建时，`auth.expires_at` 在 `mode=INIT_BY_ACCESS_TOKEN` 时必填，`auth.refresh.expires_at` 在提交 `refresh` 对象时必填；填写时必须为 RFC 3339，格式不符会返回校验错误。钉钉 DWS 选择**无 Access Token** 的首次浏览器授权不需要填写过期时间。

钉钉 DWS 服务方点击**创建并授权**后，可点击**打开授权页**前往钉钉完成授权，页面会展示**刷新状态**（刷新中、刷新已过期、刷新成功）。授权失败或过期时，按提示**删除并重新创建**：重新授权需要先删除本次创建的密钥，再填写新的授权信息。

| 状态 | 含义 | 处理 |
| --- | --- | --- |
| 活跃 | 已保存并启用 | 可以绑定到会话；关注 Token 到期时间和实际 API 权限 |
| 等待授权 | 已生成授权链接，等待浏览器授权 | 打开创建响应中的 `authorization_url` 完成授权 |
| 需要重新授权 | Refresh Token 已过期，或连续刷新失败达到阈值 | 钉钉 DWS 可重新发起授权；其他 OAuth 服务方更新 Token 或重新创建 |

`authorization_url` 只在创建响应（或钉钉 DWS 更新响应）中返回，获取接口不返回该字段。授权窗口约 10 分钟，超时或丢失链接后需重新发起授权。

标准 OAuth 服务方的[更新 Credential](../../../../application-api-reference/managed-agents-api/vault-api/credential-api/credential-update.md)接口不接受 `INIT_BY_CLIENT_ID_SECRET_ID` 和 `authorization`；浏览器授权链接过期后，需删除并重新创建凭据，或更新 Access Token。

> **说明**
>
> ENV OAuth 类型下，Access Token、Client Secret、Refresh Token 等敏感值同样仅写入时传入，响应中不返回真实值。

> **说明**
>
> 同一 Vault 内 `secret_name` 不能重复，否则创建 Credential 会失败。
>
> 同一会话绑定多个 Vault 时，不同 Vault 之间的 `secret_name` 不能重复，也不要使用前缀相同的名称（例如 `API_KEY` 与 `API_KEY_V2`）。否则创建会话会失败。

<a id="密钥替换机制"></a>

<a id="h-cred-injection"></a>

## 密钥替换机制

密钥通过占位符 + 网关替换的方式注入，智能体本身不接触真实密钥：

1.  **占位符引用**：智能体在工具或 MCP 代码中通过环境变量 `${变量名}` 引用密钥，并把占位符放进需要鉴权的请求头。例如 `Authorization: Bearer ${MY_API_KEY}` 或 `X-API-Key: ${MY_API_KEY}`。
2.  **网关替换**：请求出网时，网关检查目标域名是否在**允许的域名**列表中。命中则将请求头中的占位符替换为真实密钥；未命中则保留占位符原文，目标域名只收到占位符。
3.  **作用范围**：仅请求头中的占位符会被替换；请求体与查询参数中的占位符保持原样。
4.  **主机匹配规则**：精确匹配与通配匹配；匹配忽略大小写，端口不参与匹配；`*.example.com` 匹配其子域，不含裸域 `example.com`，裸域需单独列出。
5.  **重定向安全**：请求经重定向（3xx）跨域到**允许的域名**之外的地址时，重定向后的请求不再替换。

> **重要**
>
> 直接从环境变量取值当密钥用即可，无需在代码里写死密钥。把占位符放进需要鉴权的请求头，请求出网时会自动替换为真实密钥。

<a id="选择出网范围"></a>

<a id="h-cred-hosts"></a>

## 选择出网范围

创建密钥时**出网范围**可设为**不受限**或**受限**，对应**允许的域名**的两种填写方式：

-   **`*`（不受限）**：发往全部域名的请求都会替换为真实密钥，适合不需要限制密钥发送范围的场景。需知悉风险（全部被访问域名都会收到该密钥）并勾选确认。
-   **精确域名（受限）**：如 `api.example.com`、`*.example.com`，仅发往匹配域名的请求替换为真实密钥，其余请求只收到占位符；占位符不含真实密钥，泄露也不影响密钥安全。适合密钥只应发往自有服务的场景。至少填写一个域名，域名格式不正确或超过 10 个时会提示错误。

<a id="在代码中引用密钥"></a>

<a id="h-cred-code"></a>

## 在代码中引用密钥

无需特殊 SDK：在工具或 MCP 代码中像普通环境变量一样读取，并把占位符放进需要鉴权的请求头。读到的是占位符，请求发往匹配域名时由网关自动替换为真实密钥：

<a id="code-block"></a>

```python
import os, requests

# 读到的是占位符，无需关心真实值
token = os.environ["MY_API_KEY"]
requests.get("https://api.example.com/v1/data",
             headers={"X-API-Key": token})
```

如果目标服务使用 `Authorization: Bearer`，写成 `headers={"Authorization": f"Bearer {token}"}` 即可。

<a id="与环境变量的区别"></a>

<a id="h-cred-diff"></a>

## 与环境变量的区别

会话获取外部取值有两种方式：会话环境变量（`environment_variables`）与密钥库密钥。两者都在代码中以环境变量按名读取，但值形态与安全姿态不同：

| 维度 | 会话环境变量 | 密钥库密钥 |
| --- | --- | --- |
| 容器内形态 | 真实值 | 占位符 |
| 真实值出现时机 | 容器内全程可读 | 仅出网网关命中生效域名的一瞬间 |
| 域名限制 | 无 | 仅发往生效域名的请求被替换为真实值 |
| 鉴权方式限制 | 无，值可在代码中自由使用 | 请求头中的占位符会被替换；请求体与查询参数中的占位符不会被替换 |
| 复用与轮换 | 随会话配置，修改需更新会话 | 密钥库跨会话复用，集中更新与轮换 |
| 适用场景 | 非敏感配置，或底层鉴权方式未知的 SDK/技能 | 要求密钥不外泄的高敏感场景 |

-   使用第三方 SDK 或技能且鉴权信息位于请求体或查询参数时，网关无法替换，请改用会话环境变量。
-   会话环境变量的真实值可被容器内代码读取或打印，可能进入日志与模型上下文，高敏感密钥请使用密钥库。

<a id="绑定到会话"></a>

<a id="h-vault-bind"></a>

## 绑定到会话

在创建会话时，**密钥库**字段选择已创建的密钥库。会话运行期间，MCP 服务和技能可通过变量名引用密钥值。

> **说明**
>
> Git 仓库的访问令牌随 Git 资源提交，不使用密钥库。轮换令牌使用[更新 Git 仓库凭据](../../../../application-api-reference/managed-agents-api/session-api/session-resources-api/session-resource-update.md)。

<a id="下一步"></a>

## 下一步

-   [发起会话](../../../../application-api-reference/managed-agents-api/session-api/session-create.md)：创建会话时绑定密钥库。
-   [定义 Agent](../managed-agents-agent/managed-agents-agent-definition.md)：在智能体上挂载需要鉴权的 MCP 服务或技能。
