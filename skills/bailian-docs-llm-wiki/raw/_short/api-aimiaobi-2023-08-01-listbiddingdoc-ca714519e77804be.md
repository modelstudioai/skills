---
source_url: https://help.aliyun.com/zh/model-studio/api-aimiaobi-2023-08-01-listbiddingdoc
---

# ListBiddingDoc - 列出标书写作任务

<a id="调试"></a>

<a id="api-detail-23"></a>

## 调试

您可以在OpenAPI Explorer中直接运行该接口，免去您计算签名的困扰。运行成功后，OpenAPI Explorer可以自动生成SDK代码示例。

[调试](https://api.aliyun.com/api/AiMiaoBi/2023-08-01/ListBiddingDoc)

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
    

<table><thead><tr><th>操作</th><th>访问级别</th><th>资源类型</th><th>条件关键字</th><th>关联操作</th></tr></thead><tbody><tr><td>aimiaobi:ListBiddingDoc</td><td>list</td><td><div><div>*全部资源</div><div><code>*</code></div></div></td><td><ul>无</ul></td><td>无</td></tr></tbody></table>

<a id="请求参数"></a>

<a id="api-detail-36"></a>

## 请求参数

| 名称 | 类型 | 必填 | 描述 | 示例值 |
| --- | --- | --- | --- | --- |
| WorkspaceId | string | 否 | [业务空间 ID](../application-api-reference/flow-agent-api/application-call/obtain-the-app-id-and-workspace-id.md) | llm-xx |
| TaskName | string | 否 | 任务名称定义 | 任务名称 |
| TaskStatus | integer | 否 | 任务状态 | 0-waiting、1-running、2-success、3-pause、4-fail |
| CreateTimeStart | string | 否 | 起始创建时间，时间戳形式。 | 2023-02-19 07:28:11 |
| CreateTimeEnd | string | 否 | 截止创建时间，时间戳形式。 | 2023-03-18 02:00:00 |
| Current | integer | 否 | 当前页码 | 1 |
| Size | integer | 否 | 每页条数：默认 10 | 10 |
| Skip | integer | 否 | 废弃 | null |
| MaxResults | integer | 否 | 废弃 | null |
| NextToken | string | 否 | 废弃 | null |

<a id="返回参数"></a>

<a id="api-detail-41"></a>

## 返回参数

| 名称 | 类型 | 描述 | 示例值 |
| --- | --- | --- | --- |
|  | object | Schema of Response |  |
| RequestId | string | Id of the request | 1813ceee-7fe5-41b4-87e5-982a4d18cca5 |
| Code | string | 状态码 | success |
| HttpStatusCode | integer | http 状态码 | 200 |
| Message | string | 错误说明 | success |
| Success | boolean | 是否成功：true 成功，false 失败 | true |
| MaxResults | integer | 废弃 | null |
| NextToken | string | 废弃 | null |
| TotalCount | integer | 废弃 | null |
| Current | integer | 当前页码 | 1 |
| Size | integer | 每页条数 | 10 |
| Total | integer | 总记录数 | 10 |
| Data | array<object> | 返回数据 |  |
| Data | object | 业务数据 |  |
| TaskId | string | 任务 ID。 | 3f7045e099474ba28ceca1b4eb6d6e21 |
| TaskName | string | 任务名称 | 任务名称 |
| TaskStatus | integer | 任务状态 | 1 |
| CreateTimeStart | string | 创建时间-开始范围，格式：yyyy-MM-dd HH:mm:ss | 2023-03-18 02:00:00 |
| TaskStep | string | 任务阶段 | analysis writing |

<a id="示例"></a>

<a id="api-detail-1"></a>

## 示例

正常返回示例

`JSON`格式

<a id="code-block"></a>

```text
{
  "RequestId": "1813ceee-7fe5-41b4-87e5-982a4d18cca5",
  "Code": "success",
  "HttpStatusCode": 200,
  "Message": "success",
  "Success": true,
  "MaxResults": 0,
  "NextToken": null,
  "TotalCount": 0,
  "Current": 1,
  "Size": 10,
  "Total": 10,
  "Data": [
    {
      "TaskId": "3f7045e099474ba28ceca1b4eb6d6e21",
      "TaskName": "任务名称",
      "TaskStatus": 1,
      "CreateTimeStart": "2023-03-18 02:00:00\n",
      "TaskStep": "analysis\nwriting"
    }
  ]
}
```

<a id="错误码"></a>

<a id="h2-url-6"></a>

## 错误码

| HTTP status code | 错误码 | 错误信息 | 描述 |
| --- | --- | --- | --- |
| 403 | NoPermission | You are not authorized to perform this action. | 请检查workspaceId的赋值 |

访问[错误中心](https://api.aliyun.com/document/AiMiaoBi/2023-08-01/errorCode)查看更多错误码。
