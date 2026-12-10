# Qwen-MT 翻译模型与通义翻译应用对比

## 对比目的与背景

百炼平台上存在两条都能完成"翻译"的技术路径：

- **模型路径**：Qwen-MT 系列翻译模型（`qwen-mt`、`qwen-mt-image`、`qwen-mt-uni`），以模型 API 的形式直接对外提供推理能力，详见 *Qwen-MT 翻译模型* 文档。
- **应用路径**：应用广场中的官方应用**通义多模态翻译**，基于通义翻译大模型封装为产品化 OpenAPI（产品码 `AnyTrans`，版本 `2025-07-07`）与网页翻译 JSSDK，详见 *通义多模态翻译官方应用* 文档。

两者能力高度重叠（都覆盖文本、图片、文档翻译，都支持术语干预、敏感词过滤、领域提示），但**接口协议、鉴权方式、模态边界、定制能力的深度**差别明显。实际选型中常见的困惑是：

- 已经用 [OpenAI 兼容接口](../concepts/openai-compatible-api.md)调通了文本翻译，是否还要迁到 `AnyTrans`？
- 需要翻译音频、需要一次调用自动识别模态，应该走哪条路？
- 需要术语库长期沉淀、需要按业务用户隔离术语，哪条路成本更低？

本页从开发者视角逐维度拆解差异，给出场景映射与选型决策路径，避免重复接入或选错路径后返工。

---

## 一、定位差异速览

| 视角 | Qwen-MT 翻译模型 | 通义多模态翻译（官方应用） |
| --- | --- | --- |
| 本质 | 模型推理 API（Model-as-a-Service） | 产品化应用 OpenAPI + 前端 SDK |
| 核心卖点 | `qwen-mt-uni` **一个接口吃全模态**，自动识别格式、抽取内容、跨模态翻译并重构原格式 | 能力按业务线拆分、**档位可选**（flash/plus、flash/general），配套术语库管理与网页即插即用 SDK |
| 集成心智 | "调一个模型" | "调一个翻译产品的多个业务接口" |
| 最适合 | 多模态混合输入、追求最少接口数量、已有 DashScope/OpenAI SDK 体系 | 单一模态但要求精细控制（档位、双语对照、多目标语言、术语库持久化、网页实时翻译） |

---

## 二、关键维度对比总表

