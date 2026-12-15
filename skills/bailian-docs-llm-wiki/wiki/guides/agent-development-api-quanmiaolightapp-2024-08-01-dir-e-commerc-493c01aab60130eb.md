# agent development api quanmiaolightapp 2024 08 01 dir e commerc 493c01aab60130eb

本页面汇总了百炼平台“全妙轻应用”系列中针对电商零售场景的两个核心 API：推广文案写作与内容实体抽取。这两个接口旨在帮助开发者利用大模型能力，自动化生成商品标题、摘要、营销笔记等文本，或从非结构化数据中提取关键商业要素。所有接口均基于 `QuanMiaoLightApp/2024-08-01` 版本规范，支持通过 OpenAPI Explorer 进行调试和 SDK 代码生成。

## 核心功能概览

该目录下的 API 主要服务于电商内容的生产与理解环节，具体包含以下两个子接口：

1.  **RunMarketingInformationWriting**：专注于生成各类电商营销文案，如商品标题、小红书笔记、朋友圈推广语等。
2.  **RunMarketingInformationExtract**：专注于从现有文本中抽取结构化信息，如商品卖点、介绍要素或用户评论观点。

详细的功能列表可参考 [电商零售推广文案写作](../../raw/_short/api-quanmiaolightapp-2024-08-01-dir-e-commerce-r-d7fa2404ff095f2b.md)。

## RunMarketingInformationWriting (文案写作)

### 请求方式
```http
POST /{workspaceId}/quanmiao/lightapp/runMarketingInformationWriting HTTP/1.1
```

### 关键参数说明
该接口提供了丰富的参数以控制生成内容的类型和质量。以下是核心参数的解析：

*   **writingType (写作类型)**：决定生成的文案形态。支持的枚举值包括：
    *   `generateProductTitle`: 生成商品标题
    *   `productTitleTranslation`: 商品标题翻译
    *   `generateProductSummary`: 生成商品摘要
    *   `productRedBook`: 生成小红书风格笔记
    *   `productEvaluating`: 商品使用测评文案
    *   `circleOfFriends`: 适合发朋友圈的推广营销文案
    *   `marketingActivities`: 营销活动宣传文案
    *   `productAdvertisement`: 公司/产品广告词
    *   `travel`: 旅游类营销推广文章
    *   `other`: 其他类型营销文案
*   **modelId**: 指定使用的底层大模型 ID（如 `qwen-max`, `qwen-plus`）。
*   **sourceMaterial**: 写作的参考素材，提供原始产品信息。
*   **customPrompt / customLimitation**: 自定义写作要求或限制条件（如“语言要精美”、“不要有错别字”）。
*   **extParameters**: 扩展参数对象，支持高级控制：
    *   `enableThinking`: 是否启用思考模式 (`"true"`/`"false"`)。
    *   `thinkingBudget`: 思考预算（整数字符串）。
    *   `incrementalOutput`: 是否启用增量输出。

更多参数细节及示例请参见 [RunMarketingInformationWriting](../../raw/_short/api-quanmiaolightapp-2024-08-01-runmarketinginfo-17f7971950722076.md)。

### 返回结构
响应体包含 `payload.output.text`（生成的文案内容）以及 `usage` 字段（Token 消耗统计）。若启用思考模式，`reasonContent` 字段将包含模型的推理过程。

## RunMarketingInformationExtract (实体抽取)

### 请求方式
```http
POST /{workspaceId}/quanmiao/lightapp/runMarketingInformationExtract HTTP/1.1
```

### 关键参数说明
此接口用于从文本中提取特定维度的信息：

*   **extractType (抽取类型)**：
    *   `point`: 商品卖点
    *   `introduce`: 商品介绍中的要素
    *   `article`: 营销文案中的要素
    *   `comment`: 对商品看法中的要素
    *   `feature`: Feature 提取
*   **sourceMaterials**: 待抽取的内容数组（String 类型列表）。
*   **customPrompt**: 自定义抽取指令，例如：“你是一位商品广告设计师，根据下面的产品介绍，生成一句话来描述该产品的卖点。”

关于该接口的完整定义和错误码处理，请参考 [RunMarketingInformationExtract - 电商零售内容实体抽取](../../raw/_short/api-quanmiaolightapp-2024-08-01-runmarketinginfo-d0ea0eb5861ece0d.md)。

## 权限与安全配置

调用上述 API 需要正确的 RAM 权限配置。两个接口对应的 Action 分别为：
*   `quanmiaolightapp:RunMarketingInformationWriting`
*   `quanmiaolightapp:RunMarketingInformationExtract`

> **注意**：在文档描述中，`workspaceId` 被标记为“路径参数”，但在部分表格列中显示为“否”（非必填）。在实际开发中，通常必须提供有效的业务空间 ID 才能成功路由请求。如果收到 `403 NoPermission` 错误，请优先检查 `workspaceId` 是否正确赋值以及当前账号是否具有对应空间的访问权限。

## 最佳实践与注意事项

1.  **模型选择**：对于复杂的创意写作（如小红书笔记），建议使用 `qwen-max` 以获得更好的语义理解和风格模仿能力；对于简单的标题生成或翻译，`qwen-plus` 可能在成本和速度上更具优势。
2.  **提示词工程**：充分利用 `customPrompt` 和 `inputExample`/`outputExample` 参数。提供清晰的 Few-shot 样例可以显著降低幻觉率并提升格式一致性。
3.  **流式输出**：虽然文档未明确展示 SSE 协议细节，但 `extParameters.incrementalOutput` 的存在暗示支持增量获取结果，建议在长文本生成场景中启用以提升用户体验。
4.  **错误排查**：遇到非 200 状态码时，请结合 `requestId` 和 `traceId` 联系技术支持或在阿里云控制台查询日志。

## 来源文档

- [电商零售推广文案写作](../../raw/_short/api-quanmiaolightapp-2024-08-01-dir-e-commerce-r-d7fa2404ff095f2b.md) · [官网](https://help.aliyun.com/zh/model-studio/api-quanmiaolightapp-2024-08-01-dir-e-commerce-retail-promotion-copy-writing)
- [RunMarketingInformationWriting](../../raw/_short/api-quanmiaolightapp-2024-08-01-runmarketinginfo-17f7971950722076.md) · [官网](https://help.aliyun.com/zh/model-studio/api-quanmiaolightapp-2024-08-01-runmarketinginformationwriting)
- [RunMarketingInformationExtract - 电商零售内容实体抽取](../../raw/_short/api-quanmiaolightapp-2024-08-01-runmarketinginfo-d0ea0eb5861ece0d.md) · [官网](https://help.aliyun.com/zh/model-studio/api-quanmiaolightapp-2024-08-01-runmarketinginformationextract)


