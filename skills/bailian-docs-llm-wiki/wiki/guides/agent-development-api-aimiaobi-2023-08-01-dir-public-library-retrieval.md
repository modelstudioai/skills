# agent development api aimiaobi 2023 08 01 dir public library retrieval

公文库检索是 AiMiaoBi（全妙）API 2023-08-01 版本下的一个接口目录，提供面向政务公文库的复杂条件检索能力。该目录当前包含 `ListDocumentRetrieve` 接口，支持按体裁、区域、发文单位、时间范围、主题分类等多维度筛选公文内容。适用于需要在智能体应用中集成政务公文检索功能的开发场景。

## 接口概览

[公文库检索](../../raw/_short/api-aimiaobi-2023-08-01-dir-public-library-retri-3189adb06a7c886c.md) 目录下目前仅包含一个接口：

| 接口名称 | 功能说明 |
|---|---|
| ListDocumentRetrieve | 根据复杂条件进行政务公文库的检索 |

详细接口定义参见 [ListDocumentRetrieve](../../raw/_short/api-aimiaobi-2023-08-01-listdocumentretrieve-4c7d5716896386e5.md)。

## 请求方式与授权

- **请求方法**：`POST`
- **RAM 授权 Action**：`aimiaobi:ListDocumentRetrieve`
- **访问级别**：List（列出）
- **资源类型**：全部资源（不支持资源级授权）

可在 OpenAPI Explorer 中直接调试运行，免去手动计算签名。

## 关键参数

### 必填参数

| 参数 | 类型 | 说明 |
|---|---|---|
| WorkspaceId | string | 百炼业务空间唯一标识 |

### 核心筛选参数

| 参数 | 类型 | 说明 |
|---|---|---|
| Query | string | 搜索关键词 |
| ContentType | string | 文章体裁：`0`/null=全部（默认），`1`=公文，`2`=重要文章，`5`=政策解读，`6`=法律条文，`7`=规章法规，`8`=总书记 |
| SubContentType | string | 二级分类，取值依赖 ContentType（详见下方分类表） |
| Region | string | 区域，直接输入省或市名称，如"北京市" |
| Source | string | 来源：`0`=内部（本单位），`1`=外部（外单位） |
| StartDate / EndDate | string | 发文时间范围，格式 `yyyy-MM-dd` |
| Office | string | 发文单位名称 |
| WordSize | string | 发文字号，如"宁民规〔2020〕5号" |
| ElementScope | string | 检索范围：`1`=仅标题，`0`=全文（默认） |
| SubjectClassify | string | 主题分类（一级分类名称） |

### 分页参数

| 参数 | 类型 | 说明 |
|---|---|---|
| MaxResults | integer | 最大返回结果数 |
| NextToken | string | 翻页 token，首次请求不传，后续从响应中获取 |

### SubContentType 分类对照

不同 ContentType 对应的二级分类编码：

- **公文（ContentType=1）**：-1=其他, 0=决议, 1=决定, 2=令, 3=公报, 4=公告, 5=通告, 6=意见, 7=通知, 8=通报, 9=报告, 10=请示, 11=批复, 12=议案, 13=函, 14=纪要
- **重要文章（ContentType=2）**：1=重要评论, 2=重要理论, 3=其他文章
- **规章法规（ContentType=7）**：3=行政法规, 4=监察法规, 5=地方性法规, 7=部门规章, 8=其他, 9=党章党规
- **法律条文（ContentType=6）**：1=宪法, 2=法律, 6=司法解释
- **总书记（ContentType=8）**：1=动态, 2=讲话, 3=思想, 4=理论

### SubjectClassify 主题分类

支持的一级分类包括：国防和交流合作事务、综合政务、国务院组织机构、行政监管与市场监管、经济管理、财政金融商贸、人事工作与社会保障、公共安全与社会管理、科教文体、医疗卫生、城乡建设与工业发展、自然资源与环境保护、农林水渔牧类、其他。每个一级分类下有若干二级分类，完整列表参见 [ListDocumentRetrieve](../../raw/_short/api-aimiaobi-2023-08-01-listdocumentretrieve-4c7d5716896386e5.md) 原文。

## 返回结构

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

关键字段说明：

| 字段 | 说明 |
|---|---|
| Data[].Title | 公文标题 |
| Data[].Essay | 公文正文全文 |
| Data[].Link | 原文链接 |
| Data[].IssuingAuthority | 发布机构 |
| Data[].PublicationDate | 发布日期 |
| TotalCount | 符合条件的总记录数 |
| NextToken | 下一页 token，为空表示无更多数据 |

## 使用方式

1. 获取百炼业务空间的 `WorkspaceId`。
2. 构造 POST 请求，至少传入 `WorkspaceId`，按需组合筛选条件。
3. 处理分页：若响应中 `NextToken` 非空，将其传入下次请求以获取后续结果。
4. 全妙产品同时支持 iframe 嵌入方式对接，具体方案可参考相关文档。

## 限制与注意事项

- **权限要求**：调用者需具备 `aimiaobi:ListDocumentRetrieve` 权限，否则返回 HTTP 403（错误码 `NoPermission`）。遇到此错误时优先检查 WorkspaceId 是否正确。
- **ContentType 编码不连续**：注意编码跳过了 3、4，直接从 2 到 5，开发时不要假设连续枚举。
- **SubContentType 依赖关系**：二级分类的编码含义随一级 ContentType 变化，相同数字在不同体裁下代表不同类别，务必按体裁匹配。
- **日期格式**：StartDate 和 EndDate 必须为 `yyyy-MM-dd` 格式字符串。

> **注意**：原始文档示例中 StartDate 为 `2025-10-10` 而 EndDate 为 `2025-07-03`（结束日期早于起始日期），这属于示例值不当，实际调用时应确保 EndDate ≥ StartDate，否则可能返回空结果。

## 来源文档

- [公文库检索](../../raw/_short/api-aimiaobi-2023-08-01-dir-public-library-retri-3189adb06a7c886c.md) · [官网](https://help.aliyun.com/zh/model-studio/api-aimiaobi-2023-08-01-dir-public-library-retrieval)
- [ListDocumentRetrieve](../../raw/_short/api-aimiaobi-2023-08-01-listdocumentretrieve-4c7d5716896386e5.md) · [官网](https://help.aliyun.com/zh/model-studio/api-aimiaobi-2023-08-01-listdocumentretrieve)


