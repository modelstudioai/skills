# agent development official application tongyi translate

通义多模态翻译是百炼应用广场中的官方应用，基于通义翻译大模型提供文本、图片、网页、文档四类翻译能力，并支持术语干预、敏感词过滤、领域风格提示等定制手段。对外能力以 OpenAPI（产品码 `AnyTrans`，版本 `2025-07-07`，ROA 签名风格）和网页翻译 JSSDK 两种形式提供。本文汇总各接口的模型选项、关键参数、调用路径与接入注意事项，便于开发者快速集成。

## 能力与模型选项

根据 [通义多模态翻译](../../raw/_short/official-application-tongyi-translate-overview-e3e195d3e7ef9e82.md)，产品分为四条线：

| 能力 | 接口形态 | 模型选项（`scene`） | 说明 |
| --- | --- | --- | --- |
| 文本翻译 API | 单次 / 批量（同步）；HTML、长文本（异步提交+查询） | `mt-flash`（轻量版）、`mt-plus`（专业版） | flash 响应快；plus 多语言均衡、复杂内容理解更好 |
| 图片翻译 API | 异步提交+查询，返回文字坐标与多语种译文 | `flash`、`general` | flash 仅支持中英互译、适合实时场景；general 高精度，支持 11 个语种，官方建议优先使用 |
| 文档翻译 API | 异步提交+查询 | `mt-flash`、`mt-plus` | 支持 DOCX/DOC/TXT/XLSX/PPTX/PDF/DITA/MARKDOWN，格式高保真，可翻译 PDF 内图片 |
| 网页翻译 SDK | 前端 JSSDK | 无模型选项 | 网页全文实时翻译，即插即用 |

图片翻译支持单次调用返回多种目标语言（`targetLanguage` 为数组），适合跨境电商、本地化运营等高并发场景。

## API 一览与调用路径

所有接口均为 `POST`，详见 [API概览](../../raw/_short/api-anytrans-2025-07-07-overview-0aa291e65267a9da.md)。

| 分类 | API | 路径 |
| --- | --- | --- |
| 文本 | TextTranslate | `/anytrans/translate/text` |
| 文本 | BatchTranslate | `/anytrans/translate/batch` |
| 文本 | SubmitLongTextTranslateTask / GetLongTextTranslateTask | `/anytrans/translate/longText/submit`、`/longText/get` |
| 文本 | SubmitHtmlTranslateTask / GetHtmlTranslateTask | `/anytrans/translate/html/submit`、`/html/get` |
| 文本 | TermEdit / TermQuery | `/anytrans/translate/intervene/edit`、`/intervene/query` |
| 图片 | SubmitImageTranslateTask / GetImageTranslateTask | `/anytrans/translate/image/submit`、`/image/get` |
| 文档 | SubmitDocTranslateTask / GetDocTranslateTask | `/anytrans/translate/doc/submit`、`/doc/get` |

服务接入点（见 [服务接入点](../../raw/_short/api-anytrans-2025-07-07-endpoint-3a57f46f4ebb423b.md)）目前仅华北2（北京）：

- 公网：`anytrans.cn-beijing.aliyuncs.com`
- VPC：`anytrans-vpc.cn-beijing.aliyuncs.com`

## 关键参数

### 公共参数

- `workspaceId`（string，必填）：百炼业务空间 ID，如 `llm-kqtrcpdee4xm29xx`。
- `sourceLanguage` / `targetLanguage`：语种代码，如 `zh`、`en`。图片翻译的 `targetLanguage` 为数组。
- `scene`：模型档位，取值见上表。
- `format`：输入形式，文本类为 `text`，图片类为 `image`。
- `text`：待翻译内容。文本接口为原文；批量接口为对象（如 `{"0":"...","1":"..."}`）；图片/文档接口为**文件 URL**。
- `ext`：扩展参数容器，用于控制翻译行为。

### ext 中的定制能力

| 字段 | 类型 | 作用 |
| --- | --- | --- |
| `terminologies` | array\<object\>（`src`/`tgt`） | 术语干预，强制指定译法 |
| `sensitives` | array\<string\> | 敏感词过滤 |
| `examples` | array\<object\>（`src`/`tgt`） | few-shot 翻译示例 |
| `domainHint` | string | 领域/风格提示，建议用一段英文自然语言描述，例如电商图片文案要求“简洁且不超过原文 1.2 倍长度” |
| `paramMap` | any | `bizUserId`、`bizType`，实现按用户/按场景隔离的术语干预 |
| `agent` | string | 专家 agent（`game`、`medical`、`legal`、`ecom`、`twitter`、`reddit`、`mixlang`、`dongbei` 等），**需加白名单**后使用，见 [TextTranslate](../../raw/_short/api-anytrans-2025-07-07-texttranslate-fa6808fa890d9f74.md) |

