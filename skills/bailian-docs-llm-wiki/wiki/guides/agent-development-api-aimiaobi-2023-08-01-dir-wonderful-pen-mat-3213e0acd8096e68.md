# agent development api aimiaobi 2023 08 01 dir wonderful pen mat 3213e0acd8096e68

本页汇总 AiMiaoBi（妙笔）`2023-08-01` 版本中「素材库 - 自定义文本」目录下的全部 API，包括自定义文本的增删改查以及从 URL 提取文档内容的能力。这些接口用于为妙笔写作类应用维护可复用的文本素材，所有操作均以 `AgentKey`（业务空间）为隔离边界。完整接口清单见 [妙笔-素材库-自定义文本](../../raw/_short/api-aimiaobi-2023-08-01-dir-wonderful-pen-materi-e051ab36110d3617.md)。

## 接口总览

| 接口 | 功能 | RAM Action | 访问级别 |
| --- | --- | --- | --- |
| SaveCustomText | 新建一条自定义文本 | `aimiaobi:SaveCustomText` | create |
| GetCustomText | 按主键 ID 查询单条文本 | `aimiaobi:GetCustomText` | get |
| ListCustomText | 获取当前业务空间的文本列表 | `aimiaobi:ListCustomText` | list |
| UpdateCustomText | 更新标题 / 内容 | `aimiaobi:UpdateCustomText` | update |
| DeleteCustomText | 按主键 ID 删除 | `aimiaobi:DeleteCustomText` | delete |
| DocumentExtraction | 从 URL 批量提取文档内容 | `aimiaobi:DocumentExtraction` | get |

六个接口的资源类型均为「全部资源」（不支持资源级授权），无条件关键字、无关联操作。RAM 策略示例：

```json
{
  "Version": "1",
  "Statement": [
    {
      "Effect": "Allow",
      "Action": [
        "aimiaobi:SaveCustomText",
        "aimiaobi:GetCustomText",
        "aimiaobi:ListCustomText",
        "aimiaobi:UpdateCustomText",
        "aimiaobi:DeleteCustomText",
        "aimiaobi:DocumentExtraction"
      ],
      "Resource": "*"
    }
  ]
}
```

## 公共参数与返回结构

### 请求侧

| 参数 | 类型 | 必填 | 说明 |
| --- | --- | --- | --- |
| AgentKey | string | 是（全部接口） | 业务空间唯一标识，形如 `xxxxx_p_efm`，获取方式参见官方「获取 AccessKey、AppId 和 AgentKey」文档 |
| CommodityCode | string | 否 | 商品 code；除 DocumentExtraction 外的五个接口均支持 |

### 返回侧（PlainResult）

所有接口共用同一外层结构：

| 字段 | 类型 | 说明 |
| --- | --- | --- |
| RequestId | string | 请求唯一标识，排障时提供该值 |
| Success | boolean | `true` 成功 / `false` 失败 |
| Code | string | 状态码 |
| Message | string | 错误说明 |
| HttpStatusCode | integer | HTTP 状态码，正常为 200 |
| Data | 随接口变化 | 业务数据，见下文各接口 |

> **注意**：`Code` 字段的示例值在不同文档中不一致——[GetCustomText - 获取自定义文本](../../raw/_short/api-aimiaobi-2023-08-01-getcustomtext-8157bfb9335a59f8.md) 与 [UpdateCustomText - 更新自定义文本](../../raw/_short/api-aimiaobi-2023-08-01-updatecustomtext-8c266521c9515813.md) 给出的是 `NoData`，而其余接口给出的是 `successful`。**不要以 `Code == "successful"` 作为成功判据**，请统一使用 `Success` 布尔值（必要时结合 `HttpStatusCode`）。

## 各接口关键参数

### SaveCustomText — 保存

请求：`AgentKey`（必填）、`Title`（可选）、`Content`（可选）、`CommodityCode`（可选）。
返回：`Data` 为 `long`，即新建记录的主键 ID（示例 `5`）。后续 Get / Update / Delete 均依赖此 ID，建议落库保存。详见 [SaveCustomText - 保存自定义文本](../../raw/_short/api-aimiaobi-2023-08-01-savecustomtext-3e5e75cf554b196d.md)。

### GetCustomText — 获取单条

请求：`AgentKey`、`Id`（long，必填）、`CommodityCode`（可选）。
返回：`Data` 为对象，字段包括 `Id`、`Title`、`Content`、`CreateTime`、`CreateUser`、`UpdateTime`、`UpdateUser`。

### ListCustomText — 获取列表

请求：仅 `AgentKey`（必填）与 `CommodityCode`（可选）。
返回：`Data` 为 `array<object>`，元素结构与 GetCustomText 的 `Data` 一致。

> **注意**：该接口未定义分页参数（无 PageNumber / PageSize / MaxResults / NextToken），也未在文档中说明返回条数上限。素材量较大时不要假设一次调用能取回全量数据，需实测确认服务端行为。

### UpdateCustomText — 更新

请求：`AgentKey`、`Id`（必填）、`Title`（可选）、`Content`（可选）、`CommodityCode`（可选）。
返回：`Data` 为 `long`（示例 `48`）。文档未明确该数值语义，且示例中与入参 `Id`（`96`）不同，请勿直接假定它等于被更新记录的 ID。

### DeleteCustomText — 删除

