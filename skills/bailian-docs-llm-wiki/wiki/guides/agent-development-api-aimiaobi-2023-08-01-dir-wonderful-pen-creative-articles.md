# agent development api aimiaobi 2023 08 01 dir wonderful pen creative articles

妙笔（AiMiaoBi）创作文章 API 是百炼平台全妙解决方案中面向内容创作的接口集合，API 版本为 `2023-08-01`。该目录涵盖智能写作、文本处理（润色/翻译/续写/扩缩写）、辅助生成（标题/摘要/关键词/配图）以及素材检索等能力，所有写作类接口均通过 SSE 流式协议返回结果。开发者可通过这些 API 将 AI 写作能力集成到自有应用中，支持政务、传媒、营销、办公等多种写作场景。

## 接口总览

根据 [妙笔-创作文章](../../raw/_short/api-aimiaobi-2023-08-01-dir-wonderful-pen-creati-e71b73a5926a7710.md) 目录，本模块包含以下接口：

### 核心写作接口

| 接口 | 路径 | 说明 |
|------|------|------|
| **RunWritingV2** | `POST /quanmiao/aimiaobi/runWritingV2` | 智能写作（推荐），支持模板/PE/自由提示词三种模式 |
| **RunAiHelperWriting** | `POST /quanmiao/aimiaobi/runAiHelperWriting` | AI 助手写作，需指定写作场景和文体 |
| **RunQuickWriting** | — | 快速写作，直接输入指令即可生成 |
| **RunStepByStepWriting** | `POST /quanmiao/miaobi/runStepByStepWriting` | 分步骤写作（大纲→摘编→成文） |
| ~~RunWriting~~ | `POST /quanmiao/aimiaobi/runWriting` | **已废弃**，请迁移至 RunWritingV2 |

> **注意**：[RunWriting](../../raw/_short/api-aimiaobi-2023-08-01-runwriting-5e97e8ba3ea2e785.md) 文档明确标注"该接口已过时"，新接入应使用 RunWritingV2。此外 RunWritingV2 中的 `SessionId` 参数也已标记为"已过期，不推荐传递"，多轮对话应使用 `TaskId` 关联。

### 文本处理接口

| 接口 | 路径 | 功能 |
|------|------|------|
| RunTextPolishing | `POST /quanmiao/aimiaobi/runTextPolishing` | 文本润色 |
| RunTranslateGeneration | `POST /quanmiao/aimiaobi/runTranslateGeneration` | 多语种翻译（中/英/日/韩/法/德/西/葡/意） |
| RunContinueContent | `POST /quanmiao/aimiaobi/runContinueContent` | 内容续写 |
| RunExpandContent | `POST /quanmiao/aimiaobi/runExpandContent` | 内容扩写 |
| RunAbbreviationContent | `POST /quanmiao/aimiaobi/runAbbreviationContent` | 内容缩写 |
| RunWriteToneGeneration | `POST /quanmiao/aimiaobi/runWriteToneGeneration` | 文风改写（抒情/豪放/含蓄/励志等） |

### 辅助生成与工具接口

| 接口 | 功能 |
|------|------|
| RunTitleGeneration | 标题生成（最多 10 个，支持去重） |
| RunSummaryGenerate | 摘要生成 |
| RunKeywordsExtractionGeneration | 关键词抽取 |
| GenerateImageTask | 异步生成智能配图 |
| FetchImageTask | 获取配图任务结果 |
| SearchNews | 互联网新闻检索 |
| ListBuildConfigs | 获取系统预设配置（文体/篇幅/语言等选项） |
| FeedbackDialogue | 对生成内容进行质量反馈（点赞/点踩） |

## 关键参数说明

### 公共参数

- **WorkspaceId**（string，必填）：百炼业务空间 ID，格式如 `llm-xxxxx`。大部分写作和文本处理接口使用此参数。
- **AgentKey**（string，必填）：部分接口（SearchNews、ListBuildConfigs、GenerateImageTask、FetchImageTask、FeedbackDialogue）使用 AgentKey 作为业务空间标识，而非 WorkspaceId。
- **TaskId**（string，选填）：任务唯一 ID，系统自动生成。多轮对话中复用同一 TaskId 表示属于同一组对话。任务超时时间为 12 小时。