| 维度 | Qwen-MT 翻译模型 | 通义多模态翻译（`AnyTrans`） |
| --- | --- | --- |
| **支持模型 / 档位** | `qwen-mt`（纯文本）、`qwen-mt-image`（图片排版还原）、`qwen-mt-uni`（全模态） | 文本/文档：`scene = mt-flash`（轻量）/ `mt-plus`（专业）；图片：`scene = flash` / `general`；网页 SDK 无模型选项 |
| **覆盖模态** | 文本、文档、HTML、Markdown、图片、**音频** | 文本、HTML、长文本、图片、文档、**网页（JSSDK）**；不含音频 |
| **输入格式** | `str` / `list[str]`；或 `fileUrl` 指向 `.pdf/.docx/.pptx/.xlsx/.txt/.html/.htm/.md/.markdown/.mdown/.mkd/.png/.jpg/.jpeg/.mp3/.wav` | `text` 字段：文本接口传原文；批量接口传对象 `{"0":"...","1":"..."}`；图片/文档接口传**文件 URL**；文档支持 DOCX/DOC/TXT/XLSX/PPTX/PDF/DITA/MARKDOWN |
| **输出格式** | 字符串入参 → 同形状/同顺序数组；文件入参 → **同扩展名回写**（`.pdf→.pdf`、`.docx→.docx`、`.pptx→.pptx`、`.xlsx→.xlsx`、`.txt→.txt`、`.html→.html`、`.md→.md`），图片统一 `.jpg`，音频统一 `.mp3` | 文本返回译文；图片返回**文字坐标 + 多语种译文**；文档格式高保真回写，可输出**双语对照**（`isBilingual`） |
| **API 端点** | `POST https://{WorkspaceId}.cn-beijing.maas.aliyuncs.com/api/v1/services/aigc/multimodal-generation/generation`（`qwen-mt` 另有 [OpenAI 兼容接口](../concepts/openai-compatible-api.md)） | `POST anytrans.cn-beijing.aliyuncs.com`（公网）/ `anytrans-vpc.cn-beijing.aliyuncs.com`（VPC），按能力分路径，如 `/anytrans/translate/text`、`/anytrans/translate/doc/submit` |
| **接口粒度** | 单一多模态生成端点，服务端自动判模态 | 多接口：`TextTranslate`、`BatchTranslate`、长文本/HTML/图片/文档的 `Submit*` + `Get*`、`TermEdit`/`TermQuery` |
| **协议与鉴权** | DashScope 协议（`qwen-mt` 兼容 OpenAI 协议），`Authorization: Bearer $DASHSCOPE_API_KEY` | 阿里云 OpenAPI，**ROA 签名风格**，需按阿里云签名/SDK 方式调用；业务空间通过必填参数 `workspaceId` 传入 |
| **业务空间标识** | 体现在**域名前缀** `{WorkspaceId}` | 体现在**请求参数** `workspaceId`（如 `llm-kqtrcpdee4xm29xx`） |
| **同步 / 异步** | 同一请求体，同步直返；加请求头 `X-DashScope-Async: enable` 转异步 | 文本单次/批量为同步；长文本、HTML、图片、文档**固定异步**（提交 + 查询两个接口） |
| **异步结果判定** | 轮询至 `output.task_status = SUCCEEDED` 后，**必须再判 `output.Success`**；`task_id` 有效期 24 小时，禁止重复建任务 | 提交拿任务标识后调用对应 `Get*` 接口查询；统一返回 `code`、`message`、`requestId` 等字段 |
| **结果承载** | `output.Data`：`FileType`（`strings`/`document`/`image`/`audio`）、`TranslatedTexts`、`TranslatedFileUrl`（**带签名、有有效期，需及时下载**） | 各接口独立返回结构；图片含坐标信息，便于前端叠加渲染 |
| **源语言识别** | `source_lang` 可不填，**自动识别** | `sourceLanguage` 为公共参数（图片 `targetLanguage` 支持数组） |
| **多目标语言** | 单次一个 `target_lang` | **图片翻译单次可返回多语种**（`targetLanguage` 数组） |
| **计费方式** | 模型调用按 token 计量，响应 `usage` 给出 `input_tokens`/`output_tokens`/`total_tokens`，并按 `document_tokens`/`audio_tokens`/`character_tokens`/`image_tokens` 拆分明细；具体单价以控制台定价为准 | 应用 OpenAPI 按能力/档位调用计费，原文档未展开单价，**以控制台产品定价与账单为准** |
| **典型场景** | 多模态混合批处理、音视频内容本地化、文档原格式批量回写 | 跨境电商图片多语种铺货、网页实时翻译、企业术语库治理、长文本/HTML 站点本地化 |

---

## 三、输入输出与模态边界

### 3.1 模态覆盖矩阵

| 模态 | Qwen-MT 路径 | 通义翻译应用路径 | 备注 |
| --- | --- | --- | --- |
| 纯文本 | ✅ `qwen-mt`（OpenAI 兼容 + DashScope）、`qwen-mt-uni` | ✅ `TextTranslate` / `BatchTranslate` | 应用侧可选 flash/plus 档位 |
| 长文本 | ✅ `qwen-mt-uni` | ✅ `SubmitLongTextTranslateTask` | 应用侧独立异步接口 |
| HTML | ✅ `.html/.htm → .html` | ✅ `SubmitHtmlTranslateTask` | 两者均保结构 |
| Markdown | ✅ `.md/.markdown/.mdown/.mkd → .md` | ✅ 文档线支持 MARKDOWN | — |
| Office / PDF | ✅ `pdf/docx/pptx/xlsx/txt` 同格式回写 | ✅ DOCX/DOC/TXT/XLSX/PPTX/PDF/DITA/MARKDOWN | 应用侧**原生支持旧版 `.doc`**；模型侧需先转 `.docx/.pptx` |
| 图片 | ✅ `qwen-mt-image`（排版还原）、`qwen-mt-uni` | ✅ 图片线（返回坐标 + 多语种） | 模型侧统一输出 `.jpg` |
| 音频 | ✅ `.mp3/.wav → .mp3` | ❌ 不覆盖 | **音频是模型路径的独占能力** |
| 网页实时翻译 | ❌ 无前端 SDK | ✅ JSSDK 即插即用 | **网页 SDK 是应用路径的独占能力** |
| DITA | ❌ 未列出 | ✅ 支持 | 技术文档场景关注 |

