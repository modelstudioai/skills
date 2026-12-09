# agent development official application tongyi translate

通义多模态翻译是百炼应用广场中的官方应用，基于通义翻译大模型提供文本、图片、文档和网页的多语言翻译能力。除基础翻译外，还支持术语干预、敏感词过滤、领域风格提示、译文格式转换等定制能力，适用于跨境电商、本地化运营、文档国际化等场景。本文汇总其 API 体系（`AnyTrans/2025-07-07`）、关键参数与接入方式，供开发者快速对接。

## 产品能力与模型选项

根据 [通义多模态翻译](../../raw/_short/official-application-tongyi-translate-overview-e3e195d3e7ef9e82.md) 的产品说明，共包含四类接口：

| 接口类型 | 功能 | 模型选项（scene） |
| --- | --- | --- |
| 文本翻译 API | 单次翻译、批量翻译、HTML 翻译（异步）、长文本翻译（异步，无窗口长度限制） | `mt-flash`（轻量版，响应快）/ `mt-plus`（专业版，复杂内容理解更好） |
| 图片翻译 API | 提取图片文字坐标并返回多语言译文，支持单次调用多目标语言 | `flash`（仅中英互译，低耗时）/ `general`（高精度，推荐优先使用），支持中、英、日、韩、法、西、葡等 11 个语种 |
| 文档翻译 API | DOCX、DOC、TXT、XLSX、PPTX、PDF、DITA、MARKDOWN 等格式翻译，高度还原格式，支持 PDF 内图片翻译 | `mt-flash` / `mt-plus` |
| 网页翻译 SDK | 网页全文实时翻译插件，即插即用 | 暂不提供模型选项 |

> **注意**：图片翻译的 scene 枚举值为 `general` / `flash`（不带 `mt-` 前缀），与文本/文档翻译的 `mt-plus` / `mt-flash` 不同；且 [SubmitImageTranslateTask - 提交图片翻译任务](../../raw/_short/api-anytrans-2025-07-07-submitimagetranslatetask-1c449f349196ab98.md) 中将 `general` 描述为"专业版"，而产品简介中称为"通用版"，实际以枚举值为准。

## API 体系概览

OpenAPI 产品代号为 `AnyTrans/2025-07-07`，采用 ROA 签名风格，官方提供多语言预置 SDK（详见 [API概览](../../raw/_short/api-anytrans-2025-07-07-overview-0aa291e65267a9da.md)）。所有接口均为 POST 请求，主要接口如下：

### 文本翻译

| API | 路径 | 说明 |
| --- | --- | --- |
| TextTranslate | `/anytrans/translate/text` | 单次文本翻译（同步） |
| BatchTranslate | `/anytrans/translate/batch` | 批量文本翻译，`text` 为 `{"0":"...","1":"..."}` 形式的对象 |
| SubmitLongTextTranslateTask / GetLongTextTranslateTask | `/anytrans/translate/longText/submit`、`/get` | 长文本翻译，异步提交 + 轮询获取结果 |
| SubmitHtmlTranslateTask / GetHtmlTranslateTask | `/anytrans/translate/html/submit`、`/get` | HTML 翻译，保留标签结构，异步 |
| TermEdit / TermQuery | `/anytrans/translate/intervene/edit`、`/query` | 术语库增删改（ADD/DELETE/MODIFY）与查询 |

### 图片翻译

| API | 路径 | 说明 |
| --- | --- | --- |
| SubmitImageTranslateTask | `/anytrans/translate/image/submit` | 传入图片 URL，`targetLanguage` 为数组，可一次获取多语言译文 |
| GetImageTranslateTask | `/anytrans/translate/image/get` | 返回字块坐标（boundingBoxes）、置信度、文字方向、表格结构及译文 |

### 文档翻译

| API | 路径 | 说明 |
| --- | --- | --- |
| SubmitDocTranslateTask | `/anytrans/translate/doc/submit` | 传入文件 URL，支持 `skipImgTrans`（是否翻译 PDF 内图片）、`isBilingual`（双语对照输出）配置 |
| GetDocTranslateTask | `/anytrans/translate/doc/get` | 返回 `status`（translating/translated）、字符数、页数及译后文件 URL |

各接口的完整参数与返回示例可在 OpenAPI Explorer 中直接调试并自动生成 SDK 代码。

## 关键参数

以 [BatchTranslate - 批量文本翻译](../../raw/_short/api-anytrans-2025-07-07-batchtranslate-03c43974e055a8f8.md) 和 [TextTranslate](../../raw/_short/api-anytrans-2025-07-07-texttranslate-fa6808fa890d9f74.md) 为例，通用参数包括：

