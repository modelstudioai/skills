# agent development official application tongyi translate

通义多模态翻译是百炼应用广场中的官方应用，基于通义翻译大模型提供文本、图片、文档、网页四类内容的多语言翻译能力，并支持术语干预、敏感词过滤、领域风格提示等定制化控制。产品通过 `AnyTrans/2025-07-07` OpenAPI（ROA 风格）对外提供接口，网页场景另有独立的 JS SDK。本文汇总模型选项、接口清单、关键参数与接入注意事项，供开发者集成时参考。

## 产品与模型选项

根据 [通义多模态翻译](../../raw/_short/official-application-tongyi-translate-overview-e3e195d3e7ef9e82.md) 的产品介绍，四条产品线的模型选项如下：

| 产品线 | 形态 | 模型选项（`scene`） | 说明 |
| --- | --- | --- | --- |
| 文本翻译 API | 同步单次 / 同步批量 / 异步 HTML / 异步长文本 | `mt-flash`（轻量版）、`mt-plus`（专业版） | flash 响应快；plus 多语言效果均衡，复杂内容理解更好 |
| 图片翻译 API | 异步任务（提交 + 查询） | `flash`（轻量版）、`general`（通用版） | flash 仅支持中英互译、耗时低；general 高精度，支持 11 语种，建议优先使用 |
| 文档翻译 API | 异步任务（提交 + 查询） | `mt-flash`、`mt-plus` | 支持 DOCX/DOC/TXT/XLSX/PPTX/PDF/DITA/MARKDOWN，格式高度还原，支持 PDF 内图片翻译 |
| 网页翻译 SDK | 前端 JS 插件 | 无模型选项 | 网页全文实时翻译，即插即用 |

> **注意**：图片翻译的 `scene` 命名与其他产品线不同（`flash`/`general`，无 `mt-` 前缀）。同时 [SubmitImageTranslateTask - 提交图片翻译任务](../../raw/_short/api-anytrans-2025-07-07-submitimagetranslatetask-1c449f349196ab98.md) 将 `general` 描述为"专业版"，而产品简介称其为"通用版"，以枚举值 `general` 为准。

## 接入准备

1. **开通服务**：在阿里云服务开通页（commodityCode `sfm_TongyiTranslate_public_cn`）或百炼控制台应用卡片页（`app-market/mt`）完成开通。
2. **准备凭证**：使用 AccessKey 调用 OpenAPI。建议创建仅具备 API 访问权限的 RAM 用户，按最小权限原则配置策略，避免使用主账号 AK。详见 [API概览](../../raw/_short/api-anytrans-2025-07-07-overview-0aa291e65267a9da.md)。
3. **选择 SDK**：官方提供多语言预置 SDK（AnyTrans 2025-07-07），可直接调用；自签名对接复杂度高（约 5 个工作日），建议先咨询技术支持（钉钉群 147535001692）。
4. **确认接入点**：目前仅华北2（北京）提供接入点，见 [服务接入点](../../raw/_short/api-anytrans-2025-07-07-endpoint-3a57f46f4ebb423b.md)：

| 地域 | 地域 ID | 公网 | VPC |
| --- | --- | --- | --- |
| 华北2（北京） | cn-beijing | `anytrans.cn-beijing.aliyuncs.com` | `anytrans-vpc.cn-beijing.aliyuncs.com` |

5. **RAM 授权**：RamCode 为 `anytrans`，授权粒度为**操作级**，所有 Action 的资源类型均为"全部资源"（`*`），不支持资源级授权。Action 命名规则为 `anytrans:<API 名>`，例如 `anytrans:TextTranslate`、`anytrans:SubmitDocTranslateTask`。

所有接口均需传入 `workspaceId`（百炼业务空间 ID，形如 `llm-kqtrcpdee4xm29xx`）。

## 接口清单

全部接口均为 `POST`，路径前缀 `/anytrans/translate/`。

### 文本翻译

| API | 路径 | 模式 |
| --- | --- | --- |
| TextTranslate | `/text` | 同步单次 |
| BatchTranslate | `/batch` | 同步批量 |
| SubmitLongTextTranslateTask | `/longText/submit` | 异步提交 |
| GetLongTextTranslateTask | `/longText/get` | 异步查询 |
| SubmitHtmlTranslateTask | `/html/submit` | 异步提交 |
| GetHtmlTranslateTask | `/html/get` | 异步查询 |
| TermEdit | `/intervene/edit` | 术语库增删改 |
| TermQuery | `/intervene/query` | 术语库查询 |

