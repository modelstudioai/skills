# agent development api aimiaobi 2023 08 01 dir common interface 1f210fa7ade91754

本页面介绍百炼平台妙笔（AiMiaoBi）Agent 开发中的通用文件接口，主要涵盖文件的上传配置获取与临时访问 URL 生成。开发者需通过 `GenerateUploadConfig` 获取 OSS 鉴权信息完成文件上传，随后利用生成的 `FileKey` 调用 `GenerateFileUrlByKey` 获取可公开访问的临时链接，以支持素材库、数据集等场景的文件交互。

## 核心功能与使用流程

该模块包含两个关键 API，通常按以下顺序配合使用：

1.  **获取上传凭证**：调用 [GenerateUploadConfig](../../raw/_short/api-aimiaobi-2023-08-01-generateuploadconfig-b7fff5389b2cbb66.md) 接口，传入业务空间标识和目录类型，返回 OSS 上传地址（PostUrl）、临时鉴权参数（FormDatas）以及文件唯一标识（FileKey）。
2.  **执行文件上传**：客户端使用返回的 PostUrl 和 FormDatas 直接向阿里云 OSS 发起表单上传请求。此步骤为异步或独立操作，不经过百炼网关。
3.  **生成访问 URL**：上传成功后，使用获得的 FileKey 调用 [GenerateFileUrlByKey - 生成文件URL](../../raw/_short/api-aimiaobi-2023-08-01-generatefileurlbykey-9259e036b36e906e.md)，获取一个临时的、可公开访问的 HTTP/HTTPS 链接，用于后续的业务处理或展示。

## 关键参数说明

### GenerateUploadConfig (获取上传配置)

*   **AgentKey** (String, 必填): 业务空间的唯一标识。
*   **ParentDir** (String, 必填): 指定文件存储的逻辑目录，不同目录对应不同的生命周期和管理策略：
    *   `materialDocument`: 妙笔-素材库
    *   `datasetUpload`: 妙搜-数据集
    *   `intervenes`: 干预数据
    *   `temp`: 临时上传目录（注意：此类文件会周期性释放，不适合长期存储）
*   **FileName** (String, 选填): 原始文件名。

**返回关键字段：**
*   `PostUrl`: 固定的 OSS 上传端点 (`https://aimiaobi-service-prod.oss-cn-beijing.aliyuncs.com/`)。
*   `FormDatas`: 包含 `OSSAccessKeyId`, `Signature`, `policy`, `key` 等字段，用于构造 multipart/form-data 请求。
*   `FileKey`: 文件在内部存储系统中的唯一路径标识，格式通常为 `oss://...`。

### GenerateFileUrlByKey (生成文件 URL)

*   **AgentKey** (String, 必填): 业务空间唯一标识。
*   **FileKey** (String, 选填): 由 `GenerateUploadConfig` 返回的文件唯一标识。
*   **FileName** (String, 选填): 文件名称。

**返回关键字段：**
*   `Data`: 直接返回生成的临时访问 URL 字符串。

> **注意**：根据文档记录，`GenerateFileUrlByKey` 接口在 2024-03-04 有过入参变更历史。建议开发者在使用前确认当前 SDK 版本或 OpenAPI Explorer 中的最新参数定义，避免因参数废弃导致调用失败。

## 代码示例与调试

### 1. 获取上传配置并上传 (CURL 示意)

虽然实际开发中建议使用 SDK，但理解底层 HTTP 请求有助于排查问题。以下是基于 [通用接口-文件上传下载](../../raw/_short/api-aimiaobi-2023-08-01-dir-common-interface-fil-0f15ad8e5f599077.md) 逻辑的简化 CURL 示例：

```bash
# 假设已从 GenerateUploadConfig 获取到变量: POST_URL, KEY, ACCESS_KEY_ID, SIGNATURE, POLICY
curl -X POST --location "${POST_URL}" \
    -H "Content-Type: multipart/form-data; boundary=WebKitFormBoundarykFF1FqdGZn2nxzfb" \
    -F "key=${KEY};type=*/*" \
    -F "OSSAccessKeyId=${ACCESS_KEY_ID}" \
    -F "Signature=${SIGNATURE}" \
    -F "policy=${POLICY};type=*/*" \
    -F "file=@/path/to/local/file.docx;filename=file.docx;type=text/plain"
```

### 2. 生成访问 URL

调用 `GenerateFileUrlByKey` 后，响应体中的 `Data` 字段即为可直接使用的 URL：

```json
{
  "Code": "successful",
  "Data": "https://www.example.com/a.txt?Expires=...", 
  "HttpStatusCode": 200,
  "Success": true
}
```

## 限制与注意事项

1.  **权限配置**：调用这两个接口需要在 RAM 策略中授予相应的 Action 权限：
    *   `aimiaobi:GenerateUploadConfig` (Create 级别)
    *   `aimiaobi:GenerateFileUrlByKey` (Get 级别)
2.  **临时性**：`temp` 目录下的文件会被系统定期清理，若需持久化存储，请选择 `materialDocument` 或 `datasetUpload` 等专用目录。
3.  **URL 有效期**：`GenerateFileUrlByKey` 返回的是临时签名 URL，具有时效性，请勿将其作为永久链接存储。如需长期访问，应重新调用接口获取新 URL。
4.  **调试工具**：推荐使用阿里云 OpenAPI Explorer 进行在线调试，它可以自动生成签名并提供各语言 SDK 的代码片段，避免手动计算签名的复杂性。

## 来源文档

- [通用接口-文件上传下载](../../raw/_short/api-aimiaobi-2023-08-01-dir-common-interface-fil-0f15ad8e5f599077.md) · [官网](https://help.aliyun.com/zh/model-studio/api-aimiaobi-2023-08-01-dir-common-interface-file-upload-and-download)
- [GenerateUploadConfig](../../raw/_short/api-aimiaobi-2023-08-01-generateuploadconfig-b7fff5389b2cbb66.md) · [官网](https://help.aliyun.com/zh/model-studio/api-aimiaobi-2023-08-01-generateuploadconfig)
- [GenerateFileUrlByKey - 生成文件URL](../../raw/_short/api-aimiaobi-2023-08-01-generatefileurlbykey-9259e036b36e906e.md) · [官网](https://help.aliyun.com/zh/model-studio/api-aimiaobi-2023-08-01-generatefileurlbykey)


