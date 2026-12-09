# agent development api quanmiaolightapp 2024 08 01 dir e commerc 493c01aab60130eb

本页面汇总百炼平台全妙轻应用系列（QuanMiaoLightApp，API 版本 `2024-08-01`）中**电商零售推广文案写作**方向的 API。该目录包含两个接口：`RunMarketingInformationWriting`（营销文案生成）和 `RunMarketingInformationExtract`（电商内容实体抽取），均基于通义千问大模型，通过 RESTful POST 请求调用。

## 支持的模型与功能

根据 [电商零售推广文案写作](../../raw/_short/api-quanmiaolightapp-2024-08-01-dir-e-commerce-r-d7fa2404ff095f2b.md) 目录文档，当前提供以下两个接口：

| 接口 | 用途 |
| --- | --- |
| `RunMarketingInformationWriting` | 生成商品标题、摘要、小红书笔记、朋友圈文案、广告词等多种营销文案 |
| `RunMarketingInformationExtract` | 从商品介绍、营销文案、用户评论等内容中抽取卖点、要素等结构化信息 |

两个接口均支持通过 `modelId` 指定底层大模型，可选值包括 `qwen-max`、`qwen-plus`。

### RunMarketingInformationWriting 支持的写作类型

`writingType` 参数决定生成的文案风格，完整取值如下：

| writingType 值 | 说明 |
| --- | --- |
| `generateProductTitle` | 生成商品标题 |
| `productTitleTranslation` | 商品标题翻译 |
| `generateProductSummary` | 生成商品摘要 |
| `productRedBook` | 小红书种草笔记 |
| `productEvaluating` | 商品使用测评文案 |
| `circleOfFriends` | 朋友圈推广营销文案 |
| `marketingActivities` | 营销活动宣传文案 |
| `productAdvertisement` | 公司/产品广告词 |
| `travel` | 旅游类营销推广文章 |
| `other` | 其他类型营销文案 |

### RunMarketingInformationExtract 支持的抽取类型

`extractType` 参数控制抽取目标：

| extractType 值 | 说明 |
| --- | --- |
| `point` | 商品卖点 |
| `introduce` | 商品介绍中的要素 |
| `article` | 营销文案中的要素 |
| `comment` | 对商品看法中的要素 |
| `feature` | feature（原文未给出中文释义） |

## 关键参数

### RunMarketingInformationWriting

详细参数定义见 [RunMarketingInformationWriting](../../raw/_short/api-quanmiaolightapp-2024-08-01-runmarketinginfo-17f7971950722076.md)。核心参数：

| 参数 | 类型 | 说明 |
| --- | --- | --- |
| `workspaceId` | string（路径） | 业务空间 ID |
| `modelId` | string | 大模型 ID，如 `qwen-max`、`qwen-plus` |
| `writingType` | string | 写作类型（见上表） |
| `sourceMaterial` | string | 写作参考素材 |
| `customPrompt` | string | 自定义写作要求 |
| `customLimitation` | string | 自定义写作限制 |
| `keywords` | string | 关键词，用于商品标题和摘要生成 |
| `generateCount` | string | 生成数量，取值 1–15，用于标题和摘要 |
| `language` | string | 目标语言，用于标题翻译（如 `en`） |
| `wordCountRange` | string | 字数范围，格式 `最小-最大`，用于标题翻译 |
| `inputExample` / `outputExample` | string | 输入/输出样例，引导模型格式 |
| `prompt` | string | 可控式生成的自定义提示词，适用于 `generateProductTitle`、`generateProductSummary`、`productTitleTranslation` |
| `otherRequirements` | string | 其他要求，同样适用于上述三种写作类型 |
| `extParameters` | object | 扩展参数 Map，支持 `enableThinking`、`thinkingBudget`、`resultFormat`、`incrementalOutput` 等 |
| `apiKey` | string | 百炼 API Key |

> **注意**：`extParameters` 的示例值中出现了 `minWordLength` 和 `maxWordLength`，但参数描述中仅列出 `enableThinking`、`thinkingBudget`、`resultFormat`、`incrementalOutput` 四个 key。实际使用时请以最新 API 文档为准，示例可能包含未正式说明的扩展字段。

