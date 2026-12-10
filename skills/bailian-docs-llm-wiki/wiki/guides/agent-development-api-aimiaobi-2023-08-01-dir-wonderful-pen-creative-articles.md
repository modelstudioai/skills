# agent development api aimiaobi 2023 08 01 dir wonderful pen creative articles

本页汇总 AiMiaoBi（AI 妙笔）`2023-08-01` 版本下「创作文章」目录的全部 OpenAPI，覆盖整篇写作、分步骤写作、文本加工（润色/扩写/缩写/续写/改写/摘要/标题/关键词/翻译）、素材检索、智能配图与效果反馈。这些接口均为百炼全妙解决方案的一部分，绝大多数生成类接口以 SSE 流式返回，统一使用 `Header` + `Payload` 响应结构。完整接口目录见 [妙笔-创作文章](../../raw/_short/api-aimiaobi-2023-08-01-dir-wonderful-pen-creati-e71b73a5926a7710.md)。

## 接口清单与能力

### 整篇写作

| 接口 | 请求路径 | 说明 |
| --- | --- | --- |
| RunWritingV2 | `POST /quanmiao/aimiaobi/runWritingV2` | 智能写作，推荐入口，支持模板/PE 模式与分步骤写作 |
| RunWriting | `POST /quanmiao/aimiaobi/runWriting` | 直接写作，**已过时** |
| RunStepByStepWriting | `POST /quanmiao/miaobi/runStepByStepWriting` | 大纲 + 摘编的分步骤写作 |
| RunAiHelperWriting | `POST /quanmiao/aimiaobi/runAiHelperWriting` | AI 助手写作，按场景 + 文体表单帮写 |
| RunQuickWriting | 见文档 | 直接输入写作指令快速成文，可指定搜索源 |

> **注意**：[RunWriting](../../raw/_short/api-aimiaobi-2023-08-01-runwriting-5e97e8ba3ea2e785.md) 明确标注已过时，新接入请直接使用 [RunWritingV2](../../raw/_short/api-aimiaobi-2023-08-01-runwritingv2-c908f14d478d0459.md)。两者的参数结构不同：旧版用 `WritingConfig.Domain` + `Tags`，新版用 `WritingScene` + `WritingStyle` + `PromptMode` + `WritingParams`。

> **注意**：`RunStepByStepWriting` 的路径前缀是 `/quanmiao/miaobi/`，与其余接口的 `/quanmiao/aimiaobi/` 不一致，拼接 URL 时不要统一替换。

### 文本加工类

| 接口 | 路径后缀 | 必填入参 | 可选控制 |
| --- | --- | --- | --- |
| RunTextPolishing（润色） | `runTextPolishing` | `WorkspaceId`、`Content` | `Prompt`（润色要求）、`OriginContent`、`TaskId` |
| RunExpandContent（扩写） | `runExpandContent` | `WorkspaceId`、`Content` | `Prompt` |
| RunAbbreviationContent（缩写） | `runAbbreviationContent` | `WorkspaceId`、`Content` | `Prompt` |
| RunContinueContent（续写） | `runContinueContent` | `WorkspaceId`、`Content` | — |
| RunSummaryGenerate（摘要） | `runSummaryGenerate` | `WorkspaceId`、`Content` | `Prompt`（如限定字数） |
| RunTitleGeneration（标题） | `runTitleGeneration` | `WorkspaceId`、`ReferenceData.Contents` | `TitleCount`、`DeduplicatedTitles`、`TaskId` |
| RunKeywordsExtractionGeneration（关键词） | `runKeywordsExtractionGeneration` | `WorkspaceId`、`ReferenceData.Contents` | `Prompt`、`TaskId` |
| RunWriteToneGeneration（文风改写） | `runWriteToneGeneration` | `WorkspaceId`、`ReferenceData.Contents`、`Prompt`（文风） | `TaskId` |
| RunTranslateGeneration（翻译） | `runTranslateGeneration` | `WorkspaceId`、`ReferenceData.Contents`、`Prompt`（目标语种） | `TaskId` |

所有路径前缀为 `/quanmiao/aimiaobi/`，方法均为 `POST`。

### 辅助类

- **SearchNews**：按 Query 检索互联网新闻素材，分页返回 `Title`/`Content`/`Url`/`PubTime`/`DocUuid` 等。
- **ListBuildConfigs**：获取文体、篇幅、输出语言、篇数等内置预设选项（`Tag` + `Keywords`）。
- **GenerateImageTask / FetchImageTask**：按段落异步生成配图，再轮询取结果。
- **FeedbackDialogue**：对某轮生成结果点赞/点踩并提交修改建议。

## 关键参数

### 身份标识：WorkspaceId 与 AgentKey

