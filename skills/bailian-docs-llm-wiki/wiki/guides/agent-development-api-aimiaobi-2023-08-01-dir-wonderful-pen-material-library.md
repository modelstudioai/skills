# agent development api aimiaobi 2023 08 01 dir wonderful pen material library

妙笔素材库 API（AiMiaoBi `2023-08-01`）提供对业务空间内素材文档的增删改查能力，是妙笔写作类 Agent 的内容供给层。本组接口共 5 个：保存、更新、删除、按 ID 获取、分页列表查询，支持网页、纯文本、图片、PDF、Word、Excel、CSV、jsonLine 等多种文档类型。所有接口均以 `AgentKey` 标识业务空间，返回统一的 `Code / Data / HttpStatusCode / Message / RequestId / Success` 结构。

## 接口总览

| 接口 | 用途 | RAM Action | 访问级别 |
| --- | --- | --- | --- |
| SaveMaterialDocument | 新增素材 | `aimiaobi:SaveMaterialDocument` | create |
| UpdateMaterialDocument | 更新已有素材 | `aimiaobi:UpdateMaterialDocument` | update |
| DeleteMaterialById | 按主键删除 | `aimiaobi:DeleteMaterialById` | delete |
| GetMaterialById | 按主键获取详情 | `aimiaobi:GetMaterialById` | get |
| ListMaterialDocuments | 条件检索 + 分页列表 | `aimiaobi:ListMaterialDocuments` | list |

接口清单见 [妙笔-素材库](../../raw/_short/api-aimiaobi-2023-08-01-dir-wonderful-pen-materi-003bbdd8075e111b.md)。五个接口均不支持资源级授权（资源类型为「全部资源」），无条件关键字与关联操作，RAM 策略中直接授予对应 Action 即可。

## 关键参数

### 公共参数

- **AgentKey**（string，必填）：业务空间唯一标识，所有接口都需要传入。
- **Id**（long）：素材主键。在 `UpdateMaterialDocument`、`DeleteMaterialById`、`GetMaterialById` 中必填；在 `ListMaterialDocuments` 中为可选过滤条件。

### 文档内容字段（Save / Update 共用）

| 参数 | 类型 | 必填 | 说明 |
| --- | --- | --- | --- |
| DocType | string | 是 | `html` / `plainText` / `image` / `pdf` / `word` / `excel` / `csv` / `jsonLine` |
| Title | string | 否 | 文档标题 |
| Author | string | 否 | 作者 |
| PubTime | string | 否 | 发布时间，格式 `yyyy-MM-dd HH:mm:ss` |
| DocKeywords | array\<string\> | 否 | 标签，用于分类检索 |
| Url | string | 否 | 素材内部存储 URL |
| ExternalUrl | string | 否 | 外部上传来源 URL，仅作记录 |
| SrcFrom | string | 否 | `UserUpload` / `IntellijSearch` / `HotViewPoint` |
| TextContent | string | 否 | 解析后的纯文本；图片类型为空 |
| HtmlContent | string | 否 | 带格式的网页内容 |
| ShareAttr | integer | 否 | `0` 个人私有，`1` 业务空间内共享 |
| Summary | string | 否 | 摘要 |

`SaveMaterialDocument` 额外支持 **BothSavePrivateAndShare**（boolean），可一次性把同一份素材同时写入私有库和共享库；`UpdateMaterialDocument` 无此参数。详见 [SaveMaterialDocument - 保存素材](../../raw/_short/api-aimiaobi-2023-08-01-savematerialdocument-c9fe1c0e21a3e01f.md) 与 [UpdateMaterialDocument - 更新素材](../../raw/_short/api-aimiaobi-2023-08-01-updatematerialdocument-a325206d60bcfb13.md)。

### 列表检索参数（ListMaterialDocuments）

- **全文检索**：`Query`（title/content 综合）、`Title`（标题全文）、`Content`（正文全文）。
- **类型过滤**：`DocType` 单值，或 `DocTypeList` 数组批量指定。
- **标签过滤**：`Keywords` 数组。
- **时间范围**：`CreateTimeStart` / `CreateTimeEnd` / `UpdateTimeStart` / `UpdateTimeEnd`，均为 `yyyy-MM-dd HH:mm:ss`。
- **共享属性**：`ShareAttr`。
- **GeneratePublicUrl**（boolean）：为结果生成临时对外公开 URL。
- **分页**：`Current`（页码）、`Size`（每页条数，默认 10）；响应回传 `Current` / `Size` / `Total`。

完整字段定义见 [ListMaterialDocuments - 获取素材列表](../../raw/_short/api-aimiaobi-2023-08-01-listmaterialdocuments-d2cab230af7fc017.md)。

## 返回值差异

各接口的 `Data` 字段类型不同，客户端反序列化时需区分处理：

| 接口 | Data 类型 | 含义 |
| --- | --- | --- |
| SaveMaterialDocument | long | 新建素材的主键 ID |
| UpdateMaterialDocument | long | 被更新素材的主键 ID |
| DeleteMaterialById | boolean | 是否删除成功 |
| GetMaterialById | object | 素材详情对象 |
| ListMaterialDocuments | array\<object\> | 素材对象列表（外层含分页字段） |

