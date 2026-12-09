# rag api

Knowledge API（原 RAG API）是百炼平台通过 DashScope 网关提供的 HTTP REST 接口，用于以编程方式管理知识库、导入文档、执行语义检索和调用知识问答服务。所有接口使用 API Key 鉴权，请求和响应均为 JSON 格式，仅支持 HTTPS。本文汇总了服务地址、认证方式、接口清单、限流规则与错误处理等核心信息，帮助开发者快速接入。

## 服务地址与协议

所有接口共用统一的 Base URL：

```
https://{workspace_id}.cn-beijing.maas.aliyuncs.com
```

其中 `{workspace_id}` 为业务空间 ID（格式如 `llm-xxxxxxxxxxxx`），在控制台**业务空间管理**页面查看或创建。

接口按路径前缀分为三组：

| 接口组 | 路径前缀 | 说明 |
|---|---|---|
| 知识库管理 | `/api/v1/indices/` | 知识库 CRUD、文档管理、切片管理、检索 |
| 数据导入 | `/api/v1/connector/dash/` | 类目管理、文件上传、数据集配置 |
| 知识问答 | `/api/v2/apps/knowledge/` | 知识问答服务（SSE 流式） |

协议要点：
- 仅支持 **HTTPS**，不支持 HTTP。
- 请求体与响应体均为 **JSON / UTF-8**。
- 大部分接口使用 `POST`；少数查询接口（查询知识库列表、查询文档列表、查询导入任务状态）使用 `GET` + query string。

详细的服务地址与协议约定见 [Knowledge（原RAG） API 概览](../../raw/application-api-reference/rag-api/rag-api-overview.md)。

## 认证

采用 **API Key** 鉴权，每个请求通过 `Authorization` Header 携带：

```
Authorization: Bearer <API-Key>
```

