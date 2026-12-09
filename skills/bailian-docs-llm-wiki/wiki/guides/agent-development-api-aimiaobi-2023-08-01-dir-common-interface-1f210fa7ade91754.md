# agent development api aimiaobi 2023 08 01 dir common interface 1f210fa7ade91754

本页面汇总 AiMiaoBi（妙笔）API `2023-08-01` 版本下「通用接口 - 文件上传下载」目录的接口能力，涵盖文件上传配置获取与临时访问 URL 生成两个核心操作。该组接口为妙笔平台中涉及文件处理的业务流程提供基础支撑，开发者可通过标准 OpenAPI 调用完成文件的上传、存储及临时链接分发。

## 接口总览

根据 [通用接口-文件上传下载](../../raw/_short/api-aimiaobi-2023-08-01-dir-common-interface-fil-0f15ad8e5f599077.md)，该目录包含以下两个接口：

| 接口名称 | 功能说明 | RAM Action |
|---|---|---|
| `GenerateUploadConfig` | 生成文件上传所需的 OSS 地址与临时鉴权凭证 | `aimiaobi:GenerateUploadConfig`（create） |
| `GenerateFileUrlByKey` | 根据文件 Key 生成临时可访问的公开 URL | `aimiaobi:GenerateFileUrlByKey`（get） |

两个接口均不支持资源级授权，RAM 策略中资源类型需设为 `*`（全部资源）。

## 关键参数

### GenerateUploadConfig

详细定义参见 [GenerateUploadConfig](../../raw/_short/api-aimiaobi-2023-08-01-generateuploadconfig-b7fff5389b2cbb66.md)。

**请求参数：**

| 参数 | 类型 | 必填 | 说明 |
|---|---|---|---|
| `AgentKey` | string | 是 | 业务空间唯一标识 |
| `FileName` | string | 否 | 文件名称，如 `test.docx` |
| `ParentDir` | string | 是 | 父目录，可选值见下表 |

`ParentDir` 枚举值：

| 值 | 用途 |
|---|---|
| `materialDocument` | 妙笔 - 素材库 |
| `datasetUpload` | 妙搜 - 数据集 |
| `intervenes` | 干预 |
| `temp` | 临时上传目录（周期释放） |

> **注意**：`ParentDir` 参数的示例值为 `dataset`，但枚举列表中并无此值，实际使用时应以枚举列表中的合法值为准。

**返回数据（Data 字段）：**

| 字段 | 类型 | 说明 |
|---|---|---|
| `FileKey` | string | 文件唯一标识，格式 `oss://default/<bucket>/<path>`，后续接口的入参 |
| `PostUrl` | string | OSS 上传地址，固定为 `https://aimiaobi-service-prod.oss-cn-beijing.aliyuncs.com/` |
| `FormDatas` | object | OSS 表单上传凭证，包含 `key`、`OSSAccessKeyId`、`Signature`、`policy`、`MaxSize` |

### GenerateFileUrlByKey

详细定义参见 [GenerateFileUrlByKey - 生成文件URL](../../raw/_short/api-aimiaobi-2023-08-01-generatefileurlbykey-9259e036b36e906e.md)。

**请求参数：**

| 参数 | 类型 | 必填 | 说明 |
|---|---|---|---|
| `AgentKey` | string | 是 | 业务空间唯一标识 |
| `FileKey` | string | 否 | 文件 Key，格式 `protocol://serverInstance/bucketPath/fileKey` |
| `FileName` | string | 否 | 文件名称 |

**返回数据：** `Data` 字段为生成的临时公开访问 URL（string 类型）。

## 使用方式

文件上传下载的完整流程分为三步：

### 第一步：获取上传配置

调用 `GenerateUploadConfig`，传入 `AgentKey` 和 `ParentDir`，获取 `PostUrl`、`FormDatas` 和 `FileKey`。

### 第二步：执行文件上传

使用返回的 `PostUrl` 和 `FormDatas` 中的凭证信息，以 **multipart/form-data** 表单方式向 OSS 发起 POST 请求。参考 [OSS 表单上传文档](https://help.aliyun.com/zh/oss/user-guide/form-upload)。

CURL 示例：

```bash
curl -X POST "${PostUrl}" \
  -F "key=${key}" \
  -F "OSSAccessKeyId=${OSSAccessKeyId}" \
  -F "Signature=${Signature}" \
  -F "policy=${policy}" \
  -F "file=@/path/to/local/file.docx"
```

> **注意**：此步骤为核心上传步骤，必须执行。仅调用 `GenerateUploadConfig` 不会完成文件上传，`FileKey` 在实际上传完成后才可用于后续接口。

### 第三步：生成访问 URL

上传完成后，使用第一步返回的 `FileKey` 调用 `GenerateFileUrlByKey`，获取临时可访问的公开 URL。该 URL 可直接用于前端展示或传递给其他业务接口。

## 限制和注意事项

1. **文件大小限制**：`FormDatas` 中返回的 `MaxSize` 字段指定了单次上传的最大字节数（示例值 `31457280`，即 30 MB），超出将被 OSS 拒绝。
2. **临时目录自动清理**：`ParentDir` 设为 `temp` 时，文件会被周期性释放，不适用于需要持久存储的场景。
3. **URL 时效性**：`GenerateFileUrlByKey` 生成的是临时 URL，非永久链接，具体有效期以接口返回为准。
4. **凭证时效性**：`GenerateUploadConfig` 返回的 OSS 签名凭证为临时凭证，应在获取后尽快完成上传，避免过期失效。
5. **调试工具**：两个接口均可通过 [OpenAPI Explorer](https://api.aliyun.com/api/AiMiaoBi/2023-08-01/GenerateFileUrlByKey) 在线调试，自动生成 SDK 代码示例。
6. **错误码**：统一参考 [AiMiaoBi 错误中心](https://api.aliyun.com/document/AiMiaoBi/2023-08-01/errorCode)。

## 来源文档

- [通用接口-文件上传下载](../../raw/_short/api-aimiaobi-2023-08-01-dir-common-interface-fil-0f15ad8e5f599077.md) · [官网](https://help.aliyun.com/zh/model-studio/api-aimiaobi-2023-08-01-dir-common-interface-file-upload-and-download)
- [GenerateFileUrlByKey - 生成文件URL](../../raw/_short/api-aimiaobi-2023-08-01-generatefileurlbykey-9259e036b36e906e.md) · [官网](https://help.aliyun.com/zh/model-studio/api-aimiaobi-2023-08-01-generatefileurlbykey)
- [GenerateUploadConfig](../../raw/_short/api-aimiaobi-2023-08-01-generateuploadconfig-b7fff5389b2cbb66.md) · [官网](https://help.aliyun.com/zh/model-studio/api-aimiaobi-2023-08-01-generateuploadconfig)


