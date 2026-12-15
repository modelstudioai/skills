# rag api

Knowledge API（原 RAG API）是百炼平台提供的基于 DashScope 网关的 HTTP REST 接口，支持以编程方式管理知识库、导入文档、执行语义检索及调用知识问答服务。该 API 采用 API Key 鉴权，与阿里云 OpenAPI 在调用方式和凭证上有所区别，适用于需要直接集成检索增强生成能力的开发者场景。

## 核心功能与服务地址

Knowledge API 主要包含三组接口，分别对应不同的业务场景：
*   **知识库管理**（路径前缀 `/api/v1/indices/`）：涵盖知识库 CRUD、文档管理、切片管理及基础检索。
*   **数据导入**（路径前缀 `/api/v1/connector/dash/`）：用于类目管理、文件上传及数据集配置。
*   **知识问答**（路径前缀 `/api/v2/apps/knowledge/`）：提供基于知识库的 SSE 流式问答服务。

所有接口统一使用 HTTPS 协议，请求体和响应体均为 JSON 格式。服务地址（Base URL）格式为 `https://{workspace_id}.cn-beijing.maas.aliyuncs.com`，其中 `{workspace_id}` 需在控制台获取 [Knowledge（原RAG） API 概览](../../raw/application-api-reference/rag-api/rag-api-overview.md)。

> **注意**：百炼平台同时提供“阿里云 OpenAPI”（如 `CreateIndex`），其使用 AccessKey 鉴权并通过 SDK 调用。若需通过 HTTP REST 接口直接调用，请务必使用本文档描述的 Knowledge API（DashScope 网关）。

## 认证与安全

调用 API 时，必须在请求头中携带有效的 API Key。

*   **Header 格式**：`Authorization: Bearer <API-Key>`
*   **获取方式**：登录百炼控制台，进入 API Key 页面创建或复制密钥。
*   **权限说明**：主账号可直接调用；RAM 子账号需具备 `AliyunBailianDataFullAccess` 权限并加入目标业务空间。

建议将 API Key 存储在环境变量中，避免硬编码在代码仓库里，并按应用拆分密钥以便追踪和撤销 [认证](../../raw/application-api-reference/rag-api/rag-api-authentication.md)。

## 关键参数与分页规范

不同接口的参数命名和传参位置存在差异，开发时需特别注意分页参数的处理：

| 适用接口 | 方法 | 页码参数 | 每页条数 | 传参位置 |
| :--- | :--- | :--- | :--- | :--- |
| 查询知识库列表 | GET | `page_number` | `page_size` | Query String |
| 查询文档列表 | GET | `page_number` | `page_size` | Query String |
| 查询切片列表 | POST | `pageNum` | `pageSize` | Request Body |
| 查询文件详情列表 | POST | `pageNumber` | `pageSize` | Request Body |

> **注意**：部分 GET 接口（如查询知识库列表）的分页参数必须通过 Query String 传递。若错误地放入 Request Body，服务端将忽略这些参数并返回默认值。此外，Wiki 相关接口的请求字段通常使用 camelCase（如 `wikiAutoUpdate`），但错误信息中的字段名可能显示为 snake_case，需注意映射关系 [Knowledge（原RAG） API 错误码](../../raw/application-api-reference/rag-api/rag-api-errors.md)。

## 限流策略

为保障服务稳定性，各接口设有 QPS 限制。超出限制时返回 HTTP `429 Too Many Requests`。

*   **知识库管理接口**：多数写操作（创建、更新、删除）QPS 上限为 10-20，检索接口高达 2,000 QPS。监控数据接口仅允许 1 QPS。
*   **数据导入接口**：文件操作类通常为 5-10 QPS，新增数据集等低频操作为 2 QPS。
*   **知识检索与问答**：按实例绑定的知识库并发能力限流。标准版固定为 1 QPS（表现为每 10 秒最多 10 次请求），旗舰版根据配置的 RCU 计算（1 RCU = 50 QPS）。若绑定多个知识库，取最低并发能力 [限流](../../raw/application-api-reference/rag-api/rag-api-rate-limits.md)。

**重试建议**：遇到 429 错误时，应采用指数退避策略（如 1s → 2s → 4s）进行重试。对于 5xx 服务端错误，同样建议退避重试，持续失败时请携带 `request_id` 联系技术支持。

## 来源文档

- [Knowledge API（原RAG API）](../../raw/application-api-reference/rag-api.md) · [官网](https://help.aliyun.com/zh/model-studio/rag-api)
- [Knowledge（原RAG） API 概览](../../raw/application-api-reference/rag-api/rag-api-overview.md) · [官网](https://help.aliyun.com/zh/model-studio/rag-api-overview)
- [认证](../../raw/application-api-reference/rag-api/rag-api-authentication.md) · [官网](https://help.aliyun.com/zh/model-studio/rag-api-authentication)
- [Knowledge（原RAG） API 错误码](../../raw/application-api-reference/rag-api/rag-api-errors.md) · [官网](https://help.aliyun.com/zh/model-studio/rag-api-errors)
- [限流](../../raw/application-api-reference/rag-api/rag-api-rate-limits.md) · [官网](https://help.aliyun.com/zh/model-studio/rag-api-rate-limits)


