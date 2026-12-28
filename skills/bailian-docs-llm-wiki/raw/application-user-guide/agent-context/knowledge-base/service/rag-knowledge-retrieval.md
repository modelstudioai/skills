---
source_url: https://help.aliyun.com/zh/model-studio/rag-knowledge-retrieval
---

# 知识检索

配置单知识库或多知识库联合检索服务，支持原文切片检索与主题化的 Wiki 页面检索，并可通过 API 或 CLI 接入应用。

凭知识库 ID 就能[直接检索](../integration/rag-knowledge-base-api-guide.md#fa1aa9ede9zck)。需要多库路由、混排或统一管理策略时，再按下面的步骤发布检索服务。

知识检索服务支持绑定单个或多个知识库进行联合召回。系统提供**切片检索**与 **Wiki 检索**两种检索服务类型，检索类型在服务创建时确定，分别对应不同的知识索引与返回结构。

<a id="检索服务类型"></a>

<a id="h-ragret-types"></a>

## 检索服务类型

| 检索类型 | 召回单元 | 适用知识库与场景 | 自动创建与发布机制 |
| --- | --- | --- | --- |
| **切片检索**（`search_type=chunk`） | 文档切片（Chunk） | 所有类型的知识库；适合精确条款、参数数值与原文上下文定位 | 创建知识库后自动生成并发布对应的切片检索服务 |
| **Wiki 检索**（`search_type=wiki`） | 主题知识页面（Wiki Page） | 已开启 [Wiki 与本体知识图谱](../best-practices/rag-wiki.md) 的旗舰版或企业版文档知识库（基础文档问答场景）；适合主题理解、实体查询与概念解释 | 开启 Wiki 后自动生成并发布独立的 Wiki 检索服务 |

> **说明**
>
> -   自动创建的检索服务默认已绑定对应知识库且处于**已发布**状态，可在列表顶部的检索类型筛选器中按**切片检索**或 **Wiki 检索**查找并直接调用。
> -   对于合同条款、错误码、精确数值等需要逐字核对原文的场景，建议配合**切片检索**或回溯 Wiki Page 的来源文档。

> **说明**
>
> 绑定**企业版（`enterprise-pro`）**知识库并导入已开启 ACL 的数据集后，业务服务端可通过请求头 `X-DashScope-Rag-IdentityTags` 传入用户身份标签。检索时按权限预过滤，无权文档不会进入召回结果。详见[企业版知识库 ACL](../best-practices/rag-acl.md)和[ACL 端到端实践](../best-practices/acl-best-practice.md)。

<a id="创建检索服务"></a>

<a id="h-ragret-create"></a>

## 创建检索服务

除直接使用系统自动创建的检索服务外，您也可以手动创建服务以实现多知识库联合检索或维护多套检索策略：

1.  登录百炼控制台，进入 [**知识服务 → 知识检索**](https://bailian.console.aliyun.com/cn-beijing/rag/retrieval/list)。
2.  点击右上角 **创建检索服务**，在弹窗中选择检索类型（**切片检索**或 **Wiki 检索**），填写 **服务名称**（必填，最多 40 个字符）和 **描述信息**（可选，最多 200 个字符），点击 **确认**。
3.  进入配置页后点击 **\+ 添加**，绑定一个或多个同业务空间下的知识库（最多 15 个；Wiki 检索服务仅支持绑定已开启 Wiki 的知识库）。每个知识库可设置权重（`0.5–2`，默认 `1`），权重越高，该知识库结果在最终排序中的优先级越高。
4.  按需配置[全局检索配置](#d1f3h5j7l9n2p)，或点击单个知识库右侧的展开图标设置[知识库独立配置](#h-ragret-kb-config)。
5.  在右侧调试窗口输入典型问题验证召回效果：
    -   **切片检索**：展示命中切片原文、相关性分数、来源文档与检索耗时。
    -   **Wiki 检索**：展示命中的 Wiki Page 标题与摘要、相关性分数、来源文档，以及可复制的**页面 ID**（`wiki_page_id`）和**页面地址**（`slug`）。
6.  配置或修改参数后，点击右上角 **发布** 使最新配置在线生效。

<a id="全局检索配置"></a>

<a id="d1f3h5j7l9n2p"></a>

## 全局检索配置

以下参数对当前服务绑定的所有知识库统一生效：

| 参数 | 取值范围 | 说明 |
| --- | --- | --- |
| 知识库路由 | 开/关 | 开启后系统依据检索意图自动判断需要查询哪些知识库，无需全部检索。路由判定依赖大模型，会产生模型调用费用 |
| 混排模型 | qwen3.7-text-rerank（默认）/ qwen3-rerank / qwen3-rerank-hybrid / qwen3-vl-rerank / 不使用模型 | 开启后使用混排模型对多知识库结果统一排序，关闭后各知识库独立排序。纯文本与 Wiki 检索可选 qwen3.7-text-rerank 或 qwen3-rerank 系列。多模态知识库可选 qwen3-vl-rerank |
| 混排模型模式 | 问答模式 / 相似模式 / 自定义高级模式 | **问答模式**：按 QA 匹配度排序，优先匹配能回答该 Query 的内容；**相似模式**：按语义相似度排序；**自定义高级模式**：自定义干预重排序提示指令 |
| 最大召回数量 | 控制台 1–20，API 1–200 | 混排后最终返回的结果总数量，默认为 5 |

<a id="知识库独立配置"></a>

<a id="h-ragret-kb-config"></a>

## 知识库独立配置

点击已绑定知识库旁的展开图标，可针对单个知识库配置独立检索参数：

| 参数 | 取值范围 | 说明 |
| --- | --- | --- |
| Query 改写 | 开/关 | 对用户输入进行优化改写，提升检索召回率 |
| 初步向量检索 TopK | 0–200 | 向量检索阶段初步召回的结果数量。控制台新建基础文档问答知识库时默认为 50 |
| 初步关键词检索 TopK | 0–200 | 关键词检索阶段初步召回的结果数量。控制台新建基础文档问答知识库时默认为 50 |
| 排序模型 | qwen3.7-text-rerank（默认）/ qwen3-rerank 等 / 不使用模型 | 对该知识库的初步召回结果独立精排。文档搜索类知识库默认使用 qwen3.7-text-rerank |
| 排序模型模式 | 问答模式 / 相似模式 | 问答模式按 QA 匹配度排序；相似模式按语义相似度排序。仅在排序模型开启时可用 |
| 相似度阈值 | 0–1 | 过滤排序后分数低于阈值的结果。值越高越精确，但可能遗漏相关内容 |
| 最大召回数量 | 控制台 1–20，API 1–200 | 该知识库排序后返回的结果数量，默认为 5 |
| 标签过滤 | — | 根据文档标签过滤检索范围（仅切片检索适用）。输入标签后回车确认，或从下拉列表中选择已有标签 |

若知识库支持配置这两项 TopK，两项之和必须大于或等于该知识库的最大召回数量，且不超过 400。例如，最大召回数量为 5、关键词检索 TopK 为 0 时，向量检索 TopK 至少为 5。

<a id="检索流程"></a>

<a id="h-ragret-flow"></a>

## 检索流程

知识检索服务收到查询请求后，按以下流程返回结果：

1.  **Query 改写**（可选）：对用户查询做语义补全与改写。
2.  **多路初步召回**：分别通过向量语义相似度与关键词匹配从目标索引（切片索引或 Wiki Page 独立索引）召回候选结果。
3.  **重排序（Rerank）**：使用排序模型对候选结果精排并按相似度阈值过滤。
4.  **加权输出**：结合各知识库权重计算最终得分，按分数从高到低返回结果列表。

<a id="api-调用"></a>

<a id="h-ragret-api"></a>

## API 调用

切片检索与 Wiki 检索共用 [知识检索接口](../../../../application-api-reference/rag-api/knowledge/knowledgesearch.md)，通过传入对应检索服务的 `agent_id` 区分检索类型（也可调用[查询 Agent 列表](../../../../application-api-reference/rag-api/rag-api-agents/rag-api-agent-list.md)按 `agent_scene=search` 与 `search_type=chunk|wiki` 查询知识库关联的 `agent_id`）：

<a id="code-block"></a>

```bash
curl -X POST https://{workspace_id}.cn-beijing.maas.aliyuncs.com/api/v1/indices/knowledge/search \
  -H "Authorization: Bearer $DASHSCOPE_API_KEY" \
  -H "Content-Type: application/json" \
  -d '{
    "agent_id": "<检索服务ID>",
    "query": "如何配置切片策略？"
  }'
```

-   **切片检索返回**：`nodes` 数组返回命中切片原文、相关性分数及来源文档元数据。
-   **Wiki 检索返回**：`nodes` 数组返回命中的 Wiki Page（`source_type` 为 `WIKI_PAGE`），包含 `wiki_page_id`、标题、页面类型、页面地址（`slug`）、别名、版本号以及标题与摘要/检索片段文本。返回文本并非始终为 Page 完整正文；如需读取完整页面正文，可根据返回结果中的 `slug` 调用 [查询页面详情](../../../../application-api-reference/rag-api/rag-api-wiki-pages/rag-api-wiki-get-page.md) 接口（详见 [知识检索 · Wiki 检索](../../../../application-api-reference/rag-api/knowledge/knowledgesearch.md#section-wiki-retrieval)）。

> **重要**
>
> 也可通过阿里云百炼 CLI 调用：`bl knowledge search --agent-id <检索服务ID> --query "如何配置切片策略？"`。更多接入方式见[服务渠道](../integration/channels.md)与[使用 CLI](../integration/cli.md)。

> **说明**
>
> `agent_id` 是已发布知识检索服务的实例 ID（如 `aid-xxxxxxxxxxxxxxxx`），不是知识库 ID。召回数量、路由与重排序等策略默认沿用已发布服务配置，基础调用无需重复传参；如需按请求动态调整路由、混排、单库召回或传入多轮历史 `query_history`，见[在线参数干预](../../../../application-api-reference/rag-api/knowledge/knowledgesearch.md#section-online-param-override)。未发布的服务调用时会返回 Agent 未发布错误。 调用该接口无需创建智能体应用。尚未发布的服务修改不影响已发布配置。

发布后用一条已知问题调试，核对返回内容是否来自绑定的知识库。若来源与预期不同，先[查检索日志](../reference/rag-knowledge-base-log-monitoring.md)，再[检查召回和排序](../reference/rag-optimization.md)。
