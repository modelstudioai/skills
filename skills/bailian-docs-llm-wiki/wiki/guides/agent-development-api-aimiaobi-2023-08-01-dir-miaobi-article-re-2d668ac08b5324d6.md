# agent development api aimiaobi 2023 08 01 dir miaobi article re 2d668ac08b5324d6

本页面汇总 AiMiaoBi（妙笔）`2023-08-01` 版本中「文章审校 - 事实性审核」目录下的信源 URL 管理接口。事实性审核默认通过联网搜索判断内容正误，开发者可通过这组接口自定义审核所依据的信源 URL 列表，从而把检索范围限定在指定站点内。目录本身仅作为索引，实际能力由 Submit / Get / Delete 三个接口提供，参见 [妙笔-文章审校-事实性审核](../../raw/_short/api-aimiaobi-2023-08-01-dir-miaobi-article-revie-98f73446d0d8df02.md)。

## 接口清单与能力

| 接口 | 作用 | RAM Action | 文档标注的访问级别 |
| --- | --- | --- | --- |
| SubmitFactAuditUrl | 新增一条审核信源 URL | `aimiaobi:SubmitFactAuditUrl` | create |
| GetFactAuditUrl | 查询当前生效的信源 URL 列表 | `aimiaobi:GetFactAuditUrl` | delete |
| DeleteFactAuditUrl | 删除指定的信源 URL | `aimiaobi:DeleteFactAuditUrl` | delete |

三个接口均**不支持资源级授权**，资源类型为「全部资源（`*`）」，无条件关键字、无关联操作。在 RAM 权限策略的 `Action` 元素中填入上表中的操作名即可授权。

> **注意**：[GetFactAuditUrl - 获取事实性审核 URL](../../raw/_short/api-aimiaobi-2023-08-01-getfactauditurl-99a00a3a6ceaa9b7.md) 的授权表中把只读查询接口的访问级别标为 `delete`，与接口语义（Read/List）不符，疑为文档笔误。配置最小权限策略时建议按 Action 名精确授权，不要依赖该「访问级别」字段做批量策略推导。

## 关键参数

### 公共请求参数

| 名称 | 类型 | 必填 | 说明 |
| --- | --- | --- | --- |
| WorkspaceId | string | 是 | 百炼业务空间唯一标识，示例 `llm-xx`。三个接口均必填 |
| Url | string | 是（仅 Submit / Delete） | 信源 URL。Submit 为待新增的 URL；Delete 为待删除的 URL |

- Submit：`Url` 为希望使用的审核信息来源，例如 `https://aliyun.com`。
- Delete：`Url` **必须与 GetFactAuditUrl 返回的字符串完全一致**才能删除成功，详见 [DeleteFactAuditUrl - 删除事实性审核 URL](../../raw/_short/api-aimiaobi-2023-08-01-deletefactauditurl-b6796061bd36bd1d.md)。
- Get：无 `Url` 入参，仅传 `WorkspaceId`。

### 公共返回结构

| 名称 | 类型 | 说明 |
| --- | --- | --- |
| RequestId | string | 请求 ID |
| Success | boolean | 本次请求是否成功 |
| Code | string | 状态码，如 `DataNotExists` |
| Message | string | 错误说明 |
| HttpStatusCode | integer | HTTP 状态码 |
| Data | string / array | Submit、Delete 返回字符串提示（如 `SUCCESSED`）；Get 返回 URL 字符串数组 |

Get 的返回示例：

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

> **注意**：三篇接口文档的「正常返回示例」中 `Success` 为 `true`、`Message` 为 `success`，但 `Code` 仍写作 `DataNotExists`。该字段示例值不可作为成功判定依据，实际集成请以 `Success` 与 `HttpStatusCode` 为准，`Code`/`Message` 仅用于失败排查。

## 使用方式

### 检索范围的行为规则

- 未配置任何信源 URL：事实性审核从**全网**检索所需信息。
- 已配置至少一条信源 URL：审核信息**只从配置的 URL 列表**中获取，不再全网检索。

