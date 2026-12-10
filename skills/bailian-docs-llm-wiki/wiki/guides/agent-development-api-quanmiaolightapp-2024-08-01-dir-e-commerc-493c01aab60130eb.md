# agent development api quanmiaolightapp 2024 08 01 dir e commerc 493c01aab60130eb

本页面汇总百炼平台全妙轻应用系列（QuanMiaoLightApp，API 版本 `2024-08-01`）中"电商零售推广文案写作"目录下的两个 API：`RunMarketingInformationWriting`（营销文案生成）和 `RunMarketingInformationExtract`（内容实体抽取）。两者均通过 POST 请求调用，支持指定通义千问系列模型，适用于电商场景下的商品标题、摘要、推广文案自动生成及卖点/要素结构化抽取。

## 接口总览

该目录包含以下两个接口，详见 [电商零售推广文案写作](../../raw/_short/api-quanmiaolightapp-2024-08-01-dir-e-commerce-r-d7fa2404ff095f2b.md)：

| 接口 | 用途 | 请求路径 |
|---|---|---|
| RunMarketingInformationWriting | 电商零售推广文案写作 | `POST /{workspaceId}/quanmiao/lightapp/runMarketingInformationWriting` |
| RunMarketingInformationExtract | 电商零售内容实体抽取 | `POST /{workspaceId}/quanmiao/lightapp/runMarketingInformationExtract` |

两个接口的路径参数均为 `workspaceId`（业务空间 ID，string 类型），RAM 授权 Action 分别为 `quanmiaolightapp:RunMarketingInformationWriting` 和 `quanmiaolightapp:RunMarketingInformationExtract`，资源类型为全部资源。

## 支持的模型与功能

### RunMarketingInformationWriting

详细参数定义参见 [RunMarketingInformationWriting](../../raw/_short/api-quanmiaolightapp-2024-08-01-runmarketinginfo-17f7971950722076.md)。

**模型选择**：通过 `modelId` 参数指定，示例值包括 `qwen-max`、`qwen-plus`。

**写作类型**（`writingType` 枚举）：

| 值 | 说明 |
|---|---|
| `generateProductTitle` | 生成商品标题 |
| `productTitleTranslation` | 商品标题翻译 |
| `generateProductSummary` | 生成商品摘要 |
| `productRedBook` | 小红书笔记风格文案 |
| `productEvaluating` | 商品使用测评文案 |
| `circleOfFriends` | 朋友圈推广营销文案 |
| `marketingActivities` | 营销活动宣传文案 |
| `productAdvertisement` | 公司/产品广告词 |
| `travel` | 旅游类营销推广文章 |
| `other` | 其他类型营销文案 |

### RunMarketingInformationExtract

详细参数定义参见 [RunMarketingInformationExtract - 电商零售内容实体抽取](../../raw/_short/api-quanmiaolightapp-2024-08-01-runmarketinginfo-d0ea0eb5861ece0d.md)。

**模型选择**：同样通过 `modelId` 指定，支持 `qwen-max`、`qwen-plus`。

**抽取类型**（`extractType` 枚举）：

| 值 | 说明 |
|---|---|
| `point` | 商品卖点 |
| `introduce` | 商品介绍中的要素 |
| `article` | 营销文案中的要素 |
| `comment` | 对商品看法中的要素 |
| `feature` | feature |

## 关键参数

### Writing 接口核心参数

| 参数 | 类型 | 说明 |
|---|---|---|
| `writingType` | string | 写作类型，见上方枚举表 |
| `sourceMaterial` | string | 写作参考内容（原始素材） |
| `customPrompt` | string | 自定义写作要求 |
| `customLimitation` | string | 自定义写作限制（如"不要有错别字"） |
| `keywords` | string | 关键词，用于生成商品标题和摘要 |
| `generateCount` | string | 生成数量，取值 1–15，用于标题和摘要 |
| `language` | string | 目标语言，用于商品标题翻译（如 `en`） |
| `wordCountRange` | string | 字数范围，格式 `最小-最大`，用于标题翻译 |
| `inputExample` / `outputExample` | string | 输入/输出样例，用于 few-shot 引导 |
| `prompt` | string | 自定义提示词，适用于可控式生成模型（`generateProductTitle`、`generateProductSummary`、`productTitleTranslation`） |
| `otherRequirements` | string | 其他要求，适用于上述三种写作类型 |
| `extParameters` | object (Map\<String, String\>) | 扩展参数，支持 `enableThinking`、`thinkingBudget`、`resultFormat`、`incrementalOutput` |
| `apiKey` | string | API 密钥 |

