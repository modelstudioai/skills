# agent development tongyi docmining

通义数据挖掘是百炼应用广场中基于通义大模型构建的文档处理官方应用，提供信息抽取、内容审核、分类打标和摘要生成四大核心能力。开发者通过 DashScope HTTP API 上传文档并调用对应能力接口，即可对 PDF、Office、图片等多种格式文件进行结构化处理。本文汇总其功能概览、API 接入方式、关键参数及使用限制，供集成开发参考。

## 支持的功能与能力类型

根据 [通义数据挖掘产品介绍](../../raw/application-user-guide/agent-development/application-gallery/tongyi-docmining/docmining-product-introduction.md)，应用包含以下功能模块：

| 功能 | capabilityType 枚举值 | API 路径后缀 |
|------|----------------------|-------------|
| 信息抽取（招投标） | `BID_EXTRACTION` | `/zhiwen-chat/extraction` |
| 信息抽取（简历） | `RESUME_EXTRACTION` | `/zhiwen-chat/extraction` |
| 信息抽取（实体） | `ENTITY_EXTRACTION` | `/zhiwen-chat/extraction` |
| 内容审核 | `CONTENT_REVIEW` | `/zhiwen-chat/audit` |
| 分类打标 | `TAG_CLASSIFY` | `/zhiwen-chat/tagging` |
| 摘要生成 | `SUMMARY_GEN` | `/zhiwen-chat/summary` |

此外还有文档管理接口：文档上传（`/zhiwen-file/apply_upload_lease` + `/zhiwen-file/submit_parse_file`）和文档删除（`/zhiwen-file/delete_file`）。

## 服务接入点与鉴权

所有 API 统一使用 DashScope HTTP 接口，基础地址为：

```
https://dashscope.aliyuncs.com/api/v2/apps/
```

当前仅支持华北2（北京）地域公网接入，无 VPC 接入地址。详见 [服务接入点](../../raw/_short/docmining-service-access-point-6e723f2f9eeab7a7.md)。

请求头需携带：

```
Authorization: <DASHSCOPE_API_KEY>
Content-Type: application/json
```

API Key 需在百炼控制台申请。

## 文档上传流程

文档上传采用三步式租约机制（参见 [文档上传](../../raw/_short/document-upload-f328e09efbe5de62.md)）：

1. **申请上传租约** — `POST /zhiwen-file/apply_upload_lease`，传入 `fileName`、`sizeBytes`、`md5`，返回预签名 URL 和 `lease_id`。
2. **上传文件到 OSS** — 使用返回的 `data.param.url`、`method`（PUT）及 `headers`（含 `x-bailian-extra` 和 `Content-Type`）将本地文件上传。
3. **提交解析** — `POST /zhiwen-file/submit_parse_file`，传入 `leaseId`，触发文档解析，返回 `fileId`（格式 `file_zhiwen_XXX`）。

后续所有能力接口均通过 `fileIdList` 引用已上传文档。

## 能力接口通用参数

四个能力接口（extraction / audit / tagging / summary）共享相同的请求结构：

| 参数 | 类型 | 必填 | 说明 |
|------|------|------|------|
| `capabilityType` | string | 是 | 能力类型枚举，见上表 |
| `userPrompt` | string | 是 | 自定义提示词，最大 8000 字 |
| `fileIdList` | array | 是 | 已上传文档 ID 列表 |
| `stream` | boolean | 是 | 是否流式返回（SSE 格式，`data:` 前缀） |

响应体统一包含 `output.choices[].message.content`（结果文本）、`requestId` 和 `usage`（inputTokens / outputTokens / totalTokens）。

### 调用示例（Python，信息抽取）

```python
import os, requests

url = "https://dashscope.aliyuncs.com/api/v2/apps/zhiwen-chat/extraction"
headers = {
    "Authorization": os.environ.get("DASHSCOPE_API_KEY"),
    "Content-Type": "application/json"
}
body = {
    "capabilityType": "ENTITY_EXTRACTION",
    "userPrompt": "从文档中抽取所有人名、地名和组织机构名，以字典格式输出。",
    "stream": True,
    "fileIdList": ["file_zhiwen_XXX"]
}

with requests.post(url, json=body, headers=headers) as resp:
    for line in resp.iter_lines():
        if line and line.decode().startswith("data:"):
            print(line.decode()[5:].strip())
```

完整多语言示例参见 [信息抽取](../../raw/_short/document-information-extraction-ac9ec1d70efc17c7.md)。

## 使用限制

