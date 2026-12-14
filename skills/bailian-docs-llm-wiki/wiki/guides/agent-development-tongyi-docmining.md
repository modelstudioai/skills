# agent development tongyi docmining

通义数据挖掘是基于阿里云通义大模型构建的文档处理应用，核心功能涵盖信息抽取、内容审核、分类打标和摘要生成。该服务通过 DashScope HTTP 接口对外提供能力，支持多种常见文档格式，适用于需要自动化处理非结构化数据的开发者场景。

## 核心功能与 API 概览

通义数据挖掘主要提供以下五大核心能力，所有接口均基于 `https://dashscope.aliyuncs.com/api/v2/apps/` 路径调用：

| 功能模块 | API 路径后缀 | 说明 |
| :--- | :--- | :--- |
| **文档上传** | `/zhiwen-file/apply_upload_lease` <br> `/zhiwen-file/submit_parse_file` | 采用“申请租约 -> 上传 OSS -> 提交解析”三步走流程 |
| **信息抽取** | `/zhiwen-chat/extraction` | 支持招投标、简历、实体（NER）等特定场景抽取 |
| **内容审核** | `/zhiwen-chat/audit` | 检测内容风险，输出合规性报告 |
| **打标分类** | `/zhiwen-chat/tagging` | 根据指定标签对文档进行分类 |
| **摘要生成** | `/zhiwen-chat/summary` | 生成文档要点总结 |
| **文档删除** | `/zhiwen-file/delete_file` | 删除已上传的文档资源 |

详细的功能定义和使用限制可参考 [通义数据挖掘产品介绍](../../raw/application-user-guide/agent-development/application-gallery/tongyi-docmining/docmining-product-introduction.md)。

## 关键参数说明

### 通用请求参数
除文档上传和删除外，大部分对话类接口（抽取、审核、打标、摘要）共享相同的请求结构：

*   **capabilityType** (string, 必填): 能力类型标识。
    *   抽取: `BID_EXTRACTION`, `RESUME_EXTRACTION`, `ENTITY_EXTRACTION`
    *   审核: `CONTENT_REVIEW`
    *   打标: `TAG_CLASSIFY`
    *   摘要: `SUMMARY_GEN`
*   **userPrompt** (string, 必填): 提示词，用于指导模型行为。**注意**：提示词字数最大支持 8000 字，超出将报错。
*   **fileIdList** (array, 必填): 文档 ID 列表，格式为 `file_zhiwen_XXX`。单次最多支持 100 个文档。
*   **stream** (boolean, 必填): 是否流式返回结果。

### 文档上传特殊参数
文档上传需先调用 `apply_upload_lease` 获取预签名 URL 和 `lease_id`，再执行上传，最后调用 `submit_parse_file` 提交解析。
*   **fileName**: 文档名称。
*   **sizeBytes**: 文件大小（字节）。
*   **md5**: 文档 MD5 值。
*   **leaseId**: 租约唯一 ID，用于后续提交解析。

具体代码示例和参数细节请查阅 [API概览](../../raw/_short/docmining-api-overview-8c05a1768c37d1d9.md) 及各子接口的详细文档。

## 使用方式与接入点

### 服务接入点
目前仅支持亚太地域（华北2-北京），公网接入地址为：
`https://dashscope.aliyuncs.com/api/v2/apps/`

### 认证方式
所有请求需在 Header 中携带百炼平台的 API Key：
```http
Authorization: Bearer YOUR_DASHSCOPE_API_KEY
Content-Type: application/json
```

### 典型调用流程
1.  **开通服务**：在百炼控制台应用广场点击“免费开通”。
2.  **上传文档**：
    *   调用 `POST /zhiwen-file/apply_upload_lease` 获取上传凭证。
    *   使用返回的 `url` 和 `headers` 将文件 PUT 到 OSS。
    *   调用 `POST /zhiwen-file/submit_parse_file` 触发解析，等待状态变为完成。
3.  **业务调用**：使用解析后的 `fileId` 调用抽取、审核等接口。
4.  **清理资源**：任务完成后调用 `POST /zhiwen-file/delete_file` 删除文档以释放存储配额。

