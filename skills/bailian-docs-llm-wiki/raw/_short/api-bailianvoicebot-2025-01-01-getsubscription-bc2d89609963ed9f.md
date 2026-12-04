---
source_url: https://help.aliyun.com/zh/model-studio/api-bailianvoicebot-2025-01-01-getsubscription
---

# GetSubscription

获取MQ配置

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
| bailianvoicebot:GetSubscription | get | \*全部资源<br><br>`*` | 无 | 无 |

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
| BusinessUnitId | string | 否 | 百炼业务空间 ID | llm-3pptowd2olrctsvc |

<a id="返回参数"></a>

<a id="api-detail-41"></a>

## 返回参数

| 名称 | 类型 | 描述 | 示例值 |
| --- | --- | --- | --- |
|  | object | Schema of Response |  |
| Code | string | 接口状态码 | OK |
| HttpStatusCode | integer | http 状态码 | 200 |
| Message | string | 错误信息 | Instance llm-zzu528i29ecnprcl does not exist. |
| RequestId | string | 请求 ID | D771A1B6-3D5F-174A-BEE1-98CE1000D337 |
| Data | object | 订阅信息 |  |
| InstanceId | string | 百炼业务空间 ID | llm-3pptowd2olrctsvc |
| Disabled | boolean | 是否禁用：0-启用，1-禁用 | 0 |
| MqType | string | 消息推送类型 | ROCKET\_MQ\_4 |
| Endpoint | string | 接入点(使用 ROCKET\_MQ\_4、ROCKET\_MQ\_5 时必填) | rmq-cn-l4p89zajz67.cn-hangzhou.rmq.aliyuncs.com:8080 |
| Topic | string | 队列 topic(使用 ROCKET\_MQ\_4、ROCKET\_MQ\_5 时必填) | test |
| UserName | string | 用户名(使用 ROCKET\_MQ\_5 时必填) | username |
| Password | string | 密码(使用 ROCKET\_MQ\_5 时必填) | pwd |
| MqInstanceId | string | MQ 实例 ID(使用 ROCKET\_MQ\_5 时必填) | rmq-cn-l4p89zajz67.cn |
| ProducerId | string | 生产者标识(使用 ROCKET\_MQ\_4 时必填) | PID\_Webhook |
| EventList | array<object> | 订阅事件列表 |  |
|  | object | 订阅事件对象 |  |
| Name | string | 订阅内容 | Released |
| DisplayName | string | 订阅内容显示名称 | 通话结束 |
| Disabled | boolean | 是否推送 | false |
| Params | array | 动态错误参数列表 |  |
|  | string | 动态错误参数 | llm-zop7ukgtksltamo4 |

<a id="示例"></a>

<a id="api-detail-1"></a>

## 示例

正常返回示例

`JSON`格式

<a id="code-block-2"></a>

```json
{
  "Code": "OK",
  "HttpStatusCode": 200,
  "Message": "Instance llm-zzu528i29ecnprcl does not exist.",
  "RequestId": "D771A1B6-3D5F-174A-BEE1-98CE1000D337",
  "Data": {
    "InstanceId": "llm-3pptowd2olrctsvc",
    "Disabled": true,
    "MqType": "ROCKET_MQ_4",
    "Endpoint": "rmq-cn-l4p89zajz67.cn-hangzhou.rmq.aliyuncs.com:8080",
    "Topic": "test",
    "UserName": "username",
    "Password": "pwd",
    "MqInstanceId": "rmq-cn-l4p89zajz67.cn",
    "ProducerId": "PID_Webhook",
    "EventList": [
      {
        "Name": "Released",
        "DisplayName": "通话结束",
        "Disabled": false
      }
    ]
  },
  "Params": [
    "llm-zop7ukgtksltamo4"
  ]
}
```

<a id="错误码"></a>

<a id="h2-url-6"></a>

## 错误码

访问[错误中心](https://api.aliyun.com/document/BailianVoiceBot/2025-01-01/errorCode)查看更多错误码。

<a id="变更历史"></a>

<a id="workbench-doc-change-demo"></a>

## 变更历史

更多信息，参考[变更详情](https://api.aliyun.com/document/BailianVoiceBot/2025-01-01/GetSubscription#workbench-doc-change-demo)。
