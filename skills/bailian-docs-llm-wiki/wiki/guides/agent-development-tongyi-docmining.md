# agent development tongyi docmining

通义数据挖掘（内部服务标识 `zhiwen`）是百炼应用广场中的官方文档处理应用，基于通义大模型提供信息抽取、内容审核、分类打标和摘要生成四类能力。它通过 DashScope HTTP 接口（`/api/v2/apps/`）对外服务，调用流程为「先上传文档拿到 `fileId`，再携带 `fileIdList` 调用能力接口」，按实际 Token 消耗计费。本页汇总接入点、参数、调用方式与限制，供开发者集成时参考。

## 能力与接口一览

产品功能定义见 [通义数据挖掘产品介绍](../../raw/application-user-guide/agent-development/application-gallery/tongyi-docmining/docmining-product-introduction.md)，接口清单见 [API概览](../../raw/_short/docmining-api-overview-8c05a1768c37d1d9.md)。

| 能力 | 路径（相对接入点） | `capabilityType` |
| --- | --- | --- |
| 信息抽取 | `POST /zhiwen-chat/extraction` | `BID_EXTRACTION`（招投标）/ `RESUME_EXTRACTION`（简历）/ `ENTITY_EXTRACTION`（实体） |
| 文档内容审核 | `POST /zhiwen-chat/audit` | `CONTENT_REVIEW` |
| 打标分类 | `POST /zhiwen-chat/tagging` | `TAG_CLASSIFY` |
| 摘要生成 | `POST /zhiwen-chat/summary` | `SUMMARY_GEN` |
| 申请上传租约 | `POST /zhiwen-file/apply_upload_lease` | — |
| 提交解析文档 | `POST /zhiwen-file/submit_parse_file` | — |
| 文档删除 | `POST /zhiwen-file/delete_file` | — |

## 服务接入点与鉴权

| 地域 | 地域 ID | 公网接入地址 | VPC |
| --- | --- | --- | --- |
| 华北2（北京） | cn-beijing | `https://dashscope.aliyuncs.com/api/v2/apps/` | 无 |

详见 [服务接入点](../../raw/_short/docmining-service-access-point-6e723f2f9eeab7a7.md)。请求头：

```
Authorization: <DASHSCOPE_API_KEY>
Content-Type: application/json
```

注意 `Authorization` 直接填 API Key 原文（官方示例未使用 `Bearer ` 前缀）。首次使用需在百炼控制台应用广场的「通义数据挖掘」卡片中点击**免费开通**，并可在**效果调试**页面调试 Prompt。

## 关键参数

四个能力接口（extraction / audit / tagging / summary）的请求体结构完全一致：

| 参数 | 类型 | 必填 | 说明 |
| --- | --- | --- | --- |
| `capabilityType` | string | 是 | 能力类型，取值必须与所调用接口匹配，否则报 `type mismatch` |
| `userPrompt` | string | 是 | 自定义提示词，最大 8000 字；为空报 `prompt is empty` |
| `fileIdList` | array | 是 | 已上传并解析完成的文档 ID 列表，格式 `file_zhiwen_XXX` |
| `stream` | boolean | 是 | 是否流式返回；流式为 SSE，每行以 `data:` 开头 |

统一返回结构：

| 字段 | 说明 |
| --- | --- |
| `output.choices[].finishReason` | 结束原因 |
| `output.choices[].message.role` / `.content` | 角色与生成内容 |
| `requestId` | 请求 ID |
| `usage.inputTokens` / `outputTokens` / `totalTokens` | Token 用量，用于核对计费 |

文档管理类接口返回 `code`、`success`、`message` 以及 `requestId`（文档删除接口为 `request_id`）。

## 使用方式

### 1. 文档上传（三步式）

流程见 [文档上传](../../raw/_short/document-upload-f328e09efbe5de62.md)：

1. **申请租约** `POST /zhiwen-file/apply_upload_lease`，入参 `fileName`（含后缀，后缀为空会报错）、`sizeBytes`、`md5`；返回 `data.lease_id` 与 `data.param`（`url`、`method`、`headers`）。
2. **上传到 OSS**：按返回的 `data.param.method`（示例为 `PUT`）请求 `data.param.url`，请求头必须原样带上 `x-bailian-extra` 和 `Content-Type`，body 为文件二进制。预签名 URL 带 `Expires`，需及时上传。
3. **提交解析** `POST /zhiwen-file/submit_parse_file`，入参 `leaseId`；解析完成后得到 `fileId`（`file_zhiwen_XXX`）用于后续能力调用。

