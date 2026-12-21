---
source_url: https://help.aliyun.com/zh/model-studio/rag-wiki
---

# 管理 Wiki 页面和图谱

在旗舰版或企业版文档知识库中管理 Wiki 页面，查看页面之间的关联和引用来源。

要验证主题页面能否回答业务问题，先[核对生成进度](../../../../application-api-reference/rag-api/rag-api-wiki-generation.md)，再用[同一组问题比较来源](wiki-best-practice.md)。编辑和回滚见[维护 Wiki 页面和版本](../../../../application-api-reference/rag-api/rag-api-wiki-pages.md)。

> **说明**
>
> Wiki 与本体知识图谱支持**旗舰版**和**企业版**知识库（**文档搜索**类型、**基础文档问答**场景），标准版不包含该能力。两者共用能力开关，开启后按所选抽取模型的输入/输出 Token 独立计费。

<a id="功能定位"></a>

<a id="h-ragwiki-overview"></a>

## 功能定位

开启 Wiki 后，系统使用大模型从文档中提取摘要、实体与概念，在一次解析中同时产出两类内容，并在知识库详情页分别提供独立页签：

-   **Wiki Page**（**Wiki** 页签）：按主题结构化组织的知识页面，既可在控制台直接阅读、手动新建、修订和版本回滚，也会构建独立索引参与检索召回，并支持追溯来源文档。
-   **本体知识图谱**（**本体知识图谱**页签）：基于 Wiki Page 之间的关联生成关系视图，用于全局知识浏览与相邻关系探索。**图谱数据本身不参与检索召回**。

<a id="切片检索与-wiki-检索对比"></a>

<a id="h-ragwiki-vs-chunk"></a>

### 切片检索与 Wiki 检索对比

Wiki 不替代原有的切片与向量索引，两者组织知识的方式互补，适合结合使用：

| 对比项 | 切片检索 | Wiki 检索 |
| --- | --- | --- |
| 知识单元 | 文档切片（Chunk） | 主题知识页面（Wiki Page） |
| 内容来源 | 保留文档原始片段 | 由大模型跨文档提取、聚合与生成（支持人工修订） |
| 适用场景 | 精确条款、参数数值、错误码等原文定位（如合同法规核对） | 主题概览、实体查询、概念解释与跨文档知识梳理（如知识门户、售前与运维支持） |
| 溯源方式 | 返回来源文档及切片原文 | 返回 Wiki Page 摘要/片段及 `slug`，可查阅完整页面与来源文档 |

<a id="全流程操作入口"></a>

<a id="h-ragwiki-quick-entry"></a>

### 全流程操作入口

Wiki 的创建配置、计费、文档导入与检索问答已融入知识库各对应环节：

