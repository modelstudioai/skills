# agent development official application tongyi translate

通义多模态翻译是百炼平台提供的官方应用，基于通义翻译大模型，支持文本、图片、网页和文档的多语言翻译。开发者可通过 OpenAPI（产品代码 `AnyTrans/2025-07-07`）或网页翻译 JS SDK 接入，并利用术语干预、敏感词过滤、领域风格提示等定制能力适配不同业务场景。

## 功能与模型选项

根据 [通义多模态翻译](../../raw/_short/official-application-tongyi-translate-overview-e3e195d3e7ef9e82.md) 的产品介绍，当前提供四类翻译能力：

| 能力 | 接口形式 | 模型选项（`scene` 参数） | 说明 |
|------|----------|--------------------------|------|
| **文本翻译** | 同步单次 / 批量；异步 HTML / 长文本 | `mt-flash`（轻量版）、`mt-plus`（专业版） | flash 响应快；plus 多语言效果均衡，复杂内容理解更好 |
| **图片翻译** | 异步提交 + 轮询 | `flash`（轻量版）、`general`（通用版） | flash 仅支持中英互译，适合实时场景；general 支持 11 语种，建议优先使用 |
| **文档翻译** | 异步提交 + 轮询 | `mt-flash`、`mt-plus` | 支持 DOCX/DOC/TXT/XLSX/PPTX/PDF/DITA/MARKDOWN，高度还原格式，支持 PDF 内图片翻译 |
| **网页翻译 SDK** | 前端 JS SDK | 无模型选项 | 即插即用，支持可视区域懒加载、动态 DOM 翻译 |

> **注意**：图片翻译的 `scene` 枚举值为 `flash` / `general`，与文本/文档翻译的 `mt-flash` / `mt-plus` 命名不同，开发时需注意区分。参见 [SubmitImageTranslateTask - 提交图片翻译任务](../../raw/_short/api-anytrans-2025-07-07-submitimagetranslatetask-1c449f349196ab98.md)。

## API 概览与接入

### 服务接入点

| 地域 | 公网地址 | VPC 地址 |
|------|----------|----------|
| 华北2（北京）`cn-beijing` | `anytrans.cn-beijing.aliyuncs.com` | `anytrans-vpc.cn-beijing.aliyuncs.com` |

### 认证方式

API 采用 ROA 签名风格，需使用阿里云 AccessKey 进行鉴权。建议使用 RAM 子账号并遵循最小权限原则，RAM 代码为 `anytrans`，授权粒度为操作级。详见 [API概览](../../raw/_short/api-anytrans-2025-07-07-overview-0aa291e65267a9da.md)。

