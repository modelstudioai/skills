# agent development official application tongyi translate

通义多模态翻译是百炼应用广场中的官方应用，基于通义翻译大模型提供文本、图片、文档、网页四类内容的多语言翻译能力，并支持术语干预、敏感词过滤、领域风格提示、译文格式还原等可控能力。服务端能力以 OpenAPI 产品 `AnyTrans/2025-07-07`（ROA 风格）对外暴露，网页侧则通过 JS SDK 接入。本文汇总模型选项、接口清单、关键参数与接入限制，供开发者集成时参考。

## 能力与模型选项

| 能力 | 接口形态 | 模型选项（`scene`） | 说明 |
| --- | --- | --- | --- |
| 文本翻译 | 同步单次 / 同步批量 | `mt-flash`（轻量版）、`mt-plus`（专业版） | flash 响应快；plus 多语言效果均衡，复杂内容理解更好 |
| HTML 翻译 | 异步（submit + get） | `mt-flash` / `mt-plus` | 保留网页标签结构 |
| 长文本翻译 | 异步（submit + get） | `mt-flash` / `mt-plus` | 无窗口长度限制 |
| 图片翻译 | 异步（submit + get） | `flash`（轻量版）、`general`（通用版） | flash 仅支持中英互译、适合实时场景；general 高精度，支持 11 语种、单次多目标语言 |
| 文档翻译 | 异步（submit + get） | `mt-flash` / `mt-plus` | 支持 DOCX/DOC/TXT/XLSX/PPTX/PDF/DITA/MARKDOWN，格式高度还原，可翻译 PDF 内图片 |
| 网页翻译 | 前端 JS SDK | 无模型选项 | 全文实时翻译、可视区域懒加载、动态 DOM 适应 |

详细产品定位见 [通义多模态翻译](../../raw/_short/official-application-tongyi-translate-overview-e3e195d3e7ef9e82.md)。

> **注意**：图片翻译的 `scene` 枚举在 [SubmitImageTranslateTask - 提交图片翻译任务](../../raw/_short/api-anytrans-2025-07-07-submitimagetranslatetask-1c449f349196ab98.md) 中写作 `general：专业版`，而产品简介中称为“通用版（general）”，且文本/文档侧的“专业版”对应 `mt-plus`。以接口枚举值 `general` / `flash` 为准，不要与 `mt-plus` 混用。

## 接入准备

1. **开通服务**：在阿里云服务开通页或百炼应用卡片页（应用广场 → 通义多模态翻译）完成开通。
2. **准备凭证**：创建 RAM 用户并获取 AccessKey，按最小权限原则授权。产品 RamCode 为 `anytrans`，授权粒度为**操作级**，所有 Action 的资源均为 `*`（全部资源），例如 `anytrans:TextTranslate`、`anytrans:SubmitDocTranslateTask`。参见 [授权信息](../../raw/_short/api-anytrans-2025-07-07-ram-a3d4eaf3867b8979.md)。
3. **选择接入点**：当前仅华北2（北京）`cn-beijing`：
   - 公网：`anytrans.cn-beijing.aliyuncs.com`
   - VPC：`anytrans-vpc.cn-beijing.aliyuncs.com`
4. **调用方式**：优先使用官方多语言 SDK（`AnyTrans` version `2025-07-07`）或 OpenAPI Explorer 在线调试并生成示例代码；ROA 自签名复杂度高，官方建议先联系技术支持（钉钉群 147535001692）。详见 [API概览](../../raw/_short/api-anytrans-2025-07-07-overview-0aa291e65267a9da.md)。

## 接口清单

所有接口均为 `POST`，请求体为 JSON。

| 分类 | API | 路径 |
| --- | --- | --- |
| 文本 | TextTranslate | `/anytrans/translate/text` |
| 文本 | BatchTranslate | `/anytrans/translate/batch` |
| 文本 | SubmitLongTextTranslateTask | `/anytrans/translate/longText/submit` |
| 文本 | GetLongTextTranslateTask | `/anytrans/translate/longText/get` |
| 文本 | SubmitHtmlTranslateTask | `/anytrans/translate/html/submit` |
| 文本 | GetHtmlTranslateTask | `/anytrans/translate/html/get` |
| 术语 | TermEdit | `/anytrans/translate/intervene/edit` |
| 术语 | TermQuery | `/anytrans/translate/intervene/query` |
| 图片 | SubmitImageTranslateTask | `/anytrans/translate/image/submit` |
| 图片 | GetImageTranslateTask | `/anytrans/translate/image/get` |
| 文档 | SubmitDocTranslateTask | `/anytrans/translate/doc/submit` |
| 文档 | GetDocTranslateTask | `/anytrans/translate/doc/get` |