更多 Java 和 Python 的代码实现细节，请参考 [官方应用-通义数据挖掘](../../raw/application-user-guide/agent-development/application-gallery/tongyi-docmining.md) 中的链接指引。

## 限制与注意事项

### 文件规格限制
*   **支持格式**：PDF, TXT, MD, HTML, DOC, PPT, XLS, PNG, BMP, GIF, JPG, JPEG。
*   **单文件大小**：最大 100MB。
*   **PDF 页数**：最多支持 1000 页。
*   **图片分辨率**：不支持 8192px 以上的图片。
*   **并发/数量限制**：
    *   API 调用：单次最多支持 100 个文档。
    *   控制台体验：单次最多支持 50 个文档。
*   **存储配额**：免费存储 1 万份文件。

### 计费说明
*   **当前状态**：免费体验阶段。
*   **正式计费时间**：预计于 2025 年 12 月 15 日开启。
*   **计费模式**：按实际 Token 消耗计费。
    *   输入长度 ≤ 256K：输入 0.0006元/千Token，输出 0.001元/千Token。
    *   256K < 输入长度 ≤ 10M：输入 0.0016元/千Token，输出 0.0032元/千Token。

> **注意**：
> 1. 仅开通服务不收费，计费周期从实际调用开始计算。
> 2. 若遇到 `InvalidParameter.File` 相关错误（如 `file parsing in progress`），请确保文档解析已完成后再发起对话请求。
> 3. 提示词为空或超过 8000 字会导致 `InvalidParameter` 错误，请在客户端做好校验。

## 来源文档

- [通义数据挖掘产品介绍](../../raw/application-user-guide/agent-development/application-gallery/tongyi-docmining/docmining-product-introduction.md) · [官网](https://help.aliyun.com/zh/model-studio/docmining-product-introduction)
- [官方应用-通义数据挖掘](../../raw/application-user-guide/agent-development/application-gallery/tongyi-docmining.md) · [官网](https://help.aliyun.com/zh/model-studio/tongyi-docmining)
- [API概览](../../raw/_short/docmining-api-overview-8c05a1768c37d1d9.md) · [官网](https://help.aliyun.com/zh/model-studio/docmining-api-overview)
- [API参考](../../raw/application-user-guide/agent-development/application-gallery/tongyi-docmining/docmining-api-reference.md) · [官网](https://help.aliyun.com/zh/model-studio/docmining-api-reference)
- [服务接入点](../../raw/_short/docmining-service-access-point-6e723f2f9eeab7a7.md) · [官网](https://help.aliyun.com/zh/model-studio/docmining-service-access-point)
- [文档上传](../../raw/_short/document-upload-f328e09efbe5de62.md) · [官网](https://help.aliyun.com/zh/model-studio/document-upload)
- [API目录](../../raw/_short/docmining-api-directory-2c770037d5f54987.md) · [官网](https://help.aliyun.com/zh/model-studio/docmining-api-directory)
- [信息抽取](../../raw/_short/document-information-extraction-ac9ec1d70efc17c7.md) · [官网](https://help.aliyun.com/zh/model-studio/document-information-extraction)
- [文档内容审核](../../raw/_short/document-content-audit-e5d752dfa5ced5e5.md) · [官网](https://help.aliyun.com/zh/model-studio/document-content-audit)
- [打标分类](../../raw/_short/document-tagging-1e914ed3d50c3445.md) · [官网](https://help.aliyun.com/zh/model-studio/document-tagging)
- [摘要生成](../../raw/_short/document-summary-generation-02e2c8de3e74879a.md) · [官网](https://help.aliyun.com/zh/model-studio/document-summary-generation)
- [文档删除](../../raw/_short/document-delete-d6bb2ce2bbea6134.md) · [官网](https://help.aliyun.com/zh/model-studio/document-delete)
- [错误码](../../raw/_short/docmining-error-code-d4361ce416c8ad2d.md) · [官网](https://help.aliyun.com/zh/model-studio/docmining-error-code)


