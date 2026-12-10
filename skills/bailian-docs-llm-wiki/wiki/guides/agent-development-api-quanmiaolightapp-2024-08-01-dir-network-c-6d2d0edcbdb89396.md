# agent development api quanmiaolightapp 2024 08 01 dir network c 6d2d0edcbdb89396

本页整理百炼「轻应用（QuanMiaoLightApp）」2024-08-01 版本 API 中**网络内容安全审核**目录下的接口能力与调用方式。该目录当前仅包含一个接口 `RunNetworkContentAudit`，用于按自定义标签体系对文本进行打标式内容审核，返回审核结论文本与 token 消耗。内容基于 [网络内容安全审核](../../raw/_short/api-quanmiaolightapp-2024-08-01-dir-network-cont-8c80be843cf64c53.md) 目录页与 [RunNetworkContentAudit - 网络内容安全审核](../../raw/_short/api-quanmiaolightapp-2024-08-01-runnetworkconten-4a36079ab20443dc.md) 接口详情页。

## 接口概览

| 项目 | 说明 |
| --- | --- |
| 产品 / 版本 | QuanMiaoLightApp / 2024-08-01 |
| 接口名 | `RunNetworkContentAudit` |
| 功能 | 轻应用－网络内容审核，按标签体系对待分析文本打标 |
| 请求方式 | `POST /{workspaceId}/quanmiao/lightapp/runNetworkContentAudit` |
| RAM Action | `quanmiaolightapp:RunNetworkContentAudit`（资源类型：全部资源 `*`，无条件关键字与关联操作） |

目录结构见 [网络内容安全审核](../../raw/_short/api-quanmiaolightapp-2024-08-01-dir-network-cont-8c80be843cf64c53.md)，其下仅列出该一个子接口。

## 支持的模型与能力

- **模型选择**：通过 `modelId` 指定，文档示例值为 `qwen-max`；该参数为**非必填**，原文未说明缺省时使用的模型。
- **审核逻辑可定制**：由 `taskDescription`（任务描述）+ `tags`（标签名称与标签定义提示词）+ `outputFormat`（输出格式约束）共同决定，本质是"提示词驱动的打标"，而非固定内置的违规类目。
- **输出**：`payload.output.text` 为模型输出的文本（通常为按 `outputFormat` 约定的 JSON 字符串），需业务侧自行解析。

> **注意**：`businessType` 的示例值为 `clueMining`（线索挖掘），与"网络内容安全审核"语义不一致，疑为同系列轻应用文档复用示例。实际取值请以业务约定或控制台配置为准，不要直接照抄示例。

## 关键参数

### 请求参数

| 名称 | 类型 | 必填 | 说明 |
| --- | --- | --- | --- |
| `workspaceId` | string | 是 | 路径参数，百炼业务空间唯一标识，如 `llm-xx` |
| `content` | string | 是 | 待分析文本 |
| `modelId` | string | 否 | 模型 ID，示例 `qwen-max` |
| `businessType` | string | 否 | 业务类型 |
| `taskDescription` | string | 否 | 任务描述，例如"按照标签体系对数据进行打标" |
| `tags` | array\<object\> | 否 | 标签体系列表 |
| `tags[].tagName` | string | 否 | 标签名称 |
| `tags[].tagDefinePrompt` | string | 否 | 标签定义提示词，决定该标签的判定标准 |
| `outputFormat` | string | 否 | 输出格式约束，如 `请返回如下JSON格式，{"key1":"","key2":""}` |
| `extraInfo` | string | 否 | 额外信息 |
| `apiKey` | string | 否 | 集成接入的 API 密钥（`sk-` 开头） |

### 返回结构

```json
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
    "output": { "text": "xxxx" },
    "usage": { "inputTokens": 100, "outputTokens": 100, "totalTokens": 200 }
  },
  "requestId": "5D0E915E-655D-59A8-894F-93873F73AAE5"
}
```

- `header.event`：事件类型，任务完成为 `task-finished`；可据此判断流式/异步事件阶段。
- `header.errorCode` / `errorMessage`：业务级错误信息，**与 HTTP 状态码独立**，需单独判断。
- `payload.usage`：`inputTokens` / `outputTokens` / `totalTokens`，用于计费与用量统计。
- `requestId`、`header.traceId`：排障时提供给支持方的定位标识。

