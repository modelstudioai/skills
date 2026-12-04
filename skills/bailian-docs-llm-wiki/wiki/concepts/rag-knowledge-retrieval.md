# RAG 检索增强生成

RAG（Retrieval-Augmented Generation，检索增强生成）是一种将外部知识检索与大模型生成相结合的技术范式：先从知识库中召回与用户问题相关的文档片段，再将其作为上下文注入大模型，使回答基于私域事实而非仅依赖模型参数记忆。在百炼平台中，RAG 是构建知识问答、智能客服和领域 Agent 的核心能力，覆盖从文档导入、向量化、检索到生成的完整链路。

> **命名说明**：百炼平台已将 RAG 相关模块统一更名为 **Knowledge**。API 层面原 "RAG API" 现称 "Knowledge API"（部分路径仍保留 `rag-api`），Agent 上下文中原 "RAG" 模块现称 "Knowledge（原 RAG）"。开发时以最新文档为准。

---

## 核心流程

```
文档上传 → 解析 & 切片 → 向量化（Embedding）→ 存入知识库
                                                    ↓
用户 Query → 向量检索 → Rerank 精排 → Top-K 片段 → LLM 生成回答
```

1. **离线索引阶段**：将文档解析为结构化切片（Chunk），通过 Embedding 模型转为向量并写入知识库。
2. **在线检索阶段**：用户发起查询后，系统将 query 向量化，在知识库中做语义检索，可选经 Rerank 模型二次精排，取 Top-K 结果拼入 Prompt 交由 LLM 生成最终回答。

---

## 在百炼平台中的使用场景

### 1. 云端知识库 + 智能体应用（零代码 / 低代码）

通过百炼控制台创建知识库并关联智能体，适用于网站 AI 助手、企业微信 / 钉钉 / 微信公众号客服等渠道集成。

- **新版智能体（Agent 2.0）**：需先创建并发布「知识检索服务」，再在应用中关联该服务。
- **旧版智能体**：直接在应用配置中添加知识库，设置调用方式为「必定调用」。
- 支持格式：pdf、docx、txt、md、pptx、xlsx 等，单文档最大 100 MB / 1000 页。
- 解析耗时通常 1~6 分钟，完成后即可检索。

### 2. Knowledge API（编程式全流程管理）

通过 Knowledge API（原 RAG API）以代码方式完成知识库全生命周期管理：

| 步骤 | 接口模块 | 说明 |
|------|----------|------|
| 创建知识库 | 知识库管理 | 初始化知识库实例 |
| 导入数据 | 数据导入 / 文档管理 | 异步过程，需轮询同步任务状态 |
| 管理切片 | 切片管理 | 可选，精细控制检索粒度 |
| 检索与问答 | 知识检索与问答 | 传入 query，获取基于知识库的回答 |
| Agent 绑定 | Agent 管理 | 将知识库挂载到 Agent 实现对话编排 |

认证方式：所有请求携带 API Key 或 Access Token。注意知识库 → 文档 → 切片存在层级依赖，删除上层资源会级联影响下层数据。

### 3. 应用组件 OpenAPI（Retrieve 接口）

产品代码 `bailian/2023-12-29` 提供的 Retrieve API 用于程序化检索知识库，采用阿里云 AccessKey ROA 签名认证，推荐通过官方 SDK 调用。

- 接入点：`bailian.cn-beijing.aliyuncs.com`（华北2）/ `bailian.ap-southeast-1.aliyuncs.com`（新加坡）。
- RAM 授权：需授予 `AliyunBailianDataFullAccess` 或 `AliyunBailianDataReadOnlyAccess`，并将 RAM 用户加入目标业务空间。
- **注意**：此接口与 Spring AI Alibaba 框架使用的 DashScope Pipeline Retrieve 路径不同，请求语法不可混用。

### 4. 框架集成（LlamaIndex / Spring AI Alibaba）

**LlamaIndex（Python）** 提供完整的 RAG 组件链：

| 组件 | pip 包 | 职责 |
|------|--------|------|
| DashScopeParse | `llama-index-readers-dashscope` | 文档解析 |
| DashScope JsonNodeParser | `llama-index-node-parser-dashscope` | 文档切分 |
| DashScopeEmbedding | `llama-index-embeddings-dashscope` | 文本向量化 |
| DashScopeRerank | `llama-index-postprocessor-dashscope-rerank` | 检索结果重排序 |
| DashScopeCloudIndex | `llama-index-indices-managed-dashscope` | 云端知识库管理与检索 |
| DashScope LLM | `llama-index-llms-dashscope` | 生成回答 |

