---
source_url: https://help.aliyun.com/zh/model-studio/evolution-api/tasks/list-results
---

# 查询评测任务样本结果

分页查询评测任务的样本结果。

<a id="接口"></a>

<a id="h-evo-tasks-list-results-endpoint"></a>

## 接口

GET`/api/v1/evolution/evaltasks/{taskId}/results`

按评测目标分页查询样本、推理输出和评估器结果。任务进行中可能只返回部分结果。

> **说明**
>
> 调用前需完成[认证](../../authentication-75b069f10872ba9c.md)中的 API Key 配置；错误处理见[错误码](../../errors-3b1e494e17877f95.md)。

<a id="路径参数"></a>

<a id="h-evo-tasks-list-results-path"></a>

## 路径参数

`taskId`string必填

评测任务 ID，取自创建接口的 data 或列表的 evalTaskId。

<a id="查询参数"></a>

<a id="h-evo-tasks-list-results-query"></a>

## 查询参数

`evalTargetId`string可选

可省略，省略时返回任务全部评测对象的结果。显式指定时，填写任务详情 data.taskConfig.evalTargets\[\].evalTargetId。ID 填错可能返回空结果。

`maxResults`integer可选

每页 1–50 条，默认 10。

`skip`integer可选

跳过条数 0–1000，默认 0。翻页时固定 maxResults，skip 从 0 开始按一个页大小递增。

<a id="请求示例"></a>

<a id="h-evo-tasks-list-results-request"></a>

## 请求示例

<a id="code-block"></a>

```bash
curl "https://{workspaceId}.cn-beijing.maas.aliyuncs.com/api/v1/evolution/evaltasks/et_0123456789abcdef0123456789abcdef/results?evalTargetId=system&maxResults=10" \
  -H "Authorization: Bearer $DASHSCOPE_API_KEY"
```

<a id="响应字段"></a>

<a id="h-evo-tasks-list-results-response"></a>

## 响应字段

HTTP 200。公共响应字段见[概览](../../api-overview.md)。

`data`object

业务数据。

`totalCount`integer

命中总数。

`maxResults`integer

本次页大小。

`list`array<EvalRecord>

本页数据。无数据时按空列表处理。

`evalOutputItemId`string

输出项、目标和样本 ID。

`evalTargetId`string

输出项、目标和样本 ID。

`evalDataItemId`string

输出项、目标和样本 ID。

`status`string

推理、自动评分与人工标注状态。

`graderStatus`string

推理、自动评分与人工标注状态。

`annotationStatus`string

推理、自动评分与人工标注状态。

`evalDataItemFields`array<object>

样本输入字段，包含 key 与 value。

`evalOutputItemField`object

推理输出，可包含 value、requestId、traceId、usage、status、error、reasoningContent、multimodalContent。

`evaluatorFields`array<object>

评估结果，可包含 key、value、status、passed、reason、errorCode。具体类型还可附带调用信息。

`trajectoryField`object

任务开启 collectTrajectory 后，按样本返回轨迹采集状态。status 为 SUCCEED 时，value 返回轨迹正文（JSON 字符串）。尚未采集成功时，value 为空。未开启采集时不返回轨迹正文。

<a id="响应示例"></a>

<a id="h-evo-tasks-list-results-response-example"></a>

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
        "evalTargetId": "system",
        "evalDataItemId": "edi_sample1",
        "evalOutputItemId": "eoi_sample1",
        "status": "SUCCEED",
        "graderStatus": "SUCCEED",
        "evalDataItemFields": [
          {
            "key": "reference",
            "value": "2"
          }
        ],
        "evaluatorFields": [
          {
            "key": "eg_0123456789abcdef0123456789abcdef",
            "value": "1.0",
            "status": "SUCCEED",
            "passed": true,
            "reason": "已提供参考答案"
          }
        ]
      }
    ]
  },
  "errorCode": null,
  "errorMsg": null
}
```

<a id="错误码"></a>

<a id="h-evo-tasks-list-results-6"></a>

## 错误码

| HTTP 状态码 | 错误码 | 说明 |
| --- | --- | --- |
| 400 | Eval.EvalTaskNotExist | 任务不存在或不在当前工作空间。 |
