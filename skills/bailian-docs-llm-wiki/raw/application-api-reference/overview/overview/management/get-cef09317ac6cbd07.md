---
source_url: https://help.aliyun.com/zh/model-studio/evolution-api/tasks/get
---

# 查询评测任务详情

查询评测任务状态、任务配置和错误信息。

<a id="接口"></a>

<a id="h-evo-tasks-get-endpoint"></a>

## 接口

GET`/api/v1/evolution/evaltasks/{taskId}`

返回任务状态和配置快照。异步评测可用此接口轮询终态。

> **说明**
>
> 调用前需完成[认证](../../authentication-75b069f10872ba9c.md)中的 API Key 配置；错误处理见[错误码](../../errors-3b1e494e17877f95.md)。

<a id="路径参数"></a>

<a id="h-evo-tasks-get-path"></a>

## 路径参数

`taskId`string必填

评测任务 ID，取自创建接口的 data 或列表的 evalTaskId。

<a id="请求示例"></a>

<a id="h-evo-tasks-get-request"></a>

## 请求示例

<a id="code-block"></a>

```bash
curl "https://{workspaceId}.cn-beijing.maas.aliyuncs.com/api/v1/evolution/evaltasks/et_0123456789abcdef0123456789abcdef" \
  -H "Authorization: Bearer $DASHSCOPE_API_KEY"
```

<a id="响应字段"></a>

<a id="h-evo-tasks-get-response"></a>

## 响应字段

HTTP 200。公共响应字段见[概览](../../api-overview.md)。

`data`EvalTask

任务详情、状态及配置快照。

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

<a id="h-evo-tasks-get-response-example"></a>

## 响应示例

<a id="code-block-2"></a>

```json
{
  "requestId": "8a4c039b-632e-47e2-8cd1-5d94d0709a67",
  "success": true,
  "statusCode": 200,
  "data": {
    "evalTaskId": "et_0123456789abcdef0123456789abcdef",
    "name": "问答质量评测",
    "type": "Common",
    "status": "FINISH",
    "taskConfig": {
      "evalTargets": [
        {
          "evalTargetId": "system",
          "type": "system"
        }
      ],
      "evalSets": [
        {
          "evalSetId": "es_0123456789abcdef",
          "evalSetVersionId": "esv_abcdef0123456789"
        }
      ],
      "graders": [
        {
          "graderGroupId": "egg_0123456789abcdef",
          "graderId": "eg_0123456789abcdef0123456789abcdef",
          "source": "CUSTOM",
          "fieldMappings": [
            {
              "from": "reference",
              "to": "eval_set.reference",
              "dataType": "String"
            }
          ]
        }
      ],
      "collectTrajectory": false
    }
  },
  "errorCode": null,
  "errorMsg": null
}
```

<a id="错误码"></a>

<a id="h-evo-tasks-get-6"></a>

## 错误码

| HTTP 状态码 | 错误码 | 说明 |
| --- | --- | --- |
| 400 | Eval.EvalTaskNotExist | 任务不存在或不在当前工作空间。 |