因此，新增第一条 URL 会立即改变审核的检索行为；若希望恢复全网检索，需通过 Delete 清空列表。规则说明见 [SubmitFactAuditUrl - 提交事实性审核 URL](../../raw/_short/api-aimiaobi-2023-08-01-submitfactauditurl-7ea215332c708901.md)。

### 典型调用流程

1. `GetFactAuditUrl(WorkspaceId)` —— 读取当前列表，确认剩余配额与已有条目。
2. `SubmitFactAuditUrl(WorkspaceId, Url)` —— 逐条新增信源（单次一条）。
3. 再次 `GetFactAuditUrl` —— 校验落库结果，并记录返回的 URL 原始字符串。
4. `DeleteFactAuditUrl(WorkspaceId, Url)` —— 用上一步返回的字符串原样传入，删除不需要的信源。

### 调试与 SDK

三个接口均可在 OpenAPI Explorer 中直接运行，免去签名计算，运行成功后可自动生成 SDK 代码示例：

- `https://api.aliyun.com/api/AiMiaoBi/2023-08-01/SubmitFactAuditUrl`
- `https://api.aliyun.com/api/AiMiaoBi/2023-08-01/GetFactAuditUrl`
- `https://api.aliyun.com/api/AiMiaoBi/2023-08-01/DeleteFactAuditUrl`

错误码统一查阅错误中心：`https://api.aliyun.com/document/AiMiaoBi/2023-08-01/errorCode`。

## 限制与注意事项

- **配额上限**：每位用户最多配置 **10 条**信源 URL。批量导入前应先 Get 校验数量，超限会失败。
- **粒度限制**：Submit / Delete 每次只处理一个 `Url`，批量操作需自行循环并做好幂等与失败重试。
- **URL 字符串一致性**：Submit 文档示例为 `https://aliyun.com`，而 Get 文档返回示例为 `aliyun.com`（无协议头）。

> **注意**：上述两处示例的 URL 形态不一致，说明服务端可能对 URL 做了归一化存储。由于 Delete 要求入参与 Get 出参严格一致，**不要直接复用 Submit 时的原始字符串去删除**，务必先调用 GetFactAuditUrl 取回实际存储值再删除。

- **作用域**：文档中配额描述为「每位用户」，而请求参数以 `WorkspaceId` 划分业务空间，二者口径未明确对齐；跨业务空间调用时建议实测确认配额是按账号还是按空间计算。
- **本目录不含审核执行接口**：这三个接口只管理信源 URL，不返回审校结论。文章事实性审核的执行接口属于「文章审校」其他目录，需另行查阅。
- **权限最小化**：由于不支持资源级授权，授予任一 Action 即等于授予该操作在全部资源上的权限，生产环境建议按操作拆分策略（如只读角色仅授予 `aimiaobi:GetFactAuditUrl`）。

## 来源文档

- [SubmitFactAuditUrl - 提交事实性审核 URL](../../raw/_short/api-aimiaobi-2023-08-01-submitfactauditurl-7ea215332c708901.md) · [官网](https://help.aliyun.com/zh/model-studio/api-aimiaobi-2023-08-01-submitfactauditurl)
- [妙笔-文章审校-事实性审核](../../raw/_short/api-aimiaobi-2023-08-01-dir-miaobi-article-revie-98f73446d0d8df02.md) · [官网](https://help.aliyun.com/zh/model-studio/api-aimiaobi-2023-08-01-dir-miaobi-article-review-factual-review)
- [GetFactAuditUrl - 获取事实性审核 URL](../../raw/_short/api-aimiaobi-2023-08-01-getfactauditurl-99a00a3a6ceaa9b7.md) · [官网](https://help.aliyun.com/zh/model-studio/api-aimiaobi-2023-08-01-getfactauditurl)
- [DeleteFactAuditUrl - 删除事实性审核 URL](../../raw/_short/api-aimiaobi-2023-08-01-deletefactauditurl-b6796061bd36bd1d.md) · [官网](https://help.aliyun.com/zh/model-studio/api-aimiaobi-2023-08-01-deletefactauditurl)


