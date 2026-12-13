# agent development api quanmiaolightapp 2024 08 01 dir e commerc 493c01aab60130eb

本页汇总百炼「全妙轻应用」系列中 **电商零售推广文案写作** 目录下的 API（产品代码 `QuanMiaoLightApp`，版本 `2024-08-01`），包含文案生成接口 `RunMarketingInformationWriting` 与内容实体抽取接口 `RunMarketingInformationExtract`。两个接口均为 `POST` 调用、以业务空间 ID 作为路径参数，返回结构统一为 `header` + `payload`（含 `output.text` 与 `usage` token 统计）。目录定义见 [电商零售推广文案写作](../../raw/_short/api-quanmiaolightapp-2024-08-01-dir-e-commerce-r-d7fa2404ff095f2b.md)。

## 接口一览

| 接口 | 用途 | 请求路径 |
| --- | --- | --- |
| RunMarketingInformationWriting | 电商零售推广文案写作 | `POST /{workspaceId}/quanmiao/lightapp/runMarketingInformationWriting` |
| RunMarketingInformationExtract | 电商零售内容实体抽取 | `POST /{workspaceId}/quanmiao/lightapp/runMarketingInformationExtract` |

RAM 授权动作分别为 `quanmiaolightapp:RunMarketingInformationWriting`、`quanmiaolightapp:RunMarketingInformationExtract`，资源类型为「全部资源」（`*`），不支持资源级授权，无条件关键字与关联操作。

## 支持的模型与能力类型

### 模型

两个接口的 `modelId` 均为可选字符串，文档给出的示例值为 `qwen-max`、`qwen-plus`。文案写作接口另有 `prompt` 参数用于「可控式生成模型」，仅对 `generateProductTitle`、`generateProductSummary`、`productTitleTranslation` 三种写作类型生效。

### 写作类型（writingType）

| 取值 | 含义 |
| --- | --- |
| `generateProductTitle` | 生成商品标题 |
| `productTitleTranslation` | 商品标题翻译 |
| `generateProductSummary` | 生成商品摘要 |
| `productRedBook` | 生成小红书笔记 |
| `productEvaluating` | 商品使用测评文案 |
| `circleOfFriends` | 朋友圈推广营销文案 |
| `marketingActivities` | 营销活动宣传文案 |
| `productAdvertisement` | 公司/产品广告词 |
| `travel` | 旅游类营销推广文章 |
| `other` | 其他类型营销文案 |

### 抽取类型（extractType）

| 取值 | 含义 |
| --- | --- |
| `point` | 商品卖点 |
| `introduce` | 商品介绍中的要素 |
| `article` | 营销文案中的要素 |
| `comment` | 对商品看法中的要素 |
| `feature` | feature |

## 关键参数

### RunMarketingInformationWriting

参数明细见 [RunMarketingInformationWriting](../../raw/_short/api-quanmiaolightapp-2024-08-01-runmarketinginfo-17f7971950722076.md)。全部参数在文档中标记为「非必填」。

**通用参数**

| 参数 | 类型 | 说明 |
| --- | --- | --- |
| `workspaceId` | string | 路径参数，业务空间 ID，如 `w-26ca1703f6d71e6e` |
| `modelId` | string | 大模型 ID |
| `writingType` | string | 写作类型，见上表 |
| `sourceMaterial` | string | 写作参考内容（单条字符串） |
| `customPrompt` | string | 自定义写作要求，如「语言要精美。」 |
| `customLimitation` | string | 自定义写作限制，如「不要有错别字」 |
| `inputExample` | string | 输入素材样例，如「产品名字：xxx 产品特点：xxx」 |
| `outputExample` | string | 输出格式样例 |
| `apiKey` | string | 集成接入的 API 密钥（`sk-...`） |

**按写作类型生效的参数**

