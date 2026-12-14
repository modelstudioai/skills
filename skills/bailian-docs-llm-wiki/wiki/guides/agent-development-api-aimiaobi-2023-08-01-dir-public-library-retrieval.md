# agent development api aimiaobi 2023 08 01 dir public library retrieval

本文档介绍了百炼平台中“全妙”解决方案下的公文库检索 API，主要包含 `ListDocumentRetrieve` 接口。该接口支持根据复杂的条件（如体裁、区域、时间、主题分类等）对政务公文库进行精准检索，适用于需要获取权威政策文件、法律法规及重要文章的 Agent 开发场景。

## 核心功能与接口

公文库检索模块目前主要提供以下核心能力：

*   **复杂条件检索**：支持通过关键词、文章体裁、二级分类、发文单位、发文字号、区域、时间范围等多维度组合查询。
*   **分页支持**：通过 `MaxResults` 和 `NextToken` 实现结果的分页获取。
*   **结构化返回**：返回包含标题、正文、链接、发布机构及发布日期等字段的标准化 JSON 数据。

具体接口定义请参考 [ListDocumentRetrieve](../../raw/_short/api-aimiaobi-2023-08-01-listdocumentretrieve-4c7d5716896386e5.md)。

## 关键请求参数

调用 `ListDocumentRetrieve` 接口时，需重点关注以下参数配置：

| 参数名 | 类型 | 必填 | 描述 |
| :--- | :--- | :--- | :--- |
| `WorkspaceId` | string | 是 | 百炼业务空间唯一标识。若赋值错误将导致权限校验失败。 |
| `Query` | string | 否 | 搜索关键词或自然语言查询语句。 |
| `ContentType` | string | 否 | 文章体裁。枚举值包括：0/null(全部), 1(公文), 2(重要文章), 5(政策解读), 6(法律条文), 7(规章法规), 8(总书记)。 |
| `SubContentType` | string | 否 | 文章体裁的二级分类。需配合 `ContentType` 使用，例如当 `ContentType=1`(公文) 时，可指定 `0`(决议)、`9`(报告) 等细分类型。 |
| `Region` | string | 否 | 区域筛选，支持输入省或市名称（如“北京市”、“吉林省”）。 |
| `Source` | string | 否 | 来源筛选。0:内部（本单位），1:外部（外单位）。 |
| `StartDate` / `EndDate` | string | 否 | 发文时间范围，格式为 `yyyy-MM-dd`。 |
| `SubjectClassify` | string | 否 | 主题分类，支持一级分类（如“国防和交流合作事务”、“综合政务”等）及其对应的二级分类。 |
| `ElementScope` | string | 否 | 检索要素范围。1:仅标题，0:全文（默认）。 |

> **注意**：在设置时间范围时，请确保 `StartDate` 早于或等于 `EndDate`。原始文档示例中出现了 `StartDate` (2025-10-10) 晚于 `EndDate` (2025-07-03) 的情况，实际开发中应避免此类逻辑错误，以免检索结果为空或报错。

## 使用方式与调试

### 1. OpenAPI Explorer 调试
开发者可直接在阿里云 OpenAPI Explorer 中运行该接口，系统会自动处理签名计算并生成 SDK 代码示例，极大降低集成难度。

### 2. iframe 嵌入方案
对于前端展示需求，全妙产品支持通过 iframe 方式嵌入检索界面。具体的对接方案和定制指南请参考官方文档中的 [客户对接_全妙公有云 iframe 定制方案](../../raw/_short/api-aimiaobi-2023-08-01-listdocumentretrieve-4c7d5716896386e5.md) 相关章节说明。

### 3. 授权信息
调用此 API 需要具备相应的 RAM 权限。操作点为 `aimiaobi:ListDocumentRetrieve`，访问级别为 `list`，资源类型为 `*全部资源`。请确保 RAM 用户或角色已授予此权限。

## 响应结构与限制

### 成功响应示例
接口返回标准 JSON 格式，主要字段如下：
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

### 常见错误码
*   **403 NoPermission**: 提示 "You are not authorized to perform this action."。通常由 `WorkspaceId` 填写错误或当前账号缺乏对应 RAM 权限导致。请检查 [公文库检索](../../raw/_short/api-aimiaobi-2023-08-01-dir-public-library-retri-3189adb06a7c886c.md) 目录下的权限配置说明。

### 注意事项
*   **数据时效性**：公文库内容会定期更新，建议在生产环境中缓存检索结果以优化性能，但需注意缓存过期策略以保证数据新鲜度。
*   **分页处理**：当 `TotalCount` 大于 `MaxResults` 时，必须使用返回的 `NextToken` 进行后续请求，直到 `NextToken` 为空或不再返回新数据。

## 来源文档

- [公文库检索](../../raw/_short/api-aimiaobi-2023-08-01-dir-public-library-retri-3189adb06a7c886c.md) · [官网](https://help.aliyun.com/zh/model-studio/api-aimiaobi-2023-08-01-dir-public-library-retrieval)
- [ListDocumentRetrieve](../../raw/_short/api-aimiaobi-2023-08-01-listdocumentretrieve-4c7d5716896386e5.md) · [官网](https://help.aliyun.com/zh/model-studio/api-aimiaobi-2023-08-01-listdocumentretrieve)


