---
source_url: https://help.aliyun.com/zh/model-studio/evolution-api/tasks/get-summary
---

# 查询评测任务汇总

查询指定评测目标的汇总得分和评估器统计。

<a id="接口"></a>

<a id="h-evo-tasks-get-summary-endpoint"></a>

## 接口

GET`/api/v1/evolution/evaltasks/{taskId}/summary`

查询指定评测目标的样本进度、总体得分和评估器统计。

> **说明**
>
> 调用前需完成[认证](../../authentication-75b069f10872ba9c.md)中的 API Key 配置；错误处理见[错误码](../../errors-3b1e494e17877f95.md)。

<a id="路径参数"></a>

<a id="h-evo-tasks-get-summary-path"></a>

## 路径参数

`taskId`string必填

评测任务 ID，取自创建接口的 data 或列表的 evalTaskId。

<a id="查询参数"></a>

<a id="h-evo-tasks-get-summary-query"></a>

## 查询参数

`evalTargetId`string可选

可省略，省略时返回任务全部评测对象的汇总。显式指定时，填写任务详情 data.taskConfig.evalTargets\[\].evalTargetId。ID 填错可能返回空结果。

<a id="请求示例"></a>

<a id="h-evo-tasks-get-summary-request"></a>

## 请求示例

<a id="code-block"></a>

```bash
curl "https://{workspaceId}.cn-beijing.maas.aliyuncs.com/api/v1/evolution/evaltasks/et_0123456789abcdef0123456789abcdef/summary?evalTargetId=system" \
  -H "Authorization: Bearer $DASHSCOPE_API_KEY"
```

<a id="响应字段"></a>

<a id="h-evo-tasks-get-summary-response"></a>

## 响应字段

HTTP 200。公共响应字段见[概览](../../api-overview.md)。

`data`object

业务数据。

`overallScore`number

总体得分。

`progress`number

任务进度。

`totalCount`integer

命中总数。

`finishCount`integer

已完成数。

`notFinishCount`integer

未完成数。

`evaluatorStatistics`array<EvaluatorStatistic>

按评估器返回的统计数据。

`evaluatorId`string

评估项标识、名称、类型及结果值类型。

`evaluatorName`string

评估项标识、名称、类型及结果值类型。

`evaluatorType`string

评估项标识、名称、类型及结果值类型。

`valueType`string

评估项标识、名称、类型及结果值类型。

`passRate`number

通过比例。

`version`string

评估器版本。

`categoricalStatistics`array<object>

分类等结果聚合明细。

<a id="响应示例"></a>

<a id="h-evo-tasks-get-summary-response-example"></a>

## 响应示例

<a id="code-block-2"></a>

```json
{
  "requestId": "8a4c039b-632e-47e2-8cd1-5d94d0709a67",
  "success": true,
  "statusCode": 200,
  "data": {
    "overallScore": 1,
    "progress": 1,
    "totalCount": 3,
    "finishCount": 3,
    "notFinishCount": 0,
    "evaluatorStatistics": [
      {
        "evaluatorId": "eg_0123456789abcdef0123456789abcdef",
        "evaluatorName": "参考答案检查",
        "evaluatorType": "Grader",
        "valueType": "Number",
        "passRate": 1
      }
    ]
  },
  "errorCode": null,
  "errorMsg": null
}
```

<a id="错误码"></a>

<a id="h-evo-tasks-get-summary-6"></a>

## 错误码

| HTTP 状态码 | 错误码 | 说明 |
| --- | --- | --- |
| 400 | Eval.EvalTaskNotExist | 任务不存在或不在当前工作空间。 |
