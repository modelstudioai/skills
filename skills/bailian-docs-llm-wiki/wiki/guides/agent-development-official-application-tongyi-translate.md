# agent development official application tongyi translate

通义多模态翻译是百炼平台提供的官方应用，基于通义翻译大模型，支持文本、图片、网页及文档的多语言翻译。该服务提供术语干预、敏感词过滤、格式还原等定制能力，旨在满足跨境电商、本地化运营等场景下的高精度与高可控性需求。开发者可通过 OpenAPI 或 JSSDK 快速接入，实现从实时交互到批量异步处理的全链路翻译能力。

## 核心功能与支持模型

通义多模态翻译主要包含四大类接口，每类接口根据性能与效果需求提供不同的模型选项：

### 1. 文本翻译
支持单次、批量、HTML 结构化内容及长文本翻译。
*   **轻量版 (flash)**：响应速度快，适用于对延迟敏感的实时场景。
*   **专业版 (plus)**：多语言效果均衡，能更好地理解复杂语境和长篇章内容。
*   **特色能力**：HTML 翻译接口能较好地保留标签信息；长文本翻译采用异步机制，无窗口长度限制。

### 2. 图片翻译
输入图片 URL，返回文字坐标信息及多语言译文。
*   **轻量版 (flash)**：耗时低，仅支持中英互译，适合实时预览。
*   **通用版 (general)**：高精度，支持中、英、日、韩、法、西、葡等 11 个语种，建议优先使用以保证结构复杂图片的翻译效果。
*   **批量能力**：支持单次调用获取多种语言的翻译结果，提升高并发下的调用效率。

### 3. 文档翻译
支持 DOCX、PDF、PPTX、Markdown 等多格式文件翻译，高度还原文档格式，并支持 PDF 内图片翻译。
*   **模型选项**：同样提供 `mt-flash`（高性价比）和 `mt-plus`（精准理解复杂结构）两个版本。

### 4. 网页翻译 SDK
提供 JSSDK 插件，支持网页全文内容实时翻译，无需解析网页源码即可“即插即用”。详见 [网页翻译JSSDK](../../raw/_short/web-page-translation-jssdk-cac3f9a77c769dc2.md)。

## 关键参数与定制能力

为了提升译文在特定业务场景下的准确性，API 提供了丰富的扩展参数（`ext` 对象及相关字段）：

| 参数名 | 类型 | 说明 |
| :--- | :--- | :--- |
| `scene` | string | 指定模型版本。文本/文档翻译可选 `mt-flash` 或 `mt-plus`；图片翻译可选 `flash` 或 `general`。 |
| `terminologies` | array | 术语库干预。传入源文本 (`src`) 和目标译文 (`tgt`) 对，强制模型按指定术语翻译。 |
| `sensitives` | array | 敏感词定义。传入待过滤或替换的敏感词列表。 |
| `domainHint` | string | 领域风格提示。通过自然语言描述（如 "academic style"）引导模型调整翻译语气和用词。 |
| `examples` | array | Few-shot 示例。提供源文案和目标文案对，帮助模型学习特定的翻译模式。 |
| `skipCsiCheck` | boolean | **注意**：默认关闭。若需跳过内容安全滤网以满足高保真需求，需联系技术支持单独开通权限。 |

此外，针对文本翻译还提供了独立的术语库管理接口 `TermEdit` 和 `TermQuery`，支持按用户 ID (`bizUserId`) 和业务类型 (`bizType`) 隔离术语配置，详见 [TextTranslate](../../raw/_short/api-anytrans-2025-07-07-texttranslate-fa6808fa890d9f74.md) 相关文档。

## 使用方式与接入指南

### 前置准备
1.  **服务开通**：前往百炼控制台或阿里云购买页完成服务开通。
2.  **身份认证**：获取 AccessKey，并建议使用 RAM 用户而非主账号进行 API 调用，遵循最小权限原则。RAM 授权代码为 `anytrans`，具体操作见 [授权信息](../../raw/_short/api-anytrans-2025-07-07-ram-a3d4eaf3867b8979.md)。

### API 调用流程
本产品采用 ROA 签名风格，推荐直接使用阿里云预置 SDK。