> **能力重叠提醒**：`qwen-mt-image` 与 `qwen-mt-uni` 的图片翻译能力本身也存在重叠。若项目同时涉及文本、文档或音频，建议统一收敛到 `qwen-mt-uni`；仅在"只要在图片上高保真还原排版"这一诉求上，再评估专用的 `qwen-mt-image`。

### 3.2 输入契约的关键差异

- **模型侧是"二选一"强约束**：`input.fileUrl` 与 `input.source_texts` **必须且只能提供一个**，同时传或都不传都会失败。批量文本用 `list[str]`，输出保持相同标量/数组形状与顺序。
- **应用侧是"同字段多语义"**：`text` 在文本接口是原文、在批量接口是对象 `{"0":"...","1":"..."}`、在图片/文档接口是文件 URL。封装 SDK 时务必按接口分别建模，不要复用同一个 DTO。
- **模型侧 URL 有额外硬约束**：文件 URL **不能包含中文字符**；URL 无可识别后缀时需用 `input.ext.format_hint`（如 `pdf`、`image`）显式指定格式。

---

## 四、定制与干预能力对比

| 定制能力 | Qwen-MT（`qwen-mt-uni`） | 通义翻译应用（`ext`） |
| --- | --- | --- |
| 术语干预 | `ext.glossary`，最多 **100 组** `{"src","tgt"}`，以 **Prompt 术语表**方式生效（请求级） | `ext.terminologies`（请求级）+ **`TermEdit`/`TermQuery` 术语库持久化管理**（带 `termId`，支持 ADD/DELETE/MODIFY） |
| 术语作用域隔离 | 无对应字段，需业务侧自行按请求组装 | `ext.paramMap` 的 `bizUserId`、`bizType`，实现**按用户/按场景隔离** |
| 敏感词 | `ext.sensitives`，最多 **50 项**，**区分大小写**，完全匹配则保留原文且**不发送给模型** | `ext.sensitives` 敏感词过滤 |
| 领域/风格提示 | `ext.domainHint`，**仅支持英文**，最多 **200 个英文单词** | `ext.domainHint`，建议一段英文自然语言（如电商文案"简洁且不超过原文 1.2 倍长度"） |
| Few-shot 示例 | 未提供对应字段 | ✅ `ext.examples`（`src`/`tgt`） |
| 行业专家 agent | 未提供 | ✅ `ext.agent`：`game`/`medical`/`legal`/`ecom`/`twitter`/`reddit`/`mixlang`/`dongbei` 等，**需加白名单** |
| 图片主体保护 | `ext.config.imageSegment`（默认 `false`；`true` 时**跳过人物/商品/Logo 上的文字**） | 未提供同名开关；图片线返回坐标，可由业务侧自行筛选区域 |
| PDF 内图片处理 | 由统一流程处理 | `config.skipImgTrans` 开关（**语义存疑，见第七节**） |
| 双语对照输出 | 未提供 | ✅ `config.isBilingual` |

**结论**：请求级、轻量、"一次性带上术语和风格"的诉求，两条路都够用；**需要术语库长期沉淀、跨请求复用、按业务用户隔离、few-shot 或行业 agent**，应用路径明显更省事。

---

## 五、调用与工程接入差异

### 5.1 模型路径（`qwen-mt-uni`）

