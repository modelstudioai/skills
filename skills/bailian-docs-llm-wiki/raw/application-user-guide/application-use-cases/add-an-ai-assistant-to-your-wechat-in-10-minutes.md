---
source_url: https://help.aliyun.com/zh/model-studio/add-an-ai-assistant-to-your-wechat-in-10-minutes
---

# 10分钟让微信公众号成为智能客服

在阿里云上只需 10 分钟即可将您的微信公众号（订阅号）变成 AI 智能客服，以便全天候（7x24）回应客户咨询，提升用户体验、增强业务竞争力。

<a id="方案概览"></a>

<a id="9f090f0e31045"></a>

## 方案概览

<table><tbody><tr><td><p>将微信公众号（订阅号）变成 AI 智能客服，只需 4 步：</p><ol><li><p><strong>创建大模型问答应用</strong>：我们将先通过阿里云百炼创建一个大模型应用，并获取调用大模型应用 API 的相关凭证。</p></li><li><p><strong>搭建微信公众号连接流：</strong>基于阿里云的 AppFlow 服务，在无需编写代码的情况下，完成微信公众号和阿里云百炼 RAG 应用的关联，实现用户在微信公众号聊天中和 RAG 应用对话。</p></li><li><p><strong>验证 AI 智能客服：</strong>接着您可以直接与公众号对话，验证是否配置成功。</p></li><li><p><strong>增加私有知识：</strong>最后可以通过准备一些私有知识，让 AI 助理能回答原本无法准确回答的问题，帮助您更好地应对客户咨询。</p></li></ol><p><img src="https://help-static-aliyun-doc.aliyuncs.com/assets/img/zh-CN/7005080371/p833940.png" alt="image"></p></td><td><p><img src="https://help-static-aliyun-doc.aliyuncs.com/assets/img/zh-CN/9763691271/p825777.gif" alt="7b29f72d-3b9d-4fb1-867f-fc19aa575644"></p></td></tr></tbody></table>

<a id="1-创建大模型问答应用"></a>

<a id="ce514a7c00o5m"></a>

## 1\. 创建大模型问答应用

首先创建百炼应用，获取大模型推理 API 服务。

<a id="1-1-创建应用"></a>

<a id="bd12898cb0gex"></a>

### 1.1 创建应用

