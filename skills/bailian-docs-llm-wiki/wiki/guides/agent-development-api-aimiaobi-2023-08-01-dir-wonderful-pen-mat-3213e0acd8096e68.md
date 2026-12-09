# agent development api aimiaobi 2023 08 01 dir wonderful pen mat 3213e0acd8096e68

本页面汇总百炼平台妙笔（AiMiaoBi）产品 `2023-08-01` 版本下**素材库 - 自定义文本**模块的全部 API。该模块提供自定义文本的增删改查能力，以及从 URL 链接提取文档内容的辅助接口，适用于为妙笔写作智能体准备和管理参考素材。所有接口均通过阿里云 OpenAPI 调用，需使用 `AgentKey` 标识业务空间。

## 接口总览

根据 [妙笔-素材库-自定义文本](../../raw/_short/api-aimiaobi-2023-08-01-dir-wonderful-pen-materi-e051ab36110d3617.md) 目录文档，本模块包含以下 6 个接口：

| 接口 | 功能 | RAM Action | 访问级别 |
| --- | --- | --- | --- |
| SaveCustomText | 保存（新建）自定义文本 | `aimiaobi:SaveCustomText` | create |
| GetCustomText | 按主键 ID 获取单条文本 | `aimiaobi:GetCustomText` | get |
| ListCustomText | 获取自定义文本列表 | `aimiaobi:ListCustomText` | list |
| UpdateCustomText | 更新指定文本的标题/内容 | `aimiaobi:UpdateCustomText` | update |
| DeleteCustomText | 删除指定文本 | `aimiaobi:DeleteCustomText` | delete |
| DocumentExtraction | 从 URL 链接批量提取文档内容 | `aimiaobi:DocumentExtraction` | get |

所有接口的资源类型均为「全部资源」（不支持资源级授权），无条件关键字和关联操作。RAM 授权时在权限策略的 `Action` 元素中填写上表对应的权限点即可。

## 关键参数

### 公共请求参数

