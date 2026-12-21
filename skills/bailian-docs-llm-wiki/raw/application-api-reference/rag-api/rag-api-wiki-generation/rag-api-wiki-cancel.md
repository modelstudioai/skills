---
source_url: https://help.aliyun.com/zh/model-studio/rag-api-wiki-cancel
---

# 取消生成

中断知识库当前正在进行的 Wiki 生成

取消当前生成任务后，[复查进度](rag-api-wiki-progress.md)。要修改后续生成配置，请[更新知识库](../rag-api-knowledge-base/rag-api-update-index.md)。

<a id="前提"></a>

<a id="h-ragapi-wiki-cancel-prereq"></a>

## 前提

已完成 Endpoint 与鉴权配置，详见 [API 总览](../rag-api-overview.md)和[认证](../rag-api-authentication.md)。知识库需已开启 Wiki，开启方法见[创建知识库并导入](../rag-api-knowledge-base/rag-api-create-index.md)与[更新知识库](../rag-api-knowledge-base/rag-api-update-index.md)；Wiki 的适用范围见 [Wiki 与本体知识图谱](../../../application-user-guide/agent-context/knowledge-base/best-practices/rag-wiki.md)。

<a id="接口"></a>

<a id="h-ragapi-wiki-cancel-endpoint"></a>

## 接口

**POST** `/api/v1/indices/wiki/cancel`

把生成中的文档从本轮撤下。已生成成功的页面原样保留，本接口不改变知识库的 Wiki 开启状态。

返回只代表已受理：撤销是异步过程，期间文档处于取消中，最终落回待提交、生成成功或生成失败，用[查询生成进度](rag-api-wiki-progress.md)观察。

重复调用同样返回受理，不会重复撤销同一篇文档。取消尚未结束时，[按文档状态提交 Wiki 生成](rag-api-wiki-submit.md)与[指定文档提交 Wiki 生成](rag-api-wiki-submit-documents.md)会返回 `Index.WikiCancelInProgress`。

<a id="请求体"></a>

<a id="h-ragapi-wiki-cancel-req"></a>

## 请求体

| 字段 | 必填 | 类型 | 说明 | 示例值 |
| --- | --- | --- | --- | --- |
| `index_id` | 是 | string | 知识库 ID，即[创建知识库并导入](../rag-api-knowledge-base/rag-api-create-index.md)返回的 `data.pipelineId`。取消范围为该知识库当前这一轮生成。 | `x7k2m9q4zt` |

<a id="请求示例"></a>

<a id="h-ragapi-wiki-cancel-eg"></a>

## 请求示例

<a id="code-block"></a>

```bash
curl -X POST "$BASE_URL/api/v1/indices/wiki/cancel" \
  -H "Authorization: Bearer $BAILIAN_API_KEY" \
  -H "Content-Type: application/json" \
  -d '{
    "index_id": "x7k2m9q4zt"
}'
```

其中 `BASE_URL` 为 `https://{workspace_id}.cn-beijing.maas.aliyuncs.com`（`{workspace_id}` 为业务空间 ID），`BAILIAN_API_KEY` 为阿里云百炼 API Key。

<a id="响应示例"></a>

<a id="h-ragapi-wiki-cancel-resp"></a>

## 响应示例

请求成功返回 200。

取消已受理：

<a id="code-block-2"></a>

```json
{
  "request_id": "3e9a70c2-58d1-94b6-a2f7-0c5b8d3e1647",
  "status_code": 200,
  "code": "Success",
  "message": "success",
  "status": "SUCCESS",
  "success": true,
  "data": {
    "accepted": true
  }
}
```

<a id="响应字段"></a>

<a id="h-ragapi-wiki-cancel-dto"></a>

## 响应字段

| 字段 | 类型 | 说明 |
| --- | --- | --- |
| `request_id` | string | 请求唯一标识，排查问题时请提供此 ID。 |
| `code` | string | 响应码，成功时为 `Success`。 |
| `status_code` | integer | 响应体中的业务状态码，不代表传输层 HTTP 状态码。 |
| `success` | boolean | 请求是否成功，判定调用结果以此字段为准。 |
| `message` | string | 响应消息，成功时为 `success`。 |
| `status` | string | 请求状态：成功 `SUCCESS`，失败 `ERROR`。 |
| `data` | object | 子字段见下表。 |

**`data` 子字段**

| 字段 | 类型 | 说明 |
| --- | --- | --- |
| `accepted` | boolean | 取消是否已受理，成功时为 `true`。不返回撤销条数，每篇文档的最终状态用[查询生成进度](rag-api-wiki-progress.md)查看 |

<a id="错误码"></a>

<a id="h-ragapi-wiki-cancel-errors"></a>

## 错误码

本接口可能返回的错误码如下，通用鉴权与服务开通错误码见 [Knowledge API 错误码](../rag-api-errors.md)。

| HTTP 状态码 | 错误码 | 说明 |
| --- | --- | --- |
| 400 | `Index.InvalidParameter` | `index_id` 缺失或为空白 |
| 400 | `Index.IndexNotExist` | 知识库不存在或不在当前业务空间 |
| 400 | `Index.WikiPreconditionNotMet` | 知识库刚创建、尚未就绪，稍后重试 |
| 400 | `Index.WikiNotEnabled` | 知识库未开启 Wiki |
