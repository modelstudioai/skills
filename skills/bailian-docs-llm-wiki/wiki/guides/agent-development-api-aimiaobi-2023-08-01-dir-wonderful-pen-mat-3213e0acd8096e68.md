# agent development api aimiaobi 2023 08 01 dir wonderful pen mat 3213e0acd8096e68

本页汇总 AiMiaoBi（妙笔）`2023-08-01` 版本 API 中「素材库 - 自定义文本」目录下的全部接口，用于在业务空间内管理可复用的写作素材（标题 + 正文），并支持从外部链接批量提取文档内容。共 6 个接口：5 个 CRUD/列表操作加 1 个文档提取工具接口，均通过阿里云 OpenAPI 调用，需 RAM 授权与 `AgentKey` 业务空间标识。

## 接口总览

| 接口 | 用途 | RAM Action | 访问级别 |
| --- | --- | --- | --- |
| SaveCustomText | 新建自定义文本 | `aimiaobi:SaveCustomText` | create |
| GetCustomText | 按主键 ID 查询单条 | `aimiaobi:GetCustomText` | get |
| ListCustomText | 获取当前空间的文本列表 | `aimiaobi:ListCustomText` | list |
| UpdateCustomText | 更新标题/内容 | `aimiaobi:UpdateCustomText` | update |
| DeleteCustomText | 按主键 ID 删除 | `aimiaobi:DeleteCustomText` | delete |
| DocumentExtraction | 从 URL 列表提取文档内容 | `aimiaobi:DocumentExtraction` | get |

完整目录见 [妙笔-素材库-自定义文本](../../raw/_short/api-aimiaobi-2023-08-01-dir-wonderful-pen-materi-e051ab36110d3617.md)。所有接口的资源类型均为「全部资源」（`*`），不支持资源级授权，也无条件关键字和关联操作依赖。

## 关键参数

### 公共请求参数

- `AgentKey`（string，必填）：业务空间唯一标识，形如 `xxxxx_p_efm`，所有接口都必须传入。
- `CommodityCode`（string，可选）：商品 code，仅 CRUD 类接口支持；`DocumentExtraction` 无此参数。

### 各接口专有参数

| 接口 | 必填 | 可选 |
| --- | --- | --- |
| SaveCustomText | — | `Title`、`Content` |
| GetCustomText | `Id`（long） | — |
| ListCustomText | — | — |
| UpdateCustomText | `Id`（long） | `Title`、`Content` |
| DeleteCustomText | `Id`（long） | — |
| DocumentExtraction | `Urls`（array of string） | — |

`Urls` 中每个 URL 长度不得超过 **2048** 字符，详见 [DocumentExtraction - 文档提取](../../raw/_short/api-aimiaobi-2023-08-01-documentextraction-aa864d298372391a.md)。

### 统一返回结构（PlainResult）

所有接口返回同一外层结构：`RequestId`、`Success`（boolean）、`Code`、`Message`、`HttpStatusCode`、`Data`。差异只在 `Data`：

| 接口 | Data 类型 | 含义 |
| --- | --- | --- |
| SaveCustomText | long | 新建记录的主键 ID |
| UpdateCustomText | long | 业务数据（示例值 48） |
| DeleteCustomText | boolean | 是否删除成功 |
| GetCustomText | object | 单条文稿对象 |
| ListCustomText | array\<object\> | 文稿对象数组 |
| DocumentExtraction | array\<object\> | 提取出的文档对象数组 |

**文稿对象字段**：`Id`、`Title`、`Content`、`CreateTime`、`CreateUser`、`UpdateTime`、`UpdateUser`。

**文档对象字段**（DocumentExtraction）：`DocId`（自定义唯一 ID）、`DocUuid`（内部唯一标识）、`Title`、`Content`、`Summary`、`Author`、`Source`、`Tag`、`PubTime`、`Url`。

## 使用方式

### 典型素材入库流程

1. 调用 `DocumentExtraction` 传入一批文章 URL，拿到 `Title` / `Content` / `Summary`。
2. 用 `SaveCustomText` 将需要的内容写入素材库，记录返回的 `Data`（主键 ID）。
3. 后续通过 `ListCustomText` 浏览、`GetCustomText` 取详情、`UpdateCustomText` 修订、`DeleteCustomText` 清理。

保存示例返回（[SaveCustomText - 保存自定义文本](../../raw/_short/api-aimiaobi-2023-08-01-savecustomtext-3e5e75cf554b196d.md)）：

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

### 调试与 SDK

