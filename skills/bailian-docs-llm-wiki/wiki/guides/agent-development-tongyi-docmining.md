# agent development tongyi docmining

通义数据挖掘是百炼平台应用广场中的官方文档处理应用，基于通义大模型提供信息抽取、内容审核、分类打标和摘要生成四类能力。开发者通过 DashScope HTTP 接口调用，先上传文档获取 `fileId`，再以自定义 Prompt 驱动各项分析任务，支持流式和非流式返回。本文汇总其功能范围、API 调用方式、关键参数及使用限制。

## 功能概览

根据 [通义数据挖掘产品介绍](../../raw/application-user-guide/agent-development/application-gallery/tongyi-docmining/docmining-product-introduction.md)，核心功能如下：

| 功能 | 说明 | capabilityType |
| --- | --- | --- |
| 文档管理 | 文档上传（三步式）、文档删除 | — |
| 信息抽取 | 按指定字段列表在文档中搜索并抽取 | `BID_EXTRACTION`（招投标）/ `RESUME_EXTRACTION`（简历）/ `ENTITY_EXTRACTION`（实体） |
| 内容审核 | 按审核规则检测内容风险，输出结构化审核报告 | `CONTENT_REVIEW` |
| 分类打标 | 按指定标签对文档分类 | `TAG_CLASSIFY` |
| 摘要生成 | 生成文档要点总结 | `SUMMARY_GEN` |

## 服务接入与鉴权

- **接入地址**：`https://dashscope.aliyuncs.com/api/v2/apps/`（华北2-北京，`cn-beijing`，仅公网，无 VPC 接入），详见 [服务接入点](../../raw/_short/docmining-service-access-point-6e723f2f9eeab7a7.md)。
- **鉴权**：需先申请百炼 API KEY，请求头设置 `Authorization: <API_KEY>` 和 `Content-Type: application/json`。示例代码通常从环境变量 `DASHSCOPE_API_KEY` 读取。
- **开通**：在百炼控制台应用广场找到「通义数据挖掘」卡片，点击「免费开通」后可在「效果调试」页面体验；Prompt 示例也可参考该页面。

## API 一览

完整接口清单见 [API概览](../../raw/_short/docmining-api-overview-8c05a1768c37d1d9.md)。所有路径均相对于上述接入地址：

| API | 路径（POST） |
| --- | --- |
| 申请上传租约 | `/zhiwen-file/apply_upload_lease` |
| 提交解析文档 | `/zhiwen-file/submit_parse_file` |
| 信息抽取 | `/zhiwen-chat/extraction` |
| 内容审核 | `/zhiwen-chat/audit` |
| 打标分类 | `/zhiwen-chat/tagging` |
| 摘要生成 | `/zhiwen-chat/summary` |
| 文档删除 | `/zhiwen-file/delete_file` |

### 文档上传（三步流程）

参见 [文档上传](../../raw/_short/document-upload-f328e09efbe5de62.md)：

1. **申请租约**：`POST /zhiwen-file/apply_upload_lease`，必填 `fileName`（含后缀）、`sizeBytes`（字节数）、`md5`。返回 `data.param`（含预签名 `url`、`method`、`headers`）和 `lease_id`。
2. **上传到 OSS**：使用返回的 `url` 和 `method`（通常为 `PUT`），请求头必须携带返回的 `x-bailian-extra` 和 `Content-Type` 原值，将本地文件二进制流上传。
3. **提交解析**：`POST /zhiwen-file/submit_parse_file`，传入 `leaseId`，解析完成后获得 `file_zhiwen_XXX` 格式的文档 ID。

> **注意**：`lease_id` 会过期（错误码 `File lease_id expired or not exist.`），过期后需重新申请租约。文档解析为异步过程，解析未完成时调用对话类接口会返回 `file parsing in progress`，需轮询或稍后重试。

### 分析类接口通用参数

四个分析接口（extraction / audit / tagging / summary）请求体结构一致：

| 参数 | 类型 | 必填 | 说明 |
| --- | --- | --- | --- |
| `capabilityType` | string | 是 | 能力类型，须与所调 API 匹配，否则报 `type mismatch` |
| `userPrompt` | string | 是 | 自定义提示词，最大 8000 字 |
| `fileIdList` | array | 是 | 已上传并解析完成的文档 ID 列表 |
| `stream` | boolean | 是 | 是否流式返回（SSE，行前缀 `data:`） |

响应包含 `output.choices[].message.content`（结果文本）、`finishReason`、`requestId`，以及 `usage` 中的 `inputTokens` / `outputTokens` / `totalTokens`。

Python 调用示例（信息抽取）：

```python
import os, requests

url = "https://dashscope.aliyuncs.com/api/v2/apps/zhiwen-chat/extraction"
headers = {
    "Authorization": os.environ.get("DASHSCOPE_API_KEY"),
    "Content-Type": "application/json",
}
body = {
    "capabilityType": "ENTITY_EXTRACTION",
    "userPrompt": "抽取文档中所有人名、地名和组织机构名，按字典格式输出。",
    "stream": True,
    "fileIdList": ["file_zhiwen_XXX"],
}
with requests.post(url, json=body, headers=headers) as resp:
    for line in resp.iter_lines():
        if line and line.decode().startswith("data:"):
            print(line.decode()[5:].strip())
```

