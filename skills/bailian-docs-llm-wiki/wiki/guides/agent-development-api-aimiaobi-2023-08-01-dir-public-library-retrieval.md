# agent development api aimiaobi 2023 08 01 dir public library retrieval

公文库检索是 AiMiaoBi（全妙）API `2023-08-01` 版本下的一个接口目录，用于按复杂条件检索政务公文库。该目录当前仅包含 [ListDocumentRetrieve](../../raw/_short/api-aimiaobi-2023-08-01-listdocumentretrieve-4c7d5716896386e5.md) 一个接口，支持按体裁、区域、发文单位、时间范围、主题分类等维度组合过滤，并以分页方式返回公文标题、正文与来源链接。

## 接口概览

| 项目 | 说明 |
| --- | --- |
| 目录 | [公文库检索](../../raw/_short/api-aimiaobi-2023-08-01-dir-public-library-retri-3189adb06a7c886c.md) |
| 接口 | `ListDocumentRetrieve` |
| 产品 / 版本 | AiMiaoBi / `2023-08-01` |
| 请求方法 | `POST` |
| RAM Action | `aimiaobi:ListDocumentRetrieve`（访问级别 list，资源类型为全部资源，不支持资源级授权） |
| 调试入口 | OpenAPI Explorer，可在线运行并自动生成 SDK 示例 |

> **注意**：原始文档的「请求语法」仅给出 `POST HTTP/1.1`，未列出具体请求路径与 Endpoint。实际调用请以 OpenAPI Explorer 生成的 SDK 代码或 AiMiaoBi 产品的服务接入点为准。

## 关键请求参数

### 必填与分页

| 参数 | 类型 | 必填 | 说明 |
| --- | --- | --- | --- |
| `WorkspaceId` | string | 是 | 百炼业务空间唯一标识，形如 `llm-xxx` |
| `MaxResults` | integer | 否 | 单页最大返回结果数 |
| `NextToken` | string | 否 | 翻页游标，取上一次响应的 `NextToken` |

### 检索条件

| 参数 | 类型 | 说明 |
| --- | --- | --- |
| `Query` | string | 搜索关键词 |
| `ElementScope` | string | 检索要素范围：`1` 仅标题；`0` 全文（标题+内容，默认） |
| `ContentType` | string | 文章体裁一级分类，见下表 |
| `SubContentType` | string | 文章体裁二级分类，取值依赖 `ContentType` |
| `Region` | string | 区域，直接填省或市，如 `吉林省`、`北京市` |
| `Source` | string | 来源：`0` 内部（本单位）；`1` 外部（外单位） |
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
| `5` | 政策解读 | 原文未定义 |
| `6` | 法律条文 | `1` 宪法、`2` 法律、`6` 司法解释 |
| `7` | 规章法规 | `3` 行政法规、`4` 监察法规、`5` 地方性法规、`7` 部门规章、`8` 其他、`9` 党章党规 |
| `8` | 总书记 | `1` 动态、`2` 讲话、`3` 思想、`4` 理论 |

> **注意**：`ContentType` 枚举中不存在 `3`、`4`；`SubContentType` 在「公文」「规章法规」下也存在编号跳空（如规章法规无 `1`、`2`、`6`）。这些编号为历史保留值，请勿自行补齐或推断。另外 `ContentType=5`（政策解读）在原文中没有对应的二级分类定义，建议只传一级分类。

### SubjectClassify 主题分类

一级分类共 14 项：国防和交流合作事务、综合政务、国务院组织机构、行政监管与市场监管、经济管理、财政金融商贸、人事工作与社会保障、公共安全与社会管理、科教文体、医疗卫生、城乡建设与工业发展、自然资源与环境保护、农林水渔牧类、其他。每项下含若干二级分类（如「财政金融商贸」下有财政、金融、审计、商贸、海关），完整对照表见 [ListDocumentRetrieve](../../raw/_short/api-aimiaobi-2023-08-01-listdocumentretrieve-4c7d5716896386e5.md) 的 `SubjectClassify` 参数说明。

