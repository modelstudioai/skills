# agent development api aimiaobi 2023 08 01 dir wonderful pen mat 3213e0acd8096e68

本页面汇总 AiMiaoBi（妙笔）`2023-08-01` 版本中「素材库 - 自定义文本」目录下的全部 API，用于在业务空间内管理自定义文本素材（增删改查）以及从外部链接提取文档内容。所有接口共享 `AgentKey` 作为业务空间标识，返回结构统一为 `PlainResult`（含 `Code`、`Message`、`HttpStatusCode`、`RequestId`、`Success`、`Data`）。完整接口清单见 [妙笔-素材库-自定义文本](../../raw/_short/api-aimiaobi-2023-08-01-dir-wonderful-pen-materi-e051ab36110d3617.md)。

## 支持的接口一览

| 接口 | 功能 | RAM Action | 访问级别 |
| --- | --- | --- | --- |
| SaveCustomText | 新建自定义文本 | `aimiaobi:SaveCustomText` | create |
| GetCustomText | 按主键 ID 获取单条文本 | `aimiaobi:GetCustomText` | get |
| ListCustomText | 获取当前业务空间的文本列表 | `aimiaobi:ListCustomText` | list |
| UpdateCustomText | 更新标题 / 内容 | `aimiaobi:UpdateCustomText` | update |
| DeleteCustomText | 按主键 ID 删除文本 | `aimiaobi:DeleteCustomText` | delete |
| DocumentExtraction | 从 URL 批量提取文档内容 | `aimiaobi:DocumentExtraction` | get |

所有接口的资源类型均为「全部资源」（`*`），不支持资源级授权，也没有条件关键字和关联操作依赖。

## 关键参数

### 公共请求参数

| 名称 | 类型 | 必填 | 说明 |
| --- | --- | --- | --- |
| AgentKey | string | 是 | 业务空间唯一标识，形如 `xxxxx_p_efm`，获取方式参见阿里云 AccessKey / AppId / AgentKey 文档 |
| CommodityCode | string | 否 | 商品 code，仅 CRUD 类接口支持；`DocumentExtraction` 无此参数 |

### 各接口特有参数与返回值

| 接口 | 特有请求参数 | `Data` 返回类型 |
| --- | --- | --- |
| SaveCustomText | `Title`(string, 否)、`Content`(string, 否) | long（新建记录的主键 ID） |
| GetCustomText | `Id`(long, **是**) | object（文本对象） |
| ListCustomText | 无 | array&lt;object&gt;（文本对象数组） |
| UpdateCustomText | `Id`(long, **是**)、`Title`(string, 否)、`Content`(string, 否) | long |
| DeleteCustomText | `Id`(long, **是**) | boolean（是否删除成功） |
| DocumentExtraction | `Urls`(array, **是**)，元素 `Url`(string, **是**) | array&lt;object&gt;（文档对象数组） |

**自定义文本对象字段**：`Id`、`Title`、`Content`、`CreateTime`、`CreateUser`、`UpdateTime`、`UpdateUser`。

**DocumentExtraction 文档对象字段**：`DocId`（调用方自定义的唯一 ID）、`DocUuid`（内部唯一标识）、`Title`、`Content`、`Summary`、`Author`、`Source`、`Tag`、`PubTime`、`Url`。

> **注意**：`SaveCustomText` 的 `Title` 与 `Content` 在文档中均标记为「非必填」，但两者都不传将创建一条空素材，实际业务中建议至少传入 `Content`。详见 [SaveCustomText - 保存自定义文本](../../raw/_short/api-aimiaobi-2023-08-01-savecustomtext-3e5e75cf554b196d.md)。

## 使用方式

### 典型流程

1. 调用 `SaveCustomText` 写入素材，从 `Data` 中拿到主键 ID。
2. 需要引用素材时，用 `ListCustomText` 拉取列表或用 `GetCustomText` 按 ID 精确读取。
3. 修改内容用 `UpdateCustomText`（只传需要变更的字段即可），废弃素材用 `DeleteCustomText`。
4. 若素材来源是网页或在线文档，先用 `DocumentExtraction` 抽取正文，再把结果写入 `SaveCustomText`。

### 调试与 SDK

每个接口都可在 OpenAPI Explorer 中直接运行，免去手工签名，运行成功后可自动生成 SDK 代码示例：

- `https://api.aliyun.com/api/AiMiaoBi/2023-08-01/<接口名>`

例如 [GetCustomText - 获取自定义文本](../../raw/_short/api-aimiaobi-2023-08-01-getcustomtext-8157bfb9335a59f8.md) 对应 `.../AiMiaoBi/2023-08-01/GetCustomText`。

