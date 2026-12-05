# agent development official application tongyi translate

通义多模态翻译是百炼平台提供的官方应用，基于通义翻译大模型，支持文本、图片、网页和文档的多语言翻译。开发者可通过 OpenAPI（产品代码 `AnyTrans/2025-07-07`）或网页翻译 JSSDK 接入，并利用术语干预、敏感词过滤、领域风格提示等能力定制翻译效果。

## 功能与模型选项

根据 [通义多模态翻译](../../raw/_short/official-application-tongyi-translate-overview-e3e195d3e7ef9e82.md) 的产品介绍，当前提供四类翻译能力：

| 能力 | 接口形式 | 模型选项（`scene`） | 说明 |
|------|----------|---------------------|------|
| **文本翻译** | 同步单次 / 批量；异步长文本 / HTML | `mt-flash`（轻量版）、`mt-plus`（专业版） | flash 响应快；plus 多语言效果均衡，复杂内容理解更好 |
| **图片翻译** | 异步提交 + 轮询 | `flash`（轻量版）、`general`（通用版） | flash 仅支持中英互译；general 支持 11 语种，建议优先使用 |
| **文档翻译** | 异步提交 + 轮询 | `mt-flash`、`mt-plus` | 支持 DOCX/DOC/TXT/XLSX/PPTX/PDF/DITA/MARKDOWN，高度还原格式 |
| **网页翻译 SDK** | 前端 JSSDK | 无模型选项 | 即插即用，支持懒加载、动态内容翻译 |

> **注意**：图片翻译的 `scene` 枚举值为 `flash` / `general`，与文本/文档翻译的 `mt-flash` / `mt-plus` 命名不同，请勿混用。参见 [SubmitImageTranslateTask](../../raw/_short/api-anytrans-2025-07-07-submitimagetranslatetask-1c449f349196ab98.md)。

## API 总览

所有接口采用 ROA 签名风格，HTTP 方法均为 `POST`。完整接口列表见 [API概览](../../raw/_short/api-anytrans-2025-07-07-overview-0aa291e65267a9da.md)。

### 文本翻译接口

| API | 路径 | 模式 |
|-----|------|------|
| TextTranslate | `/anytrans/translate/text` | 同步 |
| BatchTranslate | `/anytrans/translate/batch` | 同步 |
| SubmitLongTextTranslateTask | `/anytrans/translate/longText/submit` | 异步提交 |
| GetLongTextTranslateTask | `/anytrans/translate/longText/get` | 异步查询 |
| SubmitHtmlTranslateTask | `/anytrans/translate/html/submit` | 异步提交 |
| GetHtmlTranslateTask | `/anytrans/translate/html/get` | 异步查询 |
| TermEdit | `/anytrans/translate/intervene/edit` | 术语库管理 |
| TermQuery | `/anytrans/translate/intervene/query` | 术语库查询 |

### 图片翻译接口

| API | 路径 |
|-----|------|
| SubmitImageTranslateTask | `/anytrans/translate/image/submit` |
| GetImageTranslateTask | `/anytrans/translate/image/get` |

### 文档翻译接口

| API | 路径 |
|-----|------|
| SubmitDocTranslateTask | `/anytrans/translate/doc/submit` |
| GetDocTranslateTask | `/anytrans/translate/doc/get` |

## 关键参数

以 [TextTranslate](../../raw/_short/api-anytrans-2025-07-07-texttranslate-fa6808fa890d9f74.md) 为例，核心请求参数如下：

| 参数 | 类型 | 必填 | 说明 |
|------|------|------|------|
| `workspaceId` | string | 是 | 百炼业务空间 ID |
| `sourceLanguage` | string | 是 | 源语种代码，如 `zh`、`en` |
| `targetLanguage` | string | 是 | 目标语种代码 |
| `text` | string | 是 | 待翻译文本（图片/文档接口传 URL） |
| `scene` | string | 否 | 模型选择，默认 `mt-flash` |
| `format` | string | 否 | 文本格式，如 `text` |
| `ext` | object | 否 | 扩展控制参数（见下文） |

### ext 扩展参数

`ext` 对象支持以下字段，用于精细控制翻译行为：

