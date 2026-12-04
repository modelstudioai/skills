---
source_url: https://help.aliyun.com/zh/model-studio/add-an-ai-assistant-to-your-work-wechat
---

# 在企业微信中集成一个 AI 助手

在阿里云上，您无需任何编码，即可为您的组织在企业微信上集成一个有大模型能力加成的 AI 助手。这个助手可以全天候（7x24）响应用户咨询，还能解答私域问题，成为您企业的专属助手，提升用户体验，增强业务竞争力。

<a id="方案概览"></a>

<a id="9f090f0e31045"></a>

## 方案概览

<table><tbody><tr><td><p>在企业微信中集成一个 AI 助手，只需几步：</p><ol><li><p><strong>创建大模型问答应用</strong>：通过阿里云百炼创建一个大模型应用，并获取调用大模型应用 API 的相关凭证。</p></li><li><p><strong>创建企业微信应用</strong>：创建一个企业微信应用，为您的企业微信组织提供问答服务。</p></li><li><p><strong>创建企业微信连接流：</strong>基于阿里云的 AppFlow 服务，在无需编写代码的情况下，完成企业微信应用和阿里云百炼 RAG 应用的关联，最终实现用户在企业微信聊天中和 RAG 应用对话。</p></li><li><p><strong>配置企业微信应用</strong>：为企业微信应用配置接收消息，即可在聊天中回答用户问题。</p></li><li><p><strong>为大模型问答应用增加私有知识：</strong>开启知识检索增强（RAG），为大模型问答应用增加知识库，让 AI 机器人能回答私有领域的问题，帮助您更好地应对用户咨询。</p></li></ol><p><img src="https://help-static-aliyun-doc.aliyuncs.com/assets/img/zh-CN/4005080371/p833943.png" alt="image"></p></td><td><p><img src="https://help-static-aliyun-doc.aliyuncs.com/assets/img/zh-CN/7752553271/p834112.gif" alt="b681241d-ee05-4416-a3f9-52bca113ff81"></p></td></tr></tbody></table>

<a id="1-创建大模型问答应用"></a>

<a id="e9e4d5a24buxu"></a>

## 1\. 创建大模型问答应用

首先创建百炼应用，获取大模型推理 API 服务。

> 阿里云百炼提供的[新用户免费额度](../../model-user-guide/test-1/new-free-quota.md)可以完全覆盖本教程所需资源消耗。额度消耗完后按 token 计费，相比自行部署大模型可以显著降低初期投入成本。

<a id="1-1-创建应用"></a>

<a id="4f8c2f65a6wpc"></a>

### 1.1 创建应用