1.  访问阿里云百炼控制台的[**智能体**](https://bailian.console.aliyun.com/flow-agent/app-center)页面，单击**创建智能体**。在**创建智能体应用**对话框中输入**应用名称**，保留其他默认设置，然后单击**立即创建**。
    
    > 默认创建新版智能体应用（Agent 2.0）。对话框底部的旧版 Agent 创建入口即将下线，请勿使用。
    
2.  创建完成后自动进入应用配置页。在**规划**区域的模型选择器中单击**更多模型**，选择 Qwen3.7-Plus。其他参数保持默认。
    
    > 您也可以选择输入一些 Prompt，比如设置一些人设以引导大模型更好的应对客户咨询。
    

<a id="code-block"></a>

```text
你叫小助，是我们公司的 AI 助手，可以帮助客户解答产品选购、使用等方面的问题。
请总是给出简短的回答，不要讲太多。
```

3.  单击**体验**页签，在对话窗口中提问验证模型效果。不过您会发现，目前它还无法准确回答你们公司的商品信息。单击右上角的**发布**，我们将在后面的步骤中去解决这一问题。

<a id="1-2-获取调用-api-所需的应用id和api-key"></a>

<a id="48d862bea9yrn"></a>

### 1.2 获取调用 API 所需的应用ID和API Key

为了在后续通过 API 调用大模型应用的能力，需要获取阿里云百炼API Key和应用 ID。

1.  在[**智能体**](https://bailian.console.aliyun.com/flow-agent/app-center)页面找到刚才创建的应用，复制应用卡片上的**ID**，即应用 ID。保存应用 ID 到本地用于后续配置。
2.  前往[**API Key**](https://bailian.console.aliyun.com/cn-beijing/model/settings/api-key)页面，单击**创建API-KEY**，在弹出的对话框中填写**描述**后单击**确定**。新建的 API Key 仅在创建后显示一次，请立即复制并保存到本地用于后续配置。

<a id="2-创建微信公众号连接流"></a>

<a id="3bea46ab0defc"></a>

## 2\. 创建微信公众号连接流

AppFlow 可以让您在不写代码的情况下，通过界面配置就可以将阿里云百炼 RAG 应用和微信公众号连接起来。您可以通过预置的 AppFlow 模板创建一个微信公众号连接流。

如果您的微信公众号已经完成认证，您可以使用微信[客户消息](https://developers.weixin.qq.com/doc/offiaccount/Message_Management/Service_Center_messages.html#%E5%AE%A2%E6%9C%8D%E6%8E%A5%E5%8F%A3-%E5%8F%91%E6%B6%88%E6%81%AF)回复用户在公众号的咨询，如果您没有完成认证，只能使用[被动回复消息功能](https://developers.weixin.qq.com/doc/offiaccount/Message_Management/Passive_user_reply_message.html)回复用户，该功能将消息响应时间限制为 5 秒，超时将无法回复。

是否完成认证可以在[微信公众号后台](https://mp.weixin.qq.com/)，在左侧菜单选择**设置与开发账号设置**，在账号设置页面中查看。您可以根据认证情况选择下面的创建方案。![bcc603653c5d4b75efee061b67274081](https://help-static-aliyun-doc.aliyuncs.com/assets/img/zh-CN/0305512371/p875724.png)

<a id="sec-tabs"></a>

<a id="已经认证的公众号"></a>

<a id="已经认证的公众号-h4"></a>

#### 已经认证的公众号

1.  使用[AppFlow模板](https://appflow.console.aliyun.com/vendor/cn-hangzhou/flow/fastTemplate/tl-kdjfhj1kg123jsj5439fj2?from=solution)创建连接流，点击**立即使用**进入创建流程。![2024-11-07\_16-57-05](https://help-static-aliyun-doc.aliyuncs.com/assets/img/zh-CN/8121790371/p869662.png)
    
2.  访问[微信公众号后台](https://mp.weixin.qq.com/)，在左侧菜单选择**设置与开发开发接口管理**。选择基本配置页签，获取 AppID。![2024-11-07\_16-27-30](https://help-static-aliyun-doc.aliyuncs.com/assets/img/zh-CN/8121790371/p869597.png)
    
3.  在连接流的**账户授权**配置向导页，点击**添加新凭证**并选择**添加新凭证**。在授权页面填入 AppID，点击授权并在新的页面使用微信扫码完成授权。授权后，Appflow 会自动帮您配置公众号，您无需任何操作。授权完成后，您需要回到连接流的**账户授权**配置向导页，选择刚才授权的微信公众号。
    
    > **说明**
    >
    > 在新页面使用微信扫码进行授权时，请务必使用公众号的主管理员账号完成授权操作，否则将导致授权失败。
    
    ![image](https://help-static-aliyun-doc.aliyuncs.com/assets/img/zh-CN/5810021671/p1019036.png) ![2024-11-07\_16-24-15](https://help-static-aliyun-doc.aliyuncs.com/assets/img/zh-CN/8121790371/p869594.png)
4.  在连接流的**账户授权**配置向导页，点击**前往授权**。在创建凭证对话框中，填入之前获取的 API-KEY，并设置一个自定义凭证名称。
    
    ![image](https://help-static-aliyun-doc.aliyuncs.com/assets/img/zh-CN/5810021671/p1019037.png)
5.  在**执行动作**配置向导页，填写已获取的阿里云百炼**应用ID**（[1.2 获取调用 API 所需的应用ID和API Key](add-an-ai-assistant-to-your-wechat-in-10-minutes.md#48d862bea9yrn)），完成后点击**下一步**。![2024-08-15\_15-13-51](https://help-static-aliyun-doc.aliyuncs.com/assets/img/zh-CN/8667073271/p835380.png)
    
6.  在**基本信息**配置向导页，填写**连接流名称**和**连接流描述**（建议保持默认），完成后点击**下一步**。
    
7.  界面提示流程配置成功，点击**发布**。![2024-11-07\_17-04-51](https://help-static-aliyun-doc.aliyuncs.com/assets/img/zh-CN/8121790371/p869670.png)
    

<a id="没有认证的公众号"></a>

<a id="没有认证的公众号-h4"></a>

#### 没有认证的公众号

1.  使用[AppFlow模板](https://appflow.console.aliyun.com/vendor/cn-hangzhou/flow/fastTemplate/tl-djfhj1kg124jsj5439fj2k?from=solution)创建连接流，点击**立即使用**进入创建流程。![2024-11-07\_17-07-32](https://help-static-aliyun-doc.aliyuncs.com/assets/img/zh-CN/8121790371/p869673.png)
    
2.  访问[微信公众号后台](https://mp.weixin.qq.com/)，在左侧菜单选择**设置与开发开发接口管理**。选择基本配置页签，获取 AppID。![2024-11-07\_16-27-30](https://help-static-aliyun-doc.aliyuncs.com/assets/img/zh-CN/8121790371/p869597.png)
    
3.  在连接流的**账户授权**配置向导页，点击**选择新凭证**并选择**添加新凭证**。在授权页面填入 AppID，点击授权并在新的页面使用微信扫码完成授权。授权后，Appflow 会自动帮您配置公众号，您无需任何操作。授权完成后，您需要回到连接流的**账户授权**配置向导页，选择刚授权的微信公众号。
    
    > **说明**
    >
    > 在新页面使用微信扫码进行授权时，请务必使用公众号的主管理员账号完成授权操作，否则将导致授权失败。
    
    ![image](https://help-static-aliyun-doc.aliyuncs.com/assets/img/zh-CN/5810021671/p1019034.png) ![2024-11-07\_16-24-15](https://help-static-aliyun-doc.aliyuncs.com/assets/img/zh-CN/8121790371/p869594.png) ![2024-11-07\_16-50-48](https://help-static-aliyun-doc.aliyuncs.com/assets/img/zh-CN/8121790371/p869647.png) ![2024-11-07\_16-24-15](https://help-static-aliyun-doc.aliyuncs.com/assets/img/zh-CN/8121790371/p869594.png) ![2024-11-07\_16-50-48](https://help-static-aliyun-doc.aliyuncs.com/assets/img/zh-CN/8121790371/p869647.png)
4.  在连接流的**账户授权**配置向导页，点击**前往授权**。在创建凭证对话框中，填入之前获取的 API-KEY，并设置一个自定义凭证名称。![2024-08-13\_09-33-07](https://help-static-aliyun-doc.aliyuncs.com/assets/img/zh-CN/2838553271/p834117.png)
    
5.  在**执行动作**配置向导页，填写已获取的阿里云百炼**应用ID**（[1.2 获取调用 API 所需的应用ID和API Key](add-an-ai-assistant-to-your-wechat-in-10-minutes.md#48d862bea9yrn)），完成后点击**下一步**。![2024-08-13\_09-36-39](https://help-static-aliyun-doc.aliyuncs.com/assets/img/zh-CN/2838553271/p834118.png)
    
6.  在**基本信息**配置向导页，填写**连接流名称**和**连接流描述**（建议保持默认），完成后点击**下一步**。
    
7.  界面提示流程配置成功，点击**发布**。![2024-11-07\_16-53-08](https://help-static-aliyun-doc.aliyuncs.com/assets/img/zh-CN/8121790371/p869651.png)
    

<a id="3-验证公众号上的-ai-智能客服"></a>

<a id="fce03efe12i3v"></a>

## 3\. 验证公众号上的 AI 智能客服

现在，您可以访问公众号并发送消息，即可收到 AI 智能客服的回复。

![image](https://help-static-aliyun-doc.aliyuncs.com/assets/img/zh-CN/9763691271/p825767.png)

<a id="4-为-ai-客服增加私有知识"></a>

<a id="bdc1ba5739qp6"></a>

## 4\. 为 AI 客服增加私有知识

通过前面的步骤，您已经拥有了一个可以和客户对话的 AI 智能客服。但是，如果想让 AI 智能客服像公司员工一样，更加精准且专业地回答与商品相关的问题，我们还需要为大模型应用配置知识库。

假设您是一家售卖智能手机的公司。您的网站上会有很多与智能手机相关的信息，如支持双卡双待、屏幕、电池容量、内存等信息。不同机型的详细配置清单参考：[阿里云百炼系列手机产品介绍.docx](https://help-static-aliyun-doc.aliyuncs.com/file-manage-files/zh-CN/20240701/geijms/%E7%99%BE%E7%82%BC%E7%B3%BB%E5%88%97%E6%89%8B%E6%9C%BA%E4%BA%A7%E5%93%81%E4%BB%8B%E7%BB%8D.docx)。

<a id="4-1-配置知识库"></a>

<a id="f3ccbb6a53e4b"></a>

### 4.1 配置知识库

接下来，我们可以尝试让大模型在面对客户问题时参考这份文档，以产出一个更准确的回答和建议。

1.  **创建数据集：**进入阿里云百炼控制台的[**数据集**](https://bailian.console.aliyun.com/cn-beijing/rag/connector/list)页面，单击**创建**。在**创建数据集**页面，**数据集类型**选择**文件**，填写**数据集名称**和**描述**，其余设置保持默认，然后单击**创建**。
    
2.  **上传文件：**在数据集详情页面的**文件**页签下单击**导入数据**，根据引导上传我们虚构的阿里云百炼系列手机产品介绍：
    
    > 根据您上传的文档大小，阿里云百炼需要一定时间解析，通常占用1~6分钟，请您耐心等待。
    
3.  **创建知识库：**前往[**知识管理**](https://bailian.console.aliyun.com/cn-beijing/rag/knowledge/list)页面，单击**创建**并选择**标准版**。首次使用时，请按页面提示开通知识库服务后再创建。
    
    在[**创建知识库**](https://bailian.console.aliyun.com/cn-beijing/rag/knowledge/create?pipelineCommercialType=standard)页面填写**知识库名称**及**知识库描述**，**知识库类型**选择**文档搜索**，**使用场景**选择**基础文档问答**。在**选择数据**区域选择刚才创建的数据集，**数据来源**选择**选择文件**并勾选刚才上传的文档，其他参数保持默认，然后单击**创建知识库**。后续大模型回答时可以检索参考知识库中的文档。
    
    > 选择向量存储类型时，如果您希望集中存储、灵活管理多个应用的向量数据，可选择**ADB-PG**。
    
    > 也可以在**创建知识库**页面直接上传文件，上传的文件会自动存储在数据集，无需提前创建数据集。
    
4.  **引用知识：**完成知识库的创建后，在[**智能体**](https://bailian.console.aliyun.com/flow-agent/app-center)页面找到之前创建的应用，单击**配置**。在左侧**知识库**区域的**检索策略**中单击**立即配置**，在**配置检索服务**抽屉中找到以知识库名称开头的检索服务，单击**关联**；列表中没有时，单击**创建知识检索服务**新建。关联后将**调用方式**设为**必定调用**，在**体验**页签测试验证符合预期后，单击右上角的**发布**。
    

<a id="4-2-检验效果"></a>

<a id="221e51e470e4u"></a>

### 4.2 检验效果

有了参考知识，AI 智能客服就能准确回答关于您公司的商品的问题了。

![image](https://help-static-aliyun-doc.aliyuncs.com/assets/img/zh-CN/9763691271/p825768.png)

<a id="总结"></a>

<a id="2ef9cb54c8ml8"></a>

## 总结

通过前面的学习，您已经能搭建一个大模型 RAG 应用，并且将其以 AI 智能客服的形式添加到微信公众号中来应对客户咨询，整个过程仅需 0 元（免费试用额度内） 10 分钟。

<a id="应用于生产环境"></a>

<a id="dfa9e9c517sbk"></a>

### 应用于生产环境

在正式的将 AI 智能客服引入到您的生产环境之前，建议您了解如下信息：

<a id="应用评测"></a>

<a id="012a3cbc50fpn"></a>

#### 应用评测

建议在正式上线 AI 智能客服前，组织业务人员一起参与[人工评测](../agent-governance/agenteval/agenteval-evaluation/agenteval-evaluation-task.md)，确保大模型应用的回答效果符合预期。

<a id="持续改进"></a>

<a id="f978b19e7dwyg"></a>

### 持续改进

<a id="大模型课程"></a>

<a id="6b40f0f011n3v"></a>

#### 大模型课程

系统体验的改进优化永远没有终点，您可以考虑学习并通过[阿里云大模型 ACA 认证](https://edu.aliyun.com/certification/aca13)，该认证配套的免费课程能帮助您进一步了解大模型的能力和应用场景，以及如何优化大模型的应用效果。

<a id="常见问题"></a>

<a id="0d7118cc1ewkh"></a>

## 常见问题

<a id="公众号开启服务器配置后-自定义菜单无法使用怎么办"></a>

<a id="804294a3dd7mh"></a>

### 公众号开启服务器配置后，自定义菜单无法使用怎么办？

当您在公众号后台开启服务器配置后，因为微信公众号的限制，您之前配置的自定义菜单会因为冲突而关闭。如果您未完成微信认证，则无法同时开启服务器配置和自定义菜单。如果您是服务号或订阅号完成了微信认证，这时您可以参考如下步骤通过接口配置自定义菜单：

1.  获取access\_token。您可以参考[获取 access\_token 文档](https://developers.weixin.qq.com/doc/offiaccount/Basic_Information/Get_access_token.html)。通过访问下面的微信接口，获取access\_token。您可以访问[微信公众号后台](https://mp.weixin.qq.com/)，在左侧菜单选择**设置与开发基本配置**。获取 AppID 和 AppSecret，并替换下面的`您的AppID`与`您的AppSecret`。

<a id="code-block-2"></a>

```bash
curl "https://api.weixin.qq.com/cgi-bin/token?grant_type=client_credential&appid=您的AppID&secret=您的AppSecret"
```

2.  调用菜单接口。你可以参考[创建菜单文档](https://developers.weixin.qq.com/doc/offiaccount/Custom_Menus/Creating_Custom-Defined_Menu.html)，通过执行下面的代码，替换代码中`ACCESS_TOKEN`，并设定你需要的菜单数据，创建自定义的菜单。

<a id="code-block-3"></a>

```bash
curl "https://api.weixin.qq.com/cgi-bin/menu/create?access_token=ACCESS_TOKEN" \
--header "Content-Type: application/json" \
--data '{
     "button":[
     {
          "type":"click",
          "name":"首页",
          "key":"home"
      },
      {
           "name":"菜单",
           "sub_button":[
           {
               "type":"view",
               "name":"文档",
               "url":"https://help.aliyun.com/zh/model-studio/getting-started/what-is-model-studio"
            }]
       }]
 }'
```

<a id="配置完成后-与公众号对话没有反应-如何排查问题"></a>

<a id="a787092dd7znm"></a>

### 配置完成后，与公众号对话没有反应，如何排查问题？

如果您是在 AppFlow 控制台点击**运行一次**进行测试时没有返回内容，是因为**运行一次**功能未包含内容输入，所以会报错。如果您是在微信与微信公众号对话时，没有返回内容，可以按照以下步骤进行排查：

1.  访问[AppFlow控制台](https://appflow.console.aliyun.com/vendor/cn-hangzhou/flow/manage)，在表格操作列点击**运行日志**，跳转到执行日志页面查看日志。![2024-08-29\_16-54-56](https://help-static-aliyun-doc.aliyuncs.com/assets/img/zh-CN/7242394271/p842656.png)
    
2.  在执行日志页面，点击**详情**查看错误日志详情。查看运行失败的步骤，通过失败信息分析原因。
    
    ![2024-08-29\_16-56-46](https://help-static-aliyun-doc.aliyuncs.com/assets/img/zh-CN/7242394271/p842659.png) ![image](https://help-static-aliyun-doc.aliyuncs.com/assets/img/zh-CN/7242394271/p842661.png)

常见的原因有：

-   百炼应用 Id 配置错误，应用 Id 未正确配置百炼应用 Id 或配置时存在前后空格。应用 Id 可在[阿里云百炼控制台智能体](https://bailian.console.aliyun.com/flow-agent/app-center)页面查看并和配置比对。
-   微信公众号未完成认证，但采用了已完成认证的工作流。需要重新配置工作流，选择没有认证的公众号对应的工作流。
-   微信公众号凭证配置错误，可在[AppFlow控制台连接凭证](https://appflow.console.aliyun.com/vendor/cn-hangzhou/connector/user/auth/manage)页面，查看微信公众号配置，与[微信公众号后台](https://mp.weixin.qq.com/)进行比对。
-   微信公众号未配置白名单 IP。可在[AppFlow控制台连接凭证](https://appflow.console.aliyun.com/vendor/cn-hangzhou/connector/user/auth/manage)页面，查看微信公众号配置，获取白名单 IP。
-   微信公众号未完成认证，阿里云百炼应用回答超过 5 秒，导致触发微信限制，未能成功回复。建议完成微信认证，使用已经完成认证的工作流。如果无法完成认证，可以在阿里云百炼应用 prompt 中添加“请总是给出简短的回答，不要讲太多。”或将阿里云百炼应用的模型切换为响应速度更快的 Qwen3.8-Flash。

<a id="记录-ai-助理对话日志"></a>

<a id="4ba2025501ufl"></a>

### 记录 AI 助理对话日志

在 AppFlow 连接流中添加日志节点，可将用户消息和 AI 助理的回复写入同一条日志，便于在日志服务（SLS）中查询和分析。

1.  在 SLS 中使用已有的 Project 和 Logstore，或[创建 Project 和 Logstore](https://help.aliyun.com/zh/sls/getting-started#section-2l7-ol2-zro)。在 Logstore 详情页开启全文索引，以便按消息内容查询日志。使用默认索引配置即可，无需另行配置日志采集。
2.  在 [AppFlow 控制台](https://appflow.console.aliyun.com/vendor/cn-hangzhou/flow/manage)的**连接流**页面，找到已发布的微信公众号连接流，单击**详情**。在只读的详情页单击**编辑**。
3.  在百炼应用节点后单击 **+**，将**行业类型**设为**阿里云**，将**公共连接器**设为 **SLS日志云服务**。选择**写入日志**，单击**保存，进入下一步**。
4.  选择有权写入日志的凭证。如果没有可用凭证，单击**添加新凭证**，按提示创建角色并授权，然后选择新凭证。单击**保存，进入下一步**。
5.  选择步骤 1 中的 Project 所在地域、Project 和 Logstore。为每个日志字段在左侧输入字段名（Key），在右侧插入变量作为字段值（Value）。例如：
    -   `user_message`：插入微信公众号触发节点收到的用户消息正文。
    -   `assistant_reply`：插入百炼应用节点返回的回复正文。
6.  保存并发布连接流，向微信公众号发送一条测试消息。收到回复后，在 SLS 的目标 Logstore 中搜索测试消息，确认同一条日志中的两个字段分别记录了消息和回复。

<a id="微信报错-当前填写的url存在严重安全风险-无法设置-如何解决"></a>

<a id="9fc2e7cc13c1o"></a>

### 微信报错“当前填写的URL存在严重安全风险，无法设置”如何解决

当您在微信公众号后台配置服务器配置时，报错提示“当前填写的URL存在严重安全风险，无法设置”时，您可以采用最新的服务商授权方式重新[创建微信公众号连接流](add-an-ai-assistant-to-your-wechat-in-10-minutes.md#3bea46ab0defc)。如果您不想要使用服务商方式，也可以参考下面的方式绑定自有域名。

如果您的域名已在阿里云备案，您可以[提交工单](https://smartservice.console.aliyun.com/service/create-ticket)，联系我们客服人员，提供连接流 ID、自定义域名，帮您配置并使用您企业的自有域名。然后您需要为自定义域名配置CNAME解析到连接流的**WebhookUrl**。

如果您的域名没有在阿里云备案，您可以在服务器配置中配置URL为您自有的域名，并在您自有域名对外提供服务的Nginx上配置转发规则，将请求转发到连接流的**WebhookUrl**。