- **`terminologies`**（array\<object\>）：术语干预列表，每项包含 `src`（源文本）和 `tgt`（指定译文）。
- **`sensitives`**（array\<string\>）：敏感词列表，匹配的词汇将被过滤。
- **`examples`**（array\<object\>）：翻译示例对（`src` / `tgt`），引导模型输出风格。
- **`domainHint`**（string）：英文自然语言描述，指示翻译的领域风格。例如 `"This text comes from a rigorous academic paper."`。
- **`agent`**（string）：专家 Agent，需白名单开通。可选值包括 `game`、`medical`、`legal`、`ecom`、`music` 等。
- **`paramMap`**（object）：通过 `bizUserId` 和 `bizType` 实现按用户/场景隔离的术语干预。

### 文档翻译特有参数

[SubmitDocTranslateTask](../../raw/_short/api-anytrans-2025-07-07-submitdoctranslatetask-5bae9cea9c11fbac.md) 在 `ext.config` 中额外支持：

- **`skipImgTrans`**（boolean）：是否跳过 PDF 内图片翻译，默认 `false`。
- **`isBilingual`**（boolean）：是否双语对照输出，默认 `false`。

### 图片翻译返回结构

图片翻译结果包含文字块坐标（`boundingBoxes`）、置信度、文字方向、表格信息等，适用于需要精确定位原文位置的场景（如图片贴字）。详见 [GetImageTranslateTask](../../raw/_short/api-anytrans-2025-07-07-getimagetranslatetask-bc96c532ed8dd316.md)。

## 使用方式

### 1. 服务开通