### RunWritingV2 核心参数

根据 [RunWritingV2](../../raw/_short/api-aimiaobi-2023-08-01-runwritingv2-c908f14d478d0459.md) 文档，该接口支持三种提示词模式：

| PromptMode 值 | 行为 | 必传参数 |
|---------------|------|----------|
| 空（默认） | 自由提示词模式 | `Prompt`（推荐格式：主题+篇幅+要求+禁止事项） |
| `Template` | 模板模式 | `WritingParams`（字典，字段定义来自 ListWritingStyles） |
| `PE` | 高级 PE 模式 | `WritingParams` 中固定传 `topic`（必填）和 `prompt`（选填） |

其他重要参数：
- **WritingScene**：写作场景枚举 — `government`（政务）、`media`（传媒）、`market`（营销）、`office`（办公）、`custom`（自定义）
- **WritingStyle**：写作文体 KEY，通过 `ListWritingStyles` 接口获取
- **DistributeWriting**（boolean）：是否启用分步骤写作
- **Step**：分步骤阶段 — `OutlineGenerate`（大纲生成）、`Writing`（写作）
- **Articles**（array）：引用文章列表。**传入后将跳过联网检索**

### RunAiHelperWriting 参数

根据 [RunAiHelperWriting](../../raw/_short/api-aimiaobi-2023-08-01-runaihelperwriting-9e965c7e9fdbd13a.md)，该接口的 `WritingScene`、`WritingStyle`、`Prompt` 均为必填，适用于需要明确场景和文体的帮写需求。

### 智能配图参数

GenerateImageTask 支持的图片风格：`<auto>`（默认）、`<portrait>`（人像写真）、`<3d cartoon>`（3D卡通）、`watercolor`（水彩）、`<photography>`（摄影）、`<flat illustration>`（扁平插画）、`<sketch>`（素描）、`<oil painting>`（油画）、`<chinese painting>`（中国画）、`<anime>`（动画）。

尺寸选项：`1024*1024`、`720*1280`、`1280*720`。

配图为异步流程：先调用 GenerateImageTask 提交任务，再通过 FetchImageTask 轮询获取结果。

## 使用方式

### 请求协议

所有写作和文本处理接口均为 `POST` 请求，响应采用 **SSE（Server-Sent Events）** 流式协议。

> **注意**：OpenAPI Explorer 门户目前对 SSE 推理协议不兼容，无法直接在线调试写作类接口。建议使用 Java 异步 SDK 进行调用，参考妙笔最佳实践文档获取最新版本 SDK。

### 响应结构

统一的 SSE 响应结构如下：

```json
{
  "Header": {
    "Event": "result-generated",   // task-started / result-generated / task-finished / task-failed
    "SessionId": "session-xxx",
    "TaskId": "task-xxx",
    "TraceId": "trace-xxx",
    "ErrorCode": "",
    "ErrorMessage": ""
  },
  "Payload": {
    "Output": {
      "Text": "生成的文本内容..."
    },
    "Usage": {
      "InputTokens": 256,
      "OutputTokens": 1024,
      "TotalTokens": 1280
    }
  },
  "RequestId": "request-xxx",
  "End": true
}
```

- `End=true` 或 `Event=task-finished` 表示输出完成
- `Event=task-failed` 表示生成失败，检查 `ErrorCode` 和 `ErrorMessage`

### 典型调用示例

**RunAiHelperWriting 请求体：**

```json
{
  "WorkspaceId": "llm-xxx",
  "WritingScene": "office",
  "WritingStyle": "speech",
  "Prompt": "关于'人工智能伦理与社会影响'主题的演讲稿"
}
```

**RunTranslateGeneration 请求体：**

