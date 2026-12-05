# agent development api aimiaobi 2023 08 01 dir wonderful pen material library

妙笔素材库 API（AiMiaoBi `2023-08-01`）提供对业务空间内素材文档的增删改查能力，是妙笔写作类 Agent 的内容底座。开发者可通过这组接口把网页、纯文本、图片、PDF、Word、Excel、CSV、jsonLine 等类型的素材写入素材库，并按标题、内容、类型、关键词、时间范围检索，供后续写作与引用使用。全部接口以 `AgentKey`（业务空间唯一标识）作为必填参数，并支持 RAM 权限策略授权。

## 接口总览

[妙笔-素材库](../../raw/_short/api-aimiaobi-2023-08-01-dir-wonderful-pen-materi-003bbdd8075e111b.md) 目录下共包含 5 个接口：

| 接口 | 用途 | RAM Action | 访问级别 |
| --- | --- | --- | --- |
| SaveMaterialDocument | 保存素材 | `aimiaobi:SaveMaterialDocument` | create |
| UpdateMaterialDocument | 更新素材 | `aimiaobi:UpdateMaterialDocument` | update |
| DeleteMaterialById | 按 ID 删除素材 | `aimiaobi:DeleteMaterialById` | delete |
| GetMaterialById | 获取单条素材详情 | `aimiaobi:GetMaterialById` | get |
| ListMaterialDocuments | 分页查询素材列表 | `aimiaobi:ListMaterialDocuments` | list |

五个接口的资源类型均为「全部资源」，即**不支持资源级授权**，也没有条件关键字和关联操作依赖。授权时直接在 RAM 策略的 `Action` 中填写上表中的操作名即可。

## 关键参数

### 公共参数

- `AgentKey`（string，必填）：业务空间唯一标识，形如 `c160c841c8e54295bf2f441432785944_p_efm`。所有接口都必须传入，用于隔离不同业务空间的素材数据。
- `Id`（long）：素材主键。在 `DeleteMaterialById`、`GetMaterialById`、`UpdateMaterialDocument` 中为必填；在 `ListMaterialDocuments` 中可选，用于精确定位单条记录。

### 写入参数（Save / Update 共用）

参见 [SaveMaterialDocument - 保存素材](../../raw/_short/api-aimiaobi-2023-08-01-savematerialdocument-c9fe1c0e21a3e01f.md)：

| 参数 | 类型 | 必填 | 说明 |
| --- | --- | --- | --- |
| `DocType` | string | 是 | `html` / `plainText` / `image` / `pdf` / `word` / `excel` / `csv` / `jsonLine` |
| `Title` | string | 否 | 文档标题 |
| `Author` | string | 否 | 作者 |
| `PubTime` | string | 否 | 发布时间，格式 `yyyy-MM-dd HH:mm:ss` |
| `DocKeywords` | array\<string\> | 否 | 标签数组，用于分类 |
| `Url` | string | 否 | 素材 URL |
| `ExternalUrl` | string | 否 | 外部上传 URL，仅作记录保存 |
| `SrcFrom` | string | 否 | `UserUpload`（用户上传）/ `IntellijSearch`（智搜）/ `HotViewPoint`（热点视角） |
| `TextContent` | string | 否 | 解析后的纯文本；图片类型为空 |
| `HtmlContent` | string | 否 | 带格式的网页内容 |
| `ShareAttr` | integer | 否 | `0` 个人私有，`1` 业务空间内共享 |
| `Summary` | string | 否 | 摘要 |
| `BothSavePrivateAndShare` | boolean | 否 | **仅 Save 支持**：同时写入私有库与共享库 |

`UpdateMaterialDocument` 的参数集与 Save 基本一致，但必须额外传 `Id`，且不含 `BothSavePrivateAndShare`。

### 检索参数（ListMaterialDocuments）

[ListMaterialDocuments - 获取素材列表](../../raw/_short/api-aimiaobi-2023-08-01-listmaterialdocuments-d2cab230af7fc017.md) 支持的过滤维度最丰富：

- 全文检索：`Query`（标题 + 内容综合）、`Title`（标题）、`Content`（内容）。
- 类型过滤：`DocType` 单值，或 `DocTypeList` 数组批量指定。
- 标签过滤：`Keywords` 数组。
- 时间范围：`CreateTimeStart` / `CreateTimeEnd`、`UpdateTimeStart` / `UpdateTimeEnd`，格式统一为 `yyyy-MM-dd HH:mm:ss`。
- 共享属性：`ShareAttr`。
- 分页：`Current`（页码）、`Size`（每页条数，默认 10）。
- `GeneratePublicUrl`（boolean）：为结果生成临时对外公开 URL。

返回体除分页字段 `Current` / `Size` / `Total` 外，`Data` 数组中的每个素材对象还包含 `FileKey`（如 `oss://.../1.docx`）与 `FileAttr` 媒体属性对象（`FileName`、`MimeType`、`FileLength`、`Width`、`Height`、`Duration`），可用于音视频/图片类素材的展示与播放。

## 使用方式

