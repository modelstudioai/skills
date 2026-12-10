# agent development tongyi docmining

通义数据挖掘是百炼应用广场中的官方文档处理应用，基于通义大模型提供信息抽取、内容审核、分类打标和摘要生成能力。它通过 DashScope HTTP 接口（`/api/v2/apps/zhiwen-*`）对外服务，典型流程是「上传文档 → 拿到 fileId → 调用能力接口」。本页汇总接入点、参数、调用方式与限制，便于开发者直接对接。

## 功能与接口一览

能力清单见 [通义数据挖掘产品介绍](../../raw/application-user-guide/agent-development/application-gallery/tongyi-docmining/docmining-product-introduction.md) 与 [API概览](../../raw/_short/docmining-api-overview-8c05a1768c37d1d9.md)。

| 能力 | 路径（相对接入点） | capabilityType |
| --- | --- | --- |
| 申请上传租约 | `POST /zhiwen-file/apply_upload_lease` | — |
| 提交解析文档 | `POST /zhiwen-file/submit_parse_file` | — |
| 信息抽取 | `POST /zhiwen-chat/extraction` | `BID_EXTRACTION`（招投标）/ `RESUME_EXTRACTION`（简历）/ `ENTITY_EXTRACTION`（实体） |
| 文档内容审核 | `POST /zhiwen-chat/audit` | `CONTENT_REVIEW` |
| 打标分类 | `POST /zhiwen-chat/tagging` | `TAG_CLASSIFY` |
| 摘要生成 | `POST /zhiwen-chat/summary` | `SUMMARY_GEN` |
| 文档删除 | `POST /zhiwen-file/delete_file` | — |

四个 `zhiwen-chat/*` 能力接口的请求/返回结构完全一致，差异仅在 `capabilityType` 与 `userPrompt`。

## 接入点与鉴权

依据 [服务接入点](../../raw/_short/docmining-service-access-point-6e723f2f9eeab7a7.md)：

- 地域：华北2（北京），`cn-beijing`
- 公网基址：`https://dashscope.aliyuncs.com/api/v2/apps/`
- VPC 接入：无

请求头：

```
Authorization: <DASHSCOPE_API_KEY>
Content-Type: application/json
```

注意 `Authorization` 直接放 API Key 原文，示例代码中未加 `Bearer ` 前缀。首次使用需在控制台应用广场的「通义数据挖掘」卡片中点击**免费开通**，再通过**效果调试**验证 Prompt 效果。

> **注意**：接入点文档章节标题为「亚太」，但实际仅列出 `cn-beijing` 一个地域，暂无其他地域或 VPC 地址可用。

## 使用方式

### 1. 文档上传（三步式）

详见 [文档上传](../../raw/_short/document-upload-f328e09efbe5de62.md)。

1. **申请租约** `POST /zhiwen-file/apply_upload_lease`，入参 `fileName`（含后缀）、`sizeBytes`、`md5`，均必填。返回 `data.param.url`、`data.param.method`（`PUT`）、`data.param.headers`（`x-bailian-extra`、`Content-Type`）以及 `data.lease_id`。
2. **上传到 OSS**：用上一步返回的预签名 URL 与 method，原样带上 `x-bailian-extra` 和 `Content-Type` 两个 Header，PUT 上传文件二进制。Header 值必须与租约返回值一致，否则上传失败。
3. **提交解析** `POST /zhiwen-file/submit_parse_file`，入参 `leaseId`。解析完成后得到 `file_zhiwen_XXX` 形式的 fileId，供后续能力接口使用。

> **注意**：原文第 3 步「提交解析文档」的返回参数表为空，`fileId` 的具体字段名需以实际响应为准；租约有有效期，过期会返回 `File lease_id expired or not exist.`，需重新申请。

### 2. 调用能力接口

以信息抽取为例（[信息抽取](../../raw/_short/document-information-extraction-ac9ec1d70efc17c7.md)）：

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
    if body["stream"]:
        for line in resp.iter_lines():
            if line:
                line = line.decode("utf-8")
                if line.startswith("data:"):
                    print(line[5:].strip())
    else:
        print(resp.json())
