# agent development api aimiaobi 2023 08 01 dir wonderful pen creative articles

本页汇总 AI 妙笔（AiMiaoBi，API 版本 `2023-08-01`）「创作文章」目录下的全部 OpenAPI 接口，覆盖整篇写作、分步骤写作、文本加工（润色/续写/扩写/缩写/摘要/标题/翻译/文风改写/关键词抽取）、素材检索、智能配图与效果反馈。所有生成类接口均为 `POST` + SSE 流式返回，配置与查询类接口为普通 JSON 返回。接口清单见 [妙笔-创作文章](../../raw/_short/api-aimiaobi-2023-08-01-dir-wonderful-pen-creati-e71b73a5926a7710.md)。

## 接口总览

| 分类 | 接口 | 路径 / 说明 |
| --- | --- | --- |
| 整篇写作 | RunWritingV2 | `POST /quanmiao/aimiaobi/runWritingV2`，推荐使用 |
| 整篇写作 | RunWriting | `POST /quanmiao/aimiaobi/runWriting`，已过时 |
| 整篇写作 | RunAiHelperWriting | `POST /quanmiao/aimiaobi/runAiHelperWriting`，AI 助手写作（场景+文体+表单） |
| 整篇写作 | RunQuickWriting | 直接输入写作指令的快速写作 |
| 分步骤写作 | RunStepByStepWriting | `POST /quanmiao/miaobi/runStepByStepWriting`，大纲 + 摘编 + 成文 |
| 文本加工 | RunTextPolishing / RunContinueContent / RunExpandContent / RunAbbreviationContent / RunSummaryGenerate | 润色、续写、扩写、缩写、摘要 |
| 文本加工 | RunTitleGeneration / RunWriteToneGeneration / RunKeywordsExtractionGeneration / RunTranslateGeneration | 标题、文风改写、关键词抽取、翻译 |
| 素材与配置 | SearchNews / ListBuildConfigs | 互联网新闻检索、内置写作选项预设 |
| 智能配图 | GenerateImageTask / FetchImageTask | 异步提交配图任务 / 轮询取图 |
| 反馈 | FeedbackDialogue | 点赞点踩、标签与修正内容回传 |

## 通用调用约定

### 身份标识：WorkspaceId 与 AgentKey

- **生成类接口**（Run* 系列）统一使用 `WorkspaceId`（百炼业务空间 ID，形如 `llm-xxxxx`），必填。
- **配置/查询/配图/反馈类接口**（`SearchNews`、`ListBuildConfigs`、`GenerateImageTask`、`FetchImageTask`、`FeedbackDialogue`）使用 `AgentKey`（形如 `xxxx_p_efm`），必填。

> **注意**：同一目录下并存 `WorkspaceId` 与 `AgentKey` 两套空间标识，不可互换。集成时需按接口分别准备，参考 [ListBuildConfigs](../../raw/_short/api-aimiaobi-2023-08-01-listbuildconfigs-a6bef156747baddc.md) 与 [SearchNews](../../raw/_short/api-aimiaobi-2023-08-01-searchnews-2c347c0bb8002e65.md) 的入参定义。

### 会话与任务

- `TaskId`：任务/会话组唯一标识，**默认不传由系统生成**；后续请求复用同一 `TaskId` 即视为同一组多轮对话。`RunTextPolishing` 明确同一 TaskId 共享会话，**任务超时时间 12 小时**。
- `SessionId`：单轮对话 ID。在 `RunWritingV2` 中已标注过期、不推荐传递；`OriginSessionId` 用于「重新生成」时指向原始对话。
- `FeedbackDialogue` 仍以 `SessionId` 为必填，因此流式响应中的 `Header.SessionId` 需要落库保存。

### 鉴权

每个接口对应一个 RAM Action，命名规则为 `aimiaobi:<接口名>`，资源类型均为「全部资源 `*`」，无条件关键字与关联操作。例如 `aimiaobi:RunWritingV2`、`aimiaobi:SearchNews`。

> **注意**：文档中「访问级别」标注不统一：`RunContinueContent`、`RunExpandContent`、`RunAbbreviationContent`、`RunSummaryGenerate` 标为 `get`，但请求方法均为 `POST`；其余生成接口标为 `create`。按 Action 名授权即可，不必依赖访问级别字段。

