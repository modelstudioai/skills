# agent development api quanmiaolightapp 2024 08 01 dir e commerc 493c01aab60130eb

本页汇总百炼「全妙轻应用」系列中 **电商零售推广文案写作** 目录下的 API（产品代号 `QuanMiaoLightApp`，版本 `2024-08-01`），包含文案生成接口 `RunMarketingInformationWriting` 与实体抽取接口 `RunMarketingInformationExtract`。两个接口均为 HTTP POST 调用、以 `workspaceId` 作为路径参数，返回统一的 `header` + `payload` 事件结构，适用于商品标题/摘要生成、营销文案创作与商品要素抽取等电商场景。

## 接口概览

根据目录页 [电商零售推广文案写作](../../raw/_short/api-quanmiaolightapp-2024-08-01-dir-e-commerce-r-d7fa2404ff095f2b.md)，该目录当前包含两个接口：

| 接口 | 用途 | 请求路径 |
| --- | --- | --- |
| RunMarketingInformationWriting | 电商零售推广文案写作 | `POST /{workspaceId}/quanmiao/lightapp/runMarketingInformationWriting` |
| RunMarketingInformationExtract | 电商零售内容实体抽取 | `POST /{workspaceId}/quanmiao/lightapp/runMarketingInformationExtract` |

两者均可在 OpenAPI Explorer 中直接调试并自动生成 SDK 代码示例，无需手工计算签名。

## 支持的模型与功能

### 模型

两个接口的 `modelId` 均为可选参数，文档给出的示例值为 `qwen-max`、`qwen-plus`。

### 写作类型（writingType）

[RunMarketingInformationWriting](../../raw/_short/api-quanmiaolightapp-2024-08-01-runmarketinginfo-17f7971950722076.md) 支持以下取值：

| 取值 | 说明 |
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

其中 `generateProductTitle`、`generateProductSummary`、`productTitleTranslation` 为「可控式生成」类型，额外支持 `keywords`、`generateCount`、`otherRequirements`、`prompt` 等参数。

### 抽取类型（extractType）

[RunMarketingInformationExtract - 电商零售内容实体抽取](../../raw/_short/api-quanmiaolightapp-2024-08-01-runmarketinginfo-d0ea0eb5861ece0d.md) 的 `extractType` 取值：

- `point`：商品卖点
- `introduce`：商品介绍中的要素
- `article`：营销文案中的要素
- `comment`：对商品看法中的要素
- `feature`：商品特征

> **注意**：原文抽取类型列表中 `feature-feature` 为重复书写，实际取值应为 `feature`。

## 关键参数

### RunMarketingInformationWriting

| 参数 | 类型 | 说明 |
| --- | --- | --- |
| `workspaceId` | string | 路径参数，业务空间 ID，如 `w-26ca1703f6d71e6e` |
| `modelId` | string | 大模型 ID |
| `writingType` | string | 写作类型，见上表 |
| `sourceMaterial` | string | 写作参考内容（单条字符串） |
| `customPrompt` | string | 自定义写作要求 |
| `customLimitation` | string | 自定义写作限制，如「不要有错别字」 |
| `inputExample` / `outputExample` | string | 输入素材样例 / 输出格式样例，用于少样本约束 |
| `language` | string | 目标语言，用于 `productTitleTranslation`，如 `en` |
| `keywords` | string | 关键词，用于标题与摘要生成，如「运动鞋 透气 减震 跑步」 |
| `generateCount` | string | 生成数量，取值 1–15，用于标题与摘要生成 |
| `wordCountRange` | string | 字数范围，格式 `最小字数-最大字数`，如 `10-20` |
| `otherRequirements` | string | 其他要求，仅用于三种可控式生成类型 |
| `prompt` | string | 自定义提示词，仅用于三种可控式生成类型 |
| `extParameters` | object | 扩展参数，Map 结构，**所有 value 必须为 String** |
| `apiKey` | string | 集成接入的 API Key（`sk-...`） |

`extParameters` 中已文档化的键：

- `enableThinking`：`"true"` / `"false"`，是否启用思考模式
- `thinkingBudget`：思考预算，整数的字符串形式，如 `"2000"`
- `resultFormat`：输出结果格式
- `incrementalOutput`：`"true"` / `"false"`，是否增量输出

> **注意**：`extParameters` 的示例值中出现了 `minWordLength`、`maxWordLength`，但键说明列表中未定义；同时 `wordCountRange` 的描述标注为「用于商品标题翻译」，与字数控制通常作用于标题/摘要生成的直觉不一致。这两处建议以实际接口返回和最新变更历史为准。

### RunMarketingInformationExtract

| 参数 | 类型 | 说明 |
| --- | --- | --- |
| `workspaceId` | string | 路径参数，业务空间 ID，如 `w-08a4a3ba7104917c` |
| `modelId` | string | 大模型 ID |
| `extractType` | string | 抽取类型 |
| `customPrompt` | string | 抽取指令，可自定义角色与输出要求 |
| `sourceMaterials` | array of string | 待抽取的文章内容列表 |

> **注意**：写作接口使用单数字符串字段 `sourceMaterial`，抽取接口使用数组字段 `sourceMaterials`，两者不可混用。

## 使用方式

### 权限配置

在 RAM 权限策略的 `Action` 元素中授予对应权限点，资源类型为「全部资源」（`*`），不支持资源级授权：

