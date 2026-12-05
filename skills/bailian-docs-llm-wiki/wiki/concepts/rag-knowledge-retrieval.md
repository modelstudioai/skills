# RAG 知识检索增强

RAG（Retrieval-Augmented Generation，检索增强生成）是百炼平台将私有文档转化为可检索知识库、并在模型推理时按语义召回相关片段注入上下文的能力，用于让大模型基于企业自有资料作答而非仅依赖参数化知识。在百炼中该能力现称 **Knowledge（原 RAG）**，是 Agent 上下文四大模块之一，旧代码与旧文档中的 "RAG" 命名仍在使用。

## 能力定位

RAG 解决的是"查什么"的问题，与其他上下文模块职责互补：

| 模块 | 职责 | 数据特性 |
|------|------|----------|
| Knowledge（原 RAG） | 静态知识语义召回 | 快照式，源文件更新需重新入库 |
| Memory | 跨会话用户偏好与长期记忆 | 动态累积 |
| Connector | 运行时对接外部 API / 数据源 | 实时 |
| ParseX | 非结构化文件解析与字段抽取 | 入库前置环节 |

典型链路为：**ParseX 解析 → 切片 → Embedding 向量化 → 向量库存储 → 检索召回 → Rerank 精排 → 注入 prompt → 模型生成**。实时性要求高的场景应改用 Connector，不要指望知识库自动同步源文件。

需要注意作用层级：上下文能力作用于**智能体应用（Agent）**层。直接调用裸模型 API 时，平台不会自动注入检索结果，需自行完成召回并拼装 prompt。

## 平台内的使用场景

### 1. 控制台配置（零代码）

在智能体应用中挂载知识库即可生效。新版智能体（Agent 2.0）需先创建**知识检索服务**并发布，再在应用的「知识库 → 检索策略」中关联；旧版入口（`bailian-legacy.console.aliyun.com`）则直接在应用中打开知识库开关添加知识库。两套路径不可混用。

可配置项包括文件处理方式（全文引用 / 切片检索 / 自定义处理）、知识调用方式（如「必定调用」）、单文档相似度阈值与权重。网站助手、企业微信、微信公众号、钉钉机器人等渠道方案均复用这一结构：百炼应用挂载知识库 + AppFlow 连接流 + 渠道侧配置。

### 2. Knowledge API（原 RAG API）

通过 DashScope 网关的 HTTP REST 接口编程管理，Base URL 为 `https://{workspace_id}.cn-beijing.maas.aliyuncs.com`，鉴权用 `Authorization: Bearer <API-Key>`。

| 接口组 | 路径前缀 | 用途 |
|--------|----------|------|
| 知识库管理 | `/api/v1/indices/` | 知识库 CRUD、文档/切片管理、检索 |
| 数据导入 | `/api/v1/connector/dash/` | 类目、文件上传、数据集 |
| 知识问答 | `/api/v2/apps/knowledge/` | 知识问答（SSE 流式） |
| Agent 管理 | `/api/v1/indices/rag/app/` | Agent 生命周期 |

创建并导入一步完成：`POST /rag/index/create_v2`，返回 `data.pipelineId`（知识库 ID）与 `data.ingestionId`（任务 ID）。支持非结构化（document / image / multimedia）与结构化（table）类型。

文件上传为三步流程：`applyFileUploadLease` 申请租约 → PUT 上传到 OSS 预签名 URL → `addFile` 注册到数据中心。

### 3. 阿里云 OpenAPI（bailian 2023-12-29）

与 Knowledge API 是**两套独立体系**，鉴权与协议不同：使用 AccessKey + ROA 签名，接入点为 `bailian.cn-beijing.aliyuncs.com`（北京）或 `bailian.ap-southeast-1.aliyuncs.com`（新加坡），推荐用官方 SDK 而非自行实现签名。RAM 用户需授予 `AliyunBailianDataFullAccess`（只读接口可用 `AliyunBailianDataReadOnlyAccess`）并加入目标业务空间。所有路径含 `WorkspaceId`，当前无枚举业务空间的 API，需在控制台获取。

### 4. 框架集成

**LlamaIndex（Python ≥3.9, ≤3.12）**——托管知识库路线：

```bash
pip install llama-index-core llama-index-llms-dashscope llama-index-indices-managed-dashscope
```

