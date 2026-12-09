# agent development api aimiaobi 2023 08 01 dir public library retrieval

公文库检索是 AiMiaoBi（全妙）API `2023-08-01` 版本下的一个接口目录，当前仅包含 `ListDocumentRetrieve` 一个操作，用于按复杂条件检索政务公文库。该接口支持体裁、区域、发文单位、时间范围、主题分类等多维过滤，返回公文标题、正文、链接等结构化结果，适用于智能体开发中的公文素材召回场景。

## 功能概览

根据 [公文库检索](../../raw/_short/api-aimiaobi-2023-08-01-dir-public-library-retri-3189adb06a7c886c.md) 目录页，该目录下目前只挂载了一个 API：

| API | 说明 |
| --- | --- |
| `ListDocumentRetrieve` | 根据复杂条件进行政务公文库的检索 |

核心能力（详见 [ListDocumentRetrieve](../../raw/_short/api-aimiaobi-2023-08-01-listdocumentretrieve-4c7d5716896386e5.md)）：

- **关键词检索**：通过 `Query` 指定搜索词，`ElementScope` 控制匹配范围（仅标题 / 标题+全文）。
- **体裁过滤**：一级体裁 `ContentType` + 二级体裁 `SubContentType`，覆盖公文、重要文章、政策解读、法律条文、规章法规等。
- **属性过滤**：区域、来源（内/外部）、发文起止日期、发文单位、发文字号。
- **主题分类**：`SubjectClassify` 支持国防、综合政务、经济管理、科教文体等十余个一级分类及其二级分类。
- **分页**：`MaxResults` + `NextToken` 游标式翻页。

> **注意**：本接口为公文数据检索 API，不涉及大模型调用，原始文档中未列出任何"支持的模型"信息；不要将其与文本生成类接口混淆。

## 关键参数

### 请求参数

请求方式为 `POST`。除 `WorkspaceId` 外均为可选。

| 参数 | 类型 | 必填 | 说明 |
| --- | --- | --- | --- |
| `WorkspaceId` | string | 是 | 百炼业务空间唯一标识，形如 `llm-xxx` |
| `Query` | string | 否 | 搜索关键词 |
| `ContentType` | string | 否 | 一级体裁：`0`/null 全部（默认）、`1` 公文、`2` 重要文章、`5` 政策解读、`6` 法律条文、`7` 规章法规、`8` 总书记 |
| `SubContentType` | string | 否 | 二级体裁，取值依赖 `ContentType`，见下表 |
| `Region` | string | 否 | 省或市名称，如 `吉林省`、`北京市` |
| `Source` | string | 否 | `0` 内部（本单位）、`1` 外部（外单位） |
| `StartDate` / `EndDate` | string | 否 | 发文起止日期，格式 `yyyy-MM-dd` |
| `Office` | string | 否 | 发文单位，如 `国务院办公室` |
| `WordSize` | string | 否 | 发文字号，如 `宁民规〔2020〕5号` |
| `ElementScope` | string | 否 | `1` 仅标题、`0` 全文（标题+内容，默认） |
| `SubjectClassify` | string | 否 | 主题分类名称，如 `国防和交流合作事务` |
| `MaxResults` | integer | 否 | 单页最大返回条数 |
| `NextToken` | string | 否 | 翻页游标，取自上一次响应 |

`SubContentType` 与一级体裁的对应关系：

| ContentType | SubContentType 取值 |
| --- | --- |
| 公文（1） | `-1` 其他、`0` 决议、`1` 决定、`2` 令、`3` 公报、`4` 公告、`5` 通告、`6` 意见、`7` 通知、`8` 通报、`9` 报告、`10` 请示、`11` 批复、`12` 议案、`13` 函、`14` 纪要 |
| 重要文章（2） | `1` 重要评论、`2` 重要理论、`3` 其他文章 |
| 法律条文（6） | `1` 宪法、`2` 法律、`6` 司法解释 |
| 规章法规（7） | `3` 行政法规、`4` 监察法规、`5` 地方性法规、`7` 部门规章、`8` 其他、`9` 党章党规 |
| 总书记（8） | `1` 动态、`2` 讲话、`3` 思想、`4` 理论 |

> **注意**：[ListDocumentRetrieve](../../raw/_short/api-aimiaobi-2023-08-01-listdocumentretrieve-4c7d5716896386e5.md) 原文中 `ContentType=5`（政策解读）没有对应的 `SubContentType` 枚举说明；另外示例值里 `StartDate=2025-10-10` 晚于 `EndDate=2025-07-03`，属于文档示例笔误，实际调用请保证起始日期不晚于结束日期。

