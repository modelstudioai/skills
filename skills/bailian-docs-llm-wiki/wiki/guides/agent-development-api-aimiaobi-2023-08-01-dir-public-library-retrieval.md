# agent development api aimiaobi 2023 08 01 dir public library retrieval

本页汇总 AiMiaoBi（全妙）API 版本 `2023-08-01` 中「公文库检索」目录下的接口能力，用于在百炼应用/Agent 开发中检索政务公文库。该目录当前仅包含一个接口 `ListDocumentRetrieve`，支持按关键词、体裁、区域、发文时间、发文单位、主题分类等复合条件过滤，并以 Token 分页返回公文标题、正文与链接。接口属于数据检索类 API，不涉及大模型选择或推理参数。

## 功能范围

根据 [公文库检索](../../raw/_short/api-aimiaobi-2023-08-01-dir-public-library-retri-3189adb06a7c886c.md) 目录页，本目录下的接口清单为：

| 接口 | 作用 |
| --- | --- |
| `ListDocumentRetrieve` | 根据复杂条件检索政务公文库，返回公文列表 |

能力要点（详见 [ListDocumentRetrieve](../../raw/_short/api-aimiaobi-2023-08-01-listdocumentretrieve-4c7d5716896386e5.md)）：

- 关键词检索，可指定检索范围为「标题」或「全文（标题+内容）」。
- 结构化过滤：文章体裁及二级分类、主题一/二级分类、区域、内外部来源、发文时间区间、发文单位、发文字号。
- Token 分页（`MaxResults` + `NextToken`），返回 `TotalCount` 总数。
- 无模型相关参数（不存在 model、temperature 等字段），返回的是原始公文文本，如需摘要/改写需自行串接模型调用。
- 全妙产品另支持 iframe 嵌入方式对接前端，属于 UI 集成方案，与本 API 相互独立。

## 关键参数

### 请求参数

| 名称 | 类型 | 必填 | 说明 |
| --- | --- | --- | --- |
| `WorkspaceId` | string | 是 | 百炼业务空间唯一标识，形如 `llm-xxx` |
| `Query` | string | 否 | 检索关键词 |
| `ElementScope` | string | 否 | 检索要素范围：`1` 标题；`0` 全文（默认） |
| `ContentType` | string | 否 | 文章体裁：`0`/null 全部（默认）、`1` 公文、`2` 重要文章、`5` 政策解读、`6` 法律条文、`7` 规章法规、`8` 总书记 |
| `SubContentType` | string | 否 | 体裁二级分类，取值依赖 `ContentType`，见下表 |
| `SubjectClassify` | string | 否 | 主题分类，支持一级/二级分类名称，如「国防和交流合作事务」「财政金融商贸」 |
| `Region` | string | 否 | 区域，可直接填省或市，如「吉林省」「北京市」 |
| `Source` | string | 否 | 来源：`0` 内部（本单位）、`1` 外部（外单位） |
| `StartDate` / `EndDate` | string | 否 | 发文起止时间，格式 `yyyy-MM-dd` |
| `Office` | string | 否 | 发文单位，如「国务院办公室」 |
| `WordSize` | string | 否 | 发文字号，如「宁民规〔2020〕5号」 |
| `MaxResults` | integer | 否 | 单页最大返回结果数 |
| `NextToken` | string | 否 | 下一页 Token，首次请求不传 |

### SubContentType 取值对照

| ContentType | SubContentType 取值 |
| --- | --- |
| 公文（1） | `-1` 其他、`0` 决议、`1` 决定、`2` 令、`3` 公报、`4` 公告、`5` 通告、`6` 意见、`7` 通知、`8` 通报、`9` 报告、`10` 请示、`11` 批复、`12` 议案、`13` 函、`14` 纪要 |
| 重要文章（2） | `1` 重要评论、`2` 重要理论、`3` 其他文章 |
| 法律条文（6） | `1` 宪法、`2` 法律、`6` 司法解释 |
| 规章法规（7） | `3` 行政法规、`4` 监察法规、`5` 地方性法规、`7` 部门规章、`8` 其他、`9` 党章党规 |
| 总书记（8） | `1` 动态、`2` 讲话、`3` 思想、`4` 理论 |

> **注意**：`SubContentType` 的数字编码在不同 `ContentType` 下含义完全不同（例如 `1` 在公文下是「决定」，在总书记下是「动态」），必须与 `ContentType` 成对传入，单独传 `SubContentType` 的结果不可预期。此外 `ContentType` 枚举中缺少 `3`、`4`，原文未说明其含义，请勿自行猜测使用。

### 返回参数

| 名称 | 类型 | 说明 |
| --- | --- | --- |
| `Success` | boolean | 是否成功 |
| `Code` / `Message` | string | 状态码（成功为 `successful`）/ 错误说明 |
| `HttpStatusCode` | integer | HTTP 状态码 |
| `RequestId` | string | 请求 ID，排查问题时提供 |
| `Data` | array\<object\> | 公文列表 |
| `Data[].Title` | string | 标题 |
| `Data[].Essay` | string | 正文 |
| `Data[].Link` | string | 原文链接 |
| `Data[].IssuingAuthority` | string | 发布机构 |
| `Data[].PublicationDate` | string | 发布日期，如 `2023-02-01` |
| `MaxResults` | integer | 本页返回的最大记录数 |
| `NextToken` | string | 下一页 Token |
| `TotalCount` | integer | 命中总数 |

