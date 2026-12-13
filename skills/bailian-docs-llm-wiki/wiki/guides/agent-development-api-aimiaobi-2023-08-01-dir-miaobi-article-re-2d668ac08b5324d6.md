# agent development api aimiaobi 2023 08 01 dir miaobi article re 2d668ac08b5324d6

本页面汇总百炼「妙笔」文章审校中**事实性审核信源 URL 管理**相关的 OpenAPI（产品代号 `AiMiaoBi`，版本 `2023-08-01`）。事实性审核默认通过联网搜索判断文章内容的正误；通过这组接口，开发者可以自定义审核所使用的信源 URL 列表，将检索范围限定在指定站点内。接口共 3 个：提交（Submit）、查询（Get）、删除（Delete）。

## 功能与接口清单

事实性审核在「联网搜索 + 判断正误」的基础上，支持用户自定义搜索来源 URL。目录结构见 [妙笔-文章审校-事实性审核](../../raw/_short/api-aimiaobi-2023-08-01-dir-miaobi-article-revie-98f73446d0d8df02.md)。

| 接口 | 作用 | RAM Action | 文档标注的访问级别 |
| --- | --- | --- | --- |
| `SubmitFactAuditUrl` | 新增一条信源 URL | `aimiaobi:SubmitFactAuditUrl` | create |
| `GetFactAuditUrl` | 查询当前生效的信源 URL 列表 | `aimiaobi:GetFactAuditUrl` | delete |
| `DeleteFactAuditUrl` | 删除指定信源 URL | `aimiaobi:DeleteFactAuditUrl` | delete |

三个接口均**不支持资源级授权**（资源类型为「全部资源 `*`」），无条件关键字、无关联操作。

> **注意**：[GetFactAuditUrl - 获取事实性审核 URL](../../raw/_short/api-aimiaobi-2023-08-01-getfactauditurl-99a00a3a6ceaa9b7.md) 中该只读接口的访问级别被标注为 `delete`，与接口语义（读取列表）不符，疑为文档笔误。配置 RAM 策略时请以 `Action` 名称为准，不要依据访问级别推断权限范围。

## 关键参数

### 公共请求参数

| 名称 | 类型 | 必填 | 说明 | 示例 |
| --- | --- | --- | --- | --- |
| `WorkspaceId` | string | 是 | 百炼业务空间唯一标识 | `llm-xx` |
| `Url` | string | Submit/Delete 必填 | 信源 URL；Get 接口不需要该参数 | `https://aliyun.com` |

- **Submit**：新增后，事实性审核只从已配置的 URL 列表中取信息；未配置任何 URL 时默认全网检索。
- **Delete**：传入的 `Url` 必须与 `GetFactAuditUrl` 返回结果**完全一致**才能删除成功，详见 [DeleteFactAuditUrl - 删除事实性审核 URL](../../raw/_short/api-aimiaobi-2023-08-01-deletefactauditurl-b6796061bd36bd1d.md)。

### 返回结构

三个接口共用同一响应外层：

| 名称 | 类型 | 说明 |
| --- | --- | --- |
| `RequestId` | string | 请求 ID |
| `Success` | boolean | 本次请求是否成功 |
| `Code` | string | 状态码 |
| `Message` | string | 错误说明 |
| `HttpStatusCode` | integer | HTTP 状态码 |
| `Data` | string / array | 业务数据，见下 |

`Data` 差异：

- `SubmitFactAuditUrl` / `DeleteFactAuditUrl`：string，成功提示 `SUCCESSED`。
- `GetFactAuditUrl`：array of string，当前生效的信源 URL 列表。**列表为空 = 全网检索；列表非空 = 仅从列表内 URL 获取信息。**

Get 接口返回示例：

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

> **注意**：三篇接口文档的「正常返回示例」中 `Success=true`、`Message=success`，但 `Code` 均为 `DataNotExists`（数据不存在），示例值自相矛盾。业务判断请以 `Success` 与 `HttpStatusCode` 为准，`Code` 仅在失败时用于定位错误，不要硬编码匹配 `DataNotExists`。

