# agent development tongyi docmining

通义数据挖掘（内部代号 zhiwen）是百炼应用广场中的官方文档处理应用，基于通义大模型提供信息抽取、内容审核、分类打标和摘要生成四类能力。它通过 DashScope HTTP 接口对外服务，典型流程为「上传文档 → 拿到 fileId → 调用能力接口」，支持流式与非流式返回。本文汇总接入方式、参数约定与限制，便于开发者快速集成。

## 功能与能力类型

产品定位与功能清单见 [通义数据挖掘产品介绍](../../raw/application-user-guide/agent-development/application-gallery/tongyi-docmining/docmining-product-introduction.md)。四个业务接口共用同一套请求结构，靠 `capabilityType` 区分能力：

| 能力 | capabilityType | 接口路径 |
| --- | --- | --- |
| 招投标抽取 | `BID_EXTRACTION` | `/zhiwen-chat/extraction` |
| 简历抽取 | `RESUME_EXTRACTION` | `/zhiwen-chat/extraction` |
| 实体抽取 | `ENTITY_EXTRACTION` | `/zhiwen-chat/extraction` |
| 内容审核 | `CONTENT_REVIEW` | `/zhiwen-chat/audit` |
| 打标分类 | `TAG_CLASSIFY` | `/zhiwen-chat/tagging` |
| 摘要生成 | `SUMMARY_GEN` | `/zhiwen-chat/summary` |

另有文档管理类接口：`/zhiwen-file/apply_upload_lease`、`/zhiwen-file/submit_parse_file`、`/zhiwen-file/delete_file`。完整列表见 [API概览](../../raw/_short/docmining-api-overview-8c05a1768c37d1d9.md)。

## 接入点与鉴权

- Base URL：`https://dashscope.aliyuncs.com/api/v2/apps/`
- 地域：华北2（北京），`cn-beijing`；无 VPC 接入地址（详见 [服务接入点](../../raw/_short/docmining-service-access-point-6e723f2f9eeab7a7.md)）。
- 请求头：`Authorization: <DASHSCOPE_API_KEY>`、`Content-Type: application/json`。注意 Authorization 直接放 API Key，示例中未使用 `Bearer` 前缀。
- 首次使用需在控制台应用广场的通义数据挖掘卡片点击「免费开通」，再用「效果调试」验证 Prompt 效果。

## 关键参数

四个能力接口的请求体字段一致：

| 参数 | 类型 | 必填 | 说明 |
| --- | --- | --- | --- |
| `capabilityType` | string | 是 | 见上表，取值必须与接口匹配，否则报 `type mismatch` |
| `userPrompt` | string | 是 | 自定义提示词，最大 8000 字 |
| `fileIdList` | array | 是 | 已解析完成的文档 ID，格式 `file_zhiwen_XXX` |
| `stream` | boolean | 是 | 是否流式返回；流式为 SSE，每行以 `data:` 开头 |

响应结构统一为 `output.choices[].message.content` + `finishReason`，并附带 `requestId` 与 `usage`（`inputTokens` / `outputTokens` / `totalTokens`），可用于自建用量统计。

> **注意**：[打标分类](../../raw/_short/document-tagging-1e914ed3d50c3445.md) 的 Java 示例在构建请求体时漏掉了 `capabilityType`，而参数表将其标为必填。按参数表传 `TAG_CLASSIFY` 更稳妥。另外 [摘要生成](../../raw/_short/document-summary-generation-02e2c8de3e74879a.md) 参数表里的 `userPrompt` 示例值误用了实体抽取的 NER 提示词，实际代码示例用的是摘要类提示词，以后者为准。

## 使用方式

### 1. 文档上传（三步）

参考 [文档上传](../../raw/_short/document-upload-f328e09efbe5de62.md)：

1. `POST /zhiwen-file/apply_upload_lease`，传 `fileName`、`sizeBytes`、`md5`，返回 `data.lease_id` 与预签名上传参数 `data.param`（`url` / `method` / `headers`）。
2. 按返回的 `method`（示例为 `PUT`）把文件字节流上传到 OSS 预签名 URL，请求头必须原样带上 `x-bailian-extra` 和 `Content-Type`，否则上传会失败。
3. `POST /zhiwen-file/submit_parse_file`，传 `leaseId` 提交解析，得到 `fileId`。

租约有时效，过期或不存在会返回 `File lease_id expired or not exist.`，需重新申请。解析是异步的，解析未完成就发起对话会返回 `file parsing in progress`，应做轮询或重试。

### 2. 调用能力接口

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
    for line in resp.iter_lines():
        if line and line.decode("utf-8").startswith("data:"):
            print(line.decode("utf-8")[5:].strip())