- **workspaceId**（必填）：百炼业务空间 ID，如 `llm-kqtrcpdee4xm29xx`。
- **sourceLanguage / targetLanguage**：语种代码，如 `zh`、`en`。图片翻译的 `targetLanguage` 为数组。
- **scene**：模型选项，见上文表格。
- **ext**（扩展参数，可选）：
  - `terminologies`：术语对列表（`src`/`tgt`），强制指定术语译法；
  - `sensitives`：敏感词列表，用于过滤；
  - `examples`：翻译示例（few-shot），引导译文风格；
  - `domainHint`：领域风格提示，建议用英文自然语言描述，例如电商图片场景要求译文简洁且不超过原文 1.2 倍长度；
  - `paramMap`：通过 `bizUserId` / `bizType` 实现按用户、按场景隔离的术语干预（主要用于 TermEdit/TermQuery）。
- **agent**（TextTranslate 专有，需白名单）：专家译者模式，枚举值包括 `game`、`medical`、`legal`、`ecom`、`music`、`dongbei`、`mixlang`、`twitter`、`reddit` 等。

异步接口（长文本、HTML、图片、文档）统一采用 Submit 提交任务获得 `taskId`，再通过对应 Get 接口轮询结果。返回体包含 `code`、`requestId`、`success`、`data` 及 token 用量（`inputTokens`/`outputTokens`/`totalTokens`）。

> **注意**：不同 Get 接口的 `code` 字段示例值不一致——[GetLongTextTranslateTask - 获取长文本翻译任务结果](../../raw/_short/api-anytrans-2025-07-07-getlongtexttranslatetask-8e14e37a1ab68111.md) 中为 `"200"`，而 HTML/文档接口中为 `"success"`。建议以 `success` 布尔值和 `httpStatusCode` 判断调用结果，不要硬编码 `code` 值。另外部分接口（如长文本/HTML 提交）的 `sourceLanguage`、`taskId` 标注为"否"（非必填），但实际业务中通常必须传入，请以实际调试结果为准。

## 使用方式

### 1. 服务开通与鉴权

- 前往服务开通页面或百炼控制台应用卡片页完成开通。
- 准备 AccessKey；建议创建 RAM 用户并按最小权限原则授权。RAM 代码为 `anytrans`，授权粒度为操作级，Action 形如 `anytrans:TextTranslate`、`anytrans:SubmitDocTranslateTask`，资源类型为全部资源（`*`），详见 [授权信息](../../raw/_short/api-anytrans-2025-07-07-ram-a3d4eaf3867b8979.md)。
- 推荐使用官方多语言 SDK；自签名对接复杂度高（约 5 个工作日），建议先咨询技术支持（钉钉群 147535001692）。

### 2. 服务接入点

当前仅提供华北2（北京）地域（见 [服务接入点](../../raw/_short/api-anytrans-2025-07-07-endpoint-3a57f46f4ebb423b.md)）：

- 公网：`anytrans.cn-beijing.aliyuncs.com`
- VPC：`anytrans-vpc.cn-beijing.aliyuncs.com`

### 3. 网页翻译 JS SDK

根据 [网页翻译JSSDK](../../raw/_short/web-page-translation-jssdk-cac3f9a77c769dc2.md)，当前版本为 `3.0.1`，通过 CDN 引入：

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
    // ...其他配置
  });
