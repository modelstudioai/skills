# agent development official application tongyi translate

通义多模态翻译是百炼平台提供的官方应用，基于通义翻译大模型，支持文本、图片、网页和文档的多语言翻译。开发者可通过 OpenAPI（`AnyTrans/2025-07-07`）或网页翻译 JS SDK 接入，并利用术语干预、敏感词过滤、领域风格提示等能力定制译文输出。

## 产品能力与模型选项

根据 [通义多模态翻译](../../raw/_short/official-application-tongyi-translate-overview-e3e195d3e7ef9e82.md) 的产品介绍，该应用包含四类接口：

| 产品类型 | 功能说明 | 模型选项 |
|---------|---------|---------|
| **文本翻译 API** | 单次翻译、批量翻译、HTML 翻译（异步）、长文本翻译（异步，无窗口长度限制） | `mt-flash`（轻量版）、`mt-plus`（专业版） |
| **图片翻译 API** | 提取图片文字坐标并翻译，支持 11 个语种，可单次获取多语言结果 | `flash`（轻量版，仅中英互译）、`general`（通用版，推荐优先使用） |
| **文档翻译 API** | 支持 DOCX/DOC/TXT/XLSX/PPTX/PDF/DITA/MARKDOWN 格式，高度还原文档排版，支持 PDF 内图片翻译 | `mt-flash`（轻量版）、`mt-plus`（专业版） |
| **网页翻译 JS SDK** | 前端插件，即插即用实现网页全文实时翻译 | 暂不提供模型选项 |

> **注意**：图片翻译的模型枚举值与文本/文档翻译不同。文本和文档使用 `mt-flash` / `mt-plus`，而图片翻译使用 `flash` / `general`，开发时需注意区分。参见 [SubmitImageTranslateTask - 提交图片翻译任务](../../raw/_short/api-anytrans-2025-07-07-submitimagetranslatetask-1c449f349196ab98.md)。

## API 概览与接入方式

### 服务接入点

当前仅支持华北2（北京）地域：

| 接入类型 | 地址 |
|---------|------|
| 公网 | `anytrans.cn-beijing.aliyuncs.com` |
| VPC | `anytrans-vpc.cn-beijing.aliyuncs.com` |

### API 签名与 SDK

产品采用 ROA 签名风格，已提供多语言预置 SDK。建议使用 RAM 用户的 AccessKey 而非主账号密钥，遵循最小权限原则。RAM 代码为 `anytrans`，授权粒度为操作级。

### 核心 API 列表

根据 [API概览](../../raw/_short/api-anytrans-2025-07-07-overview-0aa291e65267a9da.md)，主要接口如下：

**文本翻译：**

| API | 路径 | 说明 |
|-----|------|------|
| `TextTranslate` | `POST /anytrans/translate/text` | 同步单次文本翻译 |
| `BatchTranslate` | `POST /anytrans/translate/batch` | 同步批量文本翻译 |
| `SubmitLongTextTranslateTask` | `POST /anytrans/translate/longText/submit` | 提交长文本翻译任务（异步） |
| `GetLongTextTranslateTask` | `POST /anytrans/translate/longText/get` | 获取长文本翻译结果 |
| `SubmitHtmlTranslateTask` | `POST /anytrans/translate/html/submit` | 提交 HTML 翻译任务（异步） |
| `GetHtmlTranslateTask` | `POST /anytrans/translate/html/get` | 获取 HTML 翻译结果 |
| `TermEdit` | `POST /anytrans/translate/intervene/edit` | 术语库增删改 |
| `TermQuery` | `POST /anytrans/translate/intervene/query` | 术语库查询 |

**图片翻译：**

| API | 路径 | 说明 |
|-----|------|------|
| `SubmitImageTranslateTask` | `POST /anytrans/translate/image/submit` | 提交图片翻译任务 |
| `GetImageTranslateTask` | `POST /anytrans/translate/image/get` | 获取图片翻译结果（含文字坐标） |