```

换成 `audit` / `tagging` / `summary` 路径并同步修改 `capabilityType` 即可复用同一段代码。非流式时直接 `resp.json()`。

### 3. 清理文档

`POST /zhiwen-file/delete_file`，传单个 `fileId`（不支持批量）。成功返回 `{"code":200,"success":true,...}`。删除后再引用该 ID 会报 `file deleted`。

## 限制

- 支持格式：PDF / TXT / MD / HTML / DOC / PPT / XLS / PNG / BMP / GIF / JPG / JPEG。文件名后缀不能为空。
- 单文件 ≤ 100MB；PDF ≤ 1000 页；图片分辨率不超过 8192px。
- 单次对话最多 100 个文档，控制台单次最多 50 个。
- 免费存储额度 1 万份文件。
- `userPrompt` ≤ 8000 字。
- 加密或损坏的文件会被拒绝（`file encrypted or corrupted`）。
- 文档与业务空间绑定，跨空间引用报 `file and workspace mismatch`；子账号需具备企业空间权限，否则 `Workspace.AccessDenied`。

## 计费

按实际 Token 消耗计费，仅开通不收费，价格随输入长度分档：

| 输入长度 | 输入（元/千 Token） | 输出（元/千 Token） |
| --- | --- | --- |
| ≤ 256K | 0.0006 | 0.001 |
| 256K ~ 10M | 0.0016 | 0.0032 |

> **注意**：产品介绍中写明「当前免费体验，预计于 2025 年 12 月 15 日开启正式计费」。该时间点为文档撰写时的预计值，实际计费状态请以控制台与最新官方公告为准。

## 错误处理要点

完整清单见 [错误码](../../raw/_short/docmining-error-code-d4361ce416c8ad2d.md)。集成时建议区分两类：

- **可重试**：`file processing timeout`、`file parsing failed`、`file parsing in progress`、500 `InternalError`。建议指数退避重试。
- **需修参数**：`InvalidParameter` 系列（[prompt](prompt.md) 为空、capabilityType 不匹配、fileId 错误、请求体格式错误）与 `InvalidParameter.File` 系列（超限、格式不支持、内容为空）。重试无意义，应在客户端做前置校验。

`404 NotFound / request path not found` 通常是拼接 URL 时漏了 `/api/v2/apps` 前缀。

## 来源文档

- [官方应用-通义数据挖掘](../../raw/application-user-guide/agent-development/application-gallery/tongyi-docmining.md) · [官网](https://help.aliyun.com/zh/model-studio/tongyi-docmining)
- [通义数据挖掘产品介绍](../../raw/application-user-guide/agent-development/application-gallery/tongyi-docmining/docmining-product-introduction.md) · [官网](https://help.aliyun.com/zh/model-studio/docmining-product-introduction)
- [API参考](../../raw/application-user-guide/agent-development/application-gallery/tongyi-docmining/docmining-api-reference.md) · [官网](https://help.aliyun.com/zh/model-studio/docmining-api-reference)
- [API概览](../../raw/_short/docmining-api-overview-8c05a1768c37d1d9.md) · [官网](https://help.aliyun.com/zh/model-studio/docmining-api-overview)
- [API目录](../../raw/_short/docmining-api-directory-2c770037d5f54987.md) · [官网](https://help.aliyun.com/zh/model-studio/docmining-api-directory)
- [服务接入点](../../raw/_short/docmining-service-access-point-6e723f2f9eeab7a7.md) · [官网](https://help.aliyun.com/zh/model-studio/docmining-service-access-point)
- [文档上传](../../raw/_short/document-upload-f328e09efbe5de62.md) · [官网](https://help.aliyun.com/zh/model-studio/document-upload)
- [信息抽取](../../raw/_short/document-information-extraction-ac9ec1d70efc17c7.md) · [官网](https://help.aliyun.com/zh/model-studio/document-information-extraction)
- [文档内容审核](../../raw/_short/document-content-audit-e5d752dfa5ced5e5.md) · [官网](https://help.aliyun.com/zh/model-studio/document-content-audit)
- [打标分类](../../raw/_short/document-tagging-1e914ed3d50c3445.md) · [官网](https://help.aliyun.com/zh/model-studio/document-tagging)
- [摘要生成](../../raw/_short/document-summary-generation-02e2c8de3e74879a.md) · [官网](https://help.aliyun.com/zh/model-studio/document-summary-generation)
- [文档删除](../../raw/_short/document-delete-d6bb2ce2bbea6134.md) · [官网](https://help.aliyun.com/zh/model-studio/document-delete)
- [错误码](../../raw/_short/docmining-error-code-d4361ce416c8ad2d.md) · [官网](https://help.aliyun.com/zh/model-studio/docmining-error-code)