#### 同步接口（文本/图片部分场景）
直接发送 POST 请求获取结果。例如文本翻译：
```http
POST /anytrans/translate/text HTTP/1.1
Host: anytrans.cn-beijing.aliyuncs.com
Content-Type: application/json

{
  "workspaceId": "llm-xxxx",
  "sourceLanguage": "zh",
  "targetLanguage": "en",
  "text": "今天天气怎么样",
  "scene": "mt-flash"
}
```

#### 异步接口（长文本/HTML/文档/图片任务）
对于耗时较长的任务，采用“提交-轮询”模式：
1.  **提交任务**：调用 `SubmitLongTextTranslateTask`、`SubmitHtmlTranslateTask`、`SubmitDocTranslateTask` 或 `SubmitImageTranslateTask`，获取 `taskId`。
2.  **查询结果**：使用 `taskId` 调用对应的 `Get...Task` 接口（如 `GetLongTextTranslateTask`），直到状态变为 `translated` 或获取到最终数据。

> **注意**：不同接口的必填参数略有差异。例如，`SubmitImageTranslateTask` 要求 `targetLanguage` 为数组以支持多语种批量输出，而 `TextTranslate` 通常为字符串。请严格参照各接口的 [API目录](../../raw/_short/api-anytrans-2025-07-07-dir-e66899901ae74a00.md) 定义。

### 网页端接入 (JSSDK)
通过 CDN 引入 SDK 脚本，初始化时需提供签名 Token 获取函数。支持两种模式：
*   `pageTranslate`：直接替换页面文本。
*   `paragraphTranslate`：在原文后追加译文，形成对照阅读体验。

## 限制与注意事项

1.  **地域限制**：目前服务接入点主要位于华北2（北京），公网地址为 `anytrans.cn-beijing.aliyuncs.com`。
2.  **计费模式**：
    *   文本/文档翻译按 Token 计费，区分输入/输出单价。
    *   图片翻译按张数计费。
    *   具体单价请参考产品简介中的计量计费表格。
3.  **版本变更**：API 处于持续迭代中，近期（2026年）多个接口（如 `BatchTranslate`, `SubmitDocTranslateTask`）发生了错误码和返回结构的变更。集成前请务必查阅最新的 [版本说明](../../raw/_short/api-anytrans-2025-07-07-changeset-db5500e8dc4770fc.md)，确保客户端逻辑兼容最新 Schema。
4.  **安全合规**：默认开启内容安全检测。若业务涉及特殊词汇导致误拦截，需申请 `skipCsiCheck` 权限，但这可能带来合规风险，请谨慎评估。

## 来源文档

