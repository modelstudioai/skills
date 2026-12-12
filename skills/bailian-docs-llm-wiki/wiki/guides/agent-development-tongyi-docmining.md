# agent development tongyi docmining

通义数据挖掘是百炼应用广场中的官方文档处理应用，基于通义大模型提供信息抽取、内容审核、分类打标和摘要生成能力。它通过 DashScope HTTP 接口（`/api/v2/apps/zhiwen-*`）对外服务，典型流程为「上传文档 → 拿到 fileId → 调用能力接口 → 按需删除文档」。本页汇总接入方式、参数约定、限制与常见错误，便于开发者快速集成。

## 功能与能力类型

应用整体功能与计费说明见 [通义数据挖掘产品介绍](../../raw/application-user-guide/agent-development/application-gallery/tongyi-docmining/docmining-product-introduction.md)，接口清单见 [API概览](../../raw/_short/docmining-api-overview-8c05a1768c37d1d9.md)。

| 能力 | 路径（相对接入点） | `capabilityType` |
| --- | --- | --- |
| 文档上传（申请租约） | `POST /zhiwen-file/apply_upload_lease` | — |
| 文档上传（提交解析） | `POST /zhiwen-file/submit_parse_file` | — |
| 信息抽取 | `POST /zhiwen-chat/extraction` | `BID_EXTRACTION`（招投标）/ `RESUME_EXTRACTION`（简历）/ `ENTITY_EXTRACTION`（实体） |
| 文档内容审核 | `POST /zhiwen-chat/audit` | `CONTENT_REVIEW` |
| 打标分类 | `POST /zhiwen-chat/tagging` | `TAG_CLASSIFY` |
| 摘要生成 | `POST /zhiwen-chat/summary` | `SUMMARY_GEN` |
| 文档删除 | `POST /zhiwen-file/delete_file` | — |

## 接入点与鉴权

据 [服务接入点](../../raw/_short/docmining-service-access-point-6e723f2f9eeab7a7.md)，当前仅提供华北2（北京）`cn-beijing`：

- 公网 Base URL：`https://dashscope.aliyuncs.com/api/v2/apps/`
- VPC 接入地址：无

请求头：

```
Authorization: <DASHSCOPE_API_KEY>
Content-Type: application/json
```

注意 `Authorization` 直接填 API Key（官方示例未使用 `Bearer ` 前缀）。文档与业务空间（workspace）绑定，跨空间使用 fileId 会报 `file and workspace mismatch`。

## 使用方式

### 1. 上传文档（三步式）

详见 [文档上传](../../raw/_short/document-upload-f328e09efbe5de62.md)。

1. **申请租约**：`POST /zhiwen-file/apply_upload_lease`，入参 `fileName`（含后缀）、`sizeBytes`、`md5`，均必填。返回 `data.param.url` / `data.param.method`（`PUT`）/ `data.param.headers`（`x-bailian-extra`、`Content-Type`）以及 `data.lease_id`，上传方式为 `OSS.PreSignedUrl`。
2. **上传到 OSS**：按返回的 `method` 与 `headers` 原样发起请求，body 为文件二进制。header 必须与租约返回值完全一致，否则签名校验失败。预签名 URL 有有效期（示例中约 100 分钟量级），过期需重新申请租约。
3. **提交解析**：`POST /zhiwen-file/submit_parse_file`，入参 `leaseId`。解析完成后得到 `file_zhiwen_XXX` 形式的 fileId，供后续能力接口使用。

> **注意**：文档上传页的「提交解析文档」返回参数表在原文中被截断，fileId 字段名需以实际响应为准；各能力接口示例均说明 fileId 来自「文档上传 API 返回的 fileId 字段」。解析是异步的，未完成时调用能力接口会返回 `file parsing in progress`，需轮询/重试。

### 2. 调用能力接口

四个能力接口请求体结构完全一致（`capabilityType`、`userPrompt`、`fileIdList`、`stream` 全部必填），返回结构也一致。以信息抽取为例（参见 [信息抽取](../../raw/_short/document-information-extraction-ac9ec1d70efc17c7.md)）：

```python
import os, requests

url = "https://dashscope.aliyuncs.com/api/v2/apps/zhiwen-chat/extraction"
headers = {
    "Authorization": os.environ["DASHSCOPE_API_KEY"],
    "Content-Type": "application/json",
}
body = {
    "capabilityType": "ENTITY_EXTRACTION",
    "userPrompt": "抽取文档中所有人名、地名、组织机构名，按字典格式输出。",
    "fileIdList": ["file_zhiwen_XXX"],
    "stream": True,
}
with requests.post(url, json=body, headers=headers) as resp:
    if body["stream"]:
        for line in resp.iter_lines():
            if line and line.decode("utf-8").startswith("data:"):
                print(line.decode("utf-8")[5:].strip())
    else:
        print(resp.json())
```

切换能力只需替换 URL 与 `capabilityType`：审核 `audit` + `CONTENT_REVIEW`、打标 `tagging` + `TAG_CLASSIFY`、摘要 `summary` + `SUMMARY_GEN`。`userPrompt` 是业务定制的主要入口（字段列表、审核规则、标签体系、摘要格式都写在 prompt 里），可参考控制台「效果调试」页面的示例 prompt。