## 核心写作接口

### RunWritingV2（推荐）

关键参数（详见 [RunWritingV2](../../raw/_short/api-aimiaobi-2023-08-01-runwritingv2-c908f14d478d0459.md)）：

| 参数 | 类型 | 必填 | 说明 |
| --- | --- | --- | --- |
| WorkspaceId | string | 是 | 业务空间 ID |
| TaskId | string | 否 | 多轮对话复用 |
| WritingScene | string | 否 | `government` 政务 / `media` 传媒 / `market` 营销 / `office` 办公 / `custom` 自定义 |
| WritingStyle | string | 否 | 文体 KEY，由 `ListWritingStyles` 获取 |
| PromptMode | string | 否 | 空 / `Template` / `PE` |
| Prompt | string | 否 | PromptMode 为空时使用 |
| WritingParams | map<string,string> | 否 | Template / PE 模式下使用 |
| DistributeWriting | boolean | 否 | 是否分步骤写作 |
| Step | string | 否 | `OutlineGenerate` 大纲生成 / `Writing` 写作 |
| Articles | array\<object\> | 否 | 引用文章（Title / Content 等） |

**PromptMode 三种用法：**

1. **留空**：只传 `Prompt`，推荐结构为「写作主题 + 写作篇幅 + 写作要求 + 禁止事项」。
2. **`Template`**：传 `WritingParams`，表单字段定义取自 `ListWritingStyles` 返回的 `.Data.TemplateDefine[].Fields`。
3. **`PE`（高级模式）**：传 `WritingParams`，固定两个字段——`topic`（必填，主题）、`prompt`（选填，其他写作要求）。

**分步骤写作**：`DistributeWriting=true` 时默认先生成大纲、再据此成文，通过 `Step` 切换阶段，两次请求复用同一 `TaskId`。

> **注意**：传入 `Articles` 后**联网检索不会执行**，`SearchSources` 相关参数随之失效。需要引用自有素材又需要联网时，应分轮次调用。

### RunAiHelperWriting

面向「场景 + 文体 + 表单」的 AI 助手写作，必填 `WorkspaceId`、`WritingScene`、`WritingStyle`、`Prompt`；可选 `PromptMode`（`PE` / `Template`）、`DistributeWriting`、`WritingParams`。响应 `Payload.Output.WritingParams` 会回传本轮解析出的写作参数，可作为下一轮表单入参，详见 [RunAiHelperWriting](../../raw/_short/api-aimiaobi-2023-08-01-runaihelperwriting-9e965c7e9fdbd13a.md)。

请求示例：

```json
{
  "WorkspaceId": "llm-xxx",
  "WritingScene": "office",
  "WritingStyle": "speech",
  "Prompt": "关于“人工智能伦理与社会影响”主题的演讲稿"
}
```

### RunStepByStepWriting

大纲 + 摘编的分步骤写作，必填 `WorkspaceId`、`Prompt`。写作配置集中在 `WritingConfig`：

- `Domain`：`media`（默认，传媒）/ `government`（公文）。
- `Scene`：传媒支持「新闻写作（默认）、新闻评论、通用文体」；公文支持「通知（默认）、通告、通报、请示、决定、函、通用文体」。
- `Step`：`OutlineGenerate`（大纲）→ `MiniDocSummary`（摘编）→ `Writing`（默认，成文）。
- `Keywords`：影响文章检索；`Tags`：文体、篇幅、输出语言等控制项（`Tag` + `Keyword`，如 `gcNumberSizeTag=10`）。
- `PromptTag`：`Theme` 主题、`Position` 立场、`NecessaryTips` 必要提示、`ReverseWords` 反向词。

> **注意**：该接口路径为 `/quanmiao/miaobi/runStepByStepWriting`（`miaobi` 而非 `aimiaobi`），与同目录其他接口不一致，手写 HTTP 请求时容易踩坑。若只需「大纲 → 成文」两阶段，优先用 `RunWritingV2` 的 `DistributeWriting` + `Step`。

### RunQuickWriting

