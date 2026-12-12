# agent development api aimiaobi 2023 08 01 dir wonderful pen mat 3213e0acd8096e68

本页汇总 AiMiaoBi（妙笔）`2023-08-01` 版本 API 中「素材库 - 自定义文本」目录下的全部接口，包括自定义文本的增删改查以及从 URL 提取文档内容的能力。这些接口用于为妙笔写作类应用维护可复用的文本素材，所有接口均以 `AgentKey`（业务空间标识）作为必填的租户隔离参数。

## 接口清单

目录索引见 [妙笔-素材库-自定义文本](../../raw/_short/api-aimiaobi-2023-08-01-dir-wonderful-pen-materi-e051ab36110d3617.md)。

| 接口 | 作用 | RAM Action | 访问级别 |
| --- | --- | --- | --- |
| SaveCustomText | 新建自定义文本，返回主键 ID | `aimiaobi:SaveCustomText` | create |
| GetCustomText | 按主键 ID 获取单条文本 | `aimiaobi:GetCustomText` | get |
| ListCustomText | 获取自定义文本列表 | `aimiaobi:ListCustomText` | list |
| UpdateCustomText | 按主键 ID 更新标题/内容 | `aimiaobi:UpdateCustomText` | update |
| DeleteCustomText | 按主键 ID 删除文本 | `aimiaobi:DeleteCustomText` | delete |
| DocumentExtraction | 从链接列表提取文档正文及元信息 | `aimiaobi:DocumentExtraction` | get |

所有接口的资源类型均为「全部资源」（`*`），不支持资源级授权，无条件关键字与关联操作。

## 关键参数

### 公共请求参数

| 名称 | 类型 | 必填 | 说明 |
| --- | --- | --- | --- |
| AgentKey | string | 是 | 业务空间唯一标识，示例 `xxxxx_p_efm` |
| CommodityCode | string | 否 | 商品 code（`DocumentExtraction` 无此参数） |
| Id | long | 视接口 | Get / Update / Delete 必填，主键 ID |

### 各接口特有参数

- **SaveCustomText**：`Title`（string，否）、`Content`（string，否）。返回 `Data` 为 long 型主键 ID，参见 [SaveCustomText - 保存自定义文本](../../raw/_short/api-aimiaobi-2023-08-01-savecustomtext-3e5e75cf554b196d.md)。
- **UpdateCustomText**：`Id` 必填，`Title`、`Content` 可选（仅传需要修改的字段）。返回 `Data` 为 long。
- **GetCustomText**：仅需 `AgentKey` + `Id`。返回 `Data` 为对象，字段包括 `Id`、`Title`、`Content`、`CreateTime`、`CreateUser`、`UpdateTime`、`UpdateUser`，详见 [GetCustomText - 获取自定义文本](../../raw/_short/api-aimiaobi-2023-08-01-getcustomtext-8157bfb9335a59f8.md)。
- **ListCustomText**：仅需 `AgentKey`（可选 `CommodityCode`）。返回 `Data` 为文本对象数组，元素结构与 GetCustomText 的 `Data` 一致。
- **DeleteCustomText**：`AgentKey` + `Id`。返回 `Data` 为 boolean，表示是否删除成功。
- **DocumentExtraction**：`Urls`（array，必填），元素 `Url`（string，必填），**单个 URL 长度不超过 2048**。返回 `Data` 为文档对象数组，字段含 `Title`、`Content`、`Summary`、`Author`、`Source`、`Tag`、`PubTime`、`Url`、`DocId`（自定义唯一 ID）、`DocUuid`（内部唯一标识），详见 [DocumentExtraction - 文档提取](../../raw/_short/api-aimiaobi-2023-08-01-documentextraction-aa864d298372391a.md)。

### 公共返回结构（PlainResult）

| 名称 | 类型 | 说明 |
| --- | --- | --- |
| RequestId | string | 请求唯一标识，排查问题时提供 |
| Success | boolean | 业务是否成功 |
| Code | string | 状态码 |
| Message | string | 错误说明 |
| HttpStatusCode | integer | HTTP 状态码 |
| Data | object / array / long / boolean | 业务数据，类型随接口不同 |

## 使用方式

1. 获取 `AgentKey`（业务空间标识），并为调用方 RAM 用户/角色授予对应的 `aimiaobi:*` Action。
2. 在 OpenAPI Explorer 中调试接口，可自动生成 SDK 示例代码，无需手工计算签名：
   - `https://api.aliyun.com/api/AiMiaoBi/2023-08-01/<接口名>`
