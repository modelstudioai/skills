# agent development api aimiaobi 2023 08 01 dir wonderful pen material library

妙笔（AiMiaoBi）2023-08-01 版本 OpenAPI 中的「素材库」目录，提供素材的保存、更新、删除、单条查询与分页列表查询共 5 个接口，用于为妙笔写作类应用维护可检索的文档素材。所有接口均以 `AgentKey`（业务空间唯一标识）作为必填的租户/空间隔离参数，返回统一的 `Code / Message / RequestId / Success` 包装结构。素材支持网页、纯文本、图片、PDF、Word、Excel、CSV、jsonLine 等文档类型，并可在业务空间内共享。

## 接口清单

目录索引见 [妙笔-素材库](../../raw/_short/api-aimiaobi-2023-08-01-dir-wonderful-pen-materi-003bbdd8075e111b.md)。

| 接口 | 作用 | 必填参数 | RAM Action / 访问级别 | `Data` 类型 |
| --- | --- | --- | --- | --- |
| SaveMaterialDocument | 新增素材 | `AgentKey`、`DocType` | `aimiaobi:SaveMaterialDocument` / create | long（新素材 ID） |
| UpdateMaterialDocument | 更新素材 | `AgentKey`、`Id`、`DocType` | `aimiaobi:UpdateMaterialDocument` / update | long |
| DeleteMaterialById | 删除素材 | `AgentKey`、`Id` | `aimiaobi:DeleteMaterialById` / delete | boolean |
| GetMaterialById | 查询单条素材详情 | `AgentKey`、`Id` | `aimiaobi:GetMaterialById` / get | object |
| ListMaterialDocuments | 分页检索素材 | `AgentKey` | `aimiaobi:ListMaterialDocuments` / list | array&lt;object&gt; |

五个接口的资源类型均为「全部资源」（`*`），不支持资源级授权，无条件关键字与关联操作。

> **注意**：授权信息表格中的访问级别取值为 `create/update/delete/get/list`，与同页文字说明的「写入（Write）、读取（Read）、列出（List）」不一致。编写 RAM 策略时以 `Action` 名称为准，不要依赖访问级别文案。

## 关键参数

### 公共参数

- `AgentKey`（string，必填）：业务空间唯一标识，形如 `c160c841c8e54295bf2f441432785944_p_efm`。所有接口必须传入，且素材的可见范围受该空间约束。
- `Id`（long）：素材主键。Update / Delete / Get 必填；List 中为可选的精确过滤条件。

### 文档类型与来源

- `DocType`：Save / Update 必填，List 可选。请求侧枚举为 `html`、`plainText`、`image`、`pdf`、`word`、`excel`、`csv`、`jsonLine`。
- `SrcFrom`：`UserUpload`（用户上传）、`IntellijSearch`（智搜）、`HotViewPoint`（热点视角）。
- `DocKeywords`（array of string）：分类标签；`Title`、`Author`、`Summary`、`PubTime`（`yyyy-MM-dd HH:mm:ss`）为可选元数据。

> **注意**：请求与响应的枚举口径不一致。[GetMaterialById - 获取素材](../../raw/_short/api-aimiaobi-2023-08-01-getmaterialbyid-22e7878700a6f08e.md) 与 List 的返回字段说明中，`DocType` 仅列出 `pdf、word、url、image`，`SrcFrom` 为 `user_upload、search、viewpoint`（下划线小写），而写入侧使用 `html/plainText/...` 与 `UserUpload/IntellijSearch/HotViewPoint`（驼峰）。解析返回值时不要直接把响应枚举当作请求枚举回写，建议做映射并以实际返回为准。

### 内容与 URL 字段

- `TextContent`：解析后的纯文本，图片类型为空。
- `HtmlContent`：带格式的网页内容。
- `Url`：素材内部存储 URL；List 的说明补充其支持 `http://`、`file://`、`ftp://` 多协议，为客户上传后保存的内部长期地址（到期删除）。
- `ExternalUrl`：外部客户上传的原始 URL，**仅作记录保存**，不参与内容解析。
- `PublicUrl`（只读）：临时对外公开 URL；List 可通过 `GeneratePublicUrl=true` 触发生成。
- `ThumbnailInBase64`（只读）：图片类素材的 Base64 缩略图。