- 写作与文本加工类接口使用 **`WorkspaceId`**（百炼业务空间 ID，形如 `llm-xxxxx`）。
- `SearchNews`、`ListBuildConfigs`、`GenerateImageTask`、`FetchImageTask`、`FeedbackDialogue` 使用 **`AgentKey`**（形如 `xxxxx_p_efm`）。

> **注意**：同一目录内两套空间标识并存，属于历史遗留。调用前务必按具体接口文档确认字段名，混用会返回 `403 NoPermission`（提示「请检查 workspaceId 的赋值」）。

### RunWritingV2 的三种 Prompt 模式

`PromptMode` 决定入参组合，详见 [RunWritingV2](../../raw/_short/api-aimiaobi-2023-08-01-runwritingv2-c908f14d478d0459.md)：

| PromptMode | 需传参数 | 说明 |
| --- | --- | --- |
| 空 | `Prompt` | 推荐格式：写作主题 + 写作篇幅 + 写作要求 + 禁止事项 |
| `Template` | `WritingParams` | 表单字段定义取自 `ListWritingStyles` 的 `.Data.TemplateDefine[].Fields`，key/value 均为字符串 |
| `PE` | `WritingParams` | 固定两个字段：`topic`（必填，主题）、`prompt`（选填，其他要求） |

其他要点：

- `WritingScene`：`government`（政务）、`media`（传媒）、`market`（营销）、`office`（办公）、`custom`（自定义）。
- `WritingStyle`：文体 KEY，通过 `ListWritingStyles` 获取对应场景下的可用列表。
- `DistributeWriting=true` 时配合 `Step` 使用：`OutlineGenerate`（大纲）→ `Writing`（正文）。
- `Articles`：传入引用文章后**不再触发联网检索**，`SearchSources` 等参数随之失效。
- `TaskId`：默认由系统生成；后续请求复用同一 `TaskId` 表示同一组多轮对话。

### 分步骤写作（RunStepByStepWriting）

`Step` 支持三档：`OutlineGenerate`（大纲）、`MiniDocSummary`（摘编）、`Writing`（默认，成文）。`WritingConfig.Domain` 仅支持 `media`（默认）与 `government`；`Scene` 在传媒下为「新闻写作/新闻评论/通用文体」，公文下为「通知/通告/通报/请示/决定/函/通用文体」。`Keywords` 会影响素材检索，`PromptTag` 可设置 `Theme`、`Position`、`NecessaryTips`、`ReverseWords`。

### 翻译语种

`RunTranslateGeneration` 的 `Prompt` 传目标语种英文名，源语言自动识别：`English`、`Chinese`、`Japanese`、`Korean`、`Spanish`、`French`、`Portuguese`、`German`、`Italian`。

> **注意**：接口标题为「中英翻译」，但 [RunTranslateGeneration - 中英翻译](../../raw/_short/api-aimiaobi-2023-08-01-runtranslategeneration-2f8d19c9f2356b75.md) 实际支持 9 种目标语言，标题为历史命名，以参数表为准。

### 配图参数

`GenerateImageTask` 必填 `AgentKey`、`ParagraphList`（`Id` + `Content`）、`Style`、`Size`、`ArticleTaskId`（无文章时可填 UUID）。

- `Style`：`<auto>`、`<portrait>`、`<3d cartoon>`、`watercolor`、`<photography>`、`<flat illustration>`、`<sketch>`、`<oil painting>`、`<chinese painting>`、`<anime>`。
- `Size`：`1024*1024`、`720*1280`、`1280*720`。
- 返回 `Data.TaskList[].TaskId`，再用 `FetchImageTask`（`TaskIdList` + `ArticleTaskId`）拉取 `ImageList[].Url`。

> **注意**：配图任务状态枚举在文档中前后不一致——`GenerateImageTask` 请求参数处写作 `PENDING/RUNNING/SUSPENDED/SUCCEEDED/FAILED/UNKNOWN`，而返回参数与 `FetchImageTask` 处写作 `SUCCESSED/FAILED/CANCELED/PENDIN/SUSPENDE/RUNNIN`。建议以实际返回值为准做兼容匹配，不要硬编码单一拼写。

## 使用方式

### 调用与鉴权

1. 在 RAM 权限策略的 `Action` 中授予对应权限点，命名规则为 `aimiaobi:<接口名>`，例如 `aimiaobi:RunWritingV2`、`aimiaobi:SearchNews`。所有接口的资源类型均为「全部资源」，不支持资源级授权。
2. 可在 OpenAPI Explorer 中调试并自动生成 SDK 示例。
3. 生成类接口为 SSE 流式协议，需使用异步 SDK 消费事件流。

> **注意**：[RunQuickWriting - 快速写作](../../raw/_short/api-aimiaobi-2023-08-01-runquickwriting-0e3b4ffec0852cef.md) 指出 OpenAPI 门户当前不兼容 SSE 推理协议，无法直接在门户调试，需通过 SDK（Java 异步 SDK）调用。其他流式接口同理。

