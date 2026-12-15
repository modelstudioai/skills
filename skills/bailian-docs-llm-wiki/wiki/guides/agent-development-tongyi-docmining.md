# agent development tongyi docmining

通义数据挖掘是基于阿里云通义大模型构建的文档处理应用，核心功能涵盖信息抽取、内容审核、分类打标和摘要生成。该服务通过 DashScope HTTP 接口对外提供能力，支持多种常见文档格式，适用于需要自动化处理非结构化数据的开发者场景。

## 核心功能与 API 概览

通义数据挖掘主要提供以下五大核心能力，所有接口均基于 `https://dashscope.aliyuncs.com/api/v2/apps/` 路径调用：

| 功能模块 | API 路径后缀 | 说明 |
| :--- | :--- | :--- |
| **文档管理** | `/zhiwen-file/*` | 包括申请上传租约、提交解析、删除文档等生命周期管理。 |
| **信息抽取** | `/zhiwen-chat/extraction` | 根据指定字段列表（如招投标、简历、实体）在文档中搜索并抽取关键信息。 |
| **内容审核** | `/zhiwen-chat/audit` | 依据自定义规则检测内容风险，输出合规性检查结果。 |
| **打标分类** | `/zhiwen-chat/tagging` | 根据预设标签体系对文档进行分类打标。 |
| **摘要生成** | `/zhiwen-chat/summary` | 对单个或多个文档生成要点总结。 |

详细的功能定义和使用限制请参考 [通义数据挖掘产品介绍](../../raw/application-user-guide/agent-development/application-gallery/tongyi-docmining/docmining-product-introduction.md)。

## 使用流程与关键参数

### 1. 文档上传流程
文档处理前需先完成上传，分为三步：
1.  **申请租约**：调用 `POST /zhiwen-file/apply_upload_lease`，传入文件名、大小和 MD5，获取预签名 URL 和 `lease_id`。
2.  **上传至 OSS**：使用返回的 `url` 和 `headers` 将本地文件 PUT 到 OSS。
3.  **提交解析**：调用 `POST /zhiwen-file/submit_parse_file`，传入 `leaseId` 触发后台解析。

> **注意**：文档解析是异步过程，提交后需轮询或等待状态变更才能进行后续对话式操作。若遇到 `file parsing in progress` 错误，请稍后重试。具体实现可参考 [文档上传](../../raw/_short/document-upload-f328e09efbe5de62.md) 中的 Python/Java 示例代码。

### 2. 业务接口通用参数
所有 `/zhiwen-chat/*` 类接口（抽取、审核、打标、摘要）共享相同的请求结构：

*   **capabilityType** (string, 必填): 指定具体能力类型。
    *   抽取: `BID_EXTRACTION`, `RESUME_EXTRACTION`, `ENTITY_EXTRACTION`
    *   审核: `CONTENT_REVIEW`
    *   打标: `TAG_CLASSIFY`
    *   摘要: `SUMMARY_GEN`
*   **userPrompt** (string, 必填): 提示词，最大支持 8000 字。需明确任务目标，例如在 [信息抽取](../../raw/_short/document-information-extraction-ac9ec1d70efc17c7.md) 中需定义具体的 NER 规则。
*   **fileIdList** (array, 必填): 已上传并解析完成的文档 ID 列表（格式为 `file_zhiwen_XXX`）。
*   **stream** (boolean, 必填): 是否流式返回结果。建议设置为 `true` 以优化长文本处理的响应体验。

### 3. 文档删除
调用 `POST /zhiwen-file/delete_file`，传入 `fileId` 即可删除已上传的文档。此操作不可逆，请确保不再需要该文档数据。

## 使用限制与计费

### 技术限制
*   **支持格式**: PDF, TXT, MD, HTML, DOC, PPT, XLS, PNG, BMP, GIF, JPG, JPEG。
*   **文件大小**: 单文件最大 100MB；PDF 最多支持 1000 页。
*   **图片分辨率**: 不支持超过 8192px 的图片。
*   **并发/数量限制**:
    *   API 单次调用最多支持 100 个文档。
    *   控制台界面单次最多支持 50 个文档。
