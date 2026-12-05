# agent development api aimiaobi 2023 08 01 dir wonderful pen creative articles

妙笔（AiMiaoBi）创作文章 API 是阿里云百炼平台全妙解决方案中面向智能写作场景的接口集合，API 版本为 `2023-08-01`。该目录涵盖从全文生成、分步写作到文本润色、翻译、摘要、扩缩写等 19 个接口，均以 SSE 流式方式返回结果，支持多轮对话和任务关联。开发者可通过这些接口将 AI 写作能力集成到自有应用中，也可通过 iframe 嵌入方式快速对接全妙产品界面。

## 接口总览

根据 [妙笔-创作文章](../../raw/_short/api-aimiaobi-2023-08-01-dir-wonderful-pen-creati-e71b73a5926a7710.md) 目录页，本模块包含以下接口：

| 分类 | 接口名称 | 功能说明 |
|------|---------|---------|
| **全文写作** | RunWritingV2 | 智能写作（推荐，替代 RunWriting） |
| | RunAiHelperWriting | AI 助手写作，指定场景+文体+提示词 |
| | RunQuickWriting | 快速写作，直接输入指令生成 |
| | RunStepByStepWriting | 大纲→摘编→文章的分步骤写作 |
| **文本加工** | RunTextPolishing | 文本润色 |
| | RunWriteToneGeneration | 文风改写（抒情、豪放、励志等） |
| | RunContinueContent | 内容续写 |
| | RunExpandContent | 内容扩写 |
| | RunAbbreviationContent | 内容缩写 |
| **辅助生成** | RunTitleGeneration | 标题生成（最多 10 个，支持去重） |
| | RunSummaryGenerate | 摘要生成 |
| | RunKeywordsExtractionGeneration | 关键词抽取 |
| | RunTranslateGeneration | 中英及多语种翻译 |
| **素材与配图** | SearchNews | 互联网新闻检索 |
| | GenerateImageTask | 异步生成智能配图 |
| | FetchImageTask | 获取配图任务结果 |
| **配置与反馈** | ListBuildConfigs | 获取内置写作预设（文体、篇幅等） |
| | FeedbackDialogue | 对生成内容进行质量反馈 |

> **注意**：[RunWriting](../../raw/_short/api-aimiaobi-2023-08-01-runwriting-5e97e8ba3ea2e785.md) 接口已标记为过时，官方建议使用 RunWritingV2 替代。新接入项目应直接使用 V2 版本。

## 核心写作接口详解

### RunWritingV2 — 智能写作（推荐）

请求路径：`POST /quanmiao/aimiaobi/runWritingV2`

这是功能最完整的写作接口，支持多种提示词模式和分步骤写作。关键参数如下：

| 参数 | 类型 | 必填 | 说明 |
|------|------|------|------|
| WorkspaceId | string | 是 | 百炼业务空间 ID |
| WritingScene | string | 否 | 写作场景：`government`(政务)、`media`(传媒)、`market`(营销)、`office`(办公)、`custom`(自定义) |
| WritingStyle | string | 否 | 写作文体，通过 ListWritingStyles 接口获取可选值 |
| PromptMode | string | 否 | 模板类型：空(自由 Prompt)、`Template`(模板模式)、`PE`(高级模式) |
| DistributeWriting | boolean | 否 | 是否启用分步骤写作 |
| Step | string | 否 | 分步骤阶段：`OutlineGenerate`(大纲) / `Writing`(正文) |
| Articles | array\<object\> | 否 | 引用文章列表，传入后将跳过联网检索 |
| TaskId | string | 否 | 任务 ID，相同 TaskId 表示同一组多轮对话 |

**PromptMode 三种模式的使用方式：**

1. **空值（默认）**：直接传 `Prompt` 字段，推荐格式为"写作主题 + 写作篇幅 + 写作要求 + 禁止事项"。
2. **Template 模式**：传 `WritingParams` 字典，字段定义参考 ListWritingStyles 接口返回的 `TemplateDefine[].Fields`。
3. **PE 模式**：传 `WritingParams`，固定两个字段——`topic`（必填，写作主题）和 `prompt`（选填，其他要求）。

详细参数说明参见 [RunWritingV2](../../raw/_short/api-aimiaobi-2023-08-01-runwritingv2-c908f14d478d0459.md)。