**文档翻译：**

| API | 路径 | 说明 |
|-----|------|------|
| `SubmitDocTranslateTask` | `POST /anytrans/translate/doc/submit` | 提交文档翻译任务 |
| `GetDocTranslateTask` | `POST /anytrans/translate/doc/get` | 获取文档翻译结果（返回译后文件 URL） |

## 关键参数说明

### 公共必填参数

所有接口均需传入 `workspaceId`（百炼业务空间 ID），大部分接口需要 `sourceLanguage` 和 `targetLanguage`（语种代码如 `zh`、`en`）。

### 文本翻译扩展参数（ext）

通过 `ext` 对象可实现精细化翻译控制：

- **`terminologies`**：术语对列表（`src` → `tgt`），强制指定特定词汇的译法
- **`sensitives`**：敏感词列表，命中的内容将被过滤
- **`domainHint`**：英文自然语言描述，指示翻译风格（如 `"This text comes from an academic paper..."`）
- **`examples`**：翻译示例对（`src` / `tgt`），作为 few-shot 引导
- **`paramMap`**：支持 `bizUserId` 和 `bizType` 字段，实现按用户/场景隔离的术语干预

### TextTranslate 专家 Agent

`TextTranslate` 接口支持 `agent` 参数（需白名单开通），可选值包括：`game`（游戏）、`medical`（医学）、`legal`（法律）、`ecom`（金融）、`music`（音乐）、`dongbei`（东北话）、`design`（设计师）等垂直领域专家模式。

### 文档翻译特有配置（config）

- **`skipImgTrans`**（boolean）：是否跳过 PDF 中图片的翻译，默认 `false`
- **`isBilingual`**（boolean）：译后文档是否双语对照展示，默认 `false`

### 图片翻译特殊说明

- `text` 字段传入图片 URL（非文本内容）
- `targetLanguage` 为数组类型，支持一次请求获取多语言翻译结果
- 返回结果包含 `boundingBoxes`（文字块四角坐标）、`confidence`（置信度）、`direction`（横/竖排）及表格结构信息

## 术语库管理

通过 [TermEdit - 术语库编辑](../../raw/_short/api-anytrans-2025-07-07-termedit-f58215262b3fcb7e.md) 和 `TermQuery` 接口，可持久化管理术语干预规则：

- **TermEdit**：支持 `ADD`（新增）、`DELETE`（删除）、`MODIFY`（修改）操作，需指定 `sourceLanguage`、`targetLanguage`、`scene` 及术语列表
- **TermQuery**：查询已配置的术语，可传入包含目标术语的句子进行匹配验证
- 两个接口均支持 `paramMap` 中的 `bizUserId` / `bizType` 实现多租户隔离

## 网页翻译 JS SDK

根据 [网页翻译JSSDK](../../raw/_short/web-page-translation-jssdk-cac3f9a77c769dc2.md)，当前版本为 `3.0.1`，CDN 根路径：

```
https://g.alicdn.com/code/npm/@alife/translate-js-sdk/3.0.1/
```

### 引入方式

**全量引入（推荐）：**
```html
<script src="https://g.alicdn.com/code/npm/@alife/translate-js-sdk/3.0.1/index.js"></script>
```

**按需拆包：** 先加载 `core.js`，再加载 `page.js`（页面翻译）或 `paragraph.js`（段落对照）。

### 翻译模式

| 模式 | 方法 | 适用场景 |
|------|------|---------|
| 页面翻译 | `AliTranslate.pageTranslate()` | 直接替换原文为译文，单语展示 |
| 段落对照 | `AliTranslate.paragraphTranslate()` | 原文后插入译文，双语对照阅读 |

### 核心特性

- 懒加载翻译（仅翻译可视区域内容）
- 动态内容翻译（DOM 变化后自动触发）
- 术语表与翻译记忆支持
- 细粒度 hooks（翻译前/后可插入自定义逻辑）

