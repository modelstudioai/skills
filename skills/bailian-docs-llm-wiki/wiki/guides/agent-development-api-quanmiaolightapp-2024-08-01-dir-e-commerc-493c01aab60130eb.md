# agent development api quanmiaolightapp 2024 08 01 dir e commerc 493c01aab60130eb

本文档介绍了百炼平台“全妙轻应用”系列中针对电商零售场景的两个核心 API：`RunMarketingInformationWriting`（推广文案写作）和 `RunMarketingInformationExtract`（内容实体抽取）。这两个接口旨在帮助开发者自动化生成商品标题、摘要、营销笔记以及从非结构化文本中提取关键卖点，支持多种大模型及自定义提示词配置。

## 核心功能与适用场景

该目录下的 API 主要服务于电商内容的自动化生产与管理，具体分为两类能力：

1.  **电商零售推广文案写作**
    通过 [RunMarketingInformationWriting](../../raw/_short/api-quanmiaolightapp-2024-08-01-runmarketinginfo-17f7971950722076.md) 接口，开发者可以生成多种类型的营销内容。支持的写作类型包括：
    *   **基础信息生成**：商品标题 (`generateProductTitle`)、商品摘要 (`generateProductSummary`)。
    *   **多语言处理**：商品标题翻译 (`productTitleTranslation`)。
    *   **社交媒体营销**：小红书笔记 (`productRedBook`)、朋友圈推广文案 (`circleOfFriends`)。
    *   **其他场景**：使用测评文案、广告词、旅游类文章等。

2.  **电商零售内容实体抽取**
    通过 [RunMarketingInformationExtract - 电商零售内容实体抽取](../../raw/_short/api-quanmiaolightapp-2024-08-01-runmarketinginfo-d0ea0eb5861ece0d.md) 接口，可以从原始素材中提取结构化信息。支持的抽取类型包括：
    *   商品卖点 (`point`)
    *   商品介绍要素 (`introduce`)
    *   营销文案要素 (`article`)
    *   用户评论观点 (`comment`)
    *   产品特性 (`feature`)

## 关键参数说明

两个接口均基于 HTTP POST 请求，路径中包含 `{workspaceId}`。以下是调用时的核心参数差异与共性：

### 通用参数
*   **modelId**: 指定使用的大模型 ID，如 `qwen-max` 或 `qwen-plus`。
*   **customPrompt**: 自定义指令，用于引导模型行为（例如：“你是一位商品广告设计师...”）。
*   **apiKey**: 集成接入所需的 API 密钥。

### RunMarketingInformationWriting 特有参数
*   **writingType**: 必填逻辑上的核心参数，决定输出内容的格式和风格。
*   **sourceMaterial**: 写作的参考内容（字符串）。
*   **keywords**: 关键词，主要用于生成标题和摘要。
*   **generateCount**: 生成数量，取值范围 1-15，适用于标题和摘要生成。
*   **language**: 目标语言，仅用于标题翻译场景。
*   **extParameters**: 扩展参数对象，支持启用思考模式 (`enableThinking`)、设置思考预算 (`thinkingBudget`) 以及增量输出 (`incrementalOutput`) 等高级控制。

### RunMarketingInformationExtract 特有参数
*   **extractType**: 指定抽取的具体维度（如 `point`, `feature` 等）。
*   **sourceMaterials**: 待抽取的内容数组（注意是 Array 类型，而 Writing 接口对应的是 String 类型的 `sourceMaterial`）。

## 使用方式与返回结构

### 请求示例
以文案写作为例，请求体需包含业务空间 ID 和具体的写作需求：

```json
POST /{workspaceId}/quanmiao/lightapp/runMarketingInformationWriting HTTP/1.1
Content-Type: application/json

{
  "modelId": "qwen-max",
  "writingType": "productRedBook",
  "sourceMaterial": "ps5是sony新一代的游戏机...",
  "customPrompt": "语言要精美，突出科技感"
}
```

### 响应解析
两个接口的返回结构类似，主要关注 `payload.output.text` 字段获取结果，以及 `usage` 字段监控 Token 消耗。

> **注意**：在 [RunMarketingInformationWriting](../../raw/_short/api-quanmiaolightapp-2024-08-01-runmarketinginfo-17f7971950722076.md) 的文档描述中，`end` 字段的示例值显示为时间戳字符串（如 `2024-06-21T10:29:52+08:00`），但在 JSON 示例代码块中又显示为布尔值 `true`。而在 [RunMarketingInformationExtract](../../raw/_short/api-quanmiaolightapp-2024-08-01-runmarketinginfo-d0ea0eb5861ece0d.md) 中，`end` 明确定义为 boolean 类型且示例值为 `true`。建议开发者在实际对接时，优先依据 JSON 示例中的布尔值进行流式结束判断，若遇到异常再检查是否返回了时间戳格式。

此外，`RunMarketingInformationWriting` 接口在开启思考模式后，会在 `payload.output.reasonContent` 中返回模型的推理过程，而 `RunMarketingInformationExtract` 目前未提及此字段。

## 限制与注意事项

1.  **权限配置**：调用前需在 RAM 策略中授予对应的 Action 权限，分别为 `quanmiaolightapp:RunMarketingInformationWriting` 和 `quanmiaolightapp:RunMarketingInformationExtract`。资源类型均为全部资源 (`*`)。
2.  **Workspace ID**：虽然参数表中标记为非必填，但实际调用必须提供有效的业务空间 ID，否则可能触发 403 NoPermission 错误。
3.  **Token 计费**：返回结果中包含 `inputTokens`、`outputTokens` 和 `totalTokens`，请根据用量评估成本。
4.  **调试工具**：推荐使用阿里云 OpenAPI Explorer 直接运行接口并自动生成 SDK 代码，以避免签名计算错误。

## 来源文档

- [电商零售推广文案写作](../../raw/_short/api-quanmiaolightapp-2024-08-01-dir-e-commerce-r-d7fa2404ff095f2b.md) · [官网](https://help.aliyun.com/zh/model-studio/api-quanmiaolightapp-2024-08-01-dir-e-commerce-retail-promotion-copy-writing)
- [RunMarketingInformationExtract - 电商零售内容实体抽取](../../raw/_short/api-quanmiaolightapp-2024-08-01-runmarketinginfo-d0ea0eb5861ece0d.md) · [官网](https://help.aliyun.com/zh/model-studio/api-quanmiaolightapp-2024-08-01-runmarketinginformationextract)
- [RunMarketingInformationWriting](../../raw/_short/api-quanmiaolightapp-2024-08-01-runmarketinginfo-17f7971950722076.md) · [官网](https://help.aliyun.com/zh/model-studio/api-quanmiaolightapp-2024-08-01-runmarketinginformationwriting)


