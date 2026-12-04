---
source_url: https://help.aliyun.com/zh/model-studio/agent-ram-agent
---

# RAM子账号使用方式和授权操作

如果您有让子账号授权管理阿里云百炼服务调用的需求，首先需要创建RAM用户。您既需要通过RAM控制台进行RAM授权，也需要通过阿里云百炼控制台进行控制台授权。

<a id="创建ram用户"></a>

<a id="437b40c870kw8"></a>

## 创建RAM用户

请参考文档[创建RAM用户](https://help.aliyun.com/zh/ram/user-guide/create-a-ram-user)完成RAM用户创建。

<a id="通过ram控制台授权"></a>

<a id="8976a2506dqx4"></a>

## 通过RAM控制台授权

1.  请访问[RAM控制台](https://ram.console.aliyun.com/users)。
2.  在左侧导航栏选择**身份管理用户**。
3.  在待授权的RAM子账号的**操作**列，点击**添加权限**。在**权限策略**区域的搜索框中搜索并勾选管理听悟服务（Tingwu）的权限（AliyunTingwuFullAccess），并单击**确认新增授权**，完成授权操作。

<a id="通过阿里云百炼控制台授权"></a>

<a id="f6f88a2e83c35"></a>

## 通过阿里云百炼控制台授权

1.  在[**权限管理**](https://bailian.console.aliyun.com/cn-beijing/model/settings/permission)页面单击**添加用户**。
2.  在**添加用户**对话框中，将**类型**设为 **RAM 用户**或 **RAM 角色**。  
    选择目标用户或角色。如需新建 RAM 用户，单击**创建 RAM 用户**。  
    填写**显示名称**、**登录名称**和**备注**，然后单击**确定**。
3.  对新增的用户需要进行权限配置，找到目标用户，点击其右侧的**权限管理**，进行授权操作。在用户列表中，找到目标用户（如 new\_account），单击其操作列的**权限管理**。
4.  进入**权限管理**页面后，点击**添加权限**按钮，选择**管理员**，点击**确定**按钮，完成授权操作。
