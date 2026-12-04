---
source_url: https://help.aliyun.com/zh/model-studio/api-bailianvoicebot-2025-01-01-createapplication
---

# CreateApplication

创建语音机器人应用。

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
| bailianvoicebot:CreateApplication | create | \*全部资源<br><br>`*` | 无 | 无 |

<a id="请求参数"></a>

<a id="api-detail-36"></a>

## 请求参数

<table><thead><tr><th><p><strong>名称</strong></p></th><th><p><strong>类型</strong></p></th><th><p><strong>必填</strong></p></th><th><p><strong>描述</strong></p></th><th><p><strong>示例值</strong></p></th></tr></thead><tbody><tr><td>BusinessUnitId</td><td><p>string</p></td><td><p>是</p></td><td><div><p>百炼业务空间 ID</p></div></td><td><p>llm-c11iig67g863rih8</p></td></tr><tr><td>Name</td><td><p>string</p></td><td><p>是</p></td><td><div><p>应用名称</p></div></td><td><p>测试001</p></td></tr><tr><td>Description</td><td><p>string</p></td><td><p>否</p></td><td><div><p>应用描述</p></div></td><td><p>描述一下这个应用</p></td></tr><tr><td>Concurrency</td><td><p>integer</p></td><td><p>否</p></td><td><div><p>并发数量</p></div></td><td><p>10</p></td></tr><tr><td>NluAccessType</td><td><p>string</p></td><td><p>否</p></td><td><div><p>Nlu 访问方式</p><ul><li><p>Managed</p></li></ul></div></td><td><p>MANAGED</p></td></tr></tbody></table>

<a id="返回参数"></a>

<a id="api-detail-41"></a>

## 返回参数

| 名称 | 类型 | 描述 | 示例值 |
| --- | --- | --- | --- |
|  | object | 返回数据 |  |
| Code | string | 接口状态码 | OK |
| HttpStatusCode | integer | http 状态码 | 200 |
| Message | string | 返回提示信息 | success |
| RequestId | string | 请求 ID | CF6D3484-19A1-5C77-863B-AC8B5754D37C |
| Data | string | 返回结果（应用 ID） | a395011f-a247-400f-bc69-28796749fd52 |

<a id="示例"></a>

<a id="api-detail-1"></a>

## 示例

正常返回示例

`JSON`格式

<a id="code-block"></a>

```json
{
  "Code": "OK",
  "HttpStatusCode": 200,
  "Message": "success",
  "RequestId": "CF6D3484-19A1-5C77-863B-AC8B5754D37C",
  "Data": "a395011f-a247-400f-bc69-28796749fd52"
}
```

<a id="错误码"></a>

<a id="h2-url-6"></a>

## 错误码

| HTTP status code | 错误码 | 错误信息 | 描述 |
| --- | --- | --- | --- |
| 400 | Parameter.Enumeration | The parameter %s must be one of the value of enumeration %s. |  |
| 400 | Parameter.Blank | The parameter %s must not be null or empty. |  |
| 400 | Parameter.Empty | The parameter %s may not be null or empty. |  |
| 400 | Parameter.Null | The parameter %s may not be null. |  |
| 403 | Permission.Unauthorized | You are not authorized to perform this action. %s privileges are required. |  |
| 404 | NotExists.InstanceId | The specified instance %s does not exist. |  |

访问[错误中心](https://api.aliyun.com/document/BailianVoiceBot/2025-01-01/errorCode)查看更多错误码。

<a id="变更历史"></a>

<a id="workbench-doc-change-demo"></a>

## 变更历史

更多信息，参考[变更详情](https://api.aliyun.com/document/BailianVoiceBot/2025-01-01/CreateApplication#workbench-doc-change-demo)。
