# rag api

Knowledge API（原 RAG API）是百炼平台提供的知识库编程接口，支持通过 HTTP REST 方式管理知识库、导入文档、执行语义检索及调用知识问答服务。所有接口通过 DashScope 网关统一提供服务，使用 API Key 鉴权，适用于需要将知识库能力集成到自有业务系统的开发者。

## 功能概览

Knowledge API 包含以下核心功能模块：

| 模块 | 说明 |
|------|------|
| **知识库管理** | 创建、查询、更新、删除知识库，获取监控数据 |
| **文档管理** | 查询文档列表与详情、删除文档 |
| **切片管理** | 新增、查询、更新、删除切片（单次最多删除 10 个） |
| **同步任务** | 提交导入任务、查询任务状态 |
| **数据导入** | 类目管理、文件上传（租约→OSS→注册）、OSS 批量导入、数据集配置 |
| **知识检索与问答** | 跨知识库联合语义检索、SSE 流式知识问答 |
| **Agent 管理** | Agent 实例的创建、发布、复制、删除等全生命周期管理 |
| **Wiki 生成与管理** | Wiki 自动生成、页面 CRUD、版本回滚（仅旗舰版知识库） |

完整接口清单参见 [Knowledge（原RAG） API 概览](../../raw/application-api-reference/rag-api/rag-api-overview.md)。

## 服务地址与协议

### Base URL

```text
https://{workspace_id}.cn-beijing.maas.aliyuncs.com
```

`{workspace_id}` 为业务空间 ID（格式 `llm-xxxxxxxxxxxx`），在控制台「业务空间管理」页面查看。

### 路径前缀

| 接口组 | 路径前缀 |
|--------|----------|
| 知识库管理 | `/api/v1/indices/` |
| 数据导入 | `/api/v1/connector/dash/` |
| 知识问答 | `/api/v2/apps/knowledge/` |

### 协议约定

- 仅支持 **HTTPS**，不支持 HTTP。
- 请求体和响应体均为 **JSON**（UTF-8）。
- 大部分接口使用 `POST`；少数查询接口（查询知识库列表、查询文档列表、查询导入任务状态）使用 `GET` + query string。

## 认证

采用 API Key 鉴权，每个请求携带 `Authorization` Header：

```bash
curl "$BASE_URL/api/v1/indices/rag/index/list?page_number=1&page_size=10" \
  -H "Authorization: Bearer $BAILIAN_API_KEY"
```