请求：`AgentKey`、`Id`（必填）、`CommodityCode`（可选）。
返回：`Data` 为 `boolean`，表示是否删除成功。注意区分外层 `Success`（调用是否成功）与 `Data`（删除结果）。参见 [DeleteCustomText - 删除自定义文本](../../raw/_short/api-aimiaobi-2023-08-01-deletecustomtext-49ecdbe276c7d043.md)。

### DocumentExtraction — 文档提取

请求：`AgentKey`（必填）、`Urls`（array，必填），数组元素为 `Url`（string，必填），**单个 URL 长度不得超过 2048**。该接口不接受 `CommodityCode`。

返回：`Data` 为 `array<object>`，每个文档对象包含：

| 字段 | 说明 |
| --- | --- |
| DocUuid | 内部文档唯一标识（如 `8df2d69d63a247b6b52ff455b2d426b6`） |
| DocId | 文档-自定义的唯一 ID |
| Title / Content / Summary | 标题 / 正文 / 摘要 |
| Author / Source / Tag | 作者 / 来源 / 标签 |
| PubTime | 发布时间，示例格式 `2024-05-14 08:54:33` |
| Url | 文章 URL |

完整字段与示例见 [DocumentExtraction - 文档提取](../../raw/_short/api-aimiaobi-2023-08-01-documentextraction-aa864d298372391a.md)。

## 使用方式

1. **准备凭证**：获取 AccessKey 与目标业务空间的 `AgentKey`，并为调用方授予上表中的 RAM Action。
2. **调试**：在 OpenAPI Explorer 中直接运行接口（免签名计算），成功后可自动生成 SDK 代码示例。入口形如 `https://api.aliyun.com/api/AiMiaoBi/2023-08-01/<接口名>`，例如 `.../SaveCustomText`。
3. **典型链路（URL → 素材）**：
   - 调用 `DocumentExtraction` 传入待抓取链接，拿到 `Title` / `Content`；
   - 调用 `SaveCustomText` 写入素材库，记录返回的 `Id`；
   - 通过 `ListCustomText` / `GetCustomText` 检索，`UpdateCustomText` 修订，`DeleteCustomText` 清理。
4. **错误处理**：以 `Success` 判定结果，失败时读取 `Code` / `Message` 并保留 `RequestId`；错误码清单见 `https://api.aliyun.com/document/AiMiaoBi/2023-08-01/errorCode`。

## 限制与注意事项

- **业务空间隔离**：`AgentKey` 为所有接口必填项，跨空间的 `Id` 不可混用。
- **权限粒度粗**：六个接口均只支持「全部资源」级授权，无法按单条素材做 RAM 细粒度控制，需在应用层自行实现访问控制。
- **URL 约束**：`DocumentExtraction` 的单条 URL ≤ 2048 字符；文档未给出 `Urls` 数组的最大长度、抓取超时与失败重试语义，批量调用建议自行分批并做幂等/去重（可用返回的 `DocUuid`）。
- **时间字段类型**：`CreateTime` / `UpdateTime` 在自定义文本接口中声明为 `string` 且示例值即为「创建时间」占位符，未给出真实格式；解析前请以实际返回为准，不要硬编码格式。
- **可选字段的空值语义**：`SaveCustomText` 的 `Title` / `Content` 均为可选，`UpdateCustomText` 亦然。文档未说明未传字段是「保持原值」还是「置空」，更新前建议先 Get 再合并提交。
- **删除不可逆**：文档未提供回收站或软删除说明，删除前应确认业务侧不再引用该素材。

## 来源文档

- [GetCustomText - 获取自定义文本](../../raw/_short/api-aimiaobi-2023-08-01-getcustomtext-8157bfb9335a59f8.md) · [官网](https://help.aliyun.com/zh/model-studio/api-aimiaobi-2023-08-01-getcustomtext)
- [妙笔-素材库-自定义文本](../../raw/_short/api-aimiaobi-2023-08-01-dir-wonderful-pen-materi-e051ab36110d3617.md) · [官网](https://help.aliyun.com/zh/model-studio/api-aimiaobi-2023-08-01-dir-wonderful-pen-material-library-custom-text)
- [UpdateCustomText - 更新自定义文本](../../raw/_short/api-aimiaobi-2023-08-01-updatecustomtext-8c266521c9515813.md) · [官网](https://help.aliyun.com/zh/model-studio/api-aimiaobi-2023-08-01-updatecustomtext)
- [ListCustomText - 获取自定义文本列表](../../raw/_short/api-aimiaobi-2023-08-01-listcustomtext-b5954f5a136d9fb9.md) · [官网](https://help.aliyun.com/zh/model-studio/api-aimiaobi-2023-08-01-listcustomtext)
- [DocumentExtraction - 文档提取](../../raw/_short/api-aimiaobi-2023-08-01-documentextraction-aa864d298372391a.md) · [官网](https://help.aliyun.com/zh/model-studio/api-aimiaobi-2023-08-01-documentextraction)
- [SaveCustomText - 保存自定义文本](../../raw/_short/api-aimiaobi-2023-08-01-savecustomtext-3e5e75cf554b196d.md) · [官网](https://help.aliyun.com/zh/model-studio/api-aimiaobi-2023-08-01-savecustomtext)
- [DeleteCustomText - 删除自定义文本](../../raw/_short/api-aimiaobi-2023-08-01-deletecustomtext-49ecdbe276c7d043.md) · [官网](https://help.aliyun.com/zh/model-studio/api-aimiaobi-2023-08-01-deletecustomtext)