### 典型流程

```text
ListBuildConfigs / ListWritingStyles   → 获取文体、篇幅等可选项
SearchNews                             → 检索素材（可选）
RunWritingV2 (DistributeWriting=true, Step=OutlineGenerate)
RunWritingV2 (Step=Writing)            → 复用同一 TaskId
RunTextPolishing / RunTitleGeneration  → 后处理
GenerateImageTask → FetchImageTask     → 配图（轮询）
FeedbackDialogue                       → 质量反馈
```

### 响应结构

生成类接口统一返回：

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

- `Event` 常见取值：`task-started`（开始）、`result-generated`（生成中）、`task-finished`（结束）、`task-failed`（失败）。
- `End=true` 表示流式输出结束（部分接口提供该字段）。
- `Usage` 用于统计 Token 消耗；`TraceId` 用于排障。
- 非流式接口（SearchNews、ListBuildConfigs、配图、FeedbackDialogue）返回 `Code`/`Message`/`Success`/`HttpStatusCode` + `Data` 的普通结构。

> **注意**：多篇文档的「正常返回示例」中把 `ErrorCode` 填成了 `AccessForbid`、`403`、`Event` 填成 `task-failed`，这只是字段占位示例，并非成功响应的真实取值。判断成功请以 `Success`、`HttpStatusCode` 与 `Event` 的实际值为准。

## 限制和注意事项

- **会话与任务**：`TaskId` 相同的请求视为同一组对话；`RunTextPolishing` 明确同一 `TaskId` 的会话超时时间为 **12 小时**。`SessionId` 表示单轮对话，`OriginSessionId` 用于重新生成时指向原始对话。
- **SessionId 弃用**：`RunWritingV2` 中 `SessionId` 已标注「已过期，不推荐传递」，但 `RunWriting`、`RunStepByStepWriting`、`FeedbackDialogue` 仍在使用（`FeedbackDialogue` 中为必填）。新链路请依赖 `TaskId` 组织多轮。
- **标题生成**：`TitleCount` 最大 10；`DeduplicatedTitles` 中所有标题合计不超过 5K 字。
- **素材检索**：`SearchNews` 目前仅支持互联网搜索，`SearchSources` 仅支持 `QuarkCommonNews`；`PageSize` 默认 10，`Page` 默认 1。返回中的 `ImageUrls` 与 `UpdateTime` 已不再返回，请勿依赖。
- **引用文章与联网互斥**：`RunWritingV2`、`RunQuickWriting` 传入 `Articles` 后不再联网检索。
- **搜索源类型**：`RunQuickWriting` 的 `SearchSources[].Code` 支持 `SystemSearch`（系统内置）、`CustomSemanticSearch`（自建语义索引）、`ThirdSearch`（三方 API），配合 `DatasetName` 指定数据源。
- **访问级别标注不一致**：`RunContinueContent`、`RunExpandContent`、`RunAbbreviationContent`、`RunSummaryGenerate` 在授权表中标为 `get`，其余生成接口标为 `create`，但请求方法统一为 `POST`。配置 RAM 策略时按接口名授权即可，不必依据访问级别推断 HTTP 方法。
- **必填标注冲突**：`RunQuickWriting` 的 `Prompt` 标为必填，描述却写「[prompt](prompt.md) 和 writingParams 二选一」，实际接入建议按二选一逻辑做参数校验并以联调结果为准。
- **错误码**：多数接口共有 `403 NoPermission`（`You are not authorized to perform this action.`），通常由 `WorkspaceId`/`AgentKey` 错误或未授权导致；更多错误码见 AiMiaoBi 错误中心。
- **前端嵌入**：全妙产品支持 iframe 嵌入，写作类接口文档均指向「客户对接_全妙公有云 iframe 定制方案」，需要页面级集成时优先评估该方案而非自行拼装 UI。

## 来源文档

