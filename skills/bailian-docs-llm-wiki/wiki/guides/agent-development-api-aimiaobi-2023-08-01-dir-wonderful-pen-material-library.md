# agent development api aimiaobi 2023 08 01 dir wonderful pen material library

妙笔素材库 API（AiMiaoBi 2023-08-01）提供对业务空间内素材文档的增删改查能力，是妙笔写作类 Agent 引用外部知识/素材的基础设施。本页汇总 [妙笔-素材库](../../raw/_short/api-aimiaobi-2023-08-01-dir-wonderful-pen-materi-003bbdd8075e111b.md) 目录下 5 个接口的参数、返回结构与调用注意事项，供开发者集成时快速查阅。

## 接口总览

| 接口 | 功能 | RAM Action | 访问级别 |
| --- | --- | --- | --- |
| SaveMaterialDocument | 保存素材 | `aimiaobi:SaveMaterialDocument` | create |
| UpdateMaterialDocument | 更新素材 | `aimiaobi:UpdateMaterialDocument` | update |
| DeleteMaterialById | 删除素材 | `aimiaobi:DeleteMaterialById` | delete |
| GetMaterialById | 获取单条素材详情 | `aimiaobi:GetMaterialById` | get |
| ListMaterialDocuments | 分页查询素材列表 | `aimiaobi:ListMaterialDocuments` | list |

所有接口均不支持资源级授权（资源类型为「全部资源」），无条件关键字与关联操作。RAM 策略中直接使用上表 Action 即可。

## 公共约定

- **AgentKey**：所有接口的必填参数，业务空间唯一标识，形如 `xxxx_p_beebot_public`。获取方式参见官方文档「获取 AccessKey、AppId 与 AgentKey」。
- **统一响应结构**：`Code`（状态码）、`Message`（错误说明）、`HttpStatusCode`、`RequestId`、`Success`（true/false）、`Data`（业务数据）。判断成功请以 `Success` 为准，不要仅看 HTTP 200。
- **调试**：可在 OpenAPI Explorer 直接运行各接口并自动生成 SDK 示例代码，例如 `https://api.aliyun.com/api/AiMiaoBi/2023-08-01/SaveMaterialDocument`。
- **错误码**：统一见 AiMiaoBi 2023-08-01 错误中心。

## 关键参数

### 写入类接口（Save / Update）

[SaveMaterialDocument - 保存素材](../../raw/_short/api-aimiaobi-2023-08-01-savematerialdocument-c9fe1c0e21a3e01f.md) 与 [UpdateMaterialDocument - 更新素材](../../raw/_short/api-aimiaobi-2023-08-01-updatematerialdocument-a325206d60bcfb13.md) 共享同一组素材字段：

| 参数 | 类型 | 必填 | 说明 |
| --- | --- | --- | --- |
| AgentKey | string | 是 | 业务空间标识 |
| Id | long | Update 必填 | 素材主键；Save 不需要 |
| DocType | string | 是 | `html` / `plainText` / `image` / `pdf` / `word` / `excel` / `csv` / `jsonLine` |
| Title / Author / Summary | string | 否 | 标题、作者、摘要 |
| PubTime | string | 否 | 发布时间，格式 `yyyy-MM-dd HH:mm:ss` |
| DocKeywords | array\<string\> | 否 | 分类标签 |
| Url | string | 否 | 素材内部存储 URL |
| ExternalUrl | string | 否 | 外部来源 URL，仅作记录 |
| SrcFrom | string | 否 | `UserUpload` / `IntellijSearch` / `HotViewPoint` |
| TextContent | string | 否 | 解析后的纯文本（图片类型为空） |
| HtmlContent | string | 否 | 带格式内容 |
| ShareAttr | integer | 否 | 0=个人私有，1=业务空间内共享 |
| BothSavePrivateAndShare | boolean | 否 | **仅 Save 支持**：同时写入私有库与共享库 |

返回值：Save 与 Update 的 `Data` 均为 `long`（素材 ID）。

### 读取类接口（Get / List / Delete）

- **GetMaterialById / DeleteMaterialById**：仅需 `AgentKey` + `Id`（long）。Get 返回完整素材对象（含 `CreateTime`、`UpdateTime`、`CreateUser`、`PublicUrl`、`ThumbnailInBase64` 等只读字段）；Delete 的 `Data` 为 `boolean`。
- **ListMaterialDocuments**：支持多维过滤与分页，详见 [ListMaterialDocuments - 获取素材列表](../../raw/_short/api-aimiaobi-2023-08-01-listmaterialdocuments-d2cab230af7fc017.md)：
  - 检索：`Query`（综合检索）、`Title`、`Content`（全文检索）、`Id`
  - 类型过滤：`DocType`（单值）或 `DocTypeList`（数组）
  - 标签：`Keywords`（数组）
  - 时间范围：`CreateTimeStart/End`、`UpdateTimeStart/End`，格式 `yyyy-MM-dd HH:mm:ss`
  - 共享属性：`ShareAttr`
  - `GeneratePublicUrl=true` 时为结果生成临时公开 URL
  - 分页：`Current`（页码）、`Size`（每页条数，默认 10）；响应含 `Total`
  - 列表项额外包含 `FileKey`（OSS 路径）与 `FileAttr`（`FileName`、`MimeType`、`FileLength`、`Duration`、`Width`、`Height`），可用于音视频/图片类素材展示