```bash
# 同步：小文本 / 图片 / 小文件
curl --location 'https://{WorkspaceId}.cn-beijing.maas.aliyuncs.com/api/v1/services/aigc/multimodal-generation/generation' \
--header "Authorization: Bearer $DASHSCOPE_API_KEY" \
--header 'Content-Type: application/json' \
--data '{"model":"qwen-mt-uni","input":{"fileUrl":"https://example.com/demo.jpg","target_lang":"zh"}}'
```

异步只需**追加一个请求头** `X-DashScope-Async: enable`，请求体完全不变——这是模型路径在工程上最大的便利：**同步/异步共用一套封装**。

响应判定顺序必须固定：

1. 顶层出现字符串 `code` → 失败，读 `code` + `message`；
2. 顶层存在 `output` → 成功，取 `output.Data`；
3. 异步场景：`task_status = SUCCEEDED` **只代表任务跑完**，还要判 `output.Success`，失败原因在 `output.Code` / `output.Message`。

### 5.2 应用路径（`AnyTrans`）

- 所有接口均为 `POST`，按能力选择路径；异步能力必须实现 **`Submit*` → 轮询 `Get*`** 的两段式流程，接口对成对出现。
- 采用阿里云 OpenAPI **ROA 签名风格**，通常通过阿里云 SDK 或签名工具链调用，与 DashScope 的 `Bearer` Token 模式**不通用**。
- 目前服务接入点**仅华北2（北京）**，但提供 **VPC 接入点** `anytrans-vpc.cn-beijing.aliyuncs.com`，内网调用/合规链路更友好。
- `workspaceId` 是必填公共参数，遗漏会直接失败。

### 5.3 工程成本对照

| 工程项 | Qwen-MT 路径 | 应用路径 |
| --- | --- | --- |
| SDK 复用 | 已有 DashScope / OpenAI SDK 可直接复用（文本线） | 需引入阿里云 OpenAPI SDK / 签名逻辑 |
| 接口封装数量 | 1 个端点覆盖全模态 | 文本/批量/长文本/HTML/图片/文档 + 术语管理，多接口 |
| 异步改造成本 | 加一个 Header | 每个能力单独的 submit/get 对接 |
| 内网 / VPC | 文档未列出 VPC 接入点 | ✅ 提供 VPC 接入点 |
| 前端接入 | 需自建前端链路 | ✅ JSSDK 即插即用 |
| 结果落盘 | `TranslatedFileUrl` **带签名有有效期**，必须及时下载转存 | 同样建议及时转存译后文件 |

---

## 六、适用场景建议

### 6.1 优先选择 Qwen-MT 翻译模型

1. **输入模态混杂且不可预知**：上传入口同时接受文本、PDF、PPT、图片、音频，希望服务端自动判模态、自动抽取与原格式重构 → `qwen-mt-uni` 单接口收敛。
2. **音频翻译/配音本地化**：`.mp3/.wav → .mp3`，时长 3 秒 ~ 60 分钟，这是应用路径不覆盖的能力。
3. **已有 DashScope / OpenAI 技术栈**：纯文本翻译直接用 `qwen-mt` 的 [OpenAI 兼容接口](../concepts/openai-compatible-api.md)，几乎零改造。
4. **批量字符串翻译且要求顺序稳定**：`list[str]` 入参、同形状同顺序出参，天然适配批处理管线。
5. **需要精细的图片主体保护**：`imageSegment = true` 跳过人物/商品/Logo 上的文字。
6. **需要按模态拆分的用量归因**：`usage` 中 `document_tokens`/`audio_tokens`/`character_tokens`/`image_tokens` 明细可直接用于内部成本分摊。

### 6.2 优先选择通义多模态翻译应用

