# agent development api aimiaobi 2023 08 01 dir wonderful pen mat 3213e0acd8096e68

本页面汇总 AiMiaoBi（妙笔）`2023-08-01` 版本 API 中「素材库 - 自定义文本」目录下的全部接口，用于在业务空间内管理自定义文本素材（增删改查）以及从外部链接提取文档内容。所有接口共享 `AgentKey` 作为业务空间标识，返回统一的 PlainResult 结构，可通过 OpenAPI Explorer 在线调试并生成 SDK 示例代码。

## 接口总览

该目录共包含 6 个接口，详见 [妙笔-素材库-自定义文本](../../raw/_short/api-aimiaobi-2023-08-01-dir-wonderful-pen-materi-e051ab36110d3617.md)：

| 接口 | 功能 | RAM Action | 访问级别 |
| --- | --- | --- | --- |
| SaveCustomText | 新建自定义文本 | `aimiaobi:SaveCustomText` | create |
| GetCustomText | 按主键 ID 获取单条文本 | `aimiaobi:GetCustomText` | get |
| ListCustomText | 获取文本列表 | `aimiaobi:ListCustomText` | list |
| UpdateCustomText | 更新标题/内容 | `aimiaobi:UpdateCustomText` | update |
| DeleteCustomText | 删除指定文本 | `aimiaobi:DeleteCustomText` | delete |
| DocumentExtraction | 从 URL 批量提取文档内容 | `aimiaobi:DocumentExtraction` | get |

所有接口的资源类型均为「全部资源」（`*`），不支持资源级授权，无条件关键字和关联操作。为 RAM 用户/角色授权时，在权限策略的 `Action` 元素中填写上表中的操作名即可。

## 关键参数

### 公共请求参数

- **AgentKey**（string，必填）：业务空间唯一标识，形如 `xxxxx_p_efm`。所有接口均需传入，获取方式参见阿里云文档「获取 AccessKey、AppId 与 AgentKey」。
- **CommodityCode**（string，选填）：商品 code，仅 CRUD 五个接口支持；`DocumentExtraction` 无此参数。

### 各接口专有参数

| 接口 | 参数 | 说明 |
| --- | --- | --- |
| [GetCustomText - 获取自定义文本](../../raw/_short/api-aimiaobi-2023-08-01-getcustomtext-8157bfb9335a59f8.md) | `Id`（long，必填） | 目标文本的主键 ID |
| [UpdateCustomText - 更新自定义文本](../../raw/_short/api-aimiaobi-2023-08-01-updatecustomtext-8c266521c9515813.md) | `Id`（必填）、`Title`、`Content`（均选填） | 按 ID 更新，标题和内容按需传入 |
| [SaveCustomText - 保存自定义文本](../../raw/_short/api-aimiaobi-2023-08-01-savecustomtext-3e5e75cf554b196d.md) | `Title`、`Content`（均选填） | 创建新记录，无需传 Id |
| DeleteCustomText | `Id`（long，必填） | 待删除记录的主键 ID |
| ListCustomText | 无额外参数 | 仅按 AgentKey（及可选 CommodityCode）拉取列表 |
| [DocumentExtraction - 文档提取](../../raw/_short/api-aimiaobi-2023-08-01-documentextraction-aa864d298372391a.md) | `Urls`（array，必填），元素 `Url`（string，必填） | 待提取的链接列表，单个 URL 长度不能超过 2048 |

### 返回结构（PlainResult）

所有接口返回统一外层字段：

- `RequestId`：请求唯一标识，排查问题时提供给工单。
- `Success`（boolean）/ `HttpStatusCode`（integer）/ `Code`（string）/ `Message`（string）：调用结果状态。
- `Data`：业务数据，类型因接口而异：

| 接口 | Data 类型 | 含义 |
| --- | --- | --- |
| SaveCustomText / UpdateCustomText | long | 记录主键 ID |
| DeleteCustomText | boolean | 是否删除成功 |
| GetCustomText | object | 单条文本：`Id`、`Title`、`Content`、`CreateTime`、`CreateUser`、`UpdateTime`、`UpdateUser` |
| ListCustomText | array\<object\> | 文本对象数组，字段同上 |
| DocumentExtraction | array\<object\> | 文档对象：`Title`、`Content`、`Summary`、`Author`、`Source`、`Tag`、`PubTime`、`Url`、`DocId`（自定义唯一 ID）、`DocUuid`（内部唯一标识） |

> **注意**：不同接口文档中 `Code` 的示例值不一致——GetCustomText 与 UpdateCustomText 的示例为 `NoData`，而 List/Delete/Save/DocumentExtraction 为 `successful`。判断调用是否成功请以 `Success` 和 `HttpStatusCode` 为准，不要硬编码匹配 `Code` 字符串。

