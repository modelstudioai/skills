# agent development official application tongyi translate

通义多模态翻译是百炼平台提供的官方应用，基于通义翻译大模型，支持文本、图片、网页及文档的多语言翻译。该服务提供术语干预、敏感词过滤、格式还原等定制能力，并通过 OpenAPI 和 JSSDK 两种主要方式接入，适用于跨境电商、本地化运营及内容国际化场景。

## 核心功能与模型选项

通义多模态翻译涵盖四大类接口，每类接口根据性能与效果需求提供不同的模型版本：

*   **文本翻译**：支持单次、批量、HTML 及长文本翻译。
    *   `mt-flash`（轻量版）：响应快，性价比高。
    *   `mt-plus`（专业版）：多语言效果均衡，擅长处理复杂内容。
*   **图片翻译**：提取图片文字坐标并翻译，支持中、英、日、韩等 11 个语种。
    *   `flash`（轻量版）：低耗时，仅支持中英互译，适合实时场景。
    *   `general`（通用版）：高精度，推荐优先使用，能处理结构复杂的图片。
*   **文档翻译**：支持 DOCX, PDF, PPTX, Markdown 等多格式文件，高度还原原文档格式。
    *   同样提供 `mt-flash` 和 `mt-plus` 两个选项。
*   **网页翻译 SDK**：通过 JSSDK 实现网页全文实时翻译，无需后端解析，即插即用。

详细的产品介绍及计费标准可参考 [官方应用-通义多模态翻译](../../raw/application-user-guide/agent-development/application-gallery/official-application-tongyi-translate.md)。

## API 接入与关键参数

本产品采用 ROA 签名风格，API 版本为 `AnyTrans/2025-07-07`。开发者需准备 AccessKey 并建议通过 RAM 用户进行最小权限授权。所有请求必须包含 `workspaceId`（业务空间 ID）。

### 通用请求参数
在调用如 `TextTranslate` 或 `SubmitImageTranslateTask` 等接口时，以下参数用于控制翻译行为：

| 参数名 | 类型 | 必填 | 描述 |
| :--- | :--- | :--- | :--- |
| `sourceLanguage` | string | 是 | 源语种代码（如 `zh`, `en`） |
| `targetLanguage` | string/array | 是 | 目标语种代码（图片翻译支持数组以获取多语种结果） |
| `scene` | string | 否 | 模型选择：`mt-flash`, `mt-plus`, `general`, `flash` |
| `domainHint` | string | 否 | 领域提示，一段英文自然语言，用于指示翻译风格（如“电商产品图，译文简洁”） |
| `terminologies` | array | 否 | 术语库干预列表，指定特定词汇的固定译文 |
| `sensitives` | array | 否 | 敏感词列表，用于过滤或替换特定词汇 |
| `examples` | array | 否 | Few-shot 示例，提供源文和目标文的对照以提升一致性 |

具体接口的请求语法和完整参数定义请查阅 [API概览](../../raw/_short/api-anytrans-2025-07-07-overview-0aa291e65267a9da.md)。

### 异步任务模式
对于长文本、HTML、图片和文档翻译，通常采用“提交任务 + 轮询结果”的模式：
1.  调用 `Submit...Task` 接口获取 `taskId`。
2.  调用对应的 `Get...Task` 接口（如 `GetLongTextTranslateTask`）查询状态和结果。
3.  返回数据中包含 `translation` 字段及 `usage` token 统计信息。

## 网页翻译 JSSDK 使用

对于前端页面国际化，可直接引入阿里云 CDN 上的 JSSDK。当前推荐版本为 `3.0.1`。

**引入方式：**
```html
<!-- 全量引入，包含页面翻译和段落对照插件 -->
<script src="https://g.alicdn.com/code/npm/@alife/translate-js-sdk/3.0.1/index.js"></script>
```

**初始化示例：**
SDK 提供 `pageTranslate`（直接替换原文）和 `paragraphTranslate`（原文后追加译文）两种模式。开发者需配置 `getToken` 回调函数以获取签名令牌。

更多接入细节和代码示例请参考 [网页翻译JSSDK](../../raw/_short/web-page-translation-jssdk-cac3f9a77c769dc2.md)。

## 限制与注意事项

> **注意**：
> 1. **内容滤网跳过**：为满足高保真需求，服务提供 `skipCsiCheck` 参数以跳过内容安全检测。此功能默认关闭，出于合规要求，需联系技术支持团队申请开通后方可使用。
> 2. **专家 Agent 白名单**：部分高级功能（如游戏、医学、法律等领域的专用 Agent）需在 `ext.agent` 参数中指定，使用前必须添加白名单。
> 3. **自签名复杂度**：若不使用官方 SDK 而选择自签名对接，由于 ROA 签名机制复杂，建议加入官方钉钉群（147535001692）获取指导，预计需花费约 5 个工作日调试。
> 4. **地域限制**：目前服务接入点主要位于华北2（北京），公网地址为 `anytrans.cn-beijing.aliyuncs.com`。

## 来源文档

