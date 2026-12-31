---
source_url: https://help.aliyun.com/zh/model-studio/faq-about-alibaba-cloud-model-studio
---

# 常见问题

本文档汇总了在使用阿里云百炼大模型服务平台时遇到的常见问题及其解答。

<a id="计费相关"></a>

<a id="abd5253eebfte"></a>

## 计费相关

1.  **阿里云百炼平台中模型服务中各模型的收费单价是什么？**
    
    模型介绍请参见[百炼控制台](https://bailian.console.aliyun.com/cn-beijing/model/market)，模型价格请参见[模型调用计费](../test-1/model-pricing.md)。
    
2.  **模型部署的费用是如何计算的？**
    
    请查看[模型部署计费](../test-1/model-training-and-deployment-billing.md)。
    
3.  **千问大模型训练单价计费是什么？**
    
    请查看[模型训练计费](../test-1/model-training-and-deployment-billing.md)。
    
4.  **目前是否有预付费相关的服务？**
    
    部分模型支持预付费服务，详情请参见[节省计划与资源包节省计划](../test-1/savings-plan-and-resource-package.md)。
    
5.  **后付费的账单是月结算吗？**
    
    按分钟级出账，按月结算。
    
6.  **如何查询扣款项及明细？**
    
    请前往[费用与成本](https://usercenter2.aliyun.com/finance/expense-report/expense-detail)查看。
    
7.  **已经消费的金额，如何申请开票？**
    
    登录费用与成本控制台，进入[发票管理](https://usercenter2.aliyun.com/invoice/list/aliyun?pageIndex=1&pageSize=20&ownerId=1990699401005016&invoiceType=aliyun&1990699401005016%23ownerId=1990699401005016)页面，点击**开具发票**页签。按照需求进行申请开票即可。
    
8.  **开通服务时提示“您的账户可用额度小于0，请先充值后再尝试购买”，应该怎么办？**
    
    您需要保证阿里云账户余额不小于0元，才能成功开通服务。
    
9.  [**万相会员**](https://tongyi.aliyun.com/wan/pricing?whereToMemberShip=upgrade)**是否支持百炼API调用？**
    
    不支持。万相会员与阿里云百炼的计费体系相互独立，万相会员权益不适用于百炼的API调用。
    

<a id="api-sdk相关"></a>

<a id="89798b6897msj"></a>

## API/SDK相关

1.  **Completion API 调用报错提示“参数缺失”，错误码“100004”，是什么问题？**
    
    缺少必须参数，如果必须参数没有缺失，则检查参数格式书写是否正确。
    
    **正确示例如下**：
    

<a id="code-block"></a>

```http
curl --location 'https://bailian.aliyuncs.com/v2/app/completions' \
--header 'Content-Type: application/json' \
--header 'Authorization: Bearer 85763*************cf050f' \
--data '{
"RequestId":"B8265C3E-9248-56C0-8665-A37A12F06F6B",
"AppId":"3cc760a7ef5d47d09255dd28b06b94d8",
"Prompt":"今天深圳天气如何？",
"User":"1",
"Bot":"1"
}'
```

2.  **如何查看错误码信息？**
    
    阿里云百炼模型服务的API调用将返回状态码以标识调用结果。详情及解决方案请参见[错误码](../../model-api-reference/preparations/error-code.md)。
    
3.  **如何安装SDK?**
    
    DashScope SDK 支持 Java 和 Python。详情请参见[安装SDK](../../model-api-reference/preparations/install-sdk.md)。
    
    多模态交互模型的 SDK 详情请参见 [Realtime API](../../model-api-reference/realtime-api-directory/realtime-api-overview.md)。
    
4.  **Assistant API 调用 function call ，用户需要依次调用两个本地函数，现在支持吗？**
    
    **a.**目前不支持分别调用两个函数。
    
    **b.**手动创建两个Assistant API，分别分配两个Assistant API的使用返回。
    
5.  **Assistant API 有memory相关的能力吗?**
    
    当前暂不支持memory配置功能。
    
6.  **doc\_reference\_type 参数设置后不生效？**
    
    doc\_reference\_type 参数只在旧版本应用中生效，新版本应用中直接在应用操作页面开启展示答案来源按钮即可。请检查应用配置中**展示回答来源**开关是否已开启。若该开关处于关闭状态，`doc_reference_type` 参数设置将不会生效。
    

<a id="产品相关"></a>

<a id="640d31f0eeull"></a>

## 产品相关

1.  **如何开通阿里云百炼服务？**
    
    无需单独手动开通。使用**阿里云主账号**或拥有 `AliyunBailianFullAccess` 权限的**RAM 账号**登录[阿里云百炼控制台](https://bailian.console.aliyun.com/)，满足实名认证等使用条件后，系统会自动开通百炼服务，无需单击开通按钮或手动确认。
    
    > 使用RAM账号（RAM用户或RAM角色）开通时，需先由阿里云主账号在[RAM控制台](https://ram.console.aliyun.com/)为其授予`AliyunBailianFullAccess`系统策略（其他管控层权限不可以），否则开通服务时会提示无权限。授权方式请参见[阿里云百炼RAM权限](https://help.aliyun.com/zh/model-studio/bailian-ram-permission)。
    
    > 如果开通服务时提示“您尚未进行实名认证”，请先进行[实名认证](https://help.aliyun.com/zh/account/verify-your-identity-individual-account)。
    
2.  **开通阿里云百炼服务后如何关闭？**
    
    目前，阿里云百炼服务开通后暂不支持关闭。如果您通过API来调用模型/应用，您只需要在控制台的[API-Key（北京）](https://bailian.console.aliyun.com/settings/api-key)或[API-Key（新加坡）](https://bailian.console.aliyun.com/ap-southeast-1/model/settings/api-key)页面中删除已创建的 API-Key 即可避免后续的调用。
    
3.  **如何体验大模型服务？**
    
    可前往[体验中心（北京）](https://bailian.console.aliyun.com/model/experience/text)或[体验中心（新加坡）](https://bailian.console.aliyun.com/model/experience/text)页面进行体验。
    
4.  **阿里云百炼和千问的区别是什么？**
    
    阿里云百炼是一个大模型服务平台，提供包括千问系列在内的多种大模型。
    
5.  **我的产品接入了千问大模型，需要上架到微信小程序等其他应用商店，需要提供合作协议用于上架产品，应该怎么申请？**
    
    a.备案号获取流程请查看[应用合规备案](../../_short/compliance-and-launch-filing-guide-for-ai-apps-p-d8d98ba3cff2bf6f.md)；
    
    b.如需申请千问系列模型的合作协议，请通过[大模型百炼合作协议备案自助申请助手](https://smartservice.console.aliyun.com/service/self-service-center/search?id=28023&mode=toolPage&trackFrom=topic-llm2&showDrawer=true)提交申请，提交后可在[审核列表](https://smartservice.console.aliyun.com/service/audit-list?spm=5176.2020520104.0.0.52a63a98OYNqWq)查看审核进度。
    
6.  **如何实现业务数据隔离，使不同用户的数据之间不关联？**
    
    可以通过主账号给不同子账号授予不同的业务空间权限，不同业务空间的数据互不影响，存在隔离。详细内容请前往[业务空间权限管理](../security-and-compliance/permission-management-overview.md#dac6676deelh2)查看。
    
7.  **阿里云百炼是否保存模型调用时产生的数据？**
    
    阿里云严格保护数据隐私，绝不会将您的数据用于模型训练。同时，您在构建应用或训练大模型过程中传输的数据都会经过AES-256（Advanced Encryption Standard，高级加密标准）加密，确保数据安全。
    
    根据相关法律法规要求，阿里云百炼将存储模型与应用调用时产生的数据。详情请参见[《阿里云百炼服务协议》](https://terms.alicdn.com/legal-agreement/terms/common_platform_service/20230728213935489/20230728213935489.html?spm=a2ty02.30260209.aillm.1.d8bb74a10sknig)中关于数据处理、隐私和安全的条款。
    
8.  **在百炼控制台**体验中心**，历史对话记录会保留多久？保存数量有限制吗？**
    
    百炼控制台最多展示 **1000 条历史对话记录**，不设时间限制。如果您手动删除了部分记录，系统会自动展示更早的历史记录。**未登录状态**下的体验对话以及**推理报错**时的对话记录不会被保存。
    
9.  **大模型服务平台百炼生成的文本是否支持添加隐式标识？**
    
    不支持。
    
10.  **百炼是否有手机端应用？**
     
     百炼目前没有提供官方的独立手机应用，主要通过Web控制台访问。
     

<a id="模型中心"></a>

<a id="bc181783f87v2"></a>

## 模型中心

1.  **完形填空词的数据能作为训练题吗？**
    
    可以的，可以通过上传训练集时，指定好问题内容及答案，引导大模型学习。可以点击[自定义模型最佳实践](../use-cases/model-training-best-practices.md)参考。
    
2.  **目前阿里云百炼只能训练文字吗？图片可以训练吗？**
    
    目前已支持图片训练，qwen3-vl-plus模型支持训练微调。
    
3.  **使用高阶模型微调，低阶模型做能力下沉，是想做蒸馏吗？**
    
    该技术通过微调高阶模型获取强大知识，然后将其转移至低阶模型，实现模型压缩与性能优化，使得低阶模型在保持小巧、高效的同时，获得接近或超越高阶模型的性能。
    
4.  **所谓大模型参数是怎么存储的？**
    
    您可以从魔搭社区下载开源模型，其结构通常在JSON文件中定义。通常需要使用开源的Python库来解析这些文件，其中包含了向量信息，这有助于理解其存储过程。
    
5.  **语料数据集的多样性怎么定义？**
    
    语料数据集的多样性是指其在语言特征、内容主题、文本类型、写作风格、语言变体、作者背景、时间跨度等多个维度上体现出的丰富程度和差异性，旨在真实反映语言的实际使用情况，提升NLP模型的泛化能力和对多元应用场景的适应性。
    
6.  **个人使用大模型训练时，qwen3.5-flash和qwen-max应该怎么选？**
    
    qwen3.5-flash注重速度与资源效率，适合对响应速度和部署便捷性有较高要求的场景；qwen-max则聚焦顶级性能与全面知识，适用于对模型精度和处理复杂任务能力有严格要求的环境。其中qwen3.5-flash的费用要比qwen-max低。根据您的具体需求和条件权衡，选择最适合自己的模型版本。也可以查看模型介绍：[千问介绍](https://help.aliyun.com/zh/model-studio/tongyi-qianwen)了解具体差异。
    
7.  **模型训练中的自定义模型怎么上传？**
    
    模型调优中的自定义模型是指您已训练完成的模型，想要二次训练时，所选择的自定义模型。若是您自己在本地训练的模型不支持上传。
    
8.  **训练完的开源模型是否支持导出？**
    
    目前不支持。
    
9.  **千问系列模型支持多少种语言？**
    
    14种，**分别是中文、英文、阿拉伯语、西班牙语、法语、葡萄牙语、德语、意大利语、俄语、日语、韩语、越南语、泰语、印度尼西亚语。**
    
10.  **当前模型可以对接结构化数据吗？比如MySQL和hive等。**
     
     当前不支持。但已经在开发中，优先对接RDS服务。
     
11.  **千问升级后， 企业大模型需要重新训练么？**
     
     不一定。是否以及何时进行企业大模型的重新训练，取决于客户自己。如果训练出来的模型，效果在客户场景中表现良好，就没必要再训练一遍。基模型的升级，在客户的应用场景会带来什么样的变化，是无法预知的，需要客户用我们的效果评估工具进行评估（如果客户判断需要）。
     
12.  **发现阿里云百炼上的base model模型，有时候模型自己会重复说话，并且在base model上进行微调后，这种现象发现会更严重一些，是什么原因？**
     
     这种是大模型的幻觉问题，当你输入的问题大模型没有知识回答的时候就可能出现。如果在base model上训练后更严重，就是没有训练好，训练效果与训练数据质量、多样性、数据等都有关系。
     
13.  **我们正在训练一个垂直领域的模型，如果SFT阶段只用领域数据，不混入千问原始的SFT数据，是否垂直领域的数据越多越容易过拟合，并导致回答重复啰嗦？有什么最佳实践建议吗？**
     
     仅使用垂直领域数据进行SFT，确实可能会导致模型遗忘原有的通用知识**。**
     
     为了准备高质量的领域SFT数据，请注意：
     
     -   **任务定义清晰**：避免同一个输入（prompt）对应模棱两可的答案。
     -   **数据质量高**：答案应准确、简洁，直接回答问题，避免冗余和无关的“废话”。
     -   **数据多样性**：同一语义可以用多种不同的prompt来表达，以避免模型只学会响应单一的模式。高质量的训练数据通常需要多次迭代优化。
14.  **在训练的时候发现，数据量少的情况下，比如100条左右，循环次数越大效果越好。但在数据量多的情况下比如1000条以上，循环次数越多越容易过拟合。请问这个超参配置和数据配比，有什么最佳实践？**
     
     为获得理想的模型效果，训练数据在保证高质量的同时应尽可能丰富，尤其是在处理复杂任务时。循环次数等超参数并无固定规律，需根据具体任务通过实验来确定。例如，在处理包含数千条数据的复杂任务时，训练通常需要20轮左右。另外，评估大模型不应仅通过损失（loss）判断是否过拟合。与传统模型不同，即便loss显示过拟合，大模型的实际效果仍可能提升，因此最终效果需以人工评估为准。
     
15.  **请问Qwen3、Qwen-Max等模型的文字生成速度对所有用户都是固定的吗，有没有调速的途径？**
     
     生成速度不是固定的，它会受到当前服务的整体负载和您的请求并发情况等因素的影响。
     
16.  **模型限流触发后，一般需要等多长时间再次尝试呢？**
     
     等待时间取决于您的具体限流值（RPS/RPM）。例如，如果您的限流是120 RPM（每分钟查询数），即每秒2次请求。如果您在0.2秒内连续提交了2次请求，第3次请求就会被限流，您需要等待大约0.8秒后才能再次成功提交。
     
17.  **qwen-plus-latest 这个模型具体对应哪个系列？是 Qwen3.7 还是 Qwen3.5？**
     
     qwen-plus-latest 是 qwen-plus 的最新版本，属于 Qwen3 系列，而非 Qwen3.5 或 Qwen3.7 系列。另外 Qwen3.5、Qwen3.7 等是独立的模型系列，与 Qwen3 系列并列，并非 Qwen3 的子版本。
     

<a id="模型幻觉问题"></a>

<a id="b2d4f6a8c0e3m"></a>

## 模型幻觉问题

1.  **什么是模型幻觉？**
    
    模型幻觉指大语言模型（LLM）在生成内容时，无中生有、虚构事实、扭曲信息或产生逻辑矛盾的现象。其输出看似合理、流畅，但与输入、真实世界知识或上下文逻辑严重不符。需要注意的是，幻觉不同于事实性错误（如训练数据过时导致的错误）、主观观点表达或创造性虚构（如明确要求写小说时），其核心在于"无依据的自信断言"。
    
2.  **如何降低模型幻觉？**
    
    您可以通过以下方式降低模型幻觉的发生：
    
    1.  **选择更强的模型**：通常选择更大型、更高级的模型可以降低幻觉发生。例如在千问系列中，Max级别模型的效果优于Plus级别，Plus级别优于Turbo级别。
    2.  **提示词工程**：修改prompt是操作简单且有效的降低模型幻觉的方式。例如在RAG场景中添加"请仅基于提供的文档回答，如果信息不足请说'我不知道'"；添加"请引用具体数据或报告支持你的结论"；通过prompt引导将任务分为多步；在prompt中设定严谨的角色等。
    3.  **RAG（检索增强生成）**：利用RAG的能力，让模型的回复有所参考，并严格限制模型回答在检索到的知识范围内，可以显著降低幻觉。构建RAG系统时，需要确保检索系统高质量、清晰标注信息来源、优雅拒绝检索不到的情况。
    4.  **插件/MCP**：利用插件或MCP的能力降低模型幻觉。例如利用大模型去总结结构化数据库中的数据时，可以通过插件/MCP调用数据库客户端完成数据计算，再将计算结果返回给模型做总结，避免模型直接处理数值计算时产生幻觉。
    5.  **模型参数调优**：降低`temperature`、`top_k`、`top_p`等随机性参数，使输出更保守，避免离奇生成，但可能牺牲创造力。降低`max_tokens`在某些场景下可以防止模型回复关键信息后继续捏造内容。
    6.  **后处理验证**：模型推理完成之后，通过后续步骤验证回复内容的正确性。通常是通过AI的能力再去校验一次回答过程是否有幻觉。该方法会增加成本并降低模型请求处理速度。

<a id="cli-相关"></a>

<a id="h-cli-faq"></a>

## CLI 相关

1.  **为什么 CLI 调用模型没有扣减 Token Plan？**
    
    当前生效的凭据是普通 API Key（`default` Profile）。Token Plan 需使用订阅的 API Key 登录 `token-plan` Profile；可用 `bl auth status --output json` 查看当前生效的凭据来源。
    
2.  **如何让 CLI 调用模型时使用 Token Plan？**
    
    使用订阅 API Key 登录 Token Plan Profile：`bl auth login --config token-plan --api-key <sk-sp-Key>`；已有该 Profile 时，用 `bl config use --name token-plan` 切换为当前生效配置。
    
3.  **只配置 Token Plan API Key 能否使用全部 CLI 功能？**
    
    不能。模型调用类命令可用；控制台类命令（如 `app list`、`usage free`、`workspace`）需要先完成控制台登录（`bl auth login --console`），Token Plan 席位管理等命令还需要阿里云 OpenAPI AK/SK 凭据。
    
4.  **如何查看和切换当前生效的 API Key？**
    
    执行 `bl auth status --output json` 查看当前凭据（脱敏输出）；执行 `bl config list` 查看全部 Profile，`bl config use --name <profile>` 切换当前 Profile。
    

CLI 安装、Skills 与报错排查的更多问答见 [安装与鉴权](../../cli/getting-started/installation.md) 页的“常见问题”。

<a id="如何联系我们"></a>

<a id="cf3e495823o4g"></a>

## 如何联系我们

1.  **如有业务合作方面的场景，应该怎么联系？**
    
    请联系阿里云官方服务热线：**4008013260**或通过[**官网-售前咨询**](https://smartservice.console.aliyun.com/service/pre-sales-chat?spm=a2c4g.2712193.0.0.7aa75d29xPzhZs)进一步沟通。
    
2.  **产品使用方面的问题如何反馈？**
    
    **请您登录阿里云官网，通过**[**官网-售后服务**](https://smartservice.console.aliyun.com/service/robot-chat?spm=a2cwt.28446455.0.0.5bc14e0btuByqM)**进行反馈。**
