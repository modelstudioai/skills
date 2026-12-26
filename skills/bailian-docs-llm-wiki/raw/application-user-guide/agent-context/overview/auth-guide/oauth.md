---
source_url: https://help.aliyun.com/zh/model-studio/connector/oauth
---

# OAuth 2.0 配置

Salesforce 与 MaxCompute 的 OAuth 2.0 配置，以及阿里云产品 App 的 RAM 官方 OAuth 应用分配与授权流程。

Connector 中使用 OAuth 2.0 的 App 分为两类：

-   Salesforce on Alibaba Cloud、MaxCompute：需要先在 Connector 中创建 **身份验证配置**。
-   通过阿里云官方 OAuth 应用接入的阿里云产品 App：直接通过授权窗口完成账号授权，无需创建身份验证配置。RAM 用户首次使用前需在 RAM 控制台完成官方应用分配。

用户不把密码交给平台，而是跳转到对方系统登录并同意授权，平台拿到的是可撤销的令牌。

<a id="字段速查"></a>

## 字段速查

| App | 必填字段 | 可选字段 |
| --- | --- | --- |
| Salesforce on Alibaba Cloud | 组织域名、Client ID、Client Secret | — |
| MaxCompute | — | Scope |

除此之外，每个配置都有共有的 **配置名称** 字段，见[创建身份验证配置](create-config.md)。

<a id="salesforce-on-alibaba-cloud"></a>

## Salesforce on Alibaba Cloud

页面提示：请输入您的 Salesforce 组织域名和 OAuth 应用凭证。

| 字段 | 是否必填 | 说明 |
| --- | --- | --- |
| 组织域名 | 是 | 你的 Salesforce on Alibaba Cloud 组织地址，形如 `xxx.my.salesforce.com` |
| Client ID | 是 | Salesforce External Client App 的 Consumer Key |
| Client Secret | 是 | Salesforce External Client App 的 Consumer Secret |