| 参数 | 适用类型 | 说明 |
| --- | --- | --- |
| `keywords` | 商品标题、商品摘要 | 关键词，如「运动鞋 透气 减震 跑步」 |
| `generateCount` | 商品标题、商品摘要 | 生成数量，取值 1–15（string 类型） |
| `language` | 商品标题翻译 | 目标语言，如 `en` |
| `wordCountRange` | 商品标题翻译 | 字数范围，格式 `最小字数-最大字数`，如 `10-20` |
| `otherRequirements` | generateProductTitle / generateProductSummary / productTitleTranslation | 其他要求 |
| `prompt` | 同上三种（可控式生成模型） | 自定义提示词 |

**extParameters（object，Map<string, string>）**

所有值均为 String 类型，文档列出的键：

- `enableThinking`：是否启用思考模式，`"true"` / `"false"`
- `thinkingBudget`：思考预算，整数的字符串形式，如 `"2000"`
- `resultFormat`：结果输出格式
- `incrementalOutput`：是否启用增量输出，`"true"` / `"false"`

> **注意**：`extParameters` 的示例值中出现了 `minWordLength`、`maxWordLength`（`{"minWordLength":"10","maxWordLength":"50",...}`），但这两个键未在参数说明列表中定义；同时 `wordCountRange` 已用于表达字数范围。二者关系与优先级文档未说明，建议以实际接口返回为准，不要同时依赖两套字数控制方式。

### RunMarketingInformationExtract

参数明细见 [RunMarketingInformationExtract - 电商零售内容实体抽取](../../raw/_short/api-quanmiaolightapp-2024-08-01-runmarketinginfo-d0ea0eb5861ece0d.md)。

| 参数 | 类型 | 说明 |
| --- | --- | --- |
| `workspaceId` | string | 路径参数，业务空间 ID，如 `w-08a4a3ba7104917c` |
| `modelId` | string | 大模型 ID |
| `extractType` | string | 抽取类型，见上表 |
| `customPrompt` | string | 抽取指令，如「你是一位商品广告设计师，根据下面的产品介绍，生成一句话来描述该产品的卖点。」 |
| `sourceMaterials` | array&lt;string&gt; | 待抽取的文章内容列表，可传多条 |

> **注意**：写作接口的素材字段为 `sourceMaterial`（string，单条），抽取接口为 `sourceMaterials`（array&lt;string&gt;，多条），名称与类型均不同，跨接口复用代码时需区分。此外抽取接口未提供 `apiKey`、`extParameters` 参数，思考模式与增量输出等扩展能力仅在写作接口文档中声明。

## 使用方式

### 调用与调试

- 请求语法：`POST /{workspaceId}/quanmiao/lightapp/runMarketingInformationWriting HTTP/1.1`（抽取接口替换末段为 `runMarketingInformationExtract`）。
- 可在 OpenAPI Explorer 中直接调试，免去签名计算，并自动生成 SDK 代码示例；抽取接口调试入口：`https://api.aliyun.com/api/QuanMiaoLightApp/2024-08-01/RunMarketingInformationExtract`。
- `workspaceId` 需从百炼业务空间获取；写作接口支持通过 `apiKey` 传入百炼 API-KEY 做集成接入。

### 返回结构

两个接口返回体结构一致：

```json
{
  "end": true,
  "header": {
    "event": "result-generated",
    "eventInfo": "可空",
    "requestId": "436BC5AE-0573-59D8-9803-6B5FDCD3BBA1",
    "sessionId": "uqubxgqzlnf4exfektij...",
    "taskId": "13312125943232",
    "traceId": "213e20e517049392478441155e8b2a",
    "errorMessage": "错误消息"
  },
  "payload": {
    "output": {
      "text": "playstation5新时代的...",
      "reasonContent": "推理内容"
    },
    "usage": {
      "inputTokens": 100,
      "outputTokens": 100,
      "totalTokens": 200
    }
  }
}
```

字段要点：

- `end`（boolean）：本次任务是否结束，可用于流式/增量场景的终止判断。
- `header.event`：事件名，示例为 `result-generated`；`payload` 结构随 `event` 不同而变化，解析时应先判断 `event`。
- `header.sessionId`：会话标识，可用于标记同一对话；`taskId`、`traceId` 用于问题排查。
- `payload.output.text`：写作/抽取结果文本。
- `payload.output.reasonContent`：模型推理内容，**仅写作接口**返回，配合 `enableThinking` 使用。
- `payload.usage`：`inputTokens` / `outputTokens` / `totalTokens`。

