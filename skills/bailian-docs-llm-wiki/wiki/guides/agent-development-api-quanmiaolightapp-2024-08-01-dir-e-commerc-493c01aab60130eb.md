# agent development api quanmiaolightapp 2024 08 01 dir e commerc 493c01aab60130eb

本页汇总百炼「全妙轻应用」系列中 **电商零售推广文案写作** 目录下的 API（产品代号 `QuanMiaoLightApp`，版本 `2024-08-01`），包含文案生成接口 `RunMarketingInformationWriting` 与内容实体抽取接口 `RunMarketingInformationExtract`。两个接口均为 `POST` 调用、路径中携带业务空间 ID，返回统一的 `header` + `payload` 事件结构，适用于商品标题/摘要生成、营销文案创作、商品卖点与要素抽取等场景。目录索引见 [电商零售推广文案写作](../../raw/_short/api-quanmiaolightapp-2024-08-01-dir-e-commerce-r-d7fa2404ff095f2b.md)。

## 接口一览

| 接口 | 用途 | 请求路径 |
| --- | --- | --- |
| RunMarketingInformationWriting | 电商零售推广文案写作 | `POST /{workspaceId}/quanmiao/lightapp/runMarketingInformationWriting` |
| RunMarketingInformationExtract | 电商零售内容实体抽取 | `POST /{workspaceId}/quanmiao/lightapp/runMarketingInformationExtract` |

两者均支持在 OpenAPI Explorer 中在线调试并自动生成 SDK 示例代码，免去手工签名。

## 支持的模型

- `modelId`：指定底层大模型，文档给出的示例值为 `qwen-max`、`qwen-plus`。
- 写作接口支持通过 `extParameters.enableThinking` 开启思考模式，并用 `thinkingBudget` 控制思考预算；开启后推理过程通过 `payload.output.reasonContent` 返回。

## RunMarketingInformationWriting：文案写作

### 写作类型（writingType）

| 取值 | 含义 |
| --- | --- |
| generateProductTitle | 生成商品标题 |
| generateProductSummary | 生成商品摘要 |
| productTitleTranslation | 商品标题翻译 |
| productRedBook | 小红书笔记 |
| productEvaluating | 商品使用测评文案 |
| circleOfFriends | 朋友圈推广营销文案 |
| marketingActivities | 营销活动宣传文案 |
| productAdvertisement | 公司/产品广告词 |
| travel | 旅游类营销推广文章 |
| other | 其他类型营销文案 |

### 关键参数

| 参数 | 类型 | 说明 |
| --- | --- | --- |
| workspaceId | string | 路径参数，业务空间 ID，如 `w-26ca1703f6d71e6e` |
| modelId | string | 大模型 ID |
| writingType | string | 写作类型，见上表 |
| sourceMaterial | string | 写作参考素材（单条字符串） |
| customPrompt | string | 自定义写作要求，如「语言要精美」 |
| customLimitation | string | 自定义写作限制，如「不要有错别字」 |
| inputExample / outputExample | string | 输入素材样例 / 输出格式样例，用于 few-shot 控制 |
| language | string | 目标语言，仅用于 `productTitleTranslation`，如 `en` |
| keywords | string | 关键词，用于标题与摘要生成，如「运动鞋 透气 减震 跑步」 |
| generateCount | string | 生成数量，用于标题/摘要，取值 1–15 |
| wordCountRange | string | 字数范围，用于标题翻译，格式 `最小-最大`，如 `10-20` |
| otherRequirements | string | 其他要求，适用于 generateProductTitle / generateProductSummary / productTitleTranslation |
| prompt | string | 自定义提示词（可控式生成模型），适用同上三种类型 |
| extParameters | object(Map<string,string>) | 扩展参数：`enableThinking`、`thinkingBudget`、`resultFormat`、`incrementalOutput`，值均为字符串 |
| apiKey | string | 集成接入的 API Key（`sk-...`） |

参数与类型的完整定义见 [RunMarketingInformationWriting](../../raw/_short/api-quanmiaolightapp-2024-08-01-runmarketinginfo-17f7971950722076.md)。

> **注意**：`extParameters` 的说明列表只列出 `enableThinking`、`thinkingBudget`、`resultFormat`、`incrementalOutput`，但示例值中出现了未列入说明的 `minWordLength`、`maxWordLength`。字数控制建议优先使用有明确文档的 `wordCountRange`，使用示例中的未文档化键前需自行验证。

## RunMarketingInformationExtract：实体抽取

### 关键参数

| 参数 | 类型 | 说明 |
| --- | --- | --- |
| workspaceId | string | 路径参数，业务空间 ID，如 `w-08a4a3ba7104917c` |
| modelId | string | 大模型 ID（`qwen-max`、`qwen-plus`） |
| extractType | string | 抽取类型：`point` 商品卖点、`introduce` 商品介绍要素、`article` 营销文案要素、`comment` 商品看法要素、`feature` |
| customPrompt | string | 抽取指令，可自定义角色与输出要求 |
| sourceMaterials | array&lt;string&gt; | 待抽取的内容列表，可传多段文本 |

