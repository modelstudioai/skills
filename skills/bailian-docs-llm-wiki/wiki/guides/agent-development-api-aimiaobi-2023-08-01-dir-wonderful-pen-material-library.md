# agent development api aimiaobi 2023 08 01 dir wonderful pen material library

妙笔素材库 API（AiMiaoBi `2023-08-01`）提供对业务空间内素材文档的增删改查能力，用于为妙笔写作类应用积累和管理参考素材。接口共 5 个：保存、更新、删除、按 ID 获取详情、分页检索列表，全部以 `AgentKey` 标识业务空间。素材支持网页、纯文本、图片、PDF、Word、Excel、CSV、jsonLine 等类型，并可设置个人私有或业务空间共享。

## 接口总览

完整目录见 [妙笔-素材库](../../raw/_short/api-aimiaobi-2023-08-01-dir-wonderful-pen-materi-003bbdd8075e111b.md)。

| 接口 | 用途 | RAM Action | 访问级别 | 必填参数 | Data 返回类型 |
| --- | --- | --- | --- | --- | --- |
| SaveMaterialDocument | 新增素材 | `aimiaobi:SaveMaterialDocument` | create | AgentKey、DocType | long（新素材 ID） |
| UpdateMaterialDocument | 更新素材 | `aimiaobi:UpdateMaterialDocument` | update | AgentKey、Id、DocType | long |
| DeleteMaterialById | 删除素材 | `aimiaobi:DeleteMaterialById` | delete | AgentKey、Id | boolean |
| GetMaterialById | 获取单条详情 | `aimiaobi:GetMaterialById` | get | AgentKey、Id | object |
| ListMaterialDocuments | 分页检索列表 | `aimiaobi:ListMaterialDocuments` | list | AgentKey | array&lt;object&gt; + 分页字段 |

五个接口均**不支持资源级授权**（资源类型为「全部资源」），无条件关键字与关联操作。RAM 策略中直接写对应 Action 即可。

## 关键参数

### 公共参数

- `AgentKey`（string，必填）：业务空间唯一标识，所有接口都需要。获取方式参见阿里云文档「获取 AccessKey、AppId 与 AgentKey」。
- `Id`（long）：素材主键。更新、删除、获取详情时必填；在列表接口中作为可选过滤条件。

### 素材内容字段（Save / Update 共用）

| 参数 | 类型 | 说明 |
| --- | --- | --- |
| DocType | string | 必填。`html` / `plainText` / `image` / `pdf` / `word` / `excel` / `csv` / `jsonLine` |
| Title | string | 文档标题 |
| Author | string | 作者 |
| PubTime | string | 发布时间，格式 `yyyy-MM-dd HH:mm:ss` |
| DocKeywords | array&lt;string&gt; | 标签，用于分类检索 |
| Url | string | 素材 URL（内部存储地址） |
| ExternalUrl | string | 外部上传来源 URL，仅作记录，不参与解析 |
| SrcFrom | string | 来源：`UserUpload` / `IntellijSearch` / `HotViewPoint` |
| TextContent | string | 解析后的纯文本；图片类型为空 |
| HtmlContent | string | 带格式的网页内容 |
| Summary | string | 摘要 |
| ShareAttr | integer | 共享属性，写入侧取值 `0`（个人私有）/ `1`（业务空间共享） |

[SaveMaterialDocument - 保存素材](../../raw/_short/api-aimiaobi-2023-08-01-savematerialdocument-c9fe1c0e21a3e01f.md) 额外支持 `BothSavePrivateAndShare`（boolean），为 true 时同时写入私有库与共享库；该参数在更新接口中不存在。

> **注意**：`SrcFrom` 与 `ShareAttr` 在读写两侧的语义不一致。写入接口（Save/Update/List 请求）使用驼峰枚举 `UserUpload` / `IntellijSearch` / `HotViewPoint`，而 [GetMaterialById - 获取素材](../../raw/_short/api-aimiaobi-2023-08-01-getmaterialbyid-22e7878700a6f08e.md) 与列表返回值使用下划线枚举 `user_upload` / `search` / `viewpoint`；`ShareAttr` 写入时是 0/1 枚举，读取时文档描述为「按位存储」（第 1 位业务空间共享、第 2 位租户内共享、第 3 位系统范围共享）。做双向同步时不要直接把读到的值回写，需先做映射。

> **注意**：`DocType` 的取值集合在文档中也不统一——请求参数列出 8 种（含 `html`、`plainText`、`excel`、`csv`、`jsonLine`），而返回参数描述仅写「pdf、word、url、image」。以请求侧枚举为准，并对返回值中的 `url` 等历史取值做兼容处理。

### 列表检索参数

[ListMaterialDocuments - 获取素材列表](../../raw/_short/api-aimiaobi-2023-08-01-listmaterialdocuments-d2cab230af7fc017.md) 支持的过滤维度：

- 全文检索：`Query`（标题+内容综合）、`Title`（标题全文）、`Content`（内容全文）。
- 类型过滤：`DocType`（单值）或 `DocTypeList`（数组，多类型 OR）。
- 标签过滤：`Keywords`（array&lt;string&gt;）。
- 时间范围：`CreateTimeStart` / `CreateTimeEnd` / `UpdateTimeStart` / `UpdateTimeEnd`，格式 `yyyy-MM-dd HH:mm:ss`。
- 其他：`Id`、`ShareAttr`。
- 分页：`Current`（页码）、`Size`（每页条数，默认 10）；返回 `Current`、`Size`、`Total`。
- `GeneratePublicUrl`（boolean）：为 true 时为每条素材生成临时对外公开 URL（`PublicUrl`）。批量拉取时按需开启，避免无谓开销。