### Extract 接口核心参数

| 参数 | 类型 | 说明 |
|---|---|---|
| `extractType` | string | 抽取类型，见上方枚举表 |
| `sourceMaterials` | array\<string\> | 待抽取的文章内容列表 |
| `customPrompt` | string | 自定义抽取指令 |

> **注意**：Writing 接口的素材字段为 `sourceMaterial`（单数，string），而 Extract 接口为 `sourceMaterials`（复数，array\<string\>）。调用时需注意区分，避免传参错误。

## 使用方式

### 请求示例（Writing）

```http
POST /{workspaceId}/quanmiao/lightapp/runMarketingInformationWriting HTTP/1.1
```

```json
{
  "modelId": "qwen-max",
  "writingType": "productRedBook",
  "sourceMaterial": "ps5是sony新一代的游戏机...",
  "customPrompt": "语言要精美。",
  "apiKey": "sk-xxxxx"
}
```

### 返回结构

两个接口返回结构基本一致，核心字段如下：

```json
{
  "end": true,
  "header": {
    "event": "result-generated",
    "requestId": "436BC5AE-...",
    "sessionId": "...",
    "taskId": "...",
    "traceId": "..."
  },
  "payload": {
    "output": {
      "text": "生成的文案或抽取结果..."
    },
    "usage": {
      "inputTokens": 100,
      "outputTokens": 100,
      "totalTokens": 200
    }
  }
}
```

- `end`：标识流式输出是否结束。
- `header.event`：事件名称，正常结果为 `result-generated`。
- `payload.output.text`：生成的文案内容或抽取结果。
- `payload.usage`：token 消耗统计。

Writing 接口额外返回 `payload.output.reasonContent`（模型推理内容），在启用思考模式（`extParameters.enableThinking = "true"`）时有值。

> **注意**：Writing 接口返回的 `usage` 中 token 计数字段类型为 `integer`，而 Extract 接口文档中标注为 `long`。实际使用中建议统一按数值类型处理，无需区分精度。此外，Writing 接口返回中包含 `errorMessage` 字段，Extract 接口文档未列出该字段，但不代表不会出现错误信息——请以实际响应为准。

### 调试

两个接口均可在 [OpenAPI Explorer](https://api.aliyun.com/) 中直接调试运行，免去签名计算，运行成功后可自动生成 SDK 代码示例。

## 限制和注意事项

1. **所有请求参数均标注为"否"（非必填）**，但实际调用时 `workspaceId`、`writingType`/`extractType`、`sourceMaterial`/`sourceMaterials` 等核心字段应视为必需，否则无法获得有效结果。
2. **`generateCount` 取值范围为 1–15**，仅在 `generateProductTitle` 和 `generateProductSummary` 写作类型下生效。
3. **`prompt` 和 `otherRequirements` 仅适用于三种写作类型**：`generateProductTitle`、`generateProductSummary`、`productTitleTranslation`，其他类型传入可能被忽略。
4. **`extParameters` 中所有值均为 String 类型**，包括布尔值（`"true"`/`"false"`）和整数（如 `"2000"`），请勿传入原生 boolean 或 number。
5. **权限错误**：HTTP 403 + 错误码 `NoPermission` 通常由 `workspaceId` 赋值不正确导致，请检查业务空间 ID 是否正确以及 RAM 权限是否已授予。
6. 完整错误码列表请参考[错误中心](https://api.aliyun.com/document/QuanMiaoLightApp/2024-08-01/errorCode)。

## 来源文档

- [RunMarketingInformationWriting](../../raw/_short/api-quanmiaolightapp-2024-08-01-runmarketinginfo-17f7971950722076.md) · [官网](https://help.aliyun.com/zh/model-studio/api-quanmiaolightapp-2024-08-01-runmarketinginformationwriting)
- [电商零售推广文案写作](../../raw/_short/api-quanmiaolightapp-2024-08-01-dir-e-commerce-r-d7fa2404ff095f2b.md) · [官网](https://help.aliyun.com/zh/model-studio/api-quanmiaolightapp-2024-08-01-dir-e-commerce-retail-promotion-copy-writing)
- [RunMarketingInformationExtract - 电商零售内容实体抽取](../../raw/_short/api-quanmiaolightapp-2024-08-01-runmarketinginfo-d0ea0eb5861ece0d.md) · [官网](https://help.aliyun.com/zh/model-studio/api-quanmiaolightapp-2024-08-01-runmarketinginformationextract)