流式响应为 SSE，每行以 `data:` 开头，需自行剥离前缀后解析 JSON。

### 3. 删除文档

`POST /zhiwen-file/delete_file`，入参仅 `fileId`；返回 `code`、`request_id`、`success`、`message`。详见 [文档删除](../../raw/_short/document-delete-d6bb2ce2bbea6134.md)。

## 关键参数与返回结构

**能力接口请求参数**

| 参数 | 类型 | 必填 | 说明 |
| --- | --- | --- | --- |
| `capabilityType` | string | 是 | 必须与所调路径匹配，否则报 `type mismatch` |
| `userPrompt` | string | 是 | 不可为空，最大 8000 字 |
| `fileIdList` | array\<string\> | 是 | `file_zhiwen_XXX` 列表，单次最多 100 个文档 |
| `stream` | boolean | 是 | `true` 走 SSE 流式；`false` 返回完整 JSON |

**能力接口返回**

- `output.choices[]`：`finishReason`、`message.role`、`message.content`
- `usage`：`inputTokens` / `outputTokens` / `totalTokens`（用于计费核对）
- `requestId`：排障时提供给支持人员

> **注意**：文件类接口（上传/删除）返回的是 `code` / `success` / `message` 风格，且删除接口用 `request_id`（下划线），能力接口用 `requestId`（驼峰）。封装 SDK 时需区分两套响应模型。

## 限制

来自产品介绍与 [错误码](../../raw/_short/docmining-error-code-d4361ce416c8ad2d.md)：

- **格式**：PDF / TXT / MD / HTML / DOC / PPT / XLS / PNG / BMP / GIF / JPG / JPEG；文件名后缀不可为空。
- **单文件**：≤ 100MB；PDF ≤ 1000 页；图片分辨率不超过 8192px。
- **文档数量**：单次对话最多 100 个文档；控制台单次最多 50 个。
- **存储**：免费存储 1 万份文件。
- **Prompt**：≤ 8000 字。
- **内容要求**：文档内容不可为空、不可加密或损坏。

> **注意**：8192px 图片分辨率上限与 8000 字 prompt 上限只出现在错误码文档中，产品介绍的「使用限制」未列出；以错误码文档为实际约束。

## 计费

按实际 Token 消耗计费，输入长度分档：

| 输入长度 | 输入（每千 Token） | 输出（每千 Token） |
| --- | --- | --- |
| ≤ 256K | 0.0006 元 | 0.001 元 |
| 256K < 长度 ≤ 10M | 0.0016 元 | 0.0032 元 |

仅开通服务不收费，计费从实际调用开始。

> **注意**：产品介绍中写明「当前免费体验，预计于 2025 年 12 月 15 日开启正式计费」，该时间点为文档撰写时的预计值，实际计费状态请以控制台与最新官方公告为准。

## 常见错误与排查

| HTTP | code | message | 处理建议 |
| --- | --- | --- | --- |
| 400 | `InvalidParameter` | `prompt is empty` / `prompt word count exceeds limit` | 检查 `userPrompt` 非空且 ≤ 8000 字 |
| 400 | `InvalidParameter` | `type mismatch` | `capabilityType` 与路径不匹配 |
| 400 | `InvalidParameter` | `file empty or not exist` / `file deleted` | fileId 错误或已删除 |
| 400 | `InvalidParameter` | `file and workspace mismatch` | 文档需在当前业务空间下上传 |
| 400 | `InvalidParameter` | `File lease_id expired or not exist.` | 重新申请上传租约 |
| 400 | `InvalidParameter.File` | `file parsing in progress` | 解析未完成，稍后重试 |
| 400 | `InvalidParameter.File` | `file size/page count/resolution exceeds limit`、`file format not supported`、`file encrypted or corrupted` | 按上文限制预处理文档 |
| 400 | `InvalidParameter.File` | `exceeds max file upload limit` | `fileIdList` 超过 100 个 |
| 400 | `Workspace.AccessDenied` | 同名 | 子账号未开通企业空间权限 |
| 404 | `NotFound` | `request path not found` | 检查是否漏掉 `/api/v2/apps` 前缀 |
| 500 | `InternalError` | `internal error` / `internal service call exception` | 重试并保留 `requestId` |

## 开发注意事项

- 上传三步必须串行，且第 2 步的 header 与 method 完全取自租约响应，不要硬编码 `Content-Type`。
- 文档解析异步，建议对 `file parsing in progress` / `file processing timeout` / `file parsing failed` 做退避重试。
- 长文档场景优先使用 `stream: true`，避免长连接超时；官方 Java 示例仅设置了 30s `connectTimeout`，读超时需按业务自行放宽。
- 大批量文档处理完成后调用 `delete_file` 释放存储配额（免费额度 1 万份）。

> **注意**：原文示例存在两处不一致，集成时请以参数表为准：① [打标分类](../../raw/_short/document-tagging-1e914ed3d50c3445.md) 的 Java 示例未设置 `capabilityType`，而参数表标注其必填（`TAG_CLASSIFY`）；② [摘要生成](../../raw/_short/document-summary-generation-02e2c8de3e74879a.md) 参数表中 `userPrompt` 的示例值误用了实体抽取的 NER 提示词，实际应参考其代码示例中的摘要类 prompt。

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