| 环节 | 控制台入口 | 详细文档 |
| --- | --- | --- |
| 创建知识库并配置 Wiki 参数 | **Agent → Knowledge → 知识管理 → 创建（旗舰版或企业版）** | [创建知识库 · 配置 Wiki 与本体知识图谱](../data-connection-overview/rag-knowledge-base.md#h-createkb-wiki) |
| 查看费用构成与成本控制 | 创建/编辑页右侧**费用**面板；百炼**费用用量** | [知识库计费说明 · Wiki 与本体知识图谱](../../../agent-billing/billing-for-knowledge-base.md#h-ragbilling-model-wiki) |
| 导入文档、跟踪进度、取消或重试生成 | 知识库详情页 **文档列表 → 上传数据** / **Wiki** 页签 | [文档管理与解析 · Wiki 生成状态与批量导入](../data-connection-overview/documents.md#h-ragdoc-wiki-progress) |
| 调用 Wiki 检索服务 | **知识服务 → 知识检索**（筛选 **Wiki 检索**） | [知识检索](../service/rag-knowledge-retrieval.md) |
| 结合 Wiki 进行知识问答 | **知识服务 → 知识问答** | [知识问答 · 结合 Wiki 知识库问答](../service/rag-knowledge-qa.md#h-ragqa-wiki) |
| 端到端实操演练 | — | [Wiki 端到端实践](wiki-best-practice.md) |

<a id="查看和管理-wiki-page"></a>

<a id="h-ragwiki-pages"></a>

## 查看和管理 Wiki Page

进入知识库详情页的 **Wiki** 页签，可查看知识库整体**索引**摘要，并按以下内容类型浏览、筛选（支持树视图与卡片视图切换及关键词搜索）生成的页面：

| 内容类型 | 说明 |
| --- | --- |
| 摘要 | 单篇文档或主题的概括性内容，帮助快速把握核心信息 |
| 实体 | 文档中涉及的产品、组织、人物、项目等具体对象 |
| 概念 | 领域术语、技术方法、业务机制等概念性知识 |
| 综合 / 对比 | 控制台提供的聚合类型入口，实际产出取决于源文档内容与抽取结果 |

点击任一 Page 标题可查看摘要、完整正文、版本号、页面地址（`slug`）、**来源文档**及关联引用。相同实体或概念可能跨多篇文档合并，因此 Page 总数不一定与文档数呈线性关系。

-   **新建 Page** 
    
    <a id="h-ragwiki-page-create"></a>
    
    ：进入 **Wiki → 知识**，点击列表右上方的**新建 Wiki 页面**图标，填写内容并保存。
-   **编辑 Page** 
    
    <a id="h-ragwiki-page-edit"></a>
    
    ：打开目标 Page 点击**编辑**，修改摘要或正文并保存。每次保存会生成新版本（如从 `V1` 升为 `V2`），并自动更新在线 Wiki 检索索引。（注：批量生成进行中时，**编辑**与**删除**按钮暂不可用，请待生成结束后再修订。）
-   **历史版本与回滚** 
    
    <a id="h-ragwiki-page-revisions"></a>
    
    ：在 Page 详情的**历史版本**中选择旧版本执行回滚。回滚以所选旧版本内容创建一个新版本号（例如从 `V2` 回滚至 `V1` 后会生成 `V3`）。
-   **删除 Page** 
    
    <a id="h-ragwiki-page-delete"></a>
    
    ：在 **Wiki → 知识**列表点击目标行右侧 **... → 删除**（或在 Page 详情页删除）。删除不可恢复，删除后该 Page 立即退出后续 Wiki 检索；若此后触发全量重新生成，系统仍可能基于源文档再次生成同名主题 Page。

<a id="浏览本体知识图谱"></a>

<a id="h-ragwiki-graph"></a>

## 浏览本体知识图谱

切换到知识库详情页的**本体知识图谱**页签，可查看基于 Wiki Page 引用关联构建的关系视图：

-   图谱按内容类型展示图例与节点统计，并显示节点总数与孤立节点数。
-   支持全图结构浏览；点击具体节点后可聚焦展开相邻关联节点，并在侧栏同步阅读对应 Page 的知识正文。

<a id="修改配置-关闭-wiki-与删除知识库"></a>

<a id="h-ragwiki-lifecycle"></a>

## 修改配置、关闭 Wiki 与删除知识库

<a id="在已有知识库中开启或修改配置"></a>

<a id="h-ragwiki-enable"></a>

### 在已有知识库中开启或修改配置

对于创建时未开启 Wiki 的旗舰版或企业版基础文档问答知识库，或需调整生成参数的已有知识库，可在知识库详情页点击右上角 **编辑**，展开 **Wiki 与本体知识图谱** 修改配置并点击**保存并返回**（各参数含义见[创建知识库](../data-connection-overview/rag-knowledge-base.md#h-createkb-wiki)）。修改生成要求、提取重点或提取粒度后，需重新解析文档才会更新已有 Page。

<a id="关闭-wiki"></a>

<a id="h-ragwiki-disable"></a>

### 关闭 Wiki

在知识库**编辑**页关闭 Wiki 开关并非临时暂停，提交二次确认后将执行以下不可逆清理：

-   **永久清空 Wiki 数据**：删除该知识库已生成的全部 Wiki Page 与本体知识图谱（**包含人工新建/编辑的内容及全部历史版本**），无法恢复。
-   **检索服务状态变化**：切片检索不受影响；已创建的 Wiki 检索服务实例及其 `agent_id` 保留，但关闭期间调用会返回 `WikiNotEnabled`。
-   **重新开启的代价**：再次开启需重新配置完整抽取参数，系统将对库内全部文档执行全量生成并再次产生抽取模型 Token 费用，新生成的 Page 使用全新 Page ID 并从 `V1` 重新开始。

<a id="删除知识库"></a>

<a id="h-ragwiki-kb-delete"></a>

### 删除知识库

删除知识库会一并销毁知识库及其全部 Wiki 数据。删除后请及时检查并解绑或清理关联的知识检索与知识问答服务；若继续调用仍绑定已删除知识库的问答服务，检索工具会返回 `PipelineNotExist`。

> **警告**
>
> 关闭 Wiki 与删除知识库均为不可逆的数据清理操作，执行前请确认人工修订内容是否已备份，并核对线上关联服务的绑定关系。

<a id="api-接入索引"></a>

<a id="h-ragwiki-api"></a>

## API 接入索引

| 操作类别 | 对应接口文档 |
| --- | --- |
| 创建或更新知识库 Wiki 配置 | [创建知识库并导入 · Wiki 配置参数](../../../../application-api-reference/rag-api/rag-api-knowledge-base/rag-api-create-index.md#h-ragapi-create-index-wiki)、[更新知识库 · Wiki 配置参数](../../../../application-api-reference/rag-api/rag-api-knowledge-base/rag-api-update-index.md#h-ragapi-update-index-wiki) |
| 查询检索服务与执行 Wiki 检索 | [查询 Agent 列表](../../../../application-api-reference/rag-api/rag-api-agents/rag-api-agent-list.md)（`agent_scene=search` + `search_type=wiki`）、[知识检索 · Wiki 检索](../../../../application-api-reference/rag-api/knowledge/knowledgesearch.md#section-wiki-retrieval) |
| 提交、查询或取消 Wiki 生成 | [按文档状态提交生成](../../../../application-api-reference/rag-api/rag-api-wiki-generation/rag-api-wiki-submit.md)、[指定文档提交生成](../../../../application-api-reference/rag-api/rag-api-wiki-generation/rag-api-wiki-submit-documents.md)、[查询生成进度](../../../../application-api-reference/rag-api/rag-api-wiki-generation/rag-api-wiki-progress.md)、[取消生成](../../../../application-api-reference/rag-api/rag-api-wiki-generation/rag-api-wiki-cancel.md) |
| 查询目录、总览、图谱与统计 | [查询目录列表](../../../../application-api-reference/rag-api/rag-api-wiki-generation/rag-api-wiki-list-folders.md)、[查询 Wiki 总览](../../../../application-api-reference/rag-api/rag-api-wiki-generation/rag-api-wiki-index.md)、[查询链接图谱](../../../../application-api-reference/rag-api/rag-api-wiki-generation/rag-api-wiki-graph.md)、[查询统计信息](../../../../application-api-reference/rag-api/rag-api-wiki-generation/rag-api-wiki-stats.md) |
| Wiki Page 与历史版本管理 | [查询页面列表](../../../../application-api-reference/rag-api/rag-api-wiki-pages/rag-api-wiki-list-pages.md)、[查询页面详情](../../../../application-api-reference/rag-api/rag-api-wiki-pages/rag-api-wiki-get-page.md)、[新建页面](../../../../application-api-reference/rag-api/rag-api-wiki-pages/rag-api-wiki-create-page.md)、[更新页面](../../../../application-api-reference/rag-api/rag-api-wiki-pages/rag-api-wiki-update-page.md)、[删除页面](../../../../application-api-reference/rag-api/rag-api-wiki-pages/rag-api-wiki-delete-page.md)、[查询版本列表](../../../../application-api-reference/rag-api/rag-api-wiki-pages/rag-api-wiki-list-revisions.md)、[查询版本详情](../../../../application-api-reference/rag-api/rag-api-wiki-pages/rag-api-wiki-get-revision.md)、[回滚页面](../../../../application-api-reference/rag-api/rag-api-wiki-pages/rag-api-wiki-revert-page.md) |
| 错误码排查 | [Knowledge API 错误码 · Wiki 相关](../../../../application-api-reference/rag-api/rag-api-errors.md#h-ragapi-errors-wiki) |