全局对象为 `window.AliTranslate`（别名 `window.__AliTranslate`）。初始化时需提供 `getToken` 回调函数，用于从业务后端获取签名凭证。

## 计量计费

| 接口类型 | 模型 | 输入单价 | 输出单价 |
|---------|------|---------|---------|
| 文本翻译 | flash | 0.0008 元/千 tokens | 0.0024 元/千 tokens |
| 文本翻译 | plus | 0.012 元/千 tokens | 0.036 元/千 tokens |
| 图片翻译 | flash | 0.02 元/张 | — |
| 图片翻译 | general | 0.0025 元/张 | — |

> **注意**：图片翻译通用版（general）单价反而低于轻量版（flash），这与文本翻译的定价逻辑相反。建议优先使用 general 版本以获得更好的翻译效果和更低的成本。

## 限制与注意事项

1. **服务开通前置**：使用前需在百炼控制台应用卡片页面或阿里云服务开通页完成开通。
2. **内容安全滤网**：`skipCsiCheck` 参数默认关闭，如需跳过内容安全检查须联系技术支持团队申请白名单。
3. **异步接口轮询**：长文本、HTML、图片和文档翻译均为异步模式（Submit + Get），需轮询任务状态。文档翻译状态值为 `translating`（进行中）和 `translated`（完成）。
4. **专家 Agent 白名单**：`TextTranslate` 的 `agent` 参数需提前申请开通，未授权时使用会报错。
5. **地域限制**：当前仅支持 `cn-beijing` 地域接入。
6. **SDK 版本管理**：JS SDK 升级时需同步替换 CDN 链接中的版本号，避免缓存导致的不一致。

## 来源文档