- [官方应用-通义多模态翻译](../../raw/application-user-guide/agent-development/application-gallery/official-application-tongyi-translate.md) · [官网](https://help.aliyun.com/zh/model-studio/official-application-tongyi-translate)
- [API参考](../../raw/_short/tongyi-translate-api-reference-0e7806d97f5e8fcf.md) · [官网](https://help.aliyun.com/zh/model-studio/tongyi-translate-api-reference)
- [通义多模态翻译](../../raw/_short/official-application-tongyi-translate-overview-e3e195d3e7ef9e82.md) · [官网](https://help.aliyun.com/zh/model-studio/official-application-tongyi-translate-overview)
- [API概览](../../raw/_short/api-anytrans-2025-07-07-overview-0aa291e65267a9da.md) · [官网](https://help.aliyun.com/zh/model-studio/api-anytrans-2025-07-07-overview)
- [授权信息](../../raw/_short/api-anytrans-2025-07-07-ram-a3d4eaf3867b8979.md) · [官网](https://help.aliyun.com/zh/model-studio/api-anytrans-2025-07-07-ram)
- [服务接入点](../../raw/_short/api-anytrans-2025-07-07-endpoint-3a57f46f4ebb423b.md) · [官网](https://help.aliyun.com/zh/model-studio/api-anytrans-2025-07-07-endpoint)
- [API目录](../../raw/_short/api-anytrans-2025-07-07-dir-e66899901ae74a00.md) · [官网](https://help.aliyun.com/zh/model-studio/api-anytrans-2025-07-07-dir)
- [文本翻译](../../raw/_short/api-anytrans-2025-07-07-dir-text-translation-b8899f7641ab05be.md) · [官网](https://help.aliyun.com/zh/model-studio/api-anytrans-2025-07-07-dir-text-translation)
- [TextTranslate](../../raw/_short/api-anytrans-2025-07-07-texttranslate-fa6808fa890d9f74.md) · [官网](https://help.aliyun.com/zh/model-studio/api-anytrans-2025-07-07-texttranslate)
- [BatchTranslate - 批量文本翻译](../../raw/_short/api-anytrans-2025-07-07-batchtranslate-03c43974e055a8f8.md) · [官网](https://help.aliyun.com/zh/model-studio/api-anytrans-2025-07-07-batchtranslate)
- [SubmitLongTextTranslateTask - 提交长文本翻译任务](../../raw/_short/api-anytrans-2025-07-07-submitlongtexttranslatet-795a585074f441ae.md) · [官网](https://help.aliyun.com/zh/model-studio/api-anytrans-2025-07-07-submitlongtexttranslatetask)
- [SubmitHtmlTranslateTask - 提交html翻译任务](../../raw/_short/api-anytrans-2025-07-07-submithtmltranslatetask-bb68adf11840baff.md) · [官网](https://help.aliyun.com/zh/model-studio/api-anytrans-2025-07-07-submithtmltranslatetask)
- [GetLongTextTranslateTask - 获取长文本翻译任务结果](../../raw/_short/api-anytrans-2025-07-07-getlongtexttranslatetask-8e14e37a1ab68111.md) · [官网](https://help.aliyun.com/zh/model-studio/api-anytrans-2025-07-07-getlongtexttranslatetask)
- [GetHtmlTranslateTask - 获取html翻译任务结果](../../raw/_short/api-anytrans-2025-07-07-gethtmltranslatetask-b9a09e71d9742b5d.md) · [官网](https://help.aliyun.com/zh/model-studio/api-anytrans-2025-07-07-gethtmltranslatetask)
- [TermEdit - 术语库编辑](../../raw/_short/api-anytrans-2025-07-07-termedit-f58215262b3fcb7e.md) · [官网](https://help.aliyun.com/zh/model-studio/api-anytrans-2025-07-07-termedit)
- [TermQuery - 术语库查询](../../raw/_short/api-anytrans-2025-07-07-termquery-31434acdcc11b5ec.md) · [官网](https://help.aliyun.com/zh/model-studio/api-anytrans-2025-07-07-termquery)
- [图片翻译](../../raw/_short/api-anytrans-2025-07-07-dir-image-translation-d242dec0c8032d3d.md) · [官网](https://help.aliyun.com/zh/model-studio/api-anytrans-2025-07-07-dir-image-translation)
- [GetImageTranslateTask - 获取图片翻译任务结果](../../raw/_short/api-anytrans-2025-07-07-getimagetranslatetask-bc96c532ed8dd316.md) · [官网](https://help.aliyun.com/zh/model-studio/api-anytrans-2025-07-07-getimagetranslatetask)
- [SubmitImageTranslateTask - 提交图片翻译任务](../../raw/_short/api-anytrans-2025-07-07-submitimagetranslatetask-1c449f349196ab98.md) · [官网](https://help.aliyun.com/zh/model-studio/api-anytrans-2025-07-07-submitimagetranslatetask)
- [文档翻译](../../raw/_short/api-anytrans-2025-07-07-dir-document-translation-a0ff7fedecaebdd0.md) · [官网](https://help.aliyun.com/zh/model-studio/api-anytrans-2025-07-07-dir-document-translation)
- [SubmitDocTranslateTask - 文档翻译任务提交](../../raw/_short/api-anytrans-2025-07-07-submitdoctranslatetask-5bae9cea9c11fbac.md) · [官网](https://help.aliyun.com/zh/model-studio/api-anytrans-2025-07-07-submitdoctranslatetask)
- [GetDocTranslateTask - 文档翻译结果获取](../../raw/_short/api-anytrans-2025-07-07-getdoctranslatetask-6304223b6828fd12.md) · [官网](https://help.aliyun.com/zh/model-studio/api-anytrans-2025-07-07-getdoctranslatetask)
- [版本说明](../../raw/_short/api-anytrans-2025-07-07-changeset-db5500e8dc4770fc.md) · [官网](https://help.aliyun.com/zh/model-studio/api-anytrans-2025-07-07-changeset)
- [网页翻译JSSDK](../../raw/_short/web-page-translation-jssdk-cac3f9a77c769dc2.md) · [官网](https://help.aliyun.com/zh/model-studio/web-page-translation-jssdk)