> **注意**：[授权信息](../../raw/_short/api-anytrans-2025-07-07-ram-a3d4eaf3867b8979.md) 与版本说明中出现了 `BatchTranslateForHtml`，但 API 概览/目录未收录该接口。若需使用 HTML 批量翻译，请向技术支持确认可用性与文档。

## 关键参数

### 公共参数

| 参数 | 类型 | 说明 |
| --- | --- | --- |
| `workspaceId` | string | **必填**，百炼业务空间 ID，如 `llm-kqtrcpdee4xm29xx` |
| `sourceLanguage` | string | 源语种代码，如 `zh`；长文本/HTML 接口标为非必填（可自动识别） |
| `targetLanguage` | string / array | 目标语种；**图片翻译为数组**，支持一次返回多语种译文 |
| `text` | string / object | 文本内容；批量翻译为 `{"0":"...","1":"..."}` 形式的 map；图片/文档翻译传入 **URL** |
| `scene` | string | 模型选项，见上表 |
| `format` | string | 文本格式，如 `text`、`image` |
| `taskId` | string | 异步结果查询接口的任务 ID |
| `appName` | string | 调用来源标识（BatchTranslate） |

### `ext` 扩展参数（控制翻译行为）

- `examples`：`[{src, tgt}]` 少样本翻译示例。
- `domainHint`：**一段英文自然语言**风格提示，例如 `This text comes from a rigorous academic paper. Please provide a translation that complies with academic standards.`
- `sensitives`：敏感词数组，命中后过滤。
- `terminologies`：`[{src, tgt}]` 单次请求级术语干预。
- `agent`：专家译者，枚举含 `game`、`medical`、`legal`、`ecom`、`music`、`design`、`twitter`、`reddit`、`ao3`、`mixlang`、`dongbei`、`vocab` 等，**需加白名单**后使用（见 [TextTranslate](../../raw/_short/api-anytrans-2025-07-07-texttranslate-fa6808fa890d9f74.md)）。
- `paramMap`：`bizUserId` / `bizType`，用于按业务用户、业务场景隔离术语干预。

### 文档翻译 `config`

- `skipImgTrans`（boolean）：控制 PDF 内图片是否翻译。
- `isBilingual`（boolean）：译后文档是否双语对照展示。

> **注意**：[SubmitDocTranslateTask - 文档翻译任务提交](../../raw/_short/api-anytrans-2025-07-07-submitdoctranslatetask-5bae9cea9c11fbac.md) 中 `skipImgTrans` 的字面语义（skip=跳过）与描述“是否翻译 PDF 文档中的图片”相反，示例值为 `false`。集成前建议以实际返回结果验证取值语义。

### 返回结构

统一外层字段：`code`、`message`、`requestId`、`success`、`httpStatusCode`、`data`。

- 文本/HTML/长文本：`data.translation` + `data.usage`（`inputTokens` / `outputTokens` / `totalTokens`）。
- 图片：`data.translation` 含 `angle`、`width/height`、`orgWidth/orgHeight`、`boxesCount`、`boundingBoxes`（四角坐标 `upLeft/upRight/downLeft/downRight`、`confidence`、`text`、`direction`、`tableId`、`tableCellId`、多语种 `translation` map）与 `tableInfos` 表格结构。
- 文档：`data.status`（`translating` / `translated`）、`charactersCount`、`pageCount`、`translateFileUrl`（译后文件下载地址），见 [GetDocTranslateTask - 文档翻译结果获取](../../raw/_short/api-anytrans-2025-07-07-getdoctranslatetask-6304223b6828fd12.md)。

> **注意**：`code` 示例值在不同文档中不一致——长文本结果接口示例为 `200`，其余接口为 `success`；`taskId` 在长文本/HTML 查询接口标为“非必填”，在图片/文档查询接口标为“必填”。判断成功请以 `success` 与 `httpStatusCode` 为主，并始终传入 `taskId`。

## 术语库管理

- `TermEdit`：`action` 取 `ADD` / `DELETE` / `MODIFY`，必填 `workspaceId`、`sourceLanguage`、`targetLanguage`、`scene`、`ext.terms`（`src`、`tgt` 必填，修改/删除时带 `termId`）。
- `TermQuery`：按语向 + `scene` 查询，可传 `text` 返回该句命中的干预术语，返回 `termId`、`src`、`tgt`、`failCount`。
- 术语库按 `scene`（模型）与语向维度存储，`paramMap.bizUserId` / `bizType` 可实现用户级、场景级隔离，互不影响。

## 网页翻译 JS SDK

当前版本 `3.0.1`，CDN 根路径 `https://g.alicdn.com/code/npm/@alife/translate-js-sdk/3.0.1/`。