> **注意**：原始文档中「提交解析文档」的返回参数表被截断，`fileId` 的确切字段路径未给出；各能力接口示例仅说明其来自文档上传 API 的返回值。集成时建议打印该接口完整响应确认字段名。租约过期会返回 `File lease_id expired or not exist.`，需重新申请。

### 2. 调用能力接口（Python 示例）

以信息抽取为例，其余能力只需替换 URL 与 `capabilityType`（参见 [信息抽取](../../raw/_short/document-information-extraction-ac9ec1d70efc17c7.md)、[文档内容审核](../../raw/_short/document-content-audit-e5d752dfa5ced5e5.md)）：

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
    if body["stream"]:
        for line in resp.iter_lines():
            if line:
                text = line.decode("utf-8")
                if text.startswith("data:"):
                    print(text[5:].strip())
    else:
        print(resp.json())
```

官方示例环境要求：Python ≥ 3.7，Java ≥ 8（Java 侧使用 HttpClient + Jackson，连接超时示例设为 30s）。

> **注意**：[打标分类](../../raw/_short/document-tagging-1e914ed3d50c3445.md) 的 Java 示例在构建请求体时遗漏了 `capabilityType`，而参数表与 Python 示例均要求该字段必填。请以参数表为准，显式传入 `TAG_CLASSIFY`。

> **注意**：[摘要生成](../../raw/_short/document-summary-generation-02e2c8de3e74879a.md) 参数表中 `userPrompt` 的示例值误用了实体抽取（NER）的提示词，与同页调用示例中的摘要提示词不一致。该示例值仅为文档笔误，实际应传入摘要类指令。

### 3. 删除文档

`POST /zhiwen-file/delete_file`，入参 `fileId`（单个，非列表）。成功返回 `{"code":200,"success":true,...}`。参见 [文档删除](../../raw/_short/document-delete-d6bb2ce2bbea6134.md)。

## 限制

| 项 | 限制 |
| --- | --- |
| 支持格式 | PDF / TXT / MD / HTML / DOC / PPT / XLS / PNG / BMP / GIF / JPG / JPEG |
| 单文件大小 | ≤ 100 MB |
| PDF 页数 | ≤ 1000 页 |
| 图片分辨率 | 不支持 8192 px 以上的图片（仅见于错误码文档） |
| 单次文档数 | API 最多 100 个；控制台最多 50 个 |
| 提示词长度 | ≤ 8000 字 |
| 存储总量 | 免费存储 1 万份文件 |

> **注意**：「单次最多 100 个文档」是 API 侧上限，控制台效果调试页为 50 个，两者不是同一口径；错误码 `exceeds max file upload limit` 对应的是 100 个的 API 上限。此外，图片分辨率上限 8192 px 只在 [错误码](../../raw/_short/docmining-error-code-d4361ce416c8ad2d.md) 中出现，产品介绍的使用限制未列出，处理大图前请自行校验。

## 计费

按实际 Token 消耗计费，仅开通服务不收费，计费周期从实际调用开始。

| 输入长度 | 输入（每千 Token） | 输出（每千 Token） |
| --- | --- | --- |
| ≤ 256K | 0.0006 元 | 0.001 元 |
| 256K < 长度 ≤ 10M | 0.0016 元 | 0.0032 元 |

> **注意**：产品介绍中写明「当前免费体验，预计于 2025 年 12 月 15 日开启正式计费」，该时间点为预告性信息，可能已过期。实际价格与免费额度请以百炼控制台计费页面为准。

## 常见错误码

完整列表见 [错误码-通义数据挖掘](../../raw/_short/docmining-error-code-d4361ce416c8ad2d.md)。

| HTTP | code | message | 排查方向 |
| --- | --- | --- | --- |
| 400 | `InvalidParameter` | `type mismatch` | `capabilityType` 与接口不匹配 |
| 400 | `InvalidParameter` | `prompt is empty` / `prompt word count exceeds limit` | 提示词缺失或超 8000 字 |
| 400 | `InvalidParameter` | `file empty or not exist` | `fileId` 错误或文档已删除 |
| 400 | `InvalidParameter` | `file and workspace mismatch` | 文档不在当前请求的业务空间下上传 |
| 400 | `InvalidParameter` | `File lease_id expired or not exist.` | 重新申请上传租约 |
| 400 | `InvalidParameter.File` | `file parsing in progress` | 解析未完成，需轮询/退避后重试 |
| 400 | `InvalidParameter.File` | `file parsing failed` / `file processing timeout` | 可重试 |
| 400 | `InvalidParameter.File` | `file encrypted or corrupted` | 加密或损坏文档需先解密/修复 |
| 400 | `InvalidParameter.File` | `file size / page count / resolution exceeds limit` | 超出大小、页数、分辨率上限 |
| 400 | `Workspace.AccessDenied` | `Workspace.AccessDenied` | 子账号未开通企业空间权限 |
| 404 | `NotFound` | `request path not found` | 检查是否漏掉 `/api/v2/apps` 前缀 |
| 500 | `InternalError` | `internal error` / `internal service call exception` | 服务端异常，建议重试并记录 `requestId` |

## 集成建议

- **解析异步性**：`submit_parse_file` 之后文档可能仍在解析，直接调用能力接口会命中 `file parsing in progress`，应实现退避重试而非立即失败。
- **业务空间隔离**：上传与调用必须在同一业务空间（Workspace）下，跨空间会报 `file and workspace mismatch`；子账号需先开通企业空间权限。
- **Prompt 复用**：控制台「效果调试」页面的 Prompt 可直接复制到 `userPrompt`，是官方推荐的 Prompt 来源。
- **成本控制**：`fileIdList` 中文档越多输入 Token 越大，且超过 256K 后单价上浮，建议按批次拆分并读取 `usage` 做监控。
- **生命周期管理**：免费存储上限 1 万份文件，批处理场景应在任务结束后调用 `delete_file` 清理。

## 来源文档

- [通义数据挖掘产品介绍](../../raw/application-user-guide/agent-development/application-gallery/tongyi-docmining/docmining-product-introduction.md) · [官网](https://help.aliyun.com/zh/model-studio/docmining-product-introduction)
- [官方应用-通义数据挖掘](../../raw/application-user-guide/agent-development/application-gallery/tongyi-docmining.md) · [官网](https://help.aliyun.com/zh/model-studio/tongyi-docmining)
- [API参考](../../raw/application-user-guide/agent-development/application-gallery/tongyi-docmining/docmining-api-reference.md) · [官网](https://help.aliyun.com/zh/model-studio/docmining-api-reference)
- [API概览](../../raw/_short/docmining-api-overview-8c05a1768c37d1d9.md) · [官网](https://help.aliyun.com/zh/model-studio/docmining-api-overview)
- [服务接入点](../../raw/_short/docmining-service-access-point-6e723f2f9eeab7a7.md) · [官网](https://help.aliyun.com/zh/model-studio/docmining-service-access-point)
- [文档上传](../../raw/_short/document-upload-f328e09efbe5de62.md) · [官网](https://help.aliyun.com/zh/model-studio/document-upload)
- [API目录](../../raw/_short/docmining-api-directory-2c770037d5f54987.md) · [官网](https://help.aliyun.com/zh/model-studio/docmining-api-directory)
- [文档内容审核](../../raw/_short/document-content-audit-e5d752dfa5ced5e5.md) · [官网](https://help.aliyun.com/zh/model-studio/document-content-audit)
- [信息抽取](../../raw/_short/document-information-extraction-ac9ec1d70efc17c7.md) · [官网](https://help.aliyun.com/zh/model-studio/document-information-extraction)
- [打标分类](../../raw/_short/document-tagging-1e914ed3d50c3445.md) · [官网](https://help.aliyun.com/zh/model-studio/document-tagging)
- [摘要生成](../../raw/_short/document-summary-generation-02e2c8de3e74879a.md) · [官网](https://help.aliyun.com/zh/model-studio/document-summary-generation)
- [文档删除](../../raw/_short/document-delete-d6bb2ce2bbea6134.md) · [官网](https://help.aliyun.com/zh/model-studio/document-delete)
- [错误码](../../raw/_short/docmining-error-code-d4361ce416c8ad2d.md) · [官网](https://help.aliyun.com/zh/model-studio/docmining-error-code)


