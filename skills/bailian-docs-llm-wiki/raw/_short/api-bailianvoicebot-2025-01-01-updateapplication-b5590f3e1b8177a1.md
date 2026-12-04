---
source_url: https://help.aliyun.com/zh/model-studio/api-bailianvoicebot-2025-01-01-updateapplication
---

# UpdateApplication - 修改语音机器人应用

修改语音机器人应用。

<a id="调试"></a>

<a id="api-detail-23"></a>

## 调试

您可以在OpenAPI Explorer中直接运行该接口，免去您计算签名的困扰。运行成功后，OpenAPI Explorer可以自动生成SDK代码示例。

[调试](https://api.aliyun.com/api/BailianVoiceBot/2025-01-01/UpdateApplication)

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
    

<table><thead><tr><th>操作</th><th>访问级别</th><th>资源类型</th><th>条件关键字</th><th>关联操作</th></tr></thead><tbody><tr><td>bailianvoicebot:UpdateApplication</td><td>update</td><td><div><div>*全部资源</div><div><code>*</code></div></div></td><td><ul>无</ul></td><td>无</td></tr></tbody></table>

<a id="请求参数"></a>

<a id="api-detail-36"></a>

## 请求参数

| 名称 | 类型 | 必填 | 描述 | 示例值 |
| --- | --- | --- | --- | --- |
| BusinessUnitId | string | 是 | 百炼业务空间 ID | llm-c11iig67g863rih8 |
| ApplicationId | string | 是 | 应用 ID | a395011f-a247-400f-bc69-28796749fd52 |
| Name | string | 是 | 应用名称 | 测试001 |
| Description | string | 否 | 应用描述 | 描述一下这个应用 |
| Concurrency | integer | 否 | 并发设置 | 10 |

<a id="返回参数"></a>

<a id="api-detail-41"></a>

## 返回参数

| 名称 | 类型 | 描述 | 示例值 |
| --- | --- | --- | --- |
|  | object | 返回结果 |  |
| Code | string | 状态码 | OK |
| HttpStatusCode | integer | http 状态码 | 200 |
| Message | string | 响应信息 | success |
| RequestId | string | 请求 ID | CF6D3484-19A1-5C77-863B-AC8B5754D37C |
| Data | string | 返回结果（应用 ID） | a395011f-a247-400f-bc69-28796749fd52 |

<a id="示例"></a>

<a id="api-detail-1"></a>

## 示例

正常返回示例

`JSON`格式

<a id="code-block"></a>

```text
{
  "Code": "OK",
  "HttpStatusCode": 200,
  "Message": "success",
  "RequestId": "CF6D3484-19A1-5C77-863B-AC8B5754D37C",
  "Data": "a395011f-a247-400f-bc69-28796749fd52\n"
}
```

<a id="错误码"></a>

<a id="h2-url-6"></a>

## 错误码

| HTTP status code | 错误码 | 错误信息 |
| --- | --- | --- |
| 400 | Parameter.Enumeration | The parameter %s must be one of the value of enumeration %s. |
| 400 | Parameter.Blank | The parameter %s must not be null or empty. |
| 400 | Parameter.Empty | The parameter %s may not be null or empty. |
| 400 | Parameter.Null | The parameter %s may not be null. |
| 403 | Permission.Unauthorized | You are not authorized to perform this action. %s privileges are required. |
| 404 | NotExists.InstanceId | The specified instance %s does not exist. |

访问[错误中心](https://api.aliyun.com/document/BailianVoiceBot/2025-01-01/errorCode)查看更多错误码。

<a id="变更历史"></a>

<a id="workbench-doc-change-demo"></a>

## 变更历史

| 变更时间 | 变更内容概要 | 操作 |
| --- | --- | --- |
| 2026-04-17 | OpenAPI 错误码发生变更 | [查看变更详情](https://api.aliyun.com/document/BailianVoiceBot/2025-01-01/UpdateApplication?updateTime=2026-04-17#workbench-doc-change-demo) |
| 2026-01-28 | 新增 OpenAPI | [查看变更详情](https://api.aliyun.com/document/BailianVoiceBot/2025-01-01/UpdateApplication?updateTime=2026-01-28#workbench-doc-change-demo) |