环境要求：Python 3.9~3.12，配置 `DASHSCOPE_API_KEY`；使用云端知识库还需 `DASHSCOPE_WORKSPACE_ID`。

**Spring AI Alibaba（Java）** 同样支持调用百炼 Embedding、Rerank 和云端知识库检索能力，适合 Java 技术栈团队。

### 5. 本地 RAG 应用（数据不出域）

基于 Python + Gradio + 通义千问 API 构建本地知识库，文档存储和检索均在本地完成，仅 LLM 推理调用云端。支持临时文件和持久化知识库两种模式，可选模型包括 qwen-max、qwen-plus、qwen3.5-flash。

### 6. Agent 上下文中的 Knowledge 模块

在 Agent 服务架构中，RAG / Knowledge 作为上下文四模块之一（Knowledge、Memory、Connector、ParseX），为 Agent 提供静态知识检索能力。各模块独立计费和管理，按需开通。Knowledge 侧重文档级事实检索，Memory 侧重跨会话动态状态留存，二者不可互相替代。

---

## 关键参数与配置

### Embedding 模型选型

| 模型 | 默认维度 | 最大 Token | 特点 |
|------|----------|-----------|------|
| text-embedding-v3 | 1024 | 8,192 | CMTEB Retrieval 73.23，推荐首选 |
| text-embedding-v4 | 1024 | 8,192 | Qwen3 系列，100+ 语种含编程语言 |
| qwen3.7-text-embedding | 1024 | 128,000 | 长文档场景，201 种语言 |
| text-embedding-v2 | 1536（固定） | 2,048 | 兼容旧项目 |

- `dimensions` 参数可缩减输出维度（v3/v4/qwen3.7 支持），降低存储成本但可能损失精度。
- Batch 异步接口价格为同步的 50%，适合大规模离线索引。

### Rerank 模型选型

| 模型 | 最大文档数 | 单条最大 Token | 说明 |
|------|-----------|---------------|------|
| qwen3-rerank | 500 | 4,000 | 推荐，100+ 语种 |
| qwen3.7-text-rerank | 500 | 30,000 | 长文档精排，201 种语言 |
| gte-rerank-v2 | 500 | 4,000 | 将于 2026-05-30 下线，建议迁移至 qwen3-rerank |

Rerank 对初次召回结果做二次精排，显著提升 Top-K 准确率，建议在 RAG 管线中默认启用。

### RAG 调优参数（本地应用 / 控制台可配）

| 参数 | 作用 | 调优方向 |
|------|------|----------|
| Temperature | 控制生成随机性 | 知识问答场景建议偏低（如 0.1~0.3），减少幻觉 |
| Top-K | 检索返回片段数 | 增大可提升召回率，但会增加 Token 消耗和噪声 |
| Chunk Size | 切片粒度 | 较小切片提升精确匹配，较大切片保留上下文完整性 |
| Rerank 开关 | 是否启用精排 | 建议开启，尤其知识库规模较大时效果明显 |

### 凭证与环境变量

| 变量 | 用途 |
|------|------|
| `DASHSCOPE_API_KEY` | 模型调用与 Knowledge API 认证 |
| `DASHSCOPE_WORKSPACE_ID` | 云端知识库所属业务空间（形如 `llm-xxxxxxxx`） |
| 阿里云 AccessKey | 应用组件 OpenAPI（Retrieve 等）签名认证 |

---

## 注意事项

- **异步导入**：数据导入为异步过程，务必通过同步任务接口轮询状态，不要假设导入即时完成。
- **限流**：Knowledge API 和应用组件 API 均设有请求频率限制，建议客户端实现重试与降级逻辑。
- **命名迁移**：遇到 RAG / Knowledge 命名不一致时，以最新子文档为准，避免使用已废弃端点。
- **模型下线**：gte-rerank 将于 2026-05

## 关联主题页

- [rag api](../api/rag-api.md)
- [vector and sort](../api/vector-and-sort.md)
- [frameworks](../api/frameworks.md)
- [agent context](../guides/agent-context.md)
- [application use cases](../guides/application-use-cases.md)
- [application component api reference](../api/application-component-api-reference.md)
- [use cases](../guides/use-cases.md)
- [get started with agents](../guides/get-started-with-agents.md)


