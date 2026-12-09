# agent development official application tongyi translate

通义多模态翻译是百炼平台提供的官方应用，基于通义翻译大模型，支持文本、图片、网页和文档的多语言翻译。开发者可通过 OpenAPI（产品代码 `AnyTrans/2025-07-07`）或网页翻译 JS SDK 接入，并利用术语干预、敏感词过滤、领域风格提示等能力定制译文输出。

## 产品能力与模型选项

根据 [通义多模态翻译](../../raw/_short/official-application-tongyi-translate-overview-e3e195d3e7ef9e82.md) 的产品介绍，该应用包含四类接口：

| 产品类型 | 功能说明 | 模型选项（`scene` 参数值） |
|---------|---------|--------------------------|
| **文本翻译 API** | 单次翻译、批量翻译、HTML 翻译（异步）、长文本翻译（异步，无窗口长度限制） | `mt-flash`（轻量版）、`mt-plus`（专业版） |
| **图片翻译 API** | 提取图片文字坐标并翻译，支持单次调用获取多语种结果 | `flash`（轻量版，仅中英互译）、`general`（通用版，支持 11 语种） |
| **文档翻译 API** | 支持 DOCX/DOC/TXT/XLSX/PPTX/PDF/DITA/MARKDOWN 格式，高度还原文档排版 | `mt-flash`（轻量版）、`mt-plus`（专业版） |
| **网页翻译 JS SDK** | 前端插件，即插即用实现网页全文实时翻译 | 暂无模型选项 |

> **注意**：图片翻译的 `scene` 枚举值为 `flash` / `general`，与文本/文档翻译的 `mt-flash` / `mt-plus` 命名不同，接入时需注意区分。参见 [SubmitImageTranslateTask - 提交图片翻译任务](../../raw/_short/api-anytrans-2025-07-07-submitimagetranslatetask-1c449f349196ab98.md)。

## API 接入基础

### 服务接入点

当前仅提供华北2（北京）区域：

| 地域 | 公网地址 | VPC 地址 |
|------|---------|---------|
| cn-beijing | `anytrans.cn-beijing.aliyuncs.com` | `anytrans-vpc.cn-beijing.aliyuncs.com` |

### 认证与签名

API 采用 ROA 签名风格，需使用阿里云 AccessKey 进行身份认证。建议创建 RAM 用户并按最小权限原则配置策略，RAM 代码为 `anytrans`，授权粒度为操作级。官方已封装多语言 SDK，可直接下载使用；自签名对接复杂度较高，建议通过钉钉群（147535001692）获取技术支持。

### 前置准备

