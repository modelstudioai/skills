# agent development api aimiaobi 2023 08 01 dir public library retrieval

本页汇总 AiMiaoBi（全妙）`2023-08-01` 版本 API 中「公文库检索」目录下的接口能力，当前该目录仅包含 `ListDocumentRetrieve` 一个接口，用于按体裁、区域、发文单位、时间范围、主题分类等复杂条件检索政务公文库。内容面向需要在智能体应用中接入公文检索能力的开发者，涵盖鉴权、参数枚举、分页方式与返回结构。原始定义参见 [公文库检索](../../raw/_short/api-aimiaobi-2023-08-01-dir-public-library-retri-3189adb06a7c886c.md) 与 [ListDocumentRetrieve](../../raw/_short/api-aimiaobi-2023-08-01-listdocumentretrieve-4c7d5716896386e5.md)。

## 1. 接口清单与能力范围

| 接口 | 方法 | 说明 |
| --- | --- | --- |
| `ListDocumentRetrieve` | POST | 根据复杂条件检索政务公文库，返回文章标题、正文、链接、发布机构、发布日期 |

- 该接口属于**数据检索类**能力，不涉及模型推理参数（无 temperature、top_p 等），也不返回模型生成内容。
- 全妙产品支持 iframe 嵌入方式对接前端，详见原文中的「客户对接_全妙公有云 iframe 定制方案」链接（[ListDocumentRetrieve](../../raw/_short/api-aimiaobi-2023-08-01-listdocumentretrieve-4c7d5716896386e5.md) 的「接口说明」章节）。

## 2. 鉴权与调用方式

RAM 授权信息：

| 操作（Action） | 访问级别 | 资源类型 | 条件关键字 | 关联操作 |
| --- | --- | --- | --- | --- |
| `aimiaobi:ListDocumentRetrieve` | list | 全部资源（`*`，必选） | 无 | 无 |

调用要点：

1. 请求方法为 `POST`，使用 AiMiaoBi `2023-08-01` 版本的 RPC 风格签名。
2. 可在 OpenAPI Explorer 中直接调试，免去手工计算签名，并可自动生成 SDK 示例代码。
3. `WorkspaceId` 为百炼业务空间唯一标识（形如 `llm-xxxx`），需先在百炼控制台获取；该值错误会直接返回 403。

> **注意**：[ListDocumentRetrieve](../../raw/_short/api-aimiaobi-2023-08-01-listdocumentretrieve-4c7d5716896386e5.md) 的「请求语法」仅给出 `POST HTTP/1.1`，未列出具体路径与 Endpoint。实际接入时请以 OpenAPI Explorer 生成的 SDK 代码或 AiMiaoBi 产品 Endpoint 为准，不要按该片段拼接 URL。

## 3. 关键请求参数

### 3.1 必填与分页

| 参数 | 类型 | 必填 | 说明 |
| --- | --- | --- | --- |
| `WorkspaceId` | string | 是 | 百炼业务空间 ID，示例 `llm-` |
| `MaxResults` | integer | 否 | 单页最大返回结果数 |
| `NextToken` | string | 否 | 下一页 token，取自上一次响应的 `NextToken` |

分页采用 **Token 游标**模式：首次请求不传 `NextToken`，后续将响应中的 `NextToken` 回传，直至其为空。`TotalCount` 表示命中总数，可用于进度展示。

### 3.2 检索条件

| 参数 | 类型 | 说明 |
| --- | --- | --- |
| `Query` | string | 检索关键词 |
| `ElementScope` | string | 检索要素范围：`1` 仅标题；`0` 全文（标题+内容，默认） |
| `Region` | string | 区域，直接传省或市名，如 `吉林省`、`北京市` |
| `Source` | string | 来源：`0` 内部（本单位）；`1` 外部（外单位） |
| `StartDate` | string | 发文起始时间，`yyyy-MM-dd` |
| `EndDate` | string | 发文结束时间，`yyyy-MM-dd` |
| `Office` | string | 发文单位，如 `国务院办公室` |
| `WordSize` | string | 发文字号，如 `宁民规〔2020〕5号` |

### 3.3 体裁枚举 `ContentType` / `SubContentType`

`ContentType`（一级体裁）：`0` 或 null = 全部（默认）、`1` 公文、`2` 重要文章、`5` 政策解读、`6` 法律条文、`7` 规章法规、`8` 总书记。

`SubContentType`（二级分类）**取值含义依赖 `ContentType`**，同一数字在不同体裁下语义不同：

| ContentType | SubContentType 取值 |
| --- | --- |
| 1 公文 | `-1` 其他、`0` 决议、`1` 决定、`2` 令、`3` 公报、`4` 公告、`5` 通告、`6` 意见、`7` 通知、`8` 通报、`9` 报告、`10` 请示、`11` 批复、`12` 议案、`13` 函、`14` 纪要 |
| 2 重要文章 | `1` 重要评论、`2` 重要理论、`3` 其他文章 |
| 6 法律条文 | `1` 宪法、`2` 法律、`6` 司法解释 |
| 7 规章法规 | `3` 行政法规、`4` 监察法规、`5` 地方性法规、`7` 部门规章、`8` 其他、`9` 党章党规 |
| 8 总书记 | `1` 动态、`2` 讲话、`3` 思想、`4` 理论 |

> **注意**：`ContentType=5`（政策解读）在原文中未给出对应的 `SubContentType` 枚举；`ContentType=0`（全部）时是否允许传 `SubContentType` 也未说明。建议这两类场景只传 `ContentType`，避免二级分类被错误解释。枚举定义以 [ListDocumentRetrieve](../../raw/_short/api-aimiaobi-2023-08-01-listdocumentretrieve-4c7d5716896386e5.md) 为准。

