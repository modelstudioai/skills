---
source_url: https://help.aliyun.com/zh/model-studio/evolution-api/evaluators/get-group
---

# 查询评估器组详情

按组 ID 查询基本信息和最新发布版本号。

<a id="接口"></a>

<a id="h-evo-evaluators-get-group-endpoint"></a>

## 接口

GET`/api/v1/evolution/evaluators/groups/{graderGroupId}`

按组 ID 查询基本信息和最新发布版本号。

> **说明**
>
> 调用前需完成[认证](../../authentication-75b069f10872ba9c.md)中的 API Key 配置；错误处理见[错误码](../../errors-3b1e494e17877f95.md)。

<a id="路径参数"></a>

<a id="h-h-evo-evaluators-get-group-path"></a>

## 路径参数

`graderGroupId`string必填

评估器组 ID，取自创建评估器返回的 data 或组列表的 graderGroupId。请勿传入版本 ID。

<a id="请求示例"></a>

<a id="h-evo-evaluators-get-group-request"></a>

## 请求示例

<a id="code-block"></a>

```bash
curl -X GET "https://{workspaceId}.cn-beijing.maas.aliyuncs.com/api/v1/evolution/evaluators/groups/{graderGroupId}" \
  -H "Authorization: Bearer $DASHSCOPE_API_KEY"
```

<a id="响应字段"></a>

<a id="h-evo-evaluators-get-group-response"></a>

## 响应字段

HTTP 200。公共响应字段见[概览](../../api-overview.md)。

`data`object

包含以下子字段：

`graderGroupId`string

评估器组 ID，可用于查询组内版本。

`name`string

组名称和描述。

`description`string

组名称和描述。

`type`string

评估器类型、结果类型和来源。

`resultType`string

评估器类型、结果类型和来源。

`source`string

评估器类型、结果类型和来源。

`latestVersion`string

最新发布版本号。尚未发布时为 null。

`gmtCreate`integer

创建和修改时间，Unix 毫秒。

`gmtModified`integer

创建和修改时间，Unix 毫秒。

<a id="响应示例"></a>

<a id="h-evo-evaluators-get-group-response-example"></a>

## 响应示例

<a id="code-block-2"></a>

```json
{
  "requestId": "8a4c039b-632e-47e2-8cd1-5d94d0709a67",
  "success": true,
  "statusCode": 200,
  "data": {
    "graderGroupId": "egg_0123456789abcdef",
    "name": "doc-grader",
    "description": "doc grader",
    "type": "Code",
    "resultType": "Number",
    "source": "CUSTOM",
    "latestVersion": "V1",
    "gmtCreate": 1790000000000,
    "gmtModified": 1790000000000
  },
  "errorCode": null,
  "errorMsg": null
}
```

<a id="错误码"></a>

<a id="h-evo-evaluators-get-group-errors"></a>

## 错误码

| HTTP 状态码 | 错误码 | 说明 |
| --- | --- | --- |
| 400 | Eval.GraderGroupNotExist | 评估器组不存在、已删除或不属于当前业务空间。 |