```

流式响应为 SSE，每行以 `data:` 开头；非流式直接返回 JSON。审核、打标、摘要只需替换 URL 与 `capabilityType`，可分别参考 [文档内容审核](../../raw/_short/document-content-audit-e5d752dfa5ced5e5.md)、[打标分类](../../raw/_short/document-tagging-1e914ed3d50c3445.md)、[摘要生成](../../raw/_short/document-summary-generation-02e2c8de3e74879a.md)。

### 3. 清理文档

`POST /zhiwen-file/delete_file`，入参仅 `fileId`；返回 `code` / `request_id` / `success` / `message`。参见 [文档删除](../../raw/_short/document-delete-d6bb2ce2bbea6134.md)。

## 关键参数

能力接口（`zhiwen-chat/*`）请求体，四个字段全部必填：

| 参数 | 类型 | 说明 |
| --- | --- | --- |
| `capabilityType` | string | 能力类型枚举，见上表；不匹配报 `type mismatch` |
| `userPrompt` | string | 自定义提示词，最大 8000 字；为空报 `prompt is empty` |
| `fileIdList` | array\<string\> | 已解析完成的文档 ID 列表，单次最多 100 个 |
| `stream` | boolean | 是否流式返回 |

返回结构：

| 字段 | 说明 |
| --- | --- |
| `output.choices[].finishReason` | 结束原因 |
| `output.choices[].message.role` / `.content` | 角色与文本内容 |
| `requestId` | 请求 ID，排障时提供 |
| `usage.inputTokens` / `outputTokens` / `totalTokens` | Token 消耗，用于计费核对 |

文件类接口返回统一为 `code` / `data` / `requestId`（删除接口为 `request_id`）/ `success` / `message`。

> **注意**：文档间存在示例不一致——[摘要生成](../../raw/_short/document-summary-generation-02e2c8de3e74879a.md) 的参数表把 `userPrompt` 示例写成了 NER 抽取提示词（与其 Python 示例中的「总结文档」不符）；[打标分类](../../raw/_short/document-tagging-1e914ed3d50c3445.md) 的 Java 示例遗漏了必填的 `capabilityType`。以参数表和 Python 示例为准。

## 限制

- **格式**：PDF / TXT / MD / HTML / DOC / PPT / XLS / PNG / BMP / GIF / JPG / JPEG。
- **单文件**：≤ 100MB；PDF ≤ 1000 页；图片分辨率不超过 8192px（该限制仅在错误码文档中给出）。
- **文档数量**：API 单次最多 100 个文档；控制台单次最多 50 个。
- **提示词**：≤ 8000 字。
- **存储**：免费存储 1 万份文件。
- **状态约束**：文档解析中调用会返回 `file parsing in progress`，需轮询/重试；文档必须与请求所在业务空间一致，否则 `file and workspace mismatch`；子账号需具备企业空间权限，否则 `Workspace.AccessDenied`。

## 计费

按实际 Token 消耗计费，仅开通不收费：

| 输入长度 | 输入（元/千 Token） | 输出（元/千 Token） |
| --- | --- | --- |
| ≤ 256K | 0.0006 | 0.001 |
| 256K < 长度 ≤ 10M | 0.0016 | 0.0032 |

> **注意**：产品介绍中写明「当前免费体验，预计于 2025 年 12 月 15 日开启正式计费」，该时间点为预计值，实际计费状态请以控制台与最新官方公告为准。

## 常见错误码

摘自 [错误码](../../raw/_short/docmining-error-code-d4361ce416c8ad2d.md)：

| HTTP | code | message | 处理建议 |
| --- | --- | --- | --- |
| 400 | `InvalidParameter` | `prompt is empty` / `prompt word count exceeds limit` | 检查提示词非空且 ≤ 8000 字 |
| 400 | `InvalidParameter` | `type mismatch` | 核对 `capabilityType` 与接口是否匹配 |
| 400 | `InvalidParameter` | `file empty or not exist` / `file and workspace mismatch` | 核对 fileId 与业务空间 |
| 400 | `InvalidParameter` | `File lease_id expired or not exist.` | 重新申请上传租约 |
| 400 | `InvalidParameter.File` | `file size/page count/resolution exceeds limit` | 按上文限制裁剪文档 |
| 400 | `InvalidParameter.File` | `file parsing in progress` / `file parsing failed` / `file processing timeout` | 等待或重试 |
| 400 | `InvalidParameter.File` | `exceeds max file upload limit` | 单次文档数降至 100 以内 |
| 404 | `NotFound` | `request path not found` | 检查是否漏掉 `/api/v2/apps` 前缀 |
| 500 | `InternalError` | `internal error` 等 | 携带 `requestId` 重试或反馈 |

## 来源文档

- [官方应用-通义数据挖掘](../../raw/application-user-guide/agent-development/application-gallery/tongyi-docmining.md) · [官网](https://help.aliyun.com/zh/model-studio/tongyi-docmining)
- [通义数据挖掘产品介绍](../../raw/application-user-guide/agent-development/application-gallery/tongyi-docmining/docmining-product-introduction.md) · [官网](https://help.aliyun.com/zh/model-studio/docmining-product-introduction)
- [服务接入点](../../raw/_short/docmining-service-access-point-6e723f2f9eeab7a7.md) · [官网](https://help.aliyun.com/zh/model-studio/docmining-service-access-point)
- [API参考](../../raw/application-user-guide/agent-development/application-gallery/tongyi-docmining/docmining-api-reference.md) · [官网](https://help.aliyun.com/zh/model-studio/docmining-api-reference)
- [API概览](../../raw/_short/docmining-api-overview-8c05a1768c37d1d9.md) · [官网](https://help.aliyun.com/zh/model-studio/docmining-api-overview)
- [信息抽取](../../raw/_short/document-information-extraction-ac9ec1d70efc17c7.md) · [官网](https://help.aliyun.com/zh/model-studio/document-information-extraction)
- [API目录](../../raw/_short/docmining-api-directory-2c770037d5f54987.md) · [官网](https://help.aliyun.com/zh/model-studio/docmining-api-directory)
- [文档上传](../../raw/_short/document-upload-f328e09efbe5de62.md) · [官网](https://help.aliyun.com/zh/model-studio/document-upload)
- [文档内容审核](../../raw/_short/document-content-audit-e5d752dfa5ced5e5.md) · [官网](https://help.aliyun.com/zh/model-studio/document-content-audit)
- [打标分类](../../raw/_short/document-tagging-1e914ed3d50c3445.md) · [官网](https://help.aliyun.com/zh/model-studio/document-tagging)
- [错误码](../../raw/_short/docmining-error-code-d4361ce416c8ad2d.md) · [官网](https://help.aliyun.com/zh/model-studio/docmining-error-code)
- [摘要生成](../../raw/_short/document-summary-generation-02e2c8de3e74879a.md) · [官网](https://help.aliyun.com/zh/model-studio/document-summary-generation)
- [文档删除](../../raw/_short/document-delete-d6bb2ce2bbea6134.md) · [官网](https://help.aliyun.com/zh/model-studio/document-delete)