1. **跨境电商图片多语种铺货**：图片接口 `targetLanguage` 传数组，**一次调用返回多语种**，并附文字坐标便于前端叠加/二次排版。
2. **网页/站点实时翻译**：JSSDK 即插即用，无需自建前端翻译链路；HTML 结构化翻译走 `SubmitHtmlTranslateTask`。
3. **企业术语治理**：需要术语库持久化（`TermEdit`/`TermQuery`、`termId`）、按 `bizUserId`/`bizType` 隔离术语。
4. **需要成本/质量分档**：实时链路用 `mt-flash` / 图片 `flash`（仅中英互译），高质量链路用 `mt-plus` / 图片 `general`（高精度、11 语种，官方建议优先）。
5. **交付要求双语对照**：文档翻译 `config.isBilingual` 直接产出对照稿，适合审校、合规留档。
6. **旧格式与专业格式文档**：原生支持 `.doc`、DITA，减少前置格式转换工作。
7. **强合规 / 内网调用**：使用 VPC 接入点。
8. **垂直行业文风**：游戏、医疗、法律、电商、社媒（twitter/reddit）、混合语种、东北话等 `ext.agent`（需申请白名单）。

### 6.3 场景 → 推荐路径速查

| 业务场景 | 推荐 | 理由 |
| --- | --- | --- |
| 音视频课程字幕/配音本地化 | `qwen-mt-uni`（异步） | 应用路径不支持音频 |
| 用户上传任意文件的通用翻译入口 | `qwen-mt-uni` | 自动判模态，接口最少 |
| 商品主图一次翻 8 个语种 | 应用图片线 `general` | 多目标语言 + 坐标 |
| 官网/帮助中心整站实时翻译 | 应用 JSSDK / HTML 异步接口 | 前端零成本 + 结构保真 |
| 合同/说明书双语审校稿 | 应用文档线 `mt-plus` + `isBilingual` | 双语对照 + 高保真 |
| 已有 OpenAI SDK 的聊天内容翻译 | `qwen-mt` OpenAI 兼容接口 | 改造成本最低 |
| 长期积累行业术语、多租户隔离 | 应用（`TermEdit` + `paramMap`） | 术语库持久化与作用域隔离 |
| 大批量 PDF/PPT 原格式回写 | `qwen-mt-uni` 异步 | 同扩展名回写 + 单接口批处理 |
| 内网/VPC 环境批量翻译 | 应用 VPC 接入点 | 模型侧未列出 VPC 接入点 |

---

## 七、技术选型参考（面向开发者）

### 7.1 决策路径

按以下顺序自问，命中即定：

1. **有音频吗？** → 有：`qwen-mt-uni`（异步）。
2. **要网页前端实时翻译吗？** → 要：应用 JSSDK。
3. **要图片一次返回多语种 / 要文字坐标吗？** → 要：应用图片线（`general` 优先）。
4. **要术语库持久化、按用户隔离、few-shot、行业 agent、双语对照吗？** → 要：应用路径。
5. **输入模态是否混杂不可预知？** → 是：`qwen-mt-uni`。
6. **以上都不强命中，且已有 DashScope/OpenAI 栈？** → 走 `qwen-mt` 纯文本接口，成本最低。
7. **必须走 VPC 内网？** → 应用路径。

### 7.2 混合架构建议

两条路径并非互斥，推荐按"模态 + 定制深度"分流，而不是全站二选一：

- **统一翻译网关**：业务侧只暴露一个内部翻译接口，网关内按模态与定制需求路由到模型端点或 `AnyTrans` 端点。
- **术语单一事实来源**：若术语在应用侧持久化（`TermEdit`），则在调用模型侧时由网关拉取术语并组装为 `ext.glossary`（注意 **100 组上限**），避免两套术语漂移。
- **统一产物存储**：两侧的文件结果 URL 都可能有有效期，网关统一下载转存到自有对象存储后再下发业务。
- **统一异步任务表**：模型侧 `task_id`（24 小时有效、禁止重复创建）与应用侧 `Submit/Get` 任务，抽象为同一张任务表 + 同一套轮询/退避策略。

### 7.3 接入检查清单

**模型路径（`qwen-mt-uni`）**