文档翻译另有 `config`：`skipImgTrans`（PDF 内图片处理开关）、`isBilingual`（结果是否双语对照）。

> **注意**：`skipImgTrans` 在 [SubmitDocTranslateTask - 文档翻译任务提交](../../raw/_short/api-anytrans-2025-07-07-submitdoctranslatetask-5bae9cea9c11fbac.md) 中的描述为“是否翻译 PDF 文档中的图片”，与字段名语义（skip=跳过）相反，示例值为 `false`。集成前请以实际返回效果或技术支持确认为准。

### 术语库管理

- `TermEdit`：`action` 取 `ADD` / `DELETE` / `MODIFY`；`ext.terms` 中 `src`、`tgt` 必填，修改/删除时带 `termId`；`workspaceId`、`sourceLanguage`、`targetLanguage`、`scene`、`ext` 均为必填。
- `TermQuery`：按语向与 `scene` 查询，可传 `text` 命中句内术语，返回 `terms[].termId/src/tgt`。

### 返回结构

同步/查询接口统一返回 `code`、`message`、`requestId`、`success`、`httpStatusCode`、`data`。

- 文本/HTML/长文本：`data.translation` + `data.usage`（`inputTokens`/`outputTokens`/`totalTokens`）。
- 文档：`data.status`（`translating` / `translated`）、`translateFileUrl`、`pageCount`、`charactersCount`。
- 图片：`data.translation` 含 `angle`、`width/height`、`orgWidth/orgHeight`、`boundingBoxes`（四角坐标、`confidence`、`text`、`direction`、`tableId`/`tableCellId`、按语种的 `translation`）与 `tableInfos`，可用于译文回填排版。

> **注意**：`code` 字段示例在不同文档中不一致——[GetLongTextTranslateTask](../../raw/_short/api-anytrans-2025-07-07-getlongtexttranslatetask-8e14e37a1ab68111.md) 示例为 `200`，而 HTML/图片/文档接口示例为 `success`。判断成功请以 `success` 与 `httpStatusCode` 为准，不要硬编码 `code`。

## 使用方式

### 1. 开通与鉴权

