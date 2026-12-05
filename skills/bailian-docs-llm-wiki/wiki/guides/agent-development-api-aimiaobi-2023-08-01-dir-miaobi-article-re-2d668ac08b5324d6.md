# agent development api aimiaobi 2023 08 01 dir miaobi article re 2d668ac08b5324d6

本页面汇总百炼平台妙笔（AiMiaoBi）API `2023-08-01` 版本中「文章审校 - 事实性审核」目录下的信源 URL 管理接口。这组接口用于自定义事实性审核的联网检索来源：默认从全网检索，配置信源 URL 后则仅从指定 URL 列表中获取审核依据。共包含提交、查询、删除三个接口，详见 [妙笔-文章审校-事实性审核](../../raw/_short/api-aimiaobi-2023-08-01-dir-miaobi-article-revie-98f73446d0d8df02.md)。

## 功能概述

事实性审核在联网搜索并判断正误的基础上，支持用户自定义搜索来源 URL。核心行为规则：

- **未配置任何 URL**：审核信息默认从全网检索。
- **已配置 URL**：审核信息**只**从配置的 URL 列表中获取，不再全网检索。
- 每位用户最多可配置 **10 条**信源 URL。

## 接口列表

| 接口 | 作用 | RAM Action |
| --- | --- | --- |
| SubmitFactAuditUrl | 新增一条信源 URL | `aimiaobi:SubmitFactAuditUrl` |
| GetFactAuditUrl | 查询当前生效的信源 URL 列表 | `aimiaobi:GetFactAuditUrl` |
| DeleteFactAuditUrl | 删除指定的信源 URL | `aimiaobi:DeleteFactAuditUrl` |

三个接口均不支持资源级授权（资源类型为全部资源 `*`），无条件关键字和关联操作。

> **注意**：[GetFactAuditUrl - 获取事实性审核 URL](../../raw/_short/api-aimiaobi-2023-08-01-getfactauditurl-99a00a3a6ceaa9b7.md) 原文中该接口的访问级别标注为 `delete`，与其只读查询语义不符，疑为文档笔误；配置 RAM 策略时请以 Action 名称为准。

## 关键参数

### 请求参数

所有接口均需传入 `WorkspaceId`（string，必填），即阿里云百炼业务空间唯一标识（如 `llm-xx`）。

| 接口 | 额外参数 | 说明 |
| --- | --- | --- |
| SubmitFactAuditUrl | `Url`（string，必填） | 要新增的信源 URL，如 `https://aliyun.com` |
| GetFactAuditUrl | 无 | — |
| DeleteFactAuditUrl | `Url`（string，必填） | 要删除的 URL，**必须与 GetFactAuditUrl 返回结果完全一致**才能删除成功 |

### 返回参数

三个接口共享统一的响应结构：

| 字段 | 类型 | 说明 |
| --- | --- | --- |
| RequestId | string | 请求 ID |
| Success | boolean | 请求是否成功 |
| Code | string | 状态码 |
| Message | string | 错误说明 |
| HttpStatusCode | integer | HTTP 状态码 |
| Data | string / array | Submit/Delete 返回成功提示字符串（如 `SUCCESSED`）；Get 返回 URL 字符串数组 |

GetFactAuditUrl 正常返回示例：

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

## 使用方式

典型工作流：

1. 调用 [SubmitFactAuditUrl - 提交事实性审核 URL](../../raw/_short/api-aimiaobi-2023-08-01-submitfactauditurl-7ea215332c708901.md) 添加信源 URL（不超过 10 条）。
2. 调用 GetFactAuditUrl 确认当前生效的 URL 列表。
3. 需要移除某条信源时，先通过 GetFactAuditUrl 取得准确的 URL 值，再原样填入 [DeleteFactAuditUrl - 删除事实性审核 URL](../../raw/_short/api-aimiaobi-2023-08-01-deletefactauditurl-b6796061bd36bd1d.md) 的 `Url` 入参执行删除。

调试建议：三个接口均可在 OpenAPI Explorer 中直接运行（免去手动计算签名），并可自动生成 SDK 代码示例：

- `https://api.aliyun.com/api/AiMiaoBi/2023-08-01/SubmitFactAuditUrl`
- `https://api.aliyun.com/api/AiMiaoBi/2023-08-01/GetFactAuditUrl`
- `https://api.aliyun.com/api/AiMiaoBi/2023-08-01/DeleteFactAuditUrl`

## 限制和注意事项

- **数量上限**：每用户最多 10 条信源 URL，超出前请先删除不需要的条目。
- **检索范围切换是隐式的**：只要列表中存在任意 URL，审核就只从这些 URL 取信息；如需恢复全网检索，需删除全部已配置 URL。
- **删除时的 URL 匹配**：DeleteFactAuditUrl 要求入参与 GetFactAuditUrl 出参严格一致。注意 Submit 示例入参为 `https://aliyun.com`，而 Get 示例出参为 `aliyun.com`（不含协议头），实际删除时应以 Get 返回值为准，不要直接复用提交时的原始字符串。
- **权限**：调用前需在 RAM 策略中授予对应的 `aimiaobi:*FactAuditUrl` Action。
- **错误处理**：以 `Success` / `HttpStatusCode` 判断结果，更多错误码见 AiMiaoBi 2023-08-01 错误中心（`https://api.aliyun.com/document/AiMiaoBi/2023-08-01/errorCode`）。

## 来源文档

- [妙笔-文章审校-事实性审核](../../raw/_short/api-aimiaobi-2023-08-01-dir-miaobi-article-revie-98f73446d0d8df02.md) · [官网](https://help.aliyun.com/zh/model-studio/api-aimiaobi-2023-08-01-dir-miaobi-article-review-factual-review)
- [SubmitFactAuditUrl - 提交事实性审核 URL](../../raw/_short/api-aimiaobi-2023-08-01-submitfactauditurl-7ea215332c708901.md) · [官网](https://help.aliyun.com/zh/model-studio/api-aimiaobi-2023-08-01-submitfactauditurl)
- [GetFactAuditUrl - 获取事实性审核 URL](../../raw/_short/api-aimiaobi-2023-08-01-getfactauditurl-99a00a3a6ceaa9b7.md) · [官网](https://help.aliyun.com/zh/model-studio/api-aimiaobi-2023-08-01-getfactauditurl)
- [DeleteFactAuditUrl - 删除事实性审核 URL](../../raw/_short/api-aimiaobi-2023-08-01-deletefactauditurl-b6796061bd36bd1d.md) · [官网](https://help.aliyun.com/zh/model-studio/api-aimiaobi-2023-08-01-deletefactauditurl)