3. 典型素材入库流程：
   - 有现成文本 → `SaveCustomText` 写入，记录返回的 `Data`（主键 ID）。
   - 只有文章链接 → 先调用 `DocumentExtraction` 提取 `Title` / `Content`，再调用 `SaveCustomText` 落库。
   - 后续维护 → `ListCustomText` 遍历、`GetCustomText` 查看详情、`UpdateCustomText` 修改、`DeleteCustomText` 清理。

正常返回示例（SaveCustomText）：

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

## 限制和注意事项

- `DocumentExtraction` 的单个 URL 长度上限为 2048 字符；`Urls` 为必填数组，即使只提取一个链接也需以数组形式传入。
- `ListCustomText` 的请求参数中**未定义分页或过滤参数**，返回全量数组。素材量较大时需自行在业务侧做缓存与筛选，不要依赖服务端分页。
- `SaveCustomText` 的 `Title` 与 `Content` 在文档中均标记为「否」（非必填），但实际业务中建议至少提供 `Content`，否则素材无实际内容。
- 所有接口不支持资源级授权，RAM 策略中 `Resource` 只能写 `*`；如需按业务空间隔离，请通过不同的 `AgentKey` 与凭证管理实现。
- 判断调用结果应以 `Success` 为准，并结合 `Code` / `Message`；`HttpStatusCode` 为 200 不代表业务成功。

> **注意**：`GetCustomText` 与 `UpdateCustomText` 的返回示例中 `Code` 为 `NoData`，而 `Success` 为 `true`、`Message` 为 `success`；其余接口示例为 `Code: successful`。这些示例值多为占位文本（如 `Content: "内容"`、`CreateTime: "创建时间"`），不能作为真实状态码枚举或时间格式的依据。请以 `Success` 字段判断成功与否，状态码语义参考[错误中心](https://api.aliyun.com/document/AiMiaoBi/2023-08-01/errorCode)。

> **注意**：`UpdateCustomText` 返回的 `Data`（long）在文档中仅描述为「业务数据」，未明确其是否等于被更新记录的主键 ID（示例中请求 `Id=96`、返回 `Data=48`）。若业务依赖该值，请在联调中确认，建议直接使用请求中传入的 `Id`。

完整错误码列表统一参见 AiMiaoBi `2023-08-01` 的错误中心。

## 来源文档

- [妙笔-素材库-自定义文本](../../raw/_short/api-aimiaobi-2023-08-01-dir-wonderful-pen-materi-e051ab36110d3617.md) · [官网](https://help.aliyun.com/zh/model-studio/api-aimiaobi-2023-08-01-dir-wonderful-pen-material-library-custom-text)
- [GetCustomText - 获取自定义文本](../../raw/_short/api-aimiaobi-2023-08-01-getcustomtext-8157bfb9335a59f8.md) · [官网](https://help.aliyun.com/zh/model-studio/api-aimiaobi-2023-08-01-getcustomtext)
- [UpdateCustomText - 更新自定义文本](../../raw/_short/api-aimiaobi-2023-08-01-updatecustomtext-8c266521c9515813.md) · [官网](https://help.aliyun.com/zh/model-studio/api-aimiaobi-2023-08-01-updatecustomtext)
- [ListCustomText - 获取自定义文本列表](../../raw/_short/api-aimiaobi-2023-08-01-listcustomtext-b5954f5a136d9fb9.md) · [官网](https://help.aliyun.com/zh/model-studio/api-aimiaobi-2023-08-01-listcustomtext)
- [SaveCustomText - 保存自定义文本](../../raw/_short/api-aimiaobi-2023-08-01-savecustomtext-3e5e75cf554b196d.md) · [官网](https://help.aliyun.com/zh/model-studio/api-aimiaobi-2023-08-01-savecustomtext)
- [DeleteCustomText - 删除自定义文本](../../raw/_short/api-aimiaobi-2023-08-01-deletecustomtext-49ecdbe276c7d043.md) · [官网](https://help.aliyun.com/zh/model-studio/api-aimiaobi-2023-08-01-deletecustomtext)
- [DocumentExtraction - 文档提取](../../raw/_short/api-aimiaobi-2023-08-01-documentextraction-aa864d298372391a.md) · [官网](https://help.aliyun.com/zh/model-studio/api-aimiaobi-2023-08-01-documentextraction)


