# agent development api aimiaobi 2023 08 01 dir common interface 1f210fa7ade91754

本页汇总 AI 妙笔（AiMiaoBi）OpenAPI `2023-08-01` 版本中「通用接口 - 文件上传下载」目录下的两个接口：`GenerateUploadConfig`（获取上传地址与临时凭证）和 `GenerateFileUrlByKey`（根据文件 key 生成临时可访问 URL）。二者配合使用，构成妙笔各类业务接口（素材库、数据集、干预等）的文件输入前置流程。目录结构见 [通用接口-文件上传下载](../../raw/_short/api-aimiaobi-2023-08-01-dir-common-interface-fil-0f15ad8e5f599077.md)。

## 接口清单

| 接口 | 作用 | RAM Action | 访问级别 |
| --- | --- | --- | --- |
| `GenerateUploadConfig` | 生成文件上传配置（PostUrl + OSS 表单凭证 + FileKey） | `aimiaobi:GenerateUploadConfig` | create |
| `GenerateFileUrlByKey` | 由 FileKey 生成临时可公开访问的 URL | `aimiaobi:GenerateFileUrlByKey` | get |

两个接口均为「全部资源」级授权（资源写 `*`），无条件关键字、无关联操作。可在 OpenAPI Explorer 中直接调试并生成 SDK 示例代码。

## 标准使用流程

按 [GenerateUploadConfig](../../raw/_short/api-aimiaobi-2023-08-01-generateuploadconfig-b7fff5389b2cbb66.md) 的说明，完整链路分三步，**第 2 步不可省略**：

1. 调用 `GenerateUploadConfig`，拿到 `PostUrl`（妙笔内部 OSS 地址）、`FormDatas`（`key`、`OSSAccessKeyId`、`Signature`、`policy`）以及 `FileKey`。
2. 客户端用 `PostUrl` + `FormDatas` 以 **OSS 表单上传（PostObject）** 方式把文件真正写入 OSS。
3. 用返回的 `FileKey` 调用后续需要文件入参的业务接口，例如 `GenerateFileUrlByKey` 换取可访问 URL。

> **注意**：只调用 `GenerateUploadConfig` 并不会上传任何文件。未执行第 2 步时，`FileKey` 在后续接口中不可用。

### 表单上传示例（cURL）

```bash
curl -X POST --location "${PostUrl}" \
    -H "Content-Type: multipart/form-data; boundary=WebKitFormBoundarykFF1FqdGZn2nxzfb" \
    -F "key=${key};type=*/*" \
    -F "OSSAccessKeyId=YOUR_ACCESS_KEY_ID" \
    -F "Signature=YOUR_SIGNATURE" \
    -F "policy=${policy};type=*/*" \
    -F "file=@/path/to/xxx.text;filename=xxx.text;type=text/plain"
```

生产集成建议用代码方式发起表单上传（参考 OSS「表单上传」文档），`file` 字段必须放在表单最后。

## 关键参数

### GenerateUploadConfig 请求参数

| 名称 | 类型 | 必填 | 说明 |
| --- | --- | --- | --- |
| `AgentKey` | string | 是 | 业务空间唯一标识，如 `xxxxx_p_efm` |
| `ParentDir` | string | 是 | 父目录：`materialDocument`（妙笔-素材库）、`datasetUpload`（妙搜-数据集）、`intervenes`（干预）、`temp`（临时目录，周期释放） |
| `FileName` | string | 否 | 文件名称，如 `test.docx` |

> **注意**：原文 `ParentDir` 的示例值写作 `dataset`，与枚举列表中的 `datasetUpload` 不一致，疑为过时示例。请以枚举取值为准。

### GenerateUploadConfig 返回结构

外层为 `PlainResult`：`Code`、`Message`、`HttpStatusCode`、`RequestId`、`Success`，业务数据在 `Data` 中：