## 使用方式

典型集成流程：

1. 通过 `SaveMaterialDocument` 上传素材（指定 `DocType` 与内容字段），拿到返回的素材 `Id`。
2. 需要修改元信息或内容时调用 `UpdateMaterialDocument`（必须携带 `Id` 和 `DocType`）。
3. Agent 侧检索素材用 `ListMaterialDocuments`（组合 `Query`/`DocTypeList`/时间范围），取详情用 `GetMaterialById`。
4. 清理素材用 `DeleteMaterialById`。

建议先用 OpenAPI Explorer 验证参数组合，再生成对应语言 SDK 代码接入。

## 限制和注意事项

> **注意**：`DocType` 枚举在不同文档中不一致。写入/列表请求参数定义为 `html/plainText/image/pdf/word/excel/csv/jsonLine`，而 Get/List 的**返回字段描述**写的是 `pdf、word、url、image`。以请求参数的枚举为准，返回值中的 `url` 实际对应 `html` 类型的历史写法，解析时建议做兼容映射。

> **注意**：`SrcFrom` 同样存在大小写/命名不一致：请求参数为 `UserUpload/IntellijSearch/HotViewPoint`，返回字段描述为 `user_upload/search/viewpoint`。写入时使用驼峰枚举，读取时两种形式都可能出现。

> **注意**：`ShareAttr` 语义在读写两侧不同。写入接口仅定义 0（私有）/1（业务空间共享）两个取值；而 Get/List 返回描述称其为按位存储（第 1 位业务空间共享、第 2 位租户共享、第 3 位系统共享）。当前写入侧只应传 0 或 1，更高位的共享范围暂无对应写入参数。

其他要点：

- 所有接口的官方「正常返回示例」实际展示的是 `Code=DataNotExists`、`Success=false` 的失败样例，仅作参考结构，不代表成功响应。
- `PublicUrl` 是**临时**公开链接，不要持久化存储；`Url` 为内部长期存储地址（支持 http/file/ftp 协议），到期会被删除。
- `ExternalUrl` 仅作来源记录，服务端不会据此拉取内容；素材正文需通过 `TextContent`/`HtmlContent`/`Url` 提供。
- 图片类素材的 `TextContent` 为空，缩略图通过 `ThumbnailInBase64` 返回，注意响应体积。
- 时间字段统一使用 `yyyy-MM-dd HH:mm:ss`，无时区标注，按平台默认时区处理。

## 来源文档

- [妙笔-素材库](../../raw/_short/api-aimiaobi-2023-08-01-dir-wonderful-pen-materi-003bbdd8075e111b.md) · [官网](https://help.aliyun.com/zh/model-studio/api-aimiaobi-2023-08-01-dir-wonderful-pen-material-library)
- [DeleteMaterialById - 删除素材](../../raw/_short/api-aimiaobi-2023-08-01-deletematerialbyid-ce963e1d0cf3a2f3.md) · [官网](https://help.aliyun.com/zh/model-studio/api-aimiaobi-2023-08-01-deletematerialbyid)
- [UpdateMaterialDocument - 更新素材](../../raw/_short/api-aimiaobi-2023-08-01-updatematerialdocument-a325206d60bcfb13.md) · [官网](https://help.aliyun.com/zh/model-studio/api-aimiaobi-2023-08-01-updatematerialdocument)
- [GetMaterialById - 获取素材](../../raw/_short/api-aimiaobi-2023-08-01-getmaterialbyid-22e7878700a6f08e.md) · [官网](https://help.aliyun.com/zh/model-studio/api-aimiaobi-2023-08-01-getmaterialbyid)
- [ListMaterialDocuments - 获取素材列表](../../raw/_short/api-aimiaobi-2023-08-01-listmaterialdocuments-d2cab230af7fc017.md) · [官网](https://help.aliyun.com/zh/model-studio/api-aimiaobi-2023-08-01-listmaterialdocuments)
- [SaveMaterialDocument - 保存素材](../../raw/_short/api-aimiaobi-2023-08-01-savematerialdocument-c9fe1c0e21a3e01f.md) · [官网](https://help.aliyun.com/zh/model-studio/api-aimiaobi-2023-08-01-savematerialdocument)