其他接口只需替换 URL 路径、`capabilityType` 和 Prompt。Java（HttpClient + Jackson）示例见各原始 API 文档。

### 文档删除

`POST /zhiwen-file/delete_file`，仅需 `fileId` 一个参数，成功返回 `{"code": 200, "success": true}`。详见 [文档删除](../../raw/_short/document-delete-d6bb2ce2bbea6134.md)。

## 使用限制

- **格式**：PDF / TXT / MD / HTML / DOC / PPT / XLS / PNG / BMP / GIF / JPG / JPEG；文件名后缀不能为空。
- **单文件**：≤ 100MB；PDF ≤ 1000 页；图片分辨率不超过 8192px；不支持加密或损坏的文件。
- **文档数量**：API 单次最多 100 个文档；控制台单次最多 50 个。
- **存储**：免费存储 1 万份文件。
- **Prompt**：最长 8000 字。
- **业务空间**：文档与请求所属 workspace 必须一致，否则报 `file and workspace mismatch`；子账号需具备企业空间权限（`Workspace.AccessDenied`）。

## 计费

按实际 Token 消耗计费，仅开通不收费：

| 输入长度 | 输入（每千 Token） | 输出（每千 Token） |
| --- | --- | --- |
| ≤ 256K | 0.0006 元 | 0.001 元 |
| 256K ＜ 长度 ≤ 10M | 0.0016 元 | 0.0032 元 |

> **注意**：产品介绍中写明当前免费体验，预计 2025 年 12 月 15 日开启正式计费。该时间点可能已变化，请以控制台最新公告为准。

## 常见错误码

完整列表见 [错误码](../../raw/_short/docmining-error-code-d4361ce416c8ad2d.md)，开发中高频遇到的包括：

| code | message | 处理建议 |
| --- | --- | --- |
| `InvalidParameter` | `prompt is empty` / `prompt word count exceeds limit` | 检查 Prompt 非空且 ≤ 8000 字 |
| `InvalidParameter` | `type mismatch` | `capabilityType` 与 API 路径不匹配 |
| `InvalidParameter.File` | `file parsing in progress` | 等待解析完成后重试 |
| `InvalidParameter.File` | `file size/page count/resolution exceeds limit` | 对照上文使用限制裁剪文件 |
| `InvalidParameter` | `File lease_id expired or not exist.` | 重新申请上传租约 |
| `NotFound` | `request path not found` | 核对 API 路径拼写 |

> **注意**：[打标分类](../../raw/_short/document-tagging-1e914ed3d50c3445.md) 的 Java 示例代码构建请求体时遗漏了 `capabilityType` 字段，而参数表将其列为必填（`TAG_CLASSIFY`）。实际调用请始终显式传入该字段，否则会触发 `type mismatch` 或参数缺失错误。另外，摘要生成文档的参数表中 `userPrompt` 示例误用了 NER 抽取提示词，实际应传入摘要类指令（如示例代码中的"用 markdown 格式总结"）。

## 来源文档

- [通义数据挖掘产品介绍](../../raw/application-user-guide/agent-development/application-gallery/tongyi-docmining/docmining-product-introduction.md) · [官网](https://help.aliyun.com/zh/model-studio/docmining-product-introduction)
- [官方应用-通义数据挖掘](../../raw/application-user-guide/agent-development/application-gallery/tongyi-docmining.md) · [官网](https://help.aliyun.com/zh/model-studio/tongyi-docmining)
- [服务接入点](../../raw/_short/docmining-service-access-point-6e723f2f9eeab7a7.md) · [官网](https://help.aliyun.com/zh/model-studio/docmining-service-access-point)
- [API参考](../../raw/application-user-guide/agent-development/application-gallery/tongyi-docmining/docmining-api-reference.md) · [官网](https://help.aliyun.com/zh/model-studio/docmining-api-reference)
- [API概览](../../raw/_short/docmining-api-overview-8c05a1768c37d1d9.md) · [官网](https://help.aliyun.com/zh/model-studio/docmining-api-overview)
- [API目录](../../raw/_short/docmining-api-directory-2c770037d5f54987.md) · [官网](https://help.aliyun.com/zh/model-studio/docmining-api-directory)
- [文档上传](../../raw/_short/document-upload-f328e09efbe5de62.md) · [官网](https://help.aliyun.com/zh/model-studio/document-upload)
- [信息抽取](../../raw/_short/document-information-extraction-ac9ec1d70efc17c7.md) · [官网](https://help.aliyun.com/zh/model-studio/document-information-extraction)
- [文档内容审核](../../raw/_short/document-content-audit-e5d752dfa5ced5e5.md) · [官网](https://help.aliyun.com/zh/model-studio/document-content-audit)
- [打标分类](../../raw/_short/document-tagging-1e914ed3d50c3445.md) · [官网](https://help.aliyun.com/zh/model-studio/document-tagging)
- [摘要生成](../../raw/_short/document-summary-generation-02e2c8de3e74879a.md) · [官网](https://help.aliyun.com/zh/model-studio/document-summary-generation)
- [文档删除](../../raw/_short/document-delete-d6bb2ce2bbea6134.md) · [官网](https://help.aliyun.com/zh/model-studio/document-delete)
- [错误码](../../raw/_short/docmining-error-code-d4361ce416c8ad2d.md) · [官网](https://help.aliyun.com/zh/model-studio/docmining-error-code)


