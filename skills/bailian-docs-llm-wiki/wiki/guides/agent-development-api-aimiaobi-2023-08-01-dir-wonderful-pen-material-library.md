# agent development api aimiaobi 2023 08 01 dir wonderful pen material library

妙笔（AiMiaoBi）素材库 API 属于 `AiMiaoBi` 产品 `2023-08-01` 版本，提供素材的保存、更新、删除、详情查询与分页列表检索能力，是妙笔写作类 Agent 的内容输入源。所有接口以 `AgentKey`（业务空间唯一标识）作为数据隔离维度，返回统一的 `Code / Message / RequestId / Success` 包装结构。完整接口清单见 [妙笔-素材库](../../raw/_short/api-aimiaobi-2023-08-01-dir-wonderful-pen-materi-003bbdd8075e111b.md)。

## 接口与功能一览

| 接口 | 功能 | RAM Action | 访问级别 | 关键返回 `Data` |
| --- | --- | --- | --- | --- |
| SaveMaterialDocument | 新建素材 | `aimiaobi:SaveMaterialDocument` | create | `long`，新素材主键 ID |
| UpdateMaterialDocument | 按 ID 更新素材 | `aimiaobi:UpdateMaterialDocument` | update | `long`，素材主键 ID |
| DeleteMaterialById | 按 ID 删除素材 | `aimiaobi:DeleteMaterialById` | delete | `boolean`，是否删除成功 |
| GetMaterialById | 获取单条素材详情 | `aimiaobi:GetMaterialById` | get | `object`，素材对象 |
| ListMaterialDocuments | 分页检索素材列表 | `aimiaobi:ListMaterialDocuments` | list | `array<object>` + 分页字段 |

五个接口均**不支持资源级授权**，资源类型为「全部资源」（`*`），无条件关键字、无关联操作。

## 关键参数

### 公共参数

- `AgentKey`（string，必填）：业务空间唯一标识，形如 `xxxx_p_beebot_public`。所有接口都必须传入。
- `Id`（long）：素材主键。在 Delete / Get / Update 中必填；在 List 中为可选过滤条件。

### 写入参数（Save / Update）

参见 [SaveMaterialDocument - 保存素材](../../raw/_short/api-aimiaobi-2023-08-01-savematerialdocument-c9fe1c0e21a3e01f.md) 与 [UpdateMaterialDocument - 更新素材](../../raw/_short/api-aimiaobi-2023-08-01-updatematerialdocument-a325206d60bcfb13.md)。

| 参数 | 类型 | 必填 | 说明 |
| --- | --- | --- | --- |
| `DocType` | string | 是 | `html` / `plainText` / `image` / `pdf` / `word` / `excel` / `csv` / `jsonLine` |
| `Title` | string | 否 | 文档标题 |
| `Author` | string | 否 | 作者 |
| `PubTime` | string | 否 | 发布时间，格式 `yyyy-MM-dd HH:mm:ss` |
| `DocKeywords` | array\<string\> | 否 | 标签，用于分类检索 |
| `Url` | string | 否 | 素材 URL（内部存储地址） |
| `ExternalUrl` | string | 否 | 外部上传来源 URL，仅作记录 |
| `SrcFrom` | string | 否 | `UserUpload`（用户上传）/ `IntellijSearch`（智搜）/ `HotViewPoint`（热点视角） |
| `TextContent` | string | 否 | 解析后的纯文本；`image` 类型为空 |
| `HtmlContent` | string | 否 | 带格式内容 |
| `ShareAttr` | integer | 否 | `0` 个人私有，`1` 业务空间内共享 |
| `Summary` | string | 否 | 摘要 |
| `BothSavePrivateAndShare` | boolean | 否 | **仅 Save 支持**：同时写入私有库与共享库 |

Update 相比 Save 多一个必填 `Id`，且不支持 `BothSavePrivateAndShare`。

### 检索参数（List）

参见 [ListMaterialDocuments - 获取素材列表](../../raw/_short/api-aimiaobi-2023-08-01-listmaterialdocuments-d2cab230af7fc017.md)。

- 全文检索：`Query`（综合检索）、`Title`（标题全文检索）、`Content`（内容全文检索）。
- 精确过滤：`Id`、`DocType`、`DocTypeList`（array\<string\>，多类型 OR）、`Keywords`（array\<string\>）、`ShareAttr`。
- 时间范围：`CreateTimeStart` / `CreateTimeEnd` / `UpdateTimeStart` / `UpdateTimeEnd`，均为 `yyyy-MM-dd HH:mm:ss`。
- 分页：`Current`（当前页码）、`Size`（每页条数，默认 10）；响应回传 `Current`、`Size`、`Total`。
- `GeneratePublicUrl`（boolean）：为 `true` 时在结果中生成临时对外公开 URL（`PublicUrl`）。

### 素材对象返回字段

Get 与 List 返回的素材对象共有字段：`Id`、`Title`、`Author`、`DocType`、`DocKeywords`、`SrcFrom`、`Summary`、`TextContent`、`HtmlContent`、`Url`、`ExternalUrl`、`PublicUrl`、`ThumbnailInBase64`（图片类缩略图）、`ShareAttr`、`PubTime`、`CreateTime` / `UpdateTime`、`CreateUser` / `UpdateUser`。

List 额外返回：

- `CreateUserName` / `UpdateUserName`：用户姓名。
- `FileKey`：文件唯一标识，如 `oss://default/oss-bucket-name/aimiaobi/2021/07/01/1625126400000/1.docx`。
- `FileAttr`：媒体属性对象，含 `FileName`、`MimeType`、`FileLength`、`Duration`、`Width`、`Height`。

## 使用方式

