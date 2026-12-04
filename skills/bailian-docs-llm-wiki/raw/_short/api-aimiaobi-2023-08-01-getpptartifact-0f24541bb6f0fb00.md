---
source_url: https://help.aliyun.com/zh/model-studio/api-aimiaobi-2023-08-01-getpptartifact
---

# GetPptArtifact

查询PPT作品信息。

<a id="接口说明"></a>

<a id="api-detail-51"></a>

## 接口说明

接入说明：

-   当前接口为 HTTP-SSE 协议。
-   由于 OpenAPI 门户目前对 SSE 推理协议不兼容（无法直接调试），接口 SDK 方式调用示例（支持 Java、Python 版本的 sdk）请参考 [PPT 生成最佳实践文档](ppt-generation-best-practices-019a3b75f1392a3a.md)。
-   其中获取 Java 异步 SDK 的最新版本： [请点击链接获取](https://api.aliyun.com/api-tools/sdk/AiMiaoBi?spm=a2c4g.11186623.0.0.4cd3170d7rccDC&version=2023-08-01&language=java-async-tea&tab=primer-doc)。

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
| aimiaobi:GetPptArtifact | get | \*全部资源<br><br>`*` | 无 | 无 |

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
| WorkspaceId | string | 否 | 业务空间 ID | llm-az2gglxxxx |
| PptArtifactId | integer | 否 | PPT 作品 ID | 5232136 |
| ExternalUserId | string | 否 |  | abc |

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
| Data | object | 任务响应对象 |  |
| CreateTime | string | 更新日期 | 2024-11-25 11:40:50 |
| Id | integer | 文档唯一标识 | 10 |
| Title | string | 标题 | 内容标题 |
| UpdateTime | string | 更新日期 | 2024-11-25 11:40:50 |
| FileKey | string | 后端业务存储本次规则库解析结果的路径。 | oss://default/oss-bucket-name/aimiaobi/2021/07/01/1625126400000/1.docx |
| FileAttr | object | 文件属性 |  |
| FileName | string | 文件名称 | xxx.pptx |
| Width | integer | 宽度 | 800 |
| TmpUrl | string | 视频文件临时访问 URL。1 小时过期 | [http://www.example.com/xxx.pptx](http://www.example.com/xxx.pptx) |
| Height | integer | 高度 | 600 |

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
    "CreateTime": "2024-11-25 11:40:50",
    "Id": 10,
    "Title": "内容标题\n\n",
    "UpdateTime": "2024-11-25 11:40:50",
    "FileKey": "oss://default/oss-bucket-name/aimiaobi/2021/07/01/1625126400000/1.docx",
    "FileAttr": {
      "FileName": "xxx.pptx",
      "Width": 800,
      "TmpUrl": "http://www.example.com/xxx.pptx",
      "Height": 600
    }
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

更多信息，参考[变更详情](https://api.aliyun.com/document/AiMiaoBi/2023-08-01/GetPptArtifact#workbench-doc-change-demo)。
