# agent development api aimiaobi 2023 08 01 dir miaobi article re 2d668ac08b5324d6

妙笔（AiMiaoBi）文章审校模块提供了事实性审核功能，支持通过 API 管理审核信源 URL。开发者可以提交、查询和删除自定义信源 URL，从而控制事实性审核的信息检索范围——未配置 URL 时默认全网检索，配置后仅从指定 URL 列表中获取信息。本文档汇总了 `AiMiaoBi/2023-08-01` 版本下事实性审核相关的三个 API 接口及其使用要点。

## 接口总览

事实性审核 URL 管理包含以下三个接口，详见 [妙笔-文章审校-事实性审核](../../raw/_short/api-aimiaobi-2023-08-01-dir-miaobi-article-revie-98f73446d0d8df02.md)：

| 接口 | 功能 | RAM Action | 访问级别 |
|------|------|------------|----------|
| **SubmitFactAuditUrl** | 提交（新增）信源 URL | `aimiaobi:SubmitFactAuditUrl` | create |
| **GetFactAuditUrl** | 获取当前已配置的信源 URL 列表 | `aimiaobi:GetFactAuditUrl` | delete* |
| **DeleteFactAuditUrl** | 删除指定的信源 URL | `aimiaobi:DeleteFactAuditUrl` | delete |

> **注意**：原始文档中 `GetFactAuditUrl` 的访问级别标注为 `delete`，但该接口实际功能为读取（查询）操作，疑似文档标注错误。建议以实际行为为准，并在 RAM 策略中按文档声明的 Action 进行授权。

## 关键参数

### 公共请求参数

所有接口均需传入 `WorkspaceId`（string，必填），即阿里云百炼业务空间唯一标识。

### SubmitFactAuditUrl

详细参数说明见 [SubmitFactAuditUrl - 提交事实性审核 URL](../../raw/_short/api-aimiaobi-2023-08-01-submitfactauditurl-7ea215332c708901.md)。

| 参数 | 类型 | 必填 | 说明 |
|------|------|------|------|
| WorkspaceId | string | 是 | 业务空间 ID |
| Url | string | 是 | 要添加的信源 URL，如 `https://aliyun.com` |

- 每位用户最多可配置 **10 条**信源 URL。
- 新增 URL 后，事实性审核将**仅从已配置的 URL 列表**中检索信息；若列表为空则回退到全网检索。
- 返回 `Data` 字段值为 `"SUCCESSED"` 表示成功。

### GetFactAuditUrl

详细参数说明见 [GetFactAuditUrl - 获取事实性审核 URL](../../raw/_short/api-aimiaobi-2023-08-01-getfactauditurl-99a00a3a6ceaa9b7.md)。

| 参数 | 类型 | 必填 | 说明 |
|------|------|------|------|
| WorkspaceId | string | 是 | 业务空间 ID |

- 返回 `Data` 为 string 数组，包含当前所有已配置的信源 URL。
- 列表为空时，审核信源为全网；有值时仅从这些 URL 获取信息。

### DeleteFactAuditUrl

详细参数说明见 [DeleteFactAuditUrl - 删除事实性审核 URL](../../raw/_short/api-aimiaobi-2023-08-01-deletefactauditurl-b6796061bd36bd1d.md)。

| 参数 | 类型 | 必填 | 说明 |
|------|------|------|------|
| WorkspaceId | string | 是 | 业务空间 ID |
| Url | string | 是 | 要删除的 URL，**必须与 GetFactAuditUrl 返回的值完全一致** |

- 返回 `Data` 字段值为 `"SUCCESSED"` 表示删除成功。

## 典型使用流程

```text
1. 调用 SubmitFactAuditUrl 添加信源 URL（可多次调用，上限 10 条）
2. 调用 GetFactAuditUrl 查看当前生效的 URL 列表
3. 如需移除某条 URL，先通过 GetFactAuditUrl 获取精确值，再调用 DeleteFactAuditUrl 删除
4. 当所有 URL 被删除后，事实性审核自动恢复为全网检索模式
```

## 调试与 SDK

三个接口均可在 OpenAPI Explorer 中直接调试，无需手动计算签名，并可自动生成 SDK 代码示例：

- [SubmitFactAuditUrl 调试](https://api.aliyun.com/api/AiMiaoBi/2023-08-01/SubmitFactAuditUrl)
- [GetFactAuditUrl 调试](https://api.aliyun.com/api/AiMiaoBi/2023-08-01/GetFactAuditUrl)
- [DeleteFactAuditUrl 调试](https://api.aliyun.com/api/AiMiaoBi/2023-08-01/DeleteFactAuditUrl)

## 限制与注意事项

- **URL 数量上限**：每个用户最多配置 10 条信源 URL，超出需先删除旧条目。
- **URL 一致性**：删除时传入的 `Url` 必须与 `GetFactAuditUrl` 返回值严格匹配，否则删除失败。
- **RAM 授权**：三个接口的资源类型均为"全部资源"（不支持资源级授权），需在 RAM 策略中授予对应的 `aimiaobi:*` Action。
- **错误码**：统一参考 [AiMiaoBi 错误中心](https://api.aliyun.com/document/AiMiaoBi/2023-08-01/errorCode)。

## 来源文档

- [妙笔-文章审校-事实性审核](../../raw/_short/api-aimiaobi-2023-08-01-dir-miaobi-article-revie-98f73446d0d8df02.md) · [官网](https://help.aliyun.com/zh/model-studio/api-aimiaobi-2023-08-01-dir-miaobi-article-review-factual-review)
- [GetFactAuditUrl - 获取事实性审核 URL](../../raw/_short/api-aimiaobi-2023-08-01-getfactauditurl-99a00a3a6ceaa9b7.md) · [官网](https://help.aliyun.com/zh/model-studio/api-aimiaobi-2023-08-01-getfactauditurl)
- [DeleteFactAuditUrl - 删除事实性审核 URL](../../raw/_short/api-aimiaobi-2023-08-01-deletefactauditurl-b6796061bd36bd1d.md) · [官网](https://help.aliyun.com/zh/model-studio/api-aimiaobi-2023-08-01-deletefactauditurl)
- [SubmitFactAuditUrl - 提交事实性审核 URL](../../raw/_short/api-aimiaobi-2023-08-01-submitfactauditurl-7ea215332c708901.md) · [官网](https://help.aliyun.com/zh/model-studio/api-aimiaobi-2023-08-01-submitfactauditurl)


