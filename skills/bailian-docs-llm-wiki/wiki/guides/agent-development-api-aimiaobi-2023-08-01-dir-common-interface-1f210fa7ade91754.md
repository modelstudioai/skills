# agent development api aimiaobi 2023 08 01 dir common interface 1f210fa7ade91754

本页汇总 AiMiaoBi（妙笔）`2023-08-01` 版本 OpenAPI 中「通用接口 - 文件上传下载」目录下的接口，用于把本地文件送入妙笔的托管 OSS，并换取可临时公开访问的 URL。该目录当前包含两个接口：`GenerateUploadConfig`（获取上传地址与临时凭证）和 `GenerateFileUrlByKey`（按 fileKey 生成临时访问 URL），二者配合构成完整的文件接入链路。接口清单见 [通用接口-文件上传下载](../../raw/_short/api-aimiaobi-2023-08-01-dir-common-interface-fil-0f15ad8e5f599077.md)。

## 接口一览

| 接口 | 作用 | RAM Action | 访问级别 |
| --- | --- | --- | --- |
| `GenerateUploadConfig` | 返回 PostUrl、OSS 表单上传临时凭证、fileKey | `aimiaobi:GenerateUploadConfig` | create |
| `GenerateFileUrlByKey` | 由 fileKey 生成临时可公开访问的 URL | `aimiaobi:GenerateFileUrlByKey` | get |

两个接口均为「全部资源」级授权（资源写 `*`），无条件关键字、无关联操作。

> **注意**：原文授权表中访问级别取值为 `get` / `create`，与同页说明的「写入（Write）、读取（Read）、列出（List）」口径不一致。编写 RAM 策略时以 `Action` 名称为准，不要依赖访问级别字段做推断。

## 关键参数

### GenerateUploadConfig 请求参数

| 名称 | 类型 | 必填 | 说明 |
| --- | --- | --- | --- |
| AgentKey | string | 是 | 业务空间唯一标识，如 `xxxxx_p_efm` |
| ParentDir | string | 是 | 父目录：`materialDocument`（妙笔-素材库）、`datasetUpload`（妙搜-数据集）、`intervenes`（干预）、`temp`（临时目录，周期释放） |
| FileName | string | 否 | 文件名称，如 `test.docx` |

> **注意**：[GenerateUploadConfig](../../raw/_short/api-aimiaobi-2023-08-01-generateuploadconfig-b7fff5389b2cbb66.md) 中 `ParentDir` 的示例值写作 `dataset`，不在其枚举列表内。实际调用请使用枚举值（数据集场景用 `datasetUpload`）。

### GenerateUploadConfig 返回数据（Data）

| 字段 | 说明 |
| --- | --- |
| PostUrl | 妙笔自有 OSS 上传地址，固定为 `https://aimiaobi-service-prod.oss-cn-beijing.aliyuncs.com/` |
| FormDatas | OSS 表单上传凭证：`key`、`OSSAccessKeyId`、`Signature`、`policy`、`MaxSize`（示例为 31457280，即 30 MB） |
| FileKey | 文件唯一标识，形如 `oss://default/oss-bucket-name/aimiaobi/2021-07-01/1625126400000/1.docx`，供后续接口使用 |

外层为统一的 `PlainResult` 结构：`Code`、`Data`、`HttpStatusCode`、`Message`、`RequestId`、`Success`。

### GenerateFileUrlByKey 参数

请求：`AgentKey`（string，必填）、`FileKey`（string，格式 `protocol://serverInstance/bucketPath/fileKey`）、`FileName`（string，可选）。
返回：`Data` 为字符串形式的临时公开 URL，例如 `https://www.example.com/a.txt`。

> **注意**：[GenerateFileUrlByKey - 生成文件URL](../../raw/_short/api-aimiaobi-2023-08-01-generatefileurlbykey-9259e036b36e906e.md) 的参数表把 `FileKey` 标为「否」（非必填），但不传 fileKey 无法定位目标文件，工程上应按必填处理。该接口在 2024-03-04 有过入参变更，集成前建议以 OpenAPI 元数据/Explorer 的最新定义为准。