必填 `WorkspaceId` 与 `Prompt`；可选 `TaskId`、`Articles`（Title / Content / Url）、`SearchSources`。搜索源 `Code` 取值：`SystemSearch`（系统内置）、`CustomSemanticSearch`（自建语义索引）、`ThirdSearch`（三方 API），配合 `DatasetName`（如 `QuarkCommonNews`）指定数据源。

> **注意**：[RunQuickWriting - 快速写作](../../raw/_short/api-aimiaobi-2023-08-01-runquickwriting-0e3b4ffec0852cef.md) 明确说明 OpenAPI 门户对 SSE 推理协议不兼容、无法直接调试，需通过 SDK（Java 异步 SDK）调用；这与各接口文档通用的「可在 OpenAPI Explorer 中直接运行」表述冲突。所有流式接口都应以 SDK 集成为准。此外该接口称「prompt 和 writingParams 二选一」，但参数表未列出 `WritingParams`，以最新 OpenAPI 元数据为准。

### RunWriting（已过时）

> **注意**：[RunWriting](../../raw/_short/api-aimiaobi-2023-08-01-runwriting-5e97e8ba3ea2e785.md) 文档首段已声明「该接口已过时，请参考 RunWritingV2」，但目录页仍将其列为可用接口。新接入一律使用 `RunWritingV2`；旧代码中的 `WritingConfig.Domain`（仅 media/government/market）、`Tags`、`UseSearch`、`ReferenceData` 需迁移为 V2 的 `WritingScene` / `WritingStyle` / `WritingParams` / `Articles`。

## 文本加工类接口

这一组接口均为 `POST /quanmiao/aimiaobi/<接口名小驼峰>`，返回 SSE 流。入参分两种形态：

**A. `Content` 形态**（单段文本，`WorkspaceId` + `Content` 必填）

| 接口 | 额外参数 | 备注 |
| --- | --- | --- |
| RunTextPolishing 润色 | `Prompt`（自定义润色要求）、`OriginContent`（原始文章）、`TaskId` | 同一 TaskId 共享会话，超时 12 小时 |
| RunContinueContent 续写 | 无 | 仅 `WorkspaceId` + `Content` |
| RunExpandContent 扩写 | `Prompt`（选填） | |
| RunAbbreviationContent 缩写 | `Prompt`（选填） | |
| RunSummaryGenerate 摘要 | `Prompt`（选填） | 例：`请为上述内容生成一段摘要，字数在100~200字以内。` |

**B. `ReferenceData.Contents` 形态**（正文列表，`WorkspaceId` + `ReferenceData.Contents` 必填）

| 接口 | `Prompt` | 其他 |
| --- | --- | --- |
| RunTitleGeneration 标题生成 | — | `TitleCount` 最多 10；`DeduplicatedTitles` 去重集合，全部标题合计 ≤ 5K 字 |
| RunKeywordsExtractionGeneration 关键词抽取 | 选填，自定义提示词 | `TaskId` 选填 |
| RunWriteToneGeneration 文风改写 | **必填**，文风词，如「抒情/豪放/含蓄/激动/亲切/励志」 | `TaskId` 选填 |
| RunTranslateGeneration 翻译 | **必填**，目标语种 code | `TaskId` 选填 |

`RunTranslateGeneration` 的 `Prompt` 取值：`English`、`Chinese`（简体中文）、`Japanese`、`Korean`、`Spanish`、`French`、`Portuguese`、`German`、`Italian`；源语言由系统自动识别。

> **注意**：接口名为「中英翻译」，但实际支持 9 种目标语言（见 [RunTranslateGeneration - 中英翻译](../../raw/_short/api-aimiaobi-2023-08-01-runtranslategeneration-2f8d19c9f2356b75.md)），不要按标题限制业务语种。

## 素材检索与内置配置

### SearchNews

按 Query 检索互联网新闻，分页返回。

- 必填 `AgentKey`；`SearchSources` 目前**仅支持 `QuarkCommonNews`**（夸克检索）。
- `Query` 检索词；`Page` 默认 1，`PageSize` 默认 10；`IncludeContent` 是否返回正文；`FilterNotNull` 是否过滤空内容。
- 必返回字段：`Title`、`Content`、`Url`、`DocUuid`、`PubTime`、`SearchSource`、`SearchSourceName`；`Author`、`Source`、`Summary`、`Tag` 可能缺失，需做空值兜底。