### 返回参数

| 字段 | 类型 | 说明 |
| --- | --- | --- |
| `Success` / `Code` / `Message` | boolean / string / string | 调用是否成功及状态描述，成功时 `Code=successful` |
| `HttpStatusCode` | integer | HTTP 状态码，成功为 `200` |
| `RequestId` | string | 请求 ID，排障时提供 |
| `Data` | array\<object\> | 命中的公文列表 |
| `Data[].Title` / `Essay` / `Link` | string | 标题 / 正文 / 原文链接 |
| `Data[].IssuingAuthority` / `PublicationDate` | string | 发布机构 / 发布日期 |
| `TotalCount` | integer | 命中总数 |
| `MaxResults` / `NextToken` | integer / string | 本页条数与下一页游标 |

正常返回示例：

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

## 使用方式

1. **获取 WorkspaceId**：在百炼控制台获取业务空间 ID（`llm-` 前缀），作为必填参数传入。
2. **配置 RAM 授权**：为调用账号授予 Action `aimiaobi:ListDocumentRetrieve`。该操作访问级别为 `list`，资源类型为「全部资源」（不支持资源级授权），无条件关键字与关联操作。
3. **发起调用**：以 `POST` 方式请求接口，按需组合 `Query`、`ContentType`、`Region`、`StartDate`/`EndDate` 等过滤条件。可先在 OpenAPI Explorer 中在线调试，免去手工签名，并自动生成 SDK 示例代码。
4. **分页拉取**：首次调用不传 `NextToken`；若响应中 `NextToken` 非空，将其带入下一次请求继续拉取，直至游标为空或已取满 `TotalCount`。
5. **前端集成（可选）**：全妙产品支持 iframe 嵌入，如需在自有页面中直接展示检索/写作界面，参考原文提到的《客户对接_全妙公有云 iframe 定制方案》。

典型请求体示意（参数组合仅为示例）：

```json
{
  "WorkspaceId": "llm-xxxxxxxx",
  "Query": "乡村振兴",
  "ContentType": "1",
  "SubContentType": "7",
  "Region": "北京市",
  "StartDate": "2024-01-01",
  "EndDate": "2024-12-31",
  "ElementScope": "0",
  "MaxResults": 20
}
```

## 限制与注意事项

- **权限错误**：HTTP `403` + 错误码 `NoPermission`（`You are not authorized to perform this action.`）时，优先检查 `WorkspaceId` 是否正确赋值，其次确认 RAM 策略已包含 `aimiaobi:ListDocumentRetrieve`。更多错误码见阿里云错误中心（AiMiaoBi / 2023-08-01）。
- **枚举值为字符串**：`ContentType`、`SubContentType`、`Source`、`ElementScope` 虽语义上是数字，但类型均为 `string`，传参时注意加引号。
- **二级体裁需与一级匹配**：`SubContentType` 的取值域随 `ContentType` 变化，跨体裁混用（如公文下传 `1` 期望"宪法"）不会得到预期结果。
- **默认行为**：不传 `ContentType` 时检索全部体裁；不传 `ElementScope` 时按标题+全文匹配，召回更宽但噪声更多，精确查找文号/标题时建议设为 `1`。
- **分页上限**：原文未给出 `MaxResults` 的最大值约束，建议从小值（如 20~50）起步并结合 `NextToken` 翻页，避免单次响应过大。
- **目录范围**：如 [公文库检索](../../raw/_short/api-aimiaobi-2023-08-01-dir-public-library-retri-3189adb06a7c886c.md) 所示，该目录当前仅有 `ListDocumentRetrieve` 一个接口，不包含写入/更新公文库的能力；接口变更请以官方变更历史为准。

## 来源文档

- [公文库检索](../../raw/_short/api-aimiaobi-2023-08-01-dir-public-library-retri-3189adb06a7c886c.md) · [官网](https://help.aliyun.com/zh/model-studio/api-aimiaobi-2023-08-01-dir-public-library-retrieval)
- [ListDocumentRetrieve](../../raw/_short/api-aimiaobi-2023-08-01-listdocumentretrieve-4c7d5716896386e5.md) · [官网](https://help.aliyun.com/zh/model-studio/api-aimiaobi-2023-08-01-listdocumentretrieve)


