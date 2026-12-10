# rag api

Knowledge API（原 RAG API）是百炼平台通过 DashScope 网关提供的 HTTP REST 接口，用于以编程方式管理知识库、导入文档、执行语义检索和调用知识问答服务。所有接口使用统一的 Base URL `https://{workspace_id}.cn-beijing.maas.aliyuncs.com`，采用 API Key 鉴权，请求与响应均为 JSON 格式（UTF-8），仅支持 HTTPS。

## 接口体系概览

Knowledge API 包含三组路径前缀不同的接口：

| 接口组 | 路径前缀 | 覆盖能力 |
|---|---|---|
| 知识库管理 | `/api/v1/indices/` | 知识库 CRUD、文档管理、切片管理、检索 |
| 数据导入 | `/api/v1/connector/dash/` | 类目管理、文件上传、数据集配置 |
| 知识问答 | `/api/v2/apps/knowledge/` | SSE 流式知识问答 |

完整接口清单涵盖知识库、文档管理、切片管理、同步任务、数据导入、知识检索与问答、Agent 管理等模块，详见 [Knowledge（原RAG） API 概览](../../raw/application-api-reference/rag-api/rag-api-overview.md)。

> **注意**：百炼知识库同时提供另一套阿里云 OpenAPI（bailian 2023-12-29），使用 AccessKey + SDK 签名机制调用，与本文的 Knowledge API 在鉴权方式和调用协议上完全不同，请勿混用。

## 认证与请求规范

### 获取与使用 API Key

在百炼控制台的 **API Key** 页面创建或复制 Key，每个请求通过 Header 携带：

```
Authorization: Bearer <API-Key>
Content-Type: application/json
```

RAM 子账号需先获得 `AliyunBailianDataFullAccess` 权限并加入目标业务空间。安全建议：使用环境变量存储 Key、按应用拆分独立 Key、定期轮转。详见 [认证](../../raw/application-api-reference/rag-api/rag-api-authentication.md)。

### 请求方法

大部分接口统一使用 `POST`；少数查询接口使用 `GET` 并通过 query string 传参（如查询知识库列表、查询文档列表、查询导入任务状态）。各接口的实际方法与参数位置以接口说明为准。

### 分页参数差异

不同列表接口的分页参数命名和传参位置存在差异：

| 接口 | 方法 | 页码参数 | 每页条数 | 传参位置 |
|---|---|---|---|---|
| 查询知识库列表 | GET | `page_number` | `page_size` | Query String |
| 查询文档列表 | GET | `page_number` | `page_size` | Query String |
| 查询切片列表 | POST | `pageNum` | `pageSize` | Request Body |
| 查询文件详情列表 | POST | `pageNumber` | `pageSize` | Request Body |

> **注意**：查询知识库列表的分页参数必须通过 query string 传递（`page_number` 而非 `page_num`）；若放在请求体中，服务端会忽略并按默认值返回。

## 通用响应格式

成功响应：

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

失败响应：

```json
{
  "code": "Index.InvalidParameter",
  "status_code": 400,
  "message": "Required parameter(xxx) missing or invalid...",
  "request_id": "xxxxxxxx-xxxx-xxxx-xxxx-xxxxxxxxxxxx"
}
```

排查问题时务必提供 `request_id`。

> **注意**：[Knowledge（原RAG） API 错误码](../../raw/application-api-reference/rag-api/rag-api-errors.md) 文档中展示的错误结构使用了嵌套 `error` 对象（含 `code`、`message`、`param` 字段），与概览文档中的扁平结构不一致。实际开发时建议同时兼容两种格式，以运行时返回为准。

## 限流规则

超出频率限制时返回 HTTP `429`。主要限额如下：

| 接口类别 | 典型 QPS 上限 |
|---|---|
| 检索 (`/rag/index/retrieve`) | 2,000 |
| 知识库 CRUD / 文档删除 / 切片操作 | 10 |
| 查询任务状态 | 20 |
| 查询文档列表 | 15 |
| 监控数据 | 1 |
| 数据导入（文件操作） | 5–10 |
| 新增数据集 | 2 |

知识检索与问答接口按实例绑定知识库的最低并发能力限流：标准版固定 1 QPS（每 10 秒最多 10 次），旗舰版按 RCU 计算（1 RCU = 50 QPS）。实例绑定多个知识库时取最低值。

收到 429 后建议使用指数退避重试（1s → 2s → 4s），低 QPS 接口建议客户端缓存结果。如需提升配额可通过工单申请。完整限流表见 [限流](../../raw/application-api-reference/rag-api/rag-api-rate-limits.md)。

## 错误处理与重试策略

| 错误类型 | 是否重试 | 建议间隔 |
|---|---|---|
| 4xx（限流除外） | 否 | — |
| 429 限流 | 是 | `Retry-After` 头或 1s/2s/4s 指数退避 |
| 5xx | 是 | 1s/2s/4s，最多 3 次 |
| 504 超时 | 是 | 直接重试，最多 2 次 |

常见业务错误码包括 `INVALID_PARAMETER`（400）、`UNAUTHORIZED`（401）、`KB_NOT_FOUND`（404）、`KB_NAME_CONFLICT`（409）、`RATE_LIMITED`（429）、`EMBEDDING_FAILED`（500）等。Wiki 相关功能还有专属错误码（如 `WikiNotEnabled`、`WikiEditionNotSupported`），需注意 Wiki 配置请求字段使用 camelCase 而校验失败的 message 中使用 snake_case。

## 快速上手示例

```bash
# 设置环境变量
export BASE_URL="https://llm-xxxxxxxxxxxx.cn-beijing.maas.aliyuncs.com"
export BAILIAN_API_KEY="sk-xxxxxxxxxxxxxxxx"

# 查询知识库列表
curl "$BASE_URL/api/v1/indices/rag/index/list?page_number=1&page_size=10" \
  -H "Authorization: Bearer $BAILIAN_API_KEY"
```

准备好凭证后，可从查询知识库列表接口开始验证连通性，再逐步接入创建知识库、导入文档、检索等流程。

## 来源文档

- [Knowledge（原RAG） API 概览](../../raw/application-api-reference/rag-api/rag-api-overview.md) · [官网](https://help.aliyun.com/zh/model-studio/rag-api-overview)
- [认证](../../raw/application-api-reference/rag-api/rag-api-authentication.md) · [官网](https://help.aliyun.com/zh/model-studio/rag-api-authentication)
- [Knowledge（原RAG） API 错误码](../../raw/application-api-reference/rag-api/rag-api-errors.md) · [官网](https://help.aliyun.com/zh/model-studio/rag-api-errors)
- [限流](../../raw/application-api-reference/rag-api/rag-api-rate-limits.md) · [官网](https://help.aliyun.com/zh/model-studio/rag-api-rate-limits)
- [Knowledge API（原RAG API）](../../raw/application-api-reference/rag-api.md) · [官网](https://help.aliyun.com/zh/model-studio/rag-api)


