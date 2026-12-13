# agent development api aimiaobi 2023 08 01 dir wonderful pen mat 3213e0acd8096e68

本页汇总百炼「妙笔（AiMiaoBi）2023-08-01」版本中**素材库 - 自定义文本**目录下的 OpenAPI 接口，包括自定义文本的增删改查（SaveCustomText / GetCustomText / UpdateCustomText / DeleteCustomText / ListCustomText）以及从链接抽取正文的 DocumentExtraction。这些接口用于把业务侧的写作素材（标题 + 正文）沉淀到指定业务空间（AgentKey）中，供妙笔后续写作、检索类能力使用。完整接口清单见 [妙笔-素材库-自定义文本](../../raw/_short/api-aimiaobi-2023-08-01-dir-wonderful-pen-materi-e051ab36110d3617.md)。

## 接口一览

| 接口 | 作用 | RAM Action | 访问级别 | 关键入参 | Data 类型 |
| --- | --- | --- | --- | --- | --- |
| SaveCustomText | 新建自定义文本 | `aimiaobi:SaveCustomText` | create | AgentKey、Title、Content | long（新建记录主键 ID） |
| GetCustomText | 按 ID 查询单条 | `aimiaobi:GetCustomText` | get | AgentKey、Id | object（文稿对象） |
| UpdateCustomText | 按 ID 更新 | `aimiaobi:UpdateCustomText` | update | AgentKey、Id、Title、Content | long |
| DeleteCustomText | 按 ID 删除 | `aimiaobi:DeleteCustomText` | delete | AgentKey、Id | boolean |
| ListCustomText | 列出全部自定义文本 | `aimiaobi:ListCustomText` | list | AgentKey | array&lt;object&gt; |
| DocumentExtraction | 从 URL 抽取文档内容 | `aimiaobi:DocumentExtraction` | get | AgentKey、Urls | array&lt;object&gt;（文档对象） |

所有接口的资源类型均为「全部资源（`*`）」，不支持资源级授权，也没有条件关键字与关联操作。

## 关键参数

### 公共参数

- `AgentKey`（string，**必填**）：业务空间唯一标识，形如 `xxxxx_p_efm`。所有接口都必须携带，数据按业务空间隔离。获取方式参见官方文档「获取 AccessKey、AppId 与 AgentKey」。
- `CommodityCode`（string，选填）：商品 code，用于区分商品/计费形态；DocumentExtraction 未定义该参数。

### 自定义文本字段

- `Id`（long）：主键 ID。Get / Update / Delete 必填；Save 返回该 ID，后续操作应保存复用。
- `Title`（string）、`Content`（string）：标题与正文。在 Save / Update 中**均标记为非必填**，实际业务中建议至少传入 `Content`，避免写入空素材。
- 只读字段：`CreateTime`、`CreateUser`、`UpdateTime`、`UpdateUser`，由服务端维护，仅在 Get / List 的返回中出现。

### DocumentExtraction 参数与返回

请求侧 `Urls` 为数组且必填，数组元素 `Url` 为字符串且必填，**单个 URL 长度不超过 2048**。返回的文档对象字段比自定义文本更丰富：

- `Title`、`Content`、`Summary`（摘要）、`Author`、`Source`、`Tag`、`PubTime`（如 `2024-05-14 08:54:33`）
- `Url`：原文地址（示例为 `.docx` 链接）
- `DocId`：调用方自定义的唯一 ID；`DocUuid`：服务端内部文档唯一标识（如 `8df2d69d63a247b6b52ff455b2d426b6`）

详见 [DocumentExtraction - 文档提取](../../raw/_short/api-aimiaobi-2023-08-01-documentextraction-aa864d298372391a.md)。

## 统一返回结构

所有接口返回 PlainResult 包装体：

| 字段 | 类型 | 说明 |
| --- | --- | --- |
| `RequestId` | string | 请求唯一标识，排障时提供 |
| `Success` | boolean | 业务是否成功 |
| `Code` | string | 状态码，成功通常为 `successful` |
| `Message` | string | 错误说明 |
| `HttpStatusCode` | integer | HTTP 状态码，正常为 200 |
| `Data` | 见上表 | 业务数据，类型随接口而异 |

典型成功响应（以保存为例，`Data` 为新建 ID）：

```json
{
  "Code": "successful",
  "Data": 5,
  "HttpStatusCode": 200,
  "Message": "successful",
  "RequestId": "1813ceee-7fe5-41b4-87e5-982a4d18cca5",
  "Success": true
}
```

> **注意**：[GetCustomText - 获取自定义文本](../../raw/_short/api-aimiaobi-2023-08-01-getcustomtext-8157bfb9335a59f8.md) 与 [UpdateCustomText - 更新自定义文本](../../raw/_short/api-aimiaobi-2023-08-01-updatecustomtext-8c266521c9515813.md) 的“正常返回示例”中 `Code` 为 `NoData`、`Message` 为 `success`，却同时给出 `Success: true` 和有效 `Data`，与 Save/Delete/List 的 `successful` 不一致。判断成功请以 `Success` 与 `HttpStatusCode` 为准，不要硬编码匹配 `Code == "successful"`；`NoData` 语义上更接近“无数据”，示例存在文档瑕疵。

