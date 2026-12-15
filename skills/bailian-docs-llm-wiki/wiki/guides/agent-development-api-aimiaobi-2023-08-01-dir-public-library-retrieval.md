# agent development api aimiaobi 2023 08 01 dir public library retrieval

本文档介绍全妙（AiMiaoBi）产品中用于政务公文库检索的 API 接口 `ListDocumentRetrieve`。该接口支持基于复杂条件（如体裁、区域、时间、主题分类等）对公有云政务公文库进行精准检索，适用于需要获取权威政策文件、法律法规及重要文章的 Agent 开发场景。核心功能涵盖多维度过滤与分页查询，旨在为智能体提供高质量的背景知识支撑。

## 核心功能与适用场景

`ListDocumentRetrieve` 是 [公文库检索](../../raw/_short/api-aimiaobi-2023-08-01-dir-public-library-retri-3189adb06a7c886c.md) 目录下的主要接口，专门针对政务公文场景设计。开发者可通过该接口实现以下能力：

*   **多维度检索**：支持按文章体裁（公文、法律、政策解读等）、发文单位、发文字号、区域及时间范围进行组合筛选。
*   **语义与关键词匹配**：通过 `Query` 参数输入搜索条件，结合 `ElementScope` 控制检索范围（仅标题或全文）。
*   **结构化数据返回**：返回包含标题、正文、链接、发布机构及日期的结构化 JSON 数据，便于后续处理或直接嵌入应用。

> **注意**：全妙产品支持 iframe 嵌入方案，若需前端直接集成而非后端 API 调用，请参考文档中提到的 [客户对接_全妙公有云 iframe 定制方案](../../raw/_short/api-aimiaobi-2023-08-01-listdocumentretrieve-4c7d5716896386e5.md)。

## 关键请求参数

调用该接口时，需重点关注以下参数配置。详细定义参见 [ListDocumentRetrieve](../../raw/_short/api-aimiaobi-2023-08-01-listdocumentretrieve-4c7d5716896386e5.md) 的请求参数表。

| 参数名 | 类型 | 必填 | 描述 | 示例值 |
| :--- | :--- | :--- | :--- | :--- |
| **WorkspaceId** | string | 是 | 百炼业务空间唯一标识，需提前获取。 | `llm-xxx` |
| **Query** | string | 否 | 搜索关键词或自然语言查询语句。 | `乡村振兴政策` |
| **ContentType** | string | 否 | 文章体裁一级分类。<br>`0/null`: 全部<br>`1`: 公文<br>`2`: 重要文章<br>`5`: 政策解读<br>`6`: 法律条文<br>`7`: 规章法规<br>`8`: 总书记 | `1` |
| **SubContentType** | string | 否 | 文章体裁二级分类，依赖 `ContentType` 取值。例如当 `ContentType=1` (公文) 时，`14` 代表纪要。 | `14` |
| **Region** | string | 否 | 区域名称，支持省或市。 | `北京市` |
| **StartDate / EndDate** | string | 否 | 发文时间范围，格式 `yyyy-MM-dd`。 | `2023-01-01` |
| **Office** | string | 否 | 发文单位名称。 | `国务院办公室` |
| **SubjectClassify** | string | 否 | 主题分类，支持“国防和交流合作事务”、“综合政务”等一级分类。 | `综合政务` |
| **MaxResults** | integer | 否 | 单次请求最大返回结果数。 | `94` |
| **NextToken** | string | 否 | 分页令牌，用于获取下一页数据。 | `cEoBWREAXdxaOyjq...` |

### 体裁与子体裁映射逻辑

`SubContentType` 的有效值取决于 `ContentType`。常见映射如下：
*   **公文 (`ContentType=1`)**: 决议(0), 决定(1), 通知(7), 报告(9), 请示(10), 批复(11), 函(13), 纪要(14) 等。
*   **法律条文 (`ContentType=6`)**: 宪法(1), 法律(2), 司法解释(6)。
*   **规章法规 (`ContentType=7`)**: 行政法规(3), 部门规章(7), 党章党规(9)。

## 使用方式与响应结构

### 请求语法

```http
POST HTTP/1.1
Content-Type: application/json
```

建议在 OpenAPI Explorer 中进行调试，以自动生成 SDK 代码并处理签名计算。

### 响应示例

成功调用后，接口将返回包含 `Data` 数组的对象。每个元素代表一篇检索到的公文。

```json
{
  "Code": "successful",
  "Data": [
    {
      "Title": "关于推进乡村振兴的实施意见",
      "Essay": "为深入贯彻...",
      "Link": "https://example.com/doc/123",
      "IssuingAuthority": "农业农村部",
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

### 分页处理

由于公文库数据量较大，接口采用 Token 机制进行分页。
1. 首次请求不传 `NextToken`。
2. 检查响应中的 `NextToken` 字段。
3. 若存在 `NextToken`，在下一次请求中将其作为参数传入，直至获取所有所需数据或 `NextToken` 为空。

## 限制与注意事项

1.  **权限要求**：调用此 API 需要具备 RAM 权限 `aimiaobi:ListDocumentRetrieve`。若返回 `403 NoPermission`，请检查 `WorkspaceId` 是否正确以及当前用户是否拥有对应权限。
2.  **日期格式严格性**：`StartDate` 和 `EndDate` 必须严格遵循 `yyyy-MM-dd` 格式，否则可能导致检索失败或结果不准确。
3.  **空值处理**：`ContentType` 若不传或传 `null`/`0`，默认检索全部体裁。建议明确指定体裁以提高检索精度。
4.  **性能考量**：`MaxResults` 设置过大可能影响响应速度，建议根据实际展示需求合理设置（如 10-50 条）。
5.  **数据时效性**：检索结果依赖于后台公文库的更新频率，对于极新发布的文件可能存在索引延迟。

## 来源文档

- [ListDocumentRetrieve](../../raw/_short/api-aimiaobi-2023-08-01-listdocumentretrieve-4c7d5716896386e5.md) · [官网](https://help.aliyun.com/zh/model-studio/api-aimiaobi-2023-08-01-listdocumentretrieve)
- [公文库检索](../../raw/_short/api-aimiaobi-2023-08-01-dir-public-library-retri-3189adb06a7c886c.md) · [官网](https://help.aliyun.com/zh/model-studio/api-aimiaobi-2023-08-01-dir-public-library-retrieval)


