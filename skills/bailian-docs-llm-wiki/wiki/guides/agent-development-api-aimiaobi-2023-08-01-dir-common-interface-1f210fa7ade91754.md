# agent development api aimiaobi 2023 08 01 dir common interface 1f210fa7ade91754

本页汇总 AI 妙笔（AiMiaoBi）OpenAPI `2023-08-01` 版本中「通用接口 - 文件上传下载」目录下的两个接口：`GenerateUploadConfig`（获取上传地址与临时凭证）和 `GenerateFileUrlByKey`（用文件标识换取临时可访问 URL）。二者配合构成妙笔/妙搜业务中文件进出系统的标准链路：先取凭证 → 客户端表单上传到 OSS → 用 `FileKey` 调用后续业务接口或生成下载链接。目录结构见 [通用接口-文件上传下载](../../raw/_short/api-aimiaobi-2023-08-01-dir-common-interface-fil-0f15ad8e5f599077.md)。

## 接口清单与能力

| 接口 | 作用 | RAM Action | 访问级别 |
| --- | --- | --- | --- |
| `GenerateUploadConfig` | 返回 OSS `PostUrl`、表单临时鉴权信息（`key`/`OSSAccessKeyId`/`Signature`/`policy`）及文件唯一标识 `FileKey` | `aimiaobi:GenerateUploadConfig` | create（写入） |
| `GenerateFileUrlByKey` | 根据 `FileKey` 生成临时可公开访问的 URL | `aimiaobi:GenerateFileUrlByKey` | get（读取） |

两个接口均**不支持资源级授权**，资源类型为「全部资源」（`*`），无条件关键字与关联操作。可在 OpenAPI Explorer 中直接调试并自动生成 SDK 示例代码。

## 关键参数

### GenerateUploadConfig

请求参数（详见 [GenerateUploadConfig](../../raw/_short/api-aimiaobi-2023-08-01-generateuploadconfig-b7fff5389b2cbb66.md)）：

| 名称 | 类型 | 必填 | 说明 |
| --- | --- | --- | --- |
| `AgentKey` | string | 是 | 业务空间唯一标识，示例 `xxxxx_p_efm` |
| `ParentDir` | string | 是 | 上传父目录，取值：`materialDocument`（妙笔-素材库）、`datasetUpload`（妙搜-数据集）、`intervenes`（干预）、`temp`（临时目录，周期释放） |
| `FileName` | string | 否 | 文件名称，如 `test.docx` |

返回 `Data` 结构：

- `FileKey`：文件唯一标识，形如 `oss://default/oss-bucket-name/aimiaobi/2021-07-01/1625126400000/1.docx`，可直接作为文件入参传给全妙其他接口。
- `FormDatas`：OSS 表单上传凭证对象，包含 `OSSAccessKeyId`、`Signature`、`policy`、`key`，以及 `MaxSize`（示例值 `31457280`，即 30 MB）。
- `PostUrl`：妙笔自有 OSS 域名，固定为 `https://aimiaobi-service-prod.oss-cn-beijing.aliyuncs.com/`。

外层为统一的 `PlainResult`：`Code`、`Message`、`HttpStatusCode`、`RequestId`、`Success`。

> **注意**：`ParentDir` 的示例值写的是 `dataset`，但枚举说明中妙搜数据集对应的取值是 `datasetUpload`。以枚举列表为准，示例值疑为旧版遗留。

### GenerateFileUrlByKey

| 名称 | 类型 | 必填 | 说明 |
| --- | --- | --- | --- |
| `AgentKey` | string | 是 | 业务空间唯一标识 |
| `FileKey` | string | 否 | 文件 key，格式 `protocol://serverInstance/bucketPath/fileKey` |
| `FileName` | string | 否 | 文件名称 |

返回 `Data` 为 string 类型的临时 URL（如 `https://www.example.com/a.txt`），其余字段与 `PlainResult` 一致。参数与返回定义见 [GenerateFileUrlByKey - 生成文件URL](../../raw/_short/api-aimiaobi-2023-08-01-generatefileurlbykey-9259e036b36e906e.md)。

> **注意**：文档将 `FileKey` 标为「非必填」，但该接口的语义完全依赖 `FileKey` 定位文件，实际调用应始终传入。该接口在 2024-03-04 有过入参变更，接入前建议核对 OpenAPI 元数据的最新版本。

