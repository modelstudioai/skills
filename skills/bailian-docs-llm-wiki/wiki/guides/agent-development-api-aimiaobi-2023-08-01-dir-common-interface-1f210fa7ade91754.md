# agent development api aimiaobi 2023 08 01 dir common interface 1f210fa7ade91754

本页汇总 AiMiaoBi（全妙/妙笔）`2023-08-01` 版本 API 中「通用接口 - 文件上传下载」目录下的两个接口：`GenerateUploadConfig`（获取 OSS 上传地址与临时凭证）和 `GenerateFileUrlByKey`（根据 FileKey 生成临时可访问的公开 URL）。两者配合使用，构成"先取凭证 → 表单上传到 OSS → 用 FileKey 调用业务接口 / 换取访问链接"的标准文件流转链路。适用于素材库、数据集、干预词等需要上传文件的场景。

## 接口清单

| 接口 | 作用 | RAM Action | 访问级别 |
| --- | --- | --- | --- |
| GenerateUploadConfig | 生成上传配置（PostUrl + FormDatas + FileKey） | `aimiaobi:GenerateUploadConfig` | create |
| GenerateFileUrlByKey | 由 FileKey 生成临时公开访问 URL | `aimiaobi:GenerateFileUrlByKey` | get |

目录索引见 [通用接口-文件上传下载](../../raw/_short/api-aimiaobi-2023-08-01-dir-common-interface-fil-0f15ad8e5f599077.md)。两个接口的资源类型均为「全部资源」（`*`），不支持资源级授权，无条件关键字与关联操作。

## 使用流程

```
1. GenerateUploadConfig(AgentKey, ParentDir[, FileName])
      → PostUrl / FormDatas{key, OSSAccessKeyId, Signature, policy, MaxSize} / FileKey
2. 客户端以 multipart/form-data POST 到 PostUrl，携带 FormDatas 各字段 + file
3. 上传成功后，FileKey 可用于其他带 FileKey 的业务接口；
   需要外链时调用 GenerateFileUrlByKey(AgentKey, FileKey) 获取临时 URL
```

> **注意**：第 2 步是核心步骤，必须真实执行上传。仅调用 `GenerateUploadConfig` 拿到 FileKey 并不代表文件已存在，后续接口会因文件缺失而失败。详见 [GenerateUploadConfig](../../raw/_short/api-aimiaobi-2023-08-01-generateuploadconfig-b7fff5389b2cbb66.md) 的「执行文件上传」章节。

## 关键参数

### GenerateUploadConfig 请求参数

| 名称 | 类型 | 必填 | 说明 |
| --- | --- | --- | --- |
| AgentKey | string | 是 | 业务空间唯一标识，形如 `xxxxx_p_efm` |
| ParentDir | string | 是 | 父目录枚举：`materialDocument`（妙笔-素材库）、`datasetUpload`（妙搜-数据集）、`intervenes`（干预）、`temp`（临时上传目录，周期释放） |
| FileName | string | 否 | 文件名称，如 `test.docx` |

> **注意**：原文档中 `ParentDir` 的示例值写为 `dataset`，与其枚举列表中的 `datasetUpload` 不一致。请以枚举取值为准，`dataset` 应视为过时/笔误示例。

### GenerateUploadConfig 返回数据（Data）

| 字段 | 类型 | 说明 |
| --- | --- | --- |
| FileKey | string | 文件唯一标识，格式 `protocol://serverInstance/bucketPath/fileKey`，例如 `oss://default/oss-bucket-name/aimiaobi/2021-07-01/1625126400000/1.docx` |
| PostUrl | string | 上传目标地址，固定为妙笔自有 OSS 域名 `https://aimiaobi-service-prod.oss-cn-beijing.aliyuncs.com/` |
| FormDatas | object | OSS 表单上传临时鉴权：`key`、`OSSAccessKeyId`、`Signature`、`policy`、`MaxSize`（示例值 31457280，即 30 MB） |

### GenerateFileUrlByKey 请求参数

| 名称 | 类型 | 必填 | 说明 |
| --- | --- | --- | --- |
| AgentKey | string | 是 | 业务空间唯一标识 |
| FileKey | string | 否 | 上传阶段返回的文件 key |
| FileName | string | 否 | 文件名称 |