- [通义多模态翻译](../../raw/_short/official-application-tongyi-translate-overview-e3e195d3e7ef9e82.md) · [官网](https://help.aliyun.com/zh/model-studio/official-application-tongyi-translate-overview)
- [官方应用-通义多模态翻译](../../raw/application-user-guide/agent-development/application-gallery/official-application-tongyi-translate.md) · [官网](https://help.aliyun.com/zh/model-studio/official-application-tongyi-translate)
- [API概览](../../raw/_short/api-anytrans-2025-07-07-overview-0aa291e65267a9da.md) · [官网](https://help.aliyun.com/zh/model-studio/api-anytrans-2025-07-07-overview)
- [API参考](../../raw/_short/tongyi-translate-api-reference-0e7806d97f5e8fcf.md) · [官网](https://help.aliyun.com/zh/model-studio/tongyi-translate-api-reference)
- [授权信息](../../raw/_short/api-anytrans-2025-07-07-ram-a3d4eaf3867b8979.md) · [官网](https://help.aliyun.com/zh/model-studio/api-anytrans-2025-07-07-ram)
- [API目录](../../raw/_short/api-anytrans-2025-07-07-dir-e66899901ae74a00.md) · [官网](https://help.aliyun.com/zh/model-studio/api-anytrans-2025-07-07-dir)
- [服务接入点](../../raw/_short/api-anytrans-2025-07-07-endpoint-3a57f46f4ebb423b.md) · [官网](https://help.aliyun.com/zh/model-studio/api-anytrans-2025-07-07-endpoint)
- [文本翻译](../../raw/_short/api-anytrans-2025-07-07-dir-text-translation-b8899f7641ab05be.md) · [官网](https://help.aliyun.com/zh/model-studio/api-anytrans-2025-07-07-dir-text-translation)
- [BatchTranslate - 批量文本翻译](../../raw/_short/api-anytrans-2025-07-07-batchtranslate-03c43974e055a8f8.md) · [官网](https://help.aliyun.com/zh/model-studio/api-anytrans-2025-07-07-batchtranslate)
- [TextTranslate](../../raw/_short/api-anytrans-2025-07-07-texttranslate-fa6808fa890d9f74.md) · [官网](https://help.aliyun.com/zh/model-studio/api-anytrans-2025-07-07-texttranslate)
- [SubmitLongTextTranslateTask - 提交长文本翻译任务](../../raw/_short/api-anytrans-2025-07-07-submitlongtexttranslatet-795a585074f441ae.md) · [官网](https://help.aliyun.com/zh/model-studio/api-anytrans-2025-07-07-submitlongtexttranslatetask)
- [SubmitHtmlTranslateTask - 提交html翻译任务](../../raw/_short/api-anytrans-2025-07-07-submithtmltranslatetask-bb68adf11840baff.md) · [官网](https://help.aliyun.com/zh/model-studio/api-anytrans-2025-07-07-submithtmltranslatetask)
- [GetLongTextTranslateTask - 获取长文本翻译任务结果](../../raw/_short/api-anytrans-2025-07-07-getlongtexttranslatetask-8e14e37a1ab68111.md) · [官网](https://help.aliyun.com/zh/model-studio/api-anytrans-2025-07-07-getlongtexttranslatetask)
- [GetHtmlTranslateTask - 获取html翻译任务结果](../../raw/_short/api-anytrans-2025-07-07-gethtmltranslatetask-b9a09e71d9742b5d.md) · [官网](https://help.aliyun.com/zh/model-studio/api-anytrans-2025-07-07-gethtmltranslatetask)
- [TermEdit - 术语库编辑](../../raw/_short/api-anytrans-2025-07-07-termedit-f58215262b3fcb7e.md) · [官网](https://help.aliyun.com/zh/model-studio/api-anytrans-2025-07-07-termedit)
- [GetImageTranslateTask - 获取图片翻译任务结果](../../raw/_short/api-anytrans-2025-07-07-getimagetranslatetask-bc96c532ed8dd316.md) · [官网](https://help.aliyun.com/zh/model-studio/api-anytrans-2025-07-07-getimagetranslatetask)
- [TermQuery - 术语库查询](../../raw/_short/api-anytrans-2025-07-07-termquery-31434acdcc11b5ec.md) · [官网](https://help.aliyun.com/zh/model-studio/api-anytrans-2025-07-07-termquery)
- [图片翻译](../../raw/_short/api-anytrans-2025-07-07-dir-image-translation-d242dec0c8032d3d.md) · [官网](https://help.aliyun.com/zh/model-studio/api-anytrans-2025-07-07-dir-image-translation)
- [文档翻译](../../raw/_short/api-anytrans-2025-07-07-dir-document-translation-a0ff7fedecaebdd0.md) · [官网](https://help.aliyun.com/zh/model-studio/api-anytrans-2025-07-07-dir-document-translation)
- [SubmitImageTranslateTask - 提交图片翻译任务](../../raw/_short/api-anytrans-2025-07-07-submitimagetranslatetask-1c449f349196ab98.md) · [官网](https://help.aliyun.com/zh/model-studio/api-anytrans-2025-07-07-submitimagetranslatetask)
- [SubmitDocTranslateTask - 文档翻译任务提交](../../raw/_short/api-anytrans-2025-07-07-submitdoctranslatetask-5bae9cea9c11fbac.md) · [官网](https://help.aliyun.com/zh/model-studio/api-anytrans-2025-07-07-submitdoctranslatetask)
- [GetDocTranslateTask - 文档翻译结果获取](../../raw/_short/api-anytrans-2025-07-07-getdoctranslatetask-6304223b6828fd12.md) · [官网](https://help.aliyun.com/zh/model-studio/api-anytrans-2025-07-07-getdoctranslatetask)
- [版本说明](../../raw/_short/api-anytrans-2025-07-07-changeset-db5500e8dc4770fc.md) · [官网](https://help.aliyun.com/zh/model-studio/api-anytrans-2025-07-07-changeset)
- [网页翻译JSSDK](../../raw/_short/web-page-translation-jssdk-cac3f9a77c769dc2.md) · [官网](https://help.aliyun.com/zh/model-studio/web-page-translation-jssdk)


