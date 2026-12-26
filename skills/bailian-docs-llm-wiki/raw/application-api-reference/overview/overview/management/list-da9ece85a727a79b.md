---
source_url: https://help.aliyun.com/zh/model-studio/evolution-api/tasks/list
---

# 查询评测任务列表

分页查询当前业务空间的评测任务。

<a id="接口"></a>

<a id="h-evo-tasks-list-endpoint"></a>

## 接口

GET`/api/v1/evolution/evaltasks`

查询当前工作空间的评测任务，支持按名称、任务状态及应用 ID 筛选。

> **说明**
>
> 调用前需完成[认证](../../authentication-75b069f10872ba9c.md)中的 API Key 配置；错误处理见[错误码](../../errors-3b1e494e17877f95.md)。

<a id="查询参数"></a>

<a id="h-evo-tasks-list-query"></a>

## 查询参数

`name`string可选

名称筛选。

`status`array<string>可选

状态筛选，多个值可重复传参，例如 status=RUNNING&status=SCORING。取值见 EvalTask。

`appId`string可选

按任务关联的应用 ID 筛选。

`maxResults`integer可选

每页 1–50 条，默认 10。

`skip`integer可选

跳过条数 0–1000，默认 0。翻页时固定 maxResults，skip 从 0 开始按一个页大小递增。

<a id="请求示例"></a>

<a id="h-evo-tasks-list-request"></a>

## 请求示例

<a id="code-block"></a>

```bash
curl "https://{workspaceId}.cn-beijing.maas.aliyuncs.com/api/v1/evolution/evaltasks?status=FINISH&maxResults=10" \
  -H "Authorization: Bearer $DASHSCOPE_API_KEY"
```

<a id="响应字段"></a>

<a id="h-evo-tasks-list-response"></a>

## 响应字段

HTTP 200。公共响应字段见[概览](../../api-overview.md)。

`data`object

业务数据。

`totalCount`integer

命中总数。

`maxResults`integer

本次页大小。

`list`array<EvalTask>

本页数据。无数据时按空列表处理。

`evalTaskId`string

任务 ID、名称、描述、类型及来源。

`name`string

任务 ID、名称、描述、类型及来源。

`description`string

任务 ID、名称、描述、类型及来源。

`type`string

任务 ID、名称、描述、类型及来源。

`source`string

任务 ID、名称、描述、类型及来源。

`status`string

WAITING 初始化，RUNNING 推理中，SCORING 评分中，FINISH 完成，ABORTED 已取消，FAILED 失败。后三项为终态。

`taskConfig`object

任务快照，可包含 evalTargets、evalSets、graders、annotations、columnConfig、mappings、taskConcurrency、collectTrajectory。列表和详情按创建时指定的值返回 taskConcurrency；未指定时，当前版本返回 null。该值不能用于推算历史并行数。

`error`object

任务失败信息，轮询时可结合 status 读取。

`extras`object

可包含 overallScore 和 usages。

`gmtCreate`integer

Unix 毫秒。

`gmtModified`integer

Unix 毫秒。

<a id="响应示例"></a>

<a id="h-evo-tasks-list-response-example"></a>

## 响应示例

<a id="code-block-2"></a>

```json
{
  "requestId": "8a4c039b-632e-47e2-8cd1-5d94d0709a67",
  "success": true,
  "statusCode": 200,
  "data": {
    "totalCount": 1,
    "maxResults": 10,
    "list": [
      {
        "evalTaskId": "et_0123456789abcdef0123456789abcdef",
        "name": "问答质量评测",
        "type": "Common",
        "status": "FINISH"
      }
    ]
  },
  "errorCode": null,
  "errorMsg": null
}
```

<a id="错误码"></a>

<a id="h-evo-tasks-list-6"></a>

## 错误码

参见[公共错误码](../../errors-3b1e494e17877f95.md)。