- [官方应用-通义多模态翻译](../../raw/application-user-guide/agent-development/application-gallery/official-application-tongyi-translate.md) · [官网](https://help.aliyun.com/zh/model-studio/official-application-tongyi-translate)
- [通义多模态翻译](../../raw/_short/official-application-tongyi-translate-overview-e3e195d3e7ef9e82.md) · [官网](https://help.aliyun.com/zh/model-studio/official-application-tongyi-translate-overview)
- [API参考](../../raw/_short/tongyi-translate-api-reference-0e7806d97f5e8fcf.md) · [官网](https://help.aliyun.com/zh/model-studio/tongyi-translate-api-reference)
- [API概览](../../raw/_short/api-anytrans-2025-07-07-overview-0aa291e65267a9da.md) · [官网](https://help.aliyun.com/zh/model-studio/api-anytrans-2025-07-07-overview)
- [服务接入点](../../raw/_short/api-anytrans-2025-07-07-endpoint-3a57f46f4ebb423b.md) · [官网](https://help.aliyun.com/zh/model-studio/api-anytrans-2025-07-07-endpoint)
- [授权信息](../../raw/_short/api-anytrans-2025-07-07-ram-a3d4eaf3867b8979.md) · [官网](https://help.aliyun.com/zh/model-studio/api-anytrans-2025-07-07-ram)
- [API目录](../../raw/_short/api-anytrans-2025-07-07-dir-e66899901ae74a00.md) · [官网](https://help.aliyun.com/zh/model-studio/api-anytrans-2025-07-07-dir)
- [TextTranslate](../../raw/_short/api-anytrans-2025-07-07-texttranslate-fa6808fa890d9f74.md) · [官网](https://help.aliyun.com/zh/model-studio/api-anytrans-2025-07-07-texttranslate)
- [文本翻译](../../raw/_short/api-anytrans-2025-07-07-dir-text-translation-b8899f7641ab05be.md) · [官网](https://help.aliyun.com/zh/model-studio/api-anytrans-2025-07-07-dir-text-translation)
- [SubmitLongTextTranslateTask - 提交长文本翻译任务](../../raw/_short/api-anytrans-2025-07-07-submitlongtexttranslatet-795a585074f441ae.md) · [官网](https://help.aliyun.com/zh/model-studio/api-anytrans-2025-07-07-submitlongtexttranslatetask)
- [BatchTranslate - 批量文本翻译](../../raw/_short/api-anytrans-2025-07-07-batchtranslate-03c43974e055a8f8.md) · [官网](https://help.aliyun.com/zh/model-studio/api-anytrans-2025-07-07-batchtranslate)
- [SubmitHtmlTranslateTask - 提交html翻译任务](../../raw/_short/api-anytrans-2025-07-07-submithtmltranslatetask-bb68adf11840baff.md) · [官网](https://help.aliyun.com/zh/model-studio/api-anytrans-2025-07-07-submithtmltranslatetask)
- [GetLongTextTranslateTask - 获取长文本翻译任务结果](../../raw/_short/api-anytrans-2025-07-07-getlongtexttranslatetask-8e14e37a1ab68111.md) · [官网](https://help.aliyun.com/zh/model-studio/api-anytrans-2025-07-07-getlongtexttranslatetask)
- [GetHtmlTranslateTask - 获取html翻译任务结果](../../raw/_short/api-anytrans-2025-07-07-gethtmltranslatetask-b9a09e71d9742b5d.md) · [官网](https://help.aliyun.com/zh/model-studio/api-anytrans-2025-07-07-gethtmltranslatetask)
- [TermEdit - 术语库编辑](../../raw/_short/api-anytrans-2025-07-07-termedit-f58215262b3fcb7e.md) · [官网](https://help.aliyun.com/zh/model-studio/api-anytrans-2025-07-07-termedit)
- [TermQuery - 术语库查询](../../raw/_short/api-anytrans-2025-07-07-termquery-31434acdcc11b5ec.md) · [官网](https://help.aliyun.com/zh/model-studio/api-anytrans-2025-07-07-termquery)
- [GetImageTranslateTask - 获取图片翻译任务结果](../../raw/_short/api-anytrans-2025-07-07-getimagetranslatetask-bc96c532ed8dd316.md) · [官网](https://help.aliyun.com/zh/model-studio/api-anytrans-2025-07-07-getimagetranslatetask)
- [图片翻译](../../raw/_short/api-anytrans-2025-07-07-dir-image-translation-d242dec0c8032d3d.md) · [官网](https://help.aliyun.com/zh/model-studio/api-anytrans-2025-07-07-dir-image-translation)
- [SubmitImageTranslateTask - 提交图片翻译任务](../../raw/_short/api-anytrans-2025-07-07-submitimagetranslatetask-1c449f349196ab98.md) · [官网](https://help.aliyun.com/zh/model-studio/api-anytrans-2025-07-07-submitimagetranslatetask)
- [文档翻译](../../raw/_short/api-anytrans-2025-07-07-dir-document-translation-a0ff7fedecaebdd0.md) · [官网](https://help.aliyun.com/zh/model-studio/api-anytrans-2025-07-07-dir-document-translation)
- [SubmitDocTranslateTask - 文档翻译任务提交](../../raw/_short/api-anytrans-2025-07-07-submitdoctranslatetask-5bae9cea9c11fbac.md) · [官网](https://help.aliyun.com/zh/model-studio/api-anytrans-2025-07-07-submitdoctranslatetask)
- [版本说明](../../raw/_short/api-anytrans-2025-07-07-changeset-db5500e8dc4770fc.md) · [官网](https://help.aliyun.com/zh/model-studio/api-anytrans-2025-07-07-changeset)
- [网页翻译JSSDK](../../raw/_short/web-page-translation-jssdk-cac3f9a77c769dc2.md) · [官网](https://help.aliyun.com/zh/model-studio/web-page-translation-jssdk)
- [GetDocTranslateTask - 文档翻译结果获取](../../raw/_short/api-anytrans-2025-07-07-getdoctranslatetask-6304223b6828fd12.md) · [官网](https://help.aliyun.com/zh/model-studio/api-anytrans-2025-07-07-getdoctranslatetask)