官方已封装多语言 SDK，可在 [OpenAPI Explorer](https://api.aliyun.com/api-tools/sdk/AnyTrans?version=2025-07-07) 下载。自签名对接复杂度较高，建议通过钉钉群（147535001692）获取技术支持。

### 核心 API 列表

**文本翻译：**

| API | 路径 | 模式 |
|-----|------|------|
| `TextTranslate` | `POST /anytrans/translate/text` | 同步 |
| `BatchTranslate` | `POST /anytrans/translate/batch` | 同步 |
| `SubmitHtmlTranslateTask` | `POST /anytrans/translate/html/submit` | 异步提交 |
| `GetHtmlTranslateTask` | `POST /anytrans/translate/html/get` | 异步查询 |
| `SubmitLongTextTranslateTask` | `POST /anytrans/translate/longText/submit` | 异步提交 |
| `GetLongTextTranslateTask` | `POST /anytrans/translate/longText/get` | 异步查询 |
| `TermEdit` | `POST /anytrans/translate/intervene/edit` | 术语库编辑 |
| `TermQuery` | `POST /anytrans/translate/intervene/query` | 术语库查询 |

**图片翻译：**

| API | 路径 |
|-----|------|
| `SubmitImageTranslateTask` | `POST /anytrans/translate/image/submit` |
| `GetImageTranslateTask` | `POST /anytrans/translate/image/get` |

**文档翻译：**

| API | 路径 |
|-----|------|
| `SubmitDocTranslateTask` | `POST /anytrans/translate/doc/submit` |
| `GetDocTranslateTask` | `POST /anytrans/translate/doc/get` |

完整目录见 [API目录](../../raw/_short/api-anytrans-2025-07-07-dir-e66899901ae74a00.md)。

## 关键参数

### 公共必填参数

所有接口均需传入 `workspaceId`（百炼业务空间 ID，如 `llm-kqtrcpdee4xm29xx`）。

### TextTranslate 请求示例

```json
{
  "workspaceId": "llm-kqtrcpdee4xm29xx",
  "sourceLanguage": "zh",
  "targetLanguage": "en",
  "text": "今天天气怎么样",
  "scene": "mt-flash",
  "format": "text"
}
```

### 扩展参数（`ext` 对象）

各翻译接口均支持通过 `ext` 传入以下可选控制参数：

| 参数 | 类型 | 说明 |
|------|------|------|
| `terminologies` | `array<{src, tgt}>` | 术语干预对，强制将源词翻译为指定译文 |
| `sensitives` | `array<string>` | 敏感词列表，命中的内容将被过滤 |
| `examples` | `array<{src, tgt}>` | 翻译示例，引导模型输出风格 |
| `domainHint` | `string` | 领域风格提示（英文自然语言），如 `"This text comes from an academic paper..."` |
| `paramMap` | `object` | 含 `bizUserId` 和 `bizType`，用于按用户/场景隔离术语干预 |

### 专家 Agent（`agent` 参数）

[TextTranslate](../../raw/_short/api-anytrans-2025-07-07-texttranslate-fa6808fa890d9f74.md) 支持 `agent` 字段选择领域专家模型，**使用前需申请白名单**。可选值包括：`game`（游戏）、`medical`（医学）、`legal`（法律）、`ecom`（金融）、`music`（音乐）、`design`（设计）、`dongbei`（东北话）、`mixlang`（中英夹杂）、`twitter`、`reddit`、`ao3`、`vocab` 等。

### 文档翻译特有参数

`SubmitDocTranslateTask` 的 `ext.config` 支持：

- `skipImgTrans`（boolean）：是否跳过 PDF 内图片翻译，默认 `false`
- `isBilingual`（boolean）：是否双语对照输出，默认 `false`

### 图片翻译返回结构

`GetImageTranslateTask` 返回包含文字块坐标（`boundingBoxes`）、置信度、文字方向、表格结构信息及多语言译文。`targetLanguage` 为数组类型，支持单次调用获取多语种结果。

### 术语库管理

通过 `TermEdit` 可执行 `ADD` / `DELETE` / `MODIFY` 操作，需指定 `sourceLanguage`、`targetLanguage`、`scene` 及术语列表。`TermQuery` 可查询已有术语或检测输入文本中命中的术语。两个接口均支持 `paramMap` 实现用户/场景级隔离。

## 网页翻译 JS SDK

根据 [网页翻译JSSDK](../../raw/_short/web-page-translation-jssdk-cac3f9a77c769dc2.md)，当前版本为 `3.0.1`，CDN 根路径：

```
https://g.alicdn.com/code/npm/@alife/translate-js-sdk/3.0.1/
```

**两种翻译模式：**

- `pageTranslate`：直接替换原文为译文（单语展示）
- `paragraphTranslate`：在原文后插入译文（双语对照）

**引入方式：**

```html
<!-- 全量引入 -->
<script src="https://g.alicdn.com/code/npm/@alife/translate-js-sdk/3.0.1/index.js"></script>

<!-- 按需引入：core.js + page.js 或 paragraph.js -->
```

全局对象为 `window.AliTranslate`（别名 `window.__AliTranslate`）。初始化时需提供 `getToken` 回调函数，由业务后端签发鉴权 token。

支持懒加载翻译（仅翻译可视区域）、动态 DOM 变化自动翻译、术语表与翻译记忆、细粒度 hooks。

## 计量计费

| 接口类型 | 模型 | 输入单价 | 输出单价 |
|----------|------|----------|----------|
| 文本翻译 | flash | 0.0008 元/千 tokens | 0.0024 元/千 tokens |
| 文本翻译 | plus | 0.012 元/千 tokens | 0.036 元/千 tokens |
| 图片翻译 | flash | 0.02 元/张 | — |
| 图片翻译 | general | 0.0025 元/张 | — |

> **注意**：图片翻译 general 版单价（0.0025 元/张）低于 flash 版（0.02 元/张），且支持更多语种和更高精度，建议优先选用 general。

## 使用前提与限制

1. **服务开通**：需在 [百炼应用卡片页面](https://bailian.console.aliyun.com/?tab=app#/app/app-market/mt) 或阿里云服务开通页完成开通。
2. **内容安全滤网**：`skipCsiCheck` 参数默认关闭，如需跳过内容安全检查，须联系技术支持团队申请开通。
3. **专家 Agent 白名单**：`agent` 参数需提前申请白名单方可使用。
4. **异步接口轮询**：HTML、长文本、图片、文档翻译均为异步模式，提交后通过对应 `Get*Task` 接口轮询结果。文档翻译状态枚举为 `translating` / `translated`。
5. **长文本翻译**：无窗口长度限制，适合超长篇章。
6. **图片翻译 flash 版**：仅支持中英互译；其他语种请使用 general 版。

## 版本变更记录

根据 [版本说明](../../raw/_short/api-anytrans-2025-07-07-changeset-db5500e8dc4770fc.md)，近期主要变更：

- **2026-05-19**：`SubmitDocTranslateTask` 错误码变更
- **2026-04-15**：`BatchTranslate`、`TextTranslate` 等错误码变更
- **2026-03-26**：`BatchTranslate`、`TextTranslate` 返回结构变更
- **2026-03-17**：多个 Submit 类接口错误码及返回结构变更

> **注意**：2026-03-26 起 `TextTranslate` 和 `BatchTranslate` 的返回结构发生了不兼容变更，升级时需检查解析逻辑。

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


