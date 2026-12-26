---
source_url: https://help.aliyun.com/zh/model-studio/evolution-api/datasets/get
---

# 查询评测集详情

查询评测集字段定义和最近版本。

<a id="接口"></a>

<a id="h-evo-datasets-get-endpoint"></a>

## 接口

GET`/api/v1/evolution/evalsets/{evalSetId}`

返回评测集信息及版本列表，可据此获取草稿或已发布版本 ID。

> **说明**
>
> 调用前需完成[认证](../../authentication-75b069f10872ba9c.md)中的 API Key 配置；错误处理见[错误码](../../errors-3b1e494e17877f95.md)。

<a id="路径参数"></a>

<a id="h-evo-datasets-get-path"></a>

## 路径参数

`evalSetId`string必填

评测集 ID，取自创建或列表接口的 evalSetId。

<a id="请求示例"></a>

<a id="h-evo-datasets-get-request"></a>

## 请求示例

<a id="code-block"></a>

```bash
curl "https://{workspaceId}.cn-beijing.maas.aliyuncs.com/api/v1/evolution/evalsets/es_0123456789abcdef" \
  -H "Authorization: Bearer $DASHSCOPE_API_KEY"
```

<a id="响应字段"></a>

<a id="h-evo-datasets-get-response"></a>

## 响应字段

HTTP 200。公共响应字段见[概览](../../api-overview.md)。

`data`object

业务数据。

`dataset`EvalSet

评测集信息。

`evalSetId`string

ID、名称、描述和评测集类型。

`name`string

ID、名称、描述和评测集类型。

`description`string

ID、名称、描述和评测集类型。

`type`string

ID、名称、描述和评测集类型。

`fieldSchemas`array<FieldSchema>

字段定义。

`gmtCreate`integer

Unix 毫秒。

`gmtModified`integer

Unix 毫秒。

`consoleSource`string

若有，表示创建来源。

`extras`object

可包含 versionCount、latestVersionItemCount、nextVersion、versions。versions 最多包含最近 10 个版本。versionCount 为该数组的条数。

`versions`array<EvalSetVersion>

按版本创建顺序从新到旧返回最多 10 项，包含各版本状态。本接口无版本翻页参数，后续调用请保存创建和发布回执中的版本 ID。

`evalSetId`string

评测集 ID、版本 ID、版本号及说明。

`versionId`string

评测集 ID、版本 ID、版本号及说明。

`version`string

评测集 ID、版本 ID、版本号及说明。

`description`string

评测集 ID、版本 ID、版本号及说明。

`status`string

Draft、Publishing、Published。

`fieldSchemas`array<FieldSchema>

当前版本字段定义。

`gmtCreate`integer

Unix 毫秒。

`gmtModified`integer

Unix 毫秒。

`extras`object

可包含 dataCount、publishing、latestImportTask、storageConfig。

<a id="响应示例"></a>

<a id="h-evo-datasets-get-response-example"></a>

## 响应示例

<a id="code-block-2"></a>

```json
{
  "requestId": "8a4c039b-632e-47e2-8cd1-5d94d0709a67",
  "success": true,
  "statusCode": 200,
  "data": {
    "dataset": {
      "evalSetId": "es_0123456789abcdef",
      "name": "问答评测集",
      "type": "Common",
      "description": "用于问答评测",
      "fieldSchemas": [
        {
          "key": "input",
          "name": "输入",
          "dataType": "String",
          "required": true
        },
        {
          "key": "reference",
          "name": "参考答案",
          "dataType": "String",
          "required": true
        }
      ]
    },
    "versions": [
      {
        "evalSetId": "es_0123456789abcdef",
        "versionId": "esv_0123456789abcdef",
        "status": "Draft",
        "fieldSchemas": [
          {
            "key": "input",
            "name": "输入",
            "dataType": "String",
            "required": true
          },
          {
            "key": "reference",
            "name": "参考答案",
            "dataType": "String",
            "required": true
          }
        ]
      },
      {
        "evalSetId": "es_0123456789abcdef",
        "versionId": "esv_abcdef0123456789",
        "status": "Published",
        "fieldSchemas": [
          {
            "key": "input",
            "name": "输入",
            "dataType": "String",
            "required": true
          },
          {
            "key": "reference",
            "name": "参考答案",
            "dataType": "String",
            "required": true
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

<a id="h-evo-datasets-get-6"></a>

## 错误码

| HTTP 状态码 | 错误码 | 说明 |
| --- | --- | --- |
| 400 | Eval.EvalSetNotExist | 评测集不存在或不在当前工作空间。 |
