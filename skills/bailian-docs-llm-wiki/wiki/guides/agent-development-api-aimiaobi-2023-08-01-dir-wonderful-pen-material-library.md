# agent development api aimiaobi 2023 08 01 dir wonderful pen material library

妙笔素材库 API 提供了一套完整的 CRUD（增删改查）接口，用于管理 AI 写作场景下的文档、图片及多媒体素材。开发者可以通过这些接口实现素材的保存、更新、删除、检索以及列表查询，支持多种文档类型和灵活的共享权限控制。

## 核心功能与接口概览

该模块包含五个主要接口，覆盖了素材生命周期的各个阶段：

*   **SaveMaterialDocument**：创建新素材并保存到库中。
*   **UpdateMaterialDocument**：修改现有素材的属性或内容。
*   **DeleteMaterialById**：根据 ID 删除指定素材。
*   **GetMaterialById**：获取单个素材的详细信息。
*   **ListMaterialDocuments**：分页查询素材列表，支持多条件过滤。

详细的功能定义和参数说明请参考 [妙笔-素材库](../../raw/_short/api-aimiaobi-2023-08-01-dir-wonderful-pen-materi-003bbdd8075e111b.md)。

## 关键参数说明

所有接口均需要传入 `AgentKey`（业务空间唯一标识）。以下是各接口的核心请求参数差异：

### 1. 保存与更新 (Save / Update)
这两个接口结构相似，但 `Update` 必须提供 `Id`。

| 参数名 | 类型 | 必填 | 描述 |
| :--- | :--- | :--- | :--- |
| `DocType` | string | 是 | 文档类型。枚举值：`html`, `plainText`, `image`, `pdf`, `word`, `excel`, `csv`, `jsonLine`。 |
| `Title` | string | 否 | 文档标题。 |
| `Author` | string | 否 | 作者名称。 |
| `PubTime` | string | 否 | 发布时间，格式：`yyyy-MM-dd HH:mm:ss`。 |
| `Url` | string | 否 | 素材的内部存储 URL。 |
| `ExternalUrl` | string | 否 | 外部客户上传的原始 URL，仅用作记录。 |
| `SrcFrom` | string | 否 | 来源标识。枚举值：`UserUpload` (用户上传), `IntellijSearch` (智搜), `HotViewPoint` (热点视角)。 |
| `TextContent` | string | 否 | 解析后的纯文本内容（图片类型为空）。 |
| `HtmlContent` | string | 否 | 带格式的 HTML 内容。 |
| `ShareAttr` | integer | 否 | 共享属性：`0` 个人私有，`1` 业务空间范围内共享。 |
| `BothSavePrivateAndShare` | boolean | 否 | **仅 Save 接口**：是否同时保存为私有和共享副本。 |

> **注意**：在 [SaveMaterialDocument - 保存素材](../../raw/_short/api-aimiaobi-2023-08-01-savematerialdocument-c9fe1c0e21a3e01f.md) 中，`SrcFrom` 的示例值为 `IntellijSearch`，而在 [GetMaterialById - 获取素材](../../raw/_short/api-aimiaobi-2023-08-01-getmaterialbyid-22e7878700a6f08e.md) 的返回示例中，`SrcFrom` 显示为小写的 `user_upload`。建议开发时以实际接口响应为准，并注意大小写兼容性问题。

### 2. 查询与列表 (Get / List)

*   **GetMaterialById**：仅需 `AgentKey` 和 `Id`。返回对象包含 `ThumbnailInBase64`（图片缩略图）、`PublicUrl`（临时公开链接）等字段。
*   **ListMaterialDocuments**：支持丰富的过滤条件，包括：
    *   `Query`：综合搜索（标题+内容）。
    *   `DocTypeList`：按多种文档类型筛选。
    *   `Keywords`：按标签筛选。
    *   `CreateTimeStart/End` & `UpdateTimeStart/End`：时间范围筛选。
    *   `GeneratePublicUrl`：布尔值，若为 `true`，返回结果中将包含临时的公共访问 URL。
    *   分页参数：`Current` (页码), `Size` (每页条数，默认 10)。

