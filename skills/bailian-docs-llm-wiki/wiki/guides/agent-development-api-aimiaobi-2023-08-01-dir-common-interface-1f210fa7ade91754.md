# agent development api aimiaobi 2023 08 01 dir common interface 1f210fa7ade91754

本页面汇总 AiMiaoBi（全妙）API `2023-08-01` 版本下「通用接口 - 文件上传下载」目录的接口能力，包含 `GenerateUploadConfig`（获取上传配置）与 `GenerateFileUrlByKey`（生成临时访问 URL）两个接口。开发者可通过这两个接口完成文件的上传、存储标识获取以及临时公开链接生成，是调用其他需要 `fileKey` 入参的业务接口的前置步骤。

## 接口概览

根据 [通用接口-文件上传下载](../../raw/_short/api-aimiaobi-2023-08-01-dir-common-interface-fil-0f15ad8e5f599077.md)，该目录下包含以下两个接口：

| 接口 | 作用 | RAM Action | 访问级别 |
| --- | --- | --- | --- |
| GenerateUploadConfig | 生成 OSS 表单上传所需的地址与临时鉴权凭证 | `aimiaobi:GenerateUploadConfig` | create |
| GenerateFileUrlByKey | 根据 fileKey 生成临时可访问的公开 URL | `aimiaobi:GenerateFileUrlByKey` | get |

两者均不支持资源级授权，RAM 策略中资源类型需写为 `*`（全部资源）。

## 标准使用流程

完整的文件接入链路分三步（详见 [GenerateUploadConfig](../../raw/_short/api-aimiaobi-2023-08-01-generateuploadconfig-b7fff5389b2cbb66.md)）：

1. **获取上传配置**：调用 `GenerateUploadConfig`，拿到 `PostUrl`、`FormDatas`（含 `key`、`OSSAccessKeyId`、`Signature`、`policy`）以及 `FileKey`。
2. **执行表单上传**：客户端使用上一步返回的凭证，向 `PostUrl` 发起 `multipart/form-data` POST 请求，将文件上传至妙笔自有 OSS。**此步骤必须执行**，否则 `FileKey` 不可用。
3. **后续业务调用**：将 `FileKey` 作为参数传入其他业务接口；如需对外分享或预览，调用 `GenerateFileUrlByKey` 换取临时公开 URL。

## 关键参数

### GenerateUploadConfig 请求参数

| 名称 | 类型 | 必填 | 说明 |
| --- | --- | --- | --- |
| AgentKey | string | 是 | 业务空间唯一标识 |
| FileName | string | 否 | 文件名称，如 `test.docx` |
| ParentDir | string | 是 | 父目录，枚举值见下表 |

`ParentDir` 可选值：

- `materialDocument`：妙笔 - 素材库
- `datasetUpload`：妙搜 - 数据集
- `intervenes`：干预
- `temp`：临时上传目录（周期释放）

> **注意**：原始文档中 `ParentDir` 的示例值为 `dataset`，但枚举列表中并无该值，实际取值应以上述四个枚举为准（例如数据集场景应传 `datasetUpload`）。

### GenerateUploadConfig 返回字段

- `Data.PostUrl`：固定的妙笔 OSS 域名 `https://aimiaobi-service-prod.oss-cn-beijing.aliyuncs.com/`
- `Data.FileKey`：文件唯一标识，格式 `oss://default/<bucket>/aimiaobi/<date>/<timestamp>/<filename>`
- `Data.FormDatas`：OSS 表单上传凭证对象，包含 `OSSAccessKeyId`、`Signature`、`policy`、`key`、`MaxSize`（示例值 `31457280`，即 30 MiB）

### GenerateFileUrlByKey 请求参数

参见 [GenerateFileUrlByKey - 生成文件URL](../../raw/_short/api-aimiaobi-2023-08-01-generatefileurlbykey-9259e036b36e906e.md)。

| 名称 | 类型 | 必填 | 说明 |
| --- | --- | --- | --- |
| AgentKey | string | 是 | 业务空间唯一标识 |
| FileKey | string | 否 | 文件 key，格式 `protocol://serverInstance/bucketPath/fileKey` |
| FileName | string | 否 | 文件名称 |

返回体 `Data` 字段为字符串类型的临时公开 URL。

> **注意**：`FileKey` 与 `FileName` 在文档中标注为「否」（非必填），但接口语义上至少需要提供 `FileKey` 才能定位文件，建议调用时始终传入 `FileKey`。该接口曾于 2024-03-04 发生入参变更，历史 SDK 使用者请核对最新参数定义。

## 上传示例

拿到 `PostUrl` 与 `FormDatas` 后，通过表单方式上传（参考 OSS 表单上传规范）：

```bash
curl -X POST --location "${PostUrl}" \
    -H "Content-Type: multipart/form-data; boundary=WebKitFormBoundarykFF1FqdGZn2nxzfb" \
    -F "key=${key};type=*/*" \
    -F "OSSAccessKeyId=${OSSAccessKeyId}" \
    -F "Signature=${Signature}" \
    -F "policy=${policy};type=*/*" \
    -F "file=@/path/to/xxx.txt;filename=xxx.txt;type=text/plain"
```

生产环境建议使用代码方式构造表单请求，而非直接拼接 CURL。

## 通用返回结构

两个接口均采用 `PlainResult` 包装：

| 字段 | 类型 | 说明 |
| --- | --- | --- |
| Code | string | 业务状态码，成功为 `successful` |
| Data | string / object | 业务数据（URL 字符串或上传配置对象） |
| HttpStatusCode | integer | HTTP 状态码 |
| Message | string | 错误说明 |
| RequestId | string | 请求唯一标识，排查问题时提供 |
| Success | boolean | 是否成功 |

## 限制与注意事项

- **上传步骤不可省略**：仅调用 `GenerateUploadConfig` 不会真正上传文件，必须完成第二步表单 POST，`FileKey` 才能在后续接口中生效。
- **文件大小限制**：`FormDatas.MaxSize` 由服务端下发（示例 30 MiB），实际以上传凭证中的值为准，超限会被 OSS 拒绝。
- **临时目录生命周期**：`ParentDir=temp` 下的文件会被周期性释放，不适合长期存储；持久化场景请使用 `materialDocument` 或 `datasetUpload`。
- **URL 时效性**：`GenerateFileUrlByKey` 返回的是**临时**公开 URL，不应作为永久链接缓存或分发。
- **调试入口**：可在 OpenAPI Explorer 直接调试并生成 SDK 代码，避免手工计算签名。
- **错误码**：统一查阅 AiMiaoBi 2023-08-01 错误中心。

## 来源文档

- [通用接口-文件上传下载](../../raw/_short/api-aimiaobi-2023-08-01-dir-common-interface-fil-0f15ad8e5f599077.md) · [官网](https://help.aliyun.com/zh/model-studio/api-aimiaobi-2023-08-01-dir-common-interface-file-upload-and-download)
- [GenerateFileUrlByKey - 生成文件URL](../../raw/_short/api-aimiaobi-2023-08-01-generatefileurlbykey-9259e036b36e906e.md) · [官网](https://help.aliyun.com/zh/model-studio/api-aimiaobi-2023-08-01-generatefileurlbykey)
- [GenerateUploadConfig](../../raw/_short/api-aimiaobi-2023-08-01-generateuploadconfig-b7fff5389b2cbb66.md) · [官网](https://help.aliyun.com/zh/model-studio/api-aimiaobi-2023-08-01-generateuploadconfig)