### 共享属性

- 写入侧 `ShareAttr`（integer）：`0` 个人私有，`1` 业务空间范围内共享。
- Save 独有 `BothSavePrivateAndShare`（boolean）：是否同时写入私有库与共享库；Update 无此参数。

> **注意**：读取侧对 `ShareAttr` 的描述为「按位存储，第一位业务空间内共享、第二位租户内共享、第三位系统范围内共享」，与写入侧的 `0/1` 二值语义不同。跨接口比较该字段时请按位解析，不要假设取值只有 0 和 1。

### 检索与分页（ListMaterialDocuments）

参见 [ListMaterialDocuments - 获取素材列表](../../raw/_short/api-aimiaobi-2023-08-01-listmaterialdocuments-d2cab230af7fc017.md)。

- 全文检索：`Query`（综合查询）、`Title`（标题全文）、`Content`（内容全文）。
- 精确/集合过滤：`Id`、`DocType`、`DocTypeList`（array）、`Keywords`（array）、`ShareAttr`。
- 时间范围：`CreateTimeStart` / `CreateTimeEnd` / `UpdateTimeStart` / `UpdateTimeEnd`，格式 `yyyy-MM-dd HH:mm:ss`。
- 分页：`Current`（当前页码）、`Size`（每页条数，默认 10）；响应回传 `Current`、`Size`、`Total`。
- `GeneratePublicUrl`：是否为文件生成公共 URL。

> **注意**：`Query` 的原文描述为「支持对 title、content、content 的综合查询」，字段重复疑为笔误，实际覆盖范围建议以联调结果确认。

## 返回结构

统一外层字段：`Code`（状态码，如 `DataNotExists`）、`Message`、`HttpStatusCode`、`RequestId`、`Success`。

- Save / Update：`Data` 为 long 型素材 ID。
- Delete：`Data` 为 boolean，表示是否删除成功。
- Get：`Data` 为素材对象，含 `Id`、`Title`、`Author`、`DocType`、`DocKeywords`、`TextContent`、`HtmlContent`、`Url`、`ExternalUrl`、`PublicUrl`、`Summary`、`PubTime`、`ShareAttr`、`SrcFrom`、`ThumbnailInBase64`、`CreateTime/UpdateTime`、`CreateUser/UpdateUser`。
- List：`Data` 为素材对象数组，字段在 Get 的基础上额外包含 `CreateUserName`、`UpdateUserName`、`FileKey`（如 `oss://default/oss-bucket-name/aimiaobi/.../1.docx`）与 `FileAttr`（`FileName`、`MimeType`、`FileLength`、`Duration`、`Width`、`Height`）。

> **注意**：Get 与 List 的素材字段集不完全对齐（Get 未声明 `FileKey`、`FileAttr`、`CreateUserName`、`UpdateUserName`）。若业务依赖文件媒体属性或操作人姓名，优先使用 List；另外 `CreateUser`/`UpdateUser` 声明为 string，但示例 JSON 中为数字 `1`，反序列化时应做宽松类型处理。

## 使用方式

1. 获取 `AgentKey`（参见控制台 AccessKey / AppId / AgentKey 获取说明），确认调用方 RAM 用户或角色已被授予对应 `aimiaobi:*` Action。
2. 在 OpenAPI Explorer 中调试并生成 SDK 示例，免去手工签名：
   - `https://api.aliyun.com/api/AiMiaoBi/2023-08-01/SaveMaterialDocument`
   - 其余接口替换末段接口名即可（`UpdateMaterialDocument` / `DeleteMaterialById` / `GetMaterialById` / `ListMaterialDocuments`）。
3. 典型写入-检索链路：`SaveMaterialDocument` 拿到素材 ID → `ListMaterialDocuments` 按 `DocTypeList` + 时间范围分页巡检 → `GetMaterialById` 取正文 → `UpdateMaterialDocument` 修订元数据或内容 → `DeleteMaterialById` 清理。
4. 更新时须同时传 `Id` 与 `DocType`（`DocType` 为必填），否则请求不合法；未传的可选字段行为（保留或置空）文档未说明，建议按「全量覆盖」保守处理，先 Get 再回填。