### RunAiHelperWriting — AI 助手写作

请求路径：`POST /quanmiao/aimiaobi/runAiHelperWriting`

相比 RunWritingV2，该接口要求 `WritingScene`、`WritingStyle`、`Prompt` 三个字段均为必填，适合明确知道目标场景和文体的调用场景。返回中包含 `WritingParams` 字段，可用于后续轮次的表单回填。

请求示例：
```json
{
    "WorkspaceId": "llm-xxx",
    "WritingScene": "office",
    "WritingStyle": "speech",
    "Prompt": "关于"人工智能伦理与社会影响"主题的演讲稿"
}
```

### RunStepByStepWriting — 分步骤写作

请求路径：`POST /quanmiao/miaobi/runStepByStepWriting`

采用"大纲 → 摘编 → 正文"三阶段流程，通过 `Step` 参数控制当前阶段：

- `OutlineGenerate`：生成大纲
- `MiniDocSummary`：生成摘编
- `Writing`（默认）：生成文章

支持的写作领域（`Domain`）包括 `media`（传媒）和 `government`（公文），每个领域下有各自的场景选项（如传媒下的"新闻写作""新闻评论"，公文下的"通知""请示""函"等）。

> **注意**：RunStepByStepWriting 的请求路径前缀为 `/quanmiao/miaobi/`，与其他接口的 `/quanmiao/aimiaobi/` 不同，集成时需注意区分。同时，RunWritingV2 也通过 `DistributeWriting=true` 提供了类似的分步写作能力（仅大纲+正文两步），两者在步骤粒度和参数结构上存在差异，建议根据实际需求选择。

## 文本加工类接口

这类接口用于对已有文本进行二次处理，参数结构较为统一：

| 接口 | 核心输入参数 | 特有参数 |
|------|------------|---------|
| RunTextPolishing（润色） | `Content`(必填), `Prompt`(选填) | `OriginContent`(原始文章), `TaskId`(会话共享，超时 12h) |
| RunWriteToneGeneration（文风改写） | `ReferenceData.Contents`(必填) | `Prompt`(必填，如"抒情""豪放""励志") |
| RunContinueContent（续写） | `Content`(必填) | — |
| RunExpandContent（扩写） | `Content`(必填) | `Prompt`(选填) |
| RunAbbreviationContent（缩写） | `Content`(必填) | `Prompt`(选填) |
| RunSummaryGenerate（摘要） | `Content`(必填) | `Prompt`(选填，可指定字数范围) |
| RunKeywordsExtractionGeneration（关键词） | `ReferenceData.Contents`(必填) | `Prompt`(选填) |
| RunTitleGeneration（标题） | `ReferenceData.Contents`(必填) | `TitleCount`(最多10), `DeduplicatedTitles`(去重集合，上限5K字) |
| RunTranslateGeneration（翻译） | `ReferenceData.Contents`(必填) | `Prompt`(必填，目标语种代码) |

**翻译支持的语种**：English、Chinese、Japanese、Korean、Spanish、French、Portuguese、German、Italian。源语言由系统自动识别。

> **注意**：文本加工类接口在输入参数命名上不完全一致——润色、续写、扩写、缩写、摘要使用 `Content`（string），而文风改写、关键词抽取、标题生成、翻译使用 `ReferenceData.Contents`（array\<string\>）。开发时请参照各接口文档确认具体字段名和类型。

## 辅助功能接口

### SearchNews — 新闻检索

根据查询词检索互联网新闻，目前仅支持 `QuarkCommonNews`（夸克检索）搜索源。使用 `AgentKey` 而非 `WorkspaceId` 作为身份标识。支持分页（`Page`/`PageSize`）、是否包含正文（`IncludeContent`）等控制参数。

### GenerateImageTask / FetchImageTask — 智能配图

异步两阶段流程：先调用 GenerateImageTask 提交配图任务，再通过 FetchImageTask 轮询获取结果。

- **风格选项**：`<auto>`(默认)、`<portrait>`(人像写真)、`<3d cartoon>`(3D卡通)、`watercolor`(水彩)、`<photography>`(摄影)、`<flat illustration>`(扁平插画)、`<sketch>`(素描)、`<oil painting>`(油画)、`<chinese painting>`(中国画)、`<anime>`(动画)
- **尺寸选项**：`1024*1024`、`720*1280`、`1280*720`
- **任务状态**：PENDING → RUNNING → SUCCEEDED / FAILED / SUSPENDED