### 图片翻译

| API | 路径 |
| --- | --- |
| SubmitImageTranslateTask | `/image/submit` |
| GetImageTranslateTask | `/image/get` |

### 文档翻译

| API | 路径 |
| --- | --- |
| SubmitDocTranslateTask | `/doc/submit` |
| GetDocTranslateTask | `/doc/get` |

> **注意**：[授权信息](../../raw/_short/api-anytrans-2025-07-07-ram-a3d4eaf3867b8979.md) 与版本说明中出现了 `BatchTranslateForHtml` 接口，但 API 概览与 API 目录中未列出该接口文档。如需使用请向技术支持确认其可用性与参数定义。

## 关键参数

### 通用请求参数

| 参数 | 类型 | 说明 |
| --- | --- | --- |
| `workspaceId` | string | 必填，百炼业务空间 ID |
| `sourceLanguage` | string | 源语种代码，如 `zh` |
| `targetLanguage` | string / array | 目标语种；**图片翻译为数组**，可一次返回多语种结果 |
| `text` | string / object | 待翻译内容：文本接口为字符串；`BatchTranslate` 为 `{"0":"...","1":"..."}` 形式的 map；图片/文档接口传 **URL** |
| `scene` | string | 模型选项，见上表 |
| `format` | string | 文本格式，如 `text`、`image` |
| `appName` | string | 调用来源标识（批量接口） |
| `ext` | object | 翻译行为扩展参数容器 |

### `ext` 扩展参数

- `examples`：`array<object>`，少样本翻译示例，每项含 `src`（源文案）/ `tgt`（目标文案）。
- `domainHint`：string，**英文自然语言**的领域/风格提示，例如 `"This text comes from a rigorous academic paper. Please provide a translation that complies with academic standards."`。
- `sensitives`：`array<string>`，敏感词表，命中的内容将被过滤。
- `terminologies`：`array<object>`，请求级术语干预对（`src` / `tgt`）。
- `agent`：string，专家译者，**需加白名单**。枚举包括 `game`、`medical`、`ao3`、`mixlang`、`twitter`、`ecom`、`music`、`dongbei`、`design`、`legal`、`reddit`、`vocab` 等。
- `paramMap`：按业务维度隔离术语干预，`bizUserId`（业务用户 ID）、`bizType`（业务场景标识）。
- `config`（文档翻译）：`skipImgTrans`（PDF 内图片处理开关）、`isBilingual`（译文是否双语对照输出）。

> **注意**：`skipImgTrans` 在 [SubmitDocTranslateTask - 文档翻译任务提交](../../raw/_short/api-anytrans-2025-07-07-submitdoctranslatetask-5bae9cea9c11fbac.md) 中的文字描述为"是否翻译 PDF 文档中的图片"，与字段名语义（skip = 跳过）相反，示例值为 `false`。集成前建议实测确认取值含义。

> **注意**：`paramMap` 的示例值写作 `bizUserld`（小写 L），而枚举说明为 `bizUserId`（大写 I），且示例 JSON 存在引号缺失。以枚举说明中的 `bizUserId` / `bizType` 为准。

### 术语库管理

`TermEdit` 用于持久化术语干预，必填 `action`（`ADD` / `DELETE` / `MODIFY`）、`sourceLanguage`、`targetLanguage`、`scene`、`ext.terms`（`src`、`tgt` 必填，`termId` 在修改/删除时使用）。`TermQuery` 按语种对 + `scene` 查询已生效术语，可传 `text` 返回该句命中的干预项，返回 `termId`、`src`、`tgt`、`failCount`。术语库按 `scene` 区分，**flash 与 plus 的术语库互不共用**，切换模型时需同步维护。

### 返回结构

统一外层字段：`code`、`message`、`requestId`、`success`、`httpStatusCode`、`data`。