使用前需在[百炼应用卡片页面](https://bailian.console.aliyun.com/?tab=app#/app/app-market/mt)完成服务开通，并获取业务空间 ID（`workspaceId`）。

## 核心 API 一览

完整接口列表见 [API概览](../../raw/_short/api-anytrans-2025-07-07-overview-0aa291e65267a9da.md)。

### 文本翻译

| API | 路径 | 模式 | 说明 |
|-----|------|------|------|
| TextTranslate | `POST /anytrans/translate/text` | 同步 | 单条文本翻译 |
| BatchTranslate | `POST /anytrans/translate/batch` | 同步 | 批量文本翻译，`text` 为 key-value 对象 |
| SubmitLongTextTranslateTask | `POST /anytrans/translate/longText/submit` | 异步提交 | 长文本翻译，无长度限制 |
| GetLongTextTranslateTask | `POST /anytrans/translate/longText/get` | 异步查询 | 通过 `taskId` 获取结果 |
| SubmitHtmlTranslateTask | `POST /anytrans/translate/html/submit` | 异步提交 | HTML 内容翻译，保留标签结构 |
| GetHtmlTranslateTask | `POST /anytrans/translate/html/get` | 异步查询 | 通过 `taskId` 获取结果 |
| TermEdit | `POST /anytrans/translate/intervene/edit` | 同步 | 术语库增删改（ADD/DELETE/MODIFY） |
| TermQuery | `POST /anytrans/translate/intervene/query` | 同步 | 查询匹配的术语干预条目 |

### 图片翻译

| API | 路径 | 说明 |
|-----|------|------|
| SubmitImageTranslateTask | `POST /anytrans/translate/image/submit` | 提交图片 URL，`targetLanguage` 为数组，支持多目标语言 |
| GetImageTranslateTask | `POST /anytrans/translate/image/get` | 返回文字块坐标（boundingBoxes）、置信度、表格结构及多语种译文 |

### 文档翻译

| API | 路径 | 说明 |
|-----|------|------|
| SubmitDocTranslateTask | `POST /anytrans/translate/doc/submit` | 提交文件 URL，支持 `skipImgTrans`（跳过 PDF 图片翻译）和 `isBilingual`（双语对照输出） |
| GetDocTranslateTask | `POST /anytrans/translate/doc/get` | 返回翻译状态（`translating`/`translated`）、字符数、页数及结果文件 URL |

## 关键参数说明

### 公共必填参数

所有接口均需传入 `workspaceId`（百炼业务空间 ID）。文本类接口还需 `sourceLanguage` 和 `targetLanguage`（语种代码如 `zh`、`en`、`ja`）。

### 扩展参数（`ext` 对象）

文本和图片翻译接口支持以下扩展能力：

- **`terminologies`**：术语干预列表，每项包含 `src`（源文本）和 `tgt`（指定译文），强制模型按术语表输出。
- **`sensitives`**：敏感词数组，命中的词将被过滤。
- **`examples`**：翻译示例对（`src`/`tgt`），用于 few-shot 引导翻译风格。
- **`domainHint`**：英文自然语言描述，指示翻译的领域风格（如学术、电商等）。
- **`paramMap`**：业务隔离参数，通过 `bizUserId` 和 `bizType` 实现按用户/场景隔离术语干预。

### 专家 Agent（`agent` 参数）

TextTranslate 接口支持 `agent` 字段选择领域专家模型，包括 `game`（游戏）、`medical`（医学）、`legal`（法律）、`ecom`（金融）、`music`（音乐）等。**使用前需申请白名单**。

### 文档翻译特有配置（`config` 对象）

- `skipImgTrans`（boolean）：是否跳过 PDF 内图片翻译，默认 `false`。
- `isBilingual`（boolean）：是否输出双语对照文档，默认 `false`。

## 网页翻译 JS SDK

根据 [网页翻译JSSDK](../../raw/_short/web-page-translation-jssdk-cac3f9a77c769dc2.md)，当前版本为 `3.0.1`，通过 CDN 引入：

```html
<script src="https://g.alicdn.com/code/npm/@alife/translate-js-sdk/3.0.1/index.js"></script>
```

全局对象为 `window.AliTranslate`，提供两种翻译模式：

- **`pageTranslate`**：直接替换页面原文为译文（单语展示）。
- **`paragraphTranslate`**：在原文后插入译文（双语对照阅读）。

支持懒加载（仅翻译可视区域）、动态 DOM 内容自动翻译、术语表与翻译记忆、翻译前后 hooks 等特性。也可按需拆包引入 `core.js` + `page.js` / `paragraph.js`。

接入时需提供 `getToken` 回调函数，由业务后端签发鉴权 token。

## 计量计费

| 接口类型 | 模型 | 输入单价 | 输出单价 |
|---------|------|---------|---------|
| 文本翻译 | mt-flash | 0.0008 元/千 tokens | 0.0024 元/千 tokens |
| 文本翻译 | mt-plus | 0.012 元/千 tokens | 0.036 元/千 tokens |
| 图片翻译 | flash | 0.02 元/张 | — |
| 图片翻译 | general | 0.0025 元/张 | — |

> **注意**：图片翻译通用版（general）单价低于轻量版（flash），但通用版精度更高、支持更多语种，官方建议优先使用通用版。

## 限制与注意事项

1. **内容安全滤网**：默认启用内容安全检查。如需跳过（`skipCsiCheck`），须联系技术支持团队提交申请，审批通过后单独开启。
2. **异步接口轮询**：长文本、HTML、图片、文档翻译均为异步模式，需先调用 Submit 接口获取 `taskId`，再轮询 Get 接口直到状态为完成。
3. **区域限制**：当前服务接入点仅覆盖华北2（北京），其他区域暂不可用。
4. **图片翻译语种差异**：轻量版（flash）仅支持中英互译；通用版（general）支持中、英、日、韩、法、西、葡等 11 个语种。
5. **专家 Agent 白名单**：`agent` 参数中的领域专家功能需提前申请开通，未授权时使用会报错。

## 来源文档

- [官方应用-通义多模态翻译](../../raw/application-user-guide/agent-development/application-gallery/official-application-tongyi-translate.md) · [官网](https://help.aliyun.com/zh/model-studio/official-application-tongyi-translate)
- [通义多模态翻译](../../raw/_short/official-application-tongyi-translate-overview-e3e195d3e7ef9e82.md) · [官网](https://help.aliyun.com/zh/model-studio/official-application-tongyi-translate-overview)
- [API概览](../../raw/_short/api-anytrans-2025-07-07-overview-0aa291e65267a9da.md) · [官网](https://help.aliyun.com/zh/model-studio/api-anytrans-2025-07-07-overview)
- [API参考](../../raw/_short/tongyi-translate-api-reference-0e7806d97f5e8fcf.md) · [官网](https://help.aliyun.com/zh/model-studio/tongyi-translate-api-reference)
- [授权信息](../../raw/_short/api-anytrans-2025-07-07-ram-a3d4eaf3867b8979.md) · [官网](https://help.aliyun.com/zh/model-studio/api-anytrans-2025-07-07-ram)
- [服务接入点](../../raw/_short/api-anytrans-2025-07-07-endpoint-3a57f46f4ebb423b.md) · [官网](https://help.aliyun.com/zh/model-studio/api-anytrans-2025-07-07-endpoint)
- [文本翻译](../../raw/_short/api-anytrans-2025-07-07-dir-text-translation-b8899f7641ab05be.md) · [官网](https://help.aliyun.com/zh/model-studio/api-anytrans-2025-07-07-dir-text-translation)
- [API目录](../../raw/_short/api-anytrans-2025-07-07-dir-e66899901ae74a00.md) · [官网](https://help.aliyun.com/zh/model-studio/api-anytrans-2025-07-07-dir)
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


