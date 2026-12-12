# agent development api aimiaobi 2023 08 01 dir miaobi article re 2d668ac08b5324d6

本目录对应百炼「妙笔」文章审校中的**事实性审核信源管理**能力（API 版本 `AiMiaoBi 2023-08-01`）。事实性审核默认通过联网搜索判断文章内容的正误，开发者可以通过这组接口自定义审核所依赖的信源 URL 列表，从而把检索范围限定在指定站点内。目录共包含 3 个接口：提交、查询、删除信源 URL，详见 [妙笔-文章审校-事实性审核](../../raw/_short/api-aimiaobi-2023-08-01-dir-miaobi-article-revie-98f73446d0d8df02.md)。

## 接口清单

| 接口 | 作用 | RAM Action | 关键入参 | Data 类型 |
| --- | --- | --- | --- | --- |
| SubmitFactAuditUrl | 新增一条审核信源 URL | `aimiaobi:SubmitFactAuditUrl` | `WorkspaceId`、`Url` | string（`SUCCESSED`） |
| GetFactAuditUrl | 查询当前生效的信源 URL 列表 | `aimiaobi:GetFactAuditUrl` | `WorkspaceId` | array\<string\> |
| DeleteFactAuditUrl | 删除指定信源 URL | `aimiaobi:DeleteFactAuditUrl` | `WorkspaceId`、`Url` | string（`SUCCESSED`） |

三个接口均**不支持资源级授权**（资源类型为「全部资源」），无条件关键字与关联操作。

## 关键参数

### 公共请求参数

- `WorkspaceId`（string，必填）：百炼业务空间唯一标识，形如 `llm-xx`。三个接口都必须传入，信源列表按业务空间维度隔离。

### Url

- 在 [SubmitFactAuditUrl - 提交事实性审核 URL](../../raw/_short/api-aimiaobi-2023-08-01-submitfactauditurl-7ea215332c708901.md) 中为待新增的信源地址，示例 `https://aliyun.com`。
- 在 [DeleteFactAuditUrl - 删除事实性审核 URL](../../raw/_short/api-aimiaobi-2023-08-01-deletefactauditurl-b6796061bd36bd1d.md) 中为待删除地址，**必须与 GetFactAuditUrl 返回的字符串完全一致**才能删除成功。

### 公共返回结构

`RequestId`、`Success`(boolean)、`Code`(string)、`Message`(string)、`HttpStatusCode`(integer)、`Data`。判断调用结果应以 `Success` / `HttpStatusCode` 为准，`Data` 在写操作中固定为 `SUCCESSED`，在查询操作中为 URL 字符串数组。

> **注意**：官方示例中 `Success: true`、`Message: "success"` 的同时 `Code` 却是 `DataNotExists`，该字段示例值与语义不自洽，请勿以 `Code == "DataNotExists"` 作为成功判据。

## 使用方式

### 检索范围的生效规则

- 未配置任何 URL：事实性审核从**全网**检索所需信息。
- 配置了至少一条 URL：审核信息**只从已配置的 URL 列表**中获取。

因此新增第一条 URL 会立即把审核范围从全网收窄，删除最后一条 URL 则回退为全网检索。规则说明见 [GetFactAuditUrl - 获取事实性审核 URL](../../raw/_short/api-aimiaobi-2023-08-01-getfactauditurl-99a00a3a6ceaa9b7.md)。

### 典型调用流程

1. `GetFactAuditUrl(WorkspaceId)` —— 读取当前列表，确认已有配置与剩余配额。
2. `SubmitFactAuditUrl(WorkspaceId, Url)` —— 逐条新增信源（单次一条）。
3. 再次 `GetFactAuditUrl` —— 校验写入结果，并拿到用于删除的规范化 URL 字符串。
4. `DeleteFactAuditUrl(WorkspaceId, Url)` —— 用上一步返回的原始字符串执行删除。

### 返回示例

Submit / Delete：

```json
{
  "RequestId": "F2F366D6-E9FE-1006-BB70-2C650896AAB5",
  "Success": true,
  "Code": "DataNotExists",
  "Message": "success",
  "HttpStatusCode": 200,
  "Data": "SUCCESSED"
}
```

Get：

```json
{
  "RequestId": "F2F366D6-E9FE-1006-BB70-2C650896AAB5",
  "Success": true,
  "HttpStatusCode": 200,
  "Data": ["aliyun.com"]
}
```

### 调试与 SDK

三个接口均可在 OpenAPI Explorer 中直接运行，免去签名计算，并可自动生成 SDK 示例代码：

- `https://api.aliyun.com/api/AiMiaoBi/2023-08-01/SubmitFactAuditUrl`
- `https://api.aliyun.com/api/AiMiaoBi/2023-08-01/GetFactAuditUrl`
- `https://api.aliyun.com/api/AiMiaoBi/2023-08-01/DeleteFactAuditUrl`

错误码统一参见错误中心：`https://api.aliyun.com/document/AiMiaoBi/2023-08-01/errorCode`。

## 限制和注意事项

- **配额上限**：每位用户最多配置 **10 条**信源 URL。批量写入前建议先 Get 校验数量，避免超限失败。
- **删除需精确匹配**：Submit 的示例入参为 `https://aliyun.com`，而 Get 的返回示例为 `aliyun.com`，说明服务端可能对 URL 做规范化存储。

> **注意**：不要直接把提交时的 URL 原样用于删除，务必以 `GetFactAuditUrl` 的出参为准，否则会删除失败。

- **权限最小化**：写操作与读操作是独立的 Action，只读场景仅授予 `aimiaobi:GetFactAuditUrl` 即可。

> **注意**：原文中 `GetFactAuditUrl` 的「访问级别」被标注为 `delete`，与其查询语义不符（Submit 标注为 `create`，而文档正文将访问级别定义为 Write/Read/List）。这应是文档标注错误，实际按只读接口理解，配置 RAM 策略时以 Action 名称为准。

- **作用范围**：本组接口只管理事实性审核的信源，不触发审核任务本身；文章审校的其他能力请参考对应接口文档。
- **业务空间隔离**：`WorkspaceId` 传错会操作到其他空间的信源配置，多环境部署时需显式区分。

## 来源文档

- [妙笔-文章审校-事实性审核](../../raw/_short/api-aimiaobi-2023-08-01-dir-miaobi-article-revie-98f73446d0d8df02.md) · [官网](https://help.aliyun.com/zh/model-studio/api-aimiaobi-2023-08-01-dir-miaobi-article-review-factual-review)
- [SubmitFactAuditUrl - 提交事实性审核 URL](../../raw/_short/api-aimiaobi-2023-08-01-submitfactauditurl-7ea215332c708901.md) · [官网](https://help.aliyun.com/zh/model-studio/api-aimiaobi-2023-08-01-submitfactauditurl)
- [GetFactAuditUrl - 获取事实性审核 URL](../../raw/_short/api-aimiaobi-2023-08-01-getfactauditurl-99a00a3a6ceaa9b7.md) · [官网](https://help.aliyun.com/zh/model-studio/api-aimiaobi-2023-08-01-getfactauditurl)
- [DeleteFactAuditUrl - 删除事实性审核 URL](../../raw/_short/api-aimiaobi-2023-08-01-deletefactauditurl-b6796061bd36bd1d.md) · [官网](https://help.aliyun.com/zh/model-studio/api-aimiaobi-2023-08-01-deletefactauditurl)