前往[服务开通页面](https://common-buy.aliyun.com/?commodityCode=sfm_TongyiTranslate_public_cn)或百炼控制台应用卡片页完成开通。

### 2. 身份认证

- 创建 RAM 用户并获取 AccessKey，RAM 代码为 `anytrans`，授权粒度为操作级。
- 建议遵循最小权限原则，仅授予所需 API 的 Action 权限。
- 阿里云已提供多语言预置 SDK，可在 [OpenAPI Explorer](https://api.aliyun.com/api-tools/sdk/AnyTrans?version=2025-07-07) 下载。

### 3. 服务接入点

| 地域 | 公网地址 | VPC 地址 |
|------|----------|----------|
| 华北2（北京） | `anytrans.cn-beijing.aliyuncs.com` | `anytrans-vpc.cn-beijing.aliyuncs.com` |

### 4. 异步任务调用流程

长文本、HTML、图片和文档翻译均为异步接口：

1. 调用 `Submit*` 接口提交任务，获取 `taskId`。
2. 轮询对应的 `Get*` 接口，传入 `taskId` 查询结果。
3. 文档翻译通过 `status` 字段判断状态（`translating` / `translated`），完成后从 `translateFileUrl` 下载译文文件。

### 5. 网页翻译 JSSDK

当前版本 `3.0.1`，通过 CDN 引入：

```html
<script src="https://g.alicdn.com/code/npm/@alife/translate-js-sdk/3.0.1/index.js"></script>
```

支持两种模式：
- **`pageTranslate`**：直接替换页面原文为译文（单语展示）。
- **`paragraphTranslate`**：在原文后插入译文（双语对照）。

也可按需拆包引入 `core.js` + `page.js` / `paragraph.js`。全局对象为 `window.AliTranslate`。详细用法见 [网页翻译JSSDK](../../raw/_short/web-page-translation-jssdk-cac3f9a77c769dc2.md)。

## 计量计费

| 接口类型 | 模型 | 输入单价 | 输出单价 |
|----------|------|----------|----------|
| 文本翻译 | mt-flash | 0.0008 元/千 tokens | 0.0024 元/千 tokens |
| 文本翻译 | mt-plus | 0.012 元/千 tokens | 0.036 元/千 tokens |
| 图片翻译 | flash | 0.02 元/张 | — |
| 图片翻译 | general | 0.0025 元/张 | — |

> **注意**：图片翻译 flash 版单价（0.02 元/张）高于 general 版（0.0025 元/张），但 flash 仅支持中英互译且精度较低。除非有明确的低延迟需求，建议使用 general 版。

## 限制与注意事项

1. **内容安全滤网**：默认启用内容安全检查。如需跳过（`skipCsiCheck`），须联系技术支持团队申请开通，审批通过后单独开启。
2. **专家 Agent 白名单**：`ext.agent` 参数（如 `game`、`medical`、`legal` 等）需提前申请白名单才能使用。
3. **图片翻译 flash 语种限制**：flash 版仅支持中英互译；需要其他语种请使用 general 版。
4. **自签名复杂度**：如需自签名对接 API，预计耗时约 5 个工作日，建议优先使用官方 SDK 或联系钉钉服务群（147535001692）获取指导。
5. **API 版本变更**：根据 [版本说明](../../raw/_short/api-anytrans-2025-07-07-changeset-db5500e8dc4770fc.md)，多个接口的错误码和返回结构在近期有过变更，集成时请关注最新文档。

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
- [BatchTranslate - 批量文本翻译](../../raw/_short/api-anytrans-2025-07-07-batchtranslate-03c43974e055a8f8.md) · [官网](https://help.aliyun.com/zh/model-studio/api-anytrans-2025-07-07-batchtranslate)
- [SubmitHtmlTranslateTask - 提交html翻译任务](../../raw/_short/api-anytrans-2025-07-07-submithtmltranslatetask-bb68adf11840baff.md) · [官网](https://help.aliyun.com/zh/model-studio/api-anytrans-2025-07-07-submithtmltranslatetask)
- [GetLongTextTranslateTask - 获取长文本翻译任务结果](../../raw/_short/api-anytrans-2025-07-07-getlongtexttranslatetask-8e14e37a1ab68111.md) · [官网](https://help.aliyun.com/zh/model-studio/api-anytrans-2025-07-07-getlongtexttranslatetask)
- [SubmitLongTextTranslateTask - 提交长文本翻译任务](../../raw/_short/api-anytrans-2025-07-07-submitlongtexttranslatet-795a585074f441ae.md) · [官网](https://help.aliyun.com/zh/model-studio/api-anytrans-2025-07-07-submitlongtexttranslatetask)
- [GetHtmlTranslateTask - 获取html翻译任务结果](../../raw/_short/api-anytrans-2025-07-07-gethtmltranslatetask-b9a09e71d9742b5d.md) · [官网](https://help.aliyun.com/zh/model-studio/api-anytrans-2025-07-07-gethtmltranslatetask)
- [TermEdit - 术语库编辑](../../raw/_short/api-anytrans-2025-07-07-termedit-f58215262b3fcb7e.md) · [官网](https://help.aliyun.com/zh/model-studio/api-anytrans-2025-07-07-termedit)
- [TermQuery - 术语库查询](../../raw/_short/api-anytrans-2025-07-07-termquery-31434acdcc11b5ec.md) · [官网](https://help.aliyun.com/zh/model-studio/api-anytrans-2025-07-07-termquery)
- [图片翻译](../../raw/_short/api-anytrans-2025-07-07-dir-image-translation-d242dec0c8032d3d.md) · [官网](https://help.aliyun.com/zh/model-studio/api-anytrans-2025-07-07-dir-image-translation)
- [SubmitImageTranslateTask - 提交图片翻译任务](../../raw/_short/api-anytrans-2025-07-07-submitimagetranslatetask-1c449f349196ab98.md) · [官网](https://help.aliyun.com/zh/model-studio/api-anytrans-2025-07-07-submitimagetranslatetask)
- [GetImageTranslateTask - 获取图片翻译任务结果](../../raw/_short/api-anytrans-2025-07-07-getimagetranslatetask-bc96c532ed8dd316.md) · [官网](https://help.aliyun.com/zh/model-studio/api-anytrans-2025-07-07-getimagetranslatetask)
- [文档翻译](../../raw/_short/api-anytrans-2025-07-07-dir-document-translation-a0ff7fedecaebdd0.md) · [官网](https://help.aliyun.com/zh/model-studio/api-anytrans-2025-07-07-dir-document-translation)
- [SubmitDocTranslateTask - 文档翻译任务提交](../../raw/_short/api-anytrans-2025-07-07-submitdoctranslatetask-5bae9cea9c11fbac.md) · [官网](https://help.aliyun.com/zh/model-studio/api-anytrans-2025-07-07-submitdoctranslatetask)
- [GetDocTranslateTask - 文档翻译结果获取](../../raw/_short/api-anytrans-2025-07-07-getdoctranslatetask-6304223b6828fd12.md) · [官网](https://help.aliyun.com/zh/model-studio/api-anytrans-2025-07-07-getdoctranslatetask)
- [网页翻译JSSDK](../../raw/_short/web-page-translation-jssdk-cac3f9a77c769dc2.md) · [官网](https://help.aliyun.com/zh/model-studio/web-page-translation-jssdk)
- [版本说明](../../raw/_short/api-anytrans-2025-07-07-changeset-db5500e8dc4770fc.md) · [官网](https://help.aliyun.com/zh/model-studio/api-anytrans-2025-07-07-changeset)


