# agent development api aimiaobi 2023 08 01 dir wonderful pen creative articles

妙笔（AiMiaoBi）创作文章 API 目录提供了基于阿里云百炼平台的智能写作全套接口，涵盖文章生成、内容编辑、翻译、配图及素材检索等能力。所有接口属于 `AiMiaoBi/2023-08-01` 版本，采用 POST 请求 + SSE 流式响应模式，适用于政务、传媒、营销、办公等多种写作场景。开发者需先获取业务空间 ID（WorkspaceId 或 AgentKey），并通过 RAM 授权对应 Action 后方可调用。

---

## 接口总览

根据 [妙笔-创作文章](../../raw/_short/api-aimiaobi-2023-08-01-dir-wonderful-pen-creati-e71b73a5926a7710.md) 目录，本模块共包含 19 个接口，按功能分为以下几类：

### 核心写作接口

| 接口 | 路径 | 说明 |
|------|------|------|
| **RunWritingV2** | `/quanmiao/aimiaobi/runWritingV2` | 智能写作（推荐），支持模板/PE/自由提示词三种模式 |
| **RunAiHelperWriting** | `/quanmiao/aimiaobi/runAiHelperWriting` | AI 助手写作，面向特定场景+文体的帮写 |
| **RunQuickWriting** | — | 快速写作，直接输入指令即可生成 |
| **RunStepByStepWriting** | `/quanmiao/miaobi/runStepByStepWriting` | 分步骤写作（大纲→摘编→成文） |
| RunWriting | `/quanmiao/aimiaobi/runWriting` | ⚠️ 已过时，请迁移至 RunWritingV2 |

> **注意**：[RunWriting](../../raw/_short/api-aimiaobi-2023-08-01-runwriting-5e97e8ba3ea2e785.md) 文档明确标注"该接口已过时"，新接入应使用 RunWritingV2。RunWritingV2 中 `SessionId` 参数也已标记为过期，多轮对话请使用 `TaskId` 关联。

### 内容编辑接口

| 接口 | 功能 | 核心入参 |
|------|------|----------|
| RunTextPolishing | 文本润色 | `Content`（必填）、`Prompt`（润色要求） |
| RunContinueContent | 内容续写 | `Content`（必填） |
| RunExpandContent | 内容扩写 | `Content`（必填）、`Prompt`（可选） |
| RunAbbreviationContent | 内容缩写 | `Content`（必填）、`Prompt`（可选） |
| RunWriteToneGeneration | 文风改写 | `ReferenceData.Contents`（必填）、`Prompt`（文风关键词） |
| RunTranslateGeneration | 中英翻译（支持 9 种语言） | `ReferenceData.Contents`（必填）、`Prompt`（目标语言） |

### 辅助生成接口

| 接口 | 功能 |
|------|------|
| RunTitleGeneration | 标题生成（最多 10 个，支持去重） |
| RunSummaryGenerate | 摘要生成 |
| RunKeywordsExtractionGeneration | 关键词抽取 |

### 素材与配图接口

| 接口 | 功能 |
|------|------|
| SearchNews | 互联网新闻检索（当前仅支持 QuarkCommonNews 源） |
| GenerateImageTask | 异步智能配图任务提交 |
| FetchImageTask | 查询配图任务结果 |

### 配置与反馈接口

| 接口 | 功能 |
|------|------|
| ListBuildConfigs | 获取系统预设选项（文体、篇幅、语言等） |
| FeedbackDialogue | 对生成内容进行点赞/点踩反馈 |

---

## 关键参数说明

### 公共参数

- **WorkspaceId** / **AgentKey**：业务空间标识。写作类接口使用 `WorkspaceId`（格式如 `llm-xxxxx`），素材/配图/反馈类接口使用 `AgentKey`（格式如 `xxxxx_p_efm`）。两者获取方式不同，请参考百炼控制台。
- **TaskId**：任务唯一 ID，系统自动生成。多轮对话中复用同一 TaskId 可保持上下文关联。任务超时时间为 12 小时（参见 [RunTextPolishing - 润色](../../raw/_short/api-aimiaobi-2023-08-01-runtextpolishing-d2237dfca46f820a.md)）。

### RunWritingV2 的 PromptMode 详解

根据 [RunWritingV2](../../raw/_short/api-aimiaobi-2023-08-01-runwritingv2-c908f14d478d0459.md)，`PromptMode` 决定输入方式：

| PromptMode 值 | 输入方式 | 说明 |
|---------------|----------|------|
| 空（不传） | 传 `Prompt` | 推荐格式：写作主题 + 篇幅 + 要求 + 禁止事项 |
| `Template` | 传 `WritingParams`（字典） | 表单字段定义通过 `ListWritingStyles` 接口获取 |
| `PE` | 传 `WritingParams`，固定两个字段 | `topic`（必填）+ `prompt`（选填，其他写作要求） |

