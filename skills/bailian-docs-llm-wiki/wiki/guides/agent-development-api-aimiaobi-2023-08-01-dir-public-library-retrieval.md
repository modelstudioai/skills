# agent development api aimiaobi 2023 08 01 dir public library retrieval

公文库检索是 AiMiaoBi（全妙）API `2023-08-01` 版本下的一个接口目录，提供面向政务公文场景的文档检索能力。当前该目录包含 [ListDocumentRetrieve](../../raw/_short/api-aimiaobi-2023-08-01-listdocumentretrieve-4c7d5716896386e5.md) 接口，支持按体裁、区域、发文单位、时间范围等多维度条件进行复杂检索。

## 支持的接口与功能

根据 [公文库检索](../../raw/_short/api-aimiaobi-2023-08-01-dir-public-library-retri-3189adb06a7c886c.md) 目录页，当前仅包含一个接口：

| 接口 | 说明 |
|---|---|
| `ListDocumentRetrieve` | 根据复杂条件检索政务公文库，返回匹配的文档列表 |

此外，全妙产品支持 iframe 嵌入方式集成到客户系统中，具体方案参见官方 iframe 定制文档。

## 关键参数

### 请求参数

调用方式为 **POST**，核心参数如下（完整定义见 [ListDocumentRetrieve](../../raw/_short/api-aimiaobi-2023-08-01-listdocumentretrieve-4c7d5716896386e5.md)）：

| 参数 | 类型 | 必填 | 说明 |
|---|---|---|---|
| `WorkspaceId` | string | **是** | 百炼业务空间唯一标识 |
| `Query` | string | 否 | 搜索关键词 |
| `ContentType` | string | 否 | 文章体裁：`0`/null=全部（默认），`1`=公文，`2`=重要文章，`5`=政策解读，`6`=法律条文，`7`=规章法规，`8`=总书记 |
| `SubContentType` | string | 否 | 二级分类，取值依赖 `ContentType`（如公文下 `0`=决议、`7`=通知、`9`=报告等） |
| `Region` | string | 否 | 区域筛选，直接输入省或市名称，如"北京市" |
| `Source` | string | 否 | 来源：`0`=内部（本单位），`1`=外部（外单位） |
| `StartDate` / `EndDate` | string | 否 | 发文时间范围，格式 `yyyy-MM-dd` |
| `Office` | string | 否 | 发文单位 |
| `WordSize` | string | 否 | 发文字号，如"宁民规〔2020〕5号" |
| `ElementScope` | string | 否 | 检索范围：`1`=仅标题，`0`=全文（默认） |
| `SubjectClassify` | string | 否 | 主题分类，支持一级/二级分类体系（如"财政金融商贸"→"金融"） |
| `MaxResults` | integer | 否 | 最大返回条数 |
| `NextToken` | string | 否 | 分页 token |

### 返回结构

```json
{
  "Code": "successful",
  "Success": true,
  "HttpStatusCode": 200,
  "TotalCount": 100,
  "MaxResults": 71,
  "NextToken": "cEoBWREAXdxaOyjq/cqAbg==",
  "Data": [
    {
      "Title": "文章标题",
      "Essay": "文章正文",
      "Link": "文章链接",
      "IssuingAuthority": "发布机构",
      "PublicationDate": "2023-02-01"
    }
  ]
}
```

分页逻辑：当 `NextToken` 非空时，将其传入下次请求以获取后续结果。

## 使用方式

1. **获取 WorkspaceId**：在百炼控制台获取业务空间 ID。
2. **RAM 授权**：需要为调用账号授予 `aimiaobi:ListDocumentRetrieve` 权限（访问级别为 list，资源类型为全部资源）。
3. **调试**：可通过 OpenAPI Explorer 在线调试，自动生成 SDK 代码示例，免去手动签名。
4. **构造请求**：以 POST 方式发送请求，至少传入 `WorkspaceId`，按需组合筛选条件。

## 限制和注意事项

- **权限错误**：HTTP 403 + 错误码 `NoPermission` 通常由 `WorkspaceId` 赋值不正确导致，请优先检查该参数。
- **ContentType 与 SubContentType 联动**：二级分类的可选值取决于一级体裁的选择，传值不匹配可能导致无结果。
- **主题分类体系**：`SubjectClassify` 涵盖 14 个一级分类（国防、综合政务、经济管理等），每个一级下有若干二级分类，需按原文定义的枚举值传入。

> **注意**：[公文库检索](../../raw/_short/api-aimiaobi-2023-08-01-dir-public-library-retri-3189adb06a7c886c.md) 目录页中列出的接口路径使用了相对链接格式，实际 API endpoint 需参考阿里云 OpenAPI 门户确认完整的请求 URL 和签名方式。原始文档中请求语法部分仅标注了 `POST HTTP/1.1`，未给出完整路径，开发者应以 OpenAPI Explorer 或 SDK 生成的代码为准。

## 来源文档

- [公文库检索](../../raw/_short/api-aimiaobi-2023-08-01-dir-public-library-retri-3189adb06a7c886c.md) · [官网](https://help.aliyun.com/zh/model-studio/api-aimiaobi-2023-08-01-dir-public-library-retrieval)
- [ListDocumentRetrieve](../../raw/_short/api-aimiaobi-2023-08-01-listdocumentretrieve-4c7d5716896386e5.md) · [官网](https://help.aliyun.com/zh/model-studio/api-aimiaobi-2023-08-01-listdocumentretrieve)


