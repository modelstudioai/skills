---
source_url: https://help.aliyun.com/zh/model-studio/savings-plan-and-resource-package
---

# 节省计划与资源包

为有效管理和优化在阿里云百炼平台上使用大模型的成本，阿里云百炼提供了节省计划、资源包等多种计费优惠方案。

<a id="选型指南"></a>

<a id="bf47c28f36xg1"></a>

## 选型指南

百炼平台默认采用**按量后付费**模式，不支持直接提前赠送 Token 额度。如需降低模型调用成本，推荐选择 [AI 通用型节省计划](savings-plan-and-resource-package.md#ghoteqo7uv9wa)**（推荐）**：通过承诺每月消费金额来换取阶梯式折扣，最高可享 5.3 折优惠。该方案可抵扣[阿里直供](savings-plan-and-resource-package.md#c14b3d84925t1)的绝大部分模型，灵活性最高，**是绝大多数场景下的首选**。

其他优惠方案适用于特定场景：用量较小或需求高度集中于特定模型时，可按需选用[其他模型节省计划](savings-plan-and-resource-package.md#0d5644e5e3su8)或[资源包](savings-plan-and-resource-package.md#636b1d18d5lhl)，详见文末对应章节；希望在 AI 编程和智能体工具中以订阅方式使用模型时，可选择 [Token Plan](../../token-plan-user-guide/token-plan-guide/token-plan-overview.md)（个人版面向个人开发者，团队版面向团队）。节省计划和资源包购买后如何开始使用，参见[使用方式](savings-plan-and-resource-package.md#h2-usage)。

| 维度 | AI 通用型节省计划 | 资源包 | Token Plan |
| --- | --- | --- | --- |
| 计费模式 | 承诺月消费换阶梯折扣 | 一次性购买固定 Token 量 | 一次性购买 credits 额度 |
| 模型覆盖 | 覆盖绝大部分模型（阿里直供） | 仅适用单个特定模型 | 仅支持部分模型 |
| 适用场景 | 长期稳定使用 | 用量小或集中特定模型 | AI 编程与智能体工具使用（个人版/团队版） |
| 接入方式 | 百炼通用 API Key 与 Base URL，费用自动抵扣 | 百炼通用 API Key 与 Base URL，费用自动抵扣 | 专属套餐 API Key 与 Base URL，需配置到 AI 工具后使用 |

<a id="使用方式"></a>

<a id="h2-usage"></a>

## 使用方式

节省计划和资源包购买后自动生效，使用**百炼通用 API Key** 与 Base URL 接入，模型调用产生的费用在结算时按[抵扣顺序](savings-plan-and-resource-package.md#h3-deduction-order)自动抵扣，且**仅抵扣生效后产生的费用**，购买前已产生的费用无法追溯抵扣。可通过百炼控制台体验中心、API 代码调用或接入第三方工具（如 [OpenClaw](../../token-plan-user-guide/use-chat-client-or-development-tool/openclaw.md)等，填写按量计费接入凭证）调用模型。

API Key 与 Base URL 的获取和配置方法，参见[获取与配置 API Key](../../model-api-reference/preparations/get-api-key.md)和[Base URL 总览](../../model-api-reference/preparations/base-url.md)。

<a id="ai-通用型节省计划"></a>

<a id="ghoteqo7uv9wa"></a>

## AI 通用型节省计划

<a id="核心优势"></a>

<a id="erct0jbgfrze6"></a>

### 核心优势

AI 通用型节省计划是针对大模型按量付费使用场景设计的折扣方案。只需承诺在一定期限内（3 个月、6 个月、12 个月或 24 个月）的月消费金额，即可在保留按量付费灵活性的基础上，享受阶梯式折扣，优化模型调用成本。其核心优势如下：

-   **覆盖全面**：可抵扣[阿里直供](savings-plan-and-resource-package.md#c14b3d84925t1)的绝大部分模型，一次购买即可跨模型使用。
-   **成本优化显著**：承诺消费金额越高、周期越长，折扣力度越大，最高可享 5.3 折优惠。
-   **管理流程便捷**：购买后可立即或按指定时间生效，无需手动激活或绑定，自动抵扣，支持自动续费。

<a id="购买指引"></a>

<a id="nqdi1bsux4qx0"></a>

### 购买指引

<table><tbody><tr><td><strong>购买方式</strong></td><td><p><a href="https://common-buy.aliyun.com/?commodityCode=sfm_GenAI_spn_cn">点击购买 AI 通用型节省计划</a></p></td></tr><tr><td><strong>适用地域</strong></td><td><p>华北2（北京）、美国（弗吉尼亚）、新加坡、德国（法兰克福）、日本（东京）、中国香港</p></td></tr><tr><td><strong>支持的抵扣范围</strong></td><td><ul><li><p>A 类：千问、千问-开源、文本向量、多模态向量、排序模型、行业模型、模型原生工具调用（<a href="../model-experience/text-generation-model/tool-calls/qwen-function-calling.md">Function Calling</a>、<a href="../model-experience/text-generation-model/tool-calls/web-extractor.md">网页抓取</a>等）</p></li><li><p>B 类：图像生成、语音合成、语音识别与翻译、视频生成与编辑</p></li><li><p>C 类：DeepSeek、Kimi、GLM、MiniMax、HappyHorse 系列、HappyWan 系列</p><blockquote><p>C 类模型可抵扣，但无折扣，按原价 1:1 消耗节省计划额度。C 类中仅<strong>阿里直供</strong>版本支持抵扣，<strong>三方直供</strong>版本不支持抵扣。模型是否有阿里云直供版本，请以控制台模型广场实际展示为准。详情参见<a href="savings-plan-and-resource-package.md#c14b3d84925t1">三方直供模型支持抵扣 AI 通用型节省计划吗？</a></p></blockquote></li></ul></td></tr><tr><td><strong>每月承诺消费金额范围</strong></td><td><p>用于抵扣模型服务按量计费的每月承诺消费额。可自定义金额，1000 元起，以 10 元为单位调整，不设上限。</p></td></tr><tr><td><strong>购买时长</strong></td><td><p>可选择以下四个档位的购买时长：3 个月、6 个月、1 年、2 年。</p></td></tr><tr><td><strong>分期付费类型</strong></td><td><ul><li>全预付：一次性支付整个<strong>承诺周期</strong>内的全部承诺消费金额，可享最大折扣。</li><li>零预付：购买时无需支付，之后按月支付承诺消费金额。<strong>零预付需联系商务经理申请开通后使用。</strong></li></ul></td></tr><tr><td><strong>折扣</strong></td><td><p>请参考<a href="savings-plan-and-resource-package.md#fcce9aa0f450o">折扣信息</a>。</p></td></tr><tr><td><strong>开通时间选择</strong></td><td><p>可按需选择“下单后立即生效”或“指定时间（按小时）生效”。</p></td></tr></tbody></table>

<a id="折扣信息"></a>

<a id="fcce9aa0f450o"></a>

### 折扣信息

不同模型、不同档位、承诺周期和付款方式享受不同的折扣。

例如：选择了为期 12 个月、每月承诺消费 10,000 元的节省计划，采用全预付的方式支付，此时调用千问文本生成模型（A 类）时，享受 8 折优惠，即一次原价 1 元的模型调用，实际从节省计划额度中抵扣 0.8 元。

以下表格中的金额范围含起始值、不含结束值。例如 1,000 - 5,000 表示金额大于等于 1,000 且小于 5,000。C 类模型无折扣，按原价 1:1 抵扣；无折扣不等于不支持抵扣。

<table><thead><tr><th rowspan="2"><strong>付款方式</strong></th><th rowspan="2"><strong>月承诺金额（元）</strong></th><th colspan="4"><strong>A 类</strong></th><th colspan="4"><strong>B 类</strong></th></tr><tr><th>3个月</th><th>6个月</th><th>12个月</th><th>24个月</th><th>3个月</th><th>6个月</th><th>12个月</th><th>24个月</th></tr></thead><tbody><tr><td rowspan="8"><strong>全预付</strong></td><td>1,000 - 5,000</td><td>8.8折</td><td>8.6折</td><td>8.4折</td><td>8.2折</td><td>8.3折</td><td>8折</td><td>7.7折</td><td>7.4折</td></tr><tr><td>5,000 - 10,000</td><td>8.6折</td><td>8.4折</td><td>8.2折</td><td>8折</td><td>8折</td><td>7.7折</td><td>7.4折</td><td>7.1折</td></tr><tr><td>10,000 - 30,000</td><td>8.4折</td><td>8.2折</td><td>8折</td><td>7.8折</td><td>7.7折</td><td>7.4折</td><td>7.1折</td><td>6.8折</td></tr><tr><td>30,000 - 50,000</td><td>8.2折</td><td>8折</td><td>7.8折</td><td>7.6折</td><td>7.4折</td><td>7.1折</td><td>6.8折</td><td>6.5折</td></tr><tr><td>50,000 - 100,000</td><td>8折</td><td>7.8折</td><td>7.6折</td><td>7.4折</td><td>7.1折</td><td>6.8折</td><td>6.5折</td><td>6.2折</td></tr><tr><td>100,000 - 300,000</td><td>7.8折</td><td>7.6折</td><td>7.4折</td><td>7.2折</td><td>6.8折</td><td>6.5折</td><td>6.2折</td><td>5.9折</td></tr><tr><td>300,000 - 1,000,000</td><td>7.6折</td><td>7.4折</td><td>7.2折</td><td>7折</td><td>6.5折</td><td>6.2折</td><td>5.9折</td><td>5.6折</td></tr><tr><td>1,000,000+</td><td>7.4折</td><td>7.2折</td><td>7折</td><td>6.8折</td><td>6.2折</td><td>5.9折</td><td>5.6折</td><td>5.3折</td></tr><tr><td rowspan="8"><strong>零预付</strong>（需联系商务经理开通）</td><td>1,000 - 5,000</td><td>9折</td><td>8.8折</td><td>8.6折</td><td>8.4折</td><td>8.5折</td><td>8.2折</td><td>7.9折</td><td>7.6折</td></tr><tr><td>5,000 - 10,000</td><td>8.8折</td><td>8.6折</td><td>8.4折</td><td>8.2折</td><td>8.2折</td><td>7.9折</td><td>7.6折</td><td>7.3折</td></tr><tr><td>10,000 - 30,000</td><td>8.6折</td><td>8.4折</td><td>8.2折</td><td>8折</td><td>7.9折</td><td>7.6折</td><td>7.3折</td><td>7折</td></tr><tr><td>30,000 - 50,000</td><td>8.4折</td><td>8.2折</td><td>8折</td><td>7.8折</td><td>7.6折</td><td>7.3折</td><td>7折</td><td>6.7折</td></tr><tr><td>50,000 - 100,000</td><td>8.2折</td><td>8折</td><td>7.8折</td><td>7.6折</td><td>7.3折</td><td>7折</td><td>6.7折</td><td>6.4折</td></tr><tr><td>100,000 - 300,000</td><td>8折</td><td>7.8折</td><td>7.6折</td><td>7.4折</td><td>7折</td><td>6.7折</td><td>6.4折</td><td>6.1折</td></tr><tr><td>300,000 - 1,000,000</td><td>7.8折</td><td>7.6折</td><td>7.4折</td><td>7.2折</td><td>6.7折</td><td>6.4折</td><td>6.1折</td><td>5.8折</td></tr><tr><td>1,000,000+</td><td>7.6折</td><td>7.4折</td><td>7.2折</td><td>7折</td><td>6.4折</td><td>6.1折</td><td>5.8折</td><td>5.5折</td></tr></tbody></table>

<a id="使用说明"></a>

<a id="5rzwfh7emp50y"></a>

### 使用说明

**生效时间**：可按需选择“下单后立即生效”或“指定时间（按小时）生效”。

**承诺周期说明**：节省计划以**动态月**为周期分配额度——从购买日/生效日起算，每满一个月为一个周期，**非自然月月初重置**；订购日次日 0 点重置为当月满额。月承诺周期结束时，剩余额度自动过期，不可累积到下一周期。

-   如果一次性订阅了 3 个月的节省计划（月承诺额度 1,000 元），**并非在 3 个月内获得 3,000 元总额度，而是每月独立获得 1,000 元额度**，当月未使用完的部分自动清零，不可累积到下个订阅月。
-   若选择**包季**套餐（如 27 元抵 60 元），总额度 60 元分 3 个月按月发放（每月 20 元），不一次性到账；**包月**套餐则一次性发放当月全额额度，仅限购买日起动态月内使用。
-   节省计划额度的扣减基于**实际出账时间**，而非任务提交时间。系统出账通常存在 2~10 分钟延迟，控制台数据刷新也存在延迟：若任务提交时账户显示仍有额度，但实际出账时节省计划已过期或额度已耗尽，仍会产生按量计费费用。建议设置较高的消费预警阈值以监控费用，避免因出账延迟导致意外欠费。

**抵扣范围**：

-   **支持抵扣**：模型调用（输入和输出 Tokens）、模型原生工具调用（如 Function Call、网页抓取等）、上下文缓存、批量推理等产生的费用。
    
    节省计划的抵扣与地域无关，全地域通用。
    
-   **不支持抵扣**：模型调优、模型部署的费用；**联网搜索插件**（独立计费，以实际账单为准）、**MCP 广场**、**通义深度搜索**、**案例检索**等插件或工具产生的费用；**Qoder** CN 产品当前仅支持通过 **Credits** 调用，不支持使用 AI 通用型节省计划抵扣。第三方工具可通过 API 接入百炼，但相关联网搜索费用不在节省计划抵扣范围内；通过**百炼 API** 调用模型产生的费用仍属于支持抵扣范围。
    

**知识库（RAG）费用与节省计划说明**：知识库使用过程中产生的向量模型（Embedding）和排序模型（Rerank）调用费用，属于 A 类模型调用范畴，可被 AI 通用型节省计划抵扣；如需专项抵扣，也可单独购买[向量及排序模型节省计划](savings-plan-and-resource-package.md#0d5644e5e3su8)。知识库的规格费用（运行时长，标准版 0.03 元/知识库/小时、旗舰版 0.2 元/RCU/小时）不属于模型调用费用，不在节省计划抵扣范围内，需通过资源包或按量付费结算。

**抵扣顺序、退订、账单查询**：请参见[抵扣、退订与账单](savings-plan-and-resource-package.md#h2-common-rules)。

<a id="生命周期管理"></a>

<a id="25de4d665bsio"></a>

### 生命周期管理

访问[节省计划总览页面](https://usercenter2.aliyun.com/resource/spn/overview)管理节省计划。

您也可通过**阿里云 App**查看节省计划的剩余额度、使用率等基本信息，功能与网页端控制台基本一致。但退订、配置变更等详细操作，建议使用网页端控制台完成。

<a id="节省计划续订"></a>

<a id="8c4a187dafo2c"></a>

#### 节省计划续订

登录[费用与成本](https://usercenter2.aliyun.com/home)控制台，左侧菜单选择**费用 > 我的订阅**，查看并管理节省计划的订阅状态、生效时间、自动续费状态等。

**到期处理**：节省计划（含入门型 AI 通用节省计划）到期后会自动失效/作废，无需手动释放、退订或查找关联实例，也不会因到期本身产生额外费用。若后续不再使用大模型服务，建议删除对应的 **API Key**，避免因服务未停用而产生按量付费账单。

**入门型 AI 通用节省计划续费规则**：入门型 AI 通用节省计划为新客专享活动，到期后不支持续费；再次购买该计划时，无法再享受首购优惠价格。

<a id="查询折扣"></a>

<a id="bd36864b9a9bf"></a>

#### 查询折扣

在 AI 通用型节省计划中，不同模型、不同档位、承诺周期和付款方式享受不同的折扣。可以访问[节省计划总览页面的“价格折扣详情表”页签](https://usercenter2.aliyun.com/resource/spn/overview)，按以下条件筛选查询：

-   **适用商品**：参考下表选择对应的商品名称。
-   **计费项**：参考下表选择对应的计费项。
-   **节省计划类型**：选择**AI 通用型节省计划/百炼AI通用型节省计划**。
-   **订购时长**和**支付方式**：选择对应的选项，查看按量折扣。

<table><thead><tr><th><strong>适用商品</strong></th><th><strong>计费项</strong></th></tr></thead><tbody><tr><td>百炼大模型推理</td><td><ul><li><strong>文本</strong>：全局文本生成Token用量</li><li><strong>图片</strong>：全局图片生成张数用量、全局多规格图片生成张数用量、全局图片检测张数用量</li><li><strong>视频</strong>：全局视频生成时长用量</li><li><strong>语音</strong>：全局语音合成字数用量、全局语音识别时长用量、全局Cosyvoice语音合成字数用量、全局声音复刻及声音设计模型个数用量</li><li><strong>向量</strong>：全局多模态向量模型用量、全局文本向量模型用量</li><li><strong>批量调用</strong>：全局Batch模型用量、全局BatchChat模型用量、全局BatchChat Token用量、全局BatchChat视频生成时长用量</li><li><strong>工具调用</strong>：全局计次用量</li></ul><p>上述各计费项同时存在对应的非全局版本（如“文本用量”）。</p><blockquote><p>查询华北2（北京）地域的调用费用折扣时，选择非全局计费项；查询其他地域时，选择对应的全局计费项。</p></blockquote></td></tr><tr><td>百炼大模型-垂类模型</td><td>文本生成Token用量</td></tr><tr><td>阿里云百炼大模型-向量排序模型</td><td>多模态向量模型用量</td></tr><tr><td>百炼大模型-千问语音模型</td><td>语音合成字数用量、语音识别时长用量</td></tr><tr><td>百炼大模型-百聆语音模型</td><td>语音合成字数用量、语音识别时长用量</td></tr></tbody></table>

<a id="入门型-ai-通用节省计划"></a>

<a id="faq_entry_vs_general_h3"></a>

### 入门型 AI 通用节省计划

入门型 AI 通用节省计划是 AI 通用型节省计划的新客专享版本，两者的主要区别如下：

| 对比项 | AI 通用型节省计划 | 入门型 AI 通用节省计划 |
| --- | --- | --- |
| 购买入口 | 通过[AI通用型节省计划购买页](https://common-buy.aliyun.com/?commodityCode=sfm_GenAI_spn_cn)购买 | 通过[AI优惠活动页](https://www.aliyun.com/benefit/scene/ai-discount)的“全模型通享”模块购买 |
| 活动限制 | 无首购限制 | 活动价格仅限**首购** |
| 适用模型 | 详见[购买指引](savings-plan-and-resource-package.md#nqdi1bsux4qx0)中的抵扣范围 | 与 AI 通用型节省计划一致，但不支持 `kimi-k3`、`kimi-k3.1-pro`。其他阿里直供 C 类模型可抵扣，三方直供版本不支持。 |
| 折扣方式 | 不同档位对应不同按量付费折扣，档位越高折扣越大 | 按量计费，无按量付费折扣；仅首次购买时有优惠，档位以购买页为准（例如：10 元抵 20 元、27 元抵 60 元、135 元抵 300 元） |

入门型 AI 通用节省计划还需注意以下使用规则：

-   **额度清零**：每月额度按动态月独立发放，当月未使用完的部分自动清零，不累积到下一周期。**包季**套餐（如 27 元抵 60 元）总额度分 3 个月按月发放（每月 20 元），不一次性到账。
-   **退订政策**：未参与新客专享活动的订单支持自助退订，可在[资源退订](https://billing-cost.console.aliyun.com/refund/)控制台操作，能否退款及退款金额以页面实际显示为准。参与新客专享活动（首购优惠）购买的订单不支持退款。请在购买前确认档位和需求。
-   **抵扣范围**：仅支持抵扣阿里直供模型产生的调用费用，**不支持**第三方直供模型（C 类中的三方直供模型），也不支持 `kimi-k3`、`kimi-k3.1-pro`。
-   **模型限制**：入门型不支持 `kimi-k3`、`kimi-k3.1-pro` 的调用费用抵扣。
-   **其他 C 类模型**：除上述 2 个模型外，其他阿里直供 C 类模型（DeepSeek、GLM、MiniMax、未在上述排除范围内的 Kimi 等）仍可抵扣，三方直供版本不支持。

节省计划账单请参见[节省账单使用明细](https://billing-cost.console.aliyun.com/resource/spn/detail)。

<a id="其他模型节省计划"></a>

<a id="0d5644e5e3su8"></a>

## 其他模型节省计划

<a id="accordion-其他模型节省计划-2"></a>

其他模型节省计划

与 AI 通用型节省计划相比，其他模型节省计划一次性购买固定金额，用于抵扣特定模型系列的调用费用，更适合用量较小或需求高度集中于某一特定模型的场景，且折扣通常不如 AI 通用型节省计划，可按需使用。

<a id="ce2a758168g4u"></a>

### 支持的节省计划

<a id="sec-tabs"></a>

<a id="大语言模型"></a>

<a id="大语言模型-h4"></a>

#### 大语言模型

<table><tbody><tr><td><strong>购买方式</strong></td><td><p><a href="https://common-buy.aliyun.com/?commodityCode=sfm_llminference_spn_public_cn">点击购买大语言模型推理节省计划</a></p></td></tr><tr><td><strong>档位</strong></td><td><p>阿里云百炼提供购买的档位包括：20元、100元、1,000元、5,000元、10,000元、20,000元、50,000元、100,000元、200,000元、300,000元、500,000元。</p></td></tr><tr><td><strong>折扣</strong></td><td><p>上述档位均无折扣，按<a href="model-pricing.md">模型调用价格</a>进行扣费。</p></td></tr><tr><td><strong>有效期</strong></td><td><ul><li>对于20元档，有效期1个月。</li><li>对于100元档，有效期3个月。</li><li>对于1,000元档，有效期6个月。</li><li>对于5,000元、10,000元、20,000元、50,000元、100,000元、300,000元、500,000元八档，有效期1年。</li></ul></td></tr><tr><td><strong>适用地域</strong></td><td>华北2（北京）</td></tr><tr><td><strong>适用模型</strong></td><td><p>适用于已上架阿里云百炼平台并以 Token 计费的文本生成模型，模型范围包括：</p><ul><li>通用大语言模型：<ul><li>商业版：千问 Max、千问 Plus、千问 Flash、千问 Turbo、QwQ、千问 Long</li><li>开源版：Qwen3.5、Qwen3、QwQ、QwQ-Preview、Qwen2.5、Qwen-Math、Qwen-Coder</li><li>第三方模型：DeepSeek、GLM、Kimi、MiniMax</li></ul></li><li>多模态模型：<ul><li>商业版：千问 Omni（不含 qwen3.8-omni-flash、qwen3.5-omni 系列）、千问 Omni-Realtime（不含 qwen3.8-omni-flash-realtime、qwen3.5-omni-realtime 系列）、QVQ、千问VL、千问OCR</li><li>开源版：Qwen-Omni、Qwen3-Omni-Captioner、Qwen-VL、QVQ</li></ul></li><li>领域模型：千问Coder、千问翻译模型、千问数据挖掘模型、千问深入研究模型</li></ul><p>不支持向量模型（embedding）和排序模型（rerank）。如需抵扣这些模型，请参考<a href="savings-plan-and-resource-package.md#ghoteqo7uv9wa">AI 通用型节省计划</a>或<a href="savings-plan-and-resource-package.md#0d5644e5e3su8">向量及排序模型节省计划</a>。</p><div><div><p><strong>说明</strong>仅支持阿里直供模型，不支持三方直供版本。模型 ID 带供应商前缀（如</p><code>kimi/</code>）的版本不在抵扣范围。</div></div></td></tr></tbody></table>

<a id="千问语音模型"></a>

<a id="千问语音模型-h4"></a>

#### 千问语音模型

<table><tbody><tr><td><strong>购买方式</strong></td><td><p><a href="https://common-buy.aliyun.com/?commodityCode=sfm_VoiceModel_spn_cn">点击购买千问语音模型节省计划</a></p></td></tr><tr><td><strong>购买说明</strong></td><td><p>阿里云百炼提供五个购买档位，分别为：</p><ul><li>20元：享 9.8 折优惠</li><li>100元：享 9.6 折优惠</li><li>500元：享 9 折优惠</li><li>1,000元：享 8.5 折优惠</li><li>5,000元：享 8 折优惠</li></ul><p>优惠示例：以 1,000元 档位为例，假设消费1元，实际将从节省计划中抵扣1*0.85=0.85元。</p><p>ASR模型按秒计费，TTS模型按字符计费，请前往<a href="https://bailian.console.aliyun.com/cn-beijing/model/market">百炼控制台</a>查看模型调用价格。</p></td></tr><tr><td><strong>有效期</strong></td><td><ul><li>对于20元、100元两档，有效期为6个月。</li><li>对于500元、1,000元、5,000元三档，有效期可选 6 个月或 12 个月。</li></ul></td></tr><tr><td><strong>适用模型</strong></td><td><p>因地域而异：</p><ul><li>华北2（北京）：<ul><li><strong>实时语音合成（CosyVoice）</strong>：cosyvoice-v3-plus、cosyvoice-v3-flash、cosyvoice-v2</li><li><strong>实时语音合成（Qwen-TTS-Realtime）</strong>：qwen3-tts-flash-realtime</li><li><strong>语音合成（Qwen-TTS）</strong>：qwen3-tts-flash</li><li><strong>实时语音识别（Paraformer）</strong>：paraformer-realtime-v2、paraformer-realtime-8k-v2</li><li><strong>实时语音识别（Fun-ASR）</strong>：fun-asr-realtime</li><li><strong>实时语音识别（Qwen-ASR-Realtime）</strong>：qwen3-asr-flash-realtime</li><li><strong>录音文件识别（Paraformer）</strong>：paraformer-v2、paraformer-8k-v2</li><li><strong>录音文件识别（Fun-ASR）</strong>：fun-asr</li><li><strong>录音文件识别（Qwen-ASR）</strong>：qwen3-asr-flash-filetrans、qwen3-asr-flash</li></ul></li><li>新加坡：<ul><li><strong>实时语音合成（Qwen-TTS-Realtime）</strong>：qwen3-tts-flash-realtime</li><li><strong>语音合成（Qwen-TTS）</strong>：qwen3-tts-flash</li><li><strong>实时语音识别（Qwen-ASR-Realtime）</strong>：qwen3-asr-flash-realtime</li><li><strong>录音文件识别（Fun-ASR）</strong>：fun-asr</li><li><strong>录音文件识别（Qwen-ASR）</strong>：qwen3-asr-flash-filetrans、qwen3-asr-flash</li></ul></li></ul></td></tr></tbody></table>

<a id="向量及排序模型"></a>

<a id="向量及排序模型-h4"></a>

#### 向量及排序模型

<table><tbody><tr><td><strong>购买方式</strong></td><td><p><a href="https://common-buy.aliyun.com/?commodityCode=sfm_embeddingrerank_spn_cn">点击购买向量及排序模型服务节省计划</a></p></td></tr><tr><td><strong>购买说明</strong></td><td><p>阿里云百炼提供五个购买档位，分别为：</p><ul><li>100元：无折扣</li><li>500元：享 9 折优惠</li><li>2,000元：享 8 折优惠</li><li>5,000元：享 7.5 折优惠</li><li>10,000元：享 7 折优惠</li></ul><p>优惠示例：以 5,000元 档位为例，假设消费 1 元，实际将从节省计划中抵扣1*0.75=0.75（元）。</p></td></tr><tr><td><strong>有效期</strong></td><td><ul><li>对于100元、500元档位，有效期3个月。</li><li>对于2,000元档位，有效期6个月。</li><li>对于5,000元、10,000元档位，有效期12个月。</li></ul></td></tr><tr><td><strong>适用地域</strong></td><td>华北2（北京）</td></tr><tr><td><strong>适用模型</strong></td><td><ul><li><strong>文本向量</strong>：text-embedding-v4、text-embedding-v3、text-embedding-v2、text-embedding-v1、text-embedding-async-v2、text-embedding-async-v1</li><li><strong>多模态向量</strong>：qwen2.5-vl-embedding、tongyi-embedding-vision-plus、tongyi-embedding-vision-flash、multimodal-embedding-v1</li><li><strong>文本排序</strong>：qwen3-rerank、gte-rerank-v2</li></ul></td></tr></tbody></table>

<a id="万相模型"></a>

<a id="万相模型-h4"></a>

#### 万相模型

<table><tbody><tr><td><strong>购买方式</strong></td><td><p><a href="https://common-buy.aliyun.com/?commodityCode=sfm_VideoAndImage_spn_cn">点击购买万相模型节省计划</a></p></td></tr><tr><td><strong>购买说明</strong></td><td><p>阿里云百炼提供五个购买档位，分别为：</p><ul><li>20元：无折扣</li><li>100元：无折扣</li><li>1,000元：享 9.8 折优惠</li><li>10,000元：享 9.5 折优惠</li><li>30,000元：享 9 折优惠</li></ul><p>优惠示例：以 1,000元 档位为例，假设生成某个视频消费 1 元，实际将从节省计划中抵扣1*0.98=0.98（元）。</p></td></tr><tr><td><strong>有效期</strong></td><td><ul><li>对于20元、100元两档，有效期3个月。</li><li>对于1,000元、10,000元、30,000元三档，有效期6个月。</li></ul></td></tr><tr><td><strong>适用模型</strong></td><td><ul><li><strong>图像生成</strong>：wan2.6-image、wan2.6-t2i、wan2.5-t2i-preview、wan2.5-i2i-preview、wan2.2-t2i-plus、wan2.2-t2i-flash、wanx2.0-t2i-turbo、wanx2.1-t2i-plus、wan2.1-t2i-plus、wanx2.1-imageedit、wanx2.1-t2i-turbo、wan2.1-t2i-turbo、wanx-sketch-to-image-lite、wanx-lite、wanx-v1、wanx-image-variation-v1、wanx-style-transfer-v1</li><li><strong>视频生成</strong>：wan2.6-t2v、wan2.6-i2v、wan2.6-r2v、wan2.5-t2v-preview、wan2.5-i2v-preview、wan2.2-t2v-plus、wan2.2-i2v-flash、wan2.2-t2v-flash、wan2.2-i2v-plus、wan2.2-kf2v-flash、wanx2.1-t2v-plus、wan2.1-t2v-plus、wanx2.1-t2v-turbo、wan2.1-t2v-turbo、wanx2.1-i2v-plus、wan2.1-i2v-plus、wanx2.1-i2v-turbo、wan2.1-i2v-turbo、wanx2.1-kf2v-plus、wan2.1-kf2v-plus、wanx2.1-vace-plus、wan2.1-vace-plus</li></ul><p>以上模型属于“百炼大模型推理”商品，本节省计划仅支持以上列出的模型，其他版本不支持。</p></td></tr></tbody></table>

<a id="3f81c433210mb"></a>

### 使用说明

**生效时间**：节省计划购买后立即生效。

**有效期说明**：有效期根据购买套餐而定。超出有效期后，节省计划中剩余的金额，将无法使用，不支持退款。

**抵扣范围**：支持抵扣模型调用费用（输入和输出 Tokens）。不支持抵扣工具调用、上下文缓存、批量推理等产生的费用。不支持抵扣模型调优、模型部署产生的费用。

**抵扣顺序、退订、查询账单**：请参见[抵扣、退订与账单](savings-plan-and-resource-package.md#h2-common-rules)。

<a id="资源包"></a>

<a id="636b1d18d5lhl"></a>

## 资源包

<a id="accordion-资源包-2"></a>

资源包

资源包为一次性购买的具体资源量（如 Tokens、生成图片数量等），用于抵扣单个特定模型（例如 qwen-plus）**超出免费额度后**产生的实时推理用量，折扣通常不如 AI 通用型节省计划，可按需使用。

<a id="78ba3771f2aai"></a>

### 大语言模型推理资源包

<table><tbody><tr><td><strong>订购地址</strong></td><td><p><a href="https://common-buy.aliyun.com/?commodityCode=sfm_llminference_dp_cn#/buy">大语言模型推理资源包 qwen-plus</a></p></td><td><p><a href="https://common-buy.aliyun.com/?commodityCode=sfm_llminference2_dp_cn#/buy">大语言模型推理资源包 qwen-max</a></p></td></tr><tr><td><strong>适用地域</strong></td><td>华北2（北京）</td><td>华北2（北京）</td></tr><tr><td><strong>适用模型</strong></td><td>qwen-plus 及 qwen-plus-latest的实时推理服务（<a href="../model-experience/text-generation-model/deep-thinking.md">非思考模式</a>）</td><td>qwen-max的实时推理服务（<a href="../model-experience/text-generation-model/deep-thinking.md">非思考模式</a>）</td></tr><tr><td><strong>包含输入和输出总Tokens</strong></td><td>1,200万/1.1亿</td><td>1,800万/3,900万/3.9亿/11.7亿/19.5亿</td></tr><tr><td><strong>价格（元）</strong></td><td>11.66/114.4</td><td>57.6/125/1250/3750/6250</td></tr><tr><td><strong>有效期</strong></td><td>自购买日起生效，有效期可选 3 个月、6 个月或 1 年。</td><td>自购买之日起有效期为 1 年。</td></tr><tr><td><strong>使用限制</strong></td><td colspan="2"><ul><li><strong>qwen-plus</strong>、<strong>qwen-plus-latest</strong><ul><li>仅支持抵扣单次请求输入在<code>0&lt;Token≤128K</code>阶梯范围内的实时推理费用（<a href="../model-experience/text-generation-model/deep-thinking.md">非思考模式</a>，包含输入和输出）。</li><li>不支持抵扣的费用包括：<ul><li>单次请求输入在<code>Token&gt;128K</code>阶梯范围产生的费用。</li><li><a href="../../model-api-reference/toolkits-and-frameworks/batch-interfaces-compatible-with-openai.md">Batch调用</a>、<a href="../model-experience/text-generation-model/context-cache.md">上下文缓存</a>、<a href="../model-training/fine-tuning/fine-tune-text-generation-model/model-training-overview.md">模型调优</a>、<a href="../model-high-speed-inference/model-deployment-index/model-deployment-introduction.md">模型部署</a>产生的费用。</li></ul></li></ul></li><li><strong>qwen-max</strong><ul><li>仅支持抵扣实时推理产生的费用（<a href="../model-experience/text-generation-model/deep-thinking.md">非思考模式</a>，包含输入和输出），不支持抵扣<a href="../../model-api-reference/toolkits-and-frameworks/batch-interfaces-compatible-with-openai.md">Batch调用</a>、<a href="../model-experience/text-generation-model/context-cache.md">上下文缓存</a>、<a href="../model-training/fine-tuning/fine-tune-text-generation-model/model-training-overview.md">模型调优</a>、<a href="../model-high-speed-inference/model-deployment-index/model-deployment-introduction.md">模型部署</a>产生的费用。</li></ul></li></ul></td></tr></tbody></table>

<a id="3ba2fdd174s1x"></a>

### 使用说明

**生效时间**：资源包购买后立即生效，无需手动“激活”或“绑定”。

**有效期说明**：有效期根据购买套餐而定。超出有效期后，资源包中剩余的Tokens，自动作废。

**使用限制**：资源包按模型名称严格匹配，**跨版本或子型号不通用**，请以资源包购买页标注的适用模型为准。例如，qwen-plus 资源包不支持抵扣 qwen-max 的调用费用；若需要同时覆盖多个模型版本的调用费用，建议选择 [AI 通用型节省计划](savings-plan-and-resource-package.md#ghoteqo7uv9wa)。

**余量监控与预警**：

-   **查看余量**：点击[资源包](https://billing-cost.console.aliyun.com/ri/summary?commodityCode=fr)查看剩余量情况，点击**使用明细**查看使用信息。具体请参见[资源包介绍与选购](https://help.aliyun.com/zh/user-center/resource-package-instance-management)。
-   **设置预警**：建议[设置资源包余量预警](https://help.aliyun.com/zh/user-center/configure-balance-alerts)。当资源包使用量低于预设阈值时，系统将通过短信、邮件及站内信自动触发通知。

**自动复购**：点击[资源包](https://billing-cost.console.aliyun.com/ri/summary?commodityCode=fr)进入**实例汇总**页签，在目标资源包**操作**列单击**设置自动复购**，配置复购规则：

-   触发条件（满足任一条即触发，仅触发一次）：**到期前 N 天**，或**剩余量 ≤ N%**。满足触发条件后，将在 1~2 分钟内自动完成复购。
-   每次按量付费出账后，系统实时检测资源包抵扣后的剩余量是否达到阈值。对可用性要求高的业务，建议将剩余量阈值调高（如剩余量 ≤ 50%）。
-   复购的新实例默认继承原实例的复购配置、抵扣规则、分账标签、抵扣标签、绑定关系。
-   复购条件触发后，系统将自动择优使用可用优惠券并支付复购订单。请确保账户内有足够的可用余额；若因余额不足等原因导致复购失败，后续用量会按量计费，且充值后不会再触发复购，需要到产品购买页手动完成复购。

**抵扣顺序、退订、查询账单**：请参见[抵扣、退订与账单](savings-plan-and-resource-package.md#h2-common-rules)。如需自助退订大语言模型推理资源包，操作步骤如下：登录**阿里云控制台**，访问[资源退订](https://billing-cost.console.aliyun.com/refund/)页面，在列表中找到对应的大语言模型推理资源包，点击**自助退订**按钮完成退订。

<a id="抵扣-退订与账单"></a>

<a id="h2-common-rules"></a>

## 抵扣、退订与账单

除非特别说明，以下规则同时适用于节省计划（含 AI 通用型节省计划、其他模型节省计划）和资源包。

<a id="抵扣顺序"></a>

<a id="h3-deduction-order"></a>

### 抵扣顺序

-   抵扣顺序：**免费额度 > 资源包 > 其他模型节省计划 > AI 通用型节省计划 > 按量付费**。
-   多个同类型的节省计划或资源包：优先抵扣先到期的。若到期时间相同，则优先抵扣先购买的。
-   同类额度全部到期或全部抵扣完后，仍有超出部分，自动转为按量付费。

> **说明**
>
> 若在模型设置中开启了**免费额度用完即停**功能（即**安心模式**，也称**仅使用免费额度**），当该模型的免费额度耗尽时，服务将自动停止，不产生后续按量计费账单，节省计划因此无法进行抵扣。如需继续使用节省计划抵扣调用费用，请在免费额度用尽后，进入模型设置手动关闭**免费额度用完即停**功能，服务即可恢复并切换至节省计划正常抵扣。

<a id="支付方式"></a>

<a id="h3-payment"></a>

### 支付方式

节省计划和资源包仅支持**现金支付**。通过充值卡充值到账的金额虽会进入账户余额，但不可用于购买节省计划、资源包等预付费套餐。

<a id="退订与退款"></a>

<a id="h3-unsubscribe"></a>

### 退订与退款

-   节省计划：支持自助退订，可在[资源退订](https://billing-cost.console.aliyun.com/refund/)控制台操作，具体退订规则见[公告](https://www.aliyun.com/notice/118142)。**入门型 AI 通用节省计划参与活动的订单不支持退款。**
-   资源包：根据[退订规则](https://help.aliyun.com/zh/user-center/cancel-subscription/)，未发生使用的部分，可按未使用额度费用[申请退款](https://billing-cost.console.aliyun.com/refund/?commodityType=RESOURCE_PLANS&refundType=NOREASON_REFUND)；已使用的部分则无法退款。退款将原路返回至支付账户，不会退至阿里云账户余额。
-   节省计划与资源包均须在**到期前**申请退订；若已过期，将自动失效/作废，无法再申请退订。
-   若账号下存在**未到期**的节省计划或资源包，无法直接完成账号注销。建议等待节省计划/资源包**自然到期**失效后再申请账号注销；或在符合退订条件时先完成退订操作。

<a id="查询账单"></a>

<a id="h3-bill-query"></a>

### 查询账单

进入[费用与成本](https://usercenter2.aliyun.com/home)控制台，左侧菜单选择**账单详情**，**产品名称**选择**大模型服务平台百炼**；查询 AI 通用型节省计划的抵扣明细时，**商品名称**选择 **AI 通用型节省计划**。页面默认展示当月明细账单。详情请参考[如何查询节省计划账单](https://help.aliyun.com/zh/user-center/how-to-check-the-savings-plan-bill)。

<a id="余量预警与到期提醒"></a>

<a id="h4-sp-balance-alert"></a>

### 余量预警与到期提醒

节省计划不支持自定义余量预警阈值：系统默认在剩余额度降至 **20%** 时发送一次提醒，该阈值不可更改。如需自定义消费预警阈值，可前往**费用中心**的**可用额度预警**功能中设置消费金额阈值。

到期提醒方面，系统会在节省计划到期前通过短信发送 **3 次**提醒；到期后不再发送提醒。

<a id="常见问题"></a>

<a id="954bb17bbep6d"></a>

## 常见问题

<a id="为什么购买了节省计划-但没有抵扣"></a>

<a id="0e862d2b5ftjo"></a>

### 为什么购买了节省计划，但没有抵扣？

常见原因如下：

1.  **模型不匹配**：购买了其他节省计划，但调用的模型不在适用范围内。例如：购买了大语言模型节省计划，却调用了万相系列模型或向量模型（embedding）、排序模型（rerank）。又如：购买了万相模型节省计划，但调用了 wan2.7-r2v 等属于“百炼大模型-万相模型”商品的视频生成模型。可以选择购买 [AI 通用型节省计划](savings-plan-and-resource-package.md#ghoteqo7uv9wa)以实现跨模型抵扣。
2.  **使用了不支持的功能**：[模型调优](../model-training/fine-tuning/fine-tune-text-generation-model/model-training-overview.md)、[模型部署](../model-high-speed-inference/model-deployment-index/model-deployment-introduction.md)费用不在任何节省计划的抵扣范围内；上下文缓存、批量推理、工具调用等仅 AI 通用型节省计划支持抵扣，详见[使用说明](savings-plan-and-resource-package.md#5rzwfh7emp50y)。
3.  **免费额度未用完**：免费额度优先抵扣，用尽后才开始抵扣节省计划，见[抵扣顺序](savings-plan-and-resource-package.md#h3-deduction-order)。
4.  **按分钟出费**：百炼按分钟计费，账单中的计费时间区间精确到分钟（例如 17:20:00–17:25:00），且不与整点对齐。购买节省计划后，自下一分钟产生的用量起开始抵扣，因此购买时刻正在计量的那个分钟区间可能仍按按量付费出账。
5.  **额度已用完**：节省计划的承诺额度用尽后，超出部分按量付费出账。可在[节省计划总览页面](https://usercenter2.aliyun.com/resource/spn/overview)查看剩余金额，确认额度是否已耗尽。

<a id="购买了大语言模型节省计划-能抵扣向量模型-embedding-和排序模型-rerank-吗"></a>

<a id="vakrdge6k6bv0"></a>

### 购买了大语言模型节省计划，能抵扣向量模型（embedding）和排序模型（rerank）吗？

不能。大语言模型推理节省计划仅适用于文本生成模型，不支持抵扣向量模型和排序模型；如需抵扣，建议选择[AI 通用型节省计划](savings-plan-and-resource-package.md#ghoteqo7uv9wa)。

<a id="三方直供模型支持抵扣-ai-通用型节省计划吗"></a>

<a id="c14b3d84925t1"></a>

### 三方直供模型支持抵扣 AI 通用型节省计划吗？

[C 类模型](savings-plan-and-resource-package.md#nqdi1bsux4qx0)中，阿里直供的模型支持抵扣，三方直供的模型不支持抵扣。您可以在[百炼模型广场](https://bailian.console.aliyun.com/cn-beijing/model/market)中通过模型卡片右上角标识（“阿里直供”或“三方直供”标签）确认模型的供应方式。

<a id="节省计划是否有独立的-api-接口"></a>

<a id="h3-spn-api-interface"></a>

### 节省计划是否有独立的 API 接口？

节省计划没有独立的 API 接口，也不需要调用接口开启或查询。它是一种计费优惠权益，在账单结算时自动抵扣模型调用产生的费用。您只需按常规方式调用百炼的模型 API，系统会自动使用节省计划的额度进行抵扣，无需额外配置或调用特定方法。

<a id="资源包和节省计划如果同时存在-怎么扣费"></a>

<a id="59b7ecf08fiac"></a>

### 资源包和节省计划如果同时存在，怎么扣费？

按[抵扣顺序](savings-plan-and-resource-package.md#h3-deduction-order)执行：**免费额度 > 资源包 > 其他模型节省计划 > AI 通用型节省计划 > 按量付费**。

<a id="节省计划和资源包是否支持退订"></a>

<a id="53f4d89988vkf"></a>

### 节省计划和资源包是否支持退订？

-   节省计划：未生效、或已生效但未发生抵扣的全预付节省计划，支持在[资源退订](https://billing-cost.console.aliyun.com/refund/)控制台自助退订；其他已发生抵扣的节省计划暂不支持。入门型 AI 通用节省计划中，参与新客专享活动购买的订单不支持退款，未参与活动的订单支持自助退订。详见[退订与退款](#h3-unsubscribe)。
-   资源包：未使用的部分可按未使用额度费用[申请退款](https://billing-cost.console.aliyun.com/refund/?commodityType=RESOURCE_PLANS&refundType=NOREASON_REFUND)；已使用的部分无法退款。
-   两者均须在**到期前**申请，过期后自动失效作废。

完整条件请参见[公告](https://www.aliyun.com/notice/118142)。

<a id="退订节省计划后-关联权益是否受影响"></a>

<a id="h3-unsubscribe-impact"></a>

### 退订节省计划后，关联权益是否受影响？

退订节省计划或优惠到期后，请注意以下规则：

-   **新客优惠**：入门型 AI 通用节省计划的活动优惠**仅限首次购买**，退订后无法再次以优惠价格参与同一活动。
-   **赠品处理**：若购买时附带赠品（如代金券、优惠券、延长服务期等），退订后赠品**自动作废清零**，不予保留或退还。
-   **余额与转移**：节省计划余额及订单**不支持跨账号转移**，也**不支持转换为账户现金余额**。

<a id="为什么购买了资源包-但没有抵扣"></a>

<a id="7ee032362ehpy"></a>

### 为什么购买了资源包，但没有抵扣？

资源包的抵扣需要满足特定条件，常见原因如下：

1.  模型不匹配：调用的模型与购买的资源包不一致。例如，购买 qwen-max 资源包却调用了 qwen-plus 模型。
2.  使用了不支持的功能：Batch 调用、上下文缓存、模型调优、模型部署产生的费用不在资源包抵扣范围内，详见[使用限制](savings-plan-and-resource-package.md#78ba3771f2aai)。
3.  Token 长度超限：对于 qwen-plus 资源包，单次请求输入超过 128K Token 的部分无法抵扣。
4.  免费额度未用完：免费额度优先抵扣，用尽后才开始抵扣资源包，见[抵扣顺序](savings-plan-and-resource-package.md#h3-deduction-order)。

<a id="如果先购买了资源包但未开通阿里云百炼服务-应该如何使用"></a>

<a id="d83b544fd1ope"></a>

### 如果先购买了资源包但未开通阿里云百炼服务，应该如何使用？

请先[开通阿里云百炼的模型服务](../../model-api-reference/preparations/get-api-key.md)；开通后按[抵扣顺序](savings-plan-and-resource-package.md#h3-deduction-order)自动抵扣（先免费额度，后资源包）。
