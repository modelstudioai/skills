---
source_url: https://help.aliyun.com/zh/model-studio/evolution-api/evaluators/update-group
---

# 更新评估器组

仅修改组名称或描述。

<a id="接口"></a>

<a id="h-evo-evaluators-update-group-endpoint"></a>

## 接口

POST`/api/v1/evolution/evaluators/groups/{graderGroupId}/update`

仅修改组名称或描述。更新版本配置请使用 UpdateEvaluatorVersion。至少传入 name 或 description 中的一项。省略或传 null 的字段保持不变。

> **说明**
>
> 调用前需完成[认证](../../authentication-75b069f10872ba9c.md)中的 API Key 配置；错误处理见[错误码](../../errors-3b1e494e17877f95.md)。

<a id="路径参数"></a>

<a id="h-h-evo-evaluators-update-group-path"></a>

## 路径参数

`graderGroupId`string必填

评估器组 ID，取自创建评估器返回的 data 或组列表的 graderGroupId。请勿传入版本 ID。

<a id="请求体"></a>

<a id="h-h-evo-evaluators-update-group-body"></a>

## 请求体

`name`string可选

新名称，1–128 个字符，不能全为空白。

`description`string可选

新描述，最多 512 个字符。传空字符串清空描述。

<a id="请求示例"></a>

<a id="h-evo-evaluators-update-group-request"></a>

## 请求示例

<a id="code-block"></a>

```bash
curl -X POST "https://{workspaceId}.cn-beijing.maas.aliyuncs.com/api/v1/evolution/evaluators/groups/{graderGroupId}/update" \
  -H "Authorization: Bearer $DASHSCOPE_API_KEY" \
  -H "Content-Type: application/json" \
  -d '{
  "name": "updated-grader",
  "description": "updated description"
}'
```

<a id="响应字段"></a>

<a id="h-evo-evaluators-update-group-response"></a>

## 响应字段

HTTP 200。公共响应字段见[概览](../../api-overview.md)。

`data`null

更新评估器组成功。

<a id="响应示例"></a>

<a id="h-evo-evaluators-update-group-response-example"></a>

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

<a id="h-evo-evaluators-update-group-errors"></a>

## 错误码

| HTTP 状态码 | 错误码 | 说明 |
| --- | --- | --- |
| 400 | Eval.GraderGroupNotExist | 评估器组不存在、已删除或不属于当前业务空间。 |
| 400 | Eval.InnerCodingPresetOnly | 内部运行时评估器不支持此操作。 |
| 400 | Eval.GraderGroupNameDuplicated | 当前业务空间已有同名评估器组。 |
| 400 | Eval.InvalidParams | 未提供可更新的字段、名称为空白或字段长度超限。 |
