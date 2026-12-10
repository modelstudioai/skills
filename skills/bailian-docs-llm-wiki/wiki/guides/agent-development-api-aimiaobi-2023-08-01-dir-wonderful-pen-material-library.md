# agent development api aimiaobi 2023 08 01 dir wonderful pen material library

妙笔素材库 API（AiMiaoBi `2023-08-01`）提供对业务空间内素材文档的增删改查能力，是妙笔写作类 Agent 引用外部知识/参考资料的数据底座。本页汇总 [妙笔-素材库](../../raw/_short/api-aimiaobi-2023-08-01-dir-wonderful-pen-materi-003bbdd8075e111b.md) 目录下 5 个接口的参数、返回结构与调用注意事项，便于开发者快速集成。

## 接口总览

| 接口 | 作用 | RAM Action | 访问级别 |
| --- | --- | --- | --- |
| SaveMaterialDocument | 新增素材 | `aimiaobi:SaveMaterialDocument` | create |
| UpdateMaterialDocument | 更新素材 | `aimiaobi:UpdateMaterialDocument` | update |
| DeleteMaterialById | 按 ID 删除素材 | `aimiaobi:DeleteMaterialById` | delete |
| GetMaterialById | 按 ID 获取素材详情 | `aimiaobi:GetMaterialById` | get |
| ListMaterialDocuments | 分页检索素材列表 | `aimiaobi:ListMaterialDocuments` | list |

所有接口均**不支持资源级授权**（资源类型为「全部资源」），无关联操作与条件关键字。RAM 策略中直接授予上述 Action 即可。

## 公共约定

- **AgentKey**（string，必填）：业务空间唯一标识，所有接口都需要传入，用于隔离不同业务空间的素材数据。
- **Id**（long）：素材主键。`SaveMaterialDocument` 成功后由 `Data` 字段返回，后续更新/查询/删除均以此为准。
- **时间格式**：统一为 `yyyy-MM-dd HH:mm:ss`（如 `2023-04-11 06:14:07`）。
- **统一响应结构**：`Code`（状态码）、`Message`（错误说明）、`HttpStatusCode`、`RequestId`、`Success`（布尔）、`Data`（业务数据）。判断成功请以 `Success` 为准，不要仅依赖 HTTP 200。

### DocType 取值

写入侧（Save / Update / List 过滤）支持：`html`（网页）、`plainText`（纯文本）、`image`（图片）、`pdf`、`word`、`excel`、`csv`、`jsonLine`。

> **注意**：读取侧文档（[GetMaterialById - 获取素材](../../raw/_short/api-aimiaobi-2023-08-01-getmaterialbyid-22e7878700a6f08e.md) 与 ListMaterialDocuments 的返回参数说明）把 `DocType` 描述为 `pdf、word、url、image`，与写入侧枚举不一致且缺少 `html/plainText/excel/csv/jsonLine`。以写入侧枚举为准，读取返回值可能出现历史遗留的 `url` 类型，解析时需做兼容。

### SrcFrom 取值

写入侧使用驼峰枚举：`UserUpload`（用户上传）、`IntellijSearch`（智搜）、`HotViewPoint`（热点视角）。

> **注意**：Get / List 返回示例中的 `SrcFrom` 为下划线小写形式（`user_upload`、`search`、`viewpoint`），与请求参数枚举写法不同。建议客户端做双向映射，不要直接用字符串相等比较。

### ShareAttr 共享属性

- 请求侧语义：`0` = 个人私有，`1` = 业务空间范围内共享。
- 返回侧语义：**按位存储**，第 1 位表示业务空间内共享、第 2 位表示租户内共享、第 3 位表示系统范围内共享。

> **注意**：请求与返回对 `ShareAttr` 的解释口径不同（枚举值 vs 位掩码）。写入时只传 0/1，读取时按位解析，避免把返回值原样回写到 Update 接口。

## 保存与更新素材

[SaveMaterialDocument - 保存素材](../../raw/_short/api-aimiaobi-2023-08-01-savematerialdocument-c9fe1c0e21a3e01f.md) 与 [UpdateMaterialDocument - 更新素材](../../raw/_short/api-aimiaobi-2023-08-01-updatematerialdocument-a325206d60bcfb13.md) 参数基本一致，区别在于 Update 必须携带 `Id`，且不支持 `BothSavePrivateAndShare`。

| 参数 | 类型 | 必填 | 说明 |
| --- | --- | --- | --- |
| AgentKey | string | 是 | 业务空间标识 |
| Id | long | Update 必填 | 素材主键 |
| DocType | string | 是 | 见上文枚举 |
| Title / Author / Summary | string | 否 | 标题、作者、摘要 |
| PubTime | string | 否 | 发布时间 |
| DocKeywords | array\<string\> | 否 | 标签，用于分类检索 |
| Url | string | 否 | 素材内部 URL |
| ExternalUrl | string | 否 | 外部来源 URL，仅作记录保存 |
| SrcFrom | string | 否 | 文档来源 |
| TextContent | string | 否 | 解析后的纯文本；图片类型为空 |
| HtmlContent | string | 否 | 带格式的网页内容 |
| ShareAttr | integer | 否 | 0 私有 / 1 空间共享 |
| BothSavePrivateAndShare | boolean | 否 | 仅 Save 支持，同时写入私有库与共享库 |

返回 `Data` 为 long 型素材 ID（Save 返回新建 ID，Update 返回被更新的 ID）。

实践建议：
- 图片类素材只需提供 `Url`/`ExternalUrl`，`TextContent` 留空；文本类素材建议同时填充 `TextContent`（供全文检索）与 `HtmlContent`（保留排版）。
- 需要同一份素材既进私有库又进共享库时，用 Save 的 `BothSavePrivateAndShare=true`，避免两次调用产生重复记录。