### 3.4 主题分类 `SubjectClassify`

按「一级分类 / 二级分类」两层组织，可直接传分类名称（示例值为一级分类 `国防和交流合作事务`）：

| 一级分类 | 二级分类 |
| --- | --- |
| 国防和交流合作事务 | 国防、对外事务、军事工作、港澳台侨工作 |
| 综合政务 | 二十大、政务公开与督查、联合政务、党建工作、会议及提案、政务文件管理、其他政务 |
| 国务院组织机构 | 国务院、国务院办公厅、国务院机构 |
| 行政监管与市场监管 | 行政监管、信用监管、产品质量监督、安全生产监管、市场监管 |
| 经济管理 | 国民经济、市场经济、经济体制改革、国有资产监管 |
| 财政金融商贸 | 财政、金融、审计、商贸、海关 |
| 人事工作与社会保障 | 人事工作、人口与计划生育、妇女儿童工作、扶贫、减灾救灾、公共服务、社会福利与救助、优抚安置、社会保障 |
| 公共安全与社会管理 | 公安、安全、司法、消防、民族、宗教 |
| 科教文体 | 文化、科技创新、教育、知识产权、新闻出版、广电与互联网、体育、旅游 |
| 医疗卫生 | 卫生、医疗、动物医学 |
| 城乡建设与工业发展 | 城乡建设、工业、交通 |
| 自然资源与环境保护 | 国土资源、能源、土木、气象、环境保护 |
| 农林水渔牧类 | 农业、林业、水利、渔业、畜牧业 |
| 其他 | 其他 |

## 4. 返回结构

| 字段 | 类型 | 说明 |
| --- | --- | --- |
| `Code` | string | 业务状态码，成功为 `successful` |
| `Success` | boolean | 是否成功 |
| `Message` | string | 错误说明 |
| `HttpStatusCode` | integer | HTTP 状态码 |
| `RequestId` | string | 请求 ID，排障时提供 |
| `MaxResults` | integer | 本页返回的最大记录数 |
| `NextToken` | string | 下一页 token |
| `TotalCount` | integer | 命中总数 |
| `Data` | array\<object\> | 命中文档列表 |

`Data[]` 元素字段：`Title`（标题）、`Essay`（正文）、`Link`（原文链接）、`IssuingAuthority`（发布机构）、`PublicationDate`（发布日期，如 `2023-02-01`）。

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

## 5. 典型使用流程

1. 获取 `WorkspaceId`，并为 RAM 用户/角色授予 `aimiaobi:ListDocumentRetrieve`。
2. 构造检索条件：`Query` + `ContentType`/`SubContentType` + `Region`/`Office`/时间区间 + `SubjectClassify`，设置 `MaxResults`。
3. 发起 POST 请求，校验 `Success == true` 且 `Code == "successful"`。
4. 消费 `Data[]`（可将 `Essay` 作为上下文喂给下游写作/问答智能体，`Link` 用于溯源展示）。
5. 若 `NextToken` 非空，携带该 token 继续翻页，直至取完 `TotalCount`。

## 6. 限制与注意事项

- **权限**：该操作不支持资源级授权，资源类型为「全部资源」；缺少权限或 `WorkspaceId` 赋值错误时返回 `403 / NoPermission / You are not authorized to perform this action.`，排查方向为 `WorkspaceId`。更多错误码见 AiMiaoBi 错误中心。
- **参数类型**：`ContentType`、`SubContentType`、`Source`、`ElementScope` 虽为枚举数字，但类型均为 **string**，需按字符串传参；`MaxResults` 为 integer。
- **默认值**：`ContentType` 默认全部，`ElementScope` 默认 `0`（全文检索）。全文检索召回更广但噪声更多，标题检索（`1`）精度更高。
- **时间参数**：`StartDate`/`EndDate` 必须为 `yyyy-MM-dd`，且需保证起始不晚于结束。
- **正文体积**：`Data[].Essay` 返回完整正文，配合较大的 `MaxResults` 会显著放大响应体与下游 token 消耗，建议分页小批量拉取并按需截断。
- **枚举演进**：体裁与主题分类属于业务枚举，可能随公文库更新而扩展；接口变更记录请参考原文「变更历史」指向的官方变更详情页。

> **注意**：[ListDocumentRetrieve](../../raw/_short/api-aimiaobi-2023-08-01-listdocumentretrieve-4c7d5716896386e5.md) 中 `StartDate` 示例为 `2025-10-10`、`EndDate` 示例为 `2025-07-03`，起始晚于结束，属于文档示例笔误，请勿直接照抄该组合；同时请求示例 `MaxResults=94` 与响应示例 `MaxResults=71` 并非同一次调用，二者不构成对应关系。

> **注意**：目录页 [公文库检索](../../raw/_short/api-aimiaobi-2023-08-01-dir-public-library-retri-3189adb06a7c886c.md) 当前仅索引 `ListDocumentRetrieve` 一个接口，未提供公文库写入/管理类 API；若需要公文入库或自定义库能力，需另行确认全妙产品的其他接口或 iframe 对接方案。

## 来源文档

- [公文库检索](../../raw/_short/api-aimiaobi-2023-08-01-dir-public-library-retri-3189adb06a7c886c.md) · [官网](https://help.aliyun.com/zh/model-studio/api-aimiaobi-2023-08-01-dir-public-library-retrieval)
- [ListDocumentRetrieve](../../raw/_short/api-aimiaobi-2023-08-01-listdocumentretrieve-4c7d5716896386e5.md) · [官网](https://help.aliyun.com/zh/model-studio/api-aimiaobi-2023-08-01-listdocumentretrieve)