- `Data.FileKey`：文件唯一标识，格式 `protocol://serverInstance/bucketPath/fileKey`，例如 `oss://default/oss-bucket-name/aimiaobi/2021-07-01/1625126400000/1.docx`。
- `Data.PostUrl`：上传地址，固定为 `https://aimiaobi-service-prod.oss-cn-beijing.aliyuncs.com/`。
- `Data.FormDatas`：OSS 临时鉴权信息，含 `OSSAccessKeyId`、`Signature`、`policy`、`key`，以及 `MaxSize`（示例值 `31457280`，即 30 MB）。

### GenerateFileUrlByKey 参数

请求（见 [GenerateFileUrlByKey - 生成文件URL](../../raw/_short/api-aimiaobi-2023-08-01-generatefileurlbykey-9259e036b36e906e.md)）：

| 名称 | 类型 | 必填 | 说明 |
| --- | --- | --- | --- |
| `AgentKey` | string | 是 | 业务空间唯一标识 |
| `FileKey` | string | 否 | 文件 key，来自 `GenerateUploadConfig` 返回的 `Data.FileKey` |
| `FileName` | string | 否 | 文件名称 |

返回同样是 `PlainResult`，其中 `Data` 为 string 类型的临时 URL，例如 `https://www.example.com/a.txt`。

```json
{
  "Code": "successful",
  "Data": "https://www.example.com/a.txt",
  "HttpStatusCode": 200,
  "Message": "successful",
  "RequestId": "1813ceee-7fe5-41b4-87e5-982a4d18cca5",
  "Success": true
}
```

> **注意**：文档把 `FileKey`、`FileName` 标为「否」（非必填），但缺少 `FileKey` 无法定位文件，实际调用应始终传入。该接口在 2024-03-04 有过入参变更，若使用旧 SDK 请核对参数定义。

## 限制与注意事项

- **上传大小**：`FormDatas.MaxSize` 示例为 31457280 字节（30 MB），由 policy 约束，超限会被 OSS 拒绝；实际限额以接口返回的 policy 为准。
- **凭证时效**：`OSSAccessKeyId`/`Signature`/`policy` 为临时凭证，获取后应尽快完成上传，过期需重新调用 `GenerateUploadConfig`。
- **URL 时效**：`GenerateFileUrlByKey` 返回的是**临时**公开 URL，不要长期缓存或写入静态配置；需要时重新生成。
- **目录选择**：`temp` 目录会被周期性释放，仅适合中转文件；需要长期保留的素材/数据集请使用 `materialDocument`、`datasetUpload`。
- **FileKey 语义**：`FileKey` 是内部标识（`oss://...`），可直接传给妙笔业务接口，但**不是**浏览器可访问的 HTTP 地址，外部访问必须经 `GenerateFileUrlByKey` 转换。
- **域名固定**：`PostUrl` 为妙笔自有 OSS 域名（北京 region），不要替换为自有 bucket 地址，否则签名校验失败。
- **错误处理**：先判断 `Success`/`Code`（成功为 `successful`），失败时结合 `RequestId` 查阅 AiMiaoBi `2023-08-01` 错误中心。

## 来源文档

- [通用接口-文件上传下载](../../raw/_short/api-aimiaobi-2023-08-01-dir-common-interface-fil-0f15ad8e5f599077.md) · [官网](https://help.aliyun.com/zh/model-studio/api-aimiaobi-2023-08-01-dir-common-interface-file-upload-and-download)
- [GenerateFileUrlByKey - 生成文件URL](../../raw/_short/api-aimiaobi-2023-08-01-generatefileurlbykey-9259e036b36e906e.md) · [官网](https://help.aliyun.com/zh/model-studio/api-aimiaobi-2023-08-01-generatefileurlbykey)
- [GenerateUploadConfig](../../raw/_short/api-aimiaobi-2023-08-01-generateuploadconfig-b7fff5389b2cbb66.md) · [官网](https://help.aliyun.com/zh/model-studio/api-aimiaobi-2023-08-01-generateuploadconfig)


