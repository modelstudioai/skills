---
source_url: https://help.aliyun.com/zh/model-studio/evolution-api/datasets/export
---

# 导出评测集数据

导出草稿或已发布版本的样本。

<a id="接口"></a>

<a id="h-evo-datasets-export-endpoint"></a>

## 接口

POST`/api/v1/evolution/evalsets/{evalSetId}/versions/{versionId}/exports`

导出草稿或已发布版本的样本。使用返回的 data 作为 taskId 调用 GetEvalSetTask，待 status 为 SUCCESS 后读取 data.result.detail.downloadUrl。失败时查看 data.result.errorCode。

> **说明**
>
> 调用前需完成[认证](../../authentication-75b069f10872ba9c.md)中的 API Key 配置；错误处理见[错误码](../../errors-3b1e494e17877f95.md)。

<a id="路径参数"></a>

<a id="h-h-evo-datasets-export-path"></a>

## 路径参数

`evalSetId`string必填

评测集 ID。

`versionId`string必填

该评测集下的版本 ID，可从评测集详情获取。

<a id="请求体"></a>

<a id="h-h-evo-datasets-export-body"></a>

## 请求体

`fileType`string可选

EXCEL（默认，.xlsx）或 JSONL（.jsonl）。

<a id="请求示例"></a>

<a id="h-evo-datasets-export-request"></a>

## 请求示例

<a id="code-block"></a>

```bash
curl -X POST "https://{workspaceId}.cn-beijing.maas.aliyuncs.com/api/v1/evolution/evalsets/{evalSetId}/versions/{versionId}/exports" \
  -H "Authorization: Bearer $DASHSCOPE_API_KEY" \
  -H "Content-Type: application/json" \
  -d '{
  "fileType": "JSONL"
}'
```

<a id="响应字段"></a>

<a id="h-evo-datasets-export-response"></a>

## 响应字段

HTTP 200。公共响应字段见[概览](../../api-overview.md)。

`data`string

导出任务 ID。已受理时尚未生成下载链接。

<a id="响应示例"></a>

<a id="h-evo-datasets-export-response-example"></a>

## 响应示例

<a id="code-block-2"></a>

```json
{
  "requestId": "8a4c039b-632e-47e2-8cd1-5d94d0709a67",
  "success": true,
  "statusCode": 200,
  "data": "est_0123456789abcdef",
  "errorCode": null,
  "errorMsg": null
}
```

<a id="错误码"></a>

<a id="h-evo-datasets-export-errors"></a>

## 错误码

| HTTP 状态码 | 错误码 | 说明 |
| --- | --- | --- |
| 400 | Eval.EvalSetVersionNotExist | 版本不存在、与评测集不匹配或不在当前业务空间。 |
| 400 | Eval.InvalidParams | 文件格式不支持或版本正在发布。 |