> **注意**：`ImageUrls` 与 `UpdateTime` 已不再返回，文档标注「不建议使用」，尽管示例 JSON 中仍保留这两个字段。新闻配图请改用 `GenerateImageTask`。

### ListBuildConfigs

获取「创作文章 → 直接生成」的内置预设选项（文体、篇幅、输出语言、生成篇数等）。

- 必填 `AgentKey`；`Type` 枚举 `media` / `government` / `market` / `office`；可选 `RegionId`。
- 返回 `Data[]`，每项含 `Tag`（如 `writingStyle`）、`TagDescription`（如「文体」）、`Keywords[]`（`Key` + `Description`）、`BuildIn`。
- `BuildIn=true` 的内置配置**没有 `Id` 字段**，解析时不要强依赖主键。

拿到的 `Tag` / `Keyword` 可直接用于 `RunWriting`、`RunStepByStepWriting` 的 `Tags` 数组。

## 智能配图（异步两步）

1. **提交**：`GenerateImageTask`，必填 `AgentKey`、`ParagraphList`（每项含 `Id` 段落 ID 与 `Content` 段落文本）、`Style`、`Size`、`ArticleTaskId`（无文章任务时可填 UUID）。
   - `Style` 枚举：`<auto>`（默认）、`<portrait>`、`<3d cartoon>`、`watercolor`、`<photography>`、`<flat illustration>`、`<sketch>`、`<oil painting>`、`<chinese painting>`、`<anime>`。
   - `Size` 枚举：`1024*1024`、`720*1280`、`1280*720`。
   - 返回 `Data.TaskList[]`，按输入段落 `Id` 关联 `TaskId`。
2. **轮询**：`FetchImageTask`，必填 `AgentKey`、`TaskIdList`、`ArticleTaskId`；返回 `Data.TaskInfoList[]`，含段落 `Id`、`TaskStatus` 与 `ImageList[]`（`Url`；失败时给 `Code`/`Message`，如 `NoData`）。

> **注意**：任务状态枚举在文档中拼写不一致——[GenerateImageTask - 生成智能配图任务](../../raw/_short/api-aimiaobi-2023-08-01-generateimagetask-081ae48bd13db383.md) 的入参说明为 `PENDING/RUNNING/SUSPENDED/SUCCEEDED/FAILED/UNKNOWN`，而返回值说明与示例（含 [FetchImageTask - 获取图片任务执行结果](../../raw/_short/api-aimiaobi-2023-08-01-fetchimagetask-31305890a48151ef.md)）使用 `SUCCESSED/PENDIN/RUNNIN/SUSPENDE/CANCELED`。建议同时兼容两套拼写，或以实际返回为准做容错映射。

## 效果反馈

`FeedbackDialogue` 用于回传生成质量：必填 `AgentKey`、`SessionId`；可选 `TaskId`（页面级 ID）、`Rating`（`thumbsUp` / `thumbsDown`）、`RatingTags`（单个标签 < 20 字）、`ModifiedResponse`（人工修改后的结果）、`CustomerResponse`（文字反馈）、`GoodText`。返回 `BaseResult`（`Code` / `Success` / `RequestId`）。

## 返回结构与流式处理

生成类接口统一为 `Header` + `Payload` 结构：

```json
{
  "Header": {
    "Event": "result-generated",
    "SessionId": "...",
    "TaskId": "...",
    "TraceId": "...",
    "ErrorCode": "",
    "ErrorMessage": ""
  },
  "Payload": {
    "Output": { "Text": "生成文本" },
    "Usage": { "InputTokens": 100, "OutputTokens": 100, "TotalTokens": 200 }
  },
  "RequestId": "...",
  "End": true
}
```

