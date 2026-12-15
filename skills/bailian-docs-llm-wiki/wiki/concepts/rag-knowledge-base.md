# 检索增强生成 (RAG) 与知识库

检索增强生成（RAG）是百炼平台提供的核心知识服务能力，通过结合私有数据源与大模型推理，实现基于事实的精准问答。在百炼中，该能力以“Agent Context Knowledge Base”（原 RAG API/服务）的形式存在，提供从数据接入、向量化索引到多路召回及流式生成的一体化解决方案。

## 百炼平台中的应用场景

开发者可根据业务需求，通过以下三种主要方式集成 RAG 能力：

1.  **低代码应用构建**
    *   在百炼控制台创建智能体或工作流时，直接绑定知识库。
    *   适用于快速搭建网站 AI 助手、企业微信/钉钉机器人或微信公众号客服。
    *   支持配置“必定调用”策略，确保回答优先参考知识库内容。

2.  **API 编程集成**
    *   使用 **Knowledge API**（DashScope 网关 HTTP REST 接口）进行细粒度控制。
    *   分为三组接口：
        *   `/api/v1/indices/`：知识库 CRUD、文档管理、基础检索。
        *   `/api/v1/connector/dash/`：数据导入、文件上传、类目管理。
        *   `/api/v2/apps/knowledge/`：基于知识库的 SSE 流式问答服务。
    *   适用于需要自定义前端交互或后端逻辑的场景。

3.  **框架深度集成**
    *   **LlamaIndex (Python)**：通过 `DashScopeCloudIndex` 和 `DashScopeCloudRetriever` 组件，一键将本地文件上传至云端并构建索引，支持混合检索与重排序。
    *   **Spring AI Alibaba (Java)**：通过标准化适配器调用百炼大模型应用及知识库检索服务。
    *   **MCP Server**：支持 Claude Code、Qoder 等 AI 编码助手直接调用知识库工具。

## 关键参数与配置

### 1. 知识库类型选择
根据数据类型选择合适的知识库模式，不同版本功能有所差异：

| 类型 | 适用数据 | 检索方式 | 典型场景 |
| :--- | :--- | :--- | :--- |
| **文档搜索** | PDF, Word, MD, HTML, Excel | 向量 + 关键词混合 | 产品手册、内部 Wiki |
| **数据查询** | CSV, Excel, RDS 表格 | NL2SQL (自然语言转 SQL) | 订单分析、库存报表 |
| **图片问答** | 商品图, 设计稿 | 多模态 Embedding | 以图搜图、视觉问答 |
| **音视频搜索** | 会议录屏, 培训课程 | 语音转文本 + 片段定位 | 视频内容检索 |

> **注意**：**Wiki 能力**（本体知识图谱）仅旗舰版文档知识库支持；标准版不包含此功能。

### 2. 切片与向量化策略
*   **切片方式**：创建后不可更改。FAQ 推荐“按长度切分”（~256 token），长报告推荐“智能切分”（~2048 token）。
*   **最大分段长度**：默认 600 token，范围 10–6000。
*   **向量模型**：默认 `qwen3.7-text-embedding`，可选 `text-embedding-v4`。维度建议：通用场景 1024 维，高精度 1536/2048 维。

### 3. 检索与生成优化
*   **Top-K**：返回切片数量，常用值 3–10，最大 20。
*   **相似度阈值**：0.01–1.0，用于过滤低相关性结果。
*   **混排模型 (Rerank)**：推荐 `qwen3.7-text-rerank` 或 `qwen3-rerank`，对多路召回结果二次排序以提升精度。
*   **Query 改写**：开启后可自动优化用户输入，提升多轮对话检索准确率。
*   **Prompt 模板**：最多 50,000 字符，用于指导回答风格、拒答机制及引用标注。

## 开发者注意事项

### 认证与鉴权
*   **Knowledge API**：使用 DashScope 网关，Header 需携带 `Authorization: Bearer <API-Key>`。
*   **阿里云 OpenAPI**：如 `CreateIndex`，使用 AccessKey 鉴权并通过 SDK 调用。两者凭证体系不同，请勿混用。
*   **权限**：RAM 子账号需具备 `AliyunBailianDataFullAccess` 权限并加入目标业务空间。

### 限流与重试
*   **QPS 限制**：
    *   写操作（创建/更新）：10–20 QPS。
    *   检索接口：高达 2,000 QPS。
    *   知识问答：标准版固定 1 QPS；旗舰版按 RCU 计算（1 RCU = 50 QPS）。
*   **错误处理**：遇到 `429 Too Many Requests` 时，务必采用**指数退避策略**（1s → 2s → 4s）重试。持续失败请记录 `request_id` 联系技术支持。

### 分页参数规范
不同接口的分页参数命名和位置存在差异，易导致请求无效：
*   **GET 接口**（如查询知识库列表）：参数 `page_number`, `page_size` 必须放在 **Query String**。
*   **POST 接口**（如查询切片列表）：参数 `pageNum`, `pageSize` 通常放在 **Request Body**。
*   **字段命名**：请求字段多为 camelCase（如 `wikiAutoUpdate`），但部分错误信息可能显示为 snake_case，需注意映射。

### 容量与地域限制
*   **文件上传**：单次最多 50 个文件；单文档 ≤ 150 MB 或 1000 页；单图片 ≤ 20 MB。
*   **知识库规模**：单库最多 100,000 篇文档。
*   **地域**：中国站仅支持**华北2（北京）**；国际站仅支持**新加坡**。

## 关联主题页

- [rag api](../api/rag-api.md)
- [agent context knowledge base](../guides/agent-context-knowledge-base.md)
- [application use cases](../guides/application-use-cases.md)
- [model experience embedding rerank model](../guides/model-experience-embedding-rerank-model.md)
- [frameworks](../api/frameworks.md)


