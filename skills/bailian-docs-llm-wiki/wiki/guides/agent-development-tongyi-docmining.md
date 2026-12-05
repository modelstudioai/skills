# agent development tongyi docmining

通义数据挖掘是百炼平台应用广场中的官方文档处理应用，基于通义大模型提供信息抽取、内容审核、分类打标和摘要生成能力。开发者通过 DashScope HTTP 接口上传文档并调用对应能力 API，按实际 Token 消耗计费。本文汇总其功能范围、接入方式、关键参数与使用限制，便于快速集成。

## 功能概览

根据 [通义数据挖掘产品介绍](../../raw/application-user-guide/agent-development/application-gallery/tongyi-docmining/docmining-product-introduction.md)，核心功能如下：

| 功能 | 说明 | capabilityType |
| --- | --- | --- |
| 文档管理 | 文档上传（三步式）、文档删除 | — |
| 信息抽取 | 按指定字段列表在文档中搜索并抽取 | `BID_EXTRACTION`（招投标）/ `RESUME_EXTRACTION`（简历）/ `ENTITY_EXTRACTION`（实体） |
| 内容审核 | 按审核规则检测内容风险，输出结构化审核报告 | `CONTENT_REVIEW` |
| 分类打标 | 按指定标签对文档分类打标 | `TAG_CLASSIFY` |
| 摘要生成 | 生成要点总结 | `SUMMARY_GEN` |

## 服务接入点与鉴权

- 协议：DashScope HTTP 接口，需先申请 API KEY（详见 [API概览](../../raw/_short/docmining-api-overview-8c05a1768c37d1d9.md)）。
- 公网 Base URL：`https://dashscope.aliyuncs.com/api/v2/apps/`（华北2·北京，`cn-beijing`），暂无 VPC 接入地址。
- 请求头：

```
Authorization: <DASHSCOPE_API_KEY>
Content-Type: application/json
```

建议将 API KEY 放入环境变量 `DASHSCOPE_API_KEY`，不要硬编码。

## API 目录

| API | 路径（相对 Base URL） |
| --- | --- |
| 申请上传租约 | `POST /zhiwen-file/apply_upload_lease` |
| 提交解析文档 | `POST /zhiwen-file/submit_parse_file` |
| 信息抽取 | `POST /zhiwen-chat/extraction` |
| 内容审核 | `POST /zhiwen-chat/audit` |
| 打标分类 | `POST /zhiwen-chat/tagging` |
| 摘要生成 | `POST /zhiwen-chat/summary` |
| 文档删除 | `POST /zhiwen-file/delete_file` |

## 使用方式

### 1. 文档上传（三步流程）

参见 [文档上传](../../raw/_short/document-upload-f328e09efbe5de62.md)：

1. **申请上传租约**：`POST /zhiwen-file/apply_upload_lease`，传入 `fileName`、`sizeBytes`、`md5`。返回 `data.param`（含预签名 `url`、`method`、`headers`）和 `lease_id`。
2. **上传到 OSS**：使用返回的 `url` 和 `method`（通常为 `PUT`），携带 `x-bailian-extra` 与 `Content-Type` 请求头，直接上传文件二进制内容。Header 值必须与租约返回值完全一致。
3. **提交解析**：`POST /zhiwen-file/submit_parse_file`，传入 `leaseId`，获得文档 ID（格式 `file_zhiwen_XXX`）。

> **注意**：`lease_id` 会过期，过期或不存在时返回 `File lease_id expired or not exist.`，需重新申请租约。文档解析为异步过程，解析未完成时调用对话类 API 会返回 `file parsing in progress`，应轮询或稍后重试。

### 2. 能力调用（通用请求结构）

四个能力 API（抽取/审核/打标/摘要）的请求体结构一致：

| 参数 | 类型 | 必填 | 说明 |
| --- | --- | --- | --- |
| `capabilityType` | string | 是 | 能力类型，须与所调 API 匹配，否则报 `type mismatch` |
| `userPrompt` | string | 是 | 自定义提示词，最大 8000 字 |
| `fileIdList` | array | 是 | 已上传并解析完成的文档 ID 列表 |
| `stream` | boolean | 是 | 是否流式返回（SSE，`data:` 前缀行） |

Python 示例（以信息抽取为例，完整代码见 [信息抽取](../../raw/_short/document-information-extraction-ac9ec1d70efc17c7.md)）：

```python
import os, requests

url = "https://dashscope.aliyuncs.com/api/v2/apps/zhiwen-chat/extraction"
headers = {
    "Authorization": os.environ.get("DASHSCOPE_API_KEY"),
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

返回结构统一为：`output.choices[].message.content`（结果文本）、`output.choices[].finishReason`、`requestId`、`usage`（`inputTokens` / `outputTokens` / `totalTokens`）。

> **注意**：[打标分类](../../raw/_short/document-tagging-1e914ed3d50c3445.md) 的参数表要求 `capabilityType` 必填（`TAG_CLASSIFY`），但其 Java 示例代码未传该字段；另外 [摘要生成](../../raw/_short/document-summary-generation-02e2c8de3e74879a.md) 参数表中的 `userPrompt` 示例误用了 NER 抽取提示词。集成时请以参数表为准：始终显式传入与 API 匹配的 `capabilityType`，提示词按业务自行编写。

### 3. 文档删除

`POST /zhiwen-file/delete_file`，传入单个 `fileId`，成功返回 `{"code": 200, "success": true}`。

## 计量计费

按实际 Token 消耗计费，仅开通不收费：

| 输入长度 | 输入（每千 Token） | 输出（每千 Token） |
| --- | --- | --- |
| ≤ 256K | 0.0006 元 | 0.001 元 |
| 256K ＜ 长度 ≤ 10M | 0.0016 元 | 0.0032 元 |

> **注意**：产品文档标注当前免费体验，预计 2025 年 12 月 15 日开启正式计费，实际计费时间以控制台公告为准。

## 限制与注意事项

- **支持格式**：PDF / TXT / MD / HTML / DOC / PPT / XLS / PNG / BMP / GIF / JPG / JPEG。
- **单文件**：≤ 100MB；PDF ≤ 1000 页；图片分辨率不支持超过 8192px。
- **文档数量**：API 单次最多 100 个文档；控制台单次最多 50 个。
- **存储**：免费存储 1 万份文件。
- **提示词**：`userPrompt` 不超过 8000 字，为空报 `prompt is empty`。
- **加密/损坏/空内容文档**会被拒绝（`file encrypted or corrupted` / `file content empty`）。
- **业务空间隔离**：文档必须在当前请求的业务空间下上传，否则报 `file and workspace mismatch`；子账号需开通企业空间权限（`Workspace.AccessDenied`）。

常见错误码（完整列表见 [错误码](../../raw/_short/docmining-error-code-d4361ce416c8ad2d.md)）：

| HTTP | code | 典型场景 |
| --- | --- | --- |
| 400 | `InvalidParameter` | 提示词为空/超限、capabilityType 不匹配、请求体格式错误 |
| 400 | `InvalidParameter.File` | 文件超限、格式不支持、解析中/失败、已删除 |
| 404 | `NotFound` | API 路径错误 |
| 500 | `InternalError` | 服务端内部错误，可重试 |

## 控制台体验

无需写代码即可先验证效果：在百炼控制台应用广场进入「通义数据挖掘」卡片 → 首次点击**免费开通** → 使用**效果调试**页面体验各能力，并可参考该页面的 Prompt 模板编写 `userPrompt`。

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