返回 `Data` 为字符串型 URL（如 `https://www.example.com/a.txt`），为**临时**可访问的公开链接。参数定义参见 [GenerateFileUrlByKey - 生成文件URL](../../raw/_short/api-aimiaobi-2023-08-01-generatefileurlbykey-9259e036b36e906e.md)。

> **注意**：`GenerateFileUrlByKey` 文档将 `FileKey` 标为「否」（非必填），但接口职责就是按 key 换取 URL，实际调用时应始终传入有效 FileKey；同时该接口未说明 URL 有效期，请勿将其作为长期外链缓存或落库。

## 公共返回结构

两个接口均返回 PlainResult 包装：

| 字段 | 类型 | 说明 |
| --- | --- | --- |
| Code | string | 状态码，成功为 `successful` |
| Data | string / object | 业务数据（URL 字符串或上传配置对象） |
| HttpStatusCode | integer | HTTP 状态码，如 200 |
| Message | string | 错误说明 |
| RequestId | string | 请求唯一标识，排障时提供 |
| Success | boolean | true 成功 / false 失败 |

判断成功建议同时校验 `Success == true` 与 `HttpStatusCode == 200`，不要只看 HTTP 层。

## 上传示例

```bash
curl -X POST --location "${PostUrl}" \
    -H "Content-Type: multipart/form-data; boundary=WebKitFormBoundarykFF1FqdGZn2nxzfb" \
    -F "key=${key};type=*/*" \
    -F "OSSAccessKeyId=${OSSAccessKeyId}" \
    -F "Signature=${Signature}" \
    -F "policy=${policy};type=*/*" \
    -F "file=@/path/to/xxx.txt;filename=xxx.txt;type=text/plain"
```

生产代码请使用 SDK 以表单方式发起上传（参考 OSS 表单上传文档），而非拼接 curl。`FormDatas` 中的字段需原样透传，不要自行改写 `key` 或 `policy`，否则签名校验失败。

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

## 限制与注意事项

- **凭证时效**：`FormDatas` 为 OSS 临时鉴权，获取后应尽快完成上传；过期需重新调用 `GenerateUploadConfig`。
- **文件大小**：受 `policy` / `MaxSize` 约束（示例 30 MB），超限会被 OSS 拒绝，具体上限以返回值为准。
- **目录选择**：`temp` 目录会被周期性清理，不可用于需要长期保留的素材或数据集；持久化文件请选 `materialDocument` / `datasetUpload` / `intervenes`。
- **域名固定**：`PostUrl` 为妙笔自有 OSS（cn-beijing），不要替换为自建 bucket 地址。
- **AgentKey 一致性**：上传与后续业务调用应使用同一 AgentKey，跨业务空间的 FileKey 不保证可用。
- **调试**：可在 OpenAPI Explorer 直接运行接口并自动生成 SDK 示例，免去手工签名。
- **错误码**：统一查阅 AiMiaoBi `2023-08-01` 错误中心。
- **变更记录**：`GenerateFileUrlByKey` 于 2024-03-04 发生过入参变更，升级 SDK 前请核对变更详情。

## 来源文档

- [GenerateFileUrlByKey - 生成文件URL](../../raw/_short/api-aimiaobi-2023-08-01-generatefileurlbykey-9259e036b36e906e.md) · [官网](https://help.aliyun.com/zh/model-studio/api-aimiaobi-2023-08-01-generatefileurlbykey)
- [GenerateUploadConfig](../../raw/_short/api-aimiaobi-2023-08-01-generateuploadconfig-b7fff5389b2cbb66.md) · [官网](https://help.aliyun.com/zh/model-studio/api-aimiaobi-2023-08-01-generateuploadconfig)
- [通用接口-文件上传下载](../../raw/_short/api-aimiaobi-2023-08-01-dir-common-interface-fil-0f15ad8e5f599077.md) · [官网](https://help.aliyun.com/zh/model-studio/api-aimiaobi-2023-08-01-dir-common-interface-file-upload-and-download)