- 文本/HTML/长文本：`data.translation` + `data.usage`（`inputTokens` / `outputTokens` / `totalTokens`）。
- 文档：`data.status`（`translating` / `translated`）、`translateFileUrl`、`charactersCount`、`pageCount`。
- 图片：`data.translation` 含 `angle`、`width`/`height`、`orgWidth`/`orgHeight`、`boxesCount`、`boundingBoxes`（四角坐标 `upLeft`/`upRight`/`downLeft`/`downRight`、`confidence`、`text`、`direction`、`tableId`/`tableCellId`、多语种 `translation` map）、`tableInfos`（表格与单元格结构）。

> **注意**：`code` 的示例值在不同接口文档中不一致——[GetLongTextTranslateTask - 获取长文本翻译任务结果](../../raw/_short/api-anytrans-2025-07-07-getlongtexttranslatetask-8e14e37a1ab68111.md) 为 `"200"`，而 [GetHtmlTranslateTask - 获取html翻译任务结果](../../raw/_short/api-anytrans-2025-07-07-gethtmltranslatetask-b9a09e71d9742b5d.md) 等为 `"success"`。判断成功请使用布尔字段 `success`，不要硬编码 `code`。

## 使用方式

### 同步文本翻译

```http
POST /anytrans/translate/text HTTP/1.1
```

```json
{
  "workspaceId": "llm-kqtrcpdee4xm29xx",
  "sourceLanguage": "zh",
  "targetLanguage": "en",
  "text": "今天天气怎么样",
  "format": "text",
  "scene": "mt-flash",
  "ext": {
    "domainHint": "technology",
    "examples": [{ "src": "你好", "tgt": "hello" }],
    "terminologies": [{ "src": "大模型", "tgt": "LLM" }]
  }
}
```

批量场景改用 `/batch`，`text` 传 key-value map，返回按相同 key 对齐，适合列表型文案（商品标题、UI 文案）一次性翻译。

### 异步任务（长文本 / HTML / 图片 / 文档）

统一为「submit 拿 `taskId` → 轮询 get」两步：

```text
POST /anytrans/translate/doc/submit   → data.taskId
POST /anytrans/translate/doc/get      → data.status / data.translateFileUrl
```

- 长文本翻译无窗口长度限制，适合整篇文档级字符串。
- HTML 翻译能较好保留标签结构，返回仍为 HTML。
- 图片与文档接口的 `text` 传公网可访问 URL（如 OSS 地址），不传二进制内容。
- 建议以固定间隔轮询并设置超时上限；文档接口以 `status == "translated"` 为完成标志。

可在 OpenAPI Explorer 中直接调试各接口并自动生成 SDK 示例代码，免去签名计算。

### 网页翻译 JS SDK

详见 [网页翻译JSSDK](../../raw/_short/web-page-translation-jssdk-cac3f9a77c769dc2.md)。当前版本 `3.0.1`，CDN 根路径 `https://g.alicdn.com/code/npm/@alife/translate-js-sdk/3.0.1/`。

两种引入方式：

```html
<!-- 全量包：核心 + 全部插件 -->
<script src="https://g.alicdn.com/code/npm/@alife/translate-js-sdk/3.0.1/index.js"></script>

<!-- 按需拆包：必须先 core.js，再插件 -->
<script src="https://g.alicdn.com/code/npm/@alife/translate-js-sdk/3.0.1/core.js"></script>
<script src="https://g.alicdn.com/code/npm/@alife/translate-js-sdk/3.0.1/page.js"></script>
```

- 全局对象 `window.AliTranslate`（别名 `window.__AliTranslate`，同一实例）。
- 两种模式：`pageTranslate`（原文替换为译文，单语展示）、`paragraphTranslate`（原文后插入译文，对照阅读）。
- 能力：可视区域懒加载翻译、DOM 动态内容自动翻译、术语表与翻译记忆、翻译前/后 hooks。
- 需实现 `getToken` 回调，由**业务方后端**签名接口下发 token，切勿在前端硬编码 AccessKey。