配合 `DashScopeParse` 在线解析、`DashScopeCloudIndex` / `DashScopeCloudRetriever` 完成云端建库与检索重排；通过 `DASHSCOPE_WORKSPACE_ID` 指定业务空间（默认空间留空），使用前需在控制台开通知识库服务。

本地路线则用 `DashScopeEmbedding` + `VectorStoreIndex.from_documents()` 自建索引，检索在本地、生成调用千问 API，常配 Gradio 做界面。

**Spring AI Alibaba（JDK ≥17）**——Java 侧提供百炼应用调用、知识库检索与 RAG 问答封装。

### 5. 向量与排序模型

RAG 链路的召回质量取决于 Embedding 与 Rerank 选型：

- **文本向量**：qwen3.7-text-embedding（可选 2560/2048/1536/**1024**/768/512/256 维，单行 128K token）、text-embedding-v4/v3（最高 1024 起，v4 支持 2048）、v1/v2（固定 1536）。大批量离线向量化用 `text-embedding-async-v2`（单次 10 万行）。
- **多模态向量**：文本/图片/视频映射到同一语义空间，支撑跨模态检索。
- **Rerank**：对召回候选按 query 相关性二次精排，是提升准确率的关键环节。

## 关键参数

### 检索侧

| 参数 | 说明 |
|------|------|
| 知识库 ID | 绑定目标知识库（API 中为 `pipelineId`） |
| 召回条数 top-k | 越大参考信息越多，噪声与 token 成本同步上升 |
| 相似度阈值 | 剔除低于阈值的片段，`0` 表示不剔除 |
| 是否开启重排 | 启用 Rerank 及重排序阈值 |
| 知识调用方式 | 如「必定调用」，控制是否强制走检索 |

建议在应用配置中**显式固定 top-k 与阈值**，避免默认值变更导致召回结果漂移；上线前用固定问题集回归召回质量并记录参数版本。

### 建库侧

`structureType`（结构化类型）、`sinkType`（向量存储）、`sourceType`（导入模式）、`embeddingModelName`（嵌入模型）。切片内容长度限制 10–6000 字符，删除切片单次最多 10 个；新增切片支持 document/table/image，不支持 multimedia。

### 解析侧

`DashScopeParse` 智能解析仅覆盖 `.doc/.docx/.pdf`，其余格式原样上传不解析；单文件 ≤100 MB 且 ≤1000 页，一次最多 200 个文件。关键参数 `result_type`（默认 `ResultType.DASHSCOPE_DOCMIND`）、`num_workers`（默认 4）。

### 生成侧

模型选择（qwen-max 效果优先 / qwen-plus 均衡 / flash 系列速度成本优先）、温度、最大回复长度、携带上下文轮数（设为 1 即不参考历史）。

## 计费要点

知识库自 **2026-01-04** 起正式计费，总费用 = **规格费用 + 模型调用费用**：

| 规格 | 最高并发 | 存储上限 | 单价 |
|------|----------|----------|------|
| 标准版 | 1 QPS（固定） | ≤100 GB | 0.03 元/知识库/小时 |
| 旗舰版 | 50–10,000 QPS（1–200 RCU） | ≤9,999 GB | 0.2 元/RCU/小时 |

1 RCU ≈ 50 QPS。规格费按运行时长小时出账，与实际调用量无关——闲置知识库同样产生费用。此外，召回片段占用输入 token，top-k 越大模型调用成本越高，需在效果与开销间权衡。

## 常见坑

- **参数命名不一致**：Knowledge API 中查询文件详情用 camelCase（`indexId`、`pageNumber`），删除文档用 snake_case（`index_id`、`doc_ids`）；创建接口传 `docIds` 但报错信息显示 `file_ids`；更新知识库用 `id`、删除用 `index_id`；上传相关接口类目参数为 `category`，而 `listFile` / `addFilesFromAuthorizedOss` 用 `categoryId`。混用会直接校验失败，务必逐接口对照文档。
- **向量维度跨地域差异**：`dimensions` 取值随模型和地域变化（256

## 关联主题页

- [rag api](../api/rag-api.md)
- [agent context](../guides/agent-context.md)
- [vector and sort](../api/vector-and-sort.md)
- [frameworks](../api/frameworks.md)
- [application use cases](../guides/application-use-cases.md)
- [use cases](../guides/use-cases.md)
- [application component api reference](../api/application-component-api-reference.md)
- [get started with agents](../guides/get-started-with-agents.md)
- [agent billing](../guides/agent-billing.md)



