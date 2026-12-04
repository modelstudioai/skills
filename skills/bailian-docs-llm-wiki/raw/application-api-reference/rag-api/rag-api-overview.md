---
source_url: https://help.aliyun.com/zh/model-studio/rag-api-overview
---

# Knowledge（原RAG） API 概览

Knowledge API（原RAG API）的服务地址、协议约定、请求格式、接口清单、限流规则，以及与阿里云 OpenAPI 的区别。

通过 Knowledge API（原RAG API），您可以以编程方式管理知识库、导入文档、执行检索以及调用知识问答服务。所有接口均通过 DashScope 网关提供服务。

> **说明**
>
> 调用 API 前，请先[获取 API Key](rag-api-authentication.md)。

<a id="与阿里云-openapi-的区别"></a>

<a id="h-ragapi-overview-openapi"></a>

## 与阿里云 OpenAPI 的区别

百炼知识库提供两套 API，调用方式和鉴权凭证不同：

-   **Knowledge API（原RAG API，本文）**：DashScope 网关的 HTTP REST 接口，使用 API Key 鉴权（`Authorization: Bearer <API-Key>`）。全部接口见[接口清单](#h-ragapi-overview-list)。
-   **阿里云 OpenAPI（bailian 2023-12-29）**：如 `CreateIndex`、`ListIndices`、`SubmitIndexJob`，通过阿里云 SDK 或签名机制调用，使用 AccessKey 鉴权。使用 SDK 接入现有业务系统时，参见[知识库API指南](../../application-user-guide/agent-context/knowledge-base/integration/rag-knowledge-base-api-guide.md)和[OpenAPI 知识库目录](../../_short/api-bailian-2023-12-29-dir-knowledge-base-f6f202ad9694348f.md)。

<a id="服务地址"></a>

<a id="h-ragapi-overview-endpoint"></a>

## 服务地址

`{workspace_id}` 是业务空间 ID，格式如 `llm-xxxxxxxxxxxx`，在控制台[**业务空间管理**](https://bailian.console.aliyun.com/?tab=globalset#/efm/business_management)页面查看或创建。

所有接口使用统一的服务地址（Base URL）：

<a id="code-block"></a>

```text
https://{workspace_id}.cn-beijing.maas.aliyuncs.com
```

Knowledge API（原RAG API） 包含三组接口，路径前缀不同：

| 接口组 | 路径前缀 | 说明 |
| --- | --- | --- |
| 知识库管理 | `/api/v1/indices/` | 知识库 CRUD、文档管理、切片管理、检索 |
| 数据导入 | `/api/v1/connector/dash/` | 类目管理、文件上传、数据集配置 |
| 知识问答 | `/api/v2/apps/knowledge/` | 知识问答服务（SSE 流式） |

例如，检索接口的完整地址为：

<a id="code-block-2"></a>

```text
https://llm-xxxxxxxxxxxx.cn-beijing.maas.aliyuncs.com/api/v1/indices/rag/index/retrieve
```

该检索接口的 `search_filters` 支持通过 `_operator` 和嵌套 `_conditions` 表达同一字段的多个 OR 条件，具体语法和示例请参见[知识库 SearchFilters](../more/how-to-use-search-filters.md)。在 Spring AI Alibaba 应用中，可以通过 `RestClient` 或 `WebClient` 直接调用此地址，也可以使用 SAA DashScope SDK 的独立 Pipeline Retrieve 路径。两种方式的选择和 Java 示例见[通过 Spring AI Alibaba 检索阿里云百炼知识库](../frameworks/spring-ai-alibaba/spring-ai-alibaba-integrate-knowledge-base.md#saa-retrieval-methods)。

<a id="协议约定"></a>

<a id="h-ragapi-overview-protocol"></a>

## 协议约定

-   所有接口均通过 **HTTPS** 访问，不支持 HTTP。
-   请求体和响应体均为 **JSON** 格式，字符集 **UTF-8**。
-   知识库管理、文档管理、切片管理、检索、数据导入等接口统一使用 `POST` 方法；少数查询接口使用 `GET` 方法并通过 query string 传参，包括[**查询知识库列表**](rag-api-knowledge-base/rag-api-list-indices.md)、[**查询文档列表**](rag-api-documents/rag-api-list-documents.md)、[**查询导入任务状态**](rag-api-sync-jobs/rag-api-get-sync-job-status.md)。各接口的实际方法与参数位置以接口说明为准。

<a id="通用请求头"></a>

<a id="h-ragapi-overview-headers"></a>

## 通用请求头

| Header | 必填 | 说明 |
| --- | --- | --- |
| `Authorization` | 是 | `Bearer <API-Key>`，在[控制台 API Key 页](https://bailian.console.aliyun.com/?tab=model#/api-key)获取。详见[认证方式](rag-api-authentication.md)。 |
| `Content-Type` | 是 | POST 请求为 `application/json`。 |

<a id="通用响应格式"></a>

<a id="h-ragapi-overview-response"></a>

## 通用响应格式

所有接口返回统一的 JSON 结构。

**成功响应：**

<a id="code-block-3"></a>

```json
{
  "code": "Success",
  "status_code": 200,
  "data": { },
  "success": true,
  "message": "success",
  "request_id": "xxxxxxxx-xxxx-xxxx-xxxx-xxxxxxxxxxxx"
}
```

**失败响应：**

<a id="code-block-4"></a>

```json
{
  "code": "Index.InvalidParameter",
  "status_code": 400,
  "message": "Required parameter(xxx) missing or invalid, please check the request parameters.",
  "request_id": "xxxxxxxx-xxxx-xxxx-xxxx-xxxxxxxxxxxx"
}
```

排查问题时，请提供 `request_id`，以便技术支持快速定位。完整错误码说明见[错误码](rag-api-errors.md)。

<a id="分页"></a>

<a id="h-ragapi-overview-pagination"></a>

## 分页

列表接口支持分页查询。不同接口的请求方法、参数命名与传参位置存在差异，调用时需注意区分：

| 适用接口 | 方法 | 页码参数 | 每页条数 | 传参位置 |
| --- | --- | --- | --- | --- |
| [查询知识库列表](rag-api-knowledge-base/rag-api-list-indices.md) | GET | `page_number`（从 1 开始） | `page_size` | Query String |
| [查询文档列表](rag-api-documents/rag-api-list-documents.md) | GET | `page_number`（从 1 开始） | `page_size` | Query String |
| [查询切片列表](rag-api-chunks/rag-api-list-chunks.md) | POST | `pageNum`（从 1 开始） | `pageSize` | Request Body |
| [查询文件详情列表](rag-api-documents/rag-api-list-file-details.md) | POST | `pageNumber`（从 1 开始） | `pageSize` | Request Body |

> **说明**
>
> 查询知识库列表的分页参数必须通过 query string 传递（`page_number`、`page_size`，注意是 `page_number` 而非 `page_num`）；若放在请求体中，服务端会忽略并按默认值返回。

<a id="接口清单"></a>

<a id="h-ragapi-overview-list"></a>

## 接口清单

<a id="知识库"></a>

<a id="h-ragapi-overview-list-kb"></a>

### 知识库

| 接口 | 说明 |
| --- | --- |
| [创建知识库并导入](rag-api-knowledge-base/rag-api-create-index.md) | 一步完成创建知识库和导入文件 |
| [查询知识库列表](rag-api-knowledge-base/rag-api-list-indices.md) | 分页查询当前业务空间下的所有知识库 |
| [更新知识库](rag-api-knowledge-base/rag-api-update-index.md) | 修改指定知识库的描述信息 |
| [删除知识库](rag-api-knowledge-base/rag-api-delete-index.md) | 永久删除指定的知识库及其所有文档和切片 |
| [获取知识库监控数据](rag-api-knowledge-base/rag-api-get-index-monitor.md) | 查询指定知识库的存储用量和 QPS 监控数据 |

<a id="文档管理"></a>

<a id="h-ragapi-overview-list-docs"></a>

### 文档管理

| 接口 | 说明 |
| --- | --- |
| [查询文档列表](rag-api-documents/rag-api-list-documents.md) | 查询指定知识库中的文档列表 |
| [查询文件详情列表](rag-api-documents/rag-api-list-file-details.md) | 查询文档的详细信息，包括切片数量和解析状态 |
| [删除文档](rag-api-documents/rag-api-delete-document.md) | 从知识库中删除文档及其所有关联切片 |

<a id="切片管理"></a>

<a id="h-ragapi-overview-list-chunks"></a>

### 切片管理

| 接口 | 说明 |
| --- | --- |
| [新增切片](rag-api-chunks/rag-api-add-chunk.md) | 向指定知识库添加切片内容 |
| [查询切片列表](rag-api-chunks/rag-api-list-chunks.md) | 分页查询知识库中的切片 |
| [更新切片](rag-api-chunks/rag-api-update-chunk.md) | 更新指定切片的内容 |
| [删除切片](rag-api-chunks/rag-api-delete-chunk.md) | 批量删除切片，单次最多 10 个 |

<a id="同步任务"></a>

<a id="h-ragapi-overview-list-sync"></a>

### 同步任务

| 接口 | 说明 |
| --- | --- |
| [提交导入任务](rag-api-sync-jobs/rag-api-submit-sync-job.md) | 向已创建的知识库追加导入文档 |
| [查询任务状态](rag-api-sync-jobs/rag-api-get-sync-job-status.md) | 查询知识库导入任务的执行状态 |

<a id="数据导入"></a>

<a id="h-ragapi-overview-list-import"></a>

### 数据导入

| 接口 | 说明 |
| --- | --- |
| [查询类目列表](rag-api-data-import/rag-api-list-category.md) | 查询当前业务空间下的类目列表，支持按类型、名称过滤 |
| [新增类目](rag-api-data-import/rag-api-add-category.md) | 在当前业务空间下创建新的类目 |
| [删除类目](rag-api-data-import/rag-api-delete-category.md) | 删除指定的类目 |
| [查询文件列表](rag-api-data-import/rag-api-list-file.md) | 查询当前业务空间下的文件列表，支持按类目、文件名和文件 ID 过滤 |
| [查询文件详情](rag-api-data-import/rag-api-describe-file.md) | 查询指定文件的详细信息，包括大小、MD5、标签和时间戳 |
| [删除文件](rag-api-data-import/rag-api-delete-file.md) | 永久删除指定的文件 |
| [批量更新标签](rag-api-data-import/rag-api-batch-update-tag.md) | 批量更新多个文件的标签，支持覆盖和追加两种模式 |
| [申请上传租约](rag-api-data-import/rag-api-upload-lease.md) | 上传文件到数据中心的第一步，返回 OSS 预签名 URL 和租约 ID |
| [注册文件](rag-api-data-import/rag-api-add-file.md) | 上传文件的最后一步，将通过 OSS 上传的文件注册到数据中心 |
| [从 OSS 批量导入](rag-api-data-import/rag-api-oss-import.md) | 从已授权的阿里云 OSS Bucket 批量导入文件到数据中心 |
| [新增数据集](rag-api-data-import/rag-api-add-connector.md) | 创建新的数据集，用于管理数据导入来源 |
| [查询数据集](rag-api-data-import/rag-api-get-connector.md) | 查询指定数据集的详细信息 |

<a id="知识检索与问答"></a>

<a id="h-ragapi-overview-list-qa"></a>

### 知识检索与问答

| 接口 | 说明 |
| --- | --- |
| [知识检索](knowledge/knowledgesearch.md) | 跨多个知识库执行联合语义检索 |
| [知识问答](knowledge/knowledgechat.md) | 基于知识库的 SSE 流式问答 |

<a id="agent-管理"></a>

<a id="h-ragapi-overview-list-agent"></a>

### Agent 管理

| 接口 | 说明 |
| --- | --- |
| [Agent 管理概述](rag-api-agents/rag-api-agent-overview.md) | Knowledge（原RAG） Agent 实例的全生命周期管理 API |
| [创建 Agent](rag-api-agents/rag-api-agent-create.md) | 创建一个新的 Knowledge（原RAG） Agent，初始状态为 draft |
| [更新 Agent](rag-api-agents/rag-api-agent-update.md) | 更新 Agent 的名称、描述或草稿配置 |
| [发布 Agent](rag-api-agents/rag-api-agent-deploy.md) | 将 beta 草稿发布为新版本 |
| [删除 Agent](rag-api-agents/rag-api-agent-delete.md) | 软删除 Agent，标记状态为 deleted |
| [查询 Agent 列表](rag-api-agents/rag-api-agent-list.md) | 分页查询当前租户下的 Agent 列表 |
| [查询 Agent 详情](rag-api-agents/rag-api-agent-get.md) | 获取 Agent 完整信息，支持指定版本 |
| [复制 Agent](rag-api-agents/rag-api-agent-copy.md) | 复制已有 Agent，生成新的草稿 |

<a id="限流"></a>

<a id="h-ragapi-overview-ratelimit"></a>

## 限流

各接口设有请求频率限制，超出时返回 HTTP `429`。完整的限流规则见[限流策略](rag-api-rate-limits.md)。
