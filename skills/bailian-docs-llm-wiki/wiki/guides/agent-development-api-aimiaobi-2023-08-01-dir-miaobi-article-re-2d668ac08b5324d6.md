# agent development api aimiaobi 2023 08 01 dir miaobi article re 2d668ac08b5324d6

本文档介绍阿里云百炼平台“妙笔”服务中关于文章事实性审核信源 URL 管理的 API 接口。通过配置自定义信源，开发者可以控制事实性审核的信息检索范围，从而提升审核结果的准确性和可控性。该功能主要包含提交、获取和删除信源 URL 三个核心操作。

## 功能概述与使用逻辑

妙笔的事实性审核功能默认从全网检索信息以判断文章内容的正误。为了满足特定场景下的精准审核需求，系统支持用户自定义配置搜索来源 URL。

根据 [SubmitFactAuditUrl - 提交事实性审核 URL](../../raw/_short/api-aimiaobi-2023-08-01-submitfactauditurl-7ea215332c708901.md) 的描述，一旦用户通过 `SubmitFactAuditUrl` 接口新增了信源 URL，后续的事实性审核将**仅**从配置的 URL 列表中获取信息；若未配置任何 URL，则保持默认的全网检索模式。这种机制允许开发者在通用性与专业性之间进行权衡。

## 关键参数说明

所有相关接口均需要传入 `WorkspaceId`（业务空间 ID）作为必填参数，用于标识具体的百炼应用环境。此外，不同接口对 `Url` 参数的处理逻辑有所区别：

*   **提交信源 (`SubmitFactAuditUrl`)**：
    *   `Url` (String, 必填): 希望新增的审核信息来源地址。
    *   **限制**: 每位用户最多可以配置 **10 条**信源 URL。
*   **获取信源 (`GetFactAuditUrl`)**：
    *   无需额外参数，返回当前生效的信源列表。
    *   返回数据中的 `Data` 字段为字符串数组，包含已配置的 URL。如果数组为空，表示当前处于全网检索模式。
*   **删除信源 (`DeleteFactAuditUrl`)**：
    *   `Url` (String, 必填): 需要删除的审核信息来源地址。
    *   **注意**: 填写的 URL 必须与通过 `GetFactAuditUrl` 获取的结果完全一致，否则无法顺利删除。

## 接口调用方式

### 1. 提交事实性审核 URL
调用 `SubmitFactAuditUrl` 接口添加新的信源。成功调用后，返回的 `Data` 字段通常为 `"SUCCESSED"`。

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

### 2. 获取事实性审核 URL
调用 `GetFactAuditUrl` 接口查看当前配置的信源列表。此接口常用于在删除操作前确认目标 URL 是否存在且格式正确。

> **注意**：根据 [GetFactAuditUrl - 获取事实性审核 URL](../../raw/_short/api-aimiaobi-2023-08-01-getfactauditurl-99a00a3a6ceaa9b7.md) 文档，当返回列表中没有 URL 时，系统自动回退到全网检索模式。开发者在解析响应时需处理空数组的情况。

```json
{
  "RequestId": "F2F366D6-E9FE-1006-BB70-2C650896AAB5",
  "Success": true,
  "Code": "DataNotExists",
  "Message": "success",
  "HttpStatusCode": 200,
  "Data": [
    "aliyun.com"
  ]
}
```

### 3. 删除事实性审核 URL
调用 `DeleteFactAuditUrl` 接口移除不再需要的信源。建议先调用 `GetFactAuditUrl` 获取准确的 URL 字符串，再将其传入删除接口，以避免因格式差异导致删除失败。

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

## 权限与安全配置

在 RAM 权限策略中，需授予相应的 Action 权限才能调用这些接口。具体权限点如下：

| 接口名称 | RAM Action | 访问级别 | 资源类型 |
| :--- | :--- | :--- | :--- |
| SubmitFactAuditUrl | `aimiaobi:SubmitFactAuditUrl` | create | *全部资源 |
| GetFactAuditUrl | `aimiaobi:GetFactAuditUrl` | delete* | *全部资源 |
| DeleteFactAuditUrl | `aimiaobi:DeleteFactAuditUrl` | delete | *全部资源 |

> **注意**：在 [GetFactAuditUrl - 获取事实性审核 URL](../../raw/_short/api-aimiaobi-2023-08-01-getfactauditurl-99a00a3a6ceaa9b7.md) 的原始文档授权信息表中，`GetFactAuditUrl` 的访问级别被标记为 `delete`，这可能与常规语义（读取操作应为 `read` 或 `list`）存在不一致。但在实际开发中，请严格遵循文档指定的 Action 名称 `aimiaobi:GetFactAuditUrl` 进行权限配置，以确保接口调用成功。

## 最佳实践

1.  **信源数量管理**：由于每个 Workspace 最多支持 10 条信源 URL，建议在配置前规划好高价值信源。如需替换旧信源，应先执行删除操作，再执行提交操作。
2.  **URL 格式一致性**：在删除信源时，务必使用 `GetFactAuditUrl` 返回的原始字符串。例如，如果返回的是 `aliyun.com`，而您尝试删除 `https://aliyun.com`，可能会导致匹配失败。
3.  **错误处理**：所有接口的返回结构中均包含 `Success` 布尔值和 `Code` 状态码。即使 HTTP 状态码为 200，也应检查 `Success` 字段以确认业务逻辑是否真正执行成功。详细错误码可参考阿里云 OpenAPI 错误中心。

## 来源文档

- [妙笔-文章审校-事实性审核](../../raw/_short/api-aimiaobi-2023-08-01-dir-miaobi-article-revie-98f73446d0d8df02.md) · [官网](https://help.aliyun.com/zh/model-studio/api-aimiaobi-2023-08-01-dir-miaobi-article-review-factual-review)
- [GetFactAuditUrl - 获取事实性审核 URL](../../raw/_short/api-aimiaobi-2023-08-01-getfactauditurl-99a00a3a6ceaa9b7.md) · [官网](https://help.aliyun.com/zh/model-studio/api-aimiaobi-2023-08-01-getfactauditurl)
- [DeleteFactAuditUrl - 删除事实性审核 URL](../../raw/_short/api-aimiaobi-2023-08-01-deletefactauditurl-b6796061bd36bd1d.md) · [官网](https://help.aliyun.com/zh/model-studio/api-aimiaobi-2023-08-01-deletefactauditurl)
- [SubmitFactAuditUrl - 提交事实性审核 URL](../../raw/_short/api-aimiaobi-2023-08-01-submitfactauditurl-7ea215332c708901.md) · [官网](https://help.aliyun.com/zh/model-studio/api-aimiaobi-2023-08-01-submitfactauditurl)