| 维度 | 限制 |
|------|------|
| 支持格式 | PDF / TXT / MD / HTML / DOC / PPT / XLS / PNG / BMP / GIF / JPG / JPEG |
| 单文件大小 | ≤ 100 MB |
| PDF 页数 | ≤ 1000 页 |
| 图片分辨率 | ≤ 8192 px |
| 单次对话文档数 | API 最多 100 个；控制台最多 50 个 |
| 免费存储总量 | 1 万份文件 |
| 提示词长度 | ≤ 8000 字 |

## 计费说明

按实际 Token 消耗计费，分两档：

| 输入长度 | 输入价格（每千 Token） | 输出价格（每千 Token） |
|----------|----------------------|----------------------|
| ≤ 256K | 0.0006 元 | 0.001 元 |
| 256K < 长度 ≤ 10M | 0.0016 元 | 0.0032 元 |

> **注意**：产品介绍中标注"当前免费体验，预计于 2025 年 12 月 15 日开启正式计费"。该日期可能随产品迭代调整，请以控制台最新公告为准。

## 常见错误码

开发集成时需关注的关键错误（完整列表见 [错误码](../../raw/_short/docmining-error-code-d4361ce416c8ad2d.md)）：

| 错误码 | 含义 | 处理建议 |
|--------|------|----------|
| `InvalidParameter` / prompt is empty | 提示词为空 | 检查 `userPrompt` 是否正确传递 |
| `InvalidParameter` / type mismatch | capabilityType 不匹配 | 确认枚举值与 API 路径对应 |
| `InvalidParameter.File` / file parsing in progress | 文档仍在解析 | 等待解析完成后重试 |
| `InvalidParameter` / File lease_id expired | 租约过期 | 重新申请上传租约 |
| `InvalidParameter.File` / file size exceeds limit | 文件超 100 MB | 压缩或拆分文件 |
| `Workspace.AccessDenied` | 子账号无权限 | 开通企业空间权限 |

> **注意**：摘要生成接口的参数表中 `userPrompt` 示例值误用了 NER 场景的提示词，实际使用时应替换为摘要相关指令（如"用 markdown 格式总结文档要点"），代码示例中的 prompt 是正确的。

## 来源文档

- [官方应用-通义数据挖掘](../../raw/application-user-guide/agent-development/application-gallery/tongyi-docmining.md) · [官网](https://help.aliyun.com/zh/model-studio/tongyi-docmining)
- [通义数据挖掘产品介绍](../../raw/application-user-guide/agent-development/application-gallery/tongyi-docmining/docmining-product-introduction.md) · [官网](https://help.aliyun.com/zh/model-studio/docmining-product-introduction)
- [API参考](../../raw/application-user-guide/agent-development/application-gallery/tongyi-docmining/docmining-api-reference.md) · [官网](https://help.aliyun.com/zh/model-studio/docmining-api-reference)
- [API概览](../../raw/_short/docmining-api-overview-8c05a1768c37d1d9.md) · [官网](https://help.aliyun.com/zh/model-studio/docmining-api-overview)
- [服务接入点](../../raw/_short/docmining-service-access-point-6e723f2f9eeab7a7.md) · [官网](https://help.aliyun.com/zh/model-studio/docmining-service-access-point)
- [信息抽取](../../raw/_short/document-information-extraction-ac9ec1d70efc17c7.md) · [官网](https://help.aliyun.com/zh/model-studio/document-information-extraction)
- [API目录](../../raw/_short/docmining-api-directory-2c770037d5f54987.md) · [官网](https://help.aliyun.com/zh/model-studio/docmining-api-directory)
- [文档上传](../../raw/_short/document-upload-f328e09efbe5de62.md) · [官网](https://help.aliyun.com/zh/model-studio/document-upload)
- [打标分类](../../raw/_short/document-tagging-1e914ed3d50c3445.md) · [官网](https://help.aliyun.com/zh/model-studio/document-tagging)
- [文档内容审核](../../raw/_short/document-content-audit-e5d752dfa5ced5e5.md) · [官网](https://help.aliyun.com/zh/model-studio/document-content-audit)
- [摘要生成](../../raw/_short/document-summary-generation-02e2c8de3e74879a.md) · [官网](https://help.aliyun.com/zh/model-studio/document-summary-generation)
- [文档删除](../../raw/_short/document-delete-d6bb2ce2bbea6134.md) · [官网](https://help.aliyun.com/zh/model-studio/document-delete)
- [错误码](../../raw/_short/docmining-error-code-d4361ce416c8ad2d.md) · [官网](https://help.aliyun.com/zh/model-studio/docmining-error-code)


