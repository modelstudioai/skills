# agent development api aimiaobi 2023 08 01 dir common interface 1f210fa7ade91754

本页面汇总 AiMiaoBi（妙笔）`2023-08-01` 版本 API 中「通用接口 - 文件上传下载」目录下的两个接口：`GenerateUploadConfig`（生成上传配置）与 `GenerateFileUrlByKey`（生成文件访问 URL）。二者配合使用，构成"获取凭证 → 表单上传 OSS → 用 fileKey 换取可访问 URL"的完整文件流转链路，供素材库、数据集、干预等业务场景复用。

## 接口清单

| 接口 | 作用 | RAM Action | 访问级别 |
| --- | --- | --- | --- |
| GenerateUploadConfig | 返回 PostUrl、OSS 临时鉴权信息、fileKey | `aimiaobi:GenerateUploadConfig` | create |
| GenerateFileUrlByKey | 由 fileKey 生成临时可访问的公开 URL | `aimiaobi:GenerateFileUrlByKey` | get |

目录结构见 [通用接口-文件上传下载](../../raw/_short/api-aimiaobi-2023-08-01-dir-common-interface-fil-0f15ad8e5f599077.md)。两个接口均为「全部资源」级授权，无条件关键字与关联操作。

## 标准调用流程

1. 调用 `GenerateUploadConfig`，拿到 `PostUrl` + `FormDatas`（key / OSSAccessKeyId / Signature / policy）+ `FileKey`。
2. **客户端自行**向 `PostUrl` 发起 `multipart/form-data` 表单上传（参考 OSS 表单上传规范）。此步骤不可省略，否则 fileKey 无效。
3. 后续业务接口直接传 `FileKey`；需要外链时调用 `GenerateFileUrlByKey` 换取临时 URL。

## GenerateUploadConfig

### 请求参数

| 名称 | 类型 | 必填 | 说明 |
| --- | --- | --- | --- |
| AgentKey | string | 是 | 业务空间唯一标识，形如 `xxxxx_p_efm` |
| ParentDir | string | 是 | 父目录，枚举：`materialDocument`（妙笔素材库）、`datasetUpload`（妙搜数据集）、`intervenes`（干预）、`temp`（临时目录，周期释放） |
| FileName | string | 否 | 文件名，如 `test.docx` |

> **注意**：[GenerateUploadConfig](../../raw/_short/api-aimiaobi-2023-08-01-generateuploadconfig-b7fff5389b2cbb66.md) 中 `ParentDir` 的示例值写为 `dataset`，与描述中的枚举列表（`datasetUpload`）不一致。请以枚举列表为准，示例值疑为旧版遗留。

### 返回参数（Data 部分）

- `FileKey`：文件唯一标识，格式 `oss://default/{bucket}/aimiaobi/{yyyy}/{MM}/{dd}/{timestamp}/{n}.{ext}`，可直接作为后续接口的入参。
- `PostUrl`：妙笔自有 OSS 域名，固定为 `https://aimiaobi-service-prod.oss-cn-beijing.aliyuncs.com/`。
- `FormDatas`：OSS 表单上传凭证对象，含 `key`、`OSSAccessKeyId`、`Signature`、`policy`、`MaxSize`。

外层统一包装：`Code` / `Message` / `HttpStatusCode` / `RequestId` / `Success`。

### 上传示例

```bash
curl -X POST --location "${PostUrl}" \
    -H "Content-Type: multipart/form-data; boundary=WebKitFormBoundarykFF1FqdGZn2nxzfb" \
    -F "key=${key};type=*/*" \
    -F "OSSAccessKeyId=YOUR_ACCESS_KEY_ID" \
    -F "Signature=YOUR_SIGNATURE" \
    -F "policy=${policy};type=*/*" \
    -F "file=@/path/to/xxx.txt;filename=xxx.txt;type=text/plain"
```

生产环境建议用 SDK 以代码方式构造表单请求，而非拼接 curl。

## GenerateFileUrlByKey

### 请求参数

| 名称 | 类型 | 必填 | 说明 |
| --- | --- | --- | --- |
| AgentKey | string | 是 | 业务空间唯一标识 |
| FileKey | string | 否 | 格式 `protocol://serverInstance/bucketPath/fileKey` |
| FileName | string | 否 | 文件名 |

> **注意**：[GenerateFileUrlByKey - 生成文件URL](../../raw/_short/api-aimiaobi-2023-08-01-generatefileurlbykey-9259e036b36e906e.md) 将 `FileKey` 标为非必填，但该接口语义即"按 key 换 URL"，实际调用必须传入有效 FileKey。该接口于 2024-03-04 发生过入参变更，集成前请核对最新变更详情。

### 返回参数

`Data` 为 string 类型的临时公开 URL（如 `https://www.example.com/a.txt`），其余字段与 `GenerateUploadConfig` 的通用包装一致。

## 限制与注意事项

- **文件大小**：`FormDatas.MaxSize` 示例为 `31457280`（30 MB），以接口实际返回值为准，超限会被 OSS 拒绝。
- **凭证时效**：`Signature` / `policy` 为临时鉴权，获取后应尽快完成上传，不要缓存复用。
- **URL 时效**：`GenerateFileUrlByKey` 返回的是**临时**可访问 URL，不可作为持久链接落库或对外分发。
- **目录生命周期**：`ParentDir=temp` 的文件会被周期性释放，仅适用于中转场景；需长期保留请使用 `materialDocument` 或 `datasetUpload`。
- **上传步骤不可跳过**：只调 `GenerateUploadConfig` 而未执行表单上传时，fileKey 指向的对象不存在，后续接口会失败。
- **调试**：两个接口均可在 OpenAPI Explorer 中直接运行并自动生成 SDK 示例；错误码统一查阅 AiMiaoBi 2023-08-01 错误中心。

## 来源文档

- [GenerateUploadConfig](../../raw/_short/api-aimiaobi-2023-08-01-generateuploadconfig-b7fff5389b2cbb66.md) · [官网](https://help.aliyun.com/zh/model-studio/api-aimiaobi-2023-08-01-generateuploadconfig)
- [通用接口-文件上传下载](../../raw/_short/api-aimiaobi-2023-08-01-dir-common-interface-fil-0f15ad8e5f599077.md) · [官网](https://help.aliyun.com/zh/model-studio/api-aimiaobi-2023-08-01-dir-common-interface-file-upload-and-download)
- [GenerateFileUrlByKey - 生成文件URL](../../raw/_short/api-aimiaobi-2023-08-01-generatefileurlbykey-9259e036b36e906e.md) · [官网](https://help.aliyun.com/zh/model-studio/api-aimiaobi-2023-08-01-generatefileurlbykey)