```html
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

> **注意**：JSSDK 文档的文件地址表格中仍残留 `3.0.0` 的链接文本，正文与代码示例已统一为 `3.0.1`。升级版本时需同步替换所有 CDN 链接中的版本号。

## 计量计费

| 接口类型 | 模型 | 单价 |
| --- | --- | --- |
| 文本翻译 | flash | 输入 0.0008 元/千 tokens；输出 0.0024 元/千 tokens |
| 文本翻译 | plus | 输入 0.012 元/千 tokens；输出 0.036 元/千 tokens |
| 图片翻译 | flash | 0.02 元/张 |
| 图片翻译 | general | 0.0025 元/张 |

> **注意**：图片翻译 flash 单价（0.02 元/张）高于 general（0.0025 元/张），与"轻量版更便宜"的直觉相反；结合 general 精度更高、支持语种更多，图片场景应优先选择 `general`。文档翻译与网页 SDK 的计费项在原始文档中被截断，请以控制台计费说明为准。

## 限制与注意事项

- **地域限制**：当前仅 `cn-beijing` 提供接入点，跨地域调用需评估网络延迟；VPC 内调用使用 `anytrans-vpc.cn-beijing.aliyuncs.com`。
- **白名单能力**：`ext.agent`（专家译者）需加白名单；`skipCsiCheck`（内容滤网跳过，用于原文高保真场景）**默认关闭**，需联系技术支持提交开通申请并审批通过后单独开启。
- **语种范围**：图片翻译 flash 仅支持中英互译；general 支持中、英、日、韩、法、西、葡等 11 语种的提取与翻译。
- **必填标注不一致**：`SubmitLongTextTranslateTask` / `SubmitHtmlTranslateTask` 中 `text`、`sourceLanguage`、`targetLanguage` 标为"否"，`GetLongTextTranslateTask` / `GetHtmlTranslateTask` 中 `taskId` 也标为"否"；而图片、文档的 get 接口 `taskId` 为必填。实际调用应始终传入这些参数，不要依赖文档的必填标注。
- **术语库隔离**：术语干预按 `workspaceId` + 语种对 + `scene` 生效，并可通过 `paramMap.bizUserId` / `bizType` 进一步按用户、场景隔离；请求级 `terminologies` 与持久化术语库可并存，注意冲突时的优先级需实测。
- **兜底服务**：极端情况下产品会自动启用高稳定性兜底服务，译文风格可能与正常链路存在差异，对一致性敏感的业务建议做译文校验。
- **接口演进**：据 [版本说明](../../raw/_short/api-anytrans-2025-07-07-changeset-db5500e8dc4770fc.md)，`TextTranslate`、`BatchTranslate`、`BatchTranslateForHtml` 及多个 Submit 接口的**错误码与返回结构曾多次变更**。请使用官方 SDK 并对未知字段做兼容解析，避免因返回结构调整导致解析失败。

## 来源文档

- [通义多模态翻译](../../raw/_short/official-application-tongyi-translate-overview-e3e195d3e7ef9e82.md) · [官网](https://help.aliyun.com/zh/model-studio/official-application-tongyi-translate-overview)
- [API参考](../../raw/_short/tongyi-translate-api-reference-0e7806d97f5e8fcf.md) · [官网](https://help.aliyun.com/zh/model-studio/tongyi-translate-api-reference)
- [官方应用-通义多模态翻译](../../raw/application-user-guide/agent-development/application-gallery/official-application-tongyi-translate.md) · [官网](https://help.aliyun.com/zh/model-studio/official-application-tongyi-translate)
- [API概览](../../raw/_short/api-anytrans-2025-07-07-overview-0aa291e65267a9da.md) · [官网](https://help.aliyun.com/zh/model-studio/api-anytrans-2025-07-07-overview)
- [授权信息](../../raw/_short/api-anytrans-2025-07-07-ram-a3d4eaf3867b8979.md) · [官网](https://help.aliyun.com/zh/model-studio/api-anytrans-2025-07-07-ram)
- [服务接入点](../../raw/_short/api-anytrans-2025-07-07-endpoint-3a57f46f4ebb423b.md) · [官网](https://help.aliyun.com/zh/model-studio/api-anytrans-2025-07-07-endpoint)
- [TextTranslate](../../raw/_short/api-anytrans-2025-07-07-texttranslate-fa6808fa890d9f74.md) · [官网](https://help.aliyun.com/zh/model-studio/api-anytrans-2025-07-07-texttranslate)
- [BatchTranslate - 批量文本翻译](../../raw/_short/api-anytrans-2025-07-07-batchtranslate-03c43974e055a8f8.md) · [官网](https://help.aliyun.com/zh/model-studio/api-anytrans-2025-07-07-batchtranslate)
- [SubmitLongTextTranslateTask - 提交长文本翻译任务](../../raw/_short/api-anytrans-2025-07-07-submitlongtexttranslatet-795a585074f441ae.md) · [官网](https://help.aliyun.com/zh/model-studio/api-anytrans-2025-07-07-submitlongtexttranslatetask)
- [GetLongTextTranslateTask - 获取长文本翻译任务结果](../../raw/_short/api-anytrans-2025-07-07-getlongtexttranslatetask-8e14e37a1ab68111.md) · [官网](https://help.aliyun.com/zh/model-studio/api-anytrans-2025-07-07-getlongtexttranslatetask)
- [SubmitHtmlTranslateTask - 提交html翻译任务](../../raw/_short/api-anytrans-2025-07-07-submithtmltranslatetask-bb68adf11840baff.md) · [官网](https://help.aliyun.com/zh/model-studio/api-anytrans-2025-07-07-submithtmltranslatetask)
- [GetHtmlTranslateTask - 获取html翻译任务结果](../../raw/_short/api-anytrans-2025-07-07-gethtmltranslatetask-b9a09e71d9742b5d.md) · [官网](https://help.aliyun.com/zh/model-studio/api-anytrans-2025-07-07-gethtmltranslatetask)
- [TermEdit - 术语库编辑](../../raw/_short/api-anytrans-2025-07-07-termedit-f58215262b3fcb7e.md) · [官网](https://help.aliyun.com/zh/model-studio/api-anytrans-2025-07-07-termedit)
- [TermQuery - 术语库查询](../../raw/_short/api-anytrans-2025-07-07-termquery-31434acdcc11b5ec.md) · [官网](https://help.aliyun.com/zh/model-studio/api-anytrans-2025-07-07-termquery)
- [图片翻译](../../raw/_short/api-anytrans-2025-07-07-dir-image-translation-d242dec0c8032d3d.md) · [官网](https://help.aliyun.com/zh/model-studio/api-anytrans-2025-07-07-dir-image-translation)
- [GetImageTranslateTask - 获取图片翻译任务结果](../../raw/_short/api-anytrans-2025-07-07-getimagetranslatetask-bc96c532ed8dd316.md) · [官网](https://help.aliyun.com/zh/model-studio/api-anytrans-2025-07-07-getimagetranslatetask)
- [API目录](../../raw/_short/api-anytrans-2025-07-07-dir-e66899901ae74a00.md) · [官网](https://help.aliyun.com/zh/model-studio/api-anytrans-2025-07-07-dir)
- [SubmitImageTranslateTask - 提交图片翻译任务](../../raw/_short/api-anytrans-2025-07-07-submitimagetranslatetask-1c449f349196ab98.md) · [官网](https://help.aliyun.com/zh/model-studio/api-anytrans-2025-07-07-submitimagetranslatetask)
- [文本翻译](../../raw/_short/api-anytrans-2025-07-07-dir-text-translation-b8899f7641ab05be.md) · [官网](https://help.aliyun.com/zh/model-studio/api-anytrans-2025-07-07-dir-text-translation)
- [文档翻译](../../raw/_short/api-anytrans-2025-07-07-dir-document-translation-a0ff7fedecaebdd0.md) · [官网](https://help.aliyun.com/zh/model-studio/api-anytrans-2025-07-07-dir-document-translation)
- [SubmitDocTranslateTask - 文档翻译任务提交](../../raw/_short/api-anytrans-2025-07-07-submitdoctranslatetask-5bae9cea9c11fbac.md) · [官网](https://help.aliyun.com/zh/model-studio/api-anytrans-2025-07-07-submitdoctranslatetask)
- [GetDocTranslateTask - 文档翻译结果获取](../../raw/_short/api-anytrans-2025-07-07-getdoctranslatetask-6304223b6828fd12.md) · [官网](https://help.aliyun.com/zh/model-studio/api-anytrans-2025-07-07-getdoctranslatetask)
- [网页翻译JSSDK](../../raw/_short/web-page-translation-jssdk-cac3f9a77c769dc2.md) · [官网](https://help.aliyun.com/zh/model-studio/web-page-translation-jssdk)
- [版本说明](../../raw/_short/api-anytrans-2025-07-07-changeset-db5500e8dc4770fc.md) · [官网](https://help.aliyun.com/zh/model-studio/api-anytrans-2025-07-07-changeset)


