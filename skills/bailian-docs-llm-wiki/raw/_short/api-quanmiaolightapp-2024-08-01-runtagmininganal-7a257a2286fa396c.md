---
source_url: https://help.aliyun.com/zh/model-studio/api-quanmiaolightapp-2024-08-01-runtagmininganalysis
---

# RunTagMiningAnalysis - 标签挖掘分析

轻应用-标签挖掘。

<a id="调试"></a>

<a id="api-detail-23"></a>

## 调试

您可以在OpenAPI Explorer中直接运行该接口，免去您计算签名的困扰。运行成功后，OpenAPI Explorer可以自动生成SDK代码示例。

[调试](https://api.aliyun.com/api/QuanMiaoLightApp/2024-08-01/RunTagMiningAnalysis)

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
    

<table><thead><tr><th>操作</th><th>访问级别</th><th>资源类型</th><th>条件关键字</th><th>关联操作</th></tr></thead><tbody><tr><td>quanmiaolightapp:RunTagMiningAnalysis</td><td>create</td><td><div><div>*全部资源</div><div><code>*</code></div></div></td><td><ul>无</ul></td><td>无</td></tr></tbody></table>

<a id="请求语法"></a>

<a id="api-detail-53"></a>

## 请求语法

<a id="code-block"></a>

```text
POST /{workspaceId}/quanmiao/lightapp/runTagMiningAnalysis HTTP/1.1
```

<a id="请求参数"></a>

<a id="api-detail-36"></a>

## 请求参数

| 名称 | 类型 | 必填 | 描述 | 示例值 |
| --- | --- | --- | --- | --- |
| workspaceId | string | 是 | [业务空间 ID](../application-api-reference/flow-agent-api/application-call/obtain-the-app-id-and-workspace-id.md) | w-08a4a3ba7104917c |
| modelId | string | 否 | 模型 ID | qwen-max |
| businessType | string | 否 | 业务类型 | clueMining |
| taskDescription | string | 否 | 任务描述 | 给你一条待分析文本数据，请你按照标签体系来对数据进行打标。 |
| content | string | 是 | 待分析文本 | 待分析文本 |
| tags | array<object> | 否 | 标签体系列表 |  |
|  | object | 否 | 标签对象 |  |
| tagName | string | 否 | 标签名称 | xxxx |
| tagDefinePrompt | string | 否 | 标签定义提示词 | xxxx |
| extraInfo | string | 否 | 额外信息 | 额外信息 |
| outputFormat | string | 否 | 输出格式 | 请返回如下JSON格式，{"key1":"","key2":""} |
| apiKey | string | 否 | 集成接入的 API 密钥。获取[API- KEY](../model-api-reference/preparations/get-api-key.md) | 8de1d655ee27496c88b320fbcbc15d73 |

<a id="返回参数"></a>

<a id="api-detail-41"></a>

## 返回参数

| 名称 | 类型 | 描述 | 示例值 |
| --- | --- | --- | --- |
|  | object | 响应 |  |
| header | object | 消息头 |  |
| errorCode | string | 错误码 code | AccessForbidden |
| errorMessage | string | 错误描述 | 错误信息 |
| event | string | 事件 | task-finished |
| sessionId | string | 会话唯一标识 | xxxx |
| taskId | string | 任务唯一标识 | xxxx |
| traceId | string | 全链路唯一标识 | xxxxx |
| payload | object | 消息体 |  |
| output | object | 输出结果 |  |
| text | string | 输出摘要文本 | 大模型输出文本 |
| usage | object | token 消耗 |  |
| inputTokens | long | 输入 token | 100 |
| outputTokens | long | 输出 token | 100 |
| totalTokens | long | 总 token | 200 |
| requestId | string | Id of the request | 085BE2D2-BB7E-59A6-B688-F2CB32124E7F |

<a id="示例"></a>

<a id="api-detail-1"></a>

## 示例

正常返回示例

`JSON`格式

<a id="code-block-2"></a>

```text
{
  "header": {
    "errorCode": "AccessForbidden",
    "errorMessage": "错误信息",
    "event": "task-finished",
    "sessionId": "xxxx",
    "taskId": "xxxx",
    "traceId": "xxxxx"
  },
  "payload": {
    "output": {
      "text": "大模型输出文本"
    },
    "usage": {
      "inputTokens": 100,
      "outputTokens": 100,
      "totalTokens": 200
    }
  },
  "requestId": "085BE2D2-BB7E-59A6-B688-F2CB32124E7F"
}
```

<a id="错误码"></a>

<a id="h2-url-6"></a>

## 错误码

| HTTP status code | 错误码 | 错误信息 | 描述 |
| --- | --- | --- | --- |
| 403 | NoPermission | You are not authorized to perform this action , Please check the assignment of the workspaceId. | 请检查workspaceId的赋值 |

访问[错误中心](https://api.aliyun.com/document/QuanMiaoLightApp/2024-08-01/errorCode)查看更多错误码。
