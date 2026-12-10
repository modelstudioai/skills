# agent development api aimiaobi 2023 08 01 dir wonderful pen mat 3213e0acd8096e68

本页汇总 AiMiaoBi（妙笔）`2023-08-01` 版本 OpenAPI 中「素材库 - 自定义文本」目录下的全部接口，包括自定义文本的增删改查以及从 URL 提取文档内容的能力。这些接口用于为妙笔写作类应用维护可复用的文本素材，所有接口均以 `AgentKey`（业务空间唯一标识）作为数据隔离维度。接口清单见 [妙笔-素材库-自定义文本](../../raw/_short/api-aimiaobi-2023-08-01-dir-wonderful-pen-materi-e051ab36110d3617.md)。

## 接口清单

| 接口 | 作用 | RAM Action | 访问级别 | 必填参数 |
| --- | --- | --- | --- | --- |
| SaveCustomText | 新建自定义文本 | `aimiaobi:SaveCustomText` | create | AgentKey |
| UpdateCustomText | 更新指定文本 | `aimiaobi:UpdateCustomText` | update | AgentKey、Id |
| GetCustomText | 按主键获取单条文本 | `aimiaobi:GetCustomText` | get | AgentKey、Id |
| ListCustomText | 获取文本列表 | `aimiaobi:ListCustomText` | list | AgentKey |
| DeleteCustomText | 删除指定文本 | `aimiaobi:DeleteCustomText` | delete | AgentKey、Id |
| DocumentExtraction | 从链接提取文档内容 | `aimiaobi:DocumentExtraction` | get | AgentKey、Urls |

六个接口均**不支持资源级授权**，资源类型为「全部资源」（`*`），无条件关键字、无关联操作。

> **注意**：各接口文档中「访问级别」的说明文字统一写为「写入（Write）、读取（Read）或列出（List）」，但表格实际取值为 `create`/`update`/`get`/`list`/`delete`。编写 RAM 策略时以 Action 名称为准，不要依赖说明文字中的枚举。

## 关键参数

### 公共参数

- `AgentKey`（string，必填）：业务空间唯一标识，示例 `xxxxx_p_efm`。获取方式参见阿里云文档「获取 AccessKey、AppId 与 AgentKey」。
- `CommodityCode`（string，选填）：商品 code，除 `DocumentExtraction` 外的五个接口均支持。
- `Id`（long，必填于 Get/Update/Delete）：自定义文本主键 ID，由 `SaveCustomText` 返回或由 `ListCustomText` 查询获得。

### 文本内容字段

`Title`（标题）与 `Content`（内容）在 Save/Update 中均为**选填**，即允许创建空标题或空正文的记录；读取时返回的对象还包含 `CreateTime`、`CreateUser`、`UpdateTime`、`UpdateUser` 审计字段。

### DocumentExtraction 参数

- `Urls`（array，必填）：待提取的链接列表，元素为 `Url`（string，必填）。
- 单个 `Url` 长度**不得超过 2048** 字符。
- 返回 `Data` 为文档对象数组，字段包括 `Title`、`Content`、`Summary`、`Author`、`Source`、`Tag`、`PubTime`、`Url`，以及两个标识：`DocId`（文档自定义唯一 ID）与 `DocUuid`（内部文档唯一标识，如 `8df2d69d63a247b6b52ff455b2d426b6`）。

详见 [DocumentExtraction - 文档提取](../../raw/_short/api-aimiaobi-2023-08-01-documentextraction-aa864d298372391a.md)。

## 返回结构

所有接口返回统一的 `PlainResult` 包装：

| 字段 | 类型 | 说明 |
| --- | --- | --- |
| RequestId | string | 请求唯一标识，排查问题时提供 |
| Success | boolean | true 成功 / false 失败 |
| Code | string | 业务状态码 |
| Message | string | 错误说明 |
| HttpStatusCode | integer | HTTP 状态码，正常为 200 |
| Data | 视接口而定 | 业务数据 |

`Data` 的类型按接口区分：

- `SaveCustomText`：long，新建记录的主键 ID（示例 `5`）。
- `UpdateCustomText`：long（示例 `48`）。
- `DeleteCustomText`：boolean，是否删除成功。
- `GetCustomText`：object，单条文本对象。
- `ListCustomText`：array&lt;object&gt;，文本对象列表。
- `DocumentExtraction`：array&lt;object&gt;，提取出的文档列表。

> **注意**：`Code` 的示例值在文档间不一致——[GetCustomText - 获取自定义文本](../../raw/_short/api-aimiaobi-2023-08-01-getcustomtext-8157bfb9335a59f8.md) 与 `UpdateCustomText` 给出 `NoData`，而 Save/Delete/List/DocumentExtraction 给出 `successful`，且所有示例中 `Success` 均为 `true`、`Message` 为 `success`/`successful`。这些是文档示例值而非稳定契约，**判断成败请以 `Success` 字段为准**，不要对 `Code` 做字符串等值判断。