> **注意**：原文示例值为一级分类名（`国防和交流合作事务`），但未说明二级分类的传参格式（是否用分隔符拼接、能否多值）。集成前建议先用一级分类验证，再通过 OpenAPI Explorer 实测二级分类写法。

## 返回结构

| 字段 | 类型 | 说明 |
| --- | --- | --- |
| `Success` | boolean | 调用是否成功 |
| `Code` / `Message` | string | 状态码 / 错误说明，成功时为 `successful` / `success` |
| `HttpStatusCode` | integer | HTTP 状态码 |
| `RequestId` | string | 请求 ID，排查问题时提供 |
| `TotalCount` | integer | 命中总数 |
| `MaxResults` | integer | 本页返回的最大记录数 |
| `NextToken` | string | 下一页游标 |
| `Data` | array\<object\> | 公文列表 |

`Data` 元素字段：`Title`（标题）、`Essay`（正文）、`Link`（原文链接）、`IssuingAuthority`（发布机构）、`PublicationDate`（发布日期，如 `2023-02-01`）。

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

1. **准备 WorkspaceId**：在百炼控制台获取业务空间 ID，作为必填参数传入。
2. **配置 RAM 权限**：为调用方授予 `aimiaobi:ListDocumentRetrieve`；该操作不支持资源级授权，策略中资源需写 `*`。
3. **构造检索条件**：至少给出 `Query` 或一组过滤条件（体裁、区域、时间区间、发文单位等），条件之间为组合过滤关系。
4. **分页遍历**：首次请求不传 `NextToken`；若响应中 `NextToken` 非空，则带上该值继续请求，直到返回空游标或已累计到 `TotalCount`。
5. **落地展示**：`Essay` 为全文正文，可能较长，建议按需截断或异步加载；`Link` 可用于跳转原文核验。

如需将全妙能力整体嵌入自有系统而非逐接口调用，可参考原文提到的 iframe 定制方案（客户对接\_全妙公有云 iframe 定制方案），详见 [公文库检索](../../raw/_short/api-aimiaobi-2023-08-01-dir-public-library-retri-3189adb06a7c886c.md) 目录下的接口说明引用。

## 限制与注意事项

- **权限错误**：HTTP `403` + `NoPermission`（`You are not authorized to perform this action.`）通常由 `WorkspaceId` 赋值错误或未授权导致，优先核对业务空间 ID。更多错误码见阿里云 AiMiaoBi `2023-08-01` 错误中心。
- **分页上限未声明**：原文未给出 `MaxResults` 的取值范围与默认值（示例值 `94`、返回值 `71` 仅为占位示例），生产环境建议显式设置一个保守值（如 20–50）并做超时与重试保护。
- **时间参数语义**：`StartDate` / `EndDate` 必须为 `yyyy-MM-dd`。原文示例中 `StartDate=2025-10-10`、`EndDate=2025-07-03` 起始晚于结束，属文档示例笔误。

> **注意**：调用时请自行保证 `StartDate <= EndDate`，不要照抄原文示例值；原文未说明区间非法时是报错还是返回空集，需在联调阶段验证。

- **枚举以字符串传递**：`ContentType`、`SubContentType`、`Source`、`ElementScope` 虽为数字含义，但类型均为 string，需按字符串传参。
- **数据范围**：该接口面向政务公文库，返回内容为公开政务文献，不适合作为通用网页或私域知识库检索使用。

## 来源文档

- [公文库检索](../../raw/_short/api-aimiaobi-2023-08-01-dir-public-library-retri-3189adb06a7c886c.md) · [官网](https://help.aliyun.com/zh/model-studio/api-aimiaobi-2023-08-01-dir-public-library-retrieval)
- [ListDocumentRetrieve](../../raw/_short/api-aimiaobi-2023-08-01-listdocumentretrieve-4c7d5716896386e5.md) · [官网](https://help.aliyun.com/zh/model-studio/api-aimiaobi-2023-08-01-listdocumentretrieve)