素材详情对象除写入时的字段外，还包含只读字段：`CreateTime` / `CreateUser` / `UpdateTime` / `UpdateUser`、`PublicUrl`（临时公开 URL）、`ThumbnailInBase64`（图片缩略图 Base64）。列表接口在此基础上额外返回 `CreateUserName` / `UpdateUserName`、`FileKey`（如 `oss://.../1.docx`）以及 `FileAttr` 媒体属性对象（`FileName`、`MimeType`、`FileLength`、`Width`、`Height`、`Duration`）。字段明细参见 [GetMaterialById - 获取素材](../../raw/_short/api-aimiaobi-2023-08-01-getmaterialbyid-22e7878700a6f08e.md)。

## 使用方式

1. **准备凭证**：获取 AccessKey、AppId 与 AgentKey，`AgentKey` 决定素材归属的业务空间。
2. **调试**：可在 OpenAPI Explorer 直接运行接口（免手工签名），并自动生成 SDK 示例代码，例如 `https://api.aliyun.com/api/AiMiaoBi/2023-08-01/SaveMaterialDocument`，其余接口替换末段 Action 名即可。
3. **典型流程**：
   - 入库：`SaveMaterialDocument` → 拿到 `Data` 中的素材 ID。
   - 修订：`UpdateMaterialDocument`（必须同时传 `Id` 与 `DocType`）。
   - 检索：`ListMaterialDocuments` 按关键词/类型/时间范围分页拉取，需要外链时置 `GeneratePublicUrl=true`。
   - 详情：`GetMaterialById` 获取正文、缩略图等完整信息。
   - 清理：`DeleteMaterialById`，以 `Data` 布尔值判断结果。
4. **错误处理**：不要只看 `HttpStatusCode`，需同时校验 `Success` 与业务 `Code`（如 `DataNotExists` 表示数据不存在）。完整错误码见错误中心 `https://api.aliyun.com/document/AiMiaoBi/2023-08-01/errorCode`。

## 限制与注意事项

> **注意**：`DocType` 取值在写入侧与读取侧不一致。Save/Update/List 的请求参数定义为 `html / plainText / image / pdf / word / excel / csv / jsonLine`，而 Get/List 的返回字段描述写作「pdf、word、url、image」。集成时应以请求侧枚举为准，并对返回值做宽松解析。

> **注意**：`SrcFrom` 同样存在大小写与命名差异——请求侧为 `UserUpload / IntellijSearch / HotViewPoint`，返回侧为 `user_upload / search / viewpoint`。做写入-回读比对时需做映射转换。

> **注意**：`ShareAttr` 语义在两侧描述不同。请求参数仅说明 `0` 私有、`1` 业务空间共享；返回参数则描述为「按位存储，第一位业务空间共享、第二位租户内共享、第三位系统范围共享」。目前仅 `0/1` 有明确写入定义，更高位的取值请勿自行构造。

其他约束：

- **URL 时效性**：`PublicUrl` 为临时对外公开链接，不可长期缓存；`Url` 为内部存储地址，支持 `http://`、`file://`、`ftp://` 等协议，长期保存但到期会被删除。`ExternalUrl` 仅作来源记录，不保证可访问。
- **图片素材**：`TextContent` 对图片类型为空，预览请使用 `ThumbnailInBase64`。
- **分页默认值**：`Size` 默认 10，大批量同步需自行循环翻页并结合 `Total` 判断终止。
- **权限粒度**：五个接口均为「全部资源」级授权，无法按单条素材做 RAM 隔离；业务隔离依赖 `AgentKey` 与 `ShareAttr`。
- **删除幂等性**：`DeleteMaterialById` 通过 `Data`（boolean）反馈结果，对不存在的 ID 会返回 `DataNotExists`，重试逻辑需据此区分。

## 来源文档

- [妙笔-素材库](../../raw/_short/api-aimiaobi-2023-08-01-dir-wonderful-pen-materi-003bbdd8075e111b.md) · [官网](https://help.aliyun.com/zh/model-studio/api-aimiaobi-2023-08-01-dir-wonderful-pen-material-library)
- [SaveMaterialDocument - 保存素材](../../raw/_short/api-aimiaobi-2023-08-01-savematerialdocument-c9fe1c0e21a3e01f.md) · [官网](https://help.aliyun.com/zh/model-studio/api-aimiaobi-2023-08-01-savematerialdocument)
- [DeleteMaterialById - 删除素材](../../raw/_short/api-aimiaobi-2023-08-01-deletematerialbyid-ce963e1d0cf3a2f3.md) · [官网](https://help.aliyun.com/zh/model-studio/api-aimiaobi-2023-08-01-deletematerialbyid)
- [UpdateMaterialDocument - 更新素材](../../raw/_short/api-aimiaobi-2023-08-01-updatematerialdocument-a325206d60bcfb13.md) · [官网](https://help.aliyun.com/zh/model-studio/api-aimiaobi-2023-08-01-updatematerialdocument)
- [GetMaterialById - 获取素材](../../raw/_short/api-aimiaobi-2023-08-01-getmaterialbyid-22e7878700a6f08e.md) · [官网](https://help.aliyun.com/zh/model-studio/api-aimiaobi-2023-08-01-getmaterialbyid)
- [ListMaterialDocuments - 获取素材列表](../../raw/_short/api-aimiaobi-2023-08-01-listmaterialdocuments-d2cab230af7fc017.md) · [官网](https://help.aliyun.com/zh/model-studio/api-aimiaobi-2023-08-01-listmaterialdocuments)


