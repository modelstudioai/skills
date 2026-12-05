# agent development api quanmiaolightapp 2024 08 01 dir e commerc 493c01aab60130eb

本页面汇总百炼平台全妙轻应用系列（QuanMiaoLightApp，API 版本 `2024-08-01`）中"电商零售推广文案写作"目录下的两个 API：`RunMarketingInformationWriting`（营销文案生成）和 `RunMarketingInformationExtract`（内容实体抽取）。两者均基于通义千问大模型，面向电商场景提供商品标题、摘要、种草笔记等文案生成及卖点/要素抽取能力。

## 支持的模型与功能

两个接口均支持通过 `modelId` 指定底层大模型，可选值包括 `qwen-max`、`qwen-plus`。

### RunMarketingInformationWriting — 营销文案生成

详见 [RunMarketingInformationWriting](../../raw/_short/api-quanmiaolightapp-2024-08-01-runmarketinginfo-17f7971950722076.md)。

通过 `writingType` 参数选择写作类型：

| writingType 值 | 说明 |
|---|---|
| `generateProductTitle` | 生成商品标题 |
| `productTitleTranslation` | 商品标题翻译 |
| `generateProductSummary` | 生成商品摘要 |
| `productRedBook` | 小红书种草笔记 |
| `productEvaluating` | 商品使用测评文案 |
| `circleOfFriends` | 朋友圈推广文案 |
| `marketingActivities` | 营销活动宣传文案 |
| `productAdvertisement` | 产品广告词 |
| `travel` | 旅游类营销推广文章 |
| `other` | 其他类型营销文案 |

### RunMarketingInformationExtract — 内容实体抽取

详见 [RunMarketingInformationExtract - 电商零售内容实体抽取](../../raw/_short/api-quanmiaolightapp-2024-08-01-runmarketinginfo-d0ea0eb5861ece0d.md)。

通过 `extractType` 参数选择抽取类型：

| extractType 值 | 说明 |
|---|---|
| `point` | 商品卖点 |
| `introduce` | 商品介绍中的要素 |
| `article` | 营销文案中的要素 |
| `comment` | 对商品看法中的要素 |
| `feature` | feature |

## 关键参数

### 公共参数

| 参数 | 类型 | 说明 |
|---|---|---|
| `workspaceId` | string（路径参数） | 业务空间 ID，如 `w-26ca1703f6d71e6e` |
| `modelId` | string | 大模型 ID，如 `qwen-max`、`qwen-plus` |
| `apiKey` | string | API 密钥（仅 Writing 接口显式列出） |

### Writing 接口专有参数

| 参数 | 适用写作类型 | 说明 |
|---|---|---|
| `sourceMaterial` | 通用 | 写作参考素材（string） |
| `customPrompt` | 通用 | 自定义写作要求 |
| `customLimitation` | 通用 | 自定义写作限制 |
| `inputExample` / `outputExample` | 通用 | 输入/输出格式样例，用于 few-shot 引导 |
| `keywords` | generateProductTitle / generateProductSummary | 关键词，空格分隔 |
| `generateCount` | generateProductTitle / generateProductSummary | 生成数量，取值 1–15 |
| `language` | productTitleTranslation | 目标语言，如 `en` |
| `wordCountRange` | productTitleTranslation | 字数范围，格式 `最小-最大`，如 `10-20` |
| `prompt` | generateProductTitle / generateProductSummary / productTitleTranslation | 可控式生成的自定义提示词 |
| `otherRequirements` | 同上三种类型 | 其他补充要求 |
| `extParameters` | 通用 | Map\<String, String\> 扩展参数，支持 `enableThinking`、`thinkingBudget`、`resultFormat`、`incrementalOutput` |

### Extract 接口专有参数

| 参数 | 说明 |
|---|---|
| `sourceMaterials` | **array\<string\>**，待抽取的文章内容列表 |
| `customPrompt` | 自定义抽取指令 |

> **注意**：Writing 接口的素材字段为 `sourceMaterial`（string），Extract 接口为 `sourceMaterials`（array\<string\>），命名和类型均不同，集成时需注意区分。参见 [电商零售推广文案写作](../../raw/_short/api-quanmiaolightapp-2024-08-01-dir-e-commerce-r-d7fa2404ff095f2b.md) 目录页确认接口列表。

## 使用方式

### 请求语法

```text
POST /{workspaceId}/quanmiao/lightapp/runMarketingInformationWriting HTTP/1.1
POST /{workspaceId}/quanmiao/lightapp/runMarketingInformationExtract HTTP/1.1
```

可在 OpenAPI Explorer 中直接调试，免去签名计算，并自动生成 SDK 代码示例。

### RAM 授权

在 RAM 权限策略的 `Action` 元素中配置：

- `quanmiaolightapp:RunMarketingInformationWriting`
- `quanmiaolightapp:RunMarketingInformationExtract`

资源类型为全部资源（`*`），无条件关键字和关联操作。

### 返回结构

两个接口返回结构基本一致，核心字段：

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

Writing 接口额外返回 `payload.output.reasonContent`（模型推理内容，启用思考模式时有值）以及 `header.errorMessage`。

> **注意**：原始文档中 `end` 字段的示例值存在异常——Writing 接口示例为时间戳字符串，Extract 接口示例为包含 TimeZone 的对象，但字段类型声明均为 `boolean`。实际使用时应以 `true`/`false` 布尔值为准。

## 限制和注意事项

1. **所有请求参数均标记为非必填**，但实际调用时 `workspaceId`、`writingType`/`extractType`、`sourceMaterial`/`sourceMaterials` 等为业务必需字段，缺少会导致无意义输出或报错。
2. **generateCount 上限为 15**，仅在 `generateProductTitle` 和 `generateProductSummary` 类型下生效。
3. **思考模式**通过 `extParameters.enableThinking = "true"` 开启，`thinkingBudget` 控制推理 token 预算（整数的字符串形式）。该功能仅 Writing 接口支持。
4. **错误码 403 NoPermission**：检查 `workspaceId` 是否正确赋值，以及 RAM 策略是否已授权对应 Action。完整错误码参考[错误中心](https://api.aliyun.com/document/QuanMiaoLightApp/2024-08-01/errorCode)。
5. **token 用量字段类型差异**：Writing 接口 usage 中 token 类型为 `integer`，Extract 接口为 `long`，解析时建议统一用长整型处理。

## 来源文档

- [电商零售推广文案写作](../../raw/_short/api-quanmiaolightapp-2024-08-01-dir-e-commerce-r-d7fa2404ff095f2b.md) · [官网](https://help.aliyun.com/zh/model-studio/api-quanmiaolightapp-2024-08-01-dir-e-commerce-retail-promotion-copy-writing)
- [RunMarketingInformationWriting](../../raw/_short/api-quanmiaolightapp-2024-08-01-runmarketinginfo-17f7971950722076.md) · [官网](https://help.aliyun.com/zh/model-studio/api-quanmiaolightapp-2024-08-01-runmarketinginformationwriting)
- [RunMarketingInformationExtract - 电商零售内容实体抽取](../../raw/_short/api-quanmiaolightapp-2024-08-01-runmarketinginfo-d0ea0eb5861ece0d.md) · [官网](https://help.aliyun.com/zh/model-studio/api-quanmiaolightapp-2024-08-01-runmarketinginformationextract)


