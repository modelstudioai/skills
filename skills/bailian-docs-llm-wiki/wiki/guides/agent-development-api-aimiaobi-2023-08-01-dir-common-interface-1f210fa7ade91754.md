# agent development api aimiaobi 2023 08 01 dir common interface 1f210fa7ade91754

本文档介绍了百炼平台“全妙”解决方案中 Agent 开发相关的通用文件接口，主要涵盖文件的上传配置获取与临时访问 URL 生成。开发者可通过这些接口实现本地文件至云端 OSS 的标准化上传流程，并获取用于后续业务调用的文件标识或公开链接。

### 核心功能与使用流程

该模块包含两个关键 API，通常配合使用以完成文件的生命周期管理：

1.  **GenerateUploadConfig**：获取文件上传所需的临时凭证和地址。
2.  **GenerateFileUrlByKey**：根据已上传文件的 Key 生成可公开访问的临时 URL。

#### 1. GenerateUploadConfig - 生成上传配置

此接口用于初始化文件上传过程。调用后返回 OSS 表单上传所需的鉴权信息（如 `PostUrl`、`FormDatas`）以及文件的唯一标识 `FileKey`。

*   **参考文档**：[GenerateUploadConfig](../../raw/_short/api-aimiaobi-2023-08-01-generateuploadconfig-b7fff5389b2cbb66.md)

**关键请求参数：**

| 名称 | 类型 | 必填 | 描述 |
| :--- | :--- | :--- | :--- |
| `AgentKey` | string | 是 | 业务空间唯一标识。 |
| `ParentDir` | string | 是 | 父目录类型，决定文件存储路径及生命周期：<br>- `materialDocument`: 妙笔-素材库<br>- `datasetUpload`: 妙搜-数据集<br>- `intervenes`: 干预数据<br>- `temp`: 临时上传目录（定期释放） |
| `FileName` | string | 否 | 文件名称。 |

**响应处理与上传步骤：**

1.  解析响应中的 `Data.PostUrl` 和 `Data.FormDatas`。
2.  客户端使用 `multipart/form-data` 格式向 `PostUrl` 发起 POST 请求，携带 `FormDatas` 中的鉴权字段（`key`, `OSSAccessKeyId`, `Signature`, `policy`）及文件内容。
3.  上传成功后，保存响应中的 `Data.FileKey`，该值将作为后续接口的输入。

> **注意**：
> 在 [GenerateUploadConfig](../../raw/_short/api-aimiaobi-2023-08-01-generateuploadconfig-b7fff5389b2cbb66.md) 文档中，示例 CURL 命令展示了手动上传的方式。但在实际 SDK 集成中，建议直接使用代码逻辑构造表单上传，而非依赖简单的 CURL 示例，以确保兼容性和安全性。此外，`PostUrl` 固定为妙笔内部 OSS 域名，请勿硬编码其他地址。

#### 2. GenerateFileUrlByKey - 生成文件 URL

当文件通过上述流程上传完成后，若需在前端展示或供外部服务访问，可调用此接口生成临时的公开访问 URL。

*   **参考文档**：[GenerateFileUrlByKey - 生成文件URL](../../raw/_short/api-aimiaobi-2023-08-01-generatefileurlbykey-9259e036b36e906e.md)

**关键请求参数：**

| 名称 | 类型 | 必填 | 描述 |
| :--- | :--- | :--- | :--- |
| `AgentKey` | string | 是 | 业务空间唯一标识。 |
| `FileKey` | string | 否 | 文件 Key，格式通常为 `oss://...`。若未提供，可能需结合 `FileName` 或其他上下文确定目标文件。 |
| `FileName` | string | 否 | 文件名称。 |

**返回值说明：**
成功调用后，`Data` 字段将返回一个 HTTPS 格式的临时 URL，可直接用于浏览器访问或嵌入页面。

### RAM 权限配置

调用上述接口需要在阿里云 RAM 策略中授予相应的 Action 权限：

*   **GenerateUploadConfig**: `aimiaobi:GenerateUploadConfig` (访问级别: create)
*   **GenerateFileUrlByKey**: `aimiaobi:GenerateFileUrlByKey` (访问级别: get)

两者均支持对全部资源 (`*`) 进行授权，无特定的条件关键字限制。

### 限制与注意事项

1.  **文件生命周期**：选择 `ParentDir=temp` 时，文件会被定期清理，仅适用于短期调试或临时传输；长期存储请使用 `materialDocument` 或 `datasetUpload`。
2.  **URL 时效性**：`GenerateFileUrlByKey` 生成的 URL 为临时性质，不建议将其持久化存储在数据库中，应在需要时动态获取。
3.  **接口变更历史**：根据 [GenerateFileUrlByKey - 生成文件URL](../../raw/_short/api-aimiaobi-2023-08-01-generatefileurlbykey-9259e036b36e906e.md) 的记录，该接口入参曾在 2024-03-04 发生变更。请确保使用的 SDK 版本或 API 调用方式符合最新规范，避免因参数废弃导致调用失败。

## 来源文档

- [通用接口-文件上传下载](../../raw/_short/api-aimiaobi-2023-08-01-dir-common-interface-fil-0f15ad8e5f599077.md) · [官网](https://help.aliyun.com/zh/model-studio/api-aimiaobi-2023-08-01-dir-common-interface-file-upload-and-download)
- [GenerateFileUrlByKey - 生成文件URL](../../raw/_short/api-aimiaobi-2023-08-01-generatefileurlbykey-9259e036b36e906e.md) · [官网](https://help.aliyun.com/zh/model-studio/api-aimiaobi-2023-08-01-generatefileurlbykey)
- [GenerateUploadConfig](../../raw/_short/api-aimiaobi-2023-08-01-generateuploadconfig-b7fff5389b2cbb66.md) · [官网](https://help.aliyun.com/zh/model-studio/api-aimiaobi-2023-08-01-generateuploadconfig)