### 写作场景枚举

`WritingScene` 支持以下值：
- `government` — 政务
- `media` — 传媒
- `market` — 营销
- `office` — 办公
- `custom` — 自定义

### 分步骤写作

设置 `DistributeWriting=true` 后，通过 `Step` 参数控制阶段：
- `OutlineGenerate` — 生成大纲
- `MiniDocSummary` — 生成摘编（仅 RunStepByStepWriting 支持）
- `Writing` — 根据大纲生成文章

### 翻译支持语种

RunTranslateGeneration 的 `Prompt` 字段接受目标语言标识：English、Chinese、Japanese、Korean、Spanish、French、Portuguese、German、Italian。源语言由系统自动识别。

### 配图风格与尺寸

GenerateImageTask 支持的 `Style` 枚举：`<auto>`、`<portrait>`、`<3d cartoon>`、`watercolor`、`<photography>`、`<flat illustration>`、`<sketch>`、`<oil painting>`、`<chinese painting>`、`<anime>`。

`Size` 枚举：`1024*1024`、`720*1280`、`1280*720`。

---

## 使用方式

### 请求协议

所有接口均为 HTTP POST，响应采用 **SSE（Server-Sent Events）** 流式协议。响应结构统一为：

```json
{
  "Header": {
    "Event": "result-generated",
    "SessionId": "...",
    "TaskId": "...",
    "TraceId": "..."
  },
  "Payload": {
    "Output": { "Text": "生成内容..." },
    "Usage": { "InputTokens": 256, "OutputTokens": 1024, "TotalTokens": 1280 }
  },
  "RequestId": "..."
}
```

SSE 事件类型包括：`task-started`（开始）、`result-generated`（生成中）、`task-finished`（结束）、`task-failed`（失败）。部分接口返回 `End: true` 标识流结束。

### SDK 调用

> **注意**：OpenAPI Explorer 门户目前对 SSE 推理协议不兼容，无法直接在线调试写作类接口。建议使用 Java 异步 SDK 进行调用，具体参考妙笔最佳实践文档。

### 典型调用流程

1. 调用 `ListBuildConfigs` 或 `ListWritingStyles` 获取可用文体和配置项
2. 调用 `RunWritingV2`（或 `RunAiHelperWriting`）生成文章
3. 如需编辑，调用润色/续写/扩写/缩写等接口，传入相同 `TaskId` 保持上下文
4. 如需配图，调用 `GenerateImageTask` 提交异步任务，再轮询 `FetchImageTask` 获取结果
5. 可选调用 `FeedbackDialogue` 反馈生成质量

### iframe 嵌入

全妙产品支持 iframe 嵌入方式集成，无需自行对接全部 API，适合快速接入场景。

---

## 限制与注意事项

1. **权限要求**：每个接口对应独立的 RAM Action（如 `aimiaobi:RunWritingV2`），需在权限策略中显式授权，否则返回 403 `NoPermission`。
2. **Articles 参数与联网检索互斥**：在 RunWritingV2 中传递 `Articles`（引用文章）后，系统将跳过联网检索，`SearchSources` 参数失效。
3. **标题生成上限**：`RunTitleGeneration` 的 `TitleCount` 最大为 10；`DeduplicatedTitles` 中所有标题总字数不超过 5000 字。
4. **SearchNews 搜索源限制**：当前仅支持 `QuarkCommonNews`（夸克检索），返回的 `ImageUrls` 和 `UpdateTime` 字段已废弃，不建议使用。
5. **配图任务状态拼写**：GenerateImageTask / FetchImageTask 返回的 `TaskStatus` 存在非标准拼写（如 `SUCCESSED`、`PENDIN`、`RUNNIN`），开发时请按实际返回值做匹配，不要假设标准英文拼写。
6. **Token 计量**：所有生成类接口均返回 `Usage` 对象，包含 InputTokens / OutputTokens / TotalTokens，可用于成本核算。

## 来源文档

