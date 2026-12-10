# agent development api aimiaobi 2023 08 01 dir miaobi article re 2d668ac08b5324d6

本页面汇总了百炼平台妙笔（AiMiaoBi）产品中**文章审校-事实性审核**模块的 API 接口。该模块允许开发者为事实性审核功能自定义信源 URL，从而控制审核时的信息检索范围。核心能力包括提交、查询和删除信源 URL，共三个接口，均属于 `AiMiaoBi/2023-08-01` 版本。

## 功能概述

事实性审核是妙笔提供的文章审校能力之一，通过联网搜索来判断文章内容的事实正确性。默认情况下，审核从全网检索信息；开发者可通过本组 API 配置自定义信源 URL 列表，将检索范围限定在指定站点内。

完整的接口目录见 [妙笔-文章审校-事实性审核](../../raw/_short/api-aimiaobi-2023-08-01-dir-miaobi-article-revie-98f73446d0d8df02.md)，包含以下三个接口：

| 接口 | 用途 | RAM Action |
|------|------|------------|
| SubmitFactAuditUrl | 新增信源 URL | `aimiaobi:SubmitFactAuditUrl` |
| GetFactAuditUrl | 查询当前已配置的信源 URL 列表 | `aimiaobi:GetFactAuditUrl` |
| DeleteFactAuditUrl | 删除指定信源 URL | `aimiaobi:DeleteFactAuditUrl` |

## 关键参数

### 公共请求参数

所有接口均需传入 `WorkspaceId`（string，必填），即阿里云百炼业务空间唯一标识。

### 各接口特有参数

- **SubmitFactAuditUrl**：额外需要 `Url`（string，必填），即要添加的信源地址。详见 [SubmitFactAuditUrl - 提交事实性审核 URL](../../raw/_short/api-aimiaobi-2023-08-01-submitfactauditurl-7ea215332c708901.md)。
- **GetFactAuditUrl**：仅需 `WorkspaceId`，返回 `Data`（array of string）为当前生效的 URL 列表。详见 [GetFactAuditUrl - 获取事实性审核 URL](../../raw/_short/api-aimiaobi-2023-08-01-getfactauditurl-99a00a3a6ceaa9b7.md)。
- **DeleteFactAuditUrl**：额外需要 `Url`（string，必填），且该值必须与 `GetFactAuditUrl` 返回的 URL 完全一致才能成功删除。详见 [DeleteFactAuditUrl - 删除事实性审核 URL](../../raw/_short/api-aimiaobi-2023-08-01-deletefactauditurl-b6796061bd36bd1d.md)。

### 公共返回结构

```json
{
  "RequestId": "F2F366D6-E9FE-1006-BB70-2C650896AAB5",
  "Success": true,
  "Code": "...",
  "Message": "success",
  "HttpStatusCode": 200,
  "Data": "SUCCESSED"  // Submit/Delete 返回字符串；Get 返回数组
}
```

## 使用方式

### 典型工作流

1. **添加信源**：调用 `SubmitFactAuditUrl`，传入目标 URL（如 `https://aliyun.com`）。添加后，事实性审核仅从已配置的 URL 列表中检索信息。
2. **查看已配置信源**：调用 `GetFactAuditUrl` 获取当前 URL 列表。若列表为空，则审核回退到全网检索。
3. **移除信源**：先通过 `GetFactAuditUrl` 获取精确的 URL 值，再将其作为入参调用 `DeleteFactAuditUrl` 进行删除。

### 调试

三个接口均可在 OpenAPI Explorer 中直接调试运行，无需手动计算签名，运行成功后可自动生成 SDK 代码示例。

### RAM 授权

三个接口的资源类型均为"全部资源"，不支持资源级授权。在 RAM 策略的 `Action` 元素中使用对应的 `aimiaobi:*` 权限点即可。

> **注意**：`GetFactAuditUrl` 接口在原始文档中的访问级别标注为 `delete`，这与其"读取"语义不符，疑为文档标注错误。实际使用时建议按读取类操作理解，但配置 RAM 策略时请以官方最新文档为准。

## 限制和注意事项

- **URL 数量上限**：每位用户最多配置 **10 条**信源 URL。
- **检索行为切换**：一旦添加了任何信源 URL，审核将**仅**从已配置的 URL 中获取信息，不再全网检索。如需恢复全网检索，需删除所有已配置的 URL。
- **删除时 URL 必须精确匹配**：`DeleteFactAuditUrl` 的 `Url` 入参必须与 `GetFactAuditUrl` 返回值完全一致，否则删除失败。建议始终先查询再删除。
- **错误码**：各接口共享同一错误码体系，详见 [AiMiaoBi 错误中心](https://api.aliyun.com/document/AiMiaoBi/2023-08-01/errorCode)。

## 来源文档

- [SubmitFactAuditUrl - 提交事实性审核 URL](../../raw/_short/api-aimiaobi-2023-08-01-submitfactauditurl-7ea215332c708901.md) · [官网](https://help.aliyun.com/zh/model-studio/api-aimiaobi-2023-08-01-submitfactauditurl)
- [妙笔-文章审校-事实性审核](../../raw/_short/api-aimiaobi-2023-08-01-dir-miaobi-article-revie-98f73446d0d8df02.md) · [官网](https://help.aliyun.com/zh/model-studio/api-aimiaobi-2023-08-01-dir-miaobi-article-review-factual-review)
- [GetFactAuditUrl - 获取事实性审核 URL](../../raw/_short/api-aimiaobi-2023-08-01-getfactauditurl-99a00a3a6ceaa9b7.md) · [官网](https://help.aliyun.com/zh/model-studio/api-aimiaobi-2023-08-01-getfactauditurl)
- [DeleteFactAuditUrl - 删除事实性审核 URL](../../raw/_short/api-aimiaobi-2023-08-01-deletefactauditurl-b6796061bd36bd1d.md) · [官网](https://help.aliyun.com/zh/model-studio/api-aimiaobi-2023-08-01-deletefactauditurl)