- [妙笔-创作文章](../../raw/_short/api-aimiaobi-2023-08-01-dir-wonderful-pen-creati-e71b73a5926a7710.md) · [官网](https://help.aliyun.com/zh/model-studio/api-aimiaobi-2023-08-01-dir-wonderful-pen-creative-articles)
- [RunAiHelperWriting](../../raw/_short/api-aimiaobi-2023-08-01-runaihelperwriting-9e965c7e9fdbd13a.md) · [官网](https://help.aliyun.com/zh/model-studio/api-aimiaobi-2023-08-01-runaihelperwriting)
- [RunWriting](../../raw/_short/api-aimiaobi-2023-08-01-runwriting-5e97e8ba3ea2e785.md) · [官网](https://help.aliyun.com/zh/model-studio/api-aimiaobi-2023-08-01-runwriting)
- [RunWritingV2](../../raw/_short/api-aimiaobi-2023-08-01-runwritingv2-c908f14d478d0459.md) · [官网](https://help.aliyun.com/zh/model-studio/api-aimiaobi-2023-08-01-runwritingv2)
- [RunStepByStepWriting](../../raw/_short/api-aimiaobi-2023-08-01-runstepbystepwriting-4ff99b2db5069654.md) · [官网](https://help.aliyun.com/zh/model-studio/api-aimiaobi-2023-08-01-runstepbystepwriting)
- [RunTranslateGeneration - 中英翻译](../../raw/_short/api-aimiaobi-2023-08-01-runtranslategeneration-2f8d19c9f2356b75.md) · [官网](https://help.aliyun.com/zh/model-studio/api-aimiaobi-2023-08-01-runtranslategeneration)
- [RunTextPolishing - 润色](../../raw/_short/api-aimiaobi-2023-08-01-runtextpolishing-d2237dfca46f820a.md) · [官网](https://help.aliyun.com/zh/model-studio/api-aimiaobi-2023-08-01-runtextpolishing)
- [RunKeywordsExtractionGeneration - 关键词抽取](../../raw/_short/api-aimiaobi-2023-08-01-runkeywordsextractiongen-5ec2ef5a48d0ee19.md) · [官网](https://help.aliyun.com/zh/model-studio/api-aimiaobi-2023-08-01-runkeywordsextractiongeneration)
- [RunContinueContent - 内容续写](../../raw/_short/api-aimiaobi-2023-08-01-runcontinuecontent-ab23bb7881b05f49.md) · [官网](https://help.aliyun.com/zh/model-studio/api-aimiaobi-2023-08-01-runcontinuecontent)
- [RunWriteToneGeneration - 文风改写](../../raw/_short/api-aimiaobi-2023-08-01-runwritetonegeneration-4e42ab315d97d32e.md) · [官网](https://help.aliyun.com/zh/model-studio/api-aimiaobi-2023-08-01-runwritetonegeneration)
- [RunTitleGeneration - 标题生成](../../raw/_short/api-aimiaobi-2023-08-01-runtitlegeneration-a6c45cae66bbca21.md) · [官网](https://help.aliyun.com/zh/model-studio/api-aimiaobi-2023-08-01-runtitlegeneration)
- [RunSummaryGenerate - 摘要生成](../../raw/_short/api-aimiaobi-2023-08-01-runsummarygenerate-4842711c2c69d073.md) · [官网](https://help.aliyun.com/zh/model-studio/api-aimiaobi-2023-08-01-runsummarygenerate)
- [RunAbbreviationContent - 内容缩写](../../raw/_short/api-aimiaobi-2023-08-01-runabbreviationcontent-16382e8e5c8d6a6a.md) · [官网](https://help.aliyun.com/zh/model-studio/api-aimiaobi-2023-08-01-runabbreviationcontent)
- [SearchNews](../../raw/_short/api-aimiaobi-2023-08-01-searchnews-2c347c0bb8002e65.md) · [官网](https://help.aliyun.com/zh/model-studio/api-aimiaobi-2023-08-01-searchnews)
- [RunQuickWriting - 快速写作](../../raw/_short/api-aimiaobi-2023-08-01-runquickwriting-0e3b4ffec0852cef.md) · [官网](https://help.aliyun.com/zh/model-studio/api-aimiaobi-2023-08-01-runquickwriting)
- [ListBuildConfigs](../../raw/_short/api-aimiaobi-2023-08-01-listbuildconfigs-a6bef156747baddc.md) · [官网](https://help.aliyun.com/zh/model-studio/api-aimiaobi-2023-08-01-listbuildconfigs)
- [GenerateImageTask - 生成智能配图任务](../../raw/_short/api-aimiaobi-2023-08-01-generateimagetask-081ae48bd13db383.md) · [官网](https://help.aliyun.com/zh/model-studio/api-aimiaobi-2023-08-01-generateimagetask)
- [FetchImageTask - 获取图片任务执行结果](../../raw/_short/api-aimiaobi-2023-08-01-fetchimagetask-31305890a48151ef.md) · [官网](https://help.aliyun.com/zh/model-studio/api-aimiaobi-2023-08-01-fetchimagetask)
- [FeedbackDialogue - 反馈对话](../../raw/_short/api-aimiaobi-2023-08-01-feedbackdialogue-924bdb6696987000.md) · [官网](https://help.aliyun.com/zh/model-studio/api-aimiaobi-2023-08-01-feedbackdialogue)
- [RunExpandContent - 内容扩写](../../raw/_short/api-aimiaobi-2023-08-01-runexpandcontent-9ef545004396e6b9.md) · [官网](https://help.aliyun.com/zh/model-studio/api-aimiaobi-2023-08-01-runexpandcontent)