- [ ] `DASHSCOPE_API_KEY` 已配置；域名中 `{WorkspaceId}` 已替换为真实 Workspace ID。
- [ ] `fileUrl` 与 `source_texts` **严格二选一**。
- [ ] `target_lang` 必填；`source_lang` 留空以启用自动识别。
- [ ] `domainHint` **仅英文且 ≤200 词**；`sensitives` ≤50 项且区分大小写；`glossary` ≤100 组。
- [ ] 文件 URL **无中文字符**；无后缀 URL 已补 `format_hint`。
- [ ] 单文件 ≤**100 MB**、文档 ≤**200 页**、音频 **3 秒 ~ 60 分钟**。
- [ ] 旧版 `.doc`/`.ppt` 已转换为 `.docx`/`.pptx`。
- [ ] 异步：`task_status = SUCCEEDED` 后**再判 `output.Success`**；`task_id` 24 小时内复用，不重复建任务。
- [ ] `TranslatedFileUrl` 已及时下载转存。
- [ ] `usage` 明细已入库，用于成本归因。

**应用路径（`AnyTrans`）**

- [ ] 已按 ROA 风格完成签名/SDK 接入；`workspaceId` 必填参数已传。
- [ ] 接入点选择正确（公网 vs VPC），地域为华北2（北京）。
- [ ] `scene` 档位与业务 SLA 匹配（实时 flash / 质量 plus；图片优先 `general`）。
- [ ] 图片 `flash` 仅中英互译的限制已确认，多语种走 `general`。
- [ ] `text` 字段按接口语义正确填充（原文 / 批量对象 / 文件 URL）。
- [ ] 异步能力已实现 `Submit*` + `Get*` 两段式与超时/重试策略。
- [ ] `ext.agent` 已申请白名单后再上线。
- [ ] `config.skipImgTrans` 语义已实测确认（见下）。

### 7.4 已知风险与待确认项

| 项 | 说明 | 建议动作 |
| --- | --- | --- |
| `skipImgTrans` 语义歧义 | 应用文档中该字段描述为"是否翻译 PDF 文档中的图片"，与字段名 `skip=跳过` 语义**相反**，示例值为 `false` | 集成前用同一份含图 PDF 做 A/B 实测，或向技术支持确认，切勿凭字段名推断 |
| 计费口径 | 模型侧有明确 token 用量字段，应用侧原文档未展开单价 | 上线前以控制台定价/账单为准做成本压测，尤其图片多语种与长文档 |
| 图片能力重叠 | `qwen-mt-image` 与 `qwen-mt-uni` 图片能力重叠 | 混合模态项目统一用 `qwen-mt-uni`，避免维护两套图片链路 |
| 语种覆盖 | 应用图片 `general` 明确 11 语种、`flash` 仅中英；模型侧语种以语言代码/名称传入，未给出完整清单 | 小语种需求先做语种可用性验证再排期 |
| 地域限制 | 应用接入点目前仅华北2（北京） | 跨地域部署需评估网络时延与合规链路 |
| 结果 URL 时效 | 模型侧 `TranslatedFileUrl` 带签名有有效期；`task_id` 24 小时有效 | 建立"完成即转存"与任务过期兜底逻辑 |

---

## 八、一句话总结

> **模态广、接口少、已有 DashScope/OpenAI 栈 → 选 Qwen-MT（尤其 `qwen-mt-uni`）；控制细、要档位/术语库/多语种图片/网页 SDK/VPC → 选通义多模态翻译应用。** 两者可以共存，用统一翻译网关按模态与定制深度分流，是大多数中大型本地化项目的最优解。

---

## 相关文档

- Qwen-MT 翻译模型（模型选型、关键参数、同步/异步调用与限制）
- Qwen-MT-Uni API 参考（输入输出格式、`ext` 字段与响应结构）
- 通义多模态翻译官方应用概览（四条能力线与模型档位）
- 通义翻译 API 概览 / 服务接入点（`AnyTrans` 2025-07-07）
- TextTranslate、SubmitDocTranslateTask 等接口详情（`ext.agent` 白名单、`config` 字段）

## 被对比主题页

- [qwen mt translation models](../api/qwen-mt-translation-models.md)
- [agent development official application tongyi translate](../guides/agent-development-official-application-tongyi-translate.md)