- **AgentKey**（string，必填）：业务空间唯一标识，格式如 `xxxxx_p_efm`。获取方式参见官方文档 [Get AccessKey, AppId and AgentKey](https://help.aliyun.com/zh/model-studio/get-accesskey-appid-and-agentkey)。
- **CommodityCode**（string，选填）：商品 code，仅 CRUD 五个接口支持；`DocumentExtraction` 无此参数。

### 各接口专有参数

| 接口 | 参数 | 类型 | 必填 | 说明 |
| --- | --- | --- | --- | --- |
| GetCustomText / DeleteCustomText | Id | long | 是 | 文本主键 ID |
| UpdateCustomText | Id | long | 是 | 待更新文本的主键 ID |
| SaveCustomText / UpdateCustomText | Title | string | 否 | 标题 |
| SaveCustomText / UpdateCustomText | Content | string | 否 | 正文内容 |
| DocumentExtraction | Urls | array\<string\> | 是 | 待提取的链接列表，单个 URL 长度不超过 2048 |

### 返回结构

所有接口返回统一的 PlainResult 包装：`RequestId`、`Success`（boolean）、`Code`、`Message`、`HttpStatusCode`，业务数据在 `Data` 字段中，但各接口的 `Data` 类型不同：

- **SaveCustomText / UpdateCustomText**：`Data` 为 long（新建/更新后的记录 ID），详见 [SaveCustomText - 保存自定义文本](../../raw/_short/api-aimiaobi-2023-08-01-savecustomtext-3e5e75cf554b196d.md)。
- **DeleteCustomText**：`Data` 为 boolean，表示是否删除成功。
- **GetCustomText**：`Data` 为单个文本对象，含 `Id`、`Title`、`Content`、`CreateTime`、`CreateUser`、`UpdateTime`、`UpdateUser`。
- **ListCustomText**：`Data` 为上述文本对象的数组。
- **DocumentExtraction**：`Data` 为文档对象数组，字段更丰富：`Title`、`Content`、`Summary`（摘要）、`Author`、`Source`、`Tag`、`PubTime`、`Url`、`DocId`（自定义唯一 ID）、`DocUuid`（内部唯一标识）。

> **注意**：不同文档中成功状态码示例不一致——[GetCustomText - 获取自定义文本](../../raw/_short/api-aimiaobi-2023-08-01-getcustomtext-8157bfb9335a59f8.md) 与 UpdateCustomText 的示例 `Code` 为 `NoData`，而其余接口为 `successful`。建议以 `Success` 布尔字段和 `HttpStatusCode` 判断调用结果，不要硬编码匹配 `Code` 字符串。

## 使用方式

### 典型工作流

1. **准备素材**：调用 `DocumentExtraction` 传入文章 URL 列表，提取标题、正文、摘要等结构化内容；或直接使用自有文本。
2. **入库**：调用 `SaveCustomText` 写入 `Title` 和 `Content`，从返回的 `Data` 中取得新记录 ID。
3. **管理**：用 `ListCustomText` 浏览素材、`GetCustomText` 查看详情、`UpdateCustomText` 修订内容、`DeleteCustomText` 清理过期素材。

### 调试与 SDK

每个接口均可在 OpenAPI Explorer 中在线调试（免手工签名），并自动生成 SDK 代码示例，例如：

- SaveCustomText：`https://api.aliyun.com/api/AiMiaoBi/2023-08-01/SaveCustomText`
- DocumentExtraction：`https://api.aliyun.com/api/AiMiaoBi/2023-08-01/DocumentExtraction`

其余接口将路径末段替换为对应接口名即可。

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

其中 `Data: 5` 即新建文本的主键 ID，后续 Get/Update/Delete 操作均需携带该 ID。

## 限制和注意事项

- **URL 长度限制**：`DocumentExtraction` 的单个 URL 不能超过 2048 字符。原始文档未说明单次请求的 URL 数量上限，批量提取时建议控制批次大小。
- **必填字段差异**：`SaveCustomText` 的 `Title` 和 `Content` 在文档中均标注为「否」（非必填），但实际业务上建议至少提供 `Content`，否则素材无意义。
- **ListCustomText 无分页参数**：根据 [ListCustomText - 获取自定义文本列表](../../raw/_short/api-aimiaobi-2023-08-01-listcustomtext-b5954f5a136d9fb9.md)，请求参数仅有 `AgentKey` 和 `CommodityCode`，未提供分页或过滤参数，素材量大时需注意响应体积。
- **删除不可逆**：`DeleteCustomText` 按 ID 直接删除，调用前请确认 ID 正确。
- **权限最小化**：只读场景仅授予 `aimiaobi:GetCustomText`、`aimiaobi:ListCustomText`；写入场景按需追加 create/update/delete 权限点。
- **错误处理**：完整错误码见 [AiMiaoBi 错误中心](https://api.aliyun.com/document/AiMiaoBi/2023-08-01/errorCode)。

## 来源文档

- [妙笔-素材库-自定义文本](../../raw/_short/api-aimiaobi-2023-08-01-dir-wonderful-pen-materi-e051ab36110d3617.md) · [官网](https://help.aliyun.com/zh/model-studio/api-aimiaobi-2023-08-01-dir-wonderful-pen-material-library-custom-text)
- [GetCustomText - 获取自定义文本](../../raw/_short/api-aimiaobi-2023-08-01-getcustomtext-8157bfb9335a59f8.md) · [官网](https://help.aliyun.com/zh/model-studio/api-aimiaobi-2023-08-01-getcustomtext)
- [UpdateCustomText - 更新自定义文本](../../raw/_short/api-aimiaobi-2023-08-01-updatecustomtext-8c266521c9515813.md) · [官网](https://help.aliyun.com/zh/model-studio/api-aimiaobi-2023-08-01-updatecustomtext)
- [ListCustomText - 获取自定义文本列表](../../raw/_short/api-aimiaobi-2023-08-01-listcustomtext-b5954f5a136d9fb9.md) · [官网](https://help.aliyun.com/zh/model-studio/api-aimiaobi-2023-08-01-listcustomtext)
- [SaveCustomText - 保存自定义文本](../../raw/_short/api-aimiaobi-2023-08-01-savecustomtext-3e5e75cf554b196d.md) · [官网](https://help.aliyun.com/zh/model-studio/api-aimiaobi-2023-08-01-savecustomtext)
- [DeleteCustomText - 删除自定义文本](../../raw/_short/api-aimiaobi-2023-08-01-deletecustomtext-49ecdbe276c7d043.md) · [官网](https://help.aliyun.com/zh/model-studio/api-aimiaobi-2023-08-01-deletecustomtext)
- [DocumentExtraction - 文档提取](../../raw/_short/api-aimiaobi-2023-08-01-documentextraction-aa864d298372391a.md) · [官网](https://help.aliyun.com/zh/model-studio/api-aimiaobi-2023-08-01-documentextraction)


