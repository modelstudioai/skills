# agent development api aimiaobi 2023 08 01 dir public library retrieval

公文库检索是 AiMiaoBi（全妙）API `2023-08-01` 版本下的一个接口目录，用于按复杂条件检索政务公文库。该目录当前仅包含 `ListDocumentRetrieve` 一个接口，支持按体裁、区域、发文单位、时间范围、主题分类等维度过滤，并返回公文标题、正文、链接等结构化结果。本文汇总接口的调用方式、参数取值与使用限制，便于开发者快速集成。

## 功能概览

| 项目 | 说明 |
| --- | --- |
| API 产品 / 版本 | AiMiaoBi / `2023-08-01` |
| 目录 | 公文库检索（dir-public-library-retrieval） |
| 接口 | `ListDocumentRetrieve` |
| 能力 | 根据复杂条件检索政务公文库，支持分页 |
| 请求方法 | `POST` |
| RAM Action | `aimiaobi:ListDocumentRetrieve`（访问级别 list，资源类型为「全部资源」，不支持资源级授权） |

目录结构见 [公文库检索](../../raw/_short/api-aimiaobi-2023-08-01-dir-public-library-retri-3189adb06a7c886c.md)，接口完整定义见 [ListDocumentRetrieve](../../raw/_short/api-aimiaobi-2023-08-01-listdocumentretrieve-4c7d5716896386e5.md)。

> **注意**：本接口是数据检索类 API，不涉及大模型选择或生成参数；不要与百炼的模型调用 / 应用调用接口混用。若需要的是页面级集成而非数据检索，全妙另提供 iframe 嵌入方案（参见原文「接口说明」中引用的《客户对接_全妙公有云 iframe 定制方案》）。

## 关键参数

### 必填与分页

| 参数 | 类型 | 必填 | 说明 |
| --- | --- | --- | --- |
| `WorkspaceId` | string | 是 | 百炼业务空间唯一标识，形如 `llm-xxx`，需先在控制台获取 |
| `MaxResults` | integer | 否 | 单页最大返回结果数 |
| `NextToken` | string | 否 | 下一页 token，取自上一次响应的 `NextToken` |

### 检索条件

| 参数 | 类型 | 说明 |
| --- | --- | --- |
| `Query` | string | 搜索关键词 |
| `ElementScope` | string | 检索要素范围：`1` 仅标题，`0` 全文（标题+内容，默认） |
| `ContentType` | string | 文章体裁一级分类，见下表 |
| `SubContentType` | string | 文章体裁二级分类，取值依赖 `ContentType` |
| `Region` | string | 区域，直接填省或市，如 `吉林省`、`北京市` |
| `Source` | string | 来源：`0` 内部（本单位），`1` 外部（外单位） |
| `StartDate` / `EndDate` | string | 发文起止时间，格式 `yyyy-MM-dd` |
| `Office` | string | 发文单位，如 `国务院办公室` |
| `WordSize` | string | 发文字号，如 `宁民规〔2020〕5号` |
| `SubjectClassify` | string | 主题分类，支持一级/二级分类名称 |

### ContentType 与 SubContentType 对应关系

| ContentType | 含义 | SubContentType 可选值 |
| --- | --- | --- |
| `0` / null | 全部（默认） | — |
| `1` | 公文 | `-1` 其他、`0` 决议、`1` 决定、`2` 令、`3` 公报、`4` 公告、`5` 通告、`6` 意见、`7` 通知、`8` 通报、`9` 报告、`10` 请示、`11` 批复、`12` 议案、`13` 函、`14` 纪要 |
| `2` | 重要文章 | `1` 重要评论、`2` 重要理论、`3` 其他文章 |
| `5` | 政策解读 | 原文未列出 |
| `6` | 法律条文 | `1` 宪法、`2` 法律、`6` 司法解释 |
| `7` | 规章法规 | `3` 行政法规、`4` 监察法规、`5` 地方性法规、`7` 部门规章、`8` 其他、`9` 党章党规 |
| `8` | 总书记 | `1` 动态、`2` 讲话、`3` 思想、`4` 理论 |

> **注意**：`ContentType` 枚举中不存在 `3`、`4`，且 `5`（政策解读）在原文中没有给出对应的 `SubContentType` 列表；各体裁的二级编号也不连续（如规章法规缺 `1`、`2`、`6`）。请勿按连续序号推断取值，务必以 [ListDocumentRetrieve](../../raw/_short/api-aimiaobi-2023-08-01-listdocumentretrieve-4c7d5716896386e5.md) 中的枚举为准。