## 使用方式

### 1. 授权与调用准备

RAM 权限点为 `aimiaobi:ListDocumentRetrieve`，访问级别 `list`，资源类型为「全部资源」（不支持资源级授权），无条件关键字与关联操作。调用前需为 RAM 用户/角色授予该 Action，并准备好 `WorkspaceId`。

请求方式为 `POST`。建议在 OpenAPI Explorer 中直接调试该接口，可免去签名计算并自动生成 SDK 示例代码。

> **注意**：[ListDocumentRetrieve](../../raw/_short/api-aimiaobi-2023-08-01-listdocumentretrieve-4c7d5716896386e5.md) 的「请求语法」章节仅给出 `POST HTTP/1.1`，未提供请求路径与 Endpoint。实际集成请使用 AiMiaoBi `2023-08-01` 官方 SDK 或 OpenAPI Explorer 生成的代码，不要按字面拼接 URL。

### 2. 典型检索请求

按「北京市 + 公文-通知 + 全文检索 + 时间区间」过滤：

```json
{
  "WorkspaceId": "llm-xxxxxxxx",
  "Query": "优化营商环境",
  "ElementScope": "0",
  "ContentType": "1",
  "SubContentType": "7",
  "Region": "北京市",
  "Source": "1",
  "StartDate": "2024-01-01",
  "EndDate": "2024-12-31",
  "MaxResults": 20
}
```

> **注意**：原文参数示例中 `StartDate` 为 `2025-10-10`、`EndDate` 为 `2025-07-03`，起始时间晚于结束时间，属于示例值不自洽。业务侧应自行保证 `StartDate <= EndDate`。

### 3. 分页遍历

首次请求不传 `NextToken`；若响应中 `NextToken` 非空，则带上该值请求下一页，直到 `NextToken` 为空或已取满 `TotalCount`。

```text
resp = ListDocumentRetrieve(WorkspaceId, Query, MaxResults=20)
while resp.NextToken:
    resp = ListDocumentRetrieve(WorkspaceId, Query, MaxResults=20, NextToken=resp.NextToken)
```

### 4. 正常返回示例

```json
{
  "Code": "successful",
  "Data": [
    {
      "Title": "文章标题",
      "Essay": "文章正文",
      "Link": "文章链接",
      "IssuingAuthority": "发布机构",
      "PublicationDate": "2023-02-01"
    }
  ],
  "HttpStatusCode": 200,
  "MaxResults": 71,
  "Message": "success",
  "NextToken": "cEoBWREAXdxaOyjq/cqAbg==",
  "RequestId": "F2F366D6-E9FE-1006-BB70-2C650896AAB5",
  "Success": true,
  "TotalCount": 100
}
```

## 限制与注意事项

- **错误处理**：已知错误码为 HTTP `403` / `NoPermission`（`You are not authorized to perform this action.`），原文给出的排查方向是检查 `WorkspaceId` 赋值是否正确；同时也应确认 RAM 已授予 `aimiaobi:ListDocumentRetrieve`。其余错误码见 AiMiaoBi `2023-08-01` 错误中心。
- **成功判定**：不要仅依赖 HTTP 200，应同时校验 `Success == true` 与 `Code == "successful"`，失败时读取 `Message` 并记录 `RequestId`。
- **分页上限未定义**：原文未给出 `MaxResults` 的取值上限与默认值（请求示例为 `94`，响应示例为 `71`），建议显式传入较小值（如 10~50）并做服务端返回校验。
- **返回正文体积**：`Data[].Essay` 为公文全文，批量拉取时响应体可能很大；若仅用于列表展示或送入模型上下文，需自行截断/摘要，避免超出模型上下文长度。
- **枚举与分类为字符串**：`ContentType`、`SubContentType`、`Source`、`ElementScope` 虽为数字语义，但类型均为 string，传参时注意加引号。
- **主题分类命名需精确匹配**：`SubjectClassify` 使用中文分类名（一级如「综合政务」，二级如「政务公开与督查」），拼写不一致可能导致过滤失效。
- **接口范围有限**：如 [公文库检索](../../raw/_short/api-aimiaobi-2023-08-01-dir-public-library-retri-3189adb06a7c886c.md) 目录所示，该目录下目前只有 `ListDocumentRetrieve` 一个接口，不包含公文写入、更新或删除能力；公文库内容由平台侧维护。
- **版本绑定**：所有参数与枚举均对应 API 版本 `2023-08-01`，枚举项（尤其是体裁与主题分类）可能随版本变更，升级前请核对官方变更历史。

## 来源文档

- [公文库检索](../../raw/_short/api-aimiaobi-2023-08-01-dir-public-library-retri-3189adb06a7c886c.md) · [官网](https://help.aliyun.com/zh/model-studio/api-aimiaobi-2023-08-01-dir-public-library-retrieval)
- [ListDocumentRetrieve](../../raw/_short/api-aimiaobi-2023-08-01-listdocumentretrieve-4c7d5716896386e5.md) · [官网](https://help.aliyun.com/zh/model-studio/api-aimiaobi-2023-08-01-listdocumentretrieve)