## 使用方式

标准三步流程：

1. **取配置**：调用 `GenerateUploadConfig`，传入 `AgentKey` 与 `ParentDir`（可选 `FileName`），拿到 `PostUrl`、`FormDatas`、`FileKey`。
2. **上传文件**：客户端用 `PostUrl` + `FormDatas` 中的 `key`、`OSSAccessKeyId`、`Signature`、`policy` 以 `multipart/form-data` 表单方式 POST 到 OSS（参考 OSS 表单上传规范）。**此步骤必须执行**，否则 `FileKey` 不可用。
3. **使用文件**：上传完成后，用 `FileKey` 调用其他带 `fileKey` 的业务接口；需要外部可访问链接时调用 `GenerateFileUrlByKey`。

第 2 步的 cURL 示例（生产环境建议用代码/SDK 构造表单）：

```bash
curl -X POST --location "${PostUrl}" \
    -H "Content-Type: multipart/form-data; boundary=WebKitFormBoundarykFF1FqdGZn2nxzfb" \
    -F "key=${key};type=*/*" \
    -F "OSSAccessKeyId=YOUR_ACCESS_KEY_ID" \
    -F "Signature=YOUR_SIGNATURE" \
    -F "policy=${policy};type=*/*" \
    -F "file=@/path/to/xxx.text;filename=xxx.text;type=text/plain"
```

`GenerateUploadConfig` 正常返回示例：

```json
{
  "Code": "successful",
  "Data": {
    "FileKey": "oss://default/oss-bucket-name/aimiaobi/2021-07-01/1625126400000/1.docx",
    "FormDatas": { "key": "" },
    "PostUrl": "https://aimiaobi-service-prod.oss-cn-beijing.aliyuncs.com/"
  },
  "HttpStatusCode": 200,
  "Message": "successful",
  "RequestId": "1813ceee-7fe5-41b4-87e5-982a4d18cca5",
  "Success": true
}
```

## 限制和注意事项

- **必须完成真实上传**：仅调用 `GenerateUploadConfig` 不会写入任何文件，跳过表单上传会导致后续接口找不到文件。
- **凭证与大小限制**：`FormDatas` 为临时鉴权信息，具有时效性，应获取后尽快上传；`policy` 中的 `MaxSize`（示例 30 MB）为单文件大小上限，超限会被 OSS 拒绝。
- **目录语义**：`temp` 目录为周期释放的临时空间，不可用于需要长期留存的素材；素材库、数据集、干预分别使用 `materialDocument`、`datasetUpload`、`intervenes`。
- **URL 时效性**：`GenerateFileUrlByKey` 返回的是**临时**公开 URL，不要持久化存储或作为长期外链分发，需要时重新生成。
- **域名固定**：`PostUrl` 为妙笔自有 OSS（北京 region）固定域名，不要替换为自有 bucket 地址，否则签名校验失败。
- **权限**：RAM 用户/角色需分别授予 `aimiaobi:GenerateUploadConfig` 与 `aimiaobi:GenerateFileUrlByKey`，两者均为全部资源级授权。
- **错误排查**：统一通过 `Success`/`Code`/`Message` 判断结果，保留 `RequestId` 便于定位；完整错误码见 AiMiaoBi `2023-08-01` 错误中心。

## 来源文档

- [通用接口-文件上传下载](../../raw/_short/api-aimiaobi-2023-08-01-dir-common-interface-fil-0f15ad8e5f599077.md) · [官网](https://help.aliyun.com/zh/model-studio/api-aimiaobi-2023-08-01-dir-common-interface-file-upload-and-download)
- [GenerateUploadConfig](../../raw/_short/api-aimiaobi-2023-08-01-generateuploadconfig-b7fff5389b2cbb66.md) · [官网](https://help.aliyun.com/zh/model-studio/api-aimiaobi-2023-08-01-generateuploadconfig)
- [GenerateFileUrlByKey - 生成文件URL](../../raw/_short/api-aimiaobi-2023-08-01-generatefileurlbykey-9259e036b36e906e.md) · [官网](https://help.aliyun.com/zh/model-studio/api-aimiaobi-2023-08-01-generatefileurlbykey)