写入示例（[SaveMaterialDocument - 保存素材](../../raw/_short/api-aimiaobi-2023-08-01-savematerialdocument-c9fe1c0e21a3e01f.md) 的参数组合）：

```json
{
  "AgentKey": "c160c841c8e54295bf2f441432785944_p_efm",
  "DocType": "plainText",
  "Title": "新闻标题",
  "Author": "作者名称",
  "PubTime": "2023-04-11 06:14:07",
  "DocKeywords": ["关键词"],
  "SrcFrom": "UserUpload",
  "TextContent": "文本内容",
  "ShareAttr": 1,
  "BothSavePrivateAndShare": false,
  "Summary": "摘要"
}
```

## 限制和注意事项

- **成功判定**：以 `Success` 为准，不要仅看 `HttpStatusCode == 200`。五个接口文档中的「正常返回示例」均为 `Code: "DataNotExists"`、`Success: false`、`Message: "数据不存在"`，那是字段占位示例而非成功响应。
- **空间隔离**：`AgentKey` 必填且决定数据可见范围；跨空间读取同一 `Id` 会返回数据不存在类错误。
- **共享写入不可逆语义**：`BothSavePrivateAndShare=true` 会同时产生私有与共享两份记录，Update 不支持该参数，需在 Save 阶段决策。
- **图片素材**：`TextContent` 为空，内容需通过 `ThumbnailInBase64` 或 `Url` / `PublicUrl` 获取。
- **URL 时效性**：`PublicUrl` 为临时公开地址，不可长期缓存；`Url` 为内部存储地址且「到期删除」，长期引用请保存 `Id` 或 `FileKey`。
- **分页默认值**：`Size` 默认 10，文档未给出上限；大批量导出请自行分页并控制并发。
- **错误码**：统一查阅 `https://api.aliyun.com/document/AiMiaoBi/2023-08-01/errorCode`。
- **文档未覆盖项**：素材大小/条数配额、限流阈值、字段长度上限、Update 的部分更新语义均未在本目录文档中说明，需通过实测或工单确认。

## 来源文档

- [妙笔-素材库](../../raw/_short/api-aimiaobi-2023-08-01-dir-wonderful-pen-materi-003bbdd8075e111b.md) · [官网](https://help.aliyun.com/zh/model-studio/api-aimiaobi-2023-08-01-dir-wonderful-pen-material-library)
- [SaveMaterialDocument - 保存素材](../../raw/_short/api-aimiaobi-2023-08-01-savematerialdocument-c9fe1c0e21a3e01f.md) · [官网](https://help.aliyun.com/zh/model-studio/api-aimiaobi-2023-08-01-savematerialdocument)
- [DeleteMaterialById - 删除素材](../../raw/_short/api-aimiaobi-2023-08-01-deletematerialbyid-ce963e1d0cf3a2f3.md) · [官网](https://help.aliyun.com/zh/model-studio/api-aimiaobi-2023-08-01-deletematerialbyid)
- [UpdateMaterialDocument - 更新素材](../../raw/_short/api-aimiaobi-2023-08-01-updatematerialdocument-a325206d60bcfb13.md) · [官网](https://help.aliyun.com/zh/model-studio/api-aimiaobi-2023-08-01-updatematerialdocument)
- [ListMaterialDocuments - 获取素材列表](../../raw/_short/api-aimiaobi-2023-08-01-listmaterialdocuments-d2cab230af7fc017.md) · [官网](https://help.aliyun.com/zh/model-studio/api-aimiaobi-2023-08-01-listmaterialdocuments)
- [GetMaterialById - 获取素材](../../raw/_short/api-aimiaobi-2023-08-01-getmaterialbyid-22e7878700a6f08e.md) · [官网](https://help.aliyun.com/zh/model-studio/api-aimiaobi-2023-08-01-getmaterialbyid)


