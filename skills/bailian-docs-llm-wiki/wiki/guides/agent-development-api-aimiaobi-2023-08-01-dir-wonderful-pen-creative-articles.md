# agent development api aimiaobi 2023 08 01 dir wonderful pen creative articles

妙笔（AiMiaoBi）创作文章 API 是百炼平台全妙产品体系下的智能写作接口集合，提供从文章生成、文本编辑到辅助工具的完整创作能力。该 API 组属于 `AiMiaoBi/2023-08-01` 版本，涵盖 19 个接口，支持政务、传媒、营销、办公等多种写作场景，所有生成类接口均采用 SSE 流式响应协议。

## 接口总览

根据 [妙笔-创作文章](../../raw/_short/api-aimiaobi-2023-08-01-dir-wonderful-pen-creati-e71b73a5926a7710.md) 目录页，本模块包含以下接口：

### 核心写作接口

| 接口 | 路径 | 说明 |
|------|------|------|
| **RunWritingV2** | `/quanmiao/aimiaobi/runWritingV2` | 智能写作（推荐），支持模板/PE/自由提示词三种模式 |
| RunWriting | `/quanmiao/aimiaobi/runWriting` | 直接写作（已过时） |
| RunStepByStepWriting | `/quanmiao/miaobi/runStepByStepWriting` | 大纲+摘编分步骤写作 |
| RunAiHelperWriting | `/quanmiao/aimiaobi/runAiHelperWriting` | AI 助手写作 |
| RunQuickWriting | — | 快速写作，直接输入指令生成 |

> **注意**：[RunWriting](../../raw/_short/api-aimiaobi-2023-08-01-runwriting-5e97e8ba3ea2e785.md) 文档明确标注"该接口已过时"，新接入应使用 RunWritingV2。此外 RunStepByStepWriting 的路径前缀为 `/quanmiao/miaobi/` 而非 `/quanmiao/aimiaobi/`，与其他接口不一致，集成时需注意区分。

### 文本编辑工具接口

| 接口 | 功能 | 必填参数 |
|------|------|----------|
| RunTextPolishing | 润色 | WorkspaceId, Content |
| RunContinueContent | 内容续写 | WorkspaceId, Content |
| RunExpandContent | 内容扩写 | WorkspaceId, Content |
| RunAbbreviationContent | 内容缩写 | WorkspaceId, Content |
| RunWriteToneGeneration | 文风改写 | WorkspaceId, ReferenceData.Contents, Prompt(文风) |
| RunTranslateGeneration | 中英翻译（支持9种语言） | WorkspaceId, ReferenceData.Contents, Prompt(目标语言) |
| RunTitleGeneration | 标题生成 | WorkspaceId, ReferenceData.Contents |
| RunSummaryGenerate | 摘要生成 | WorkspaceId, Content |
| RunKeywordsExtractionGeneration | 关键词抽取 | WorkspaceId, ReferenceData.Contents |

### 辅助接口

| 接口 | 功能 | 标识参数 |
|------|------|----------|
| SearchNews | 互联网新闻检索 | AgentKey |
| ListBuildConfigs | 获取系统预设配置（文体/篇幅等） | AgentKey |
| GenerateImageTask | 异步生成智能配图 | AgentKey |
| FetchImageTask | 获取配图任务结果 | AgentKey |
| FeedbackDialogue | 反馈生成内容质量 | AgentKey |

## 关键参数说明

### 身份标识：WorkspaceId vs AgentKey

本模块存在两套身份标识体系：

- **WorkspaceId**：用于大部分写作和编辑接口（如 RunWritingV2、RunTextPolishing 等），格式示例 `llm-xxxxx`
- **AgentKey**：用于 SearchNews、ListBuildConfigs、GenerateImageTask、FetchImageTask、FeedbackDialogue，格式示例 `xxxxx_p_efm`

> **注意**：两类标识不可混用。较新的接口统一使用 WorkspaceId，而早期辅助类接口仍使用 AgentKey，开发时需根据具体接口文档确认。

### RunWritingV2 核心参数

根据 [RunWritingV2](../../raw/_short/api-aimiaobi-2023-08-01-runwritingv2-c908f14d478d0459.md) 文档：

| 参数 | 类型 | 必填 | 说明 |
|------|------|------|------|
| WorkspaceId | string | 是 | 业务空间 ID |
| WritingScene | string | 否 | 写作场景：`government`(政务)、`media`(传媒)、`market`(营销)、`office`(办公)、`custom`(自定义) |
| WritingStyle | string | 否 | 写作文体，通过 ListWritingStyles 接口获取 |
| PromptMode | string | 否 | 模板类型：空(自由Prompt)、`Template`(模板模式)、`PE`(高级模式) |
| DistributeWriting | boolean | 否 | 是否分步骤写作 |
| Step | string | 否 | 分步骤时的阶段：`OutlineGenerate`(大纲)、`Writing`(写作) |
| TaskId | string | 否 | 多轮对话复用同一 TaskId |
| Articles | array\<object\> | 否 | 引用文章，传入后将跳过联网检索 |