## 使用方式

### 典型工作流

1. **入库**：调用 `SaveCustomText` 写入标题和内容，从返回的 `Data` 中取得新记录的 `Id`。
2. **检索**：用 `ListCustomText` 遍历素材，或用 `GetCustomText` 按 `Id` 精确读取。
3. **维护**：用 `UpdateCustomText` 修改内容，用 `DeleteCustomText` 清理过期素材。
4. **外部素材导入**：调用 `DocumentExtraction` 传入 URL 列表，拿到结构化的标题、正文、摘要等字段后，再交给 `SaveCustomText` 落库。

### 调试与 SDK

每个接口均可在 OpenAPI Explorer 中直接运行（免去手工计算签名），成功后可自动生成 SDK 代码示例，例如：

- `https://api.aliyun.com/api/AiMiaoBi/2023-08-01/SaveCustomText`
- `https://api.aliyun.com/api/AiMiaoBi/2023-08-01/DocumentExtraction`

将路径末段替换为对应接口名即可调试其余接口。

### 返回示例（SaveCustomText）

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

其中 `Data: 5` 即新建文本的主键 ID，后续 Get/Update/Delete 均以此 ID 定位记录。

## 限制和注意事项

- **URL 长度限制**：`DocumentExtraction` 的单个 URL 不得超过 2048 字符；`Urls` 为必填数组，需至少提供一个链接。
- **分页缺失**：`ListCustomText` 的请求参数中没有分页字段（PageNumber/PageSize 等），返回全量数组。素材量大时需自行评估响应体积与耗时。
- **权限粒度**：六个接口均只支持「全部资源」级授权，无法按单条素材做资源级隔离；多租户场景请通过不同的 `AgentKey`（业务空间）隔离数据。
- **字段选填不等于可空业务**：`SaveCustomText` 的 `Title`、`Content` 在协议上均为选填，但作为素材入库建议两者都传，否则可能产生无意义记录。
- **错误处理**：完整错误码见 [错误中心](https://api.aliyun.com/document/AiMiaoBi/2023-08-01/errorCode)。建议统一按 `Success == false` 分支处理，并记录 `RequestId` 便于排查。

> **注意**：`DocumentExtraction` 返回的 `DocId`（文档自定义唯一 ID）与 `DocUuid`（内部唯一标识）是文档提取域的标识，与自定义文本 CRUD 接口使用的 `Id`（long 型主键）不是同一套体系，二者不可混用；提取结果需经 `SaveCustomText` 入库后才会获得 CRUD 体系的 `Id`。

## 来源文档

- [妙笔-素材库-自定义文本](../../raw/_short/api-aimiaobi-2023-08-01-dir-wonderful-pen-materi-e051ab36110d3617.md) · [官网](https://help.aliyun.com/zh/model-studio/api-aimiaobi-2023-08-01-dir-wonderful-pen-material-library-custom-text)
- [GetCustomText - 获取自定义文本](../../raw/_short/api-aimiaobi-2023-08-01-getcustomtext-8157bfb9335a59f8.md) · [官网](https://help.aliyun.com/zh/model-studio/api-aimiaobi-2023-08-01-getcustomtext)
- [UpdateCustomText - 更新自定义文本](../../raw/_short/api-aimiaobi-2023-08-01-updatecustomtext-8c266521c9515813.md) · [官网](https://help.aliyun.com/zh/model-studio/api-aimiaobi-2023-08-01-updatecustomtext)
- [ListCustomText - 获取自定义文本列表](../../raw/_short/api-aimiaobi-2023-08-01-listcustomtext-b5954f5a136d9fb9.md) · [官网](https://help.aliyun.com/zh/model-studio/api-aimiaobi-2023-08-01-listcustomtext)
- [DeleteCustomText - 删除自定义文本](../../raw/_short/api-aimiaobi-2023-08-01-deletecustomtext-49ecdbe276c7d043.md) · [官网](https://help.aliyun.com/zh/model-studio/api-aimiaobi-2023-08-01-deletecustomtext)
- [SaveCustomText - 保存自定义文本](../../raw/_short/api-aimiaobi-2023-08-01-savecustomtext-3e5e75cf554b196d.md) · [官网](https://help.aliyun.com/zh/model-studio/api-aimiaobi-2023-08-01-savecustomtext)
- [DocumentExtraction - 文档提取](../../raw/_short/api-aimiaobi-2023-08-01-documentextraction-aa864d298372391a.md) · [官网](https://help.aliyun.com/zh/model-studio/api-aimiaobi-2023-08-01-documentextraction)