每个接口都可在 OpenAPI Explorer 中直接运行（免手工签名），并自动生成 SDK 代码示例，例如 `https://api.aliyun.com/api/AiMiaoBi/2023-08-01/ListCustomText`。错误码统一查阅 `https://api.aliyun.com/document/AiMiaoBi/2023-08-01/errorCode`。

### 权限配置

在 RAM 策略的 `Action` 中按需授予上表中的权限点。只读场景（素材检索）至少需要 `aimiaobi:ListCustomText` + `aimiaobi:GetCustomText`；写入场景再补 `SaveCustomText` / `UpdateCustomText` / `DeleteCustomText`。

## 限制与注意事项

- **无分页参数**：[ListCustomText - 获取自定义文本列表](../../raw/_short/api-aimiaobi-2023-08-01-listcustomtext-b5954f5a136d9fb9.md) 的请求参数仅有 `AgentKey` 和 `CommodityCode`，未提供页码、页大小或过滤条件，返回全量数组。素材量大时需自行在客户端做筛选与截断。
- **URL 长度上限 2048**，且 `Urls` 为必填数组；文档未给出单次批量条数上限，建议分批提交并做失败重试。
- **字段可选性**：`SaveCustomText` 的 `Title` 与 `Content` 均标记为非必填，实际业务中应至少提供 `Content`，否则素材无意义。
- **时间字段为字符串**：`CreateTime` / `UpdateTime` / `PubTime` 均为 string（`PubTime` 示例格式 `2024-05-14 08:54:33`），解析时不要假定固定时区或 ISO 8601。
- **删除不可逆**：`DeleteCustomText` 仅凭 `Id` 删除，返回 `Data: true` 表示成功，无软删除/回收站说明。

> **注意**：`Code` / `Message` 的示例值在各文档间不一致——[GetCustomText - 获取自定义文本](../../raw/_short/api-aimiaobi-2023-08-01-getcustomtext-8157bfb9335a59f8.md) 与 [UpdateCustomText - 更新自定义文本](../../raw/_short/api-aimiaobi-2023-08-01-updatecustomtext-8c266521c9515813.md) 给出 `Code: "NoData"` / `Message: "success"`，而 Save / List / Delete / DocumentExtraction 给出 `Code: "successful"` / `Message: "successful"`。这些只是文档示例占位，**不要**用 `Code == "successful"` 作为成功判据，请以 `Success` 布尔值和 `HttpStatusCode` 为准。

> **注意**：`UpdateCustomText` 的 `Data` 类型为 long（示例 48），语义标注为「业务数据」而非明确的「主键 ID」，与 `SaveCustomText` 的返回含义可能不同；若需确认更新后的记录，建议再调一次 `GetCustomText`，不要直接把该返回值当作新 ID 使用。

## 来源文档

- [妙笔-素材库-自定义文本](../../raw/_short/api-aimiaobi-2023-08-01-dir-wonderful-pen-materi-e051ab36110d3617.md) · [官网](https://help.aliyun.com/zh/model-studio/api-aimiaobi-2023-08-01-dir-wonderful-pen-material-library-custom-text)
- [GetCustomText - 获取自定义文本](../../raw/_short/api-aimiaobi-2023-08-01-getcustomtext-8157bfb9335a59f8.md) · [官网](https://help.aliyun.com/zh/model-studio/api-aimiaobi-2023-08-01-getcustomtext)
- [UpdateCustomText - 更新自定义文本](../../raw/_short/api-aimiaobi-2023-08-01-updatecustomtext-8c266521c9515813.md) · [官网](https://help.aliyun.com/zh/model-studio/api-aimiaobi-2023-08-01-updatecustomtext)
- [ListCustomText - 获取自定义文本列表](../../raw/_short/api-aimiaobi-2023-08-01-listcustomtext-b5954f5a136d9fb9.md) · [官网](https://help.aliyun.com/zh/model-studio/api-aimiaobi-2023-08-01-listcustomtext)
- [SaveCustomText - 保存自定义文本](../../raw/_short/api-aimiaobi-2023-08-01-savecustomtext-3e5e75cf554b196d.md) · [官网](https://help.aliyun.com/zh/model-studio/api-aimiaobi-2023-08-01-savecustomtext)
- [DeleteCustomText - 删除自定义文本](../../raw/_short/api-aimiaobi-2023-08-01-deletecustomtext-49ecdbe276c7d043.md) · [官网](https://help.aliyun.com/zh/model-studio/api-aimiaobi-2023-08-01-deletecustomtext)
- [DocumentExtraction - 文档提取](../../raw/_short/api-aimiaobi-2023-08-01-documentextraction-aa864d298372391a.md) · [官网](https://help.aliyun.com/zh/model-studio/api-aimiaobi-2023-08-01-documentextraction)


