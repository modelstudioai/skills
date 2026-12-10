# agent development api aimiaobi 2023 08 01 dir public library retrieval

本页汇总 AiMiaoBi（全妙）2023-08-01 版本 API 中「公文库检索」目录下的接口能力，当前该目录仅包含 `ListDocumentRetrieve` 一个接口，用于按体裁、区域、发文单位、时间范围等复杂条件检索政务公文库。检索结果为公文条目列表（标题、正文、链接、发布机构、发布日期），支持 Token 分页。适用于公文写作类 Agent 的素材召回与政策依据引用场景。

## 接口清单与能力

| 接口 | 说明 | 访问级别 |
| --- | --- | --- |
| `ListDocumentRetrieve` | 根据复杂条件检索政务公文库 | list |

目录定义见 [公文库检索](../../raw/_short/api-aimiaobi-2023-08-01-dir-public-library-retri-3189adb06a7c886c.md)，接口详情见 [ListDocumentRetrieve](../../raw/_short/api-aimiaobi-2023-08-01-listdocumentretrieve-4c7d5716896386e5.md)。

该接口不涉及模型选择，属于数据检索类 API；若需要在前端直接呈现全妙能力，官方另提供 iframe 嵌入方案（客户对接_全妙公有云 iframe 定制方案），与 API 调用是两条独立的集成路径。

## 关键参数

### 必填与分页

| 参数 | 类型 | 必填 | 说明 |
| --- | --- | --- | --- |
| `WorkspaceId` | string | 是 | 百炼业务空间唯一标识，示例 `llm-` |
| `MaxResults` | integer | 否 | 单页最大返回结果数 |
| `NextToken` | string | 否 | 下一页 Token，首次调用不传 |
| `Query` | string | 否 | 检索关键词 |

### 检索过滤条件

| 参数 | 类型 | 说明 |
| --- | --- | --- |
| `ContentType` | string | 文章体裁：0/null 全部（默认）、1 公文、2 重要文章、5 政策解读、6 法律条文、7 规章法规、8 总书记 |
| `SubContentType` | string | 体裁二级分类，取值依赖 `ContentType`（见下） |
| `Region` | string | 区域，可直接填省或市，如「吉林省」「北京市」 |
| `Source` | string | 来源：0 内部（本单位）、1 外部（外单位） |
| `StartDate` / `EndDate` | string | 发文起止时间，格式 `yyyy-MM-dd` |
| `Office` | string | 发文单位，如「国务院办公室」 |
| `WordSize` | string | 发文字号，如「宁民规〔2020〕5号」 |
| `ElementScope` | string | 检索要素范围：1 仅标题、0 全文（标题+内容，默认） |
| `SubjectClassify` | string | 主题分类，如「国防和交流合作事务」「综合政务」「财政金融商贸」等一级分类 |

`SubContentType` 与 `ContentType` 的映射关系：

- 公文（1）：-1 其他、0 决议、1 决定、2 令、3 公报、4 公告、5 通告、6 意见、7 通知、8 通报、9 报告、10 请示、11 批复、12 议案、13 函、14 纪要
- 重要文章（2）：1 重要评论、2 重要理论、3 其他文章
- 法律条文（6）：1 宪法、2 法律、6 司法解释
- 规章法规（7）：3 行政法规、4 监察法规、5 地方性法规、7 部门规章、8 其他、9 党章党规
- 总书记（8）：1 动态、2 讲话、3 思想、4 理论

`SubjectClassify` 支持一级/二级两层分类（如「科教文体」下含文化、科技创新、教育、知识产权、新闻出版、广电与互联网、体育、旅游），完整枚举表见 [ListDocumentRetrieve](../../raw/_short/api-aimiaobi-2023-08-01-listdocumentretrieve-4c7d5716896386e5.md) 请求参数章节。

### 返回结构

顶层字段：`Code`、`Message`、`Success`、`HttpStatusCode`、`RequestId`、`MaxResults`、`NextToken`、`TotalCount`、`Data`。

`Data` 为对象数组，每项包含：

| 字段 | 类型 | 说明 |
| --- | --- | --- |
| `Title` | string | 标题 |
| `Essay` | string | 正文 |
| `Link` | string | 原文链接 |
| `IssuingAuthority` | string | 发布机构 |
| `PublicationDate` | string | 发布日期，如 `2023-02-01` |

## 使用方式

1. **授权**：在 RAM 权限策略的 `Action` 中授予 `aimiaobi:ListDocumentRetrieve`，资源类型为全部资源（`*`），无条件关键字与关联操作。
2. **调试**：可在 OpenAPI Explorer 中直接运行，免去签名计算，并自动生成 SDK 示例代码。
3. **调用**：HTTP 方法为 `POST`，传入 `WorkspaceId` 及所需过滤条件。
4. **分页**：读取响应中的 `NextToken`，非空则作为下一次请求的 `NextToken` 继续拉取，直至为空；`TotalCount` 可用于进度展示。

响应示例：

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

- **权限错误**：HTTP 403 / `NoPermission`（`You are not authorized to perform this action.`）通常由 `WorkspaceId` 赋值错误或 RAM 未授权导致，优先排查这两项。更多错误码见 AiMiaoBi 2023-08-01 错误中心。
- **成功判定**：不要仅依赖 HTTP 200，应同时校验 `Success` 与 `Code`（成功值为 `successful`）。
- **枚举不连续**：`ContentType` 未定义 3、4，`SubContentType` 在各体裁下也存在跳号，请勿按连续整数生成取值，务必按上表硬编码映射。
- **参数联动**：`SubContentType` 必须与 `ContentType` 匹配；单独传 `SubContentType` 而不指定体裁时行为未在文档中定义，建议成对传入。

> **注意**：原文请求语法仅给出 `POST  HTTP/1.1`，未提供具体请求路径与 Host，实际调用请以 OpenAPI Explorer 生成的 SDK 示例或 AiMiaoBi 2023-08-01 的公共 endpoint 为准。

> **注意**：原文参数示例中 `StartDate` 为 `2025-10-10`、`EndDate` 为 `2025-07-03`，起始时间晚于结束时间，属示例值笔误；实际调用需保证 `StartDate <= EndDate`。

> **注意**：`MaxResults` 未标注默认值与上限（请求示例 94、响应示例 71 仅为占位值），分页大小请自行实测确认；同时返回的 `MaxResults` 表示本页返回记录数，与请求侧含义不同，不要混用。

> **注意**：`ContentType` 描述为「0（null）:全部(默认值)」，即不传与传 0 等价；若显式传空字符串，行为未定义，建议直接省略该字段。

目录层级与后续新增接口以 [公文库检索](../../raw/_short/api-aimiaobi-2023-08-01-dir-public-library-retri-3189adb06a7c886c.md) 为准，接口变更请跟踪官方变更历史。

## 来源文档

- [公文库检索](../../raw/_short/api-aimiaobi-2023-08-01-dir-public-library-retri-3189adb06a7c886c.md) · [官网](https://help.aliyun.com/zh/model-studio/api-aimiaobi-2023-08-01-dir-public-library-retrieval)
- [ListDocumentRetrieve](../../raw/_short/api-aimiaobi-2023-08-01-listdocumentretrieve-4c7d5716896386e5.md) · [官网](https://help.aliyun.com/zh/model-studio/api-aimiaobi-2023-08-01-listdocumentretrieve)


