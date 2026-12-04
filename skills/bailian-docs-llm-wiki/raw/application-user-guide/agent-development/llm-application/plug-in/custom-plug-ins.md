---
source_url: https://help.aliyun.com/zh/model-studio/custom-plug-ins
---

# 自定义插件

当阿里云百炼的官方插件无法满足您的业务需求时，您可以通过创建自定义插件来扩展大模型的能力。本文档将引导您完成从创建、调试到使用的全过程，轻松集成所需 API。

<a id="工作流程"></a>

<a id="ea374d1871atk"></a>

## 工作流程

1.  **创建/导入插件：**定义插件的基础信息，或直接从云市场导入。
2.  **添加工具**（导入插件无需此步）**：**为插件配置具体的 API 路径、请求参数和返回数据。
3.  **调试与发布：**在线测试 API 的连通性，确保功能正常后发布。
4.  **在应用中使用：**将插件关联到智能体，通过对话测试或 API 集成来调用。

<a id="创建自定义插件"></a>

<a id="8ac660e6803i9"></a>

## 创建自定义插件

<a id="sec-tabs"></a>

<a id="创建个性化开发的插件"></a>

<a id="创建个性化开发的插件-h4"></a>

#### 创建个性化开发的插件

<a id="d0b31e0c6430t"></a>

### 步骤一：创建插件