- **全量引入**：`index.js`（核心 + 全部插件）。
- **按需拆包**：先 `core.js`，再按需加载 `page.js`（页面翻译）或 `paragraph.js`（段落对照），两者可同时引入。
- 全局对象 `window.AliTranslate`（别名 `window.__AliTranslate`）。
- 两种模式：`pageTranslate`（原文替换为译文，单语展示）、`paragraphTranslate`（原文后插入译文，对照阅读）。
- 支持可视区域懒加载、DOM 变化后自动翻译、术语表与翻译记忆、翻译前后 hooks。
- 需实现 `getToken` 回调，由业务后端签名接口下发凭证，避免在前端暴露 AccessKey。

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

完整参数与 hooks 说明见 [网页翻译JSSDK](../../raw/_short/web-page-translation-jssdk-cac3f9a77c769dc2.md)。

> **注意**：该文档表格中的链接残留 `3.0.0` 路径，正文与代码示例均为 `3.0.1`。请以“当前版本”表格为准，升级时同步替换所有 CDN 链接中的版本号。

## 计费

| 接口 | 模型 | 目录单价 |
| --- | --- | --- |
| 文本翻译 | flash | 输入 0.0008 元/千 tokens；输出 0.0024 元/千 tokens |
| 文本翻译 | plus | 输入 0.012 元/千 tokens；输出 0.036 元/千 tokens |
| 图片翻译 | flash | 0.02 元/张 |
| 图片翻译 | general | 0.0025 元/张 |

> **注意**：图片翻译目录价中 flash 单价高于 general（0.02 vs 0.0025 元/张），与“general 精度更高、推荐优先使用”的定位不一致，疑为文档数值笔误；文档翻译计费在原始文档中被截断。实际计费请以控制台账单与最新计费文档为准。

## 限制与注意事项

- **地域限制**：目前仅提供 `cn-beijing` 接入点，跨地域调用需评估网络延迟；VPC 内调用使用 `anytrans-vpc` 域名。
- **异步模式**：HTML、长文本、图片、文档翻译均为 submit + get 两段式，需自行轮询；文档翻译以 `status=translated` 为完成标志，再从 `translateFileUrl` 下载结果（注意 URL 有效期）。
- **白名单能力**：`agent` 专家译者需申请白名单；内容滤网跳过 `skipCsiCheck` **默认关闭**，出于安全合规要求需联系技术支持提交申请，审批通过后单独开启。
- **输入形态**：图片与文档翻译只接受可公网访问的 URL，不接受二进制直传；批量文本翻译的 `text` 为 key-value map，返回需按 key 对齐。
- **权限粒度**：所有 Action 均为操作级、资源 `*`，无法按业务空间做资源级隔离，业务空间隔离依赖 `workspaceId` 与 `paramMap`。
- **版本变更**：`TextTranslate`、`BatchTranslate`、`SubmitDocTranslateTask` 等接口多次发生错误码与返回结构变更，集成时应做兼容处理并关注 [版本说明](../../raw/_short/api-anytrans-2025-07-07-changeset-db5500e8dc4770fc.md)。
- **兜底机制**：极端情况下服务会自动切换到高稳定性兜底链路，译文风格可能与正常链路存在差异，对一致性敏感的场景建议叠加术语干预。

## 来源文档