1. **获取凭证**：先拿到 AccessKey、AppId 与 `AgentKey`，再配置对应 RAM Action 权限。
2. **在线调试**：所有接口均可在 OpenAPI Explorer 直接运行，免去手工签名，成功后可自动生成 SDK 示例代码。例如 Save 的调试入口为 `https://api.aliyun.com/api/AiMiaoBi/2023-08-01/SaveMaterialDocument`，其余接口替换末段 Action 名即可。
3. **典型流程**：`SaveMaterialDocument` 写入 → 返回 `Data`（long 型素材 ID）→ 用该 ID 调用 `GetMaterialById` 校验内容 → 需要修改时调 `UpdateMaterialDocument` → 废弃时调 `DeleteMaterialById`。批量场景改用 `ListMaterialDocuments` 分页拉取。

### 返回结构

所有接口共用一套外层信封：`Code`、`Message`、`HttpStatusCode`、`RequestId`、`Success`，业务数据放在 `Data` 中，但类型各不相同：

| 接口 | `Data` 类型 | 含义 |
| --- | --- | --- |
| SaveMaterialDocument | long | 新建素材 ID |
| UpdateMaterialDocument | long | 素材 ID |
| DeleteMaterialById | boolean | 是否删除成功 |
| GetMaterialById | object | 素材详情 |
| ListMaterialDocuments | array\<object\> | 素材列表（配合 `Total` 等分页字段） |

判断调用结果请以 `Success` 为准，不要仅依赖 `HttpStatusCode == 200`——文档给出的示例中 HTTP 200 与 `Success: false`、`Code: DataNotExists` 是同时出现的。

## 限制与注意事项

> **注意**：`DocType` 的取值在请求侧与响应侧不一致。写入/检索参数定义为 `html`、`plainText`、`image`、`pdf`、`word`、`excel`、`csv`、`jsonLine`，而 [GetMaterialById - 获取素材](../../raw/_short/api-aimiaobi-2023-08-01-getmaterialbyid-22e7878700a6f08e.md) 与 List 的返回字段描述为「pdf、word、url、image」。做类型映射时建议对两套枚举都做兼容处理。

> **注意**：`SrcFrom` 同样存在大小写/命名差异——请求参数用 `UserUpload` / `IntellijSearch` / `HotViewPoint`，返回字段描述为 `user_upload` / `search` / `viewpoint`。不要直接把读到的值原样回写。

> **注意**：`ShareAttr` 语义在文档间不统一。Save / Update / List 的请求参数说明为简单枚举（`0` 私有、`1` 业务空间共享），而 Get / List 的返回字段说明为「按位存储：第一位业务空间内共享、第二位租户内共享、第三位系统范围内共享」。涉及租户级或系统级共享时，请先实测确认位含义，勿按枚举假设实现。

其他要点：

- **URL 生命周期不同**：`Url` 是内部存储地址（支持 `http://`、`file://`、`ftp://`，长期保存、到期删除）；`PublicUrl` 是**临时**对外公开地址，需通过 `GeneratePublicUrl=true` 生成，不可持久化缓存；`ExternalUrl` 仅作来源记录，不代表可访问的资源。
- **图片类素材**：`TextContent` 为空，缩略图通过 `ThumbnailInBase64` 返回，需自行解码渲染。
- **删除不可逆**：`DeleteMaterialById` 仅需 `AgentKey` + `Id`，无软删除或回收站说明，调用前请确认 ID 归属正确的业务空间。
- **错误码**：各接口未内联完整错误列表，统一查阅 AiMiaoBi `2023-08-01` 的错误中心（`https://api.aliyun.com/document/AiMiaoBi/2023-08-01/errorCode`）。

## 来源文档

- [妙笔-素材库](../../raw/_short/api-aimiaobi-2023-08-01-dir-wonderful-pen-materi-003bbdd8075e111b.md) · [官网](https://help.aliyun.com/zh/model-studio/api-aimiaobi-2023-08-01-dir-wonderful-pen-material-library)
- [SaveMaterialDocument - 保存素材](../../raw/_short/api-aimiaobi-2023-08-01-savematerialdocument-c9fe1c0e21a3e01f.md) · [官网](https://help.aliyun.com/zh/model-studio/api-aimiaobi-2023-08-01-savematerialdocument)
- [DeleteMaterialById - 删除素材](../../raw/_short/api-aimiaobi-2023-08-01-deletematerialbyid-ce963e1d0cf3a2f3.md) · [官网](https://help.aliyun.com/zh/model-studio/api-aimiaobi-2023-08-01-deletematerialbyid)
- [UpdateMaterialDocument - 更新素材](../../raw/_short/api-aimiaobi-2023-08-01-updatematerialdocument-a325206d60bcfb13.md) · [官网](https://help.aliyun.com/zh/model-studio/api-aimiaobi-2023-08-01-updatematerialdocument)
- [GetMaterialById - 获取素材](../../raw/_short/api-aimiaobi-2023-08-01-getmaterialbyid-22e7878700a6f08e.md) · [官网](https://help.aliyun.com/zh/model-studio/api-aimiaobi-2023-08-01-getmaterialbyid)
- [ListMaterialDocuments - 获取素材列表](../../raw/_short/api-aimiaobi-2023-08-01-listmaterialdocuments-d2cab230af7fc017.md) · [官网](https://help.aliyun.com/zh/model-studio/api-aimiaobi-2023-08-01-listmaterialdocuments)