## 使用方式

1. **准备凭证与业务空间**：获取 AccessKey 与目标业务空间的 `AgentKey`；为 RAM 用户/角色授予上表对应的 `aimiaobi:*` Action（资源写 `*`）。
2. **调试与生成代码**：在 OpenAPI Explorer 中直接运行接口（如 `https://api.aliyun.com/api/AiMiaoBi/2023-08-01/SaveCustomText`），免去手工签名，运行成功后可自动生成 SDK 示例代码。
3. **典型素材入库链路**：
   - 有现成文本：`SaveCustomText` → 记录返回的 `Id`；需要修订时 `UpdateCustomText`；下线时 `DeleteCustomText`。
   - 只有网页/文档链接：先 `DocumentExtraction` 批量抽取，取返回的 `Title` / `Content` 再调用 `SaveCustomText` 落库（抽取结果本身不会自动写入自定义文本库）。
   - 校验与巡检：`GetCustomText` 按 ID 核对单条，`ListCustomText` 拉取全量列表。

## 限制与注意事项

- **无分页参数**：[ListCustomText - 获取自定义文本列表](../../raw/_short/api-aimiaobi-2023-08-01-listcustomtext-b5954f5a136d9fb9.md) 仅接受 `AgentKey` 与 `CommodityCode`，不支持分页、排序或按标题过滤，且返回每条记录的完整 `Content`。素材量大时响应体会显著膨胀，建议在客户端做缓存与增量同步，避免高频全量拉取。
- **URL 约束**：DocumentExtraction 的单个 URL 不得超过 2048 字符；文档未给出 `Urls` 数组的条数上限与抽取超时/并发限制，批量调用请自行分批并做重试与退避。
- **更新语义未明确**：UpdateCustomText 的 `Title`、`Content` 均为选填，文档未说明未传字段是“保持原值”还是“置空”。稳妥做法是先 `GetCustomText` 取回原值，再整体回传。
- **删除返回双重判断**：DeleteCustomText 的 `Data` 为 boolean，需同时确认 `Success == true` 且 `Data == true` 才视为删除成功。
- **ID 与空间强绑定**：`Id` 只在对应 `AgentKey` 的业务空间内有效，跨空间查询会取不到数据；`Id` 为 long，注意 JavaScript 等语言的精度问题。
- **权限最小化**：只读场景仅授予 `aimiaobi:GetCustomText` / `aimiaobi:ListCustomText` / `aimiaobi:DocumentExtraction`，写入与删除权限单独授予。
- **错误码**：各接口共用同一错误中心（`https://api.aliyun.com/document/AiMiaoBi/2023-08-01/errorCode`），排障时携带 `RequestId`。

## 来源文档

- [妙笔-素材库-自定义文本](../../raw/_short/api-aimiaobi-2023-08-01-dir-wonderful-pen-materi-e051ab36110d3617.md) · [官网](https://help.aliyun.com/zh/model-studio/api-aimiaobi-2023-08-01-dir-wonderful-pen-material-library-custom-text)
- [ListCustomText - 获取自定义文本列表](../../raw/_short/api-aimiaobi-2023-08-01-listcustomtext-b5954f5a136d9fb9.md) · [官网](https://help.aliyun.com/zh/model-studio/api-aimiaobi-2023-08-01-listcustomtext)
- [SaveCustomText - 保存自定义文本](../../raw/_short/api-aimiaobi-2023-08-01-savecustomtext-3e5e75cf554b196d.md) · [官网](https://help.aliyun.com/zh/model-studio/api-aimiaobi-2023-08-01-savecustomtext)
- [GetCustomText - 获取自定义文本](../../raw/_short/api-aimiaobi-2023-08-01-getcustomtext-8157bfb9335a59f8.md) · [官网](https://help.aliyun.com/zh/model-studio/api-aimiaobi-2023-08-01-getcustomtext)
- [UpdateCustomText - 更新自定义文本](../../raw/_short/api-aimiaobi-2023-08-01-updatecustomtext-8c266521c9515813.md) · [官网](https://help.aliyun.com/zh/model-studio/api-aimiaobi-2023-08-01-updatecustomtext)
- [DocumentExtraction - 文档提取](../../raw/_short/api-aimiaobi-2023-08-01-documentextraction-aa864d298372391a.md) · [官网](https://help.aliyun.com/zh/model-studio/api-aimiaobi-2023-08-01-documentextraction)
- [DeleteCustomText - 删除自定义文本](../../raw/_short/api-aimiaobi-2023-08-01-deletecustomtext-49ecdbe276c7d043.md) · [官网](https://help.aliyun.com/zh/model-studio/api-aimiaobi-2023-08-01-deletecustomtext)


