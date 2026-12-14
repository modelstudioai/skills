# agent development api aimiaobi 2023 08 01 dir wonderful pen material library

妙笔素材库 API 提供了一套完整的 CRUD 接口，用于管理 AI 写作场景下的文档、图片及多媒体素材。开发者可通过这些接口实现素材的保存、更新、查询、删除及列表检索，支持多种文档类型及共享属性配置，适用于构建个性化的内容生成 Agent。

## 核心功能与接口概览

该模块包含五个主要接口，覆盖了素材生命周期的关键操作：

*   **SaveMaterialDocument**：创建新素材，支持上传文本、网页、图片等多种格式。
*   **UpdateMaterialDocument**：修改已有素材的属性或内容。
*   **GetMaterialById**：根据 ID 获取单个素材的详细信息。
*   **ListMaterialDocuments**：分页查询素材列表，支持多条件筛选。
*   **DeleteMaterialById**：根据 ID 删除指定素材。

详细接口定义可参考 [妙笔-素材库](../../raw/_short/api-aimiaobi-2023-08-01-dir-wonderful-pen-materi-003bbdd8075e111b.md)。

## 关键参数说明

所有接口均需传入 `AgentKey`（业务空间唯一标识）作为基础鉴权参数。不同接口的特有参数如下：

### 1. 素材类型 (DocType)
在保存和更新时，`DocType` 为必填项。支持的类型包括：
*   `html`: 网页
*   `plainText`: 纯文本
*   `image`: 图片
*   `pdf`, `word`, `excel`, `csv`, `jsonLine`: 常见办公文档格式

> **注意**：在 [GetMaterialById - 获取素材](../../raw/_short/api-aimiaobi-2023-08-01-getmaterialbyid-22e7878700a6f08e.md) 的返回示例中，`DocType` 描述提及了 `url` 类型，但在 [SaveMaterialDocument - 保存素材](../../raw/_short/api-aimiaobi-2023-08-01-savematerialdocument-c9fe1c0e21a3e01f.md) 的请求参数枚举中未列出 `url`，建议以请求参数的枚举值为准，或使用 `html` 类型存储 URL 相关内容。

### 2. 共享属性 (ShareAttr)
控制素材在业务空间内的可见性：
*   `0`: 个人私有
*   `1`: 业务空间范围内共享

部分接口（如 Save）还支持 `BothSavePrivateAndShare` 布尔值，用于同时保存私有和共享副本。

### 3. 来源标识 (SrcFrom)
标记素材的来源渠道，便于后续统计或过滤：
*   `UserUpload`: 用户上传
*   `IntellijSearch`: 智搜结果
*   `HotViewPoint`: 热点视角

## 使用方式与最佳实践

### 保存与更新素材
调用 `SaveMaterialDocument` 时，需确保 `TextContent` 或 `HtmlContent` 至少有一项有值（图片类型除外）。对于非图片类型，`TextContent` 通常用于存储解析后的纯文本，以便模型读取；`HtmlContent` 则保留原始格式。

```json
{
  "AgentKey": "your_agent_key",
  "DocType": "plainText",
  "Title": "示例标题",
  "TextContent": "这是素材的具体内容...",
  "ShareAttr": 1,
  "SrcFrom": "UserUpload"
}
```

### 检索素材列表
`ListMaterialDocuments` 提供了丰富的筛选能力，适用于构建素材选择器 UI。常用参数包括：
*   `Query`: 对标题和内容进行综合模糊搜索。
*   `DocTypeList`: 按多种文件类型过滤。
*   `CreateTimeStart` / `CreateTimeEnd`: 时间范围筛选。
*   `Current` / `Size`: 分页控制。

若需要获取文件的临时公开访问链接，可在请求中设置 `GeneratePublicUrl: true`，响应中的 `PublicUrl` 字段将包含该链接。

### 删除素材
调用 `DeleteMaterialById` 仅需提供 `AgentKey` 和素材主键 `Id`。此操作不可逆，建议在应用层增加二次确认逻辑。

## 限制与注意事项

1.  **权限配置**：每个 API 对应独立的 RAM Action（如 `aimiaobi:SaveMaterialDocument`），请确保调用账号已授予相应权限。
2.  **ID 类型**：素材主键 `Id` 在所有接口中均为 `long` 类型，前端处理时需注意 JavaScript 大整数精度问题，建议以字符串形式传递或在后端转换。
3.  **错误处理**：所有接口返回结构统一，务必检查 `Success` 字段。若为 `false`，请结合 `Code` 和 `Message` 进行排查。常见错误码如 `DataNotExists` 表示素材 ID 无效。
4.  **调试工具**：阿里云 OpenAPI Explorer 支持在线调试并自动生成 SDK 代码，推荐在集成前通过 [DeleteMaterialById - 删除素材](../../raw/_short/api-aimiaobi-2023-08-01-deletematerialbyid-ce963e1d0cf3a2f3.md) 等页面的“调试”链接验证参数合法性。

## 来源文档

- [妙笔-素材库](../../raw/_short/api-aimiaobi-2023-08-01-dir-wonderful-pen-materi-003bbdd8075e111b.md) · [官网](https://help.aliyun.com/zh/model-studio/api-aimiaobi-2023-08-01-dir-wonderful-pen-material-library)
- [DeleteMaterialById - 删除素材](../../raw/_short/api-aimiaobi-2023-08-01-deletematerialbyid-ce963e1d0cf3a2f3.md) · [官网](https://help.aliyun.com/zh/model-studio/api-aimiaobi-2023-08-01-deletematerialbyid)
- [SaveMaterialDocument - 保存素材](../../raw/_short/api-aimiaobi-2023-08-01-savematerialdocument-c9fe1c0e21a3e01f.md) · [官网](https://help.aliyun.com/zh/model-studio/api-aimiaobi-2023-08-01-savematerialdocument)
- [UpdateMaterialDocument - 更新素材](../../raw/_short/api-aimiaobi-2023-08-01-updatematerialdocument-a325206d60bcfb13.md) · [官网](https://help.aliyun.com/zh/model-studio/api-aimiaobi-2023-08-01-updatematerialdocument)
- [GetMaterialById - 获取素材](../../raw/_short/api-aimiaobi-2023-08-01-getmaterialbyid-22e7878700a6f08e.md) · [官网](https://help.aliyun.com/zh/model-studio/api-aimiaobi-2023-08-01-getmaterialbyid)
- [ListMaterialDocuments - 获取素材列表](../../raw/_short/api-aimiaobi-2023-08-01-listmaterialdocuments-d2cab230af7fc017.md) · [官网](https://help.aliyun.com/zh/model-studio/api-aimiaobi-2023-08-01-listmaterialdocuments)


