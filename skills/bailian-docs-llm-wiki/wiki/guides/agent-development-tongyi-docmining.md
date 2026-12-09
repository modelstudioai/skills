# agent development tongyi docmining

通义数据挖掘是百炼平台应用广场中的官方文档处理应用，基于通义大模型提供信息抽取、内容审核、分类打标和摘要生成四类能力。它通过 DashScope HTTP 接口（`/api/v2/apps/zhiwen-*`）对外服务，开发者先上传文档获得 `fileId`，再以自定义 Prompt 驱动各类分析任务，支持流式与非流式返回。本文汇总接入方式、API 参数、限制与常见错误码，便于快速集成。

## 功能概览

根据 [通义数据挖掘产品介绍](../../raw/application-user-guide/agent-development/application-gallery/tongyi-docmining/docmining-product-introduction.md)，核心功能如下：

| 功能 | 说明 |
| --- | --- |
| 文档管理 | 文档上传、文档删除 |
| 信息抽取 | 按指定字段列表在文档中搜索并抽取（招投标 / 简历 / 实体抽取） |
| 内容审核 | 按指定审核规则检测内容风险，输出结构化审核结果 |
| 分类打标 | 按指定标签对文档分类打标 |
| 摘要生成 | 生成要点总结 |

控制台体验路径：百炼控制台 → 应用广场 → **通义数据挖掘**卡片 → 首次使用点击**免费开通** → **效果调试**。控制台调试页面中的示例 Prompt 可直接复用到 API 的 `userPrompt` 参数。

## 接入方式

- 协议：DashScope HTTP 接口，调用前需申请百炼 API Key。
- 鉴权：请求头 `Authorization: <DASHSCOPE_API_KEY>`，`Content-Type: application/json`。
- 接入点（见 [服务接入点](../../raw/_short/docmining-service-access-point-6e723f2f9eeab7a7.md)）：华北2（北京），公网地址 `https://dashscope.aliyuncs.com/api/v2/apps/`，暂无 VPC 接入地址。

完整 URL = 接入点 + API 路径，例如 `https://dashscope.aliyuncs.com/api/v2/apps/zhiwen-chat/extraction`。

## API 目录

依据 [API概览](../../raw/_short/docmining-api-overview-8c05a1768c37d1d9.md)：

| API | 路径（POST） | capabilityType |
| --- | --- | --- |
| 申请上传租约 | `/zhiwen-file/apply_upload_lease` | — |
| 提交解析文档 | `/zhiwen-file/submit_parse_file` | — |
| 信息抽取 | `/zhiwen-chat/extraction` | `BID_EXTRACTION` / `RESUME_EXTRACTION` / `ENTITY_EXTRACTION` |
| 内容审核 | `/zhiwen-chat/audit` | `CONTENT_REVIEW` |
| 打标分类 | `/zhiwen-chat/tagging` | `TAG_CLASSIFY` |
| 摘要生成 | `/zhiwen-chat/summary` | `SUMMARY_GEN` |
| 文档删除 | `/zhiwen-file/delete_file` | — |

### 文档上传（三步流程）

详见 [文档上传](../../raw/_short/document-upload-f328e09efbe5de62.md)：

1. **申请上传租约**：`POST /zhiwen-file/apply_upload_lease`，必填 `fileName`（含后缀）、`sizeBytes`、`md5`。返回 `data.param.url`（OSS 预签名 URL）、`data.param.method`（PUT）、`data.param.headers`（`x-bailian-extra`、`Content-Type`）以及 `data.lease_id`。
2. **上传文档到 OSS**：使用上一步返回的 URL、method 和 headers，将本地文件以 PUT 方式直传 OSS。headers 必须与租约返回值完全一致，否则上传失败。
3. **提交解析**：`POST /zhiwen-file/submit_parse_file`，传入 `leaseId`，解析完成后获得 `fileId`（格式 `file_zhiwen_XXX`）。

> **注意**：租约有有效期，过期或不存在时返回 `File lease_id expired or not exist.`，需重新申请租约。文档解析为异步过程，解析未完成即发起对话会返回 `file parsing in progress`，应轮询或稍后重试。

### 分析类 API 通用参数

四个分析接口（extraction / audit / tagging / summary）请求体结构一致：

| 参数 | 类型 | 必填 | 说明 |
| --- | --- | --- | --- |
| `capabilityType` | string | 是 | 能力类型，须与所调 API 匹配，否则报 `type mismatch` |
| `userPrompt` | string | 是 | 自定义提示词，最大 8000 字 |
| `fileIdList` | array | 是 | 文档 ID 列表，元素格式 `file_zhiwen_XXX` |
| `stream` | boolean | 是 | 是否流式返回；流式响应为 SSE，每行以 `data:` 前缀 |

返回体包含 `output.choices[].message.content`（结果文本）、`finishReason`、`requestId`，以及 `usage.inputTokens / outputTokens / totalTokens`（用于计费核对）。

Python 调用示例（信息抽取，其他接口只需替换 URL 与 `capabilityType`）：

```python
import os, requests

url = "https://dashscope.aliyuncs.com/api/v2/apps/zhiwen-chat/extraction"
headers = {
    "Authorization": os.environ["DASHSCOPE_API_KEY"],
    "Content-Type": "application/json",
}
body = {
    "capabilityType": "ENTITY_EXTRACTION",
    "userPrompt": "从文档中抽取所有人名、地名和组织机构名，按字典格式输出。",
    "stream": True,
    "fileIdList": ["file_zhiwen_XXX"],
}
with requests.post(url, json=body, headers=headers) as resp:
    for line in resp.iter_lines():
        if line and line.decode().startswith("data:"):
            print(line.decode()[5:].strip())
```

