# agent development api quanmiaolightapp 2024 08 01 dir e commerc 493c01aab60130eb

本页面汇总百炼平台全妙轻应用系列中**电商零售推广文案写作**方向的 API 接口，属于 QuanMiaoLightApp `2024-08-01` 版本。该目录包含两个核心接口：营销文案生成（RunMarketingInformationWriting）和营销内容实体抽取（RunMarketingInformationExtract），分别用于自动化生成多类型电商推广文案及从商品素材中提取结构化信息。开发者可通过这两个接口快速构建电商内容生产流水线。

## 支持的模型与功能

### 支持的大模型

两个接口均通过 `modelId` 参数指定底层大模型，当前支持：

- **qwen-max**
- **qwen-plus**

### RunMarketingInformationWriting — 营销文案生成

详见 [RunMarketingInformationWriting](../../raw/_short/api-quanmiaolightapp-2024-08-01-runmarketinginfo-17f7971950722076.md)。

通过 `writingType` 参数选择写作类型，支持以下场景：

| writingType 值 | 说明 |
|---|---|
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
| `modelId` | string | 大模型 ID，可选 `qwen-max`、`qwen-plus` |
| `apiKey` | string | API 密钥（仅 Writing 接口显式列出） |

### Writing 接口专有参数

| 参数 | 适用场景 | 说明 |
|---|---|---|
| `sourceMaterial` | 通用 | 写作参考素材（string） |
| `customPrompt` | 通用 | 自定义写作要求 |
| `customLimitation` | 通用 | 自定义写作限制 |
| `inputExample` / `outputExample` | 通用 | 输入输出格式样例，用于 few-shot 引导 |
| `keywords` | 标题/摘要生成 | 关键词，空格分隔 |
| `generateCount` | 标题/摘要生成 | 生成数量，取值 1–15 |
| `language` | 标题翻译 | 目标语言代码，如 `en` |
| `wordCountRange` | 标题翻译 | 字数范围，格式 `最小-最大`，如 `10-20` |
| `prompt` | 可控式生成（标题/摘要/翻译） | 自定义提示词 |
| `otherRequirements` | 标题/摘要/翻译 | 其他补充要求 |
| `extParameters` | 通用 | 扩展参数 Map，支持 `enableThinking`、`thinkingBudget`、`resultFormat`、`incrementalOutput` 等 |

### Extract 接口专有参数

| 参数 | 说明 |
|---|---|
| `sourceMaterials` | 待抽取内容（**array of string**，支持多篇素材） |
| `customPrompt` | 自定义抽取指令 |

> **注意**：Writing 接口的素材字段为 `sourceMaterial`（string，单篇），而 Extract 接口为 `sourceMaterials`（array，多篇）。命名和类型不同，集成时需注意区分。

## 使用方式

### 请求语法

两个接口均为 HTTP POST 请求：

```text
# 文案生成
POST /{workspaceId}/quanmiao/lightapp/runMarketingInformationWriting HTTP/1.1

# 实体抽取
POST /{workspaceId}/quanmiao/lightapp/runMarketingInformationExtract HTTP/1.1
```

可在 [OpenAPI Explorer](https://api.aliyun.com/api/QuanMiaoLightApp/2024-08-01/RunMarketingInformationExtract) 中直接调试，免去签名计算，并自动生成 SDK 代码示例。

### RAM 授权

在 RAM 权限策略的 `Action` 元素中配置对应操作：

- `quanmiaolightapp:RunMarketingInformationWriting`
- `quanmiaolightapp:RunMarketingInformationExtract`

两者资源类型均为"全部资源"，无条件关键字和关联操作依赖。

### 返回结构

两个接口返回结构基本一致，核心字段如下：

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
      "text": "生成/抽取的文本内容"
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

### 典型调用流程

1. 获取 `workspaceId` 和 `apiKey`。
2. 根据业务需求选择接口和类型参数（`writingType` 或 `extractType`）。
3. 填充素材内容（`sourceMaterial` / `sourceMaterials`），按需设置 `customPrompt`、`keywords` 等辅助参数。
4. 发起 POST 请求，解析 `payload.output.text` 获取结果。
5. 如需流式增量输出，在 Writing 接口中设置 `extParameters.incrementalOutput = "true"`。

## 限制和注意事项

- **生成数量限制**：`generateCount` 仅在标题和摘要生成场景下有效，取值范围 **1–15**。
- **思考模式**：通过 `extParameters.enableThinking = "true"` 开启，可配合 `thinkingBudget` 控制推理 token 预算（整数字符串形式）。
- **错误处理**：Writing 接口明确列出 HTTP 403 `NoPermission` 错误码，需检查 `workspaceId` 赋值是否正确。完整错误码参见[错误中心](https://api.aliyun.com/document/QuanMiaoLightApp/2024-08-01/errorCode)。
- **所有请求参数均标记为非必填**，但实际调用时 `workspaceId`、`modelId` 及对应的类型参数（`writingType` / `extractType`）和素材内容为业务必需，缺失将导致无效结果。

> **注意**：原始文档中 `end` 字段的示例值存在不一致——Writing 接口示例为时间戳字符串 `2024-06-21T10:29:52+08:00`，Extract 接口示例为含时区的对象，但两者的类型定义均为 `boolean`，且 JSON 示例中实际值为 `true`。以类型定义和 JSON 示例为准，`end` 应为布尔值。

更多接口目录信息参见 [电商零售推广文案写作](../../raw/_short/api-quanmiaolightapp-2024-08-01-dir-e-commerce-r-d7fa2404ff095f2b.md)。

## 来源文档

- [电商零售推广文案写作](../../raw/_short/api-quanmiaolightapp-2024-08-01-dir-e-commerce-r-d7fa2404ff095f2b.md) · [官网](https://help.aliyun.com/zh/model-studio/api-quanmiaolightapp-2024-08-01-dir-e-commerce-retail-promotion-copy-writing)
- [RunMarketingInformationWriting](../../raw/_short/api-quanmiaolightapp-2024-08-01-runmarketinginfo-17f7971950722076.md) · [官网](https://help.aliyun.com/zh/model-studio/api-quanmiaolightapp-2024-08-01-runmarketinginformationwriting)
- [RunMarketingInformationExtract - 电商零售内容实体抽取](../../raw/_short/api-quanmiaolightapp-2024-08-01-runmarketinginfo-d0ea0eb5861ece0d.md) · [官网](https://help.aliyun.com/zh/model-studio/api-quanmiaolightapp-2024-08-01-runmarketinginformationextract)


