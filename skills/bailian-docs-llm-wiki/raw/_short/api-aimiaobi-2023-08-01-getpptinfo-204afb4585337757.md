---
source_url: https://help.aliyun.com/zh/model-studio/api-aimiaobi-2023-08-01-getpptinfo
---

# GetPptInfo

查询PPT任务信息

<a id="调试"></a>

<a id="api-doc-debug"></a>

## 调试

您可以在OpenAPI Explorer中直接运行该接口，免去您计算签名的困扰。运行成功后，OpenAPI Explorer可以自动生成SDK代码示例。

<a id="授权信息"></a>

<a id="api-detail-32"></a>

## 授权信息

下表是API对应的授权信息，可以在RAM权限策略语句的`Action`元素中使用，用来给RAM用户或RAM角色授予调用此API的权限。具体说明如下：

-   操作：是指具体的权限点。
    
-   访问级别：是指每个操作的访问级别，取值为写入（Write）、读取（Read）或列出（List）。
    
-   资源类型：是指操作中支持授权的资源类型。具体说明如下：
    
    -   对于必选的资源类型，用前面加 \* 表示。
    -   对于不支持资源级授权的操作，用`全部资源`表示。
-   条件关键字：是指云产品自身定义的条件关键字。
    
-   关联操作：是指成功执行操作所需要的其他权限。操作者必须同时具备关联操作的权限，操作才能成功。
    

| 操作 | 访问级别 | 资源类型 | 条件关键字 | 关联操作 |
| --- | --- | --- | --- | --- |
| aimiaobi:GetPptInfo | create | \*全部资源<br><br>`*` | 无 | 无 |

<a id="请求语法"></a>

<a id="api-detail-53"></a>

## 请求语法

<a id="code-block"></a>

```text
POST  HTTP/1.1
```

<a id="请求参数"></a>

<a id="api-detail-36"></a>

## 请求参数

| 名称 | 类型 | 必填 | 描述 | 示例值 |
| --- | --- | --- | --- | --- |
| WorkspaceId | string | 否 | 业务空间 ID | llm-2setzb9xb8mx6vss |
| ExternalUserId | string | 否 |  | abc |
| TaskId | string | 否 | PPT 任务的 ID | 1f178f22-ec52-467d-8489-eef4468x0240 |

<a id="返回参数"></a>

<a id="api-detail-41"></a>

## 返回参数

| 名称 | 类型 | 描述 | 示例值 |
| --- | --- | --- | --- |
|  | object | Schema of Response |  |
| RequestId | string | Id of the request | xxxxx |
| Success | boolean | 此次请求是否成功 | true |
| Code | string | 错误码 | DataNotExists |
| Message | string | 错误消息 | 错误消息 |
| HttpStatusCode | integer | http 错误码 | 400 |
| Data | object | 数据对象 |  |
| TaskId | string | PPT 任务的 ID | xxx-xxx-xx |
| Query | string | PPT 任务的输入信息 | 关于班会主题的PPT |
| PptProcessId | string | PPT 流程 ID | 11231232 |
| PptArtifactId | string | PPT 作品 ID | 5423431 |
| PptArtifactCover | string |  | [http://a.com/xxx.jpeg](http://a.com/xxx.jpeg) |
| ExportTaskId | string | 导出任务的 key | xxx-xxx-xx |
| ExportFileLink | array | 导出文件链接 |  |
|  | string | 文件链接 | [http://xxx.com/a.pptx](http://xxx.com/a.pptx) |

<a id="示例"></a>

<a id="api-detail-1"></a>

## 示例

正常返回示例

`JSON`格式

<a id="code-block-2"></a>

```json
{
  "RequestId": "xxxxx",
  "Success": true,
  "Code": "DataNotExists",
  "Message": "错误消息",
  "HttpStatusCode": 400,
  "Data": {
    "TaskId": "xxx-xxx-xx",
    "Query": "关于班会主题的PPT",
    "PptProcessId": "11231232",
    "PptArtifactId": "5423431",
    "PptArtifactCover": "http://a.com/xxx.jpeg",
    "ExportTaskId": "xxx-xxx-xx",
    "ExportFileLink": [
      "http://xxx.com/a.pptx"
    ]
  }
}
```

<a id="错误码"></a>

<a id="h2-url-6"></a>

## 错误码

访问[错误中心](https://api.aliyun.com/document/AiMiaoBi/2023-08-01/errorCode)查看更多错误码。

<a id="变更历史"></a>

<a id="workbench-doc-change-demo"></a>

## 变更历史

更多信息，参考[变更详情](https://api.aliyun.com/document/AiMiaoBi/2023-08-01/GetPptInfo#workbench-doc-change-demo)。
