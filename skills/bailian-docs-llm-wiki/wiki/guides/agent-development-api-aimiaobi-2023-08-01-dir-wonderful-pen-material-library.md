# agent development api aimiaobi 2023 08 01 dir wonderful pen material library

妙笔（AiMiaoBi）素材库 API 属于 `AiMiaoBi` 产品 `2023-08-01` 版本，提供素材的保存、更新、删除、详情查询与列表检索五个接口，用于为妙笔写作类智能体维护可引用的文档素材。所有接口均以 `AgentKey`（业务空间唯一标识）作为必填的租户隔离参数，返回统一的 `Code / Data / HttpStatusCode / Message / RequestId / Success` 结构。

## 接口总览

| 接口 | 作用 | RAM Action | 访问级别 | 关键必填参数 |
| --- | --- | --- | --- | --- |
| SaveMaterialDocument | 新增素材 | `aimiaobi:SaveMaterialDocument` | create | `AgentKey`、`DocType` |
| UpdateMaterialDocument | 更新素材 | `aimiaobi:UpdateMaterialDocument` | update | `AgentKey`、`Id`、`DocType` |
| DeleteMaterialById | 删除素材 | `aimiaobi:DeleteMaterialById` | delete | `AgentKey`、`Id` |
| GetMaterialById | 获取素材详情 | `aimiaobi:GetMaterialById` | get | `AgentKey`、`Id` |
| ListMaterialDocuments | 分页检索素材 | `aimiaobi:ListMaterialDocuments` | list | `AgentKey` |

接口清单见 [妙笔-素材库](../../raw/_short/api-aimiaobi-2023-08-01-dir-wonderful-pen-materi-003bbdd8075e111b.md)。五个接口均**不支持资源级授权**，资源类型为「全部资源」（`*`），无条件关键字与关联操作；在 RAM 策略中按 Action 粒度授权即可。

## 关键参数

### 公共参数

- `AgentKey`（string，必填）：业务空间唯一标识，形如 `67c520d1fa43455ea44fb69fa402d54d_p_beebot_public`。素材的读写均限定在该业务空间内。
- `Id`（long）：素材主键。写入接口 `SaveMaterialDocument` 的返回 `Data` 即为新建素材的 `Id`，后续更新/删除/查询均以此为准。

### 素材内容字段（Save / Update 共用）

| 参数 | 类型 | 说明 |
| --- | --- | --- |
| `DocType` | string | 必填。`html`、`plainText`、`image`、`pdf`、`word`、`excel`、`csv`、`jsonLine` |
| `Title` / `Author` / `Summary` | string | 标题、作者、摘要 |
| `PubTime` | string | 发布时间，格式 `yyyy-MM-dd HH:mm:ss` |
| `DocKeywords` | array\<string\> | 分类标签 |
| `Url` | string | 素材内部存储 URL |
| `ExternalUrl` | string | 外部上传来源 URL，仅作记录保存 |
| `SrcFrom` | string | `UserUpload`（用户上传）、`IntellijSearch`（智搜）、`HotViewPoint`（热点视角） |
| `TextContent` | string | 解析后的纯文本；图片类型为空 |
| `HtmlContent` | string | 带格式的网页内容 |
| `ShareAttr` | integer | `0` 个人私有，`1` 业务空间内共享 |
| `BothSavePrivateAndShare` | boolean | **仅 Save 支持**，同时写入私有库与共享库 |

字段定义详见 [SaveMaterialDocument - 保存素材](../../raw/_short/api-aimiaobi-2023-08-01-savematerialdocument-c9fe1c0e21a3e01f.md) 与 [UpdateMaterialDocument - 更新素材](../../raw/_short/api-aimiaobi-2023-08-01-updatematerialdocument-a325206d60bcfb13.md)。

### 检索参数（ListMaterialDocuments）

- 全文检索：`Query`（综合检索）、`Title`（标题全文）、`Content`（内容全文）。
- 精确过滤：`Id`、`DocType`、`DocTypeList`（多类型数组）、`Keywords`、`ShareAttr`。
- 时间范围：`CreateTimeStart` / `CreateTimeEnd` / `UpdateTimeStart` / `UpdateTimeEnd`，格式统一为 `yyyy-MM-dd HH:mm:ss`。
- 分页：`Current`（页码）、`Size`（每页条数，默认 10）；响应回传 `Current`、`Size`、`Total`。
- `GeneratePublicUrl`（boolean）：为 true 时在结果中生成临时对外公开 URL（`PublicUrl`）。

完整参数与响应结构见 [ListMaterialDocuments - 获取素材列表](../../raw/_short/api-aimiaobi-2023-08-01-listmaterialdocuments-d2cab230af7fc017.md)。

## 返回结构

| 接口 | `Data` 类型 | 含义 |
| --- | --- | --- |
| SaveMaterialDocument | long | 新素材主键 ID |
| UpdateMaterialDocument | long | 素材主键 ID |
| DeleteMaterialById | boolean | 是否删除成功 |
| GetMaterialById | object | 单个素材详情 |
| ListMaterialDocuments | array\<object\> | 素材列表（配合 `Total` 分页） |

素材对象除写入字段外，还包含只读字段：`CreateTime` / `UpdateTime`、`CreateUser` / `UpdateUser`、`ThumbnailInBase64`（图片类型缩略图）、`PublicUrl`（临时公开 URL）。列表接口额外返回 `CreateUserName` / `UpdateUserName`、`FileKey`（如 `oss://.../1.docx`）以及 `FileAttr` 媒体属性对象（`FileName`、`MimeType`、`FileLength`、`Duration`、`Width`、`Height`）。