## 返回结构

所有接口共用外层信封：

```json
{
  "Code": "DataNotExists",
  "HttpStatusCode": 200,
  "Message": "数据不存在",
  "RequestId": "3f7045e099474ba28ceca1b4eb6d6e21",
  "Success": false
}
```

判定成功请以 `Success` 为准，`HttpStatusCode` 为 200 并不代表业务成功（官方示例即为 HTTP 200 + `Success: false`）。`RequestId` 用于排障工单定位。

素材对象的主要只读字段：

- 审计信息：`CreateTime` / `UpdateTime` / `CreateUser` / `UpdateUser`，列表接口额外返回 `CreateUserName` / `UpdateUserName`。
- 访问地址：`Url`（内部长期存储地址，支持 `http://`、`file://`、`ftp://`，到期删除）、`PublicUrl`（临时公开地址）、`ExternalUrl`（原始来源）。
- 图片缩略图：`ThumbnailInBase64`，仅图片类型有值。
- 文件元信息（仅列表接口返回）：`FileKey`（如 `oss://.../1.docx`）与 `FileAttr` 对象，含 `FileName`、`MimeType`、`FileLength`、`Width`、`Height`、`Duration`。

> **注意**：`FileKey` 与 `FileAttr` 只在列表接口的返回参数中定义，获取详情接口未列出这两个字段。若需要文件 MIME、尺寸、时长等元信息，请走列表接口按 `Id` 精确查询。

## 使用方式

1. 准备 `AgentKey`，并为调用身份授予对应的 `aimiaobi:*` Action。
2. 在 OpenAPI Explorer 中调试（免签名），成功后可直接导出 SDK 示例代码：
   - `https://api.aliyun.com/api/AiMiaoBi/2023-08-01/SaveMaterialDocument`
   - 其余接口替换末段 Action 名即可（`UpdateMaterialDocument` / `DeleteMaterialById` / `GetMaterialById` / `ListMaterialDocuments`）。
3. 典型流程：`SaveMaterialDocument` 拿到素材 ID → `ListMaterialDocuments` 按标签/时间/关键词检索 → `GetMaterialById` 取正文供写作引用 → `UpdateMaterialDocument` 修订 → `DeleteMaterialById` 清理。

## 限制与注意事项

- **更新需提供 DocType**：`UpdateMaterialDocument` 中 `DocType` 为必填，仅改标题也必须带上原类型，否则请求不合法。建议先 Get 再 Update，避免覆盖丢字段。
- **删除不可逆**：`DeleteMaterialById` 返回 `Data: true/false` 表示是否删除成功，删除前建议确认 `ShareAttr`，共享素材的删除会影响业务空间内其他成员。
- **URL 时效性**：`PublicUrl` 为临时地址，不要持久化入库；`Url` 为内部存储地址且「到期删除」，长期引用请自行落盘备份。
- **图片素材**：`TextContent` 为空，正文检索（`Content` / `Query`）对图片无效，需依赖 `Title`、`DocKeywords`、`Summary`。
- **分页默认值**：`Size` 默认 10，文档未给出上限；大批量导出请循环翻页并以 `Total` 校验完整性。
- **错误码**：各接口共用 AiMiaoBi 错误中心 `https://api.aliyun.com/document/AiMiaoBi/2023-08-01/errorCode`，`DataNotExists` 表示目标素材不存在或不在当前 `AgentKey` 空间内。

## 来源文档

- [SaveMaterialDocument - 保存素材](../../raw/_short/api-aimiaobi-2023-08-01-savematerialdocument-c9fe1c0e21a3e01f.md) · [官网](https://help.aliyun.com/zh/model-studio/api-aimiaobi-2023-08-01-savematerialdocument)
- [妙笔-素材库](../../raw/_short/api-aimiaobi-2023-08-01-dir-wonderful-pen-materi-003bbdd8075e111b.md) · [官网](https://help.aliyun.com/zh/model-studio/api-aimiaobi-2023-08-01-dir-wonderful-pen-material-library)
- [DeleteMaterialById - 删除素材](../../raw/_short/api-aimiaobi-2023-08-01-deletematerialbyid-ce963e1d0cf3a2f3.md) · [官网](https://help.aliyun.com/zh/model-studio/api-aimiaobi-2023-08-01-deletematerialbyid)
- [UpdateMaterialDocument - 更新素材](../../raw/_short/api-aimiaobi-2023-08-01-updatematerialdocument-a325206d60bcfb13.md) · [官网](https://help.aliyun.com/zh/model-studio/api-aimiaobi-2023-08-01-updatematerialdocument)
- [GetMaterialById - 获取素材](../../raw/_short/api-aimiaobi-2023-08-01-getmaterialbyid-22e7878700a6f08e.md) · [官网](https://help.aliyun.com/zh/model-studio/api-aimiaobi-2023-08-01-getmaterialbyid)
- [ListMaterialDocuments - 获取素材列表](../../raw/_short/api-aimiaobi-2023-08-01-listmaterialdocuments-d2cab230af7fc017.md) · [官网](https://help.aliyun.com/zh/model-studio/api-aimiaobi-2023-08-01-listmaterialdocuments)