## 使用方式与调试

所有接口均可通过阿里云 OpenAPI Explorer 进行在线调试，系统会自动处理签名计算并生成 SDK 代码示例。

1.  **授权配置**：确保 RAM 用户或角色拥有对应的 Action 权限，例如 `aimiaobi:SaveMaterialDocument`、`aimiaobi:ListMaterialDocuments` 等。
2.  **调用流程**：
    *   先通过 `SaveMaterialDocument` 上传素材，获取返回的 `Data` (即素材 ID)。
    *   使用 `GetMaterialById` 验证素材状态或获取 `PublicUrl` 供前端展示。
    *   使用 `ListMaterialDocuments` 构建素材管理后台，利用 `Query` 和 `DocType` 进行筛选。
    *   如需修改元数据，调用 `UpdateMaterialDocument`；如需清理，调用 `DeleteMaterialById`。

具体接口的请求示例和错误码定义可参考 [ListMaterialDocuments - 获取素材列表](../../raw/_short/api-aimiaobi-2023-08-01-listmaterialdocuments-d2cab230af7fc017.md)，其中包含了详细的返回结构如 `FileAttr`（媒体文件属性，含时长、宽高、MIME 类型等）。

## 限制与注意事项

*   **URL 有效期**：`PublicUrl` 通常是临时生成的，具有时效性。如果需要长期访问，应使用 `Url` 字段指向的内部存储地址或通过 `FileKey` 自行处理 OSS 访问逻辑。
*   **图片处理**：对于 `DocType` 为 `image` 的素材，`TextContent` 字段通常为空，但返回结果中会包含 `ThumbnailInBase64` 以便快速预览。
*   **共享属性位运算**：在 `Get` 和 `List` 接口的返回中，`ShareAttr` 被描述为“按位存储”（第一位业务空间共享，第二位租户内共享，第三位系统范围共享），但在 `Save` 和 `Update` 的请求参数中，它被简化为整数 `0` 或 `1`。开发者在设置共享权限时需注意这一语义差异，避免误用高位标志。
*   **错误处理**：所有接口返回统一的结构体，务必检查 `Success` 字段。若为 `false`，请结合 `Code` 和 `Message` 进行排查，常见错误如 `DataNotExists`。

## 来源文档

- [妙笔-素材库](../../raw/_short/api-aimiaobi-2023-08-01-dir-wonderful-pen-materi-003bbdd8075e111b.md) · [官网](https://help.aliyun.com/zh/model-studio/api-aimiaobi-2023-08-01-dir-wonderful-pen-material-library)
- [SaveMaterialDocument - 保存素材](../../raw/_short/api-aimiaobi-2023-08-01-savematerialdocument-c9fe1c0e21a3e01f.md) · [官网](https://help.aliyun.com/zh/model-studio/api-aimiaobi-2023-08-01-savematerialdocument)
- [DeleteMaterialById - 删除素材](../../raw/_short/api-aimiaobi-2023-08-01-deletematerialbyid-ce963e1d0cf3a2f3.md) · [官网](https://help.aliyun.com/zh/model-studio/api-aimiaobi-2023-08-01-deletematerialbyid)
- [UpdateMaterialDocument - 更新素材](../../raw/_short/api-aimiaobi-2023-08-01-updatematerialdocument-a325206d60bcfb13.md) · [官网](https://help.aliyun.com/zh/model-studio/api-aimiaobi-2023-08-01-updatematerialdocument)
- [GetMaterialById - 获取素材](../../raw/_short/api-aimiaobi-2023-08-01-getmaterialbyid-22e7878700a6f08e.md) · [官网](https://help.aliyun.com/zh/model-studio/api-aimiaobi-2023-08-01-getmaterialbyid)
- [ListMaterialDocuments - 获取素材列表](../../raw/_short/api-aimiaobi-2023-08-01-listmaterialdocuments-d2cab230af7fc017.md) · [官网](https://help.aliyun.com/zh/model-studio/api-aimiaobi-2023-08-01-listmaterialdocuments)