> **注意**：[打标分类](../../raw/_short/document-tagging-1e914ed3d50c3445.md) 的 Java 示例代码构建请求体时遗漏了 `capabilityType` 字段，与其参数表（必填 `TAG_CLASSIFY`）矛盾。实际调用请以参数表为准，务必传入 `capabilityType`，否则会触发 `type mismatch` 错误。另外 [摘要生成](../../raw/_short/document-summary-generation-02e2c8de3e74879a.md) 参数表中的 `userPrompt` 示例误用了 NER 抽取文案，参考其代码示例中的摘要 Prompt 即可。

### 文档删除

`POST /zhiwen-file/delete_file`，仅需 `fileId`。成功返回 `{"code": 200, "success": true, ...}`。已删除的文档再次使用会返回 `file deleted`。

## 使用限制

- **格式**：PDF / TXT / MD / HTML / DOC / PPT / XLS / PNG / BMP / GIF / JPG / JPEG；文件名后缀不能为空。
- **单文件**：≤ 100MB；PDF ≤ 1000 页；图片分辨率 ≤ 8192px；不支持加密或损坏文件。
- **文档数量**：API 单次对话最多 100 个文档；控制台单次最多 50 个。
- **存储**：免费存储 1 万份文件。
- **Prompt**：`userPrompt` 最长 8000 字。
- **业务空间隔离**：文档必须在当前请求所属业务空间下上传，跨空间使用报 `file and workspace mismatch`；子账号需具备企业空间权限（`Workspace.AccessDenied`）。

## 计费

按实际 Token 消耗计费，仅开通不收费：

| 输入长度 | 输入（元/千Token） | 输出（元/千Token） |
| --- | --- | --- |
| ≤ 256K | 0.0006 | 0.001 |
| 256K ~ 10M | 0.0016 | 0.0032 |

> **注意**：产品文档标注"当前免费体验，预计于 2025 年 12 月 15 日开启正式计费"。该日期为文档撰写时的预估，实际计费起始时间以官方公告为准，集成前请确认最新计费状态。

## 常见错误码

摘自 [错误码-通义数据挖掘](../../raw/_short/docmining-error-code-d4361ce416c8ad2d.md)，开发中最常遇到的几类：

| HTTP | code | message | 处理建议 |
| --- | --- | --- | --- |
| 400 | InvalidParameter | [prompt](prompt.md) is empty / [prompt](prompt.md) word count exceeds limit | 检查 `userPrompt` 非空且 ≤ 8000 字 |
| 400 | InvalidParameter | type mismatch | `capabilityType` 与 API 路径不匹配 |
| 400 | InvalidParameter | file empty or not exist / file and workspace mismatch | 核对 `fileId` 及所属业务空间 |
| 400 | InvalidParameter.File | file size / page count / resolution exceeds limit | 遵守 100MB / 1000 页 / 8192px 限制 |
| 400 | InvalidParameter.File | file parsing in progress / file processing timeout | 等待解析完成或重试 |
| 400 | InvalidParameter | File lease_id expired or not exist | 重新申请上传租约 |
| 404 | NotFound | request path not found | 检查 API 路径拼写 |
| 500 | InternalError | internal error | 服务端异常，建议重试并携带 `requestId` 反馈 |

## 来源文档

- [官方应用-通义数据挖掘](../../raw/application-user-guide/agent-development/application-gallery/tongyi-docmining.md) · [官网](https://help.aliyun.com/zh/model-studio/tongyi-docmining)
- [API参考](../../raw/application-user-guide/agent-development/application-gallery/tongyi-docmining/docmining-api-reference.md) · [官网](https://help.aliyun.com/zh/model-studio/docmining-api-reference)
- [通义数据挖掘产品介绍](../../raw/application-user-guide/agent-development/application-gallery/tongyi-docmining/docmining-product-introduction.md) · [官网](https://help.aliyun.com/zh/model-studio/docmining-product-introduction)
- [API概览](../../raw/_short/docmining-api-overview-8c05a1768c37d1d9.md) · [官网](https://help.aliyun.com/zh/model-studio/docmining-api-overview)
- [服务接入点](../../raw/_short/docmining-service-access-point-6e723f2f9eeab7a7.md) · [官网](https://help.aliyun.com/zh/model-studio/docmining-service-access-point)
- [API目录](../../raw/_short/docmining-api-directory-2c770037d5f54987.md) · [官网](https://help.aliyun.com/zh/model-studio/docmining-api-directory)
- [文档上传](../../raw/_short/document-upload-f328e09efbe5de62.md) · [官网](https://help.aliyun.com/zh/model-studio/document-upload)
- [文档内容审核](../../raw/_short/document-content-audit-e5d752dfa5ced5e5.md) · [官网](https://help.aliyun.com/zh/model-studio/document-content-audit)
- [信息抽取](../../raw/_short/document-information-extraction-ac9ec1d70efc17c7.md) · [官网](https://help.aliyun.com/zh/model-studio/document-information-extraction)
- [打标分类](../../raw/_short/document-tagging-1e914ed3d50c3445.md) · [官网](https://help.aliyun.com/zh/model-studio/document-tagging)
- [摘要生成](../../raw/_short/document-summary-generation-02e2c8de3e74879a.md) · [官网](https://help.aliyun.com/zh/model-studio/document-summary-generation)
- [文档删除](../../raw/_short/document-delete-d6bb2ce2bbea6134.md) · [官网](https://help.aliyun.com/zh/model-studio/document-delete)
- [错误码](../../raw/_short/docmining-error-code-d4361ce416c8ad2d.md) · [官网](https://help.aliyun.com/zh/model-studio/docmining-error-code)