*   **存储配额**: 免费存储 1 万份文件。

### 计费策略
当前处于免费体验阶段，预计于 **2025年12月15日** 开启正式计费。计费按实际 Token 消耗计算：

| 输入长度区间 | 输入价格 (元/千Token) | 输出价格 (元/千Token) |
| :--- | :--- | :--- |
| ≤ 256K | 0.0006 | 0.001 |
| > 256K 且 ≤ 10M | 0.0016 | 0.0032 |

> **注意**：仅开通服务不收费，计费周期从实际调用开始。请密切关注官方公告以确认最终计费时间点。

## 错误处理

常见错误码及排查建议如下（完整列表见 [错误码-通义数据挖掘](../../raw/_short/docmining-error-code-d4361ce416c8ad2d.md)）：

*   **400 InvalidParameter.File**:
    *   `file size exceeds limit`: 检查文件是否超过 100MB。
    *   `file page count exceeds limit`: 检查 PDF 页数是否超过 1000 页。
    *   `file format not supported`: 检查文件格式是否在支持列表中。
    *   `exceeds max file upload limit`: 检查单次请求文档数是否超过 100 个。
*   **400 InvalidParameter**:
    *   `prompt is empty`: 确保 `userPrompt` 不为空。
    *   `type mismatch`: 检查 `capabilityType` 拼写是否正确。
    *   `File lease_id expired or not exist`: 租约过期，需重新执行上传流程。
*   **400 Workspace.AccessDenied**: 子账号未开通企业空间权限，请联系主账号授权。

## 来源文档

- [官方应用-通义数据挖掘](../../raw/application-user-guide/agent-development/application-gallery/tongyi-docmining.md) · [官网](https://help.aliyun.com/zh/model-studio/tongyi-docmining)
- [通义数据挖掘产品介绍](../../raw/application-user-guide/agent-development/application-gallery/tongyi-docmining/docmining-product-introduction.md) · [官网](https://help.aliyun.com/zh/model-studio/docmining-product-introduction)
- [API参考](../../raw/application-user-guide/agent-development/application-gallery/tongyi-docmining/docmining-api-reference.md) · [官网](https://help.aliyun.com/zh/model-studio/docmining-api-reference)
- [API概览](../../raw/_short/docmining-api-overview-8c05a1768c37d1d9.md) · [官网](https://help.aliyun.com/zh/model-studio/docmining-api-overview)
- [服务接入点](../../raw/_short/docmining-service-access-point-6e723f2f9eeab7a7.md) · [官网](https://help.aliyun.com/zh/model-studio/docmining-service-access-point)
- [API目录](../../raw/_short/docmining-api-directory-2c770037d5f54987.md) · [官网](https://help.aliyun.com/zh/model-studio/docmining-api-directory)
- [文档上传](../../raw/_short/document-upload-f328e09efbe5de62.md) · [官网](https://help.aliyun.com/zh/model-studio/document-upload)
- [信息抽取](../../raw/_short/document-information-extraction-ac9ec1d70efc17c7.md) · [官网](https://help.aliyun.com/zh/model-studio/document-information-extraction)
- [文档内容审核](../../raw/_short/document-content-audit-e5d752dfa5ced5e5.md) · [官网](https://help.aliyun.com/zh/model-studio/document-content-audit)
- [打标分类](../../raw/_short/document-tagging-1e914ed3d50c3445.md) · [官网](https://help.aliyun.com/zh/model-studio/document-tagging)
- [摘要生成](../../raw/_short/document-summary-generation-02e2c8de3e74879a.md) · [官网](https://help.aliyun.com/zh/model-studio/document-summary-generation)
- [文档删除](../../raw/_short/document-delete-d6bb2ce2bbea6134.md) · [官网](https://help.aliyun.com/zh/model-studio/document-delete)
- [错误码](../../raw/_short/docmining-error-code-d4361ce416c8ad2d.md) · [官网](https://help.aliyun.com/zh/model-studio/docmining-error-code)