- **事件类型不统一**：`RunTextPolishing`、`RunQuickWriting` 使用 `task-started` / `task-finished` / `task-failed`；`RunContinueContent`、`RunExpandContent`、`RunAbbreviationContent`、`RunSummaryGenerate`、`RunAiHelperWriting` 使用 `result-generated`（部分带 `EventInfo`）。消费端应同时处理两类事件名。
- **结束判定**：部分接口提供顶层 `End`（true 表示输出完成），其余需依赖 `task-finished` 事件；建议「`End==true` 或收到结束/失败事件」双条件收敛。
- **失败判定**：不要只看 HTTP 200，需检查 `Header.ErrorCode` / `ErrorMessage`；`RunTitleGeneration` 等还额外返回顶层 `Code` / `Message` / `Success` / `HttpStatusCode`。
- **计量**：`Payload.Usage` 给出 `InputTokens` / `OutputTokens` / `TotalTokens`，用于成本统计。

> **注意**：多处示例数据自相矛盾，不可作为契约依据。例如 `RunQuickWriting` 示例中 `InputTokens=78`、`OutputTokens=34` 而 `TotalTokens=38`；多个接口「正常返回示例」里却填了 `ErrorCode: AccessForbid`、`Event: task-failed`、`StatusCode: 400`。请以字段定义与线上实际返回为准。

## 限制与注意事项清单

- **优先 V2**：整篇写作使用 `RunWritingV2`，避免接入已废弃的 `RunWriting`。
- **文体来源**：`WritingStyle` 必须来自 `ListWritingStyles`（位于「文体仿写」目录），不要硬编码中文文体名；`Template` 模式的表单字段同样由该接口的 `TemplateDefine[].Fields` 决定。
- **检索与引用互斥**：`RunWritingV2` 传 `Articles` 即关闭联网检索。
- **搜索源受限**：`SearchNews` 当前仅 `QuarkCommonNews`。
- **数量/长度上限**：标题生成 `TitleCount` ≤ 10，去重标题集合总字数 ≤ 5K；反馈标签单条 < 20 字。
- **会话时效**：`RunTextPolishing` 同 TaskId 会话 12 小时超时，长流程需重建 TaskId。
- **常见错误码**：`403 NoPermission`（`You are not authorized to perform this action.`）通常由 `WorkspaceId` / `AgentKey` 赋值错误或 RAM 未授权导致；`AccessForbid`、`InvalidParameter`、`Pop sign mismatch, please check.`（签名不匹配）也较常见。
- **变更频繁**：`RunTextPolishing` 在 2025-12-25、2025-12-29 均有入参与错误码变更，集成前建议核对 OpenAPI 元数据的最新变更历史。
- **前端嵌入替代方案**：全妙产品支持 iframe 嵌入（参见「客户对接_全妙公有云 iframe 定制方案」），若无需深度定制可省去 SSE 与签名对接成本。

## 来源文档