- [妙笔-创作文章](../../raw/_short/api-aimiaobi-2023-08-01-dir-wonderful-pen-creati-e71b73a5926a7710.md) · [官网](https://help.aliyun.com/zh/model-studio/api-aimiaobi-2023-08-01-dir-wonderful-pen-creative-articles)
- [RunAiHelperWriting](../../raw/_short/api-aimiaobi-2023-08-01-runaihelperwriting-9e965c7e9fdbd13a.md) · [官网](https://help.aliyun.com/zh/model-studio/api-aimiaobi-2023-08-01-runaihelperwriting)
- [RunWritingV2](../../raw/_short/api-aimiaobi-2023-08-01-runwritingv2-c908f14d478d0459.md) · [官网](https://help.aliyun.com/zh/model-studio/api-aimiaobi-2023-08-01-runwritingv2)
- [RunWriting](../../raw/_short/api-aimiaobi-2023-08-01-runwriting-5e97e8ba3ea2e785.md) · [官网](https://help.aliyun.com/zh/model-studio/api-aimiaobi-2023-08-01-runwriting)
- [RunStepByStepWriting](../../raw/_short/api-aimiaobi-2023-08-01-runstepbystepwriting-4ff99b2db5069654.md) · [官网](https://help.aliyun.com/zh/model-studio/api-aimiaobi-2023-08-01-runstepbystepwriting)
- [RunTranslateGeneration - 中英翻译](../../raw/_short/api-aimiaobi-2023-08-01-runtranslategeneration-2f8d19c9f2356b75.md) · [官网](https://help.aliyun.com/zh/model-studio/api-aimiaobi-2023-08-01-runtranslategeneration)
- [RunKeywordsExtractionGeneration - 关键词抽取](../../raw/_short/api-aimiaobi-2023-08-01-runkeywordsextractiongen-5ec2ef5a48d0ee19.md) · [官网](https://help.aliyun.com/zh/model-studio/api-aimiaobi-2023-08-01-runkeywordsextractiongeneration)
- [RunTextPolishing - 润色](../../raw/_short/api-aimiaobi-2023-08-01-runtextpolishing-d2237dfca46f820a.md) · [官网](https://help.aliyun.com/zh/model-studio/api-aimiaobi-2023-08-01-runtextpolishing)
- [RunContinueContent - 内容续写](../../raw/_short/api-aimiaobi-2023-08-01-runcontinuecontent-ab23bb7881b05f49.md) · [官网](https://help.aliyun.com/zh/model-studio/api-aimiaobi-2023-08-01-runcontinuecontent)
- [RunWriteToneGeneration - 文风改写](../../raw/_short/api-aimiaobi-2023-08-01-runwritetonegeneration-4e42ab315d97d32e.md) · [官网](https://help.aliyun.com/zh/model-studio/api-aimiaobi-2023-08-01-runwritetonegeneration)
- [RunSummaryGenerate - 摘要生成](../../raw/_short/api-aimiaobi-2023-08-01-runsummarygenerate-4842711c2c69d073.md) · [官网](https://help.aliyun.com/zh/model-studio/api-aimiaobi-2023-08-01-runsummarygenerate)
- [RunTitleGeneration - 标题生成](../../raw/_short/api-aimiaobi-2023-08-01-runtitlegeneration-a6c45cae66bbca21.md) · [官网](https://help.aliyun.com/zh/model-studio/api-aimiaobi-2023-08-01-runtitlegeneration)
- [RunExpandContent - 内容扩写](../../raw/_short/api-aimiaobi-2023-08-01-runexpandcontent-9ef545004396e6b9.md) · [官网](https://help.aliyun.com/zh/model-studio/api-aimiaobi-2023-08-01-runexpandcontent)
- [RunAbbreviationContent - 内容缩写](../../raw/_short/api-aimiaobi-2023-08-01-runabbreviationcontent-16382e8e5c8d6a6a.md) · [官网](https://help.aliyun.com/zh/model-studio/api-aimiaobi-2023-08-01-runabbreviationcontent)
- [SearchNews](../../raw/_short/api-aimiaobi-2023-08-01-searchnews-2c347c0bb8002e65.md) · [官网](https://help.aliyun.com/zh/model-studio/api-aimiaobi-2023-08-01-searchnews)
- [RunQuickWriting - 快速写作](../../raw/_short/api-aimiaobi-2023-08-01-runquickwriting-0e3b4ffec0852cef.md) · [官网](https://help.aliyun.com/zh/model-studio/api-aimiaobi-2023-08-01-runquickwriting)
- [GenerateImageTask - 生成智能配图任务](../../raw/_short/api-aimiaobi-2023-08-01-generateimagetask-081ae48bd13db383.md) · [官网](https://help.aliyun.com/zh/model-studio/api-aimiaobi-2023-08-01-generateimagetask)
- [ListBuildConfigs](../../raw/_short/api-aimiaobi-2023-08-01-listbuildconfigs-a6bef156747baddc.md) · [官网](https://help.aliyun.com/zh/model-studio/api-aimiaobi-2023-08-01-listbuildconfigs)
- [FetchImageTask - 获取图片任务执行结果](../../raw/_short/api-aimiaobi-2023-08-01-fetchimagetask-31305890a48151ef.md) · [官网](https://help.aliyun.com/zh/model-studio/api-aimiaobi-2023-08-01-fetchimagetask)
- [FeedbackDialogue - 反馈对话](../../raw/_short/api-aimiaobi-2023-08-01-feedbackdialogue-924bdb6696987000.md) · [官网](https://help.aliyun.com/zh/model-studio/api-aimiaobi-2023-08-01-feedbackdialogue)


