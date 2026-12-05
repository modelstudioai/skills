# agent development api quanmiaolightapp 2024 08 01 dir e commerc 493c01aab60130eb

本页面汇总百炼平台全妙轻应用系列中**电商零售推广文案写作**方向的 API（API 版本 `2024-08-01`，产品代号 `QuanMiaoLightApp`）。该目录包含两个接口：用于生成各类营销文案的 `RunMarketingInformationWriting`，以及用于从商品/营销内容中抽取要素的 `RunMarketingInformationExtract`。两者均通过业务空间（workspaceId）下的 RESTful 路径调用，支持指定通义千问模型并返回 token 用量统计。

## 接口总览

根据 [电商零售推广文案写作](../../raw/_short/api-quanmiaolightapp-2024-08-01-dir-e-commerce-r-d7fa2404ff095f2b.md) 目录页，本方向提供以下两个 API：

| 接口 | 功能 | 请求路径 |
| --- | --- | --- |
| RunMarketingInformationWriting | 电商零售推广文案写作 | `POST /{workspaceId}/quanmiao/lightapp/runMarketingInformationWriting` |
| RunMarketingInformationExtract | 电商零售内容实体抽取 | `POST /{workspaceId}/quanmiao/lightapp/runMarketingInformationExtract` |

两个接口的 RAM 授权 Action 分别为 `quanmiaolightapp:RunMarketingInformationWriting` 和 `quanmiaolightapp:RunMarketingInformationExtract`，资源类型均为全部资源（`*`），不支持资源级授权，无条件关键字与关联操作。

## 支持的模型与功能

### 模型选择

两个接口均通过 `modelId` 参数指定大模型，文档示例值为 `qwen-max`、`qwen-plus`。

### 文案写作类型（writingType）

[RunMarketingInformationWriting](../../raw/_short/api-quanmiaolightapp-2024-08-01-runmarketinginfo-17f7971950722076.md) 支持以下写作类型：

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
| `other` | 其他类型的营销文案 |

其中 `generateProductTitle`、`generateProductSummary`、`productTitleTranslation` 三种为"可控式生成"类型，可使用专属参数（见下文）。

### 实体抽取类型（extractType）

[RunMarketingInformationExtract - 电商零售内容实体抽取](../../raw/_short/api-quanmiaolightapp-2024-08-01-runmarketinginfo-d0ea0eb5861ece0d.md) 支持以下抽取类型：

| 取值 | 说明 |
| --- | --- |
| `point` | 商品卖点 |
| `introduce` | 商品介绍中的要素 |
| `article` | 营销文案中的要素 |
| `comment` | 对商品看法中的要素 |
| `feature` | feature |

## 关键参数

### RunMarketingInformationWriting

所有参数均标记为非必填。按用途分组如下：

**通用参数**

| 参数 | 类型 | 说明 |
| --- | --- | --- |
| `workspaceId` | string | 路径参数，业务空间 ID，如 `w-26ca1703f6d71e6e` |
| `modelId` | string | 大模型 ID |
| `writingType` | string | 写作类型（见上表） |
| `sourceMaterial` | string | 写作参考内容（单条字符串） |
| `customPrompt` | string | 自定义写作要求 |
| `customLimitation` | string | 自定义写作限制，如"不要有错别字" |
| `inputExample` | string | 输入素材样例 |
| `outputExample` | string | 输出格式样例 |
| `apiKey` | string | 集成接入的 API 密钥（`sk-` 开头） |

**可控式生成专用参数**（适用于 `generateProductTitle` / `generateProductSummary` / `productTitleTranslation`）

| 参数 | 类型 | 说明 |
| --- | --- | --- |
| `keywords` | string | 关键词，用于生成商品标题和摘要，如"运动鞋 透气 减震 跑步" |
| `generateCount` | string | 生成数量，取值范围 **1–15**，用于标题和摘要 |
| `language` | string | 目标语言，用于商品标题翻译，如 `en` |
| `wordCountRange` | string | 字数范围，用于标题翻译，格式为 `最小字数-最大字数`，如 `10-20` |
| `otherRequirements` | string | 其他要求 |
| `prompt` | string | 自定义提示词（可控式生成模型） |

**扩展参数 extParameters**（Map 结构，值均为 String）

- `enableThinking`：是否启用思考模式，`"true"` / `"false"`
- `thinkingBudget`：思考预算（整数的字符串形式），如 `"2000"`
- `resultFormat`：结果输出格式
- `incrementalOutput`：是否启用增量输出，`"true"` / `"false"`