> **注意**：`GetMaterialById` 的响应字段表中未列出 `FileKey`、`FileAttr`、`CreateUserName`、`UpdateUserName`，而列表接口有。若需要文件 OSS Key 或媒体属性，优先使用 `ListMaterialDocuments` 并按 `Id` 过滤，不要假设详情接口一定返回这些字段。参见 [GetMaterialById - 获取素材](../../raw/_short/api-aimiaobi-2023-08-01-getmaterialbyid-22e7878700a6f08e.md)。

## 使用方式

1. 获取 `AgentKey`（业务空间标识），确认 RAM 用户/角色已被授予对应的 `aimiaobi:*` Action。
2. 在 [OpenAPI Explorer](https://api.aliyun.com/api/AiMiaoBi/2023-08-01/SaveMaterialDocument) 中调试接口，可免签名计算并自动生成 SDK 示例代码；五个接口均提供对应的调试入口。
3. 典型调用链：
   - 入库：`SaveMaterialDocument`（传 `DocType` + `TextContent`/`HtmlContent`/`Url`）→ 记录返回的 `Data`（素材 ID）。
   - 修订：`UpdateMaterialDocument`（传 `Id` + `DocType`，其余字段按需覆盖）。
   - 检索：`ListMaterialDocuments`（关键词/类型/时间范围 + 分页）→ 取 `Id`。
   - 取详情：`GetMaterialById`；清理：`DeleteMaterialById`。
4. 判断成功与否以 `Success` 为准，失败时读取 `Code` 与 `Message`，并保留 `RequestId` 便于排查。错误码参见 [错误中心](https://api.aliyun.com/document/AiMiaoBi/2023-08-01/errorCode)。

## 限制与注意事项

- **枚举取值在读写两侧不一致**：

> **注意**：写入接口（Save/Update/List 请求）的 `DocType` 枚举为 `html / plainText / image / pdf / word / excel / csv / jsonLine`，而 Get/List 响应字段说明写的是 `pdf、word、url、image`；`SrcFrom` 请求侧为 `UserUpload / IntellijSearch / HotViewPoint`，响应侧为 `user_upload / search / viewpoint`。响应侧描述疑为旧版枚举，集成时请以请求参数枚举为准，并对返回值做兼容映射，不要用响应字符串直接回填请求。

- **`ShareAttr` 语义不一致**：

> **注意**：请求参数中 `ShareAttr` 仅定义 `0`（个人私有）与 `1`（业务空间共享）；而 Get/List 响应中描述为「按位存储：第一位业务空间共享、第二位租户内共享、第三位系统范围共享」。写入时只使用 0/1，读取时按位解析，避免把位掩码值直接回写。

- **更新接口不支持双库写入**：`BothSavePrivateAndShare` 只在 `SaveMaterialDocument` 中存在，`UpdateMaterialDocument` 无此参数，无法通过更新把已有素材同时落到私有库与共享库。
- **`DocType` 在更新时仍为必填**：即使只改标题或摘要，也必须携带 `Id` 与 `DocType`，否则参数校验失败。
- **URL 时效性**：`PublicUrl` 为临时对外公开链接，不可长期缓存；`Url` 为内部存储地址（列表接口说明支持 `http://`、`file://`、`ftp://`，长期保存但到期删除），`ExternalUrl` 仅作来源记录，不保证可访问。
- **图片类素材**：`TextContent` 为空，内容需通过 `ThumbnailInBase64` 或 URL 获取。
- **文档描述瑕疵**：

> **注意**：`ListMaterialDocuments` 的 `Query` 描述为「对 title、content、content 的综合查询」，存在重复项，实际覆盖字段建议以 `Title`/`Content` 单独检索验证；另外 `CreateUser`/`UpdateUser` 在字段表中标为 string，但 JSON 示例中为数字（如 `1`），反序列化时建议按宽松类型处理。

- **示例不代表成功响应**：

> **注意**：各接口文档中的「正常返回示例」均为 `Code: DataNotExists`、`Success: false` 的失败样例，仅用于展示结构，不能作为成功响应的判据。

## 来源文档

- [妙笔-素材库](../../raw/_short/api-aimiaobi-2023-08-01-dir-wonderful-pen-materi-003bbdd8075e111b.md) · [官网](https://help.aliyun.com/zh/model-studio/api-aimiaobi-2023-08-01-dir-wonderful-pen-material-library)
- [SaveMaterialDocument - 保存素材](../../raw/_short/api-aimiaobi-2023-08-01-savematerialdocument-c9fe1c0e21a3e01f.md) · [官网](https://help.aliyun.com/zh/model-studio/api-aimiaobi-2023-08-01-savematerialdocument)
- [UpdateMaterialDocument - 更新素材](../../raw/_short/api-aimiaobi-2023-08-01-updatematerialdocument-a325206d60bcfb13.md) · [官网](https://help.aliyun.com/zh/model-studio/api-aimiaobi-2023-08-01-updatematerialdocument)
- [DeleteMaterialById - 删除素材](../../raw/_short/api-aimiaobi-2023-08-01-deletematerialbyid-ce963e1d0cf3a2f3.md) · [官网](https://help.aliyun.com/zh/model-studio/api-aimiaobi-2023-08-01-deletematerialbyid)
- [GetMaterialById - 获取素材](../../raw/_short/api-aimiaobi-2023-08-01-getmaterialbyid-22e7878700a6f08e.md) · [官网](https://help.aliyun.com/zh/model-studio/api-aimiaobi-2023-08-01-getmaterialbyid)
- [ListMaterialDocuments - 获取素材列表](../../raw/_short/api-aimiaobi-2023-08-01-listmaterialdocuments-d2cab230af7fc017.md) · [官网](https://help.aliyun.com/zh/model-studio/api-aimiaobi-2023-08-01-listmaterialdocuments)