1.  在[**创建旧版智能体**](https://bailian-legacy.console.aliyun.com/cn-beijing/?tab=app#/app-center?appType=Agent&create=true)表单中输入**应用名称**，然后单击**立即创建**。
    
2.  在**应用配置**页面，模型选择千问-Plus，其他参数保持默认。
    
    > 您可输入Prompt设置角色，引导模型应对客户咨询。
    

<a id="code-block"></a>

```text
你叫小助，可以帮助用户解答产品选购、使用等方面的问题。
```

在右侧**调试**区域输入问题进行测试，智能体将按照提示词设定进行回复，例如询问身份时会回答"我叫小助"。 3. 在页面右侧可以提问验证模型效果。不过目前它还无法准确回答您公司的商品信息。点击右上角的**发布**，我们将在后面的步骤中去解决这一问题。

<a id="1-2-获取调用-api-所需的应用id和api-key"></a>

<a id="48d862bea9yrn"></a>

### 1.2 获取调用 API 所需的应用ID和API Key

为了在后续通过 API 调用大模型应用的能力，需要获取阿里云百炼API Key和应用 ID。

1.  在[应用管理](https://bailian.console.aliyun.com/?tab=app#/app-center)中可以查看所有百炼应用 ID。保存应用 ID 到本地用于后续配置。
    
    在应用概览页面，单击**应用ID**右侧的复制图标即可复制应用ID。
    
2.  前往[API Key](https://bailian.console.aliyun.com/?tab=app#/api-key)页面，点击**创建API Key**，在弹出窗口中创建一个新 API-Key。保存 API-Key 到本地用于后续配置。
    

<a id="2-创建企业微信应用"></a>

<a id="44697bdbf6foe"></a>

## 2\. 创建企业微信应用

接下来您需要在您的组织中创建应用，作为 AI 助手回答用户问题。

<a id="2-1-创建应用"></a>

<a id="1900e02f7ayuo"></a>

### 2.1 创建应用

1.  访问[企业微信开发者中心](https://developer.work.weixin.qq.com/login)，扫码登录，点击**立即创建**。根据指引选择**以企业身份创建**和**企业内部应用**。
2.  在顶部导航栏中，选择**应用管理**，在**应用**页面下半部分点击**创建应用**。
3.  在**创建应用**页面，填写**应用名称**和**应用介绍**，上传应用 logo，选择可见范围，完成后点击**创建应用**。

<a id="2-2-获取企业-id-应用agentid-和-secret"></a>

<a id="8aa50710757ev"></a>

### 2.2 获取企业 ID、应用AgentId 和 Secret

1.  在应用详情页面，复制 AgentID和 Secret，用于下一步创建连接流。
2.  在顶部导航栏中，选择**我的企业**，在**企业信息**页面，复制企业 ID，用于下一步创建连接流。

<a id="3-创建企业微信连接流"></a>

<a id="3bea46ab0defc"></a>

## 3\. 创建企业微信连接流

AppFlow 可以让您在不写代码的情况下，通过界面配置就可以将阿里云百炼 RAG 应用和企业微信连接起来。您可以通过预置的 AppFlow 模板创建一个企业微信连接流。

1.  使用[AppFlow模板](https://appflow.console.aliyun.com/vendor/cn-hangzhou/flow/fastTemplate/tl-qiyeweixinself0813shzoa?from=solution)创建连接流，点击**立即使用**进入创建流程。在 AppFlow 中找到**企业微信自建应用大模型自动回复**模板，单击**立即使用**。
    
2.  在企业微信的**账户授权**配置向导页，点击![image](https://help-static-aliyun-doc.aliyuncs.com/assets/img/zh-CN/6252853471/p935918.png)按钮，再点击**添加新凭证**。
    
    在**请选择凭证**下拉框右侧点击刷新按钮（若已有凭证可直接选择），或点击下方**添加新凭证**按钮创建新的企业微信凭证。
    
3.  在**创建凭证**对话框中，设置一个自定义凭证名称，填入之前获取的企业微信的企业ID、应用 AgentId 和 Secret。保存AppFlow生成的 Token 和 EncodingAESKey到本地（[4.1 配置API接收消息](add-an-ai-assistant-to-your-work-wechat.md#d6e2ae9678564)时需要填写）、保存IP白名单到本地（在[4.2 配置企业可信IP](add-an-ai-assistant-to-your-work-wechat.md#9bbf4aacacund)时需要填写）。点击**下一步**。
    
4.  点击**保存**，完成配置。
    
5.  在阿里云百炼的**账户授权**配置向导页，点击![image](https://help-static-aliyun-doc.aliyuncs.com/assets/img/zh-CN/6252853471/p935919.png)按钮，再点击**添加新凭证**。在**创建凭证**对话框中，设置一个自定义凭证名称，并填入之前获取的 API-KEY。
    
6.  在**执行动作**配置向导页，填写**应用Id**，**应用Id**可以[在阿里云百炼控制台应用管理](https://bailian.console.aliyun.com/#/app-center)获取，完成后点击**下一步**。
    
7.  在**基本信息**配置向导页，填写**连接流名称**和**连接流描述**（建议保持默认），完成后点击**下一步**。
    
8.  界面提示流程配置成功，复制并保存 **WebhookUrl**（[4.1 配置API接收消息](add-an-ai-assistant-to-your-work-wechat.md#d6e2ae9678564)时需要填写），点击**发布**。
    

<a id="4-配置企业微信应用"></a>

<a id="d148f347d1bum"></a>

## 4\. 配置企业微信应用

有了 Webhook 地址后，接下来您可以在企业微信应用中配置接收消息来回答用户问题了。

<a id="4-1-配置api接收消息"></a>

<a id="d6e2ae9678564"></a>

### 4.1 配置API接收消息

1.  访问[企业微信应用列表](https://work.weixin.qq.com/wework_admin/frame#apps)。找到刚刚创建的应用，点击应用名称进入详情页面。
    
2.  在应用详情页面，找到接收消息卡片，点击**设置API接收**。
    
3.  在**API接收消息**页面，您可以参考以下说明完成配置，然后点击**保存**。
    
    在 **选择需要接收的消息事件类型** 区域，勾选以下事件：**用户发送的普通消息**、**自定义菜单操作**、**审批状态通知事件**、**外部联系人变更回调**、**微信客服消息和事件**、**支付和退款通知**、**上下游变更回调**、**直播状态变更回调**、**会议室预定状态变更回调**、**成员申请高级功能状态通知**；不勾选 **上报地理位置** 和 **上报进入应用事件**。
    
    -   **URL**填入上一步复制的 **WebhookUrl**。
        
        如果之前未保存WebhookUrl，可访问[AppFlow连接流](https://appflow.console.aliyun.com/vendor/cn-hangzhou/flow/manage)页面，在**操作**列点击**webhookUrl**进行查看。
        
    -   **Token** 和**EncodingAESKey** 填入上一步复制的值。
        
        如果之前未保存，可访问[AppFlow连接凭证](https://appflow.console.aliyun.com/vendor/cn-hangzhou/connector/user/auth/manage)页面，在**公共连接器企业微信**中，找到刚刚配置的凭证，点击**操作**列的**编辑**从凭证中获取。
        
    
    > 如果域名主体校验未通过，请参考[域名主体校验未通过怎么办？](add-an-ai-assistant-to-your-work-wechat.md)进行处理。
    

<a id="4-2-配置企业可信ip"></a>

<a id="9bbf4aacacund"></a>

### 4.2 配置企业可信IP

1.  在应用详情页面，在页面下方开发者接口找到**企业可信IP**卡片，点击**配置**。
2.  在企业可信IP对话框，粘贴复制的 IP 地址，然后点击**确定**。

<a id="4-3-测试应用"></a>

<a id="4058ba069639d"></a>

### 4.3 测试应用

你可以在企业微信中搜索应用并发送消息，查看效果。

1.  在企业微信顶部搜索框搜索应用名称，点击应用进入聊天。在搜索栏中输入**AI 助手**，在搜索结果的**应用**分类下找到并单击**AI 助手**。
2.  与应用对话，进行交流互动。进入聊天后，发送问题进行测试，**AI 助手**将自动生成回复内容。

<a id="5-为大模型问答应用增加私有知识"></a>

<a id="ebb1851659l79"></a>

## 5\. 为大模型问答应用增加私有知识

<a id="5-1-配置知识库"></a>

<a id="2c287c4de54w0"></a>

### 5.1 配置知识库

接下来，我们可以尝试让大模型在面对客户问题时参考这份文档，以产出一个更准确的回答和建议。

假设您在一家售卖智能手机的公司工作。您的企业微信用户会有很多涉及智能手机相关的问题，如支持双卡双待、屏幕、电池容量、内存等信息。不同机型的详细配置清单参考：[阿里云百炼系列手机产品介绍.docx](https://help-static-aliyun-doc.aliyuncs.com/file-manage-files/zh-CN/20240701/geijms/%E7%99%BE%E7%82%BC%E7%B3%BB%E5%88%97%E6%89%8B%E6%9C%BA%E4%BA%A7%E5%93%81%E4%BB%8B%E7%BB%8D.docx)。

1.  打开[**数据集**](https://bailian.console.aliyun.com/cn-beijing/rag/connector/list)，在目标文件数据集上单击**详情**。  
    选择目标类目，再单击**导入数据**。  
    上传以下手机产品介绍示例文件。
    
    > 根据您上传的文档大小，百炼需要一定时间解析，通常占用1~6分钟，请您耐心等待。
    
    在导入数据页面，**导入方式**选择**本地上传**。支持 .pdf、.doc、.docx、.txt、.md、.pptx、.ppt、.png、.jpg、.jpeg、.bmp、.gif、.xls、.xlsx 格式，单文档最大 100MB 或 1000 页，单图片最大 20MB，最多上传 200 个文件。文件将被存储到新加坡区域。**文档识别**选择**文档智能解析**，可按需在**新增标签**区域添加标签。
    
2.  首次使用时，在[**知识库**](https://bailian.console.aliyun.com/cn-beijing/rag/knowledge/list)页面单击**立即开通并创建**。
    
    已开通服务的用户可直接[**创建标准版知识库**](https://bailian.console.aliyun.com/cn-beijing/rag/knowledge/create?pipelineCommercialType=standard)。填写**知识库名称**，其余设置可保持默认，点击**下一步**，选择刚才上传的文档，其他参数保持默认即可。后续大模型回答时可以检索参考知识库中的文档。
    
    > 选择向量存储类型时，如果您希望集中存储、灵活管理多个应用的向量数据，可选择**ADB-PG**。
    
    在数据来源中选择**选择文件**，在左侧**默认类目**下勾选目标文档，单击**下一步**。
    
3.  **引用知识：**完成知识库的创建后，可以返回[应用管理](https://bailian.console.aliyun.com/?tab=app#/app-center)进入到刚才创建的应用配置界面，打开**知识库**开关、单击**+知识库**选择目标知识库，测试验证符合预期后点击**发布**。Prompt 中会被自动添加一段信息，以便大模型在后续回答时参考检索出来的信息。
    
    在应用配置页面中，**文件处理**区域可选择**全文引用**、**切片检索**或**自定义处理**三种处理方式。**知识**区域可设置**调用方式**（如**必定调用**），已添加的知识文档支持配置**相似度阈值**和**权重**。
    

<a id="5-2-检验效果"></a>

<a id="14274667880s2"></a>

### 5.2 检验效果

有了参考知识，AI 应用就能准确回答您关于阿里云百炼手机的问题了。![2024-08-12\_22-24-56](https://help-static-aliyun-doc.aliyuncs.com/assets/img/zh-CN/7752553271/p834111.png)

<a id="总结"></a>

<a id="2ef9cb54c8ml8"></a>

## 总结

通过前面的学习，您已经能搭建一个大模型 RAG 应用，并将其以应用的形式添加到企业微信中应对客户咨询，在免费试用额度内无需额外费用。

<a id="应用评测"></a>

<a id="012a3cbc50fpn"></a>

### 应用评测

建议您在正式上线 AI 应用前，组织业务人员一起参与[应用评测](../agent-governance/agenteval/agenteval-start-using/agenteval-introduction.md)，确保大模型应用的回答效果符合预期。如果不符合预期，可以通过[优化提示词](https://edu.aliyun.com/course/3126500/lesson/344730348)、完善补充私有知识、调整文档切分策略等方法来改进回答效果。

<a id="持续改进"></a>

<a id="f978b19e7dwyg"></a>

### 持续改进

<a id="大模型课程"></a>

<a id="6b40f0f011n3v"></a>

#### 大模型课程

系统体验的改进优化永远没有终点，您可以考虑学习并通过[阿里云大模型ACA认证](https://edu.aliyun.com/certification/aca13)，该认证配套的免费课程能帮助您进一步了解大模型的能力和应用场景，以及如何优化通过大模型的应用效果。

<a id="常见问题"></a>

<a id="f696972e4a25w"></a>

## 常见问题

<a id="域名主体校验未通过怎么办"></a>

<a id="cd23eee222dvj"></a>

### 域名主体校验未通过怎么办？

当您在企业微信后台配置 API 接收消息时，报错提示“域名主体校验未通过，需配置备案主体与当前企业主体相同或有关联关系的域名”。这通常是由于企业微信的相关限制所引起的。为解决此问题，您需要配置一个企业自有域名。

-   如果您的域名已在阿里云备案，您可以参考如下步骤创建一个二级域名作为企业自有域名。
    
    1.  访问[AppFlow域名管理](https://appflow.console.aliyun.com/vendor/cn-hangzhou/flow/domain/manage)页面，单击**添加域名**按钮，进入**添加域名**页面，填入可用的二级域名，如`airobot.example.com`。
        
        在 **设置HTTPS** 步骤中选择 **禁用**，完成后系统在 **添加DNS记录** 步骤生成一条 CNAME 记录值（格式为 `xxx.appflow.aliyunnest.com`），需将该记录配置到域名的 DNS 解析中。
        
    2.  参考[CNAME 记录](https://help.aliyun.com/zh/dns/pubz-add-parsing-record)，将该二级域名解析到上一步的**记录值**。
        
    3.  解析配置完成后，返回**添加域名**页面，点击**提交**。
        
    4.  使用该二级域名替换[API接收消息](add-an-ai-assistant-to-your-work-wechat.md#d6e2ae9678564)的URL（即已经填写的WebhookUrl）中的主机名。
        
-   如果您的域名没有在阿里云备案，您可以参考如下步骤，将API接收消息中的URL配置为您的企业自有域名，并在企业自有域名对外提供服务的Nginx上配置转发规则，将请求转发到连接流的WebhookUrl。
    
    1.  在AppFlow的[连接凭证](https://appflow.console.aliyun.com/vendor/cn-hangzhou/connector/user/auth/manage)页面编辑企业微信的连接凭证。
        
    2.  点击**下一步**，勾选**内网代理**。
        
    3.  首次勾选**内网代理**时，会弹出AppFlow服务关联角色授权创建页面，请您确认并授权。
        
        弹窗中角色名称为 `AliyunServiceRoleForAppFlow`，权限策略为 `AliyunServiceRolePolicyForAppFlow`，确认后单击**授权**。
        
    4.  配置可信域名。
        
        <a id="sec-tabs"></a>
        
        <a id="使用计算巢nginx代理"></a>
        
        <a id="使用计算巢nginx代理-h4"></a>
        
        #### 使用计算巢Nginx代理
        
        如果您没有在阿里云备案的可信主体域名，同时也没有Nginx代理，可以通过点击**部署Nginx代理实例**一键自动为您部署并配置Nginx代理。按控制台提示直接确认订单或更改您期望的配置下单，等待部署完成即可。部署过程通常耗时1-3分钟，请刷新列表并耐心等待。
        
        部署完成后，点击下拉框选择计算巢实例，用计算巢实例Host替换[API接收消息](add-an-ai-assistant-to-your-work-wechat.md#d6e2ae9678564)的URL（即已经填写的WebhookUrl）中的主机名，复制IP白名单并添加到[企业可信IP](add-an-ai-assistant-to-your-work-wechat.md#9bbf4aacacund)中，点击**保存**，完成配置。
        
        <a id="使用自有的nginx代理"></a>
        
        <a id="使用自有的nginx代理-h4"></a>
        
        #### 使用自有的Nginx代理
        
        使用您自有的Nginx进行代理，同时也需要一台ECS或托管实例进行消息转发。
        
        1.  选择ECS实例或托管实例，并将IP白名单添加到[企业可信IP](add-an-ai-assistant-to-your-work-wechat.md#9bbf4aacacund)中。
            
        2.  如果您没有实例，可单击**新增实例**前往ECS购买页新购ECS，或者创建托管实例。
            
            > 托管实例需要您在非阿里云服务器中找一台可以访问公网的机器，再按照[阿里云托管实例](https://help.aliyun.com/zh/ecs/user-guide/manage-servers-that-are-not-provided-by-alibaba-cloud)安装云助手。
            
        3.  点击**保存**，完成配置。
            
        4.  使用Nginx的IP地址替换[API接收消息](add-an-ai-assistant-to-your-work-wechat.md#d6e2ae9678564)的URL（即已经填写的WebhookUrl）中的主机名。
            
        

<a id="配置企业可信-ip-时-报错-以下ip属于第三方服务商-为保证企业数据安全-请配置本企业服务器的ip"></a>

<a id="cc72915644bm4"></a>

### 配置企业可信 IP 时，报错“以下IP属于第三方服务商，为保证企业数据安全，请配置本企业服务器的IP”？

报错原因：企业微信出于安全考虑，调用通讯录、身份校验接口时需要校验可信域名和可信 IP，其中一个可信 IP 仅能用于企业微信中的一个企业，如果用于多个企业将被认定为服务商，从而导致通讯录、身份校验等接口不可用。

如果您有阿里云的云服务器 ECS，您可以使用阿里云服务器进行请求转发，解决可信 IP 的问题：

1.  修改 AppFlow 中配置的企业微信的连接凭证。在 AppFlow 控制台左侧导航栏单击**连接凭证**，在连接器列表中选择**企业微信**，找到目标凭证，单击操作列的**编辑**。
    
2.  修改内容：在**内网代理配置**页面选择**使用可信主体域名ECS实例**或**使用自有Nginx代理ECS实例**，选择对应地域和实例， 点击保存。
    
    页面下方包含 **IP白名单** 区域，可在文本域中查看白名单IP，单击 **复制IP** 将其复制。
    
3.  将代理机器的 IP 添加到企业微信可信 IP。访问[企业微信应用列表](https://work.weixin.qq.com/wework_admin/frame#apps)，进入应用详情页面，在页面下方开发者接口找到**企业可信IP**卡片，点击**配置**。
    

如果您有自己的非阿里云的机器，您可以将自有机器托管到阿里云，并使用托管机器进行请求转发，解决可信 IP 的问题：

1.  在您的非阿里云服务器中找一台可以访问公网的机器，按照[文档](https://help.aliyun.com/zh/ecs/user-guide/manage-servers-that-are-not-provided-by-alibaba-cloud)安装云助手 。
    
2.  修改 AppFlow 中配置的企业微信的连接凭证。在 AppFlow 控制台左侧导航栏单击**连接凭证**，在连接器列表中选择**企业微信**，找到目标凭证，单击操作列的**编辑**。
    
3.  修改内容：在**内网代理配置**页面选择**使用可信主体域名ECS实例**或**使用自有Nginx代理ECS实例**，选择对应托管地域和托管实例， 点击**保存**。
    
    选择 **托管实例** 后，需配置 **IP白名单**；若页面提示"无法获取您的代理转发机器公网"，请自行查询出口IP并添加至白名单。
    
4.  将代理机器的 IP 添加到企业微信可信 IP。访问[企业微信应用列表](https://work.weixin.qq.com/wework_admin/frame#apps)，进入应用详情页面，在页面下方开发者接口找到**企业可信IP**卡片，点击**配置**。
    

<a id="记录-ai-助理对话日志"></a>

<a id="4ba2025501ufl"></a>

### 记录 AI 助理对话日志

如果您想要记录 AI 助理对话日志并进行分析，您可以参考如下内容在 Appflow 中添加日志节点，将对话内容记录在阿里云日志服务中。

1.  访问[AppFlow控制台](https://appflow.console.aliyun.com/vendor/cn-hangzhou/flow/manage)，在表格操作列点击**详情**，在详情页面右上角点击**创建新版本**。
    
2.  在编辑页面阿里云百炼步骤之后，点击**+**添加新的步骤。**行业类型**选择**阿里云**，**公共连接器**选择**SLS日志云服务**。
    
3.  选择执行动作**写入日志**，点击**保存，进入下一步**。
    
4.  点击**添加新凭证**。在创建凭证对话框，根据表单填入信息，完成角色创建和授权。创建完成后，选择凭证，并点击**保存，进入下一步**。
    
5.  选择地域、Project 和 Logstore。填入所需的日志信息，左侧输入框是日志Key，直接输入，右侧是日志Value，通过插入变量获取上下文中信息。
    
    1.  如果您已经创建过用于存储 AI 助手日志的阿里云日志服务的Project和Logstore，则可以直接使用，如果没有创建过，可以参考[创建Project和Logstore](https://help.aliyun.com/zh/sls/getting-started#section-2l7-ol2-zro)创建。创建完成后无需接入日志，进入Logstore详情页面，在页面右上角点击开启索引，使用默认的全文索引即可。开启索引后才可以在日志服务进行在线日志查询和分析。
    2.  选择地域、Project 和 Logstore。填入所需的日志信息，左侧输入框是日志Key，直接输入，右侧是日志Value，通过插入变量获取上下文中信息。
6.  保存并发布连接流版本。
    
7.  进行对话测试，并查看日志。
    

<a id="如何查看连接流的webhookurl"></a>

<a id="2e8fdc7215xkz"></a>

### 如何查看连接流的WebhookUrl？

1.  访问[AppFlow控制台的连接流](https://appflow.console.aliyun.com/vendor/cn-hangzhou/flow/manage)页面。
2.  在**操作**列点击**webhookUrl**进行查看。