API Key 在[百炼控制台 API Key 页](https://bailian.console.aliyun.com/?tab=model#/api-key)创建或获取。详细权限说明与安全建议参见 [认证](../../raw/application-api-reference/rag-api/rag-api-authentication.md)。

**权限要求：**
- 主账号可直接调用所有接口。
- RAM 子账号需具备 `AliyunBailianDataFullAccess` 权限并加入目标业务空间。

> **注意**：API Key 具有账号级权限，务必通过环境变量存储，不要提交到代码仓库。建议按应用拆分 Key 并定期轮转。

## 关键参数与分页

### 通用请求头

| Header | 必填 | 值 |
|--------|------|----|
| `Authorization` | 是 | `Bearer <API-Key>` |
| `Content-Type` | 是（POST） | `application/json` |

### 分页参数差异

不同接口的分页参数命名和传参位置不一致，开发时需特别注意：

| 接口 | 方法 | 页码参数 | 每页条数 | 传参位置 |
|------|------|----------|----------|----------|
| 查询知识库列表 | GET | `page_number` | `page_size` | Query String |
| 查询文档列表 | GET | `page_number` | `page_size` | Query String |
| 查询切片列表 | POST | `pageNum` | `pageSize` | Request Body |
| 查询文件详情列表 | POST | `pageNumber` | `pageSize` | Request Body |

> **注意**：查询知识库列表的分页参数必须通过 query string 传递（`page_number` 而非 `page_num`）；放在请求体中会被忽略并按默认值返回。

### 检索过滤

检索接口的 `search_filters` 支持通过 `_operator` 和嵌套 `_conditions` 表达同一字段的多个 OR 条件。

## 限流规则

各接口设有 QPS 限制，超出时返回 HTTP `429`。主要限额如下：

| 接口类别 | 典型 QPS |
|----------|----------|
| 检索 (`/rag/index/retrieve`) | 2,000 |
| 知识库 CRUD / 文档管理 / 切片管理 | 10~15 |
| 数据导入（类目、文件操作） | 2~10 |
| 监控数据 | 1 |

**知识检索与问答**按实例绑定知识库的最低并发能力限流：
- 标准版知识库：1 QPS（每 10 秒最多 10 次请求）
- 旗舰版知识库：1 RCU = 50 QPS

实例绑定多个知识库时取最低值。例如同时绑定标准版和旗舰版，按标准版限流。

完整限流表参见 [限流](../../raw/application-api-reference/rag-api/rag-api-rate-limits.md)。

## 错误处理与重试

### 通用响应结构

成功响应包含 `"code": "Success"` 和 `"success": true`；失败响应包含具体错误码和 `message`。每个响应均带 `request_id`，排障时需提供该 ID。

> **注意**：概览文档中的错误响应结构（顶层 `code`/`status_code`/`message`）与错误码文档中的结构（嵌套 `error.code`/`error.message`）存在差异，实际以接口返回为准。建议同时兼容两种格式进行解析。

### 常见错误码

| code | HTTP | 含义 |
|------|------|------|
| `INVALID_PARAMETER` | 400 | 参数缺失或格式错误 |
| `UNAUTHORIZED` | 401 | API Key 无效 |
| `KB_NOT_FOUND` | 404 | 知识库不存在 |
| `KB_NAME_CONFLICT` | 409 | 知识库名称重复 |
| `RATE_LIMITED` | 429 | 触发限流 |
| `RETRIEVAL_TIMEOUT` | 504 | 检索超时，建议降低 top_k |

完整错误码列表（含 Wiki 相关错误码）参见 [Knowledge（原RAG） API 错误码](../../raw/application-api-reference/rag-api/rag-api-errors.md)。

### 重试策略

| 错误类型 | 是否重试 | 建议间隔 |
|----------|----------|----------|
| 4xx（限流除外） | 否 | — |
| 429 限流 | 是 | 遵循 `Retry-After` 头，或 1s→2s→4s 指数退避 |
| 5xx | 是 | 1s→2s→4s，最多 3 次 |
| 504 超时 | 是 | 直接重试，最多 2 次 |

## 与阿里云 OpenAPI 的区别

百炼知识库提供两套 API：

| 维度 | Knowledge API（本文） | 阿里云 OpenAPI (bailian 2023-12-29) |
|------|----------------------|-------------------------------------|
| 网关 | DashScope HTTP REST | 阿里云 SDK / 签名机制 |
| 鉴权 | API Key (`Bearer`) | AccessKey |
| 适用场景 | 直接 HTTP 调用、轻量集成 | 已有阿里云 SDK 体系的业务系统 |

两者功能有重叠但接口设计不同，不可混用凭证。

## 注意事项

1. **Wiki 功能仅限旗舰版知识库**，且知识场景须为 `basic_document_qa`。Wiki 配置字段使用 camelCase，但校验错误 message 中字段名为 snake_case，需注意映射。
2. **文件上传为三步流程**：申请上传租约 → 通过预签名 URL 上传至 OSS → 注册文件到数据中心。
3. **批量删除切片单次上限 10 个**，超出需分批调用。
4. 如当前限额无法满足业务需求，可通过工单申请提升配额。

## 来源文档

- [Knowledge API（原RAG API）](../../raw/application-api-reference/rag-api.md) · [官网](https://help.aliyun.com/zh/model-studio/rag-api)
- [Knowledge（原RAG） API 概览](../../raw/application-api-reference/rag-api/rag-api-overview.md) · [官网](https://help.aliyun.com/zh/model-studio/rag-api-overview)
- [认证](../../raw/application-api-reference/rag-api/rag-api-authentication.md) · [官网](https://help.aliyun.com/zh/model-studio/rag-api-authentication)
- [Knowledge（原RAG） API 错误码](../../raw/application-api-reference/rag-api/rag-api-errors.md) · [官网](https://help.aliyun.com/zh/model-studio/rag-api-errors)
- [限流](../../raw/application-api-reference/rag-api/rag-api-rate-limits.md) · [官网](https://help.aliyun.com/zh/model-studio/rag-api-rate-limits)


