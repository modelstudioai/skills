# agent development api aimiaobi 2023 08 01 dir common interface 1f210fa7ade91754

本页面汇总 AiMiaoBi（妙笔）API `2023-08-01` 版本中「通用接口 - 文件上传下载」目录下的两个接口：`GenerateUploadConfig`（获取上传配置）和 `GenerateFileUrlByKey`（生成临时可访问 URL）。两者配合使用，构成"先取凭证 → 表单上传到 OSS → 用 fileKey 换取访问链接"的完整文件流转链路，供全妙系列业务（素材库、数据集、干预等）复用。

## 接口清单

根据 [通用接口-文件上传下载](../../raw/_short/api-aimiaobi-2023-08-01-dir-common-interface-fil-0f15ad8e5f599077.md)，该目录包含以下接口：

| 接口 | 作用 | RAM Action | 访问级别 |
| --- | --- | --- | --- |
| GenerateUploadConfig | 返回 PostUrl、OSS 临时鉴权信息、fileKey | `aimiaobi:GenerateUploadConfig` | create（Write） |
| GenerateFileUrlByKey | 由 fileKey 生成临时公开访问 URL | `aimiaobi:GenerateFileUrlByKey` | get（Read） |

两个接口均不支持资源级授权，RAM 策略中资源需写为 `*`（全部资源），无条件关键字与关联操作。

## 标准调用流程

1. 调用 `GenerateUploadConfig`，拿到 `PostUrl`、`FormDatas`（key / OSSAccessKeyId / Signature / policy）以及 `FileKey`。
2. 客户端以 `multipart/form-data` 表单方式向 `PostUrl` 发起 POST，完成真正的文件上传（此步骤必须执行，否则 fileKey 不可用）。
3. 将 `FileKey` 传入后续需要文件的接口；若需要对外可访问的链接，调用 `GenerateFileUrlByKey` 换取临时 URL。

> **注意**：第 2 步是核心步骤，仅调用 `GenerateUploadConfig` 并不会把文件写入 OSS。详见 [GenerateUploadConfig](../../raw/_short/api-aimiaobi-2023-08-01-generateuploadconfig-b7fff5389b2cbb66.md) 中「执行文件上传」一节。

## GenerateUploadConfig

### 请求参数

| 名称 | 类型 | 必填 | 说明 |
| --- | --- | --- | --- |
| AgentKey | string | 是 | 业务空间唯一标识，形如 `xxxxx_p_efm` |
| ParentDir | string | 是 | 父目录，决定文件归属的业务模块 |
| FileName | string | 否 | 文件名，如 `test.docx` |

`ParentDir` 可选值：

- `materialDocument`：妙笔 - 素材库
- `datasetUpload`：妙搜 - 数据集
- `intervenes`：干预
- `temp`：临时上传目录（周期释放）

> **注意**：原文档中 `ParentDir` 的示例值为 `dataset`，与枚举列表中的 `datasetUpload` 不一致。请以枚举值为准，示例值疑为过时内容。

### 返回参数

外层为统一的 `PlainResult` 结构：`Code`、`Message`、`HttpStatusCode`、`RequestId`、`Success`，业务数据在 `Data` 中：

| 字段 | 类型 | 说明 |
| --- | --- | --- |
| Data.FileKey | string | 文件唯一标识，可直接作为 url 传给全妙其他接口 |
| Data.PostUrl | string | 上传地址，固定为 `https://aimiaobi-service-prod.oss-cn-beijing.aliyuncs.com/` |
| Data.FormDatas | object | OSS 表单上传凭证：`key`、`OSSAccessKeyId`、`Signature`、`policy`、`MaxSize` |

`FormDatas` 示例：

```json
{
  "OSSAccessKeyId": "xxx",
  "Signature": "YOUR_SIGNATURE",
  "MaxSize": 31457280,
  "key": "aimiaobi/dataset/2_2/xx.txt",
  "policy": "xxx=="
}
```

### 执行上传

