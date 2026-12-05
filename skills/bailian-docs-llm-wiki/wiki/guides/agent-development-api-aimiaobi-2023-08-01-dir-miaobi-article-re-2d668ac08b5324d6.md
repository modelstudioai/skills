# agent development api aimiaobi 2023 08 01 dir miaobi article re 2d668ac08b5324d6

妙笔（AiMiaoBi）文章审校模块提供了事实性审核能力，支持通过联网搜索判断文章内容的事实正误。开发者可通过 API 自定义配置审核信息的来源 URL，将检索范围限定在指定站点内，从而提升审核结果的可控性和可信度。本文档汇总了事实性审核信源 URL 管理的三个核心接口：提交、查询和删除。

## 功能概述

事实性审核的核心机制是联网搜索并比对事实。默认情况下，系统从全网检索信息；当用户通过 API 配置了信源 URL 后，审核信息来源将**仅限于已配置的 URL 列表**。完整的接口目录见 [妙笔-文章审校-事实性审核](../../raw/_short/api-aimiaobi-2023-08-01-dir-miaobi-article-revie-98f73446d0d8df02.md)。

该模块包含以下三个 API：

| 接口 | 用途 | RAM Action |
|------|------|------------|
| `SubmitFactAuditUrl` | 新增信源 URL | `aimiaobi:SubmitFactAuditUrl` |
| `GetFactAuditUrl` | 查询当前生效的信源 URL 列表 | `aimiaobi:GetFactAuditUrl` |
| `DeleteFactAuditUrl` | 删除指定信源 URL | `aimiaobi:DeleteFactAuditUrl` |

所有接口的资源类型均为"全部资源"，不支持资源级授权。

## 关键参数

### 公共请求参数

| 参数 | 类型 | 必填 | 说明 |
|------|------|------|------|
| `WorkspaceId` | string | 是 | 百炼业务空间唯一标识，格式如 `llm-xx` |

### SubmitFactAuditUrl 专有参数

| 参数 | 类型 | 必填 | 说明 |
|------|------|------|------|
| `Url` | string | 是 | 要添加的审核信源 URL，例如 `https://aliyun.com` |

详细参数定义参见 [SubmitFactAuditUrl - 提交事实性审核 URL](../../raw/_short/api-aimiaobi-2023-08-01-submitfactauditurl-7ea215332c708901.md)。

### DeleteFactAuditUrl 专有参数

| 参数 | 类型 | 必填 | 说明 |
|------|------|------|------|
| `Url` | string | 是 | 要删除的信源 URL，**必须与 `GetFactAuditUrl` 返回的值完全一致** |

详细参数定义参见 [DeleteFactAuditUrl - 删除事实性审核 URL](../../raw/_short/api-aimiaobi-2023-08-01-deletefactauditurl-b6796061bd36bd1d.md)。

### 公共返回结构

所有接口共享以下返回字段：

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

其中 `GetFactAuditUrl` 的 `Data` 字段为字符串数组（URL 列表），其余两个接口的 `Data` 为操作成功提示字符串。

## 使用方式

### 典型工作流

1. **添加信源**：调用 `SubmitFactAuditUrl`，传入 `WorkspaceId` 和目标 `Url`。
2. **查看当前信源**：调用 `GetFactAuditUrl`，获取当前生效的 URL 列表。若列表为空，则审核使用全网检索。
3. **移除信源**：先通过 `GetFactAuditUrl` 获取准确的 URL 值，再将其作为 `DeleteFactAuditUrl` 的入参进行删除。

### 调试入口

三个接口均可在 OpenAPI Explorer 中直接调试，无需手动计算签名：

- [SubmitFactAuditUrl 调试](https://api.aliyun.com/api/AiMiaoBi/2023-08-01/SubmitFactAuditUrl)
- [GetFactAuditUrl 调试](https://api.aliyun.com/api/AiMiaoBi/2023-08-01/GetFactAuditUrl)
- [DeleteFactAuditUrl 调试](https://api.aliyun.com/api/AiMiaoBi/2023-08-01/DeleteFactAuditUrl)

运行成功后可自动生成 SDK 代码示例。

## 限制和注意事项

- **信源数量上限**：每位用户最多配置 **10 条**信源 URL。
- **全网 vs 定向检索**：未配置任何 URL 时默认全网检索；一旦添加了 URL，审核将仅从已配置的 URL 中获取信息。如需恢复全网检索，需删除所有已配置的 URL。
- **删除时 URL 必须精确匹配**：`DeleteFactAuditUrl` 的 `Url` 参数必须与 `GetFactAuditUrl` 返回值完全一致，否则无法删除。建议始终先查询再删除。

> **注意**：原始文档中 `GetFactAuditUrl` 的 RAM 访问级别标注为 `delete`，这与其"读取"语义不符，疑为文档错误。实际权限配置请以 RAM 控制台或最新官方文档为准。详见 [GetFactAuditUrl - 获取事实性审核 URL](../../raw/_short/api-aimiaobi-2023-08-01-getfactauditurl-99a00a3a6ceaa9b7.md) 中的授权信息表。

- **错误码**：各接口共享同一错误码体系，完整列表参见[错误中心](https://api.aliyun.com/document/AiMiaoBi/2023-08-01/errorCode)。

## 来源文档

- [妙笔-文章审校-事实性审核](../../raw/_short/api-aimiaobi-2023-08-01-dir-miaobi-article-revie-98f73446d0d8df02.md) · [官网](https://help.aliyun.com/zh/model-studio/api-aimiaobi-2023-08-01-dir-miaobi-article-review-factual-review)
- [SubmitFactAuditUrl - 提交事实性审核 URL](../../raw/_short/api-aimiaobi-2023-08-01-submitfactauditurl-7ea215332c708901.md) · [官网](https://help.aliyun.com/zh/model-studio/api-aimiaobi-2023-08-01-submitfactauditurl)
- [GetFactAuditUrl - 获取事实性审核 URL](../../raw/_short/api-aimiaobi-2023-08-01-getfactauditurl-99a00a3a6ceaa9b7.md) · [官网](https://help.aliyun.com/zh/model-studio/api-aimiaobi-2023-08-01-getfactauditurl)
- [DeleteFactAuditUrl - 删除事实性审核 URL](../../raw/_short/api-aimiaobi-2023-08-01-deletefactauditurl-b6796061bd36bd1d.md) · [官网](https://help.aliyun.com/zh/model-studio/api-aimiaobi-2023-08-01-deletefactauditurl)