API Key 在[百炼控制台 API Key 页](https://bailian.console.aliyun.com/?tab=model#/api-key)创建或复制。权限说明：

- **主账号**：可直接调用所有接口。
- **RAM 子账号**：需授予 `AliyunBailianDataFullAccess` 权限并加入目标业务空间。

安全建议：使用环境变量存储 Key，按应用拆分独立 Key，定期轮转。完整认证说明见 [认证](../../raw/application-api-reference/rag-api/rag-api-authentication.md)。

> **注意**：百炼知识库同时提供另一套**阿里云 OpenAPI**（bailian 2023-12-29），使用 AccessKey + SDK 签名机制调用（如 `CreateIndex`、`ListIndices`）。两套 API 的鉴权凭证和调用方式完全不同，请勿混用。

## 接口清单

### 知识库管理

| 接口 | 说明 |
|---|---|
| 创建知识库并导入 | 一步完成创建知识库和导入文件 |
| 查询知识库列表 | 分页查询当前业务空间下的所有知识库 |
| 更新知识库 | 修改指定知识库的描述信息 |
| 删除知识库 | 永久删除知识库及其所有文档和切片 |
| 获取知识库监控数据 | 查询存储用量和 QPS 监控 |

### 文档与切片管理

- **文档**：查询文档列表、查询文件详情列表、删除文档。
- **切片**：新增切片、查询切片列表、更新切片、删除切片（单次最多 10 个）。

### 同步任务

提交导入任务（向已有知识库追加文档）、查询任务状态。

### 数据导入

类目管理（增删查）、文件管理（查询/删除/批量更新标签）、上传租约申请与文件注册、OSS 批量导入、数据集管理。

### 知识检索与问答

| 接口 | 说明 |
|---|---|
| 知识检索 | 跨多个知识库执行联合语义检索 |
| 知识问答 | 基于知识库的 SSE 流式问答 |

### Agent 管理

支持 Agent 的全生命周期管理：创建（初始 draft）、更新、发布、删除（软删除）、查询列表/详情、复制。

完整接口目录见 [Knowledge API（原RAG API）](../../raw/application-api-reference/rag-api.md)。

## 关键参数与分页

### 通用请求头

| Header | 必填 | 值 |
|---|---|---|
| `Authorization` | 是 | `Bearer <API-Key>` |
| `Content-Type` | POST 时必填 | `application/json` |

### 分页参数差异

不同接口的分页参数命名和传参位置不一致，开发时需特别注意：

| 接口 | 方法 | 页码参数 | 每页条数 | 传参位置 |
|---|---|---|---|---|
| 查询知识库列表 | GET | `page_number`（从 1 起） | `page_size` | Query String |
| 查询文档列表 | GET | `page_number`（从 1 起） | `page_size` | Query String |
| 查询切片列表 | POST | `pageNum`（从 1 起） | `pageSize` | Request Body |
| 查询文件详情列表 | POST | `pageNumber`（从 1 起） | `pageSize` | Request Body |

> **注意**：查询知识库列表的分页参数必须通过 query string 传递（`page_number` 而非 `page_num`）；放在请求体中会被服务端忽略并按默认值返回。

### 检索过滤

检索接口的 `search_filters` 支持通过 `_operator` 和嵌套 `_conditions` 表达同一字段的多个 OR 条件。

## 通用响应格式

**成功：**

```json
{
  "code": "Success",
  "status_code": 200,
  "data": {},
  "success": true,
  "message": "success",
  "request_id": "xxxxxxxx-xxxx-xxxx-xxxx-xxxxxxxxxxxx"
}
```

**失败：**

```json
{
  "code": "Index.InvalidParameter",
  "status_code": 400,
  "message": "Required parameter(xxx) missing or invalid...",
  "request_id": "xxxxxxxx-xxxx-xxxx-xxxx-xxxxxxxxxxxx"
}
```

排查问题时请保留 `request_id`，便于技术支持定位日志。

> **注意**：[Knowledge（原RAG） API 错误码](../../raw/application-api-reference/rag-api/rag-api-errors.md) 文档中描述的错误响应结构使用了嵌套 `error` 对象（含 `code`、`message`、`param` 字段），与概览文档中的扁平结构（顶层 `code`、`message`）存在差异。实际开发中建议同时兼容两种格式，以接口实际返回为准。

## 限流

各接口设有请求频率限制，超出时返回 HTTP `429`。

### 知识库管理接口（按 QPS）

| 接口 | QPS 上限 |
|---|---|
| 检索 `/rag/index/retrieve` | 2,000 |
| 查询任务状态 | 20 |
| 查询文档列表 | 15 |
| 创建知识库、提交导入、查询/更新/删除知识库、删除文档、切片操作等 | 10 |
| 获取监控数据 | 1 |

### 数据导入接口（按 QPS）

大部分接口 5–10 QPS，新增数据集为 2 QPS。

### 知识检索与问答（按知识库并发能力）

按实例绑定知识库的**最低并发能力**限流：

| 知识库规格 | 并发能力 |
|---|---|
| 标准版 | 1 QPS（每 10 秒最多 10 次请求） |
| 旗舰版 | 1 RCU = 50 QPS，按配置的 RCU 计算 |

实例绑定多个知识库时取最低值。例如同时绑定标准版和旗舰版，按标准版限流。

完整限流规则见 [限流](../../raw/application-api-reference/rag-api/rag-api-rate-limits.md)。

## 错误处理与重试

### 常见 HTTP 状态码

| 状态码 | 含义 | 处理 |
|---|---|---|
| 400 | 参数错误 | 校对参数 |
| 401 | 鉴权失败 | 检查 API Key |
| 403 | 无权限 | 申请权限 |
| 404 | 资源不存在 | 校对 ID |
| 409 | 资源冲突 | 通常为名称重复 |
| 429 | 限流 | 指数退避重试 |
| 5xx | 服务端异常 | 退避重试，持续失败联系支持 |

### 重试策略

- **4xx（限流除外）**：不重试，修正请求。
- **429**：按 `Retry-After` 头或 1s → 2s → 4s 指数退避重试。
- **5xx**：1s → 2s → 4s，最多 3 次。
- **504 超时**：直接重试，最多 2 次。

### Wiki 相关错误码

旗舰版知识库开启 Wiki 功能后，可能遇到 `WikiNotEnabled`、`WikiEditionNotSupported`、`WikiConfigInvalid` 等专用错误码。Wiki 配置的请求字段使用 camelCase（如 `wikiAutoUpdate`），但校验失败时 `message` 中的字段名为 snake_case（如 `wiki_auto_update`），需注意映射。

## 使用示例

```bash
# 设置环境变量
export BASE_URL="https://llm-xxxxxxxxxxxx.cn-beijing.maas.aliyuncs.com"
export BAILIAN_API_KEY="sk-xxxxxxxxxxxxxxxx"

# 查询知识库列表
curl "$BASE_URL/api/v1/indices/rag/index/list?page_number=1&page_size=10" \
  -H "Authorization: Bearer $BAILIAN_API_KEY"
```

## 注意事项

1. **API Key 安全**：不要将 Key 提交到代码仓库或公开渠道，建议使用环境变量并按应用拆分。
2. **低 QPS 接口缓存**：监控数据等接口 QPS 仅为 1，建议客户端缓存结果以减少调用。
3. **配额提升**：如果当前限额无法满足业务需求，可通过工单申请提升配额。
4. **Spring AI Alibaba 集成**：在 Spring AI Alibaba 应用中可通过 `RestClient` / `WebClient` 直接调用检索地址，也可使用 SAA DashScope SDK 的独立 Pipeline Retrieve 路径。

## 来源文档

- [Knowledge API（原RAG API）](../../raw/application-api-reference/rag-api.md) · [官网](https://help.aliyun.com/zh/model-studio/rag-api)
- [Knowledge（原RAG） API 概览](../../raw/application-api-reference/rag-api/rag-api-overview.md) · [官网](https://help.aliyun.com/zh/model-studio/rag-api-overview)
- [认证](../../raw/application-api-reference/rag-api/rag-api-authentication.md) · [官网](https://help.aliyun.com/zh/model-studio/rag-api-authentication)
- [Knowledge（原RAG） API 错误码](../../raw/application-api-reference/rag-api/rag-api-errors.md) · [官网](https://help.aliyun.com/zh/model-studio/rag-api-errors)
- [限流](../../raw/application-api-reference/rag-api/rag-api-rate-limits.md) · [官网](https://help.aliyun.com/zh/model-studio/rag-api-rate-limits)