1. **准备凭证与业务空间**：获取 AccessKey、AppId 与 `AgentKey`，为 RAM 用户/角色授予对应的 `aimiaobi:*` Action（资源写 `*`）。
2. **调试与生成 SDK**：在 OpenAPI Explorer 中直接运行接口，免签名计算，成功后可自动生成 SDK 代码示例。入口示例：`https://api.aliyun.com/api/AiMiaoBi/2023-08-01/SaveMaterialDocument`（其余接口替换末段接口名即可）。
3. **典型写入链路**：
   - 调用 `SaveMaterialDocument` 写入素材（文本类填 `TextContent`/`HtmlContent`，文件类填 `Url` + `DocType`），从 `Data` 拿到素材 ID。
   - 需要修订时用 `UpdateMaterialDocument`（必须同时传 `Id` 与 `DocType`）。
   - 用 `ListMaterialDocuments` 按关键词/类型/时间范围分页拉取，或用 `GetMaterialById` 取单条详情。
   - 不再使用时调用 `DeleteMaterialById`，以 `Data`（boolean）判断删除结果。
4. **结果判定**：不要只看 `HttpStatusCode`，应以 `Success` 为准，失败时结合 `Code`、`Message` 与 `RequestId` 排查。错误码见 [错误中心](https://api.aliyun.com/document/AiMiaoBi/2023-08-01/errorCode)。

## 限制和注意事项

- **枚举值在请求与响应中不一致**，需做映射，不要直接把查询结果回填到写入接口。

> **注意**：`DocType` 在请求参数中为 `html / plainText / image / pdf / word / excel / csv / jsonLine`，而 Get / List 的响应字段说明为 `pdf、word、url、image`；`SrcFrom` 请求侧为 `UserUpload / IntellijSearch / HotViewPoint`，响应侧为 `user_upload / search / viewpoint`。以请求侧枚举作为写入依据，读取时兼容两套取值。

> **注意**：`ShareAttr` 语义在文档中不统一——写入与过滤参数描述为「0 个人私有 / 1 业务空间共享」，而 [GetMaterialById - 获取素材](../../raw/_short/api-aimiaobi-2023-08-01-getmaterialbyid-22e7878700a6f08e.md) 与 List 的响应描述为「按位存储：第 1 位业务空间共享、第 2 位租户内共享、第 3 位系统范围共享」。跨租户/系统级共享能力未在写入参数中开放，建议只使用 `0` / `1`，并对返回值做位运算解析。

> **注意**：`CreateUser` / `UpdateUser` 声明为 string，但官方 JSON 示例中为数字（如 `1`）。反序列化时应使用宽松类型（如 `JsonNode` / `interface{}`）避免类型异常。

- **字段覆盖不对称**：`FileKey`、`FileAttr`、`CreateUserName`、`UpdateUserName` 仅在 List 响应中定义，`GetMaterialById` 未列出；需要文件元信息时优先走 List。
- **URL 生命周期**：`PublicUrl` 是**临时**对外公开地址，不可长期缓存；`Url` 为内部存储地址（支持 `http://`、`file://`、`ftp://`），长期保存但到期删除；`ExternalUrl` 仅作来源记录，不保证可访问。
- **图片类素材**：`TextContent` 为空，内容需通过 `ThumbnailInBase64` 或 URL 获取；Base64 缩略图会显著增大响应体，列表场景建议控制 `Size`。
- **分页默认值**：`Size` 默认 10，文档未给出上限与深分页限制，大批量导出建议按 `CreateTimeStart/End` 分片 + 分页遍历。
- **幂等性**：Save 无幂等参数，重复调用会产生多条素材；`BothSavePrivateAndShare=true` 时会同时写入私有库与共享库，注意去重。
- **文档示例为占位值**：各接口「正常返回示例」中 `Code` 为 `DataNotExists`、`Success` 为 `false`，属于字段示意而非真实成功响应，勿据此判断成功语义。
- `ListMaterialDocuments` 的 `Query` 描述为「对 title、content、content 的综合查询」，存在重复表述，实际覆盖字段建议以联调结果为准。

## 来源文档

- [妙笔-素材库](../../raw/_short/api-aimiaobi-2023-08-01-dir-wonderful-pen-materi-003bbdd8075e111b.md) · [官网](https://help.aliyun.com/zh/model-studio/api-aimiaobi-2023-08-01-dir-wonderful-pen-material-library)
- [SaveMaterialDocument - 保存素材](../../raw/_short/api-aimiaobi-2023-08-01-savematerialdocument-c9fe1c0e21a3e01f.md) · [官网](https://help.aliyun.com/zh/model-studio/api-aimiaobi-2023-08-01-savematerialdocument)
- [DeleteMaterialById - 删除素材](../../raw/_short/api-aimiaobi-2023-08-01-deletematerialbyid-ce963e1d0cf3a2f3.md) · [官网](https://help.aliyun.com/zh/model-studio/api-aimiaobi-2023-08-01-deletematerialbyid)
- [GetMaterialById - 获取素材](../../raw/_short/api-aimiaobi-2023-08-01-getmaterialbyid-22e7878700a6f08e.md) · [官网](https://help.aliyun.com/zh/model-studio/api-aimiaobi-2023-08-01-getmaterialbyid)
- [UpdateMaterialDocument - 更新素材](../../raw/_short/api-aimiaobi-2023-08-01-updatematerialdocument-a325206d60bcfb13.md) · [官网](https://help.aliyun.com/zh/model-studio/api-aimiaobi-2023-08-01-updatematerialdocument)
- [ListMaterialDocuments - 获取素材列表](../../raw/_short/api-aimiaobi-2023-08-01-listmaterialdocuments-d2cab230af7fc017.md) · [官网](https://help.aliyun.com/zh/model-studio/api-aimiaobi-2023-08-01-listmaterialdocuments)