> **注意**：原文档中 `extParameters` 的示例值包含 `minWordLength`、`maxWordLength` 两个键，但参数说明列表中未定义这两个键；同时字数控制已有独立参数 `wordCountRange`。实际使用时请以最新接口定义为准，避免依赖未在说明中列出的扩展键。

### RunMarketingInformationExtract

| 参数 | 类型 | 说明 |
| --- | --- | --- |
| `workspaceId` | string | 路径参数，业务空间 ID |
| `modelId` | string | 大模型 ID |
| `extractType` | string | 抽取类型（见上表） |
| `customPrompt` | string | 抽取指令，可自定义角色与任务描述 |
| `sourceMaterials` | array\<string\> | 待抽取的文章内容列表 |

> **注意**：两个接口的素材参数命名不一致——写作接口为单数 `sourceMaterial`（string），抽取接口为复数 `sourceMaterials`（array）。对接时请勿混用。另外，抽取接口的参数表中未列出 `apiKey` 字段，而写作接口有；如需集成接入鉴权方式，请确认抽取接口的最新文档。

## 使用方式

### 请求

两个接口均为 HTTP POST，路径中携带 `workspaceId`：

```text
POST /{workspaceId}/quanmiao/lightapp/runMarketingInformationWriting HTTP/1.1
POST /{workspaceId}/quanmiao/lightapp/runMarketingInformationExtract HTTP/1.1
```

可在 OpenAPI Explorer 中直接调试，免去签名计算，并可自动生成 SDK 代码示例。

### 响应结构

两个接口返回结构基本一致，采用事件式（event）响应：

- `end`（boolean）：是否结束
- `header`：包含 `event`（如 `result-generated`）、`eventInfo`、`requestId`、`sessionId`、`taskId`、`traceId`；写作接口还包含 `errorMessage`
- `payload.output.text`：生成的文案或抽取的内容
- `payload.output.reasonContent`：模型推理内容（仅写作接口，配合思考模式使用）
- `payload.usage`：`inputTokens` / `outputTokens` / `totalTokens`

写作接口正常返回示例：

```json
{
  "end": true,
  "header": {
    "event": "result-generated",
    "requestId": "436BC5AE-0573-59D8-9803-6B5FDCD3BBA1",
    "sessionId": "uqubxgqzlnf4...",
    "taskId": "13312125943232",
    "traceId": "213e20e517049392478441155e8b2a"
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

`sessionId` 可用于标记会话；结合 `extParameters.incrementalOutput` 可实现流式增量消费。

> **注意**：原始文档存在若干类型标注不一致：① 两接口的 `end` 字段类型为 boolean，但示例值分别写成了时间字符串和时区对象，应以 boolean 为准；② 抽取接口示例中 `taskId` 为数字，而参数表定义为 string；③ token 计数字段在写作接口标为 integer、抽取接口标为 long。解析响应时建议做兼容处理。

## 限制和注意事项

1. **权限**：调用前需为 RAM 用户/角色授予对应的 `quanmiaolightapp:*` Action。写作接口返回 `403 NoPermission` 时，请检查 `workspaceId` 的赋值是否正确。
2. **生成数量上限**：`generateCount` 取值范围为 1–15，超出范围的行为文档未说明。
3. **参数适用范围**：`keywords`、`generateCount`、`language`、`wordCountRange`、`prompt`、`otherRequirements` 等参数仅对特定 `writingType` 生效，传入不适用的组合可能被忽略。
4. **思考模式**：启用 `enableThinking` 后，推理过程通过 `reasonContent` 返回，会额外消耗输出 token，可通过 `thinkingBudget` 控制预算。
5. **错误码**：完整错误码请参考阿里云错误中心（QuanMiaoLightApp / 2024-08-01）。

## 来源文档

- [电商零售推广文案写作](../../raw/_short/api-quanmiaolightapp-2024-08-01-dir-e-commerce-r-d7fa2404ff095f2b.md) · [官网](https://help.aliyun.com/zh/model-studio/api-quanmiaolightapp-2024-08-01-dir-e-commerce-retail-promotion-copy-writing)
- [RunMarketingInformationWriting](../../raw/_short/api-quanmiaolightapp-2024-08-01-runmarketinginfo-17f7971950722076.md) · [官网](https://help.aliyun.com/zh/model-studio/api-quanmiaolightapp-2024-08-01-runmarketinginformationwriting)
- [RunMarketingInformationExtract - 电商零售内容实体抽取](../../raw/_short/api-quanmiaolightapp-2024-08-01-runmarketinginfo-d0ea0eb5861ece0d.md) · [官网](https://help.aliyun.com/zh/model-studio/api-quanmiaolightapp-2024-08-01-runmarketinginformationextract)