</script>
```

要点：

- 两种模式：`pageTranslate`（替换原文，单语展示）与 `paragraphTranslate`（原文后插入译文，对照阅读）。
- 支持全量引入（`index.js`）或按需拆包（`core.js` + `page.js`/`paragraph.js`，必须先加载 core）。
- 全局对象为 `window.AliTranslate`（别名 `window.__AliTranslate`）。
- 支持懒加载（仅翻译可视区域）、DOM 动态内容自动翻译、术语表与翻译记忆、翻译前后 hooks。
- 需自行实现服务端签名接口供 `getToken` 回调获取凭证，避免在前端暴露 AccessKey。

> **注意**：JS SDK 文档中部分链接仍残留 `3.0.0` 旧版本地址，正文已声明当前版本为 `3.0.1`，接入时请统一使用 `3.0.1` 的 CDN 路径，升级时同步替换版本号。

## 计量计费

按接口类型和模型选项计费（目录单价）：

| 接口 | 模型 | 输入 | 输出 |
| --- | --- | --- | --- |
| 文本翻译 | flash | 0.0008 元/千 tokens | 0.0024 元/千 tokens |
| 文本翻译 | plus | 0.012 元/千 tokens | 0.036 元/千 tokens |
| 图片翻译 | flash | 0.02 元/张图 | - |
| 图片翻译 | general | 0.0025 元/张图 | - |

> **注意**：图片翻译定价中 flash（0.02 元/张）高于 general（0.0025 元/张），与"轻量版更便宜"的直觉相反；结合官方"建议优先使用通用版"的说明，一般场景请选 `general`。文档翻译计费在原始文档中被截断，请以控制台最新价格为准。

## 限制与注意事项

1. **内容安全滤网**：`skipCsiCheck`（跳过内容滤网）默认关闭，出于安全合规要求需联系技术支持提交申请，审批通过后单独开启。
2. **白名单功能**：TextTranslate 的 `agent` 专家译者参数使用前需添加白名单。
3. **图片翻译语种限制**：`flash` 版仅支持中英互译；多语种（11 语种）需使用 `general` 版。
4. **异步任务模式**：长文本、HTML、图片、文档翻译均为异步接口，需实现 Submit → 轮询 Get 的流程；文档翻译通过 `status` 字段（`translating`/`translated`）判断完成状态，结果以文件 URL 形式返回，注意及时下载。
5. **地域限制**：目前仅北京地域提供接入点，跨地域调用需评估网络延迟。
6. **API 变更频繁**：根据 [版本说明](../../raw/_short/api-anytrans-2025-07-07-changeset-db5500e8dc4770fc.md)，TextTranslate、BatchTranslate、SubmitDocTranslateTask 等接口的错误码和返回结构近期多次变更，建议锁定 SDK 版本并关注变更集公告，做好错误码兼容处理。
7. **术语隔离**：多租户/多场景业务应通过 `paramMap` 的 `bizUserId`、`bizType` 隔离术语库，避免相互干扰。

## 来源文档

- [API参考](../../raw/_short/tongyi-translate-api-reference-0e7806d97f5e8fcf.md) · [官网](https://help.aliyun.com/zh/model-studio/tongyi-translate-api-reference)
- [通义多模态翻译](../../raw/_short/official-application-tongyi-translate-overview-e3e195d3e7ef9e82.md) · [官网](https://help.aliyun.com/zh/model-studio/official-application-tongyi-translate-overview)
- [官方应用-通义多模态翻译](../../raw/application-user-guide/agent-development/application-gallery/official-application-tongyi-translate.md) · [官网](https://help.aliyun.com/zh/model-studio/official-application-tongyi-translate)
- [API概览](../../raw/_short/api-anytrans-2025-07-07-overview-0aa291e65267a9da.md) · [官网](https://help.aliyun.com/zh/model-studio/api-anytrans-2025-07-07-overview)
- [服务接入点](../../raw/_short/api-anytrans-2025-07-07-endpoint-3a57f46f4ebb423b.md) · [官网](https://help.aliyun.com/zh/model-studio/api-anytrans-2025-07-07-endpoint)
- [API目录](../../raw/_short/api-anytrans-2025-07-07-dir-e66899901ae74a00.md) · [官网](https://help.aliyun.com/zh/model-studio/api-anytrans-2025-07-07-dir)
- [授权信息](../../raw/_short/api-anytrans-2025-07-07-ram-a3d4eaf3867b8979.md) · [官网](https://help.aliyun.com/zh/model-studio/api-anytrans-2025-07-07-ram)
- [BatchTranslate - 批量文本翻译](../../raw/_short/api-anytrans-2025-07-07-batchtranslate-03c43974e055a8f8.md) · [官网](https://help.aliyun.com/zh/model-studio/api-anytrans-2025-07-07-batchtranslate)
- [SubmitLongTextTranslateTask - 提交长文本翻译任务](../../raw/_short/api-anytrans-2025-07-07-submitlongtexttranslatet-795a585074f441ae.md) · [官网](https://help.aliyun.com/zh/model-studio/api-anytrans-2025-07-07-submitlongtexttranslatetask)
- [GetLongTextTranslateTask - 获取长文本翻译任务结果](../../raw/_short/api-anytrans-2025-07-07-getlongtexttranslatetask-8e14e37a1ab68111.md) · [官网](https://help.aliyun.com/zh/model-studio/api-anytrans-2025-07-07-getlongtexttranslatetask)
- [SubmitHtmlTranslateTask - 提交html翻译任务](../../raw/_short/api-anytrans-2025-07-07-submithtmltranslatetask-bb68adf11840baff.md) · [官网](https://help.aliyun.com/zh/model-studio/api-anytrans-2025-07-07-submithtmltranslatetask)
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
- [文本翻译](../../raw/_short/api-anytrans-2025-07-07-dir-text-translation-b8899f7641ab05be.md) · [官网](https://help.aliyun.com/zh/model-studio/api-anytrans-2025-07-07-dir-text-translation)
- [TextTranslate](../../raw/_short/api-anytrans-2025-07-07-texttranslate-fa6808fa890d9f74.md) · [官网](https://help.aliyun.com/zh/model-studio/api-anytrans-2025-07-07-texttranslate)