```json
{
  "WorkspaceId": "llm-xxx",
  "ReferenceData": {
    "Contents": ["需要翻译的中文内容"]
  },
  "Prompt": "English"
}
```

翻译目标语言通过 `Prompt` 字段指定，支持值：`English`、`Chinese`、`Japanese`、`Korean`、`Spanish`、`French`、`Portuguese`、`German`、`Italian`。源语言由系统自动识别。

### RAM 授权

所有接口的 RAM Action 格式为 `aimiaobi:<接口名>`，资源类型为全部资源（`*`），无额外条件关键字。例如：

```json
{
  "Effect": "Allow",
  "Action": "aimiaobi:RunWritingV2",
  "Resource": "*"
}
```

## 限制和注意事项

1. **接口废弃**：`RunWriting` 已废弃，必须使用 `RunWritingV2` 替代。`RunWritingV2` 中的 `SessionId` 参数已过期，多轮对话请使用 `TaskId`。

2. **身份标识差异**：写作/文本处理类接口使用 `WorkspaceId`，而 SearchNews、ListBuildConfigs、GenerateImageTask、FetchImageTask、FeedbackDialogue 使用 `AgentKey`，两者不可混用。

3. **联网检索互斥**：在 RunWritingV2 和 RunQuickWriting 中，传入 `Articles` 引用文章后，系统将不再执行联网检索（`SearchSources` 参数失效）。

4. **标题生成限制**：RunTitleGeneration 单次最多生成 10 个标题；`DeduplicatedTitles` 去重集合总字数上限 5000 字。

5. **任务超时**：同一 TaskId 的会话超时时间为 12 小时。

6. **SSE 调试限制**：OpenAPI Explorer 不支持 SSE 协议调试，需通过 SDK 调用。

7. **SearchNews 数据源**：目前仅支持互联网搜索，搜索源仅 `QuarkCommonNews`（夸克检索）。返回结果中 `ImageUrls` 和 `UpdateTime` 字段已不再返回，不建议依赖。

8. **配图任务状态**：注意文档中状态枚举存在拼写不一致（如 `SUCCESSED` vs `SUCCEEDED`、`PENDIN` vs `PENDING`），实际以 API 返回值为准。

9. **错误码 403**：最常见的错误为 `NoPermission`，通常由 WorkspaceId 赋值错误或 RAM 权限不足导致。

## 来源文档