> **注意**：`UpdateCustomText` 文档未说明返回的 `Data`（long）语义，其示例请求 `Id=96` 而返回 `Data=48`，二者不一致。不要假设该值等于被更新记录的 ID；如需确认更新结果，请随后调用 `GetCustomText` 校验。

## 使用方式

1. **在线调试**：在 OpenAPI Explorer 中直接运行接口，免去签名计算，并可自动生成 SDK 示例代码。入口形如 `https://api.aliyun.com/api/AiMiaoBi/2023-08-01/<接口名>`，例如 [SaveCustomText - 保存自定义文本](../../raw/_short/api-aimiaobi-2023-08-01-savecustomtext-3e5e75cf554b196d.md) 对应 `.../SaveCustomText`。
2. **RAM 授权**：为 RAM 用户/角色授予上表中的 `aimiaobi:*` Action；由于不支持资源级授权，`Resource` 只能写 `*`，无法按单条文本或单个业务空间做细粒度限制，需在应用层通过 `AgentKey` 自行隔离。
3. **典型素材入库流程**：
   - 调用 `DocumentExtraction` 传入若干文章 URL，拿到 `Title` / `Content`；
   - 调用 `SaveCustomText` 写入素材库，记录返回的 `Id`；
   - 用 `ListCustomText` 浏览、`GetCustomText` 读取详情；
   - 需要修订时用 `UpdateCustomText`（仅传需要变更的 `Title`/`Content`），废弃时用 `DeleteCustomText`。
4. **错误处理**：统一查阅错误中心 `https://api.aliyun.com/document/AiMiaoBi/2023-08-01/errorCode`；日志中保留 `RequestId` 便于工单定位。

## 限制与注意事项

- **URL 长度**：`DocumentExtraction` 单个 URL ≤ 2048 字符；文档未给出 `Urls` 数组的最大元素数量与调用频率限制，批量提取建议自行分批并做重试。
- **无分页参数**：[ListCustomText - 获取自定义文本列表](../../raw/_short/api-aimiaobi-2023-08-01-listcustomtext-b5954f5a136d9fb9.md) 仅接受 `AgentKey` 与 `CommodityCode`，不支持分页、排序或按标题过滤，返回该业务空间下的全量列表。素材量大时需客户端自行分页与筛选，并关注响应体大小。
- **提取结果不自动入库**：`DocumentExtraction` 只做内容提取，返回的 `DocId`/`DocUuid` 与自定义文本的主键 `Id` 不是同一套标识，入库仍需显式调用 `SaveCustomText`。
- **字段长度未声明**：文档未给出 `Title`、`Content` 的长度上限，长文本写入前建议做业务侧截断与失败重试。
- **时间字段为字符串**：`CreateTime`/`UpdateTime` 在文档中示例值即为「创建时间」占位文本，未声明格式；`DocumentExtraction` 的 `PubTime` 示例为 `2024-05-14 08:54:33`。解析时间前请以实际返回为准，避免硬编码格式。
- **删除不可逆**：`DeleteCustomText` 返回 `Data: true` 表示删除成功，文档未提供回收站或恢复接口，删除前请确认 `Id` 与 `AgentKey` 匹配。

## 来源文档

- [GetCustomText - 获取自定义文本](../../raw/_short/api-aimiaobi-2023-08-01-getcustomtext-8157bfb9335a59f8.md) · [官网](https://help.aliyun.com/zh/model-studio/api-aimiaobi-2023-08-01-getcustomtext)
- [妙笔-素材库-自定义文本](../../raw/_short/api-aimiaobi-2023-08-01-dir-wonderful-pen-materi-e051ab36110d3617.md) · [官网](https://help.aliyun.com/zh/model-studio/api-aimiaobi-2023-08-01-dir-wonderful-pen-material-library-custom-text)
- [UpdateCustomText - 更新自定义文本](../../raw/_short/api-aimiaobi-2023-08-01-updatecustomtext-8c266521c9515813.md) · [官网](https://help.aliyun.com/zh/model-studio/api-aimiaobi-2023-08-01-updatecustomtext)
- [SaveCustomText - 保存自定义文本](../../raw/_short/api-aimiaobi-2023-08-01-savecustomtext-3e5e75cf554b196d.md) · [官网](https://help.aliyun.com/zh/model-studio/api-aimiaobi-2023-08-01-savecustomtext)
- [DeleteCustomText - 删除自定义文本](../../raw/_short/api-aimiaobi-2023-08-01-deletecustomtext-49ecdbe276c7d043.md) · [官网](https://help.aliyun.com/zh/model-studio/api-aimiaobi-2023-08-01-deletecustomtext)
- [DocumentExtraction - 文档提取](../../raw/_short/api-aimiaobi-2023-08-01-documentextraction-aa864d298372391a.md) · [官网](https://help.aliyun.com/zh/model-studio/api-aimiaobi-2023-08-01-documentextraction)
- [ListCustomText - 获取自定义文本列表](../../raw/_short/api-aimiaobi-2023-08-01-listcustomtext-b5954f5a136d9fb9.md) · [官网](https://help.aliyun.com/zh/model-studio/api-aimiaobi-2023-08-01-listcustomtext)