> **注意**：上述为原文的"正常返回示例"，但其中 `errorCode` 仍填充了 `AccessForbidden`、`errorMessage` 为"错误信息"，属文档示例占位值。成功调用时这两个字段应为空，不要以示例字面值作为成功判定依据；请以 `header.event == "task-finished"` 且 `errorCode` 为空作为成功条件。

## 使用方式

1. **准备 workspaceId**：在百炼控制台获取业务空间标识，作为 URL 路径的一部分。
2. **配置权限**：为 RAM 用户/角色授予 `quanmiaolightapp:RunNetworkContentAudit`；该操作不支持资源级授权，授权资源需写 `*`。
3. **发起调用**：

```http
POST /{workspaceId}/quanmiao/lightapp/runNetworkContentAudit HTTP/1.1
```

```json
{
  "modelId": "qwen-max",
  "taskDescription": "给你一条待分析文本数据，请你按照标签体系来对数据进行打标。",
  "content": "<待审核文本>",
  "tags": [
    { "tagName": "广告导流", "tagDefinePrompt": "文本中包含引导添加联系方式或跳转外部链接的内容" }
  ],
  "outputFormat": "请返回如下JSON格式，{\"tag\":\"\",\"reason\":\"\"}",
  "apiKey": "sk-xxxxxxxx"
}
```

（请求体为按参数表拼装的示意，字段含义以 [RunNetworkContentAudit - 网络内容安全审核](../../raw/_short/api-quanmiaolightapp-2024-08-01-runnetworkconten-4a36079ab20443dc.md) 为准。）

4. **免签名调试**：在 OpenAPI Explorer 中直接运行 `https://api.aliyun.com/api/QuanMiaoLightApp/2024-08-01/RunNetworkContentAudit`，可自动生成各语言 SDK 示例代码，推荐先用其验证参数与标签效果，再接入生产。
5. **解析结果**：读取 `payload.output.text`，按 `outputFormat` 约定反序列化；同时记录 `usage` 用于成本核算。

## 错误码

| HTTP 状态码 | 错误码 | 错误信息 | 处理建议 |
| --- | --- | --- | --- |
| 403 | `NoPermission` | You are not authorized to perform this action, Please check the assignment of the workspaceId. | 检查 `workspaceId` 是否正确、RAM 是否已授权该 Action |

更多错误码参见阿里云错误中心：`https://api.aliyun.com/document/QuanMiaoLightApp/2024-08-01/errorCode`。

## 限制与注意事项

- **仅两个必填项**：`workspaceId` 与 `content`。不传 `tags` / `taskDescription` 时审核维度不可控，生产环境建议显式定义标签体系。
- **输出非强 schema**：`outputFormat` 只是自然语言约束，模型仍可能返回非严格 JSON，业务侧需做容错解析与重试。
- **鉴权双通道**：既支持 RAM 签名鉴权（OpenAPI/SDK），也提供 `apiKey` 参数用于集成接入；两者按接入方式二选一，避免混用导致 403。
- **文档未覆盖项**：原文未给出服务 Endpoint（域名）、文本长度上限、QPS/并发限制、超时与是否流式返回的说明。接入前请通过 OpenAPI Explorer 或控制台确认，不要按经验值假设。
- **示例值不可直接复用**：`businessType=clueMining`、`errorCode=AccessForbidden` 等均为占位示例，详见上文两处"注意"。
- **版本绑定**：路径与 Action 均绑定 `2024-08-01` 版本，升级 API 版本时需同步调整 SDK 与请求路径。

## 来源文档

- [网络内容安全审核](../../raw/_short/api-quanmiaolightapp-2024-08-01-dir-network-cont-8c80be843cf64c53.md) · [官网](https://help.aliyun.com/zh/model-studio/api-quanmiaolightapp-2024-08-01-dir-network-content-security-audit)
- [RunNetworkContentAudit - 网络内容安全审核](../../raw/_short/api-quanmiaolightapp-2024-08-01-runnetworkconten-4a36079ab20443dc.md) · [官网](https://help.aliyun.com/zh/model-studio/api-quanmiaolightapp-2024-08-01-runnetworkcontentaudit)


