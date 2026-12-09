# agent development api aimiaobi 2023 08 01 dir miaobi article re 2d668ac08b5324d6

本页面汇总百炼平台妙笔（AiMiaoBi）文章审校中**事实性审核信源 URL 管理**相关的 API（版本 `2023-08-01`）。这组接口允许开发者自定义事实性审核的联网检索来源：配置信源 URL 后，审核仅从指定 URL 获取信息；未配置时默认全网检索。完整接口目录见 [妙笔-文章审校-事实性审核](../../raw/_short/api-aimiaobi-2023-08-01-dir-miaobi-article-revie-98f73446d0d8df02.md)。

## 功能概述

事实性审核在联网搜索并判断内容正误的基础上，支持用户自定义搜索来源 URL。本目录包含三个接口：

| 接口 | 功能 | RAM Action |
| --- | --- | --- |
| SubmitFactAuditUrl | 新增信源 URL | `aimiaobi:SubmitFactAuditUrl` |
| GetFactAuditUrl | 查询当前生效的信源 URL 列表 | `aimiaobi:GetFactAuditUrl` |
| DeleteFactAuditUrl | 删除指定信源 URL | `aimiaobi:DeleteFactAuditUrl` |

三个接口均为全部资源级授权（不支持资源级细分），无条件关键字和关联操作。

> **注意**：原始文档中 `GetFactAuditUrl`（查询接口）的访问级别标注为 `delete`，与其读取语义不符，疑为文档错误。配置 RAM 权限策略时请以 Action 名称为准，或参考 OpenAPI Explorer 中的最新定义。

## 关键参数

### 公共请求参数

- `WorkspaceId`（string，必填）：百炼业务空间唯一标识，如 `llm-xx`。

### 各接口专有参数

- **SubmitFactAuditUrl**：`Url`（string，必填），要新增的信源 URL，如 `https://aliyun.com`。详见 [SubmitFactAuditUrl - 提交事实性审核 URL](../../raw/_short/api-aimiaobi-2023-08-01-submitfactauditurl-7ea215332c708901.md)。
- **GetFactAuditUrl**：无额外入参，仅需 `WorkspaceId`。
- **DeleteFactAuditUrl**：`Url`（string，必填），要删除的 URL。**必须与 GetFactAuditUrl 返回结果中的 URL 完全一致**才能删除成功。

### 返回结构

三个接口返回结构一致：`RequestId`、`Success`（boolean）、`Code`、`Message`、`HttpStatusCode`、`Data`。区别在于 `Data`：

- Submit / Delete：string，成功时为 `"SUCCESSED"`。
- Get：array\<string\>，当前生效的 URL 列表。

> **注意**：Submit 示例中传入的是 `https://aliyun.com`，而 Get 返回示例为 `aliyun.com`（无协议前缀）。由于删除时要求 URL 与 Get 返回值严格一致，建议删除前先调用 GetFactAuditUrl 获取实际存储格式，不要直接复用提交时的原始字符串。

## 使用方式

典型工作流：

1. 调用 `SubmitFactAuditUrl` 添加可信信源（每位用户最多 **10 条**）。
2. 调用 `GetFactAuditUrl` 确认当前生效列表；列表非空时审核仅从这些 URL 检索。
3. 需要移除某信源时，将 Get 返回的 URL 原样填入 `DeleteFactAuditUrl` 的 `Url` 参数。删除全部 URL 后恢复全网检索。

可在 OpenAPI Explorer 中直接调试并自动生成 SDK 示例代码，例如 [GetFactAuditUrl - 获取事实性审核 URL](../../raw/_short/api-aimiaobi-2023-08-01-getfactauditurl-99a00a3a6ceaa9b7.md) 对应的调试入口为 `https://api.aliyun.com/api/AiMiaoBi/2023-08-01/GetFactAuditUrl`。

正常返回示例（Get）：

```json
{
  "RequestId": "F2F366D6-E9FE-1006-BB70-2C650896AAB5",
  "Success": true,
  "Code": "DataNotExists",
  "Message": "success",
  "HttpStatusCode": 200,
  "Data": ["aliyun.com"]
}
```

## 限制和注意事项

- **数量上限**：每位用户最多配置 10 条信源 URL。
- **检索行为切换**：一旦存在已配置的 URL，事实性审核不再全网检索，仅使用配置列表；请确保列表覆盖审核所需的信息来源。
- **删除匹配规则**：`DeleteFactAuditUrl` 的 `Url` 必须与 Get 出参一致，否则删除失败，参见 [DeleteFactAuditUrl - 删除事实性审核 URL](../../raw/_short/api-aimiaobi-2023-08-01-deletefactauditurl-b6796061bd36bd1d.md)。
- **错误处理**：以 `Success` 和 `HttpStatusCode` 判断请求结果；更多错误码见 AiMiaoBi 2023-08-01 错误中心。

## 来源文档

- [妙笔-文章审校-事实性审核](../../raw/_short/api-aimiaobi-2023-08-01-dir-miaobi-article-revie-98f73446d0d8df02.md) · [官网](https://help.aliyun.com/zh/model-studio/api-aimiaobi-2023-08-01-dir-miaobi-article-review-factual-review)
- [SubmitFactAuditUrl - 提交事实性审核 URL](../../raw/_short/api-aimiaobi-2023-08-01-submitfactauditurl-7ea215332c708901.md) · [官网](https://help.aliyun.com/zh/model-studio/api-aimiaobi-2023-08-01-submitfactauditurl)
- [GetFactAuditUrl - 获取事实性审核 URL](../../raw/_short/api-aimiaobi-2023-08-01-getfactauditurl-99a00a3a6ceaa9b7.md) · [官网](https://help.aliyun.com/zh/model-studio/api-aimiaobi-2023-08-01-getfactauditurl)
- [DeleteFactAuditUrl - 删除事实性审核 URL](../../raw/_short/api-aimiaobi-2023-08-01-deletefactauditurl-b6796061bd36bd1d.md) · [官网](https://help.aliyun.com/zh/model-studio/api-aimiaobi-2023-08-01-deletefactauditurl)