## 查询素材

### 单条查询：GetMaterialById

请求仅需 `AgentKey` + `Id`。返回 `Data` 为素材对象，除写入字段外还包含：

- `CreateTime` / `UpdateTime` / `CreateUser` / `UpdateUser`：审计信息。
- `PublicUrl`：**临时**对外公开 URL，不要长期缓存或落库。
- `Url`：内部存储 URL，长期有效。
- `ThumbnailInBase64`：图片类素材的 Base64 缩略图。

### 列表查询：ListMaterialDocuments

[ListMaterialDocuments - 获取素材列表](../../raw/_short/api-aimiaobi-2023-08-01-listmaterialdocuments-d2cab230af7fc017.md) 支持多维过滤与分页：

| 参数 | 说明 |
| --- | --- |
| Query | 对 title、content 的综合模糊查询 |
| Title / Content | 分别按标题、正文全文检索 |
| Id | 精确匹配素材主键 |
| DocType / DocTypeList | 单类型或多类型过滤 |
| Keywords | 关键词数组过滤 |
| ShareAttr | 共享属性过滤 |
| CreateTimeStart / CreateTimeEnd | 创建时间区间 |
| UpdateTimeStart / UpdateTimeEnd | 更新时间区间 |
| GeneratePublicUrl | 是否为结果生成临时公开 URL |
| Current / Size | 页码 / 每页条数（Size 默认 10） |

返回为分页结构：`Current`、`Size`、`Total` 加 `Data` 数组。列表项相比 Get 额外返回 `CreateUserName`、`UpdateUserName`、`FileKey`（如 `oss://.../1.docx`）以及 `FileAttr` 媒体属性对象（`FileName`、`MimeType`、`FileLength`、`Width`、`Height`、`Duration`）。

> **注意**：`Query` 参数原文描述为「对 title、content、content 的综合查询」，存在重复表述，实际应理解为标题与正文的联合检索；如需分字段精确控制，请改用 `Title` / `Content`。

## 删除素材

[DeleteMaterialById - 删除素材](../../raw/_short/api-aimiaobi-2023-08-01-deletematerialbyid-ce963e1d0cf3a2f3.md) 请求参数为 `AgentKey` + `Id`，返回 `Data` 为 **boolean**（是否删除成功），与其他接口返回 long/object 不同，反序列化时需按接口区分类型。删除不可恢复，批量清理前建议先用 List 确认命中范围。

## 调用方式与调试

- 各接口均可在 OpenAPI Explorer 在线调试（`https://api.aliyun.com/api/AiMiaoBi/2023-08-01/<接口名>`），免手工签名，并可自动生成多语言 SDK 示例代码。
- 生产集成推荐使用阿里云 SDK，凭证与 `AgentKey` 的获取参见官方「获取 AccessKey、AppId 与 AgentKey」说明。
- 错误码统一查阅 AiMiaoBi `2023-08-01` 错误中心。

> **注意**：原始文档中所有「正常返回示例」均为 `Code: "DataNotExists"`、`Success: false`、`Message: "数据不存在"` 的失败样例，并非成功响应模板。开发时请以 `Success=true` 且 `HttpStatusCode=200` 作为成功判据，示例中的字段值仅供结构参考。

## 其他限制与注意事项

- 素材数据按 `AgentKey` 隔离，跨业务空间不可见；切换空间需同步更换 `AgentKey`。
- `ExternalUrl` 仅作来源记录，系统不会据此抓取内容，正文需通过 `TextContent`/`HtmlContent`/`Url` 提供。
- `PublicUrl` 为临时链接，`Url` 为内部长期存储链接（支持 `http://`、`file://`、`ftp://` 等协议，到期删除），对外分发场景请每次按需生成而非持久化。
- 时间字段在部分返回示例中带有换行符（如 `"2023-03-18 02:00:00\n"`），解析前应做 trim 处理。

## 来源文档

- [妙笔-素材库](../../raw/_short/api-aimiaobi-2023-08-01-dir-wonderful-pen-materi-003bbdd8075e111b.md) · [官网](https://help.aliyun.com/zh/model-studio/api-aimiaobi-2023-08-01-dir-wonderful-pen-material-library)
- [SaveMaterialDocument - 保存素材](../../raw/_short/api-aimiaobi-2023-08-01-savematerialdocument-c9fe1c0e21a3e01f.md) · [官网](https://help.aliyun.com/zh/model-studio/api-aimiaobi-2023-08-01-savematerialdocument)
- [DeleteMaterialById - 删除素材](../../raw/_short/api-aimiaobi-2023-08-01-deletematerialbyid-ce963e1d0cf3a2f3.md) · [官网](https://help.aliyun.com/zh/model-studio/api-aimiaobi-2023-08-01-deletematerialbyid)
- [UpdateMaterialDocument - 更新素材](../../raw/_short/api-aimiaobi-2023-08-01-updatematerialdocument-a325206d60bcfb13.md) · [官网](https://help.aliyun.com/zh/model-studio/api-aimiaobi-2023-08-01-updatematerialdocument)
- [GetMaterialById - 获取素材](../../raw/_short/api-aimiaobi-2023-08-01-getmaterialbyid-22e7878700a6f08e.md) · [官网](https://help.aliyun.com/zh/model-studio/api-aimiaobi-2023-08-01-getmaterialbyid)
- [ListMaterialDocuments - 获取素材列表](../../raw/_short/api-aimiaobi-2023-08-01-listmaterialdocuments-d2cab230af7fc017.md) · [官网](https://help.aliyun.com/zh/model-studio/api-aimiaobi-2023-08-01-listmaterialdocuments)