凭证来自 Salesforce 侧的 External Client App。在 Salesforce 中创建 External Client App 并启用 OAuth 设置后，即可取到这两项，完整步骤见 Salesforce 官方文档 [Create an External Client App](https://developer.salesforce.com/docs/atlas.en-us.sfdx_dev.meta/sfdx_dev/sfdx_dev_auth_eca.htm)。

<a id="配置-oauth"></a>

### 配置 OAuth

创建 External Client App 时，将 **Callback URL** 设置为：

<a id="code-block"></a>

```text
https://connector.aliyuncs.com/api/v1/bailian/connector/runtime/oauth/callback
```

**OAuth Scopes** 至少选择以下三项：

-   `Manage user data via APIs (api)`
-   `Manage user data via Web browsers (web)`
-   `Perform requests at any time (refresh_token, offline_access)`

> **说明**
>
> 组织域名要填你自己组织的地址，不是 `login.salesforce.com`。沙箱环境和生产环境的域名不同，注意不要填错。

<a id="maxcompute"></a>

## MaxCompute

页面提示：请输入授权范围（可选）。

| 字段 | 是否必填 | 说明 |
| --- | --- | --- |
| Scope | 否 | 权限范围，不填则使用默认值 |

MaxCompute 是唯一不需要填任何凭证的 OAuth 2.0 配置，只有一个可选的授权范围。直接单击 **完成** 即可创建。

<a id="阿里云产品-app-ram-官方-oauth-应用分配"></a>

<a id="aliyun-official-oauth"></a>

## 阿里云产品 App（RAM 官方 OAuth 应用分配）

通过阿里云官方 OpenAPI MCP（OAuth 2.0）接入的阿里云产品 App 共用官方 OAuth 应用 `alibabacloud-api-mcp-server`。当前已上线的 App 包括阿里云SLS、阿里云MSE Nacos、阿里云RocketMQ 5.0管理、阿里云PolarDB-X 2.0管理和阿里云SchedulerX任务调度。后续新增的同类 App 也适用此流程。RAM 官方应用分配仅需执行一次，后续连接其他同类 App 时无需重复分配。

以下 App 使用各自的接入方式，不适用此流程：

-   OSS：通过阿里云服务关联角色（SLR）与 Bucket 标签授权。
-   MaxCompute（`MAX_COMPUTE`）：在 Connector 中创建独立的 OAuth 2.0 身份验证配置。
-   数据库连接器（MySQL、PostgreSQL、数据查询类 PolarDB-X 2.0 等）：通过 DMS 导入数据源。
-   云效：通过独立的授权确认窗口（`bailian-connector-runtime`）授权。

> **说明**
>
> -   **阿里云账号（主账号）** 默认拥有该官方应用的访问权限，无需额外分配，首次连接任意一个此类 App 时完成一次 OAuth 授权确认即可。
> -   **RAM 用户 / RAM 角色** 即使已被授予百炼 Connector、OpenAPI MCP 和目标阿里云产品的 RAM 权限策略，也需先由主账号或具备 RAM 管理权限的管理员（如拥有 `AliyunRAMFullAccess` 权限）完成一次官方应用分配。该应用默认的分配类型为 **按需分配**，未分配访问身份时连接会失败。

主账号可直接执行第 4 步；步骤 1–3 由主账号或具备 RAM 管理权限的管理员执行。

1.  **打开 RAM 控制台**：登录阿里云 [RAM 访问控制控制台](https://ram.console.aliyun.com/applications?activeTab=ThirdParty)，在左侧导航选择 **集成管理** > **OAuth 应用（公测）**，进入 **第三方应用** 页签下的 **应用** 列表。
    
2.  **找到官方应用**：进入应用名称为 `alibabacloud-api-mcp-server` 的应用详情页，核对以下信息：
    
    -   显示名称：`official-api-mcp-server`
    -   应用 ID：`4071151845732613353`
    -   应用类型：第三方应用 / 官方应用
    -   授权范围：`openid`、`/internal/acs/openapi`、`aliuid`
    
    该应用默认免安装，已在列表中显示。如果暂未找到，单击 **安装官方应用**，选择 **OpenAPI MCP Server** 完成安装。
    
3.  **分配访问身份**：选择以下任一方式完成分配。
    
    -   **按需分配（默认，推荐）**：按最小权限原则分配。在应用详情页切换到 **允许访问的身份** 页签，单击 **添加用户或角色**，筛选并勾选目标 **RAM 用户** 或 **RAM 角色**，单击 **确定**。
    -   **允许所有身份访问**：如需向当前阿里云账号下所有 RAM 用户和 RAM 角色开放访问权限，在 **基本信息** 区域单击 **分配类型** 右侧的 **编辑**，选择 **允许所有身份访问** 并单击 **确定**。
4.  **连接阿里云产品 App**：使用实际连接该 App 的账号身份进入 Connector 控制台，连接任意一个此类 App，在弹窗中完成 **授权阿里云账号**（`official-api-mcp-server`）确认。创建其他同类 App 实例时会自动复用已授权账号，直接显示 **已授权**，无需再次弹出 OAuth 授权窗口。
    

<a id="凭证轮转"></a>

## 凭证轮转

对方系统里更换了 Client Secret 之后，原配置随之失效，基于它建立的连接会一并失败。

处理方式：新建一个身份验证配置填入新凭证，用新配置重建连接，确认可用后删除旧连接。

> **警告**
>
> 不要在对方系统删除仍在使用的 OAuth 应用。应用一删，所有基于它的连接立刻中断，且无法通过重新授权恢复。

<a id="授权失败排查"></a>

## 授权失败排查

| 现象 | 常见原因 |
| --- | --- |
| 单击确定后没有跳转 | 浏览器拦截了弹窗，允许弹窗后重试 |
| 跳转后提示应用无效 | Client ID 填错，或对方系统里的应用未启用 |
| 授权成功但工具调用失败 | 权限范围不足，或对方系统侧未开通对应 API |
| 提示回调地址不匹配 | 对方系统的应用里没有登记平台的回调地址 |
| RAM 用户连接阿里云产品 App 提示无权限或 OAuth 授权失败 | 已授予 RAM 权限策略但未在 RAM 控制台分配官方 OAuth 应用 `alibabacloud-api-mcp-server`，见[阿里云产品 App（RAM 官方 OAuth 应用分配）](#aliyun-official-oauth) |

> **重要**
>
> 只用一个 API Key 就能连的 App 见[API Key 配置](api-key.md)，不需要去对方系统注册应用。
