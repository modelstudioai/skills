---
source_url: https://help.aliyun.com/zh/model-studio/evolution-api/datasets/create-upload-policy
---

# 获取评测集文件上传凭证

获取上传评测集文件的临时 OSS 表单参数。

<a id="接口"></a>

<a id="h-evo-datasets-create-upload-policy-endpoint"></a>

## 接口

POST`/api/v1/evolution/evalsets/files/upload-policy`

仅在通过 CSV、XLS 或 XLSX 文件批量创建或追加评测集样本时需要。返回临时 OSS 表单参数；将返回的 `host`、`key`、`accessId`、`policy`、`signature` 及返回的 `securityToken` 提交到 OSS，上传成功后，将 `key` 填入创建并导入或追加导入请求的 `fileKeys`。不使用文件导入时，可改用[创建空评测集](../management/create-empty.md)和[添加评测集样本](../samples/create-row.md)接口。

> **说明**
>
> 调用前需完成[认证](../../authentication-75b069f10872ba9c.md)中的 API Key 配置；错误处理见[错误码](../../errors-3b1e494e17877f95.md)。

<a id="请求体"></a>

<a id="h-evo-datasets-create-upload-policy-body"></a>

## 请求体

`fileName`string必填

文件名，最多 128 字符，支持 .csv、.xls、.xlsx，不能包含路径分隔符。例 samples.csv。

<a id="请求示例"></a>

<a id="h-evo-datasets-create-upload-policy-request"></a>

## 请求示例

<a id="code-block"></a>

```bash
curl -X POST "https://{workspaceId}.cn-beijing.maas.aliyuncs.com/api/v1/evolution/evalsets/files/upload-policy" \
  -H "Authorization: Bearer $DASHSCOPE_API_KEY" \
  -H "Content-Type: application/json" \
  -d '{
  "fileName": "samples.csv"
}'
```

<a id="响应字段"></a>

<a id="h-evo-datasets-create-upload-policy-response"></a>

## 响应字段

HTTP 200。公共响应字段见[概览](../../api-overview.md)。

`data`object

业务数据。

`host`string

OSS 上传地址。

`key`string

对象 key。

`dir`string

服务端目录。

`accessId`string

OSSAccessKeyId 表单值。

`policy`string

上传策略。

`signature`string

上传签名。

`securityToken`string

存在时作为 x-oss-security-token 表单字段。

`expiredTime`integer

凭证到期时间，Unix 秒。签发后 30 分钟到期，以该字段为准。

`maxFileSize`integer

本次上传凭证允许的单文件大小上限，单位为字节。服务默认配置为 20 MiB，请以本字段返回值为准。

`objectStorageType`string

对象存储类型。

<a id="响应示例"></a>

<a id="h-evo-datasets-create-upload-policy-response-example"></a>

## 响应示例

<a id="code-block-2"></a>

```json
{
  "requestId": "8a4c039b-632e-47e2-8cd1-5d94d0709a67",
  "success": true,
  "statusCode": 200,
  "data": {
    "objectStorageType": "alioss",
    "host": "https://example-bucket.oss-cn-hangzhou.aliyuncs.com",
    "key": "evalSetImportFile/20261209/0123456789abcdef0123456789abcdef/ws-example123456789/123e4567-e89b-12d3-a456-426614174000.csv",
    "accessId": "<OSS_ACCESS_ID>",
    "policy": "<OSS_POLICY>",
    "signature": "<OSS_SIGNATURE>",
    "securityToken": "<OSS_SECURITY_TOKEN>",
    "expiredTime": 1796800000,
    "maxFileSize": 10485760
  },
  "errorCode": null,
  "errorMsg": null
}
```

<a id="错误码"></a>

<a id="h-evo-datasets-create-upload-policy-6"></a>

## 错误码

| HTTP 状态码 | 错误码 | 说明 |
| --- | --- | --- |
| 400 | Eval.SetFileInvalid | 文件类型、OSS key 或文件内容不符合要求。 |