## 使用方式

### 调试与 SDK

可在 OpenAPI Explorer 中直接运行，免去签名计算，并自动生成 SDK 代码示例：

- `https://api.aliyun.com/api/AiMiaoBi/2023-08-01/SubmitFactAuditUrl`
- `https://api.aliyun.com/api/AiMiaoBi/2023-08-01/GetFactAuditUrl`
- `https://api.aliyun.com/api/AiMiaoBi/2023-08-01/DeleteFactAuditUrl`

### 典型流程：限定信源 → 校验 → 清理

1. **提交信源**：调用 `SubmitFactAuditUrl`，传入 `WorkspaceId` 与 `Url`，逐条添加。
2. **查询确认**：调用 `GetFactAuditUrl` 获取当前列表，确认配置已生效（返回非空即表示审核不再走全网检索）。
3. **删除信源**：从上一步返回的 `Data` 数组中**原样取值**填入 `DeleteFactAuditUrl` 的 `Url` 入参，避免自行拼接或规范化 URL。
4. **恢复全网检索**：删除列表中所有 URL，使 `Data` 为空数组。

> **注意**：`SubmitFactAuditUrl` 的入参示例为 `https://aliyun.com`（带协议），而 `GetFactAuditUrl` 的返回示例为 `aliyun.com`（不带协议）。服务端可能对 URL 做了归一化处理，因此**删除时务必使用 Get 的返回值**，而不是提交时的原始字符串，否则会删除失败。参见 [SubmitFactAuditUrl - 提交事实性审核 URL](../../raw/_short/api-aimiaobi-2023-08-01-submitfactauditurl-7ea215332c708901.md)。

## 限制与注意事项

- **配额**：每位用户最多配置 **10 条**信源 URL。超出后需先删除旧 URL 再新增。
- **配额口径**：文档表述为「每位用户」，而接口以 `WorkspaceId` 为维度传参。多业务空间场景下配额是否共享未在文档中明确，建议以实际调用结果为准。
- **检索范围是全局开关式语义**：只要列表中存在任意一条 URL，审核就**不再**回退到全网检索。若配置的站点覆盖不足，可能导致事实性审核无法给出判定，请谨慎选择信源。
- **权限**：三个 Action 均为账号级（全部资源）授权，无法按业务空间做资源级隔离；如需按空间隔离，需在业务侧自行控制 `WorkspaceId` 的下发。
- **错误码**：统一查阅错误中心 `https://api.aliyun.com/document/AiMiaoBi/2023-08-01/errorCode`。
- **幂等性**：文档未说明重复提交同一 URL 的行为（是否去重、是否占用配额），建议提交前先 Get 一次做去重判断。

## 来源文档

- [妙笔-文章审校-事实性审核](../../raw/_short/api-aimiaobi-2023-08-01-dir-miaobi-article-revie-98f73446d0d8df02.md) · [官网](https://help.aliyun.com/zh/model-studio/api-aimiaobi-2023-08-01-dir-miaobi-article-review-factual-review)
- [GetFactAuditUrl - 获取事实性审核 URL](../../raw/_short/api-aimiaobi-2023-08-01-getfactauditurl-99a00a3a6ceaa9b7.md) · [官网](https://help.aliyun.com/zh/model-studio/api-aimiaobi-2023-08-01-getfactauditurl)
- [SubmitFactAuditUrl - 提交事实性审核 URL](../../raw/_short/api-aimiaobi-2023-08-01-submitfactauditurl-7ea215332c708901.md) · [官网](https://help.aliyun.com/zh/model-studio/api-aimiaobi-2023-08-01-submitfactauditurl)
- [DeleteFactAuditUrl - 删除事实性审核 URL](../../raw/_short/api-aimiaobi-2023-08-01-deletefactauditurl-b6796061bd36bd1d.md) · [官网](https://help.aliyun.com/zh/model-studio/api-aimiaobi-2023-08-01-deletefactauditurl)


