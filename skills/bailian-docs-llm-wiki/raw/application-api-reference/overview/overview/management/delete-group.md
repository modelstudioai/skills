---
source_url: https://help.aliyun.com/zh/model-studio/evolution-api/evaluators/delete-group
---

# 删除评估器组

逻辑删除整个评估器组。

<a id="接口"></a>

<a id="h-evo-evaluators-delete-group-endpoint"></a>

## 接口

POST`/api/v1/evolution/evaluators/groups/{graderGroupId}/delete`

逻辑删除整个评估器组。该组及其版本从公开列表隐藏，新任务不能再选用。保留历史任务依赖的版本数据。无需请求体。

> **说明**
>
> 调用前需完成[认证](../../authentication-75b069f10872ba9c.md)中的 API Key 配置；错误处理见[错误码](../../errors-3b1e494e17877f95.md)。

<a id="路径参数"></a>

<a id="h-h-evo-evaluators-delete-group-path"></a>

## 路径参数

`graderGroupId`string必填

评估器组 ID，取自创建评估器返回的 data 或组列表的 graderGroupId。请勿传入版本 ID。

<a id="请求示例"></a>

<a id="h-evo-evaluators-delete-group-request"></a>

## 请求示例

<a id="code-block"></a>

```bash
curl -X POST "https://{workspaceId}.cn-beijing.maas.aliyuncs.com/api/v1/evolution/evaluators/groups/{graderGroupId}/delete" \
  -H "Authorization: Bearer $DASHSCOPE_API_KEY" \
  -H "Content-Type: application/json" \
  -d '{}'
```

<a id="响应字段"></a>

<a id="h-evo-evaluators-delete-group-response"></a>

## 响应字段

HTTP 200。公共响应字段见[概览](../../api-overview.md)。

`data`null

删除评估器组成功。

<a id="响应示例"></a>

<a id="h-evo-evaluators-delete-group-response-example"></a>

## 响应示例

<a id="code-block-2"></a>

```json
{
  "requestId": "8a4c039b-632e-47e2-8cd1-5d94d0709a67",
  "success": true,
  "statusCode": 200,
  "data": null,
  "errorCode": null,
  "errorMsg": null
}
```

<a id="错误码"></a>

<a id="h-evo-evaluators-delete-group-errors"></a>

## 错误码

| HTTP 状态码 | 错误码 | 说明 |
| --- | --- | --- |
| 400 | Eval.GraderGroupNotExist | 评估器组不存在、已删除或不属于当前业务空间。 |
| 400 | Eval.InnerCodingPresetOnly | 内部运行时评估器不支持此操作。 |