> **注意**：文档中 `end` 字段的「示例值」被写成了时间戳（写作接口为 `2024-06-21T10:29:52+08:00`，抽取接口为 `{'TimeZone': 'Asia/Shanghai', 'DateTime': ...}`），与其 boolean 类型及 JSON 示例中的 `true` 矛盾，属文档错误，请按 boolean 处理。另 `taskId` 声明为 string，但抽取接口的 JSON 示例中为数字 `12826092918145`；`usage` 各字段在写作接口标为 integer、抽取接口标为 long。建议客户端对 `taskId` 做兼容解析（按字符串读取），token 计数使用 64 位整型。

### 错误处理

- 写作接口已列出错误码：HTTP `403` / `NoPermission` — `You are not authorized to perform this action , Please check the assignment of the workspaceId.`，即 `workspaceId` 赋值或授权有误。
- 抽取接口文档未列出具体错误码表，仅指向错误中心。
- 完整错误码参见 `https://api.aliyun.com/document/QuanMiaoLightApp/2024-08-01/errorCode`；接口变更历史参见 `https://api.aliyun.com/document/QuanMiaoLightApp/2024-08-01/RunMarketingInformationWriting#workbench-doc-change-demo`。

## 限制与注意事项

1. **参数必填性**：两接口所有参数（含路径参数 `workspaceId`）在文档中均标注为「否」。但 `workspaceId` 是 URL 路径组成部分，缺失将导致路由失败；`writingType` / `extractType` 决定业务分支，实践中应显式传入。
2. **生成数量上限**：`generateCount` 仅适用于商品标题与商品摘要，取值范围 1–15，且类型为 string。
3. **参数适用范围**：`language`、`wordCountRange` 只对 `productTitleTranslation` 生效；`keywords`、`generateCount` 只对标题/摘要生效；`otherRequirements`、`prompt` 只对 `generateProductTitle`、`generateProductSummary`、`productTitleTranslation` 生效。对其他写作类型传入这些参数，文档未定义行为。
4. **思考模式**：`enableThinking`、`thinkingBudget` 需以字符串形式放入 `extParameters`；开启后推理文本通过 `payload.output.reasonContent` 返回，不要与最终文案 `text` 混用。
5. **增量输出**：`incrementalOutput` 为 `"true"` 时按增量语义解析 `text`，并以 `end` 判断结束；`payload` 结构随 `event` 变化，需做健壮解析。
6. **权限与资源级授权**：两个动作均为「全部资源」授权，无法按业务空间做资源级隔离，权限控制需结合 `workspaceId` 校验与 RAM 策略自行约束。
7. **文档一致性**：字数控制键、`end` 示例值、`taskId` 类型、`usage` 整型宽度等存在文档内/文档间不一致（见上文各处「注意」），联调时以 OpenAPI Explorer 的实际返回为准。

## 来源文档

- [电商零售推广文案写作](../../raw/_short/api-quanmiaolightapp-2024-08-01-dir-e-commerce-r-d7fa2404ff095f2b.md) · [官网](https://help.aliyun.com/zh/model-studio/api-quanmiaolightapp-2024-08-01-dir-e-commerce-retail-promotion-copy-writing)
- [RunMarketingInformationWriting](../../raw/_short/api-quanmiaolightapp-2024-08-01-runmarketinginfo-17f7971950722076.md) · [官网](https://help.aliyun.com/zh/model-studio/api-quanmiaolightapp-2024-08-01-runmarketinginformationwriting)
- [RunMarketingInformationExtract - 电商零售内容实体抽取](../../raw/_short/api-quanmiaolightapp-2024-08-01-runmarketinginfo-d0ea0eb5861ece0d.md) · [官网](https://help.aliyun.com/zh/model-studio/api-quanmiaolightapp-2024-08-01-runmarketinginformationextract)