拿到凭证后按 OSS 表单上传协议提交，参考 [OSS-表单上传](https://help.aliyun.com/zh/oss/user-guide/form-upload)。CURL 示例：

```bash
curl -X POST --location "${PostUrl}" \
    -H "Content-Type: multipart/form-data; boundary=WebKitFormBoundarykFF1FqdGZn2nxzfb" \
    -F "key=${key};type=*/*" \
    -F "OSSAccessKeyId=YOUR_ACCESS_KEY_ID" \
    -F "Signature=YOUR_SIGNATURE" \
    -F "policy=${policy};type=*/*" \
    -F "file=@/path/to/xxx.text;filename=xxx.text;type=text/plain"
```

生产环境建议使用 SDK 以代码方式构造表单请求，而非拼接 CURL。

## GenerateFileUrlByKey

用于把内部 `fileKey` 转换为**临时**可公开访问的 URL。参数与返回见 [GenerateFileUrlByKey - 生成文件URL](../../raw/_short/api-aimiaobi-2023-08-01-generatefileurlbykey-9259e036b36e906e.md)。

### 请求参数

| 名称 | 类型 | 必填 | 说明 |
| --- | --- | --- | --- |
| AgentKey | string | 是 | 业务空间唯一标识 |
| FileKey | string | 否 | 格式 `protocol://serverInstance/bucketPath/fileKey`，如 `oss://default/oss-bucket-name/aimiaobi/2021-07-01/1625126400000/1.docx` |
| FileName | string | 否 | 文件名称 |

> **注意**：文档将 `FileKey` 与 `FileName` 均标为非必填，但接口功能依赖文件定位信息，实际调用时至少应提供 `FileKey`。该接口于 2024-03-04 发生过入参变更，接入前建议核对最新 OpenAPI 定义。

### 返回参数

`Data` 为 string 类型，直接返回可访问链接（如 `https://www.example.com/a.txt`），其余字段与 `GenerateUploadConfig` 的 `PlainResult` 一致。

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

## 限制与注意事项

- **上传域名固定**：`PostUrl` 为妙笔自有 OSS（北京 region），不要替换为自建 bucket 地址。
- **文件大小**：`FormDatas.MaxSize` 示例为 `31457280`（30 MB），实际以接口返回值为准，超限会被 OSS 拒绝。
- **凭证时效**：`Signature` / `policy` 为临时鉴权，获取后应尽快完成上传，不要缓存复用。
- **URL 时效**：`GenerateFileUrlByKey` 返回的是临时链接，不适合持久化存储或长期外链分发；需要长期引用请保存 `FileKey`，按需重新换取 URL。
- **temp 目录**：`ParentDir=temp` 的文件会被周期性释放，不可用于素材库、数据集等需要长期留存的场景。
- **AgentKey 一致性**：上传与取 URL 应使用同一业务空间的 `AgentKey`，跨空间访问会失败。
- **错误处理**：优先判断 `Success` 与 `Code`（成功为 `successful`），排查时携带 `RequestId`；完整错误码见[错误中心](https://api.aliyun.com/document/AiMiaoBi/2023-08-01/errorCode)。
- **调试**：两个接口均可在 OpenAPI Explorer 中直接运行并自动生成 SDK 示例代码，免去手工签名。

## 来源文档

- [GenerateUploadConfig](../../raw/_short/api-aimiaobi-2023-08-01-generateuploadconfig-b7fff5389b2cbb66.md) · [官网](https://help.aliyun.com/zh/model-studio/api-aimiaobi-2023-08-01-generateuploadconfig)
- [通用接口-文件上传下载](../../raw/_short/api-aimiaobi-2023-08-01-dir-common-interface-fil-0f15ad8e5f599077.md) · [官网](https://help.aliyun.com/zh/model-studio/api-aimiaobi-2023-08-01-dir-common-interface-file-upload-and-download)
- [GenerateFileUrlByKey - 生成文件URL](../../raw/_short/api-aimiaobi-2023-08-01-generatefileurlbykey-9259e036b36e906e.md) · [官网](https://help.aliyun.com/zh/model-studio/api-aimiaobi-2023-08-01-generatefileurlbykey)