## 使用方式

标准三步链路（详见 [GenerateUploadConfig](../../raw/_short/api-aimiaobi-2023-08-01-generateuploadconfig-b7fff5389b2cbb66.md) 的接口说明）：

1. 调用 `GenerateUploadConfig`，取得 `PostUrl`、`FormDatas`、`FileKey`。
2. 客户端用 `PostUrl` + `FormDatas` 向 OSS 发起 **表单上传（PostObject）**。此步骤必须执行，否则 fileKey 只是空占位，后续接口不可用。
3. 用 `FileKey` 调用 `GenerateFileUrlByKey` 或其他带 fileKey 的业务接口。

上传响应示例：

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

表单上传的 curl 参考（生产环境建议用 SDK 代码方式构造 multipart 请求）：

```bash
curl -X POST --location "${PostUrl}" \
    -H "Content-Type: multipart/form-data; boundary=WebKitFormBoundarykFF1FqdGZn2nxzfb" \
    -F "key=${key};type=*/*" \
    -F "OSSAccessKeyId=YOUR_ACCESS_KEY_ID" \
    -F "Signature=YOUR_SIGNATURE" \
    -F "policy=${policy};type=*/*" \
    -F "file=@/path/to/xxx.text;filename=xxx.text;type=text/plain"
```

表单字段顺序需保证 `file` 位于最后，`key`/`policy`/`Signature`/`OSSAccessKeyId` 原样透传，不要自行改写。上传语义参考 OSS 表单上传文档。

调试可直接在 OpenAPI Explorer 运行 `AiMiaoBi/2023-08-01/GenerateFileUrlByKey`、`GenerateUploadConfig`，免去手工签名并生成 SDK 示例。

## 限制与注意事项

- **必须完成真实上传**：`GenerateUploadConfig` 只发凭证，不搬运文件；跳过第 2 步会导致 fileKey 无效。
- **凭证与 URL 均为临时**：`FormDatas` 是 OSS 临时鉴权，`GenerateFileUrlByKey` 返回的是临时公开 URL，不要持久化缓存或作为长期外链分发；原文未给出具体有效期，需按过期重新获取的方式设计。
- **大小限制**：以返回的 `FormDatas.MaxSize` 为准（示例 30 MB），超限会被 OSS 拒绝。
- **目录语义**：`temp` 目录会周期性释放文件，长期素材请落 `materialDocument` 或 `datasetUpload`。
- **地域固定**：PostUrl 固定指向 `oss-cn-beijing`，跨地域上传需考虑网络耗时。
- **AgentKey 必传**：两个接口都以业务空间隔离数据，fileKey 与 AgentKey 需属于同一业务空间。
- **错误处理**：先判 `Success` / `Code`（成功为 `successful`），失败时携带 `RequestId` 查错误中心（`AiMiaoBi/2023-08-01/errorCode`）。

## 来源文档

- [通用接口-文件上传下载](../../raw/_short/api-aimiaobi-2023-08-01-dir-common-interface-fil-0f15ad8e5f599077.md) · [官网](https://help.aliyun.com/zh/model-studio/api-aimiaobi-2023-08-01-dir-common-interface-file-upload-and-download)
- [GenerateFileUrlByKey - 生成文件URL](../../raw/_short/api-aimiaobi-2023-08-01-generatefileurlbykey-9259e036b36e906e.md) · [官网](https://help.aliyun.com/zh/model-studio/api-aimiaobi-2023-08-01-generatefileurlbykey)
- [GenerateUploadConfig](../../raw/_short/api-aimiaobi-2023-08-01-generateuploadconfig-b7fff5389b2cbb66.md) · [官网](https://help.aliyun.com/zh/model-studio/api-aimiaobi-2023-08-01-generateuploadconfig)


