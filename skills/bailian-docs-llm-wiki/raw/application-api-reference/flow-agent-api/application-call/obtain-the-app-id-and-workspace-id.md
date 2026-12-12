---
source_url: https://help.aliyun.com/zh/model-studio/obtain-the-app-id-and-workspace-id
---

# 获取APP ID和Workspace ID

通过 API 调用阿里云百炼的应用（ 智能体 、 工作流 ）时，需提供凭证来指定目标应用及其所属的业务空间：

-   应用位于**默认业务空间**，仅需提供 APP ID。
-   应用位于**子业务空间**，需同时提供 APP ID 和 Workspace ID。

本文介绍如何获取这些凭证：APP ID 通过控制台获取；Workspace ID 支持通过控制台、百炼 CLI 或 OpenAPI 查询。更多业务空间相关内容请参考：[业务空间权限管理](../../../model-user-guide/security-and-compliance/permission-management-overview.md#dac6676deelh2)。

<a id="获取app-id"></a>

<a id="2612f896detsz"></a>

## 获取APP ID

在通过 API 调用任一应用时，都需要提供其唯一的`APP ID`。

1.  访问[应用管理](https://bailian.console.aliyun.com/#/app-center)界面；
2.  在应用列表中找到目标应用，复制应用的`APP ID`。

<a id="获取workspace-id"></a>

<a id="732535cfc959h"></a>

## 获取Workspace ID

`Workspace ID`是业务空间的唯一标识。在调用子业务空间下的应用，或德国（法兰克福）、华北2（北京）、新加坡、中国香港、日本（东京）地域下的模型时，API 请求中才必须包含`Workspace ID`，Workspace ID 是这些地域 [Base URL](../../../model-user-guide/get-started-with-models/regions.md) 的组成部分。

<a id="获取当前业务空间-id"></a>

<a id="6cc9270e83h9d"></a>

### 获取当前业务空间 ID

适用于快速查找当前登录并使用的业务空间的 ID。

1.  访问[阿里云百炼控制台](https://bailian.console.aliyun.com/cn-beijing?spm=5176.29619931.J__Z58Z6CX7MY__Ll8p1ZOR.1.7dd7521cmX1pAh&tab=model#/model-market)首页，选择目标地域；
2.  再点击页面右上角的![image](https://help-static-aliyun-doc.aliyuncs.com/assets/img/zh-CN/9465204771/p1061404.png)图标；
3.  在弹出的对话框中即可查看并复制**业务空间ID**。

> RAM 子账号默认只能查看其已加入的业务空间的 ID。

<a id="查询所有业务空间-id"></a>

<a id="4c1d1e89ff9lb"></a>

### 查询所有业务空间 ID

适用于需要查询或管理主账号下全部业务空间的场景，支持以下三种方式：

<a id="方式一-通过控制台查询"></a>

#### 方式一：通过控制台查询

1.  使用**主账号**或**授权子账号**登录阿里云百炼控制台；
2.  单击右上角的![image](https://help-static-aliyun-doc.aliyuncs.com/assets/img/zh-CN/3646850671/p1005980.png)图标，前往[业务空间管理](https://bailian.console.aliyun.com/?tab=globalset#/efm/business_management)界面；
3.  在**Workspace ID**列，查看并复制所需业务空间的 ID。

> **重要**
>
> 此操作要求使用主账号，或已授予`AliyunBailianFullAccess`/`AliyunBailianControlFullAccess`权限的 RAM 子账号。若无相应权限，访问页面将提示权限不足。关于如何授权，请参考[管理权限](https://help.aliyun.com/zh/model-studio/member-management)。

<a id="方式二-通过百炼-cli-查询"></a>

#### 方式二：通过百炼 CLI 查询

需先完成[百炼 CLI 安装与鉴权](../../../cli/getting-started/installation.md)，再执行以下命令，列出当前账号下全部业务空间的名称、Workspace ID 及默认业务空间标识：

<a id="code-block"></a>

```bash
bl workspace list
```

输出示例：

<a id="code-block-2"></a>

```text
Name              Workspace ID          Default
─────────────────────────────────────────────────
默认业务空间       llm-xxxxxxxxxxxxxxxx  Yes
marketing         ws-xxxxxxxxxxxxxxxx   -
```

命令参数说明请参考[百炼 CLI 配置与工具](../../../cli/capabilities/platform-management/config.md#bl-workspace-list)。

<a id="方式三-通过-openapi-查询"></a>

#### 方式三：通过 OpenAPI 查询

调用 ModelStudio 的 ListWorkspaces 接口，可查询账号下全部业务空间，返回业务空间 ID、名称、所属地域等信息。使用阿里云主账号或 RAM 用户的 AccessKey 发起调用，RAM 用户需具备`AliyunBailianFullAccess`系统策略，或包含`modelstudio:ListWorkspaces`权限的自定义策略（OpenAPI 的 RAM 权限与控制台业务空间管理所需的[超级管理员](../../../model-user-guide/security-and-compliance/permission-management-overview.md#982297bd47p3i)角色相互独立）。

接口详情与在线调试请参考[ListWorkspaces 接口文档](https://next.api.aliyun.com/api/ModelStudio/2026-02-10/ListWorkspaces)。

<a id="下一步"></a>

<a id="dde6ce4a1cgpf"></a>

## 下一步

获取凭证后，即可参考[工作流与旧版智能体应用 API应用 DashScope API 参考](../../../_short/agent-and-workflow-application-api-reference-ab48d043a951dcb2.md)或[Responses API](openai-responses-api.md)文档，构建并发送 API 请求。

<a id="常见问题"></a>

<a id="0302358feb6q6"></a>

## 常见问题

**Q：为什么 RAM 子账号访问“业务空间管理”页面会报错？**

A：需要将 RAM 子账号设置为[超级管理员](../../../model-user-guide/security-and-compliance/permission-management-overview.md#982297bd47p3i)才能使用该页面。