**PromptMode 三种模式：**

1. **空值（默认）**：传 Prompt 字段，推荐格式为"写作主题+写作篇幅+写作要求+禁止事项"
2. **Template**：传 WritingParams 字典，表单定义参考 ListWritingStyles 接口的 `.Data.TemplateDefine[].Fields`
3. **PE**：传 WritingParams，固定两个字段——`topic`(必填，主题) 和 `prompt`(选填，其他要求)

### RunAiHelperWriting 参数

根据 [RunAiHelperWriting](../../raw/_short/api-aimiaobi-2023-08-01-runaihelperwriting-9e965c7e9fdbd13a.md)，该接口要求 WritingScene、WritingStyle、Prompt 均为必填，适用于需要明确指定场景和文体的帮写需求。返回中包含 `WritingParams` 字段，可用于后续交互的参数传递。

### 翻译支持语种

RunTranslateGeneration 的 Prompt 字段接受以下目标语言标识（源语言自动识别）：

`English`、`Chinese`、`Japanese`、`Korean`、`Spanish`、`French`、`Portuguese`、`German`、`Italian`

### 配图风格与尺寸

GenerateImageTask 支持的图片风格：`<portrait>`(人像写真)、`<auto>`(默认)、`<3d cartoon>`(3D卡通)、`watercolor`(水彩)、`<photography>`(摄影)、`<flat illustration>`(扁平插画)、`<sketch>`(素描)、`<oil painting>`(油画)、`<chinese painting>`(中国画)、`<anime>`(动画)。

尺寸枚举：`1024*1024`、`720*1280`、`1280*720`。

## 使用方式

### 请求协议

所有接口均使用 `POST` 方法，HTTP/1.1 协议。生成类接口返回 SSE（Server-Sent Events）流式响应。

### 响应结构

生成类接口统一返回结构：

```json
{
  "Header": {
    "Event": "result-generated",
    "SessionId": "...",
    "TaskId": "...",
    "TraceId": "..."
  },
  "Payload": {
    "Output": { "Text": "生成内容" },
    "Usage": {
      "InputTokens": 256,
      "OutputTokens": 1024,
      "TotalTokens": 1280
    }
  },
  "RequestId": "..."
}
```

SSE 事件类型包括：`task-started`(开始)、`result-generated`(生成中)、`task-finished`(结束)、`task-failed`(失败)。部分接口（如 RunContinueContent、RunSummaryGenerate）额外返回 `End: true` 标记输出完成。

### 多轮对话机制

- **TaskId**：系统自动生成，后续请求传入相同 TaskId 表示同一组对话
- **SessionId**：单轮对话 ID（RunWritingV2 中已标注过期，不推荐传递）
- 润色接口（RunTextPolishing）的任务超时时间为 **12 小时**

### SDK 调用注意事项

RunQuickWriting 文档明确指出：OpenAPI 门户对 SSE 推理协议不兼容，无法直接调试。需通过 Java 异步 SDK 方式调用，参考妙笔最佳实践文档获取最新版本 SDK。

### RAM 授权

所有接口的 RAM Action 格式为 `aimiaobi:<接口名>`，访问级别多为 `create`（部分为 `get`/`list`），资源类型均为全部资源（`*`），无条件关键字和关联操作依赖。

## 限制和注意事项

1. **接口废弃**：RunWriting 已过时，必须迁移至 RunWritingV2；RunWritingV2 中的 SessionId 参数也已过期
2. **Articles 与联网检索互斥**：RunWritingV2 中传入 Articles 参数后，联网检索将不会执行，SearchSources 参数失效
3. **标题生成限制**：RunTitleGeneration 最多生成 10 个标题，去重标题集合总字数上限 5000 字
4. **SearchNews 数据源**：目前仅支持 `QuarkCommonNews`（夸克检索），返回的 ImageUrls 和 UpdateTime 字段已不再返回
5. **配图异步流程**：GenerateImageTask 提交后需通过 FetchImageTask 轮询结果，任务状态包括 PENDING/RUNNING/SUCCEEDED/FAILED 等
6. **错误码 403 NoPermission**：多数接口共同的权限错误，通常由 WorkspaceId 赋值错误导致
7. **路径不一致**：RunStepByStepWriting 使用 `/quanmiao/miaobi/` 前缀，其余接口使用 `/quanmiao/aimiaobi/`，集成时需特别注意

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