这两个接口同样使用 `AgentKey` 鉴权，且需要传入 `ArticleTaskId` 关联文章。

### ListBuildConfigs — 获取写作预设

返回系统内置的文体、篇幅、输出语言等选项配置，按 `Type`（media/government/market/office）分类。使用 `AgentKey` 鉴权。

### FeedbackDialogue — 质量反馈

对模型生成结果进行点赞/点踩反馈，支持附带标签（`RatingTags`，单标签≤20字）、修改后内容（`ModifiedResponse`）和文字反馈（`CustomerResponse`）。使用 `AgentKey` + `SessionId` 定位具体对话。

## 通用响应结构

所有写作和文本加工类接口均采用 SSE 流式返回，响应结构统一为：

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
    "Output": { "Text": "生成的文本内容" },
    "Usage": {
      "InputTokens": 256,
      "OutputTokens": 1024,
      "TotalTokens": 1280
    }
  },
  "RequestId": "..."
}
```

**SSE 事件类型**：`task-started`（开始）、`result-generated`（生成中）、`task-finished`（完成）、`task-failed`（失败）。部分接口还返回 `End: true` 标识流结束。

## 鉴权与接入注意事项

1. **身份标识差异**：大部分写作接口使用 `WorkspaceId`（百炼业务空间 ID），而 SearchNews、ListBuildConfigs、GenerateImageTask、FetchImageTask、FeedbackDialogue 使用 `AgentKey`。两者获取方式不同，不可混用。

2. **RAM 授权**：每个接口对应独立的 Action（如 `aimiaobi:RunWritingV2`），访问级别多为 `create`，资源类型为全部资源。需在 RAM 策略中授予相应权限。

3. **SSE 协议兼容性**：OpenAPI Explorer 门户对 SSE 推理协议不兼容，无法直接在线调试写作类接口。建议使用 Java 异步 SDK 或其他语言的 SSE 客户端进行调用，参考 [RunQuickWriting - 快速写作](../../raw/_short/api-aimiaobi-2023-08-01-runquickwriting-0e3b4ffec0852cef.md) 中的接入说明。

4. **TaskId 与会话管理**：TaskId 默认由系统自动生成；手动传入相同 TaskId 可将多次请求关联为同一组对话。润色接口的任务超时时间为 12 小时。`SessionId` 在 RunWritingV2 中已标记为过期，不推荐传递。

5. **引用文章与联网检索互斥**：在 RunWritingV2 中传入 `Articles` 参数后，系统将跳过联网检索，`SearchSources` 参数不再生效。

6. **常见错误码**：HTTP 403 + `NoPermission` 通常表示 WorkspaceId 赋值错误或 RAM 权限不足，需检查业务空间配置和授权策略。

## 来源文档

- [RunWritingV2](../../raw/_short/api-aimiaobi-2023-08-01-runwritingv2-c908f14d478d0459.md) · [官网](https://help.aliyun.com/zh/model-studio/api-aimiaobi-2023-08-01-runwritingv2)
- [RunAiHelperWriting](../../raw/_short/api-aimiaobi-2023-08-01-runaihelperwriting-9e965c7e9fdbd13a.md) · [官网](https://help.aliyun.com/zh/model-studio/api-aimiaobi-2023-08-01-runaihelperwriting)
- [妙笔-创作文章](../../raw/_short/api-aimiaobi-2023-08-01-dir-wonderful-pen-creati-e71b73a5926a7710.md) · [官网](https://help.aliyun.com/zh/model-studio/api-aimiaobi-2023-08-01-dir-wonderful-pen-creative-articles)
- [RunTranslateGeneration - 中英翻译](../../raw/_short/api-aimiaobi-2023-08-01-runtranslategeneration-2f8d19c9f2356b75.md) · [官网](https://help.aliyun.com/zh/model-studio/api-aimiaobi-2023-08-01-runtranslategeneration)
- [RunWriting](../../raw/_short/api-aimiaobi-2023-08-01-runwriting-5e97e8ba3ea2e785.md) · [官网](https://help.aliyun.com/zh/model-studio/api-aimiaobi-2023-08-01-runwriting)
- [RunStepByStepWriting](../../raw/_short/api-aimiaobi-2023-08-01-runstepbystepwriting-4ff99b2db5069654.md) · [官网](https://help.aliyun.com/zh/model-studio/api-aimiaobi-2023-08-01-runstepbystepwriting)
- [RunKeywordsExtractionGeneration - 关键词抽取](../../raw/_short/api-aimiaobi-2023-08-01-runkeywordsextractiongen-5ec2ef5a48d0ee19.md) · [官网](https://help.aliyun.com/zh/model-studio/api-aimiaobi-2023-08-01-runkeywordsextractiongeneration)
- [RunContinueContent - 内容续写](../../raw/_short/api-aimiaobi-2023-08-01-runcontinuecontent-ab23bb7881b05f49.md) · [官网](https://help.aliyun.com/zh/model-studio/api-aimiaobi-2023-08-01-runcontinuecontent)
- [RunTextPolishing - 润色](../../raw/_short/api-aimiaobi-2023-08-01-runtextpolishing-d2237dfca46f820a.md) · [官网](https://help.aliyun.com/zh/model-studio/api-aimiaobi-2023-08-01-runtextpolishing)
- [RunWriteToneGeneration - 文风改写](../../raw/_short/api-aimiaobi-2023-08-01-runwritetonegeneration-4e42ab315d97d32e.md) · [官网](https://help.aliyun.com/zh/model-studio/api-aimiaobi-2023-08-01-runwritetonegeneration)
- [RunTitleGeneration - 标题生成](../../raw/_short/api-aimiaobi-2023-08-01-runtitlegeneration-a6c45cae66bbca21.md) · [官网](https://help.aliyun.com/zh/model-studio/api-aimiaobi-2023-08-01-runtitlegeneration)
- [RunSummaryGenerate - 摘要生成](../../raw/_short/api-aimiaobi-2023-08-01-runsummarygenerate-4842711c2c69d073.md) · [官网](https://help.aliyun.com/zh/model-studio/api-aimiaobi-2023-08-01-runsummarygenerate)
- [RunAbbreviationContent - 内容缩写](../../raw/_short/api-aimiaobi-2023-08-01-runabbreviationcontent-16382e8e5c8d6a6a.md) · [官网](https://help.aliyun.com/zh/model-studio/api-aimiaobi-2023-08-01-runabbreviationcontent)
- [RunExpandContent - 内容扩写](../../raw/_short/api-aimiaobi-2023-08-01-runexpandcontent-9ef545004396e6b9.md) · [官网](https://help.aliyun.com/zh/model-studio/api-aimiaobi-2023-08-01-runexpandcontent)
- [SearchNews](../../raw/_short/api-aimiaobi-2023-08-01-searchnews-2c347c0bb8002e65.md) · [官网](https://help.aliyun.com/zh/model-studio/api-aimiaobi-2023-08-01-searchnews)
- [RunQuickWriting - 快速写作](../../raw/_short/api-aimiaobi-2023-08-01-runquickwriting-0e3b4ffec0852cef.md) · [官网](https://help.aliyun.com/zh/model-studio/api-aimiaobi-2023-08-01-runquickwriting)
- [ListBuildConfigs](../../raw/_short/api-aimiaobi-2023-08-01-listbuildconfigs-a6bef156747baddc.md) · [官网](https://help.aliyun.com/zh/model-studio/api-aimiaobi-2023-08-01-listbuildconfigs)
- [GenerateImageTask - 生成智能配图任务](../../raw/_short/api-aimiaobi-2023-08-01-generateimagetask-081ae48bd13db383.md) · [官网](https://help.aliyun.com/zh/model-studio/api-aimiaobi-2023-08-01-generateimagetask)
- [FetchImageTask - 获取图片任务执行结果](../../raw/_short/api-aimiaobi-2023-08-01-fetchimagetask-31305890a48151ef.md) · [官网](https://help.aliyun.com/zh/model-studio/api-aimiaobi-2023-08-01-fetchimagetask)
- [FeedbackDialogue - 反馈对话](../../raw/_short/api-aimiaobi-2023-08-01-feedbackdialogue-924bdb6696987000.md) · [官网](https://help.aliyun.com/zh/model-studio/api-aimiaobi-2023-08-01-feedbackdialogue)