- [妙笔-创作文章](../../raw/_short/api-aimiaobi-2023-08-01-dir-wonderful-pen-creati-e71b73a5926a7710.md) · [官网](https://help.aliyun.com/zh/model-studio/api-aimiaobi-2023-08-01-dir-wonderful-pen-creative-articles)
- [RunAiHelperWriting](../../raw/_short/api-aimiaobi-2023-08-01-runaihelperwriting-9e965c7e9fdbd13a.md) · [官网](https://help.aliyun.com/zh/model-studio/api-aimiaobi-2023-08-01-runaihelperwriting)
- [RunWritingV2](../../raw/_short/api-aimiaobi-2023-08-01-runwritingv2-c908f14d478d0459.md) · [官网](https://help.aliyun.com/zh/model-studio/api-aimiaobi-2023-08-01-runwritingv2)
- [RunWriting](../../raw/_short/api-aimiaobi-2023-08-01-runwriting-5e97e8ba3ea2e785.md) · [官网](https://help.aliyun.com/zh/model-studio/api-aimiaobi-2023-08-01-runwriting)
- [RunStepByStepWriting](../../raw/_short/api-aimiaobi-2023-08-01-runstepbystepwriting-4ff99b2db5069654.md) · [官网](https://help.aliyun.com/zh/model-studio/api-aimiaobi-2023-08-01-runstepbystepwriting)
- [RunTranslateGeneration - 中英翻译](../../raw/_short/api-aimiaobi-2023-08-01-runtranslategeneration-2f8d19c9f2356b75.md) · [官网](https://help.aliyun.com/zh/model-studio/api-aimiaobi-2023-08-01-runtranslategeneration)
- [RunTextPolishing - 润色](../../raw/_short/api-aimiaobi-2023-08-01-runtextpolishing-d2237dfca46f820a.md) · [官网](https://help.aliyun.com/zh/model-studio/api-aimiaobi-2023-08-01-runtextpolishing)
- [RunKeywordsExtractionGeneration - 关键词抽取](../../raw/_short/api-aimiaobi-2023-08-01-runkeywordsextractiongen-5ec2ef5a48d0ee19.md) · [官网](https://help.aliyun.com/zh/model-studio/api-aimiaobi-2023-08-01-runkeywordsextractiongeneration)
- [RunContinueContent - 内容续写](../../raw/_short/api-aimiaobi-2023-08-01-runcontinuecontent-ab23bb7881b05f49.md) · [官网](https://help.aliyun.com/zh/model-studio/api-aimiaobi-2023-08-01-runcontinuecontent)
- [RunWriteToneGeneration - 文风改写](../../raw/_short/api-aimiaobi-2023-08-01-runwritetonegeneration-4e42ab315d97d32e.md) · [官网](https://help.aliyun.com/zh/model-studio/api-aimiaobi-2023-08-01-runwritetonegeneration)
- [RunTitleGeneration - 标题生成](../../raw/_short/api-aimiaobi-2023-08-01-runtitlegeneration-a6c45cae66bbca21.md) · [官网](https://help.aliyun.com/zh/model-studio/api-aimiaobi-2023-08-01-runtitlegeneration)
- [RunSummaryGenerate - 摘要生成](../../raw/_short/api-aimiaobi-2023-08-01-runsummarygenerate-4842711c2c69d073.md) · [官网](https://help.aliyun.com/zh/model-studio/api-aimiaobi-2023-08-01-runsummarygenerate)
- [RunAbbreviationContent - 内容缩写](../../raw/_short/api-aimiaobi-2023-08-01-runabbreviationcontent-16382e8e5c8d6a6a.md) · [官网](https://help.aliyun.com/zh/model-studio/api-aimiaobi-2023-08-01-runabbreviationcontent)
- [RunExpandContent - 内容扩写](../../raw/_short/api-aimiaobi-2023-08-01-runexpandcontent-9ef545004396e6b9.md) · [官网](https://help.aliyun.com/zh/model-studio/api-aimiaobi-2023-08-01-runexpandcontent)
- [RunQuickWriting - 快速写作](../../raw/_short/api-aimiaobi-2023-08-01-runquickwriting-0e3b4ffec0852cef.md) · [官网](https://help.aliyun.com/zh/model-studio/api-aimiaobi-2023-08-01-runquickwriting)
- [SearchNews](../../raw/_short/api-aimiaobi-2023-08-01-searchnews-2c347c0bb8002e65.md) · [官网](https://help.aliyun.com/zh/model-studio/api-aimiaobi-2023-08-01-searchnews)
- [GenerateImageTask - 生成智能配图任务](../../raw/_short/api-aimiaobi-2023-08-01-generateimagetask-081ae48bd13db383.md) · [官网](https://help.aliyun.com/zh/model-studio/api-aimiaobi-2023-08-01-generateimagetask)
- [ListBuildConfigs](../../raw/_short/api-aimiaobi-2023-08-01-listbuildconfigs-a6bef156747baddc.md) · [官网](https://help.aliyun.com/zh/model-studio/api-aimiaobi-2023-08-01-listbuildconfigs)
- [FeedbackDialogue - 反馈对话](../../raw/_short/api-aimiaobi-2023-08-01-feedbackdialogue-924bdb6696987000.md) · [官网](https://help.aliyun.com/zh/model-studio/api-aimiaobi-2023-08-01-feedbackdialogue)
- [FetchImageTask - 获取图片任务执行结果](../../raw/_short/api-aimiaobi-2023-08-01-fetchimagetask-31305890a48151ef.md) · [官网](https://help.aliyun.com/zh/model-studio/api-aimiaobi-2023-08-01-fetchimagetask)