> **注意**：原文 `extractType` 示例中出现 `feature-feature` 这一重复写法，疑为文档笔误，实际取值应为 `feature`；接入前建议以 OpenAPI Explorer 调试结果为准。另外抽取接口的素材字段是数组 `sourceMaterials`，而写作接口是单字符串 `sourceMaterial`，两者不可混用。

详细字段见 [RunMarketingInformationExtract - 电商零售内容实体抽取](../../raw/_short/api-quanmiaolightapp-2024-08-01-runmarketinginfo-d0ea0eb5861ece0d.md)。

## 返回结构

两个接口返回结构一致：

```json
{
  "end": true,
  "header": {
    "event": "result-generated",
    "eventInfo": "可空",
    "requestId": "436BC5AE-0573-59D8-9803-6B5FDCD3BBA1",
    "sessionId": "uqubxgqzlnf4...",
    "taskId": "13312125943232",
    "traceId": "213e20e517049392478441155e8b2a",
    "errorMessage": "错误消息"
  },
  "payload": {
    "output": {
      "text": "playstation5新时代的...",
      "reasonContent": "推理内容"
    },
    "usage": { "inputTokens": 100, "outputTokens": 100, "totalTokens": 200 }
  }
}
```

- `end`：本次任务是否结束，用于流式/增量场景判断终止。
- `header.event`：事件名，正常结果为 `result-generated`；`payload` 结构随 `event` 变化。
- `header.sessionId`：会话标识，可用于标记同一轮对话；`taskId`、`traceId` 用于问题排查。
- `payload.output.text`：生成或抽取的正文；`reasonContent` 仅写作接口在思考模式下返回。
- `payload.usage`：token 计量，用于成本核算。

> **注意**：文档中若干示例值与字段类型不一致——`end`（boolean）的示例值被写成时间戳字符串；抽取接口 `taskId` 声明为 string 但示例中为数字；`usage` 的 token 字段在抽取接口标为 `long`、写作接口标为 `integer`。解析时建议对 `taskId` 做兼容处理（数字/字符串均可），并以字段声明类型而非示例值为准。此外写作接口把 `header` 描述为「HTTP 请求头」，实际是业务事件头，与 HTTP Header 无关。

## 使用方式

1. 获取业务空间 ID（`workspaceId`）与 API Key，确认调用账号已开通对应轻应用。
2. 在 RAM 权限策略中授予对应 Action：
   - `quanmiaolightapp:RunMarketingInformationWriting`
   - `quanmiaolightapp:RunMarketingInformationExtract`
   两者资源类型均为「全部资源」（`*`），无条件关键字与关联操作。
3. 先在 OpenAPI Explorer 调试确认参数组合，再生成 SDK 代码集成。
4. 典型组合：先用 `RunMarketingInformationExtract`（`extractType=point`）从商品详情中抽取卖点，再把结果作为 `sourceMaterial` 传入 `RunMarketingInformationWriting`（如 `writingType=productRedBook`）生成推广文案。
5. 需要控制风格与格式时，使用 `customPrompt` + `customLimitation` + `inputExample`/`outputExample`；标题/摘要类批量生成用 `keywords` + `generateCount`。

## 限制与注意事项

- `generateCount` 取值范围为 1–15，且为字符串类型；超出范围可能报错。
- `language`、`wordCountRange`、`keywords`、`generateCount`、`otherRequirements`、`prompt` 均有适用写作类型限制，传给不匹配的 `writingType` 时可能不生效。
- `extParameters` 为 Map 结构，**所有值必须是字符串**（如 `"true"`、`"2000"`），不要传布尔或数字字面量。
- 开启思考模式会增加输出 token 与延迟，`thinkingBudget` 需按预算设置。
- 文档中所有请求参数的「必填」列均标为「否」，但 `workspaceId` 是路径占位符，实际调用必须提供；`writingType`/`extractType`、素材内容在业务上也应视为必需，否则无法得到有意义结果。
- 常见错误码：HTTP 403 `NoPermission` — `You are not authorized to perform this action, Please check the assignment of the workspaceId.`，优先检查 `workspaceId` 是否正确以及 RAM 授权。其余错误码见错误中心 `QuanMiaoLightApp/2024-08-01/errorCode`。
- 接口存在版本迭代，集成前建议核对官方变更历史（RunMarketingInformationWriting 的「变更历史」章节）。

## 来源文档

- [电商零售推广文案写作](../../raw/_short/api-quanmiaolightapp-2024-08-01-dir-e-commerce-r-d7fa2404ff095f2b.md) · [官网](https://help.aliyun.com/zh/model-studio/api-quanmiaolightapp-2024-08-01-dir-e-commerce-retail-promotion-copy-writing)
- [RunMarketingInformationExtract - 电商零售内容实体抽取](../../raw/_short/api-quanmiaolightapp-2024-08-01-runmarketinginfo-d0ea0eb5861ece0d.md) · [官网](https://help.aliyun.com/zh/model-studio/api-quanmiaolightapp-2024-08-01-runmarketinginformationextract)
- [RunMarketingInformationWriting](../../raw/_short/api-quanmiaolightapp-2024-08-01-runmarketinginfo-17f7971950722076.md) · [官网](https://help.aliyun.com/zh/model-studio/api-quanmiaolightapp-2024-08-01-runmarketinginformationwriting)


