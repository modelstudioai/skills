---
source_url: https://help.aliyun.com/zh/model-studio/api-aimiaobi-2023-08-01-runaihelperwriting
---

# RunAiHelperWriting

妙笔：AI助手写作

<a id="接口说明"></a>

<a id="api-detail-51"></a>

## 接口说明

全妙产品支持 iframe 嵌入 具体请参考文档： [客户对接\_全妙公有云 iframe 定制方案](iframe-embedding-scheme-6f73b86f9f7bdf41.md)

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
| aimiaobi:RunAiHelperWriting | create | \*全部资源<br><br>`*` | 无 | 无 |

<a id="请求语法"></a>

<a id="api-detail-53"></a>

## 请求语法

<a id="code-block"></a>

```text
POST /quanmiao/aimiaobi/runAiHelperWriting HTTP/1.1
```

<a id="请求参数"></a>

<a id="api-detail-36"></a>

## 请求参数

| 名称 | 类型 | 必填 | 描述 | 示例值 |
| --- | --- | --- | --- | --- |
| WorkspaceId | string | 是 | [业务空间 ID](../application-api-reference/flow-agent-api/application-call/obtain-the-app-id-and-workspace-id.md) | llm-xxxxx |
| WritingScene | string | 是 | 写作场景：government(政务)、media(传媒)、market(营销)、office(办公)、custom(自定义) | media |
| WritingStyle | string | 是 | 写作文体唯一标识 KEY，可通过 [ListWritingStyles](api-aimiaobi-2023-08-01-listwritingstyles-00ef4732c20d15a3.md) 接口获取对应写作场景下的文体列表 | 通知 |
| Prompt | string | 是 | 提示词，需要帮写的主题 | 请帮我写一篇关于人工智能发展趋势的文章 |
| PromptMode | string | 否 | 提示词模式，如：PE：高级模式，Template：模板模式 | Template |
| DistributeWriting | boolean | 否 | 是否分步骤写作文体 | false |
| WritingParams | object | 否 | 上一次表单的写作参数，键值对形式 | {"wordCount": "1000", "tone": "formal"} |
|  | string | 否 | 写作参数 KEY VALUE | {"topic":"写作主题"} |

<a id="示例数据"></a>

<a id="api-detail-requestParamsDescription"></a>

## 示例数据

<a id="code-block-2"></a>

```json
{
    "WorkspaceId": "llm-xxx",
    "WritingScene": "office",
    "WritingStyle": "speech",
    "Prompt": "关于“人工智能伦理与社会影响”主题的演讲稿"
}
```

<a id="返回参数"></a>

<a id="api-detail-41"></a>

## 返回参数

| 名称 | 类型 | 描述 | 示例值 |
| --- | --- | --- | --- |
|  | object | Schema of Response |  |
| Header | object | SSE 响应头信息 |  |
| ErrorCode | string | 错误码 | InvalidParameter |
| ErrorMessage | string | 错误信息 | 参数错误 |
| Event | string | 事件类型 | result-generated |
| SessionId | string | 会话 ID | session-xxxxx |
| StatusCode | integer | 状态码 | 200 |
| TaskId | string | 任务 ID | task-xxxxx |
| TraceId | string | 链路追踪 ID | 1813ceee-7fe5-41b4-87e5-982a4d18cca5 |
| Payload | object | 响应载荷 |  |
| Output | object | 输出内容 |  |
| Text | string | 生成文本 | 人工智能正在深刻改变我们的生活... |
| WritingParams | object | AI 帮写的写作参数 | {"wordCount": "1000"} |
|  | string | KEY VALUE 形式的键值对 | {"topic":"写作主题xxx"} |
| Usage | object | Token 使用量 |  |
| InputTokens | integer | 输入 Token 数 | 256 |
| OutputTokens | integer | 输出 Token 数 | 1024 |
| TotalTokens | integer | 总 Token 数 | 1280 |
| RequestId | string | 请求 ID | 1813ceee-7fe5-41b4-87e5-982a4d18cca5 |
| HttpStatusCode | string | HTTP 状态码 | 200 |
| Code | string | 业务状态码 | successful |
| Message | string | 返回信息 | success |
| Success | boolean | 是否成功 | true |

<a id="示例"></a>

<a id="api-detail-1"></a>

## 示例

正常返回示例

`JSON`格式

<a id="code-block-3"></a>

```json
{
  "Header": {
    "ErrorCode": "InvalidParameter",
    "ErrorMessage": "参数错误",
    "Event": "result-generated",
    "SessionId": "session-xxxxx",
    "StatusCode": 200,
    "TaskId": "task-xxxxx",
    "TraceId": "1813ceee-7fe5-41b4-87e5-982a4d18cca5"
  },
  "Payload": {
    "Output": {
      "Text": "人工智能正在深刻改变我们的生活...",
      "WritingParams": {
        "key": "{\"topic\":\"写作主题xxx\"}"
      }
    },
    "Usage": {
      "InputTokens": 256,
      "OutputTokens": 1024,
      "TotalTokens": 1280
    }
  },
  "RequestId": "1813ceee-7fe5-41b4-87e5-982a4d18cca5",
  "HttpStatusCode": "200",
  "Code": "successful",
  "Message": "success",
  "Success": true
}
```

<a id="错误码"></a>

<a id="h2-url-6"></a>

## 错误码

访问[错误中心](https://api.aliyun.com/document/AiMiaoBi/2023-08-01/errorCode)查看更多错误码。

<a id="变更历史"></a>

<a id="workbench-doc-change-demo"></a>

## 变更历史

更多信息，参考[变更详情](https://api.aliyun.com/document/AiMiaoBi/2023-08-01/RunAiHelperWriting#workbench-doc-change-demo)。