- [官方应用-通义多模态翻译](../../raw/application-user-guide/agent-development/application-gallery/official-application-tongyi-translate.md) · [官网](https://help.aliyun.com/zh/model-studio/official-application-tongyi-translate)
- [通义多模态翻译](../../raw/_short/official-application-tongyi-translate-overview-e3e195d3e7ef9e82.md) · [官网](https://help.aliyun.com/zh/model-studio/official-application-tongyi-translate-overview)
- [API参考](../../raw/_short/tongyi-translate-api-reference-0e7806d97f5e8fcf.md) · [官网](https://help.aliyun.com/zh/model-studio/tongyi-translate-api-reference)
- [API概览](../../raw/_short/api-anytrans-2025-07-07-overview-0aa291e65267a9da.md) · [官网](https://help.aliyun.com/zh/model-studio/api-anytrans-2025-07-07-overview)
- [授权信息](../../raw/_short/api-anytrans-2025-07-07-ram-a3d4eaf3867b8979.md) · [官网](https://help.aliyun.com/zh/model-studio/api-anytrans-2025-07-07-ram)
- [服务接入点](../../raw/_short/api-anytrans-2025-07-07-endpoint-3a57f46f4ebb423b.md) · [官网](https://help.aliyun.com/zh/model-studio/api-anytrans-2025-07-07-endpoint)
- [API目录](../../raw/_short/api-anytrans-2025-07-07-dir-e66899901ae74a00.md) · [官网](https://help.aliyun.com/zh/model-studio/api-anytrans-2025-07-07-dir)
- [TextTranslate](../../raw/_short/api-anytrans-2025-07-07-texttranslate-fa6808fa890d9f74.md) · [官网](https://help.aliyun.com/zh/model-studio/api-anytrans-2025-07-07-texttranslate)
- [文本翻译](../../raw/_short/api-anytrans-2025-07-07-dir-text-translation-b8899f7641ab05be.md) · [官网](https://help.aliyun.com/zh/model-studio/api-anytrans-2025-07-07-dir-text-translation)
- [BatchTranslate - 批量文本翻译](../../raw/_short/api-anytrans-2025-07-07-batchtranslate-03c43974e055a8f8.md) · [官网](https://help.aliyun.com/zh/model-studio/api-anytrans-2025-07-07-batchtranslate)
- [SubmitLongTextTranslateTask - 提交长文本翻译任务](../../raw/_short/api-anytrans-2025-07-07-submitlongtexttranslatet-795a585074f441ae.md) · [官网](https://help.aliyun.com/zh/model-studio/api-anytrans-2025-07-07-submitlongtexttranslatetask)
- [GetLongTextTranslateTask - 获取长文本翻译任务结果](../../raw/_short/api-anytrans-2025-07-07-getlongtexttranslatetask-8e14e37a1ab68111.md) · [官网](https://help.aliyun.com/zh/model-studio/api-anytrans-2025-07-07-getlongtexttranslatetask)
- [SubmitHtmlTranslateTask - 提交html翻译任务](../../raw/_short/api-anytrans-2025-07-07-submithtmltranslatetask-bb68adf11840baff.md) · [官网](https://help.aliyun.com/zh/model-studio/api-anytrans-2025-07-07-submithtmltranslatetask)
- [GetHtmlTranslateTask - 获取html翻译任务结果](../../raw/_short/api-anytrans-2025-07-07-gethtmltranslatetask-b9a09e71d9742b5d.md) · [官网](https://help.aliyun.com/zh/model-studio/api-anytrans-2025-07-07-gethtmltranslatetask)
- [TermEdit - 术语库编辑](../../raw/_short/api-anytrans-2025-07-07-termedit-f58215262b3fcb7e.md) · [官网](https://help.aliyun.com/zh/model-studio/api-anytrans-2025-07-07-termedit)
- [TermQuery - 术语库查询](../../raw/_short/api-anytrans-2025-07-07-termquery-31434acdcc11b5ec.md) · [官网](https://help.aliyun.com/zh/model-studio/api-anytrans-2025-07-07-termquery)
- [图片翻译](../../raw/_short/api-anytrans-2025-07-07-dir-image-translation-d242dec0c8032d3d.md) · [官网](https://help.aliyun.com/zh/model-studio/api-anytrans-2025-07-07-dir-image-translation)
- [GetImageTranslateTask - 获取图片翻译任务结果](../../raw/_short/api-anytrans-2025-07-07-getimagetranslatetask-bc96c532ed8dd316.md) · [官网](https://help.aliyun.com/zh/model-studio/api-anytrans-2025-07-07-getimagetranslatetask)
- [文档翻译](../../raw/_short/api-anytrans-2025-07-07-dir-document-translation-a0ff7fedecaebdd0.md) · [官网](https://help.aliyun.com/zh/model-studio/api-anytrans-2025-07-07-dir-document-translation)
- [SubmitImageTranslateTask - 提交图片翻译任务](../../raw/_short/api-anytrans-2025-07-07-submitimagetranslatetask-1c449f349196ab98.md) · [官网](https://help.aliyun.com/zh/model-studio/api-anytrans-2025-07-07-submitimagetranslatetask)
- [SubmitDocTranslateTask - 文档翻译任务提交](../../raw/_short/api-anytrans-2025-07-07-submitdoctranslatetask-5bae9cea9c11fbac.md) · [官网](https://help.aliyun.com/zh/model-studio/api-anytrans-2025-07-07-submitdoctranslatetask)
- [版本说明](../../raw/_short/api-anytrans-2025-07-07-changeset-db5500e8dc4770fc.md) · [官网](https://help.aliyun.com/zh/model-studio/api-anytrans-2025-07-07-changeset)
- [GetDocTranslateTask - 文档翻译结果获取](../../raw/_short/api-anytrans-2025-07-07-getdoctranslatetask-6304223b6828fd12.md) · [官网](https://help.aliyun.com/zh/model-studio/api-anytrans-2025-07-07-getdoctranslatetask)
- [网页翻译JSSDK](../../raw/_short/web-page-translation-jssdk-cac3f9a77c769dc2.md) · [官网](https://help.aliyun.com/zh/model-studio/web-page-translation-jssdk)