- [妙笔-创作文章](../../raw/_short/api-aimiaobi-2023-08-01-dir-wonderful-pen-creati-e71b73a5926a7710.md) · [官网](https://help.aliyun.com/zh/model-studio/api-aimiaobi-2023-08-01-dir-wonderful-pen-creative-articles)
- [RunAiHelperWriting](../../raw/_short/api-aimiaobi-2023-08-01-runaihelperwriting-9e965c7e9fdbd13a.md) · [官网](https://help.aliyun.com/zh/model-studio/api-aimiaobi-2023-08-01-runaihelperwriting)
- [RunWritingV2](../../raw/_short/api-aimiaobi-2023-08-01-runwritingv2-c908f14d478d0459.md) · [官网](https://help.aliyun.com/zh/model-studio/api-aimiaobi-2023-08-01-runwritingv2)
- [RunWriting](../../raw/_short/api-aimiaobi-2023-08-01-runwriting-5e97e8ba3ea2e785.md) · [官网](https://help.aliyun.com/zh/model-studio/api-aimiaobi-2023-08-01-runwriting)
- [RunStepByStepWriting](../../raw/_short/api-aimiaobi-2023-08-01-runstepbystepwriting-4ff99b2db5069654.md) · [官网](https://help.aliyun.com/zh/model-studio/api-aimiaobi-2023-08-01-runstepbystepwriting)
- [RunTextPolishing - 润色](../../raw/_short/api-aimiaobi-2023-08-01-runtextpolishing-d2237dfca46f820a.md) · [官网](https://help.aliyun.com/zh/model-studio/api-aimiaobi-2023-08-01-runtextpolishing)
- [RunTranslateGeneration - 中英翻译](../../raw/_short/api-aimiaobi-2023-08-01-runtranslategeneration-2f8d19c9f2356b75.md) · [官网](https://help.aliyun.com/zh/model-studio/api-aimiaobi-2023-08-01-runtranslategeneration)
- [RunKeywordsExtractionGeneration - 关键词抽取](../../raw/_short/api-aimiaobi-2023-08-01-runkeywordsextractiongen-5ec2ef5a48d0ee19.md) · [官网](https://help.aliyun.com/zh/model-studio/api-aimiaobi-2023-08-01-runkeywordsextractiongeneration)
- [RunContinueContent - 内容续写](../../raw/_short/api-aimiaobi-2023-08-01-runcontinuecontent-ab23bb7881b05f49.md) · [官网](https://help.aliyun.com/zh/model-studio/api-aimiaobi-2023-08-01-runcontinuecontent)
- [RunWriteToneGeneration - 文风改写](../../raw/_short/api-aimiaobi-2023-08-01-runwritetonegeneration-4e42ab315d97d32e.md) · [官网](https://help.aliyun.com/zh/model-studio/api-aimiaobi-2023-08-01-runwritetonegeneration)
- [RunExpandContent - 内容扩写](../../raw/_short/api-aimiaobi-2023-08-01-runexpandcontent-9ef545004396e6b9.md) · [官网](https://help.aliyun.com/zh/model-studio/api-aimiaobi-2023-08-01-runexpandcontent)
- [RunAbbreviationContent - 内容缩写](../../raw/_short/api-aimiaobi-2023-08-01-runabbreviationcontent-16382e8e5c8d6a6a.md) · [官网](https://help.aliyun.com/zh/model-studio/api-aimiaobi-2023-08-01-runabbreviationcontent)
- [SearchNews](../../raw/_short/api-aimiaobi-2023-08-01-searchnews-2c347c0bb8002e65.md) · [官网](https://help.aliyun.com/zh/model-studio/api-aimiaobi-2023-08-01-searchnews)
- [RunQuickWriting - 快速写作](../../raw/_short/api-aimiaobi-2023-08-01-runquickwriting-0e3b4ffec0852cef.md) · [官网](https://help.aliyun.com/zh/model-studio/api-aimiaobi-2023-08-01-runquickwriting)
- [ListBuildConfigs](../../raw/_short/api-aimiaobi-2023-08-01-listbuildconfigs-a6bef156747baddc.md) · [官网](https://help.aliyun.com/zh/model-studio/api-aimiaobi-2023-08-01-listbuildconfigs)
- [RunSummaryGenerate - 摘要生成](../../raw/_short/api-aimiaobi-2023-08-01-runsummarygenerate-4842711c2c69d073.md) · [官网](https://help.aliyun.com/zh/model-studio/api-aimiaobi-2023-08-01-runsummarygenerate)
- [FetchImageTask - 获取图片任务执行结果](../../raw/_short/api-aimiaobi-2023-08-01-fetchimagetask-31305890a48151ef.md) · [官网](https://help.aliyun.com/zh/model-studio/api-aimiaobi-2023-08-01-fetchimagetask)
- [FeedbackDialogue - 反馈对话](../../raw/_short/api-aimiaobi-2023-08-01-feedbackdialogue-924bdb6696987000.md) · [官网](https://help.aliyun.com/zh/model-studio/api-aimiaobi-2023-08-01-feedbackdialogue)
- [GenerateImageTask - 生成智能配图任务](../../raw/_short/api-aimiaobi-2023-08-01-generateimagetask-081ae48bd13db383.md) · [官网](https://help.aliyun.com/zh/model-studio/api-aimiaobi-2023-08-01-generateimagetask)
- [RunTitleGeneration - 标题生成](../../raw/_short/api-aimiaobi-2023-08-01-runtitlegeneration-a6c45cae66bbca21.md) · [官网](https://help.aliyun.com/zh/model-studio/api-aimiaobi-2023-08-01-runtitlegeneration)