### RunMarketingInformationExtract

详细参数定义见 [RunMarketingInformationExtract - 电商零售内容实体抽取](../../raw/_short/api-quanmiaolightapp-2024-08-01-runmarketinginfo-d0ea0eb5861ece0d.md)。核心参数：

| 参数 | 类型 | 说明 |
| --- | --- | --- |
| `workspaceId` | string（路径） | 业务空间 ID |
| `modelId` | string | 大模型 ID |
| `extractType` | string | 抽取类型（见上表） |
| `customPrompt` | string | 自定义抽取指令 |
| `sourceMaterials` | array\<string\> | 待抽取的内容列表（注意是数组，可传入多段文本） |

> **注意**：Writing 接口的素材参数名为 `sourceMaterial`（单数，string），而 Extract 接口为 `sourceMaterials`（复数，array）。两者命名和类型不同，集成时需注意区分。

## 使用方式

### 请求语法

两个接口均为 HTTP POST：

```text
POST /{workspaceId}/quanmiao/lightapp/runMarketingInformationWriting HTTP/1.1
POST /{workspaceId}/quanmiao/lightapp/runMarketingInformationExtract HTTP/1.1
```

可在 OpenAPI Explorer 中直接调试，免去手动签名，并自动生成 SDK 代码示例。

### 返回结构

两个接口返回结构基本一致，采用 SSE 流式事件格式：

```json
{
  "end": true,
  "header": {
    "event": "result-generated",
    "requestId": "...",
    "sessionId": "...",
    "taskId": "...",
    "traceId": "..."
  },
  "payload": {
    "output": {
      "text": "生成的文案或抽取结果"
    },
    "usage": {
      "inputTokens": 100,
      "outputTokens": 100,
      "totalTokens": 200
    }
  }
}
```

Writing 接口额外返回 `reasonContent`（模型推理内容，启用思考模式时有值）和 `errorMessage` 字段。

### RAM 授权

调用前需为 RAM 用户/角色授予对应权限：

- Writing：`quanmiaolightapp:RunMarketingInformationWriting`
- Extract：`quanmiaolightapp:RunMarketingInformationExtract`

资源类型均为全部资源（`*`），无条件关键字和关联操作。

## 限制和注意事项

1. **所有请求参数均标记为"否"（非必填）**，但实际调用时 `workspaceId`、`writingType`/`extractType`、`sourceMaterial`/`sourceMaterials` 等为业务必需字段，缺少将导致无意义结果或报错。
2. **generateCount 上限为 15**，仅在 `generateProductTitle` 和 `generateProductSummary` 类型下生效。
3. **错误码 403 NoPermission**：提示 workspaceId 赋值有误或 RAM 权限不足，需检查业务空间归属和授权策略。
4. **token 计量**：返回的 `usage` 中包含输入/输出/总 token 数，可用于成本核算。Writing 接口 token 类型为 `integer`，Extract 接口为 `long`，开发时注意数据类型兼容。
5. **思考模式**：Writing 接口通过 `extParameters.enableThinking = "true"` 开启，可通过 `thinkingBudget` 控制推理预算，开启后返回中会包含 `reasonContent`。

## 来源文档

- [电商零售推广文案写作](../../raw/_short/api-quanmiaolightapp-2024-08-01-dir-e-commerce-r-d7fa2404ff095f2b.md) · [官网](https://help.aliyun.com/zh/model-studio/api-quanmiaolightapp-2024-08-01-dir-e-commerce-retail-promotion-copy-writing)
- [RunMarketingInformationWriting](../../raw/_short/api-quanmiaolightapp-2024-08-01-runmarketinginfo-17f7971950722076.md) · [官网](https://help.aliyun.com/zh/model-studio/api-quanmiaolightapp-2024-08-01-runmarketinginformationwriting)
- [RunMarketingInformationExtract - 电商零售内容实体抽取](../../raw/_short/api-quanmiaolightapp-2024-08-01-runmarketinginfo-d0ea0eb5861ece0d.md) · [官网](https://help.aliyun.com/zh/model-studio/api-quanmiaolightapp-2024-08-01-runmarketinginformationextract)


