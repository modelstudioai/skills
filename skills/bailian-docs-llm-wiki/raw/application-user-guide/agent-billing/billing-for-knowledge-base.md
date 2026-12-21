---
source_url: https://help.aliyun.com/zh/model-studio/billing-for-knowledge-base
---

# 知识库计费说明

阿里云百炼知识库服务自 2026 年 1 月 4 日起正式开始计费。本文介绍知识库的计费方式、费用构成、计费示例与账单管理。

建库前先[对照规格和存储选项](../agent-context/knowledge-base/data-connection-overview/rag-knowledge-base.md)。已有库要估算持续更新的开销，可先[检查同步与索引更新方式](../agent-context/knowledge-base/data-connection-overview/data-sync-guide.md#check-update)，再核对下方计费项。

> **警告**
>
> 2026 年 1 月 4 日前创建但未开通服务的知识库数据将保留至 2026 年 6 月 30 日。逾期未开通服务，数据将被永久删除。请及时开通[知识库服务](https://bailian.console.aliyun.com/cn-beijing/rag/knowledge/list)。

* * *

<a id="计费方式"></a>

<a id="h-ragbilling-methods"></a>

## 计费方式

知识库默认按小时后付费。标准版和旗舰版可分别购买[标准版资源包](https://common-buy.aliyun.com/?commodityCode=sfm_ragservicestandard_dp_cn)和[旗舰版资源包](https://common-buy.aliyun.com/?commodityCode=sfm_ragserviceenterprise_dp_cn)。企业版仅按小时后付费。

-   **开通服务**：免费。
-   **计费起点**：从成功创建知识库开始。
-   **扣费逻辑**：
    -   **扣费顺序**：标准版按**免费额度 > 资源包 > 按量付费**的顺序扣费；旗舰版先抵扣适用的资源包，再按量付费；企业版直接按量付费。
    -   **超出部分处理**：当您的免费额度和资源包消耗完成后自动转入后付费进行计费。
-   **扣费模式**：
    -   **免费额度**：自知识库开通时，开始计算免费额度（标准版知识库）的有效期。
    -   **资源包**：资源包按业务量级划分为不同规格，可一次性付费购买。
    -   **后付费**：系统会根据其规格，按运行时长累计从阿里云账户自动扣费，**按小时出账**。请确保账户余额充足（可通过[费用与成本](https://usercenter2.aliyun.com/home)页面进行充值）。
-   **停止计费**：如果不再需要某个知识库，请及时删除以停止计费。

> **警告**
>
> 删除操作会**永久清除**知识库内的数据**且无法恢复**，请**谨慎操作**。

* * *

<a id="费用构成"></a>

<a id="h-ragbilling-cost"></a>

## 费用构成

阿里云百炼收取的知识库费用包括**规格费用**和**模型调用费用**；使用企业版平台向量存储时，还会产生独立的**存储费用**。规格费用按知识库运行时长计算（标准版和旗舰版已包含索引的平台存储费用）。创建或更新索引、检索知识库等操作产生的模型调用费用另计。

使用以下云服务时，相关费用由相应服务单独收取：

-   **自购 ADB-PG**：如果使用自购的 [ADB-PG](https://www.aliyun.com/product/apsaradb/gpdb) 实例存储向量，需额外支付实例费用。
-   **MySQL 数据同步**：创建知识库并从 RDS MySQL 或自建 MySQL 同步数据时，系统会自动创建 **EventBridge** 事件流。数据源连通性检测免费，运行事件流可能产生额外费用，由 EventBridge 单独计费。详情请参见[事件流计费说明](https://help.aliyun.com/zh/eventbridge/product-overview/billing-of-event-streams)。
-   **检索日志**。开启[检索日志](../agent-context/knowledge-base/reference/rag-knowledge-base-log-monitoring.md#log-mon-enable-h2)后，日志服务（SLS）按实际存储和流量单独计费。关闭投递后，已存储的日志仍按保留设置计费。

<a id="规格费用"></a>

<a id="c8e0de82bfjdy"></a>

### 规格费用

规格费用按知识库的运行时长计算。阿里云百炼提供三种知识库规格：**标准版**、**旗舰版**和**企业版**。

-   **标准版**：适用于个人、小规模或概念验证场景。不支持文档级 ACL、Wiki 或本体知识图谱。
-   **旗舰版**：适用于高并发生产环境。支持在适用场景中开启 Wiki 与本体知识图谱，不支持文档级 ACL。
-   **企业版**：适用于跨部门知识共享、多用户个性化服务等企业级应用。支持文档级访问控制（ACL），可按用户、群组或部门限定文档读取范围；也支持在适用场景中开启 Wiki 与本体知识图谱。在百炼控制台选择**知识管理** > **创建** > **企业版**即可创建。

| 规格 | 最高并发（检索知识库） | 存储空间 | 价格 |
| --- | --- | --- | --- |
| **标准版** | 1 QPS（固定值，不支持调整） | 平台存储 ≤ 100 GB | **0.03** 元 / 知识库 / 小时 |
| **旗舰版** | 50–10,000 QPS（可调，对应 1–200 RCU） | 平台存储 ≤ 9,999 GB。如需更大存储空间，建议[使用企业版知识库](#h-ragbilling-faq-storage-full) | **0.2** 元 / RCU / 小时 |
| **企业版** HOT | 50–10,000 QPS（可调，对应 1–200 RCU） | 平台向量存储按索引实际占用（含 ACL 索引）另收 **0.0015 元 / GB / 小时**；也可使用自购 ADB-PG | **10 元 / 知识库 / 小时**起（含 1 RCU），每增加 1 RCU 加 **5 元 / 小时** |

> **说明**
>
> -   **RCU**：RCU（Retrieval Compute Unit）是知识库检索并发能力度量单位。1 RCU ≈ 支撑在线检索最高 50 QPS。RCU 越大，可支撑并发数越高。
> -   **如何估算所需 RCU**：所需 RCU 数量 = 向上取整（检索峰值 QPS 需求 ÷ 50）。例如，80 QPS 的峰值需求至少需要 2 RCU。
> -   **最高并发**：指知识库本身的核心检索性能（不含依赖链路，例如调用排序模型）。
>     
>     > 检索知识库（旗舰版）时，如遇极端情况下模型依赖链路限流（如 Embedding、Rerank 模型等），我们将以最快速度帮您扩容相关服务，但中途可能存在少量检索请求降级，效果会有短暂的下降。
>     
> -   **企业版 RCU 计费**：单库规格费 = `10 + (RCU - 1) × 5` 元/小时。例如，1、2、3、4 和 10 RCU 分别为 10、15、20、25 和 55 元/小时。
> -   **存储空间费用**：标准版和旗舰版的规格费已含平台存储费用。企业版的平台向量存储按索引实际占用（含 ACL 索引）另收 0.0015 元/GB/小时，不能用源文件大小代替索引占用量。自购 ADB-PG 按 [ADB-PG 产品定价](https://help.aliyun.com/zh/analyticdb/analyticdb-for-postgresql/product-overview/billable-items)另行计费。
> -   **变配**：按变配发生时间分段计费。变配操作本身不收费。同一知识库 1 个自然日内最多允许变配 1 次。

<a id="免费额度"></a>

<a id="h-ragbilling-free-quota"></a>

#### 免费额度

阿里云百炼为**所有用户**提供一次性 720 小时的知识库免费额度，**免费额度耗尽后将按量付费**。

> **警告**
>
> -   **老用户**的免费额度有效期统一截至 2026 年 2 月 3 日 23:59，到期后将自动按量付费。
> -   **新用户**的免费额度自开通之日起 **30 天内**有效。过期后剩余额度将作废，无法继续使用。
>
> > 老用户指在 2026 年 1 月 4 日知识库正式计费前已开通服务的用户，新用户指在该日期（含当天）之后首次开通服务的用户。

可在知识库页面右上角点击**查看账单**，以查看剩余免费时长及有效期。

**使用规则**

-   **适用范围**：仅用于抵扣**标准版知识库**的规格费用，不适用于旗舰版和企业版。
-   **扣除方式**：按**实际运行时长累计**扣除。多个知识库将会按数量扣减免费额度。
    
    > 例如，同时运行 4 个标准版知识库，每小时扣除 4 小时额度。
    
-   **不包含项目**：模型调用费用不在免费额度范围内，遵循模型本身的计费策略。

**示例**

-   单个标准版知识库运行：720 小时 ÷ 1 个 = 可免费运行 720 小时
-   2 个标准版知识库同时运行：720 小时 ÷ 2 个 = 可免费运行 360 小时

<a id="资源包"></a>

<a id="a06c023507qq3"></a>

#### 资源包

目前仅提供标准版资源包和旗舰版资源包。企业版按小时后付费，不适用免费额度或资源包抵扣。资源包自购买之日起一年内有效，未用完的时长到期作废。

**[标准版资源包](https://common-buy.aliyun.com/?commodityCode=sfm_ragservicestandard_dp_cn)规格及价格**

| 计量单位 | 个 × 小时数 | 适用场景 | 资源包价格（元） |
| --- | --- | --- | --- |
| 1 个 / 月 | 720 | 1 知识库 1 月 | 20 |
| 1 个 / 季 | 2,160 | 1 知识库 1 季 | 59 |
| 1 个 / 年 | 8,760 | 1 知识库 1 年 | 239 |
| 10 个 / 年 | 87,600 | 10 知识库 1 年 | 2,099 |
| 50 个 / 年 | 438,000 | 50 知识库 1 年 | 9,999 |
| 100 个 / 年 | 876,000 | 100 知识库 1 年 | 18,999 |

**[旗舰版资源包](https://common-buy.aliyun.com/?commodityCode=sfm_ragserviceenterprise_dp_cn)规格及价格**

| 计量单位 | RCU × 小时数 | 适用场景 | 资源包价格（元） |
| --- | --- | --- | --- |
| 1 RCU / 月 | 720 | 1 RCU 运行 1 个月 | 139 |
| 1 RCU / 季 | 2,160 | 1 RCU 运行 1 个季度 | 399 |
| 1 RCU / 年 | 8,760 | 1 RCU 运行 1 年 | 1,599 |
| 10 RCU / 年 | 87,600 | 10 RCU 运行 1 年 | 14,999 |
| 30 RCU / 年 | 262,800 | 30 RCU 运行 1 年 | 41,999 |
| 50 RCU / 年 | 438,000 | 50 RCU 运行 1 年 | 65,999 |

**使用说明**

-   **生效时间**：资源包购买后自动生效。
-   **有效期**：根据资源包购买套餐而定，超出有效期后，资源包中剩余的时长自动作废。
-   **抵扣逻辑**：
    -   **抵扣顺序**：**免费额度 > 资源包 > 按量付费**。
    -   多个同类型的资源包：优先抵扣先到期的资源包。若到期时间相同，则优先抵扣先购买的资源包。
    -   标准版按知识库数量扣减免费额度或资源包；旗舰版按 RCU × 小时数扣减资源包。
    -   **超出部分处理**：如果同类资源包全部到期或额度全部抵扣完后，若仍有超出部分，自动转为按量付费。
-   **余量监控与预警**：
    -   **查看余量**：点击[资源包](https://billing-cost.console.aliyun.com/ri/summary?commodityCode=fr)查看剩余量情况，点击**统计**查看使用信息。
    -   **设置预警**：建议设置预算预警。当资源包使用量低于预设阈值时，系统将通过短信、邮件及站内信自动触发通知。
-   **退订说明**：根据阿里云退订规则，预付费商品未发生使用的部分，可按未使用额度费用申请退款；已使用的部分则无法退款。退订后，知识库转为按量付费，删除知识库可停止扣费。

<a id="模型调用费用"></a>

<a id="e58a3fee888x8"></a>

### 模型调用费用

在创建、更新、检索知识库以及使用知识问答服务时，模型调用独立计费，不包含在规格费或存储费中：

| 模型类别 | 模型名称 | 用途 |
| --- | --- | --- |
| **向量模型** | qwen3.7-text-embedding（默认）、[text-embedding-v4](https://bailian.console.aliyun.com/cn-beijing?tab=model#/model-market/detail/text-embedding-v4) 等 | 文档类、音视频搜索类知识库的文本向量化 |
|  | [qwen3-vl-embedding](https://bailian.console.aliyun.com/cn-beijing?tab=model#/model-market/detail/qwen3-vl-embedding) | 图片问答类知识库的多模态向量化 |
| **排序模型** | [qwen3-rerank](https://bailian.console.aliyun.com/cn-beijing?tab=model#/model-market/detail/qwen3-rerank) | 文档类知识库检索结果的二次排序（可选） |
|  | [qwen3-vl-rerank](https://bailian.console.aliyun.com/cn-beijing?tab=model#/model-market/detail/qwen3-vl-rerank) | 图片问答类、音视频搜索类知识库检索结果的二次排序（可选） |
| **路由模型** | [qwen-plus](https://bailian.console.aliyun.com/cn-beijing?tab=model#/model-market/detail/qwen-plus-latest) | 开启知识库路由时，系统调用 qwen-plus 判断查询应路由至哪些知识库 |
| **问答模型** | [qwen3.8-max](https://bailian.console.aliyun.com/cn-beijing?tab=model#/model-market/detail/qwen3.8-max)（默认）、[qwen3.7-plus](https://bailian.console.aliyun.com/cn-beijing?tab=model#/model-market/detail/qwen3.7-plus?serviceSite=asia-pacific-china) 等 | 知识问答服务中生成回答的大语言模型，由用户在服务或应用中自行选择 |
| **Metadata 抽取模型** | [qwen3.8-flash](https://bailian.console.aliyun.com/cn-beijing?tab=model#/model-market/detail/qwen3.8-flash) | 开启 Metadata 抽取且字段取值方法为**大模型**时，在文件入库时抽取 Meta 信息 |
| **Wiki 抽取模型** | [qwen3.8-max](https://bailian.console.aliyun.com/cn-beijing?tab=model#/model-market/detail/qwen3.8-max)（默认）、[qwen3.8-flash](https://bailian.console.aliyun.com/cn-beijing?tab=model#/model-market/detail/qwen3.8-flash)、[qwen3.7-plus](https://bailian.console.aliyun.com/cn-beijing?tab=model#/model-market/detail/qwen3.7-plus?serviceSite=asia-pacific-china) | 旗舰版或企业版文档知识库开启 Wiki 与本体知识图谱后，提取并生成 Wiki Page 的大语言模型 |

> **警告**
>
> 模型调用费用是独立计费项：向量与排序模型按实际使用的**输入 Token 量**计算；Metadata 抽取、Wiki 抽取、知识库路由及问答生成模型按实际**输入与输出 Token 量**计算。各模型的单价、阶梯计费与免费额度遵循[模型调用价格](../../model-user-guide/test-1/model-pricing.md)，不包含在知识库的规格费用或知识库免费额度中。

**向量与排序模型计费公式**：模型费用 = (输入 Token 总数 / 1000) × 模型单价（元 / 千 Token）

**多个知识库计费规则**：检索或问答服务挂载多个知识库且未命中单库路由时，会在多个知识库内执行检索，Token 消耗量（Query 向量化和 Rerank 排序）**按实际检索的知识库数量倍数增加**（检索 N 个知识库则消耗量 × N）。

<a id="知识管理-创建与更新知识库"></a>

<a id="h-ragbilling-model-manage"></a>

#### 知识管理（创建与更新知识库）

-   **调用场景**：上传新文件或增量更新时，调用向量模型对文本内容进行向量化处理。
-   **计费说明**：按新增内容的 Token 数量计费。删除文件不产生模型调用费用。
-   **调用的模型**：
    -   文档搜索类、音视频搜索类知识库：默认 qwen3.7-text-embedding，另可选 [text-embedding-v4](https://bailian.console.aliyun.com/cn-beijing?tab=model#/model-market/detail/text-embedding-v4) 或 [text-embedding-v3](https://bailian.console.aliyun.com/cn-beijing?tab=model#/model-market/detail/text-embedding-v3)（文本向量模型）。
    -   图片问答类知识库：[qwen3-vl-embedding](https://bailian.console.aliyun.com/cn-beijing?tab=model#/model-market/detail/qwen3-vl-embedding)（多模态向量模型）。

<a id="metadata-抽取"></a>

<a id="h-ragbilling-model-meta-extract"></a>

#### Metadata 抽取

-   **调用场景**：创建知识库时在**向量检索**区块开启 **Meta信息抽取**，单击**设置**配置抽取模板（最多 5 个字段），并将字段的取值方法设为**大模型**。文件入库时，系统调用 [qwen3.8-flash](https://bailian.console.aliyun.com/cn-beijing?tab=model#/model-market/detail/qwen3.8-flash) 从文档中抽取关键信息并补充进入切片。取值方法为常量、变量、正则或关键词搜索的字段不调用该模型。
-   **计费说明**：自 2026 年 12 月 12 日 10:00（北京时间）起，Metadata 抽取由免费转为计费。费用按抽取实际产生的 qwen3.8-flash 输入 Token 与输出 Token 量计算，单价与单独调用 qwen3.8-flash 一致，不包含在知识库的规格费用中。

| 模型 | 单次请求的输入 Token 数 | 输入单价（每百万 Token） | 输出单价（每百万 Token） |
| --- | --- | --- | --- |
| qwen3.8-flash | `0 < Token ≤ 1M` | 0.8 元 | 2.7 元 |

控制台按千 Token 展示单价，对应输入 0.0008 元 / 千 Token、输出 0.0027 元 / 千 Token。

-   **计费规则**：
    -   仅在上传文档时产生费用。已开启 Metadata 抽取但未上传文档的知识库不计费。
    -   计费生效前已创建并开启 Metadata 抽取的知识库，生效后继续上传文档将自动计费，无需二次确认；未开启 Metadata 抽取的知识库不受影响。
    -   Metadata 抽取只能在创建知识库时设置，已创建的知识库不支持开启或关闭。配置方法请参见[创建知识库](../agent-context/knowledge-base/data-connection-overview/rag-knowledge-base.md)。
-   **查看用量**：Metadata 抽取的用量即 qwen3.8-flash 的 Token 消耗，可在百炼控制台的[费用用量](https://bailian.console.aliyun.com/cn-beijing/costing-balance/usage-statistics)→**模型用量**中查看，或在[账单详情](https://usercenter2.aliyun.com/finance/expense-report/expense-detail)中查看。

详见[知识库 Metadata 抽取功能计费方式调整通知](https://www.aliyun.com/notice/118787)。

<a id="wiki-与本体知识图谱"></a>

<a id="h-ragbilling-model-wiki"></a>

#### Wiki 与本体知识图谱

-   **适用范围与计费方式**：支持**旗舰版**和**企业版**文档搜索知识库（基础文档问答场景）。开启后，除知识库规格费用（以及企业版适用的平台向量存储费用）和常规向量化/检索模型费用外，系统在提取并生成 Wiki Page 阶段会调用所选抽取模型（默认 qwen3.8-max，可选 qwen3.8-flash、qwen3.7-plus），按实际消耗的**输入 Token 与输出 Token** 独立计费：
    
    <a id="code-block"></a>
    
    ```text
    Wiki 抽取模型费用 = 输入 Token × 输入单价 + 输出 Token × 输出单价
    ```
    
    该费用不包含在知识库规格费用或知识库免费额度内。各模型最新单价、阶梯计费规则与活动折扣见[模型调用价格](../../model-user-guide/test-1/model-pricing.md)，创建或编辑知识库时也可在右侧**费用**面板实时查看当前所选抽取模型的参考单价。实际消耗受文档长度、提取粒度、模型输出及任务重试影响，最终费用以账单为准。
    
-   **触发计费的操作**：
    
    | 操作 | 计费影响 | 说明 |
    | --- | --- | --- |
    | 开启 Wiki 后首次导入文档 | 触发抽取模型计费 | 按导入文档实际抽取与生成消耗的输入/输出 Token 计费 |
    | 自动更新状态下新增或修改文档 | 触发增量重新生成计费 | 生成期间既有 Page 可继续检索；频繁更新文档会持续产生 Token 消耗 |
    | 修改生成要求、提取重点或提取粒度后重新解析 | 触发重解析与生成计费 | 仅保存配置不会立即重写历史 Page，重新解析文档时才会重新生成并计费 |
    | 关闭 Wiki 后再次开启 | 触发全量文档重新生成计费 | 关闭会永久删除全部既有 Page（含人工编辑内容与版本历史）及图谱；再次开启需全量重算并再次计费 |
    
-   **查看用量与成本控制**：
    
    -   **查看用量**：抽取费用归入对应抽取模型的推理用量，可在百炼控制台[费用用量](https://bailian.console.aliyun.com/cn-beijing/costing-balance/usage-statistics)→**模型用量**或阿里云[账单详情](https://usercenter2.aliyun.com/finance/expense-report/expense-detail)中按模型查看。
    -   **成本控制建议**：历史文档迁移或大规模上线前，建议先采用默认**标准**提取粒度导入少量代表性文档，评估生成质量、耗时与单篇 Token 消耗；正式导入时分批提交控制并发，避免因反复修改配置全量重解析或“关闭再开启 Wiki”造成重复计费。

<a id="知识检索"></a>

<a id="h-ragbilling-model-retrieval"></a>

#### 知识检索

-   **调用场景**：
    
    1.  **向量化**：调用向量模型，对用户的查询（Query）进行向量化。
    2.  **知识库路由（可选）**：若检索服务关联了多个知识库并开启了知识库路由功能，系统会调用 [qwen-plus](https://bailian.console.aliyun.com/cn-beijing?tab=model#/model-market/detail/qwen-plus-latest) 判断用户查询应路由至哪些知识库，该调用按 qwen-plus 的 Token 用量计费。
    3.  **排序（可选）**：调用排序模型对初步检索到的结果（切片或 Wiki Page）进行重新排序，以提升相关性。文档搜索类知识库使用 [qwen3-rerank](https://bailian.console.aliyun.com/cn-beijing?tab=model#/model-market/detail/qwen3-rerank)，图片问答类和音视频搜索类知识库使用 [qwen3-vl-rerank](https://bailian.console.aliyun.com/cn-beijing?tab=model#/model-market/detail/qwen3-vl-rerank)。
-   **计费说明**：
    
    -   **Query 向量化费用**：按用户**输入内容**的 Token 数计费。
    -   **Rerank 排序费用（可配置关闭）**：这是检索费用的主要部分。**费用取决于初步召回的结果总 Token 量**。

**检索流程与计费关系详解**

<a id="code-block-2"></a>

```text
用户输入 Query
    │
    ▼
Query 向量化（向量模型，按输入 Token 计费）
    │
    ▼
初步召回（基于初步向量检索 TopK + 初步关键词检索 TopK）
    │
    ▼
重排序（Rerank 模型，按初步召回总切片的 Token 计费）
    │
    ▼
最终召回（按最大召回数量参数返回结果）
```

1.  **初步召回**：系统根据以下参数从知识库中召回文本切片：
    
    -   **初步向量检索 TopK**：控制基于**语义相似性**召回的相关切片数量（控制台取值范围 10–100，新建基础文档问答知识库时默认为 50）
    -   **初步关键词检索 TopK**：控制基于**文本精确匹配**召回的相关切片数量（控制台取值范围 10–100，新建基础文档问答知识库时默认为 50）
2.  **重排序**：
    
    1.  所有初步召回的切片，都会被送入 Rerank 模型进行排序。
    2.  **费用 = 初步召回总切片数 × 平均切片 Token 数 × 模型单价**
    
    > **警告**
    >
    > 排序模型费用取决于**初步召回的总切片数**，而非最终返回召回的切片数量。
    
3.  **最终召回**：Rerank 模型排序后，系统会根据**最大召回数量**参数（例如 `5`）返回相应数量的结果。
    

> **说明**
>
> 在控制台 **Playground**、**知识检索**或**知识问答**服务的调试窗口中发起测试查询时，同样会产生相应的模型（向量模型、排序模型、问答生成模型等）调用计费。

<a id="知识问答"></a>

<a id="h-ragbilling-model-qa"></a>

#### 知识问答

通过**知识问答**服务或阿里云百炼应用（智能体应用、工作流应用）使用知识库进行问答时，除了检索阶段的模型费用外，还会产生以下模型调用费用：

-   **问答生成模型**：系统根据您在问答服务或应用中选择的生成模型（如 qwen3.8-max、qwen3.7-plus 等）生成回答，按该模型的输入与输出 Token 用量计费。
-   **文件预解析（可选）**：当用户在对话中上传文件并开启文件预解析功能时，切片检索模式下系统会调用排序模型对文件内容进行排序处理，按排序模型的 Token 用量计费。
-   **知识库路由 / 多轮规划（可选）**：若关联多个知识库开启路由或采用多轮智能检索模式，规划与路由判断阶段的模型调用按对应模型 Token 用量计费。

> **警告**
>
> 知识问答服务的完整费用 = **规格费用**（知识库运行时长）+ 适用的**独立存储费用**（企业版平台向量存储）+ **入库阶段可选抽取费用**（Metadata 抽取 / Wiki 抽取）+ **检索阶段的模型费用**（向量化 + 排序 + 路由，开启 Wiki 时可能同时检索切片与 Wiki 索引）+ **问答阶段的模型费用**（问答生成 + 文件预解析）。各模型费用按实际 Token 消耗量独立计算。

<a id="费用优化建议"></a>

<a id="h-ragbilling-cost-optimization"></a>

#### 费用优化建议

**关闭排序**

关闭排序可以节省知识库检索阶段的排序模型费用，但相关性高的结果可能排在后面。

只有**知识检索**提供全局**混排模型**。如果只关闭混排，各知识库仍可能调用各自的排序模型并产生费用。

| 控制台入口 | 如何关闭排序 |
| --- | --- |
| [**知识服务 → 知识检索**](https://bailian.console.aliyun.com/cn-beijing/rag/retrieval/list) | 打开目标服务，先将全局**混排模型**设为**不使用模型**，再逐一展开已绑定的知识库，将**排序模型**设为**不使用模型**。 |
| [**知识服务 → 知识问答**](https://bailian.console.aliyun.com/cn-beijing/rag/qa/list) | 打开目标服务，逐一展开已绑定的知识库，将**排序模型**设为**不使用模型**。 |

如果知识库的场景为**极速问答**，则不显示**排序模型**，可跳过此项。

配置自动保存后，单击**发布**，再单击**确认发布**。

使用旧版智能体或工作流应用时，在应用内单击知识库右侧的**调试**，关闭**重排策略**开关。

**调整初步召回参数**

如果需要保留排序，可以在**知识检索**或**知识问答**服务配置页展开目标知识库，调低**初步向量检索 TopK** 和**初步关键词检索 TopK**，减少送入排序模型的 Token 量。取值范围见[初步召回参数说明](#h-ragbilling-model-retrieval)。

调低参数可能影响召回质量。建议先在调试窗口验证检索效果，再单击**发布**并确认。

<a id="节省计划抵扣说明"></a>

<a id="h-ragbilling-savings-plan"></a>

#### 节省计划抵扣说明

知识库使用的向量模型（如 text-embedding-v4）和排序模型（如 qwen3-rerank）属于阿里云百炼平台 A 类模型，其调用费用支持通过以下节省计划抵扣：

-   **AI 通用型节省计划**（推荐）：覆盖 A 类全部模型（含文本向量、多模态向量、排序模型），按月承诺消费享阶梯折扣。
-   **向量及排序模型节省计划**：专门针对向量和排序模型的节省计划，一次性购买固定金额。

> **说明**
>
> 节省计划仅可抵扣模型调用费用，不可抵扣知识库的规格费用（运行时长费用）。规格费用的优化请参见上方[资源包](#a06c023507qq3)内容。

* * *

<a id="计费示例"></a>

<a id="h-ragbilling-examples"></a>

## 计费示例

<a id="连续运行-1-天"></a>

<a id="h-ragbilling-example-day"></a>

### 连续运行 1 天

| 规格 | 配置 | 数量 | 单日规格费用 |
| --- | --- | --- | --- |
| **标准版** | 使用平台存储 | 1 | 24 小时 × 0.03 元 / 小时 = 0.72 元 |
| **旗舰版** | 使用平台存储，1 RCU | 1 | 24 小时 × 1 RCU × 0.2 元 / RCU / 小时 = 4.80 元 |
| **企业版** | 使用平台向量存储，1 RCU | 1 | 24 小时 × 10 元 / 小时 = 240 元；另按索引实际占用计收存储费 |

<a id="企业版费用测算-连续运行-30-天-720-小时"></a>

<a id="h-ragbilling-example-enterprise-month"></a>

### 企业版费用测算（连续运行 30 天 / 720 小时）

以中国内地单个企业版知识库为例，假设连续运行 720 小时，平台向量索引占用始终为 100 GB（含 ACL 索引）。存储费另计，为 100 GB × 0.0015 元/GB/小时 × 720 小时 = 108 元。下表小计不含模型调用费。

| 核心检索并发 | 规格费（元/小时） | 720 小时规格费（元） | 存储费（元） | 小计（元） |
| --- | --- | --- | --- | --- |
| 约 50 QPS（1 RCU） | 10 | 7,200 | 108 | 7,308 |
| 约 100 QPS（2 RCU） | 15 | 10,800 | 108 | 10,908 |
| 约 200 QPS（4 RCU） | 25 | 18,000 | 108 | 18,108 |

<a id="创建-更新与检索知识库"></a>

<a id="h-ragbilling-example-cur"></a>

### 创建、更新与检索知识库

以下示例基于文档搜索类知识库，使用 [text-embedding-v4](https://bailian.console.aliyun.com/cn-beijing?tab=model#/model-market/detail/text-embedding-v4)（向量模型）与 [qwen3-rerank](https://bailian.console.aliyun.com/cn-beijing?tab=model#/model-market/detail/qwen3-rerank)（排序模型），价格均为 **0.0005 元 / 千 Token**。

**计费逻辑**：费用 = Token 消耗量（以"千 Token"为单位） × 模型单价

**创建知识库**

-   **操作**：上传含 50,000 Token 的文件进行向量化。
-   **费用**：50 × 0.0005 元 / 千 Token = 0.025 元

**更新知识库**

-   **操作**：新增含 20,000 Token 的文件。
-   **费用**：20 × 0.0005 元 / 千 Token = 0.01 元

**检索知识库（单个）**

-   **操作**：输入 100 Token 的查询（Query），召回 150 个相关切片（平均 500 Token / 切片）进行排序。
-   **费用**：
    -   Query 向量化：0.1 × 0.0005 元 / 千 Token = 0.00005 元
    -   排序 Token 数：150 个切片 × 500 Token / 切片 = 75,000 Token
    -   排序费用（如有）：75 × 0.0005 元 / 千 Token = 0.0375 元
    -   **合计**：0.00005 元（Query 向量化）+ 0.0375 元（排序）= 0.03755 元

**检索知识库（多个）**

-   **操作**：阿里云百炼智能体应用关联 4 个知识库，同一 Query 在每个知识库中默认执行一次检索（无法更改）。
-   **费用**：0.03755 元 / 次 × 4 = 0.1502 元

<a id="配置变更分段计费"></a>

<a id="d90304901atdb"></a>

### 配置变更分段计费

-   **场景**：14:40–15:40 期间，于 15:10 从标准版升配至旗舰版（2 RCU）。标准版和旗舰版运行时长均为 30 分钟（即 0.50 小时，保留 2 位小数）。
-   **规格费用（14:40-15:40 期间）**：
    -   标准版：0.50 小时 × 0.03 元 / 小时 = 0.015 元
    -   旗舰版：0.50 小时 × 2 RCU × 0.2 元 / RCU / 小时 = 0.20 元
    -   **合计**：0.215 元

<a id="运行不足-1-小时"></a>

<a id="h-ragbilling-example-subhour"></a>

### 运行不足 1 小时

-   **场景**：1 个标准版知识库，于 14:12 创建，并于 14:21 删除，总运行时长为 9 分钟（0.15 小时，保留 2 位小数）。
-   **规格费用（14:12-14:21 期间）**：0.15 小时 × 0.03 元 / 小时 = 0.0045 元

* * *

<a id="费用与账单"></a>

<a id="h-ragbilling-billing"></a>

## 费用与账单

<a id="查看账单与用量"></a>

<a id="h-ragbilling-view-bill"></a>

### 查看账单与用量

<a id="查询知识库的规格费用"></a>

<a id="h-ragbilling-view-spec"></a>

#### 查询知识库的规格费用

在[账单详情](https://usercenter2.aliyun.com/finance/expense-report/expense-detail)页面中导出，可在账单（按**小时**聚合）中查看指定知识库在对应时段的规格费用（**目录总价**列）。

> 图中实例 ID 即知识库 ID。

筛选**产品名称**为**大模型服务平台阿里云百炼**，**商品名称**为**阿里云百炼知识库（RAG）- 后付费**，即可查看各知识库实例的计费项（如**标准版 - 计算资源**）及对应目录价（如 ¥0.03 元 / (个 × 小时)）。

<a id="查询明细账单的-token-消耗量与对应金额"></a>

<a id="h-ragbilling-view-token"></a>

#### 查询明细账单的 Token 消耗量与对应金额

在[账单详情](https://usercenter2.aliyun.com/finance/expense-report/expense-detail)页面中导出，可在账单（按**小时**聚合）中查看对应时段的 Token 用量（**用量**列）与对应金额（**目录总价**列）。

**查看向量模型的用量**

将鼠标悬停在账单的实例 ID 上方：如果实例 ID 形如 `llm-xxx;xxx-embedding-xxx;embedding_token;RAG;0`，表示该账单由向量模型产生。

在**账单详情**页面，将**账单日期**设为**按月**，**产品名称**筛选为**大模型服务平台阿里云百炼**，**商品名称**筛选为**阿里云百炼大模型推理**，**含应付金额为 0** 选择**是**。账单明细表格按小时粒度展示 Token 消耗，包含服务开始 / 结束时间、计费项名称、用量、用量单位（千 Tokens）、官网目录价、目录总价等列。

**查看排序模型的用量**

将鼠标悬停在账单的实例 ID 上方：如果实例 ID 形如 `llm-xxx;xxx-rerank;embedding_token;RAG;0`，表示该账单由排序模型产生。

在**账单详情**页面，将**产品名称**筛选为**大模型服务平台阿里云百炼**，**商品名称**筛选为**阿里云百炼大模型推理**。账单明细表格中**计费项名称**为"文本向量用量"，可查看各时段的用量（单位：千 tokens）及对应目录总价。

<a id="查询-mysql-同步产生的-eventbridge-费用"></a>

<a id="h-ragbilling-view-eventbridge"></a>

#### 查询 MySQL 同步产生的 EventBridge 费用

在费用与成本控制台的[账单详情](https://usercenter2.aliyun.com/finance/expense-report/expense-detail)页面，选择同步任务运行的时间段，按**产品名称**筛选事件总线 EventBridge，查看事件流费用。这些费用不计入阿里云百炼的账单。

<a id="分账管理"></a>

<a id="60dc157f979as"></a>

### 分账管理

如果您需要将费用归属到不同的部门或项目，可以使用"标签"功能对**业务空间**进行标记。

**步骤一：获取业务空间信息**

在[业务空间管理](https://bailian.console.aliyun.com/?tab=globalset#/efm/business_management)确定标签绑定的业务空间 **Workspace ID**（示例：llm-xxx）。

**步骤二：绑定标签**

1.  在[标签管理](https://resourcemanager.console.aliyun.com/tags#/)页面选择**资源绑定标签**。
2.  资源选择方式选择"**输入多个资源 ID**"，在产品选项卡搜索并选择"**大模型服务平台阿里云百炼: 业务空间**"并选择业务空间对应地域，资源 ID 输入框中填写 **Workspace ID**，完成后点击绑定标签按钮执行操作。
3.  在绑定标签页面中创建标签键值或使用已创建的预置标签与业务空间绑定，当完成键值输入或选择好预置标签后点击**确认**即可完成业务空间标签的绑定。

> 操作完成后弹出**绑定资源**结果确认弹窗，以表格形式展示各资源的资源 ID、操作状态及失败原因，确认无误后单击**知道了**关闭弹窗。

**步骤三：验证**

至此您已完成对阿里云百炼业务空间的标签绑定，您可在[账单详情](https://usercenter2.aliyun.com/finance/expense-report/expense-detail)页面通过**实例标签**列验证与查询业务空间的绑定标签。

> **说明**
>
> 新创建的实例标签存在一定时间（小时级）延迟。
>
> 筛选时可将**产品名称**设置为**大模型服务平台阿里云百炼**，**商品名称**设置为**阿里云百炼知识库（RAG）- 后付费**。

<a id="欠费"></a>

<a id="ece89cd5852lm"></a>

### 欠费

阿里云账户欠费后，其所有知识库将会进入**暂停服务**状态（无法通过控制台或 API 检索、更新或创建知识库），并**停止计费**。

**向量存储使用平台存储**

| 阶段 | 说明 |
| --- | --- |
| 0–14 天 | 无法通过控制台或 API 检索、更新或创建知识库，但保留已有数据。在前 14 天内补缴所有欠费账单后，将自动恢复正常。 |
| ≥ 15 天 | 欠费后第 15 天，视为主动放弃知识库后付费服务。阿里云百炼将会**释放相关知识库并永久删除其数据，无法恢复**。 |

**向量存储使用自购 ADB-PG**

| 阶段 | 说明 |
| --- | --- |
| 0–7 天 | 无法通过控制台或 API 检索、更新或创建知识库，但保留已有数据。在前 7 天内补缴所有欠费账单后，将自动恢复正常。 |
| ≥ 8 天 | 欠费后第 8 天，视为主动放弃 ADB-PG 后付费服务。ADB-PG 将会**清理知识库相关实例并永久删除其数据，无法恢复**。 |

> **说明**
>
> 使用自购 ADB-PG 时，数据保留期遵循 ADB-PG 的欠费策略，为 7 天（非 14 天）。

<a id="退款"></a>

<a id="h-ragbilling-refund"></a>

### 退款

按量付费会根据知识库的规格，按实际使用时长产生账单，因此不涉及退款。

* * *

<a id="常见问题"></a>

<a id="h-ragbilling-faq"></a>

## 常见问题

<a id="子账号可以开通知识库或查看账单吗"></a>

<a id="h-ragbilling-faq-ram"></a>

### 子账号可以开通知识库或查看账单吗？

可以。经授权的子账号（系统策略 AliyunBailianFullAccess 或 AliyunSFMFullAccess）可开通知识库，费用归属于主账号。

<a id="标准版和旗舰版的-存储免费-具体指什么"></a>

<a id="h-ragbilling-faq-storage-free"></a>

### 标准版和旗舰版的"存储免费"具体指什么？

仅指标准版和旗舰版在各自规格内的平台存储不另收费。企业版的内置向量存储按索引实际占用（含 ACL 索引）另收 0.0015 元/GB/小时。自购 ADB-PG 由 ADB-PG 服务计费，不包含在知识库账单内。

<a id="知识库数据量很大-旗舰版的平台存储不够用怎么办"></a>

<a id="h-ragbilling-faq-storage-full"></a>

### 知识库数据量很大，旗舰版的平台存储不够用怎么办？

建议使用**企业版知识库**。企业版的平台向量存储按索引实际占用量单独计费，详见[企业版费用测算](#h-ragbilling-example-enterprise-month)。

如果需要继续使用旗舰版，可以在[新建知识库](../agent-context/knowledge-base/data-connection-overview/rag-knowledge-base.md#bf7674169eho8)时选择自购的 ADB-PG 实例作为向量存储。实例费用由 ADB-PG 另行收取。

<a id="配置变更跨小时如何计费"></a>

<a id="h-ragbilling-faq-cross-hour"></a>

### 配置变更跨小时如何计费？

按变更发生时间分段计费，同一小时内按各时间段占比累加。示例请参见上方[配置变更分段计费](#d90304901atdb)。

<a id="为什么我的排序-rerank-费用特别高-如何降低模型调用费用"></a>

<a id="h-ragbilling-faq-rerank-cost"></a>

### 为什么我的排序（Rerank）费用特别高？如何降低模型调用费用？

排序（Rerank）模型的费用与您最终返回的结果数量无关，而是由**初步召回**的文本切片总数决定的。降低模型调用费用详见上方[费用优化建议](#h-ragbilling-cost-optimization)内容。

<a id="删除文件后为什么还会扣费-如何停止计费"></a>

<a id="h-ragbilling-faq-stop-billing"></a>

### 删除文件后为什么还会扣费？如何停止计费？

只删除文件，知识库仍在运行，规格费用会继续产生。要停止收取规格费用，请先核对知识库 ID，确认应用和服务已停止使用该库，并备份需要保留的数据，然后在控制台删除该知识库。

> **警告**
>
> 删除操作会**永久清除**知识库内的数据**且无法恢复**，请**谨慎操作**。

如果使用过以下服务，请单独核对费用。

-   **MySQL 同步**。在 [EventBridge 控制台](https://eventbridge.console.aliyun.com/)核对该数据源对应的事件流是否仍在运行。按停用后的时间段[查询事件流费用](#h-ragbilling-view-eventbridge)。如果事件流仍在运行，请先与管理员确认是否还有其他任务依赖它。
-   **检索日志**。关闭日志投递后，SLS 仍可能对已保留的日志收费。请[核对 LogStore 和日志保留设置](../agent-context/knowledge-base/reference/rag-knowledge-base-log-monitoring.md#log-mon-enable-step3-h)。

<a id="为什么排序模型调用次数会多于应用调用次数"></a>

<a id="h-ragbilling-faq-rerank-count"></a>

### 为什么排序模型调用次数会多于应用调用次数？

这是系统为提升性能进行的自动优化。当送入排序模型的单次请求包含大量切片时，系统会将其拆分为多个批次（Batch）来调用排序模型，以加快处理速度。

这会使排序模型的调用次数记录增加，但**总费用不变**，因为计费只与总 Token 消耗量相关，与调用次数无关。
