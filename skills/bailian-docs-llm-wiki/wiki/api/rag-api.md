# rag api

Knowledge API（原 RAG API）是百炼平台提供的基于 DashScope 网关的 HTTP REST 接口，支持以编程方式管理知识库、导入文档、执行语义检索及调用知识问答服务。该 API 采用 API Key 鉴权，统一使用 HTTPS 协议和 JSON 数据格式，适用于需要深度集成知识库能力的开发者场景。

## 核心功能与接口组

Knowledge API 主要包含三组核心接口，分别对应不同的业务路径前缀：

1.  **知识库管理** (`/api/v1/indices/`)：涵盖知识库的 CRUD、文档管理、切片管理及监控数据查询。
2.  **数据导入** (`/api/v1/connector/dash/`)：用于类目管理、文件上传租约申请、文件注册及从 OSS 批量导入数据。
3.  **知识检索与问答** (`/api/v2/apps/knowledge/`)：提供跨库联合语义检索以及基于 SSE [流式输出](../concepts/streaming-output.md)的知识问答服务。

此外，API 还支持 Agent 全生命周期管理，包括创建、发布、更新及复制 Knowledge Agent 实例。详细接口清单可参考 [Knowledge（原RAG） API 概览](../../raw/application-api-reference/rag-api/rag-api-overview.md)。

## 关键参数与请求规范

### 服务地址与鉴权
所有接口通过统一的 Base URL 访问，格式为 `https://{workspace_id}.cn-beijing.maas.aliyuncs.com`，其中 `{workspace_id}` 为业务空间 ID。鉴权方式为在 Header 中携带 API Key：

```text
Authorization: Bearer <API-Key>
Content-Type: application/json
```

API Key 需在百炼控制台获取，具体获取与安全建议详见 [认证](../../raw/application-api-reference/rag-api/rag-api-authentication.md)。

### 分页参数差异
不同接口的分页参数命名和传递位置存在显著差异，开发时需特别注意：

| 适用接口 | 方法 | 页码参数 | 每页条数 | 传参位置 |
| :--- | :--- | :--- | :--- | :--- |
| 查询知识库列表 | GET | `page_number` | `page_size` | Query String |
| 查询文档列表 | GET | `page_number` | `page_size` | Query String |
| 查询切片列表 | POST | `pageNum` | `pageSize` | Request Body |
| 查询文件详情列表 | POST | `pageNumber` | `pageSize` | Request Body |

> **注意**：查询知识库列表的分页参数必须通过 query string 传递（`page_number`），若错误地放在请求体中，服务端将忽略并按默认值返回。

### 响应结构
成功响应包含 `code: "Success"` 和 `data` 字段；失败响应包含具体的错误码和消息。排查问题时，务必记录响应中的 `request_id` 以便技术支持定位。

## 限流策略

为保障服务稳定性，各接口设有严格的 QPS 限制。超出限制时返回 HTTP `429 Too Many Requests`。

*   **知识库管理接口**：多数写操作（如创建、删除、更新）QPS 上限为 10，检索接口高达 2,000 QPS，而监控数据查询仅为 1 QPS。
*   **数据导入接口**：文件操作类接口通常为 5-10 QPS，数据集新增等低频操作为 2 QPS。
*   **知识检索与问答**：按实例绑定的知识库并发能力限流。标准版知识库固定为 1 QPS（表现为每 10 秒最多 10 次请求），旗舰版则根据配置的 RCU 数量计算（1 RCU = 50 QPS）。若实例绑定多个知识库，取最低并发能力。

完整的限流规则表及超限处理建议请参见 [限流](../../raw/application-api-reference/rag-api/rag-api-rate-limits.md)。

## 错误处理与重试

API 返回统一的错误结构，常见 HTTP 状态码包括 400（参数错误）、401（鉴权失败）、404（资源不存在）、429（限流）和 5xx（服务异常）。

*   **重试策略**：对于 429 限流和 5xx 服务端错误，建议采用指数退避策略（如 1s → 2s → 4s）进行重试。4xx 错误（除限流外）通常不建议自动重试，需修正请求参数。
*   **Wiki 相关错误**：开启 Wiki 功能的旗舰版知识库有特定的错误码体系（如 `Index.WikiNotEnabled`, `Index.WikiPageVersionConflict`），且需注意请求字段使用 camelCase 而错误信息中可能映射为 snake_case。

更多错误码定义及排错指南请参考 [Knowledge（原RAG） API 错误码](../../raw/application-api-reference/rag-api/rag-api-errors.md)。

## 来源文档

- [Knowledge API（原RAG API）](../../raw/application-api-reference/rag-api.md) · [官网](https://help.aliyun.com/zh/model-studio/rag-api)
- [Knowledge（原RAG） API 概览](../../raw/application-api-reference/rag-api/rag-api-overview.md) · [官网](https://help.aliyun.com/zh/model-studio/rag-api-overview)
- [认证](../../raw/application-api-reference/rag-api/rag-api-authentication.md) · [官网](https://help.aliyun.com/zh/model-studio/rag-api-authentication)
- [Knowledge（原RAG） API 错误码](../../raw/application-api-reference/rag-api/rag-api-errors.md) · [官网](https://help.aliyun.com/zh/model-studio/rag-api-errors)
- [限流](../../raw/application-api-reference/rag-api/rag-api-rate-limits.md) · [官网](https://help.aliyun.com/zh/model-studio/rag-api-rate-limits)


