---
source_url: https://help.aliyun.com/zh/model-studio/bill-query-and-cost-management
---

# 账单查询与成本管理

本文介绍如何查询账单明细、进行成本分摊（分账）、处理账户欠费以及停止计费。

<a id="查询账单"></a>

<a id="c59ddc52b96f9"></a>

## 查询账单

仅在实际发生调用**结束**后生成账单：**大模型推理**分钟级出账（通常 2 到 10 分钟），**批量推理、模型训练、知识库**等小时级出账，业务高峰期请以系统最终出账时间为准。出账不等于实际扣款，按量付费采用“预占+月结”模式，详见下文常见问题“按量付费是实时扣款吗？”。

<a id="费用成本"></a>

<a id="a309aa68b2rxe"></a>

### 费用成本

打开[**费用成本**](https://bailian.console.aliyun.com/cn-beijing/costing-balance/overview)页面。

页面展示模型调用、模型训练和模型部署产生的费用。

1.  选择统计周期和起止时间。支持按分钟、按小时、按天、按月查看：按分钟最多查询 1 天，按小时最多查询 7 天，按天最多查询 31 天，按月最多查询 12 个月。
2.  选择分组维度：按模型、产品分类、API Key、业务空间、地域或服务区域分组。API Key 以 ID 形式展示，不展示 Key 明文。
3.  查看费用卡片：
    -   **总消费金额**：所选时间范围内的总费用，可点击**去开票**。
    -   **订阅购买费用**：Token Plan、预置吞吐、模型单元、节省计划等订阅费用。
    -   **账单费用**：按量产生的模型调用、训练和部署费用。
4.  查看**账单趋势**：仅展示后付费账单金额，不含订阅购买费用；当月账单有一定延迟。
5.  如需设置预算或告警，请前往[预算管理](budget-management.md)。

> **说明**
>
> -   费用数据存在延迟，最新数据请以[阿里云费用与成本](https://billing-cost.console.aliyun.com/home)为准。
> -   仅支持查询 2026 年 4 月 1 日及之后的费用数据。

如需查看更早的费用或核算历史总花费，可在阿里云费用与成本的账单详情中逐月导出后手动汇总：

1.  进入**费用与成本** > **账单详情**。
2.  将**产品名称**筛选为**大模型服务平台百炼**。
3.  逐月切换账期，将每个月的账单导出为 CSV 文件。具体导出操作参见[账单详情](bill-query-and-cost-management.md#29f8b9b9a4lmc)。
4.  将各月导出数据汇总求和，得到历史总花费。

账单详情页的**统计周期**均为单月维度，不支持跨月汇总查询，需逐月导出后手动求和。导出对话框中可选择**近 18 个月的内容**批量导出。

<a id="账单明细"></a>

<a id="bill-detail-console"></a>

### 账单明细

打开[**账单明细**](https://bailian.console.aliyun.com/cn-beijing/costing-balance/overview/detail)。

账单明细按**模型调用**、**模型训练**、**预置吞吐单元**、**独占吞吐单元**分类展示，仅包含后付费账单费用，不含预付费订单费用。账单明细仅支持查询 2026 年 4 月 1 日及之后的数据。

-   **筛选**：按 API Key、模型、推理类型和时间范围筛选。推理类型包括实时推理、离线批量推理和在线批量推理。
-   **表格字段**：时间、模型、推理类型、规格、业务空间、计费用量、应付金额。规格表示输入/输出、缓存命中情况、视频分辨率等计费规格。
-   **查看计算过程**：点击某行的**详情**，打开**费用详情-模型名称**抽屉，查看**应付金额 = 目录用量总价 - 优惠合计**，以及原始用量、免费额度抵扣后用量、目录用量总价和应付金额的计算过程。优惠合计包括节省计划抵扣、优惠活动和优惠券抵扣。如果全部用量都被免费额度抵扣，免费额度抵扣后用量为 0，应付金额也为 0。
-   **下载**：点击右上角下载图标导出当前筛选条件下的账单；点击**下载记录**查看最近 7 天的导出记录。
-   **时长类计费项**：在模型训练、预置吞吐单元、独占吞吐单元页签中，按用量 × 时长计费的计费项建议选择**按分钟**查询。按月、按天或按小时查询时，暂时无法查看时长信息。

> **说明**
>
> 账单明细中的部分字段值可能不全。如需完整字段，可前往[阿里云费用与成本](https://billing-cost.console.aliyun.com/home)的账单详情查看，并按下方[账单详情](#29f8b9b9a4lmc)的实例ID规则核对。

<a id="账单详情"></a>

<a id="29f8b9b9a4lmc"></a>

### 账单详情

在[阿里云费用与成本](https://usercenter2.aliyun.com/finance/expense-report/expense-detail)的**账单详情**页面，可查看完整账单字段。大模型推理、部署与训练账单可按 **ApiKeyID、业务空间ID、模型名称、输入/输出类型、调用渠道、实例标签**拆分查看。

<a id="1-下载账单"></a>

<a id="586ded838c7xj"></a>

#### 1\. 下载账单

1.  在[账单详情](https://usercenter2.aliyun.com/finance/expense-report/expense-detail)页面，选择账单月份，
2.  选择**产品名称**为**大模型服务平台百炼**，单击**搜索**。
3.  单击页面顶部的**导出明细**，将账单下载到本地。
4.  打开文件，找到**资产/资源实例ID（出账粒度）**列（控制台账单详情页显示为**实例ID（出账粒度）**），根据下文规则进行核对。

<a id="2-解读关键字段-模型推理账单"></a>

<a id="cedcb54e55m2y"></a>

#### 2\. 解读关键字段（模型推理账单）

> **说明**
>
> 以下字段格式说明适用于**模型推理**账单。**模型训练与调优**账单的实例ID字段格式不同（使用英文感叹号 `!` 分隔），请参见下方[训练与调优账单字段](bill-query-and-cost-management.md#wi82451543-train-billing-h)。Token Plan、知识库、联网搜索、ManagedAgent 会话运行时费等其他计费项的实例ID格式也不同，不适用本节规则。

**“资产/资源实例ID（出账粒度）”字段**以英文分号 `;` 分隔，从左到右依次为`ApiKeyID;业务空间ID;模型名称;输入/输出类型;调用渠道;免费额度用完即停标识`。各段含义如下：

1.  `ApiKeyID`：本次调用使用的 API Key ID。该段为空表示本次调用未使用 API Key，通常来自控制台或 ManagedAgent 等托管服务；不为空表示通过代码调用，可据此定位具体的 API Key。
    
2.  `业务空间ID`：本次调用所属的业务空间（如 `llm-xxx`）。百炼按地域划分资源与业务空间，业务空间是进行权限管理（模型、用户）和阿里云账单分账的最小管理单元。
    
3.  `模型名称`：本次调用使用的模型，例如 `qwen-max`。
    
4.  `输入/输出类型`：本条账单对应的计费用量类型，例如输入 Token（`input_token`）、输出 Token（`output_token`）。
    
5.  `调用渠道`：发起本次调用的入口，常见取值如下：
    
    -   `（空）`：通过 API 调用模型。
    -   `bmp`：通过控制台模型体验调用模型。
    -   `assistant-api`：通过 Assistant API 调用模型。
    -   `responses`：通过 Responses API 调用模型。
    -   `evalModel`：通过模型评测调用模型。
    -   `batch`：通过批量推理调用模型。
    -   `bailian-claude-code-proxy`：通过 Anthropic 兼容接口调用模型。
    -   `app`：通过应用调用模型。
    -   `agent1`：通过智能体应用（Agent 1.0）调用模型。
    -   `agent2`：通过新版智能体应用（Agent 2.0）调用模型。
    -   `managed agent`：通过 ManagedAgent 托管智能体调用模型。
    -   `RAG`：通过知识库检索或问答调用模型。
6.  `免费额度用完即停标识`：`0` 表示未开启，`1` 表示已开启。
    

> **说明**
>
> 部分账单会省略末尾为空的字段，因此实际段数可能少于 6 段。第 5 段为 `0` 或 `1` 时，表示免费额度用完即停标识，此时调用渠道为空；第 5 段为渠道代码时，表示调用渠道，免费额度用完即停标识为空。批量推理、模型评测等任务的出账时间可能晚于调用时间，请以实际出账结果为准。例如：
>
> -   `2469635;llm-xxx;qwen3.8-max;input_token;0`：调用渠道为空，免费额度用完即停标识为 `0`。
> -   `;llm-xxx;agent_model_performance;input_token;managed agent`：通过 ManagedAgent 调用，免费额度用完即停标识为空。

常见形态：

-   格式 A：标准调用（包含 `ApiKeyID`）
    
    -   示例：`12xxx;llm-xxx;qwen-max;output_token;app;0`
-   格式 B：控制台调用（不含 `ApiKeyID`）
    
    -   示例：`;llm-xxx;qwen-max;output_token;bmp;0`
    -   第一段为空，表示该费用由控制台调用产生。

**“实例标签”字段**：如果您使用了标签分账，该列显示格式如下：

-   示例：`key:test1 value:test1; key:test2 value:test2`
-   `key` 代表标签键，`value` 代表标签值。
-   多个标签之间用英文分号 ; 隔开。

<a id="3-训练与调优账单字段"></a>

<a id="wi82451543-train-billing-h"></a>

#### 3\. 训练与调优账单字段

**模型训练**与**模型调优**账单的**“资产/资源实例ID（出账粒度）”字段**以英文感叹号 `!` 分隔，常见格式为`业务空间ID!地域!训练任务标识`，与模型推理账单的分号 `;` 分隔格式不同。

**示例：**`ws-xxxxxxxxx!cn-beijing!qwen3-14b-ft-2026051510-1c3b`

> **说明**
>
> 账单的**商品名称**字段可直接区分计费类型：训练与调优费用对应**商品名称**为`百炼大模型训练`。若无法确定对应的训练任务，可结合**账单月份**与**模型调优**页面的任务提交时间进行匹配。

<a id="4-数据溯源与术语说明"></a>

<a id="6d181ca1ddtno"></a>

#### 4\. 数据溯源与术语说明

-   查询 API Key：复制账单中的 `ApiKeyID`，前往[API Key](https://bailian.console.aliyun.com/model/settings/api-key)页面查找对应的 Key 名称。
-   查询业务空间：复制账单中的 `业务空间ID`，前往[业务空间管理](https://bailian.console.aliyun.com/settings/workspace)页面，在列表的**业务空间ID**列确认具体空间。当前所处的业务空间显示在控制台顶部右上角的**默认业务空间**切换器中，悬停可查看其地域、业务空间ID与创建时间等详情。

<a id="分账管理"></a>

<a id="138a71c685rkt"></a>

## 分账管理

给**业务空间**绑定**标签**，可按部门或项目归集费用。

1.  **获取业务空间信息**：在[**业务空间管理**](https://bailian.console.aliyun.com/settings/workspace)确定标签绑定的**业务空间ID**（示例：llm-xxx），并在[账单详情](https://usercenter2.aliyun.com/finance/expense-report/expense-detail)确定业务空间的**地域**信息。
    
2.  **绑定标签**：
    
    1.  在[**标签管理**](https://resourcemanager.console.aliyun.com/tags#/)页面选择**资源绑定标签。**
    2.  资源选择方式选择“**输入多个资源ID**”，在产品选项卡搜索并选择“**大模型服务平台百炼:业务空间**”并选择业务空间对应地域，资源ID输入框中填写**业务空间ID**，完成后点击绑定标签按钮执行操作。
    3.  在绑定标签页面中，创建标签键值或使用已创建的预置标签与业务空间绑定。当完成键值输入或选择好预置标签后，点击**确定**完成业务空间标签的绑定。
    4.  启用标签。进入[费用标签](https://billing-cost.console.aliyun.com/finance/tags)，在“**标签key**”中输入已绑定的标签键，单击**搜索**，找到标签，并在操作列单击**启用**。
3.  **验证**：配置完成后，分账账单 T+1 天后生效。可在[账单详情](https://usercenter2.aliyun.com/finance/expense-report/expense-detail)页面通过**实例标签**列验证业务空间的绑定标签。
    

<a id="欠费处理"></a>

<a id="668155806ddg7"></a>

## 欠费处理

**账户可用额度 < 0** 视为欠费。在[费用与成本首页](https://billing-cost.console.aliyun.com/home)悬停**账户可用额度**区域可查看，公式为：可用额度 =（现金余额 + 信控额度）-（当月未结清 + 历史未结清）。

-   **欠费影响**：以下说明仅适用于**百炼账单**。欠费限制按**[商品 Code](#query-overdue-commodity-code)** 隔离。某个商品 Code 产生欠费时，该商品 Code 对应的服务不可用，结清欠费后恢复；其他商品 Code 对应的服务仍可正常使用并继续计费。例如，账单中**百炼容量预留**产生欠费时，该商品下的预置吞吐部署服务不可用，但不影响百炼模型调用。
    
    -   仍有**免费额度、节省计划或资源包额度**：均按商品 Code 隔离，仅对未产生欠费的商品 Code 抵扣，已欠费的商品 Code 无法使用。
    -   已购 **Coding Plan** 或 **Token Plan**：套餐额度独立于账户余额，欠费期间可继续使用，但会导致自动续费失败，到期后无法续用。
-   **代金券查看路径**：在[百炼控制台](https://bailian.console.aliyun.com/)右下角单击**费用**图标，进入[费用与成本](https://billing-cost.console.aliyun.com/home)控制台。在左侧导航栏选择**账户** > **卡券**，即可查看**优惠券**、**储值卡**和**提货券**。
    
    **代金券与余额说明**：代金券（含学生权益优惠券）不计入账户可用额度中的现金余额，后付费场景下系统会冻结当月消费金额，账户实际余额须大于当月冻结金额方可正常调用模型，详情参见[代金券说明文档](https://help.aliyun.com/zh/user-center/voucher-management)。
    
-   **结清欠费**：在[费用与成本](https://usercenter2.aliyun.com/home)页面单击**充值汇款**，输入金额并完成支付。
    
-   **预防欠费**：在[高额消费预警](https://usercenter2.aliyun.com/home/alarm-threshold)页面设置消费阈值，达阈值即提醒。
    

<a id="异步任务欠费计费说明"></a>

<a id="async-task-overdue-billing"></a>

## 异步任务欠费计费说明

生图、生视频等模型采用异步任务处理机制，任务提交、生成完成与费用结算可能发生在不同时间。

**1\. 任务执行期间发生欠费**

用户提交任务时，若账户处于正常状态，任务可正常提交并执行。若任务执行过程中账户发生欠费，已提交的任务仍可能继续执行。

对于成功完成的任务，即使任务完成时账户已处于欠费状态，系统仍会按照实际使用情况正常计费，相关费用将计入账户账单，并可能导致欠费金额进一步增加。

**2\. 充值后再次出现欠费**

由于异步任务的执行和费用结算存在一定时间差，部分任务可能在账户欠费期间完成，但相关费用尚未完成结算。

因此，用户充值补缴欠费后，仍可能收到此前已提交任务产生的账单，导致账户再次进入欠费状态。

**3\. 使用建议**

建议用户及时关注账户余额及账单变化，尤其是在批量提交生图、生视频等异步任务时，预留充足的账户余额，以避免因任务费用延迟结算导致账户再次欠费。

**说明：** 异步任务的费用以实际计费规则及最终账单为准，账户欠费不代表此前已提交任务产生的费用会被免除。

<a id="停止计费-关闭服务"></a>

<a id="8f0adf86b1vny"></a>

## 停止计费（关闭服务）

不再使用百炼时，按以下方式关停对应服务即可停止计费。

> **重要**
>
> 如需在按量付费场景中主动控制费用上限，可前往[预算管理](budget-management.md)设置月度预算并开启“达到预算后立即停止”。

-   **停止模型推理**：停止代码中的 API 调用、关闭控制台体验中心的调用，即不再产生费用。为防止意外调用，可在[**API Key**](https://bailian.console.aliyun.com/model/settings/api-key)页面删除已创建的 Key。
    
-   **停止模型训练**：没有正在进行的训练任务时即不产生费用。
    
-   **停止 Coding Plan 计费**：Coding Plan 为包月订阅产品，到期自动停止，中途不支持取消和退款。如已开启自动续费，请在[Coding Plan](https://bailian.console.aliyun.com/subscription/coding-plan) 页面关闭自动续费。
    
-   **退订 Token Plan 团队版**：在[Token Plan 控制台](https://bailian.console.aliyun.com/subscription/token-plan)的**我的订阅**页面按席位退订，未产生用量消耗的席位可退订，退款原路退回支付账户。如不再续费，请关闭自动续费。
    
-   **停止模型部署**：[下线或删除](https://bailian.console.aliyun.com/model/deploy)已部署模型。不同计费方式在账单中对应的商品名称及后续操作如下：
    
    -   **按 Token 调用计费（后付费）**：账单商品名称为**百炼大模型推理**。删除部署后不再产生该部署的调用费用；也可删除[API Key](https://bailian.console.aliyun.com/model/settings/api-key)防止意外调用。
    -   **按算力单元或模型单元计费（后付费）**：账单商品名称为**百炼模型单元（按量付费）**。下线部署后停止按时长计费。
    -   **按预置吞吐单元计费（后付费，按小时）**：账单商品名称为**百炼容量预留（后付费）**。下线部署后停止按小时计费。
    -   **按预置吞吐单元计费（预付费，按天）**：账单商品名称为**百炼容量预留（预付费）**。下线部署后，还需在[退订管理](https://billing-cost.console.aliyun.com/refund/refund)页面退订实例。退订时已使用部分按 1.2 倍系数结算（详见[退订说明](../model-high-speed-inference/model-deployment-index/model-deployment-introduction.md)），退回剩余金额。

<a id="常见问题"></a>

<a id="7c9690db10diu"></a>

## 常见问题

<a id="accordion-为什么费用成本或账单趋势中会出现-或空值"></a>

为什么费用成本或账单趋势中会出现“-”或空值？

按模型、API Key、业务空间等维度查看时，部分数据可能显示“-”或为空，常见原因如下：

-   细分维度的数据有延迟，刚产生调用时可能显示“-”，几分钟或十几分钟后显示实际值。
-   API Key 为空通常表示调用来自控制台页面。
-   通过 Batch Chat 发起的调用，API Key ID 相关数据为空。
-   部分模型的地域信息为空。
-   语音模型的调用方式为空。

显示“-”或为空不影响实际计费金额。如需核对具体费用，请查看[账单明细](#bill-detail-console)。

<a id="accordion-为什么调用模型后查不到账单"></a>

为什么调用模型后查不到账单？

**原因：**

-   **出账延迟**：模型推理账单按分钟汇总，调用后通常 2 到 10 分钟出账；批量推理、模型训练、知识库等按小时汇总，业务高峰可能进一步延迟。
-   **使用了非商业化模型**：公测、邀测模型不产生账单记录。

**解决方案：**等待对应出账时长后再查询。

<a id="accordion-为什么同一个模型在账单中有多行记录"></a>

为什么同一个模型在账单中有多行记录？

**原因：**同一模型按计费类型（输入 Token、输出 Token、缓存命中等）和调用渠道（API 调用、控制台体验等）分别出账。例如 qwen3.6-plus 一次对话会产生“输入 Token”和“输出 Token”两行记录。

**解决方案：**通过[账单详情](bill-query-and-cost-management.md#29f8b9b9a4lmc)中的`实例 ID`字段区分每行记录的具体含义。

<a id="accordion-账单里很多行都叫-大模型文本消耗量-怎么区分是哪个模型"></a>

账单里很多行都叫“大模型文本消耗量”，怎么区分是哪个模型？

**原因：**账单的“计费项”统一显示为“大模型文本消耗量”，未直接展示模型名称。

**解决方案：**查看[账单详情](https://usercenter2.aliyun.com/finance/expense-report/expense-detail)页的**资产/资源实例ID（出账粒度）**列。字段以英文分号分隔，紧跟业务空间ID（如 llm-xxx）之后的字段即为模型名称。例：`12xxx;llm-xxx; qwen3.6-plus ;context_0-128k_input_token;bmp;0`表示 qwen3.6-plus 模型。

<a id="accordion-在哪里查看模型调用次数和统计"></a>

在哪里查看模型调用次数和统计？

进入[阿里云百炼控制台](https://bailian.console.aliyun.com/)，在左侧导航栏选择**费用用量** > [模型用量](https://bailian.console.aliyun.com/cn-beijing/costing-balance/usage-statistics)。

<a id="accordion-按量付费是实时扣款吗"></a>

按量付费是实时扣款吗？

不是。阿里云按量付费采用“预占+月结”模式 — 系统先冻结部分额度，月账期结束后（次月初）生成最终账单并实际扣款。

<a id="accordion-如何导出明细账单用于报销"></a>

如何导出明细账单用于报销？

参考[如何导出明细账单](https://help.aliyun.com/zh/user-center/support/billing-faqs)。

<a id="accordion-如何充值"></a>

如何充值？

参考[如何充值缴费](https://help.aliyun.com/zh/user-center/use-alipay-online-banking-to-recharge-online)。

<a id="accordion-云工开物-300-元抵扣金可以抵扣哪些百炼费用"></a>

云工开物 300 元抵扣金可以抵扣哪些百炼费用？

**支持抵扣：**

-   **购买 50 元[高校 AI 通行证](https://opc.aliyun.com/summer-2026)模型节省计划**：抵扣范围与 [AI 通用型节省计划](savings-plan-and-resource-package.md#nqdi1bsux4qx0)相同，但不享受其档位折扣；单人可使用抵扣金抵扣 1 次，首次自费购买可享 5 折补贴，具体以活动页为准。
-   **抵扣后付费模型服务**：可抵扣商品名称为**百炼大模型训练**、**百炼大模型推理**、**百炼大模型部署**、**百炼知识库 RAG** 的后付费费用。您可前往[账单详情](https://billing-cost.console.aliyun.com/finance/expense-report/expense-detail-by-instance)页查看对应商品名称。

**不支持抵扣：**

1.  **三方直供模型及指定商品的后付费费用**：2026年7月14日之后领取的云工开物 300 元抵扣金，不支持抵扣以下后付费费用；2026年7月14日之前领取的抵扣金不受此项限制：
    
    -   **三方直供模型**的后付费费用：账单明细中的**所属产品**为**云市场三方**。
        
    -   以下商品名称对应的后付费费用：
        
        -   **百炼大模型Happy系列**
        -   **百炼大模型-万相模型**
        -   **阿里云百炼大模型-向量排序模型**
        -   **百炼大模型-垂类模型**
        -   **百炼大模型-百聆语音模型**
        -   **百炼大模型-千问语音模型**
        -   **百炼大模型-千问全模态模型**
        
        请在[账单详情](https://billing-cost.console.aliyun.com/finance/expense-report/expense-detail-by-instance)中核对**商品名称**，对应模型示例见下方参考表。
        
        <a id="accordion-参考-不支持抵扣的后付费商品与模型示例"></a>
        
        参考：不支持抵扣的后付费商品与模型示例
        
        各商品名称下包含的模型会持续更新，下表仅列举部分模型作为参考，并非完整清单。**是否支持抵扣以账单中的商品名称为准，不能仅凭模型是否出现在表中判断**。
        
        | 后付费商品名称 | 模型示例（仅供参考，不穷举） |
        | --- | --- |
        | 百炼大模型Happy系列 | happyhorse-1.0-i2v、happyhorse-1.0-t2v、happyhorse-1.0-video-edit、happyhorse-1.0-r2v、happyhorse-1.1-t2v、happyhorse-1.1-i2v、happyhorse-1.1-r2v、happywan、happywan-prime |
        | 百炼大模型-万相模型 | wan2.7-image、wan2.7-image-pro、wan2.7-t2v、wan2.7-i2v、wan2.7-r2v、wan2.7-videoedit、wan3.0-video、wan3.0-video-prime、wan2.7-t2v-2026-04-25、wan2.7-i2v-2026-04-25、wan2.7-t2v-2026-06-12、wan2.7-r2v-2026-06-12 |
        | 阿里云百炼大模型-向量排序模型 | qwen3.7-text-embedding、qwen3.7-text-embedding-flash、qwen3.7-text-rerank、qwen3-vl-embedding、qwen3-vl-rerank、tongyi-embedding-vision-flash-2026-03-06、tongyi-embedding-vision-plus-2026-03-06 |
        | 百炼大模型-垂类模型 | qwen-mt-image-2.0、qwen-flash-character、farui-flash、qwen-mt-uni、qwen3.8-livetranslate-flash-realtime、tongyi-xiaomi-analysis-pro、tongyi-xiaomi-analysis-flash、qwen-flash-character-2026-02-26、qwen3.5-livetranslate-flash-realtime-2026-05-19、qwen3.5-ocr |
        | 百炼大模型-百聆语音模型 | fun-asr-flash-8k-realtime、qwen-audio-3.0-asr-flash、qwen-audio-3.0-asr-flash-streaming、qwen-audio-3.0-asr-flash-filetrans、fun-asr-flash-8k-realtime-2026-01-28、fun-asr-realtime-2026-02-28、fun-music-v1、fun-music-preview、fun-asr-flash-2026-06-15、qwen-audio-3.0-realtime-plus、qwen-audio-3.0-realtime-flash、qwen-audio-3.1-realtime-plus、qwen-audio-3.1-asr-flash、qwen-audio-3.1-asr-flash-filetrans、qwen-audio-3.1-asr-flash-streaming、qwen-audio-3.1-asr-flash-message、qwen-audio-3.1-tts-flash、qwen-audio-3.1-tts-next、cosyvoice-v3.5-flash、fun-cosyvoice-v3.6-flash、fun-cosyvoice-v3.6-plus、qwen-audio-3.0-tts-plus、qwen-audio-3.0-tts-flash、qwen-audio-3.1-tts-plus、cosyvoice-v3.5-plus |
        | 百炼大模型-千问语音模型 | qwen3-asr-flash-realtime-2026-02-10、qwen3-asr-flash-2026-02-10、qwen3-tts-instruct-flash-realtime、qwen3-tts-instruct-flash-realtime-2026-01-22、qwen3-tts-instruct-flash、qwen3-tts-instruct-flash-2026-01-26、qwen3-tts-vc-2026-01-22、qwen3-tts-vd-2026-01-26 |
        | 百炼大模型-千问全模态模型 | qwen3.5-omni-plus-realtime-2026-03-15、qwen3.8-omni-flash、qwen3.8-omni-flash-realtime、qwen3.5-omni-flash-realtime、qwen3.5-omni-flash-realtime-2026-03-15、qwen3.5-omni-flash-2026-03-15、qwen3.5-omni-flash、qwen3.5-omni-plus、qwen3.5-omni-plus-realtime、qwen3.5-omni-plus-2026-03-15 |
        
2.  **已享受折扣或优惠的账单**：无论抵扣金何时领取，均不支持抵扣。
    
    -   **判断方法**：查看账单明细的**优惠**字段，若有优惠内容，说明该账单已享受折扣或优惠。
    -   **学生与教师认证**：同时完成学生和教师认证后，享受教师认证 5 折优惠的账单无法再使用云工开物 300 元抵扣金抵扣。
    -   **模型活动折扣**：某个模型处于活动折扣价期间，该模型的按量计费调用也无法使用抵扣金抵扣；如需调用，建议购买节省计划。
3.  **Token Plan 及万镜一刻**：不支持抵扣 [Token Plan](../../token-plan-user-guide/token-plan-guide/token-plan-overview.md) 的订阅费用，以及**万镜一刻**（WonderClip）的相关费用。
    

**购买节省计划与抵扣后付费费用分开判断：**

-   **购买 50 元[高校 AI 通行证](https://opc.aliyun.com/summer-2026)模型节省计划**：可使用云工开物 300 元抵扣金抵扣购买费用，HappyHorse 等适用模型的调用费用由节省计划额度抵扣。
-   **节省计划额度用完后**：超出部分转为后付费，能否使用抵扣金抵扣需按上述后付费规则判断。例如，HappyHorse 的后付费费用按**百炼大模型Happy系列**出账，2026年7月14日之后领取的云工开物 300 元抵扣金无法抵扣。

完整活动规则参见[“云工开物”高校计划](https://help.aliyun.com/zh/model-studio/introduction-to-yungongkaiwu)。

<a id="accordion-为什么没怎么用却产生了欠费"></a>

为什么没怎么用却产生了欠费？

**原因：**百炼的[联网搜索](../model-experience/text-generation-model/tool-calls/web-search.md)等附加功能按调用次数单独计费（后付费），与模型推理费用分开出账。即使您近期未主动操作控制台，历史创建的应用或代码中若开启了 `enable_search` 参数，每次被调用仍会产生联网搜索费用。

**阿里云账户余额为账号级别：**百炼/千问账号与阿里云账号互通。若您阿里云账号下的其他产品（如 **ECS**、**OSS** 等按量付费产品）存在未结清费用，会导致账户可用额度为负，即使未使用百炼/千问也会提示欠费。结清对应产品的欠费后，百炼/千问即可恢复正常使用。

**解决方案：**

1.  在[账单详情](bill-query-and-cost-management.md#29f8b9b9a4lmc)中筛选**大模型服务平台百炼**，查看**资产/资源实例ID（出账粒度）**列，确认产生费用的模型名称和调用渠道。
2.  检查应用代码或百炼应用配置中是否开启了 `enable_search`，如不再需要联网搜索，将该参数设为 `false` 或移除。
3.  如已停止所有调用但仍有扣费，检查是否有其他 API Key 或应用仍在运行，可在[API Key](https://bailian.console.aliyun.com/model/settings/api-key)页面逐一排查或删除不再使用的 Key。

<a id="accordion-百炼欠费会影响-ecs-等其他阿里云产品吗"></a>

百炼欠费会影响 ECS 等其他阿里云产品吗？

本文所述欠费影响按商品 Code 隔离，仅适用于百炼账单内的商品 Code，不用于判断其他阿里云产品（如 ECS、OSS）是否可用或继续计费。百炼产生欠费时，其他产品在账户欠费状态下的可用性与计费规则以对应产品自身的说明为准。

反之，其他产品的欠费会影响百炼：阿里云账户余额为账号级别，若 ECS 等其他产品存在未结清费用，账户可用额度为负，百炼也会提示欠费，结清对应产品欠费后百炼恢复使用（见上文“为什么没怎么用却产生了欠费？”）。

<a id="accordion-为什么短时间内余额被快速耗尽"></a>

为什么短时间内余额被快速耗尽？

**原因：**

-   **长上下文对话中输入 Token 累积**：长上下文对话中反复携带同一文档时，每次请求的输入 Token 随上下文累积增长，单次调用的 Token 消耗远高于普通短对话。例如某次实际排查中，47 次调用里有 43 次输入 Token 达 58 万至 60 万，总输入 Token 超过 2500 万，约 20 分钟内耗尽 120 元余额并转为欠费。
-   **余额预警的提醒频率有上限**：账户可用额度低于预警阈值时，每天短信提醒一次（最多连续提醒 5 天），短信接收人为账号联系人。若未及时查看通知，余额可能在两次提醒之间被耗尽。
-   **出账存在延迟**：模型推理账单按分钟汇总出账，因此模型停服后仍会收到延迟出账产生的账单，欠费金额可能在停服后继续增加。

**解决方案：**

-   在[**模型用量**](https://bailian.console.aliyun.com/cn-beijing/costing-balance/usage-statistics)页面查看单次调用的 Token 消耗，确认是否存在高 Token 请求。
-   在[**预算管理**](https://bailian.console.aliyun.com/cn-beijing/costing-balance/budget)页面设置预算和告警，并及时关注预警通知。
-   如需立即停止计费，在[**API Key**](https://bailian.console.aliyun.com/model/settings/api-key)页面删除不再使用的 API Key。

<a id="accordion-为什么没有主动调用-api-也会产生费用"></a>

为什么没有主动调用 API 也会产生费用？

**原因：**百炼的模型部署按使用时长计费，模型完成部署即状态为**运行中**时开始收费，不依赖 API 调用。即使未主动通过 API 调用该模型，只要部署状态为**运行中**就会持续产生费用。

**解决方案：**

-   前往[**专属部署**](https://bailian.console.aliyun.com/model/deploy)页面，下线不再使用的已部署模型，停止按时长计费。
-   如需防止意外调用产生推理费用，可在[**API Key**](https://bailian.console.aliyun.com/model/settings/api-key)页面删除不再使用的 Key（注意：删除后无法恢复，请谨慎操作）。

<a id="accordion-如何判断账户是否被盗用"></a>

如何判断账户是否被盗用？

如果怀疑账户被他人盗用产生非预期费用，按以下步骤排查：

1.  在[账单详情](https://usercenter2.aliyun.com/finance/expense-report/expense-detail)中筛选**大模型服务平台百炼**，查看**资产/资源实例ID（出账粒度）**列中的 `ApiKeyID`，确认产生费用的 API Key。
2.  前往[API Key](https://bailian.console.aliyun.com/model/settings/api-key)页面，核对每个 Key 的**创建时间**，确认是否为本人创建。API Key 页面仅显示创建时间，不显示调用时间。
3.  查看调用时段分布，判断是否存在非本人操作的异常调用模式：进入[模型用量](https://bailian.console.aliyun.com/cn-beijing/costing-balance/usage-statistics)页面，按**模型**或 **API Key ID** 筛选，查看调用时间分布。
4.  如发现未授权调用，立即在[API Key](https://bailian.console.aliyun.com/model/settings/api-key)页面删除对应 API Key 并重新生成。更新所有合法调用方使用新 Key。

<a id="accordion-如何在按量计费-免费额度-coding-plan-资源包和-节省计划之间选择"></a>

如何在按量计费、免费额度、Coding Plan、 资源包和 节省计划之间选择？

**原因：**百炼默认采用**按量后付费**模式，不支持提前赠送 Token 额度；免费额度、资源包与节省计划都只是按量费用的抵扣手段，Coding Plan 与 Token Plan 则是独立于账户余额的订阅套餐。多种方案并存时，抵扣顺序为：**免费额度> 资源包> 其他模型节省计划 > AI 通用型节省计划 > 按量付费**。即先用免费额度，用完后依次抵扣资源包、节省计划，同类额度全部到期或抵扣完后超出的部分自动转为按量付费，使用账户余额结算。

**解决方案：**先按调用规模和承诺意愿判断方案，再结合下表的关键规则确认：

| 方案 | 计费模式 | 适用场景 | 价格量级 | 使用限制 | 关键规则 |
| --- | --- | --- | --- | --- | --- |
| 按量计费（默认） | 后付费，按输入/输出 Token 实际用量计费 | 用量波动大、先试用再评估 | 按输入/输出 Token 实际用量结算，无折扣，单位 Token 单价在各方案中最高 | 无需预先购买，随时可用；欠费是否影响调用取决于对应的商品 Code | 采用“预占+月结”，月账期结束后（次月初）生成最终账单并实际扣款；无需预先购买；欠费是否影响调用取决于对应的商品 Code |
| 免费额度 | 开通模型服务后自动抵扣的赠送额度 | 功能验证与小规模试用 | 0 元，开通模型服务后自动发放，不可叠加购买 | 额度与有效期固定，用尽后自动转为按量付费；开启**免费额度用完即停**（**安心模式**）后节省计划无法抵扣 | 抵扣顺序中优先级最高，用尽后才抵扣其他方案；在模型设置中开启**免费额度用完即停**（即**安心模式**）后，额度耗尽即自动停止服务、不再产生按量账单，此时节省计划无法抵扣，需手动关闭该功能后服务才恢复并切换至节省计划抵扣 |
| 节省计划（AI 通用型，推荐） | 承诺 3、6、12 或 24 个月的月消费金额，换取阶梯式折扣，最高 5.3 折 | 长期稳定使用大模型服务 | 按承诺的月消费金额阶梯折扣，承诺金额越高折扣越大，最高 5.3 折；具体折扣档位参见[节省计划与资源包](savings-plan-and-resource-package.md) | 承诺期为 3、6、12 或 24 个月；额度按月发放，当月未用完不累积到下一周期；生效并发生抵扣后通常不支持退订 | 可抵扣阿里直供的全部模型，一次购买跨模型使用；购买后立即生效，仅抵扣生效后产生的费用；额度按动态月发放，当月未用完不累积到下一周期；一旦生效并发生过抵扣通常不支持退订，只能等自然到期 |
| Coding Plan | 包月订阅，按月固定投入 | 编码类场景需要固定月度成本 | 200 元/月，固定月费不随 Token 用量浮动 | 仅可用于编程工具场景，不能抵扣普通 API 调用或控制台推理费用；到期自动停止，中途不支持取消和退款 | 套餐额度独立于账户余额，欠费期间仍可使用，但会导致自动续费失败；到期自动停止，中途不支持取消和退款；如已开启自动续费，在 [Coding Plan](https://bailian.console.aliyun.com/subscription/coding-plan) 页面关闭 |
| Token Plan | 按月订阅 Credits 额度，团队版按席位购买 | 团队协作共享额度 | 个人版按套餐档位月付，团队版按坐席档位和数量月付 | 仅支持部分模型；额度独立于账户余额；未产生用量消耗的席位可退订 | 仅支持部分模型；套餐额度独立于账户余额；未产生用量消耗的席位可在 [Token Plan 控制台](https://bailian.console.aliyun.com/subscription/token-plan)的**我的订阅**页面按席位退订，退款原路退回支付账户 |

此外，中国站还提供**资源包**，用于抵扣特定模型超出免费额度后的实时推理用量：

| 方案 | 计费模式 | 适用场景 | 价格量级 | 使用限制 | 关键规则 |
| --- | --- | --- | --- | --- | --- |
| 资源包 | 一次性预购固定的 Token 量或图片张数等资源量 | 用量较小或调用集中在单个特定模型 | 一次性支付，单位价格低于按量付费 | 按模型名称严格匹配，跨版本或子型号不通用（qwen-plus 资源包不能抵扣 qwen-max 的调用费用）；超出有效期后剩余额度作废；额度耗尽后自动转为按量付费 | 购买后立即生效，无需手动激活或绑定；超出有效期后剩余额度自动作废；按模型名称严格匹配，**跨版本或子型号不通用**（例如 qwen-plus 资源包不能抵扣 qwen-max 的调用费用），额度耗尽后自动转为按量付费 |

如需同时覆盖多个模型版本，选择 AI 通用型节省计划更合适。国际站不提供资源包，仅提供节省计划。

选型结论：普通 API 调用场景优先选择 **AI 通用型节省计划**，编程工具场景优先选择 **Coding Plan**。长期稳定使用大模型服务，选择**节省计划**；用量较小或调用集中在单个特定模型，选择**资源包**；需要团队协作共享额度，选择 **Token Plan**；编码类场景希望按月锁定成本，选择 **Coding Plan**；仅做功能验证时先用完**免费额度**，再根据实际用量决定是否购买优惠方案。各方案的折扣档位、购买入口与生效规则可在[节省计划与资源包](savings-plan-and-resource-package.md)中确认，停止各方案计费的操作参见本文**停止计费（关闭服务）**章节。

<a id="query-overdue-commodity-code"></a>

<a id="accordion-如何查询对应的商品-code"></a>

如何查询对应的商品 Code？

1.  进入[账单详情](https://billing-cost.console.aliyun.com/finance/expense-report/expense-detail-by-instance)页面。
2.  单击账单表格上方的**偏好设置（齿轮）**图标。
3.  在**定制列**弹窗中选中**商品Code**，返回账单表格即可查看每条账单对应的商品 Code。
