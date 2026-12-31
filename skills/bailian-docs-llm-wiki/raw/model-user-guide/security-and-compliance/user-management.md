---
source_url: https://help.aliyun.com/zh/model-studio/user-management
---

# 账号管理

在百炼控制台账号管理页面管理可访问百炼控制台的 RAM 用户与 RAM 角色，及其在各业务空间的页面权限。

<a id="账号管理概述"></a>

<a id="um-overview"></a>

## 账号管理概述

账号管理页面集中管理可访问百炼控制台的 RAM 用户与 RAM 角色，及其在各业务空间的页面权限。[RAM 用户](https://help.aliyun.com/zh/ram/user-guide/overview-of-ram-users)是可登录控制台的子账号；[RAM 角色](https://help.aliyun.com/zh/ram/user-guide/ram-role-overview)不可直接登录，用于授权其他身份访问。

通过百炼的全局管理菜单（[北京](https://bailian.console.aliyun.com/settings/workspace) | [新加坡](https://bailian.console.aliyun.com/ap-southeast-1/settings/workspace) | [弗吉尼亚](https://bailian.console.aliyun.com/us-east-1/settings/workspace) | [法兰克福](https://bailian.console.aliyun.com/eu-central-1/settings/workspace) | [日本（东京）](https://bailian.console.aliyun.com/ap-northeast-1/settings/workspace) | [中国香港](https://bailian.console.aliyun.com/cn-hongkong/settings/workspace)）进入设置页面，在左侧导航栏中选择**账号管理**，也可以直接访问[账号管理页面](https://bailian.console.aliyun.com/settings/user-management)。

账号管理页面由阿里云主账号、[超级管理员](permission-management-overview.md#982297bd47p3i)或业务空间管理员使用；RAM 用户需先在 [RAM 控制台](https://ram.console.aliyun.com/users)获得访问百炼控制台的 RAM 权限。

账号管理页面提供以下功能：

1.  添加 RAM 用户与 RAM 角色，并维护其显示名称、备注。
2.  为账号配置各业务空间的页面权限，支持单个账号配置和批量配置。
3.  删除账号列表中的 RAM 用户或 RAM 角色。

关于百炼的角色体系与各权限项的作用，参见[权限管理](permission-management-overview.md)。

<a id="管理账号"></a>

<a id="um-manage"></a>

## 管理账号

账号列表包含显示名称、登录名称、RAM ID、类型、备注、操作列。类型的取值为 RAM用户、RAM角色、主账号。

主账号行仅提供编辑操作；RAM 用户行与 RAM 角色行提供编辑、权限管理、删除操作。

-   **添加用户**：单击页面顶部的**添加用户**，在**添加用户**弹窗中完成以下配置后单击**确定**：
    -   类型：选择 RAM用户或 RAM角色，默认为 RAM用户。
    -   在下拉框中选定要添加的账号；弹窗内提供**创建RAM用户**入口。
    -   显示名称：填写显示名称，最多 120 个字符。
    -   登录名称：不可输入。
    -   备注：填写备注，最多 200 个字符。
-   **编辑**：单击行内的**编辑**，在**编辑用户**弹窗中修改显示名称（最多 120 个字符）与备注（最多 200 个字符）；类型与登录名称不可修改，RAM ID 只读显示。

<a id="配置权限"></a>

<a id="um-perm"></a>

## 配置权限

单击 RAM 用户行或 RAM 角色行的**权限管理**，打开**权限详情**抽屉。抽屉上方显示该账号的基础信息，包含类型、RAM ID、显示名称、登录名称、备注；下方权限区域按业务空间显示已配置的页面权限及各页签分类下的权限数量。

未配置权限的账号，权限区域显示**暂未配置权限**。

为未配置权限的账号添加权限的步骤：

1.  在账号管理页面找到目标 RAM 用户或 RAM 角色，单击**权限管理**。
2.  在权限详情抽屉中单击**添加权限**，打开**编辑权限**弹窗，进入业务空间步骤。
3.  选择业务空间（只能选择 1 个），单击**下一步**。
4.  在页面权限步骤中勾选权限项，单击**完成**。

为已配置权限的账号修改权限的步骤：

1.  在账号管理页面找到目标 RAM 用户或 RAM 角色，单击**权限管理**。
2.  在权限详情抽屉中单击目标业务空间下的**编辑**，打开**编辑权限**弹窗。
3.  勾选或取消勾选权限项，单击**确定**。

为账号配置多个业务空间的权限时，需对每个业务空间分别执行上述步骤。

编辑权限弹窗包含全部、模型、应用、其他四个页签，可在搜索框中按权限名称搜索。

各权限项的作用见[权限管理](permission-management-overview.md#9bb20e1217r4f)。

<a id="批量配置权限"></a>

<a id="um-batch"></a>

## 批量配置权限

单击页面顶部的**批量编辑权限**，打开**批量编辑权限**弹窗，无需先在列表中勾选账号。按以下步骤完成批量配置：

1.  在授权主体步骤中搜索并勾选需要授权的账号，可选含主账号在内的全部账号，最多 50 个。
2.  在业务空间步骤中选择业务空间。
3.  在页面权限步骤中勾选权限项。
4.  在授权结果步骤中查看授权结果。

<a id="删除账号"></a>

<a id="um-delete"></a>

## 删除账号

单击 RAM 用户行或 RAM 角色行的**删除**，在**请确认删除**弹窗中输入该账号的 RAM ID 后单击**确认**。主账号不允许删除。

> **警告**
>
> 删除账号后不可恢复。
