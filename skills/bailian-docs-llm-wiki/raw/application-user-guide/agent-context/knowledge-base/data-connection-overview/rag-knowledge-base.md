---
source_url: https://help.aliyun.com/zh/model-studio/rag-knowledge-base
---

# 创建知识库

选择知识库类型、存储与计算规格，按需配置向量检索策略与 Wiki 生成参数并导入数据。

手头只有一份本地文件时，可以在创建页直接上传。使用已有数据集时，先确认需要导入单个文件还是整个类目。已有知识库只需[导入文档](documents.md#h-ragdoc-import)。

知识库是 Knowledge（原 RAG）的核心实体，将一组文档、切片、向量索引以及可选的 Wiki 页面组织在一起，对外提供检索与问答能力。

<a id="知识库类型"></a>

<a id="h-createkb-types"></a>

## 知识库类型

创建时需要选择知识库类型，不同类型对应不同的数据和检索方式：

| 类型 | 适用数据 | 检索方式 | 说明 |
| --- | --- | --- | --- |
| 文档搜索 | PDF / Word / Markdown / HTML / Excel | 向量 + 关键词混合 | 构建文档、文件、图片、Excel 混合型索引；旗舰版和企业版基础文档问答场景支持额外开启 Wiki 与本体知识图谱 |
| 数据查询 | CSV / Excel / RDS 表格 | 自然语言转 SQL | 基于数据表结构查询，NL2SQL 方式查询表头与列头 |
| 图片问答 | 商品图 / 设计稿 | 多模态 Embedding | 以图片索引为主，支持图片搜索和图文问答 |
| 音视频搜索 | 录屏 / 培训视频 | 转写 + 片段定位 | 对音视频内容融合理解与智能提炼 |

<a id="知识库场景"></a>

<a id="h-createkb-scenarios"></a>

## 知识库场景

知识库类型选择**文档搜索**时，需要进一步选择知识库场景（使用场景）：

| 场景 | 说明 |
| --- | --- |
| 基础文档问答 | 搜索并召回文档切片，由模型生成答案；旗舰版和企业版可同时开启 Wiki 与本体知识图谱 |
| 视觉理解（富文本文档） | 无需切片，大模型直接理解视觉信息丰富的文档与图片 |
| 极速问答 | 面向高度结构化或简单文档，提供低延时问答 |

> **说明**
>
> 数据查询、图片问答、音视频搜索类型无场景选项。控制台已不再提供“图文并茂回复”场景入口；通过 [API 创建知识库](../../../../application-api-reference/rag-api/rag-api-knowledge-base/rag-api-create-index.md) 时 `knowledgeScene` 仍兼容取值 `visual_document_qa`，但不建议新建知识库使用。

<a id="控制台创建"></a>

<a id="bf7674169eho8"></a>

## 控制台创建

创建页采用单页分区表单，右侧常驻**费用**面板实时展示当前配置涉及的收费服务项数与参考单价。

1.  **选择知识库规格**：登录百炼控制台，进入 [**Agent → Knowledge → 知识管理**](https://bailian.console.aliyun.com/cn-beijing/rag/knowledge/list)，点击右上角 **创建**，选择以下规格之一：
    
    -   **标准版**：0.03 元/知识库/小时，共享计算资源，固定 1 QPS，适合快速实验与业务验证。
    -   **旗舰版**：0.2 元/RCU/小时，支持按需配置计算资源（1–200 RCU，1 RCU ≈ 50 QPS），支持在**文档搜索**的**基础文档问答**场景中开启 [Wiki 与本体知识图谱](../best-practices/rag-wiki.md)，适合高并发生产环境。
    -   **企业版** HOT：适合跨部门知识共享和多用户个性化服务。支持[文档级访问控制（ACL）](../best-practices/rag-acl.md)，也支持在上述场景中开启 Wiki 与本体知识图谱。规格费 10 元/知识库/小时起（含 1 RCU），每增加 1 RCU 加 5 元/小时，可配置 1–200 RCU；平台向量存储按索引实际占用（含 ACL 索引）另收 0.0015 元/GB/小时。
    
    详见[知识库计费说明](../../../agent-billing/billing-for-knowledge-base.md#c8e0de82bfjdy)。
    
2.  **填写基础信息**：
    
    | 配置项 | 默认值 | 必填 | 说明 |
    | --- | --- | --- | --- |
    | 知识库名称 | — | 是 | 1–20 个字符，同一业务空间内唯一 |
    | 知识库描述 | — | 是 | 不超过 200 个字符。描述用于指导智能体路由与调用知识库，建议写明收录范围与用途 |
    | 知识库类型 | 文档搜索 | 是 | 可选**文档搜索**、**数据查询**、**图片问答**、**音视频搜索**，创建后不可更改 |
    | 知识库场景 | 基础文档问答 | 是 | 仅**文档搜索**显示，可选**基础文档问答**、**视觉理解**、**极速问答**，创建后不可更改 |
    | 向量存储 | 平台存储 | 是 | **平台存储**（推荐，提供异质引擎互备容灾。标准版和旗舰版已包含平台向量存储费用，企业版按索引占用的存储量[单独计费](../../../agent-billing/billing-for-knowledge-base.md#h-ragbilling-cost)）或 **ADB-PG**（关联自购 AnalyticDB for PostgreSQL 实例，需先授权并选择已开启向量检索优化引擎的实例，实例费用由 ADB-PG 另计）。如需比较这两种存储与应用自行接入的云上或开源向量库，请参见[向量存储与向量数据库选型](../../../application-use-cases/build-rag-application-based-on-local-retrieval.md#vector-storage-selection) |
    | RCU配置 | 1 RCU | 是 | 仅**旗舰版**和**企业版**显示。可选 **1 RCU**、**2 RCU**、**3 RCU** 或**自定义**（1–200 RCU，1 RCU 约支撑 50 QPS） |
    
3.  **配置向量检索**（可选，默认收起）：多数场景保持默认即可；展开**向量检索**可按需调整切片、元数据抽取与向量模型：
    
    | 配置项 | 默认值 | 说明 |
    | --- | --- | --- |
    | 配置切片方式 | 智能切分 | 另可选**按长度切分**、**按页切分**、**按标题切分**、**按照正则切分**、**按照符号切分**。**最大分段长度**默认 `600`（范围 `10–6000`），并可按切片方式配置分段重叠长度或分隔符。视觉理解场景与图片问答类型无需切片。详见[切片与向量化](chunking.md) |
    | Meta信息抽取 | 关 | 仅文件类数据集且非视觉理解、极速问答、图片问答时显示。开启后点击**设置**配置抽取模板（见下方说明）；**仅支持在创建知识库时配置，创建后不可开启或关闭** |
    | Excel表头拼装 | 关 | 仅文档搜索的基础文档问答场景显示。开启后将 Excel 首行表头与每行数据拼装为 `列名：值` 格式；无表头表格请勿开启 |
    | 向量模型 | qwen3.7-text-embedding | 文档与音视频类默认 qwen3.7-text-embedding（另可选 text-embedding-v4 等；自有 ADB-PG 实例暂不支持 text-embedding-v4）；图片问答类使用 qwen3-vl-embedding。创建后不可更改 |
    
    开启 **Meta信息抽取** 时，点击**设置**配置模板：
    
    -   最多添加 5 个字段，字段名需以字母或下划线开头，仅包含字母、数字和下划线（不超过 64 个字符，且不能为 SQL 保留字）。
    -   取值方法支持**常量**（固定值）、**变量**（`file_name` 或 `cat_name`）、**大模型**（按实体描述调用 qwen3.8-flash 抽取，按实际输入/输出 Token 计费，详见[知识库计费说明](../../../agent-billing/billing-for-knowledge-base.md#h-ragbilling-model-meta-extract)）、**正则**（表达式匹配）和**关键词搜索**（匹配英文逗号分隔的预设词）。
    -   **参与检索**控制该字段与取值是否随切片参与召回；**参与模型回复**控制是否传入大模型生成回答。
    -   索引构建完成后，可在文档列表点击对应文档的 **Meta信息** 查看结果（不支持手工编辑）；API 调用时通过 `rag_options.metadata_filter` 配合 `pipeline_ids` 过滤，配置详见[创建知识库并导入](../../../../application-api-reference/rag-api/rag-api-knowledge-base/rag-api-create-index.md#h-ragapi-create-index-metadata)。
    
    > **说明**
    >
    > 在控制台创建或编辑文档搜索类知识库时，可在**向量检索**中选择**排序模型**，并在**费用**面板查看输入单价。新建基础文档问答知识库时，排序模型默认为 qwen3.7-text-rerank。
    >
    > 初步向量检索 TopK 和初步关键词检索 TopK 的取值范围均为 0–200，两者之和必须大于或等于最大召回数量，且不超过 400。最大召回数量在控制台的取值范围为 1–20，通过 API 配置时为 1–200。相似度阈值的取值范围为 0–1。使用检索服务时，在[知识检索](../service/rag-knowledge-retrieval.md)中配置服务级检索参数。
    
4.  **配置 Wiki 与本体知识图谱** 
    
    <a id="h-createkb-wiki"></a>
    
    （可选，仅**旗舰版**或**企业版** + **文档搜索** + **基础文档问答**场景显示）：展开 **Wiki 与本体知识图谱** 并按需开启开关。开启后，系统在一次解析中同时生成主题知识页面（Wiki Page，构建独立索引参与检索召回）与本体知识图谱（用于关系展示，图谱数据不参与检索），按所选抽取模型的输入/输出 Token 独立计费（详见[知识库计费说明](../../../agent-billing/billing-for-knowledge-base.md#h-ragbilling-model-wiki)）。
    
    | 配置项 | 默认值 | 说明 |
    | --- | --- | --- |
    | 抽取模型 | qwen3.8-max | 用于 Wiki 内容提取与生成，可选 qwen3.8-max、qwen3.8-flash、qwen3.7-plus，右侧**费用**面板可查看参考单价 |
    | 提取粒度 | 标准 | 控制每篇文档抽取的实体与概念数量：<br>\- **聚焦**：只抽取文档主角（如简历中的人物与项目），结果最精简，但可能漏掉次要实体。<br>\- **标准**：抽取主角及被详细描述的次要实体与概念，跳过一带而过的通用名词，适合大多数场景。<br>\- **详尽**：抽取所有可识别的命名实体与概念，适合将知识库作为术语表使用 |
    | Wiki 内容生成要求 | 空 | 可选，最多 4000 字。控制摘要、页面和首页的表达重点（例如面向法务审阅优先展示责任主体、时间线和风险提示）；引用、合并与防幻觉规则由系统固定维护 |
    | Wiki 提取重点 | 空 | 可选，最多 4000 字。指定需重点识别的领域实体与概念（例如产品、版本、组织、负责人和关键技术概念），不会替换系统的 JSON 与引用协议 |
    | 更新方式 | 自动更新 | 文档新增或修改后自动重新生成相关 Wiki 内容，始终保持最新，并产生抽取模型 Token 费用 |
    
    首次接入建议先使用**标准**粒度并用少量代表性文档验证生成质量与费用。创建后也可在知识库详情页右上角点击**编辑**开启、修改或关闭 Wiki；修改生成要求、提取重点或粒度后，**需重新解析文档才会更新已有 Page**，保存配置本身不会立即重写历史内容。页面管理与图谱浏览详见 [Wiki 与本体知识图谱](../best-practices/rag-wiki.md)。
    
5.  **选择数据**：先在**选择数据集**中选定目标数据集（或点击右侧**创建数据集**新建；文件解析方式在数据集上传或同步规则中配置，详见[数据集](data-connection.md)），再选择**数据来源**：
    
    | 数据集类型 | 数据来源选项 | 说明 |
    | --- | --- | --- |
    | 文件类（文档搜索 / 图片问答 / 音视频搜索） | **选择文件** | 在抽屉中勾选数据集内已解析的文件，或点击**添加数据**直接上传本地文件（单次最多 50 个，上传文件自动存入数据集并完成解析） |
    | 文件类（文档搜索 / 图片问答 / 音视频搜索） | **选择类目** | 勾选类目（最多 50 个）导入其下全部文件；可按需开启**自动同步知识索引**，类目内文件变更后自动重建索引并产生相应模型调用费用。外部数据源更新后，[分别核对文件和索引](data-sync-guide.md#check-update)。 |
    | 表格与数据库类（数据查询） | **上传数据表** / **选择数据表** | 上传单份 `.xlsx` 或 `.xls` 数据表（≤ 20 MB），或从数据库/表格数据集选择已有数据表，并在下方完成**索引配置** |
    
    从 RDS MySQL 或自建 MySQL 同步数据时，百炼会自动创建事件流，事件流的运行费用由 EventBridge [单独计费](../../../agent-billing/billing-for-knowledge-base.md#h-ragbilling-cost)。
    
    支持的文件格式与单文件大小上限见[文档管理与解析](documents.md#h-ragdoc-formats)和[容量与限制](../reference/rag-knowledge-base-specifications.md)。
    
6.  **完成创建**：点击底部**创建知识库**。系统自动执行解析、切片、向量化与索引构建（开启 Wiki 时异步生成 Wiki Page 与图谱）。知识库状态变为**已就绪**即可用于检索，文档与 Wiki 生成进度可在知识库详情页查看。
    

**同步已有数据表的更新**：如果数据查询知识库使用的是表格数据集中的非 RDS 数据表，在数据集中覆盖上传或增量上传后，还需同步知识库，无需重新发布问答服务。

1.  进入**知识管理**，打开关联该表的知识库详情页。
2.  在目标表的更新时间旁点击同步图标，确认同步数据源的最新数据。上一次导入完成后才会显示该图标。
3.  等待本次导入完成，再用涉及新增或修改数据的问题验证回答。

<a id="api-创建"></a>

<a id="h-createkb-api"></a>

## API 创建

通过[创建知识库并导入](../../../../application-api-reference/rag-api/rag-api-knowledge-base/rag-api-create-index.md)接口，可一步完成知识库创建与数据导入（旗舰版和企业版基础文档问答知识库还可在请求中同时传入 [Wiki 配置参数](../../../../application-api-reference/rag-api/rag-api-knowledge-base/rag-api-create-index.md#h-ragapi-create-index-wiki)）：

<a id="code-block"></a>

```bash
curl -X POST https://{workspace_id}.cn-beijing.maas.aliyuncs.com/api/v1/indices/rag/index/create_v2 \
  -H "Authorization: Bearer $DASHSCOPE_API_KEY" \
  -H "Content-Type: application/json" \
  -d '{
    "name": "my-knowledge-base",
    "description": "my-knowledge-base-description",
    "structureType": "unstructured",
    "sinkType": "BUILT_IN",
    "sourceType": "DATA_CENTER_CATEGORY",
    "embeddingModelName": "qwen3.7-text-embedding",
    "chunkSize": 600,
    "categoryIds": ["cate_xxx"]
  }'
```

> **说明**
>
> 知识库类型、知识库场景、向量存储、向量模型和 Meta 信息抽取模板在创建后不可修改；后续导入新文档时可按批次调整切片策略。完整的配额与限制见[容量与限制](../reference/rag-knowledge-base-specifications.md)。

> **重要**
>
> 知识库创建完成后，可在[文档管理与解析](documents.md)中继续导入文档、查看切片与 Wiki 生成进度。

> **重要**
>
> 要按员工权限检索和问答，请将已开启文件 ACL 的数据集导入企业版知识库，再由业务服务端传入身份标签。详见[企业版知识库 ACL](../best-practices/rag-acl.md)和[ACL 端到端实践](../best-practices/acl-best-practice.md)。