### 返回示例

`SaveCustomText` 成功返回（`Data` 为新记录 ID）：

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

`DocumentExtraction` 成功返回（节选）：

```json
{
  "Code": "successful",
  "Data": [
    {
      "DocUuid": "8df2d69d63a247b6b52ff455b2d426b6",
      "Title": "文章标题",
      "Content": "文章内容",
      "Summary": "文章摘要",
      "PubTime": "2024-05-14 08:54:33",
      "Url": "https://www.example.com/aaa.docx"
    }
  ],
  "HttpStatusCode": 200,
  "Success": true
}
```

完整字段定义见 [DocumentExtraction - 文档提取](../../raw/_short/api-aimiaobi-2023-08-01-documentextraction-aa864d298372391a.md)。

## 限制和注意事项

- **URL 长度**：`DocumentExtraction` 中单个 `Url` 长度不得超过 **2048** 字符；`Urls` 为必填数组，需至少包含一个合法链接。
- **主键类型**：`Id` 为 `long`，不要按字符串处理；`GetCustomText` / `UpdateCustomText` / `DeleteCustomText` 均强制要求传入。
- **权限粒度**：所有接口只支持「全部资源」级授权，无法按单条素材做 RAM 隔离，多租户场景需在应用层自行校验归属。
- **业务空间隔离**：素材归属于 `AgentKey` 对应的业务空间，跨空间不可见；切换 `AgentKey` 等同于切换数据集。
- **错误处理**：以 `Success` 字段判断成败，`Code` / `Message` 用于定位原因，`RequestId` 用于工单排查。完整错误码见 `https://api.aliyun.com/document/AiMiaoBi/2023-08-01/errorCode`。

> **注意**：不同接口的成功状态码示例不一致——`GetCustomText` 与 `UpdateCustomText` 的示例中 `Code` 为 `NoData`、`Message` 为 `success`，而 `ListCustomText`、`SaveCustomText`、`DeleteCustomText`、`DocumentExtraction` 为 `successful`。这属于文档示例值差异，集成时请以 `Success == true` 和 `HttpStatusCode == 200` 作为判定依据，不要硬编码匹配 `Code` 字符串。

> **注意**：`ListCustomText` 未提供分页、排序或过滤参数（仅有 `AgentKey` 和可选 `CommodityCode`），返回的是全量列表。素材量较大时需评估响应体积与耗时，必要时在客户端做缓存与筛选。

## 来源文档

- [妙笔-素材库-自定义文本](../../raw/_short/api-aimiaobi-2023-08-01-dir-wonderful-pen-materi-e051ab36110d3617.md) · [官网](https://help.aliyun.com/zh/model-studio/api-aimiaobi-2023-08-01-dir-wonderful-pen-material-library-custom-text)
- [GetCustomText - 获取自定义文本](../../raw/_short/api-aimiaobi-2023-08-01-getcustomtext-8157bfb9335a59f8.md) · [官网](https://help.aliyun.com/zh/model-studio/api-aimiaobi-2023-08-01-getcustomtext)
- [UpdateCustomText - 更新自定义文本](../../raw/_short/api-aimiaobi-2023-08-01-updatecustomtext-8c266521c9515813.md) · [官网](https://help.aliyun.com/zh/model-studio/api-aimiaobi-2023-08-01-updatecustomtext)
- [ListCustomText - 获取自定义文本列表](../../raw/_short/api-aimiaobi-2023-08-01-listcustomtext-b5954f5a136d9fb9.md) · [官网](https://help.aliyun.com/zh/model-studio/api-aimiaobi-2023-08-01-listcustomtext)
- [DeleteCustomText - 删除自定义文本](../../raw/_short/api-aimiaobi-2023-08-01-deletecustomtext-49ecdbe276c7d043.md) · [官网](https://help.aliyun.com/zh/model-studio/api-aimiaobi-2023-08-01-deletecustomtext)
- [SaveCustomText - 保存自定义文本](../../raw/_short/api-aimiaobi-2023-08-01-savecustomtext-3e5e75cf554b196d.md) · [官网](https://help.aliyun.com/zh/model-studio/api-aimiaobi-2023-08-01-savecustomtext)
- [DocumentExtraction - 文档提取](../../raw/_short/api-aimiaobi-2023-08-01-documentextraction-aa864d298372391a.md) · [官网](https://help.aliyun.com/zh/model-studio/api-aimiaobi-2023-08-01-documentextraction)