- `quanmiaolightapp:RunMarketingInformationWriting`
- `quanmiaolightapp:RunMarketingInformationExtract`

### 请求示例

文案写作（生成小红书笔记）：

```http
POST /w-26ca1703f6d71e6e/quanmiao/lightapp/runMarketingInformationWriting HTTP/1.1
```

```json
{
  "modelId": "qwen-plus",
  "writingType": "productRedBook",
  "sourceMaterial": "ps5是sony新一代的游戏机，他创新性的...",
  "customPrompt": "语言要精美。",
  "customLimitation": "不要有错别字",
  "extParameters": {
    "enableThinking": "true",
    "thinkingBudget": "2000"
  }
}
```

商品标题生成（可控式）：

```json
{
  "writingType": "generateProductTitle",
  "keywords": "运动鞋 透气 减震 跑步",
  "generateCount": "5",
  "wordCountRange": "10-20",
  "otherRequirements": "要求标题简洁有力，突出产品特点"
}
```

实体抽取：

```http
POST /w-08a4a3ba7104917c/quanmiao/lightapp/runMarketingInformationExtract HTTP/1.1
```

```json
{
  "modelId": "qwen-plus",
  "extractType": "point",
  "customPrompt": "你是一位商品广告设计师，根据下面的产品介绍，生成一句话来描述该产品的卖点。",
  "sourceMaterials": ["ps5是sony新一代的游戏机，他创新性的..."]
}
```

### 返回结构

两个接口返回结构一致：顶层为 `end`（是否结束）与 `header`、`payload`。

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

- `header.event`：事件名，正常生成事件为 `result-generated`；`payload` 结构随 `event` 变化，解析时应先判断 `event`。
- `header.sessionId`：会话标识，可用于标记/串联对话；`taskId`、`traceId` 用于问题排查。
- `payload.output.text`：写作或抽取的正文结果。
- `payload.output.reasonContent`：模型推理内容，仅写作接口提供（配合 `enableThinking` 使用）。
- `payload.usage`：`inputTokens` / `outputTokens` / `totalTokens`，用于计费与用量统计。
- `end`：流式场景下判断本次响应是否为最后一帧。

> **注意**：文档中 `end` 声明为 `boolean`，但示例值分别写成 `2024-06-21T10:29:52+08:00` 与 `{'TimeZone': 'Asia/Shanghai', 'DateTime': ...}`，属文档示例错误；实际返回请以 `true`/`false` 布尔值处理。此外抽取接口示例中 `taskId` 为数字（`12826092918145`），而字段定义为 `string`，建议按字符串兼容解析；`usage` 各字段在写作接口标注为 `integer`、抽取接口标注为 `long`，语义相同。

## 限制和注意事项

1. **参数必填标记**：两篇文档中所有请求参数（含 `workspaceId`、`modelId`、`writingType`）均标为「否」。实际调用时 `workspaceId` 是路径组成部分，缺失将无法路由；`writingType` / `extractType` 决定业务分支，建议显式传入。
2. **生成数量上限**：`generateCount` 取值范围为 1–15，且类型为字符串。
3. **扩展参数类型**：`extParameters` 为 Map<String, String>，布尔与整数均需转成字符串（`"true"`、`"2000"`），否则可能触发参数校验失败。
4. **参数适用范围**：`keywords`、`generateCount` 仅对标题/摘要生成生效；`language`、`wordCountRange` 与翻译类型相关；`otherRequirements`、`prompt` 仅对 `generateProductTitle`、`generateProductSummary`、`productTitleTranslation` 生效。对不适用的 `writingType` 传入这些参数不会报错但可能被忽略。
5. **错误码**：写作接口明确列出 `403 / NoPermission`（`You are not authorized to perform this action, Please check the assignment of the workspaceId.`），排查方向为 `workspaceId` 是否正确、RAM 是否授权。抽取接口未在文档中单列错误码，需查阅 QuanMiaoLightApp 2024-08-01 错误中心。
6. **鉴权方式**：写作接口提供可选 `apiKey` 字段用于集成接入；抽取接口文档未列出该字段，跨接口复用请求体时需注意。
7. **版本演进**：`extParameters`、`prompt`、`otherRequirements` 等为后续新增能力，接口行为可能随版本调整，集成前建议核对官方变更历史。

## 来源文档

- [电商零售推广文案写作](../../raw/_short/api-quanmiaolightapp-2024-08-01-dir-e-commerce-r-d7fa2404ff095f2b.md) · [官网](https://help.aliyun.com/zh/model-studio/api-quanmiaolightapp-2024-08-01-dir-e-commerce-retail-promotion-copy-writing)
- [RunMarketingInformationWriting](../../raw/_short/api-quanmiaolightapp-2024-08-01-runmarketinginfo-17f7971950722076.md) · [官网](https://help.aliyun.com/zh/model-studio/api-quanmiaolightapp-2024-08-01-runmarketinginformationwriting)
- [RunMarketingInformationExtract - 电商零售内容实体抽取](../../raw/_short/api-quanmiaolightapp-2024-08-01-runmarketinginfo-d0ea0eb5861ece0d.md) · [官网](https://help.aliyun.com/zh/model-studio/api-quanmiaolightapp-2024-08-01-runmarketinginformationextract)


