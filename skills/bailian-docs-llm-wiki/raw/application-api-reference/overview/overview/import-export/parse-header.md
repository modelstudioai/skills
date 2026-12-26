---
source_url: https://help.aliyun.com/zh/model-studio/evolution-api/datasets/parse-header
---

# 解析评测集文件表头

读取已上传文件的源列名和顺序。

<a id="接口"></a>

<a id="h-evo-datasets-parse-header-endpoint"></a>

## 接口

POST`/api/v1/evolution/evalsets/files/parse-header`

文件上传到 OSS 后，调用此接口读取源列名和顺序，用于预览或设置导入映射。支持 CSV、XLS、XLSX。

> **说明**
>
> 调用前需完成[认证](../../authentication-75b069f10872ba9c.md)中的 API Key 配置；文件需使用[获取评测集文件上传凭证](create-upload-policy.md)返回的 `data.key` 并已上传到 OSS。错误处理见[错误码](../../errors-3b1e494e17877f95.md)。

<a id="请求体"></a>

<a id="h-evo-datasets-parse-header-body"></a>

## 请求体

`fileKey`string必填

上传凭证返回的完整 `data.key`。文件须已上传。

<a id="请求示例"></a>

<a id="h-evo-datasets-parse-header-request"></a>

## 请求示例

<a id="code-block"></a>

```bash
curl -X POST "https://{workspaceId}.cn-beijing.maas.aliyuncs.com/api/v1/evolution/evalsets/files/parse-header" \
  -H "Authorization: Bearer $DASHSCOPE_API_KEY" \
  -H "Content-Type: application/json" \
  -d '{"fileKey": "{fileKey}"}'
```

<a id="响应字段"></a>

<a id="h-evo-datasets-parse-header-response"></a>

## 响应字段

HTTP 200。公共响应字段见[概览](../../api-overview.md)。

`data`object

业务数据。

`columns`array<object>

按源文件顺序返回的列信息数组。每个对象包含 `columnIndex`（integer，从 0 开始）和 `name`（string，源列名）。

<a id="响应示例"></a>

<a id="h-evo-datasets-parse-header-response-example"></a>

## 响应示例

<a id="code-block-2"></a>

```json
{
  "requestId": "{requestId}",
  "success": true,
  "statusCode": 200,
  "data": {
    "columns": [
      {
        "columnIndex": 0,
        "name": "question"
      },
      {
        "columnIndex": 1,
        "name": "answer"
      }
    ]
  }
}
```

<a id="错误码"></a>

<a id="h-evo-datasets-parse-header-6"></a>

## 错误码

| HTTP 状态码 | 错误码 | 说明 |
| --- | --- | --- |
| 400 | Eval.InvalidParams | 请求体缺失必要字段或格式非法。 |
| 400 | Eval.EvalSetFileNotExist | 尚未上传该文件。 |
| 400 | Eval.SetFileInvalid | 文件 key 不符合要求、文件超出大小限制或表头无法读取。 |

其余鉴权错误见[公共错误码](../../errors-3b1e494e17877f95.md)。