1. 在[服务开通页](https://common-buy.aliyun.com/?commodityCode=sfm_TongyiTranslate_public_cn)或百炼应用卡片页完成服务开通。
2. 准备 AccessKey；建议使用仅具备 API 访问权限的 RAM 用户，并按最小权限原则配置策略。RamCode 为 `anytrans`，授权粒度为**操作级**，资源为 `*`（不支持资源级授权），Action 形如 `anytrans:TextTranslate`、`anytrans:SubmitDocTranslateTask`，详见 [授权信息](../../raw/_short/api-anytrans-2025-07-07-ram-a3d4eaf3867b8979.md)。
3. 优先使用官方多语言 SDK（OpenAPI 门户可下载）；自签名复杂度高（约 5 个工作日），建议先咨询技术支持（钉钉群 147535001692）。也可在 OpenAPI Explorer 中直接调试并生成 SDK 示例代码。

### 2. 异步任务调用模式

HTML、长文本、图片、文档均为“提交任务 → 拿 `taskId` → 轮询查询”两步：

```text
POST /anytrans/translate/doc/submit   -> taskId
POST /anytrans/translate/doc/get      -> status / translateFileUrl
```

长文本接口无窗口长度限制；HTML 接口能较好保留标签结构，适合网页内容离线翻译。

### 3. 网页翻译 JSSDK

参见 [网页翻译JSSDK](../../raw/_short/web-page-translation-jssdk-cac3f9a77c769dc2.md)。当前版本 `3.0.1`，CDN 根路径 `https://g.alicdn.com/code/npm/@alife/translate-js-sdk/3.0.1/`。

- 全量引入 `index.js`（核心+全部插件）；或先 `core.js` 再按需加载 `page.js` / `paragraph.js`。
- 两种模式：`pageTranslate`（原文替换为译文，单语展示）、`paragraphTranslate`（原文后插入译文，对照阅读）。
- 支持懒加载（仅翻译可视区域）、DOM 动态内容自动翻译、术语表与翻译记忆、翻译前后 hooks。
- 全局对象 `window.AliTranslate`（别名 `window.__AliTranslate`）。
- 需实现 `getToken` 回调，由业务后端签名接口下发凭证，避免在前端暴露 AccessKey：

```html
<script src="https://g.alicdn.com/code/npm/@alife/translate-js-sdk/3.0.1/index.js"></script>
<script>
  AliTranslate.pageTranslate({
    getToken: async (params) => {
      const res = await fetch('https://your-sign-api.example.com/signature', {
        method: 'POST',
        body: JSON.stringify(params),
      });
      return (await res.json());
    },
  });
</script>
```

> **注意**：JSSDK 文档声明当前版本为 `3.0.1`，但部分文件链接仍指向 `3.0.0` 路径。请以 `3.0.1` 为准，升级时同步替换所有 CDN 链接中的版本号。

## 计费

| 接口 | 模型 | 单价 |
| --- | --- | --- |
| 文本翻译 | flash | 输入 0.0008 元/千 tokens；输出 0.0024 元/千 tokens |
| 文本翻译 | plus | 输入 0.012 元/千 tokens；输出 0.036 元/千 tokens |
| 图片翻译 | flash | 0.02 元/张 |
| 图片翻译 | general | 0.0025 元/张 |

图片翻译按张计费，无输出侧计费项；文档翻译计费口径请以控制台账单为准。

## 限制与注意事项

- **地域限制**：当前仅 `cn-beijing` 提供接入点，跨地域调用需走公网或专线。
- **白名单能力**：`agent`（专家译者）需申请白名单；`skipCsiCheck`（内容滤网跳过，用于原文高保真场景）**默认关闭**，需联系技术支持提交开通申请并审批通过后单独开启。
- **图片语种**：`flash` 仅支持中英互译；多语种（中、英、日、韩、法、西、葡等 11 种）请使用 `general`。
- **必填字段不一致**：`sourceLanguage`/`targetLanguage`/`text` 在 TextTranslate、BatchTranslate、SubmitImageTranslateTask 中为必填，而在 SubmitLongTextTranslateTask、SubmitHtmlTranslateTask 中标注为非必填；`taskId` 在图片/文档查询接口必填，在长文本/HTML 查询接口标注为非必填。建议**一律显式传入**，避免依赖默认行为。
- **术语隔离**：多租户/多场景业务务必设置 `paramMap.bizUserId` 与 `bizType`，否则术语干预会相互影响。
- **兜底机制**：极端情况下服务会自动切换到高稳定性兜底链路，译文风格可能与常态略有差异。

> **注意**：图片翻译模型命名在各文档中不统一——产品简介将 `general` 称为“通用版”，而 [SubmitImageTranslateTask](../../raw/_short/api-anytrans-2025-07-07-submitimagetranslatetask-1c449f349196ab98.md) 的枚举描述写作“general：专业版”。二者指同一档位，传参使用 `general` 即可。

> **注意**：[授权信息](../../raw/_short/api-anytrans-2025-07-07-ram-a3d4eaf3867b8979.md) 与 [版本说明](../../raw/_short/api-anytrans-2025-07-07-changeset-db5500e8dc4770fc.md) 中出现了 `BatchTranslateForHtml`，但 API 概览与 API 目录未收录该接口。若需批量 HTML 翻译，请通过 OpenAPI 门户或技术支持确认可用性。

> **注意**：版本说明显示 `TextTranslate`、`BatchTranslate`、`SubmitDocTranslateTask` 等接口在近期多次发生**错误码与返回结构变更**。请勿依赖未文档化字段，升级 SDK 后回归解析逻辑，并关注变更集页面。

## 来源文档

- [通义多模态翻译](../../raw/_short/official-application-tongyi-translate-overview-e3e195d3e7ef9e82.md) · [官网](https://help.aliyun.com/zh/model-studio/official-application-tongyi-translate-overview)
- [官方应用-通义多模态翻译](../../raw/application-user-guide/agent-development/application-gallery/official-application-tongyi-translate.md) · [官网](https://help.aliyun.com/zh/model-studio/official-application-tongyi-translate)
- [API概览](../../raw/_short/api-anytrans-2025-07-07-overview-0aa291e65267a9da.md) · [官网](https://help.aliyun.com/zh/model-studio/api-anytrans-2025-07-07-overview)
- [API参考](../../raw/_short/tongyi-translate-api-reference-0e7806d97f5e8fcf.md) · [官网](https://help.aliyun.com/zh/model-studio/tongyi-translate-api-reference)
- [服务接入点](../../raw/_short/api-anytrans-2025-07-07-endpoint-3a57f46f4ebb423b.md) · [官网](https://help.aliyun.com/zh/model-studio/api-anytrans-2025-07-07-endpoint)
- [API目录](../../raw/_short/api-anytrans-2025-07-07-dir-e66899901ae74a00.md) · [官网](https://help.aliyun.com/zh/model-studio/api-anytrans-2025-07-07-dir)
- [授权信息](../../raw/_short/api-anytrans-2025-07-07-ram-a3d4eaf3867b8979.md) · [官网](https://help.aliyun.com/zh/model-studio/api-anytrans-2025-07-07-ram)
- [文本翻译](../../raw/_short/api-anytrans-2025-07-07-dir-text-translation-b8899f7641ab05be.md) · [官网](https://help.aliyun.com/zh/model-studio/api-anytrans-2025-07-07-dir-text-translation)
- [TextTranslate](../../raw/_short/api-anytrans-2025-07-07-texttranslate-fa6808fa890d9f74.md) · [官网](https://help.aliyun.com/zh/model-studio/api-anytrans-2025-07-07-texttranslate)
- [BatchTranslate - 批量文本翻译](../../raw/_short/api-anytrans-2025-07-07-batchtranslate-03c43974e055a8f8.md) · [官网](https://help.aliyun.com/zh/model-studio/api-anytrans-2025-07-07-batchtranslate)
- [SubmitLongTextTranslateTask - 提交长文本翻译任务](../../raw/_short/api-anytrans-2025-07-07-submitlongtexttranslatet-795a585074f441ae.md) · [官网](https://help.aliyun.com/zh/model-studio/api-anytrans-2025-07-07-submitlongtexttranslatetask)
- [GetLongTextTranslateTask - 获取长文本翻译任务结果](../../raw/_short/api-anytrans-2025-07-07-getlongtexttranslatetask-8e14e37a1ab68111.md) · [官网](https://help.aliyun.com/zh/model-studio/api-anytrans-2025-07-07-getlongtexttranslatetask)
- [SubmitHtmlTranslateTask - 提交html翻译任务](../../raw/_short/api-anytrans-2025-07-07-submithtmltranslatetask-bb68adf11840baff.md) · [官网](https://help.aliyun.com/zh/model-studio/api-anytrans-2025-07-07-submithtmltranslatetask)
- [GetHtmlTranslateTask - 获取html翻译任务结果](../../raw/_short/api-anytrans-2025-07-07-gethtmltranslatetask-b9a09e71d9742b5d.md) · [官网](https://help.aliyun.com/zh/model-studio/api-anytrans-2025-07-07-gethtmltranslatetask)
- [图片翻译](../../raw/_short/api-anytrans-2025-07-07-dir-image-translation-d242dec0c8032d3d.md) · [官网](https://help.aliyun.com/zh/model-studio/api-anytrans-2025-07-07-dir-image-translation)
- [TermQuery - 术语库查询](../../raw/_short/api-anytrans-2025-07-07-termquery-31434acdcc11b5ec.md) · [官网](https://help.aliyun.com/zh/model-studio/api-anytrans-2025-07-07-termquery)
- [TermEdit - 术语库编辑](../../raw/_short/api-anytrans-2025-07-07-termedit-f58215262b3fcb7e.md) · [官网](https://help.aliyun.com/zh/model-studio/api-anytrans-2025-07-07-termedit)
- [GetImageTranslateTask - 获取图片翻译任务结果](../../raw/_short/api-anytrans-2025-07-07-getimagetranslatetask-bc96c532ed8dd316.md) · [官网](https://help.aliyun.com/zh/model-studio/api-anytrans-2025-07-07-getimagetranslatetask)
- [文档翻译](../../raw/_short/api-anytrans-2025-07-07-dir-document-translation-a0ff7fedecaebdd0.md) · [官网](https://help.aliyun.com/zh/model-studio/api-anytrans-2025-07-07-dir-document-translation)
- [SubmitImageTranslateTask - 提交图片翻译任务](../../raw/_short/api-anytrans-2025-07-07-submitimagetranslatetask-1c449f349196ab98.md) · [官网](https://help.aliyun.com/zh/model-studio/api-anytrans-2025-07-07-submitimagetranslatetask)
- [SubmitDocTranslateTask - 文档翻译任务提交](../../raw/_short/api-anytrans-2025-07-07-submitdoctranslatetask-5bae9cea9c11fbac.md) · [官网](https://help.aliyun.com/zh/model-studio/api-anytrans-2025-07-07-submitdoctranslatetask)
- [GetDocTranslateTask - 文档翻译结果获取](../../raw/_short/api-anytrans-2025-07-07-getdoctranslatetask-6304223b6828fd12.md) · [官网](https://help.aliyun.com/zh/model-studio/api-anytrans-2025-07-07-getdoctranslatetask)
- [版本说明](../../raw/_short/api-anytrans-2025-07-07-changeset-db5500e8dc4770fc.md) · [官网](https://help.aliyun.com/zh/model-studio/api-anytrans-2025-07-07-changeset)
- [网页翻译JSSDK](../../raw/_short/web-page-translation-jssdk-cac3f9a77c769dc2.md) · [官网](https://help.aliyun.com/zh/model-studio/web-page-translation-jssdk)