### SubjectClassify 一级分类

`国防和交流合作事务`、`综合政务`、`国务院组织机构`、`行政监管与市场监管`、`经济管理`、`财政金融商贸`、`人事工作与社会保障`、`公共安全与社会管理`、`科教文体`、`医疗卫生`、`城乡建设与工业发展`、`自然资源与环境保护`、`农林水渔牧类`、`其他`。

每个一级分类下有若干二级分类（例如 `财政金融商贸` → 财政 / 金融 / 审计 / 商贸 / 海关），完整对照表见原始文档。

## 使用方式

1. **获取 WorkspaceId**：在百炼控制台获取业务空间 ID，作为必填参数传入。
2. **配置权限**：为 RAM 用户或角色授予 `aimiaobi:ListDocumentRetrieve` 权限；该操作不支持资源级授权，策略中资源需写为 `*`。
3. **调试**：可在 OpenAPI Explorer 中直接运行接口，免去签名计算，并自动生成 SDK 示例代码。
4. **发起请求**：以 `POST` 方式调用，按需组合检索条件。
5. **翻页**：响应中若返回非空 `NextToken`，将其带入下一次请求继续拉取；`TotalCount` 为命中总数。

### 返回结构

| 字段 | 类型 | 说明 |
| --- | --- | --- |
| `Success` | boolean | 是否成功 |
| `Code` / `Message` | string | 状态码（成功为 `successful`）与错误说明 |
| `HttpStatusCode` | integer | HTTP 状态码 |
| `RequestId` | string | 请求 ID，排查问题时提供 |
| `TotalCount` | integer | 命中总数 |
| `MaxResults` | integer | 本页返回的最大记录数 |
| `NextToken` | string | 下一页 token |
| `Data` | array\<object\> | 结果列表 |
| `Data[].Title` | string | 标题 |
| `Data[].Essay` | string | 正文 |
| `Data[].Link` | string | 原文链接 |
| `Data[].IssuingAuthority` | string | 发布机构 |
| `Data[].PublicationDate` | string | 发布日期，如 `2023-02-01` |

正常返回示例（JSON）：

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

- **权限错误**：HTTP `403` + 错误码 `NoPermission`（`You are not authorized to perform this action.`）时，优先检查 `WorkspaceId` 是否正确赋值，其次确认 RAM 授权。更多错误码见阿里云错误中心（AiMiaoBi / 2023-08-01）。
- **分页上限未明确**：原文未给出 `MaxResults` 的取值范围与默认值（示例值 `94`、返回值 `71` 仅为占位示例），生产环境建议显式设置一个较小的页大小并结合 `NextToken` 循环拉取。
- **时间参数需自行校验**：原文示例中 `StartDate=2025-10-10`、`EndDate=2025-07-03` 出现起始晚于结束的情况，属文档示例笔误。调用方应保证 `StartDate <= EndDate`，并严格使用 `yyyy-MM-dd` 格式。
- **分类参数为强耦合**：`SubContentType` 必须与 `ContentType` 匹配，跨体裁传值（如 `ContentType=1` 搭配 `SubContentType=6`）语义不明确，应避免。
- **返回正文体积**：`Data[].Essay` 为公文全文，批量检索时响应体可能较大，注意超时与内存开销；仅需列表展示时可只取 `Title`、`Link`、`PublicationDate`。
- **目录可能扩展**：当前 [公文库检索](../../raw/_short/api-aimiaobi-2023-08-01-dir-public-library-retri-3189adb06a7c886c.md) 目录下仅列出 `ListDocumentRetrieve`，后续新增接口请以官方变更历史为准。

## 来源文档

- [公文库检索](../../raw/_short/api-aimiaobi-2023-08-01-dir-public-library-retri-3189adb06a7c886c.md) · [官网](https://help.aliyun.com/zh/model-studio/api-aimiaobi-2023-08-01-dir-public-library-retrieval)
- [ListDocumentRetrieve](../../raw/_short/api-aimiaobi-2023-08-01-listdocumentretrieve-4c7d5716896386e5.md) · [官网](https://help.aliyun.com/zh/model-studio/api-aimiaobi-2023-08-01-listdocumentretrieve)