1.  访问[**插件管理**](https://bailian.console.aliyun.com/flow-agent/plugin-manage)页面，点击**创建插件**。
    
2.  填写插件信息。
    
    <table><tbody><tr><td><p><strong>插件名称</strong>：输入具有语义的名称，支持中英文。</p><blockquote><p>示例：寝室公约查询工具test</p></blockquote></td></tr><tr><td><p><strong>插件描述</strong>：对插件功能和使用场景的简要说明。能帮助大模型判断当前任务是否需要调用当前插件，请使用自然语言进行描述。</p><blockquote><p>示例：根据输入的数字索引查询特定条目的寝室公约内容。</p></blockquote></td></tr><tr><td rowspan="2"><p><strong>插件URL</strong>：插件的访问地址。</p><blockquote><p>示例：<a href="https://domitorgreement-plugin-example-icohrkdjxy.cn-beijing.fcapp.run">https://domitorgreement-plugin-example-icohrkdjxy.cn-beijing.fcapp.run</a></p></blockquote><ul><li><p>同一个域名下，不同的路径被拆分成了不同的API（即下方创建工具中的<strong>工具路径</strong>）</p></li><li><p>同一插件下的不同工具使用相同的域名，每个工具的工具路径对应一个独立的API</p><p>例如：xx插件下包含两个API：</p><p>查询：<a href="https://xxx.com/query">https://xxx.com/query</a></p><p>删除：<a href="https://xxx.com/delete">https://xxx.com/delete</a></p><p>在这个示例中，<code>https://xxx.com</code>对应<strong>插件URL</strong>，<code>/query</code>和<code>/delete</code>对应下方创建工具中的<strong>工具路径</strong>。这表明该插件下包含两个工具。</p></li></ul></td></tr></tbody></table>
    
    如需要鉴权请打开**是否鉴权**开关，填写鉴权配置信息。
    
    <a id="accordion-鉴权参数说明"></a>
    
    鉴权参数说明
    
    <table><tbody><tr><td><p><strong>Header列表</strong>（可选）</p></td><td><p>需要鉴权时，可以通过自定义Header传递鉴权信息。</p></td></tr><tr><td><p><strong>是否鉴权</strong>（可选）</p></td><td><p>当阿里云百炼应用调用您的自定义插件时是否需要鉴权。此处是否需要鉴权主要取决于API提供方的安全策略。</p></td></tr><tr><td><p><strong>鉴权类型</strong></p></td><td><p>鉴权包括<strong>服务级鉴权</strong>和<strong>用户级鉴权</strong>两种方式。</p><ul><li><p><strong>位置</strong>：支持将鉴权信息放在Header或Query中。</p><ul><li><p><strong>Header</strong>：将鉴权信息放在HTTP请求头的Authorization字段中，这些信息在URL中不可见。</p></li><li><p><strong>Query</strong>：将鉴权信息放在URL中，例如https://example.com?api_key=123456。</p></li></ul></li><li><p><strong>参数名</strong>：如果将鉴权信息放在Query中需填写鉴权时使用的参数，如“api_key”。如果将鉴权信息放在Header中将默认此参数为“Authorization”。</p></li><li><p><strong>Type</strong>：</p><ul><li><p><strong>basic</strong>：不会在您提供的Token前加任何内容；</p></li><li><p><strong>bearer</strong>：会在Token前增加“Bearer”；</p></li><li><p><strong>appcode</strong>：会在Token前增加“APPCODE”。</p></li></ul><p>两种type都会放在鉴权参数字段中。例如：选择bearer，则调用插件时会变成（“Authorization”： “Bearer &lt;YOUR_TOKEN&gt;”）。</p></li><li><p><strong>Token</strong>（服务级鉴权）：从API提供方获取的鉴权Token，如API Key。</p></li></ul></td></tr></tbody></table>
    
3.  填写完成后单击**确认创建插件创建工具**或单击**继续添加工具**。
    

<a id="6bb35787f8cc9"></a>

### 步骤二：创建工具

1.  填写工具信息、配置输入/输出参数以及高级配置。
    
    本示例中，**工具名称**填写"寝室公约查询工具"，**工具描述**填写"根据输入的数字索引查询特定条目的寝室公约内容"，**工具路径**填写`/article`，**请求方法**选择**POST**，**提交方式**选择**application/json**。输入参数：参数名称`article_index`，参数描述为"索引"，类型为**Number**，传入方法为**Body**，必填，传参方式为**大模型识别**。输出参数：参数名称`article`，参数描述为"寝室公约内容"，类型为**String**。高级配置中，用户输入Query为"请根据输入的索引值，查询对应条目的寝室公约内容"，输入参数`article_index`的Value为`5`。
    
    <a id="accordion-工具参数说明"></a>
    
    工具参数说明
    
    <a id="accordion-工具信息"></a>
    
    工具信息
    
    <table><tbody><tr><td><p><strong>工具名称</strong></p></td><td><p>输入具有语义的名称，支持中英文。</p></td></tr><tr><td><p><strong>工具描述</strong></p></td><td><p>对工具功能和使用场景的简要说明。</p><p>帮助大模型判断当前任务是否需要调用该工具，请使用自然语言进行描述，尽量给出使用示例。</p></td></tr><tr><td><p><strong>工具路径</strong></p></td><td><p>指向<strong>插件URL</strong>的相对路径。</p><p>字段名必须以正斜杠（/）开头。</p><p>此路径将拼接到<strong>插件URL</strong>上，以构建完整的URL。</p></td></tr><tr><td><p><strong>请求方法</strong></p></td><td><p>根据实际需求选择GET或POST请求方法来调用API接口。</p></td></tr><tr><td><p><strong>提交方式</strong></p></td><td><p>请求或响应的编码类型。</p><ul><li><p><strong>application/json</strong>：主体内容是JSON格式的数据。</p></li><li><p><strong>application/x-www-form-urlencoded</strong>：将表单数据编码为键值对。</p><ul><li><p>这种编码方式用于 POST 请求，表单数据编码为键值对，并通过 URL 编码传输。多个键值对之间用 &amp; 分隔，每个键和值之间用 = 分隔。URL 编码会将特殊字符转换为 % 后跟两位十六进制数的形式。例如，空格会被编码为 %20，&amp; 会被编码为 %26，= 会被编码为 %3D</p></li><li><p>示例：<code>name=John Doe&amp;age=25</code> 被编码为 <code>name=John%20Doe&amp;age=25</code></p></li></ul></li></ul></td></tr></tbody></table>
    
    <a id="accordion-配置输入参数与输出参数"></a>
    
    配置输入参数与输出参数
    
    <table><tbody><tr><td rowspan="5"><p><strong>配置输入参数</strong></p></td><td><p>单击<strong>增加入参</strong>，配置参数信息。</p></td></tr><tr><td><p><strong>参数名称</strong>：尽可能带有含义，帮助大模型理解当前需要识别的参数信息是什么。例如<code>city</code>。</p></td></tr><tr><td><p><strong>参数描述</strong>：对该入参的功能描述，要简练且准确，帮助大模型进一步理解取参的方式。例如，<code>date</code>，描述为日期的同时，可以再进一步描述date的形式，比如<code>yyyy-MM-dd</code>。</p></td></tr><tr><td><p><strong>类型</strong>：指参数类型。</p><div><p>Object类型下的子属性不能为空。请单击该对象行末的图标新增子属性。</p></div></td></tr><tr><td><p><strong>传参方式</strong>：要设置准确。</p><ul><li><p><strong>大模型识别</strong>：表示该参数的值需要大模型从用户输入中提取。</p></li><li><p><strong>业务透传</strong>：表示该参数的值从外部主动透传，传递过程中不对数据进行处理或修改。</p><p>使用DashScope SDK或HTTP接口调用应用时，插件中的业务透传类型的输入参数信息通过 <code>biz_params</code>和<code>user_defined_params</code>传递给应用。具体请参见<a href="../../../../_short/pass-through-of-application-parameters-1967bbe8cc08ce9f.md">应用的参数传递</a>。</p></li></ul></td></tr><tr><td><p><strong>配置输出参数</strong></p></td><td><p>单击<strong>增加出参</strong>，配置参数信息，所有参数均为<strong>必填</strong>项。</p><p>大模型会根据出参的定义，结合用户的问题，对API返回的结果进行筛选、重新组合，作为最终的答案返回给用户。</p><p>出参与入参一样，需要尽可能精简和准确描述，嵌套的层级也尽可能少。</p><div><p>无论请求方式是GET还是POST，参数都支持Object类型。但Object类型下的子属性不能为空。请单击该对象行末的图标新增子属性。</p></div></td></tr></tbody></table>
    
    <a id="accordion-高级配置-可选"></a>
    
    高级配置（可选）
    
    <table><tbody><tr><td rowspan="2"><p><strong>高级配置</strong></p></td><td><p>为大模型增加调用示例，减少漏召回和误召回的情况。</p><p>通常用于入参比较复杂，模型构造容易出错的场景，通过提供一些样例，提升大模型调用插件的准确性。</p></td></tr><tr><td><p><strong>Value</strong>：表示用户输入当前的Query时，期望大模型构造出的调用入参。示例：用户输入：“查询杭州明天的天气”，期望构造入参为：<code>{&quot;city&quot;: &quot;杭州&quot;, &quot;date&quot;: &quot;2025-04-25&quot;}</code>。</p></td></tr></tbody></table>
    
2.  配置完成后单击**保存草稿**。
    
3.  在线调试工具API能否调通。
    
    <table><tbody><tr><td><p>单击<strong>测试工具</strong>，输入鉴权信息（开启鉴权时填写）及入参的值，单击<strong>开始运行</strong>。</p><blockquote><p>如果运行失败，请根据<strong>运行结果</strong>中的报错信息对配置进行调整，并重新进行测试，直至成功运行。</p></blockquote><p>入参的值可以手动输入，也可以通过代码输入。对于入参较为复杂的情况，建议采用<strong>代码模式编辑</strong>。您可以在代码编辑器中提交完整的JSON格式的入参及其相应的值。</p></td></tr></tbody></table>
    
4.  测试通过后单击**发布**。只有**已发布**的工具才能在应用中被调用。
    

<a id="从云市场导入插件"></a>

<a id="从云市场导入插件-h4"></a>

#### 从云市场导入插件

云市场提供了丰富的API，您可在云市场开通需要的API并将其导入至阿里云百炼插件列表中，以便应用进行调用。

1.  访问[**插件管理**](https://bailian.console.aliyun.com/flow-agent/plugin-manage)页面，点击**从云市场导入**。
    
2.  首次在阿里云百炼平台上导入云市场 API 作为插件，需要先进行服务关联角色授权。
    
    <a id="sec-tabs-2"></a>
    
    <a id="主账号"></a>
    
    <a id="主账号-h4"></a>
    
    #### 主账号
    
    如果您使用主账号登录百炼，请在**SLR授权**弹窗中，勾选同意上述条款，单击**确认授权**。
    
    该弹窗显示角色名称为 `AliyunServiceRoleForSFMAccessCloudAPI`，角色权限策略为 `AliyunServiceRolePolicyForSFMAccessCloudAPI`，授权百炼大模型平台访问阿里云云市场商品清单并根据插件配置进行API调用。
    
    <a id="ram用户-子账号"></a>
    
    <a id="ram用户-子账号-h4"></a>
    
    #### RAM用户（子账号）
    
    如果您使用RAM用户（子账号）登录百炼，在**SLR授权**弹窗中，勾选同意上述条款，单击**确认授权**时，会有如下提示：
    
    页面弹出**授权失败**弹窗，提示当前用户没有创建服务关联角色的权限，服务关联角色名称为 `AliyunServiceRoleForSFMAccessCloudAPI`。
    
    这是因为该RAM用户（子账号）不具备创建服务关联角色的权限。请按照下述操作先授予RAM用户（子账号）创建服务关联角色的权限。获得授权后，RAM用户（子账号）即可自行从云市场导入插件至百炼或使用主账号已经导入的插件。
    
    1.  授权RAM用户（子账号）创建服务关联角色的权限。
        
        1.  使用主账号登录[RAM控制台](https://ram.console.aliyun.com/)。
        2.  在左侧导航栏，选择**权限管理权限策略**。
        3.  单击**创建权限策略**。
        4.  在**脚本编辑**的`Effect`、`Action`、`Resource`、`Condition`中分别输入以下脚本中的对应内容。
    
    <a id="code-block"></a>
    
    ```text
    {
        "Action": [
            "ram:CreateServiceLinkedRole"
        ],
        "Resource": "*",
        "Effect": "Allow",
        "Condition": {
            "StringEquals": {
                "ram:ServiceName": "cloundapi-access.sfm.aliyuncs.com"
            }
        }
    }
    ```
    
    5.  单击**确定**。
        
    6.  设置权限策略名称，单击**确定**。
        
        此处**名称**设置为`服务关联角色`。
        
    7.  在左侧导航栏，选择**身份管理用户**。
        
    8.  找到待授权的RAM用户（子账号），单击RAM用户（子账号）**操作**列的**添加权限**。
        
    9.  在权限策略中选择刚才创建的权限策略，单击**确认新增授权**。
        
        至此，RAM用户（子账号）拥有了创建服务关联角色的权限。
        
        在**资源范围**中选择**账号级别**，在权限策略筛选下拉框中选择**自定义策略**类型，即可找到并勾选目标策略。
        
    10.  RAM用户（子账号）自行从云市场导入插件至阿里云百炼或使用主账号已经导入的插件。
         
         返回阿里云百炼控制台，单击**从云市场导入**，在**SLR授权**弹窗中，勾选同意上述条款，单击**确认授权**
         
    
3.  在**导入云市场插件**弹窗中，单击**点击查看**进入云市场开通需要的API。
    
4.  您可以查看**云市场**[**我的服务**](https://marketnext.console.aliyun.com/bizlist)页面，等待商品**状态**为**已开通**。
    
    当前页面还提供了API的AppKey、AppSecret、AppCode，如果插件需要鉴权，您可以在此处获取鉴权信息。
    
5.  开通成功后，返回阿里云百炼控制台，单击**从云市场导入**，重新打开**导入云市场插件**弹窗。选择已开通的API，再单击**确定**，进入**工具列表**页面。
    
6.  从云市场导入的插件为草稿状态，需要测试、发布后再使用。
    
    1.  单击工具所在行的**调试**，进入**工具测试**页面。
        
    2.  输入参数后，单击**开始运行**。
        
        若**运行成功**，则说明接口正常。否则，请参考界面提示信息修改配置。
        
    3.  返回**编辑工具**页面，单击**发布**，发布工具。
        
        > 从云市场导入插件时，系统将自动填充出参和入参信息，但可能会存在信息缺失的情况。在发布工具时，您需要关注无法发布的错误信息，以便根据错误提示有效地解决问题。
        
        例如，当**工具名称**超出20字符限制时，输入框右侧的字符计数将以红色显示（如`22/20`），您需要将名称缩短至限制范围内后再发布。
        
    4.  **已发布**且**启用**状态的工具才能用于后续调用。
        
        同时确保工具的**调试**状态为**成功**。
        

<a id="使用插件"></a>

<a id="dc72f6c2b41we"></a>

## 使用插件

<a id="sec-tabs-3"></a>

<a id="控制台"></a>

<a id="控制台-h4"></a>

#### 控制台

-   **方式一**：将插件发布为MCP服务，然后在智能体应用中添加该MCP服务。
    
    **步骤一：将插件发布为MCP服务**
    
    1.  在**插件列表**中，将鼠标悬浮在目标插件卡片上，单击**发布为MCP服务**。
        
        > 如果插件已转为MCP服务，按钮显示为**查看MCP服务**，单击可跳转到MCP管理页面查看服务详情。
        
    2.  发布成功后，可在**MCP管理**页面查看该MCP服务的详细信息，包括服务名称、服务描述、服务ID等。
        
    
    **步骤二：在智能体应用中添加MCP服务**
    1.  进入**智能体应用**的编排页面，在**MCP**区块中，单击**+**。
        
    2.  在**选择MCP服务**面板中，切换到**自定义MCP**页签，找到从插件转换的MCP服务，单击**添加全部**将其添加到应用中。
        
        > 您也可以单击**从插件转MCP**，将尚未转换的插件直接发布为MCP服务。
        
    3.  测试插件的使用效果是否符合预期。
        
        -   无鉴权：您可以在输入框中与大模型进行对话，测试插件使用效果。
            
        -   用户级鉴权、服务级鉴权：您需要在开启对话前，点击对应图标配置需要传入的鉴权Token。如果不离开当前页面，可以只配置一次。
            
            > 从云市场导入的插件，不需要在当前页面输入鉴权Token。
            
        -   工具入参的**传参方式**选择了**业务透传**：您需要在开启对话前，点击对应图标配置需要传入的变量值。如果不离开当前页面，可以只输入一次。
            
    4.  测试完成后，**发布**应用。
        
-   **方式二**：在[**应用管理**](https://bailian.console.aliyun.com/flow-agent/app-center)页面中，进入**智能体应用**的编排页面，在**MCP**区块中添加MCP服务，测试插件使用效果，并**发布**应用。
    

<a id="api"></a>

<a id="api-h4"></a>

#### API

**获取工具 ID**

工具ID用于标识具体的工具。通过API调用工具时，需要正确传递工具ID，以确保请求能够被正确识别。

1.  在**插件列表**中，找到工具所属的插件，单击**查看详情**。
2.  将鼠标悬浮于工具名称旁边的图标上。
3.  点击图标，复制工具ID。

-   当通过API调用应用时，如果应用中关联的插件存在业务透传参数或开启了**用户级鉴权**，则需要通过参数`biz_params`传递鉴权信息或透传参数信息。具体操作请参见[工作流与旧版智能体应用 API应用 DashScope API 参考](../../../../_short/agent-and-workflow-application-api-reference-ab48d043a951dcb2.md)。
-   通过Assistant API调用工具。请在[Assistant API文档](https://help.aliyun.com/zh/model-studio/quick-start-of-assistant-api)中搜索`tools`关键字，查看如何使用Assistant API调用工具。

<a id="管理自定义插件与工具"></a>

<a id="bb1d6f02f1sax"></a>

## 管理自定义插件与工具

<a id="accordion-删除插件"></a>

删除插件

> **重要**
>
> 删除插件会删除插件下的所有工具，并且调用了插件的应用会失效，此操作不可撤回，请谨慎操作。

在**插件列表**中，找到目标插件，单击**...删除**。

<a id="accordion-编辑插件"></a>

编辑插件

1.  在**插件列表**中，找到目标插件，单击**查看详情**。
    
2.  单击右上角的**编辑插件**，修改插件信息并保存。
    
    插件信息保存后立即生效。如果修改了插件的URL、Header、鉴权信息，可能会影响工具调用，请重新测试并发布工具。
    

<a id="accordion-编辑工具"></a>

编辑工具

工具信息修改完成后，需要重新测试并发布，才能生效。

1.  在**插件列表**中，找到工具所属插件，单击**查看详情**。
2.  单击工具所在行的**编辑**，修改工具信息并单击**保存草稿**。
3.  单击**测试工具**，在线调试工具。
4.  运行成功后单击**发布**。

<a id="accordion-删除工具"></a>

删除工具

> **重要**
>
> 删除工具后，调用了此工具的应用会失效，此操作不可撤回，请谨慎操作。

1.  在**插件列表**中，找到工具所属插件，单击**查看详情**。
2.  单击工具所在行的**删除**。

<a id="错误码"></a>

<a id="0d7f0f3a9302i"></a>

## 错误码

发布工具时的常见错误信息如下表所示：

| 错误码 | 错误信息 | 说明 |
| --- | --- | --- |
| **130040** | xx缺少参数描述信息 | 原因：xx参数的参数描述缺失。<br><br>解决方案：请您补充参数描述后重新发布工具。 |
| **130022** | 保存工具信息异常/请检查示例参数是否正确 | 可能原因一：输入参数或输出参数中的Object类型参数子属性为空。<br><br>解决方案：请点击该对象行末的图标新增子属性。<br><br>可能原因二：请求方法选择了GET，但输入参数配置时，存在参数为Object类型。<br><br>解决方案：GET请求方法下的输入参数不支持Object类型，请选择其他类型。 |
