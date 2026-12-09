# agent development api aimiaobi 2023 08 01 dir wonderful pen creative articles

妙笔（AiMiaoBi）创作文章 API 是百炼平台全妙解决方案中面向内容创作的接口集合，API 版本为 `2023-08-01`。该目录涵盖智能写作、文本加工（润色/续写/扩写/缩写/翻译等）、新闻检索、智能配图及反馈对话共 19 个接口，支持政务、传媒、营销、办公等多种写作场景。所有生成类接口采用 SSE 流式响应，通过 `WorkspaceId` 或 `AgentKey` 标识业务空间。

## 接口总览

根据 [妙笔-创作文章](../../raw/_short/api-aimiaobi-2023-08-01-dir-wonderful-pen-creati-e71b73a5926a7710.md) 目录文档，本模块包含以下接口：

### 写作类

| 接口 | 说明 | 请求路径 |
|------|------|----------|
| **RunWritingV2** | 智能写作（推荐） | `POST /quanmiao/aimiaobi/runWritingV2` |
| RunWriting | 直接写作（已过时） | `POST /quanmiao/aimiaobi/runWriting` |
| RunAiHelperWriting | AI 助手写作 | `POST /quanmiao/aimiaobi/runAiHelperWriting` |
| RunStepByStepWriting | 分步骤写作（大纲→摘编→成文） | `POST /quanmiao/miaobi/runStepByStepWriting` |
| RunQuickWriting | 快速写作 | 见 SDK 调用示例 |

> **注意**：[RunWriting](../../raw/_short/api-aimiaobi-2023-08-01-runwriting-5e97e8ba3ea2e785.md) 接口已标记为过时，官方建议迁移至 [RunWritingV2](../../raw/_short/api-aimiaobi-2023-08-01-runwritingv2-c908f14d478d0459.md)。新项目请直接使用 V2 版本。

### 文本加工类

| 接口 | 说明 | 核心输入 |
|------|------|----------|
| RunTextPolishing | 润色 | `Content` + 可选 `Prompt` |
| RunContinueContent | 内容续写 | `Content` |
| RunExpandContent | 内容扩写 | `Content` + 可选 `Prompt` |
| RunAbbreviationContent | 内容缩写 | `Content` + 可选 `Prompt` |
| RunTranslateGeneration | 多语种翻译 | `ReferenceData.Contents` + `Prompt`（目标语言） |
| RunWriteToneGeneration | 文风改写 | `ReferenceData.Contents` + `Prompt`（文风关键词） |
| RunKeywordsExtractionGeneration | 关键词抽取 | `ReferenceData.Contents` |
| RunTitleGeneration | 标题生成 | `ReferenceData.Contents` + 可选 `TitleCount` |
| RunSummaryGenerate | 摘要生成 | `Content` + 可选 `Prompt` |

### 辅助类

| 接口 | 说明 |
|------|------|
| SearchNews | 互联网新闻检索（当前仅支持 QuarkCommonNews 源） |
| ListBuildConfigs | 获取系统预设配置（文体、篇幅、语言等选项） |
| GenerateImageTask | 异步生成智能配图 |
| FetchImageTask | 查询配图任务结果 |
| FeedbackDialogue | 对生成内容进行点赞/点踩反馈 |

## 关键参数说明

### 业务空间标识

接口存在两种空间标识方式：

- **WorkspaceId**（`string`）：大部分写作和文本加工接口使用，格式如 `llm-xxxxx`。
- **AgentKey**（`string`）：SearchNews、ListBuildConfigs、GenerateImageTask、FetchImageTask、FeedbackDialogue 使用，格式如 `xxxxx_p_efm`。

两者不可混用，请根据具体接口要求传入对应字段。

### RunWritingV2 核心参数

根据 [RunWritingV2](../../raw/_short/api-aimiaobi-2023-08-01-runwritingv2-c908f14d478d0459.md) 文档：

| 参数 | 类型 | 必填 | 说明 |
|------|------|------|------|
| WorkspaceId | string | 是 | 业务空间 ID |
| WritingScene | string | 否 | 写作场景：`government`/`media`/`market`/`office`/`custom` |
| WritingStyle | string | 否 | 文体标识，通过 ListWritingStyles 获取 |
| PromptMode | string | 否 | `Template`（模板模式）或 `PE`（高级模式），为空时直接传 Prompt |
| DistributeWriting | boolean | 否 | 是否启用分步骤写作 |
| Step | string | 否 | 分步骤时的阶段：`OutlineGenerate` / `Writing` |
| Articles | array\<object\> | 否 | 引用文章列表（传入后将跳过联网检索） |
| TaskId | string | 否 | 多轮对话复用同一 TaskId |

**PromptMode 三种用法：**

1. **为空**：直接传 `Prompt`，推荐格式为"写作主题+篇幅+要求+禁止事项"。
2. **Template**：传 `WritingParams` 字典，字段定义参考 ListWritingStyles 返回的 `TemplateDefine[].Fields`。
3. **PE**：传 `WritingParams`，固定两个字段——`topic`（必填，主题）和 `prompt`（选填，其他要求）。

### RunAiHelperWriting 核心参数

根据 [RunAiHelperWriting](../../raw/_short/api-aimiaobi-2023-08-01-runaihelperwriting-9e965c7e9fdbd13a.md) 文档，该接口额外要求：

- `WritingScene`（必填）：`government`/`media`/`market`/`office`/`custom`
- `WritingStyle`（必填）：文体唯一标识 KEY
- `Prompt`（必填）：写作主题提示词

### 翻译支持语种

RunTranslateGeneration 的 `Prompt` 字段指定目标语言（源语言自动识别）：

| 目标语言 | Prompt 值 |
|----------|-----------|
| 英语 | English |
| 简体中文 | Chinese |
| 日语 | Japanese |
| 韩语 | Korean |
| 西班牙语 | Spanish |
| 法语 | French |
| 葡萄牙语 | Portuguese |
| 德语 | German |
| 意大利语 | Italian |

### 智能配图参数

GenerateImageTask 支持的图片风格（`Style`）：`<auto>`、`<portrait>`、`<3d cartoon>`、`watercolor`、`<photography>`、`<flat illustration>`、`<sketch>`、`<oil painting>`、`<chinese painting>`、`<anime>`。

支持尺寸（`Size`）：`1024*1024`、`720*1280`、`1280*720`。

配图为异步流程：先调用 GenerateImageTask 提交任务，再通过 FetchImageTask 轮询获取结果。

## 使用方式

### 请求协议

所有生成类接口均为 `POST` 请求，响应采用 **SSE（Server-Sent Events）** 流式协议。响应结构统一为：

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

SSE 事件类型包括：`task-started`（开始）、`result-generated`（生成中）、`task-finished`（结束）、`task-failed`（失败）。部分接口（如 RunContinueContent、RunSummaryGenerate）还返回顶层 `End` 布尔字段标识输出是否完成。

### 多轮对话

通过 `TaskId` 实现多轮对话关联：首次调用无需填写，系统自动生成；后续调用传入相同 `TaskId` 即表示属于同一组对话。`SessionId` 标识单轮对话，`OriginSessionId` 用于重新生成时关联原始对话。

> **注意**：RunWritingV2 文档中明确标注 `SessionId` 参数"已过期，不推荐传递"，多轮对话请优先使用 `TaskId` 机制。

### SDK 与调试

- 可在 OpenAPI Explorer 中直接调试并自动生成 SDK 代码示例。
- RunQuickWriting 由于 SSE 协议限制，OpenAPI 门户无法直接调试，需通过 Java 异步 SDK 调用。
- 全妙产品支持 iframe 嵌入集成。

### RAM 授权

所有接口的 RAM Action 格式为 `aimiaobi:<接口名>`，资源类型为全部资源（`*`），无额外条件关键字或关联操作。常见错误码 `403 NoPermission` 通常由 WorkspaceId 赋值错误导致。

## 限制和注意事项

1. **接口废弃**：RunWriting 已过时，务必使用 RunWritingV2 替代。
2. **引用文章与联网互斥**：RunWritingV2 中传入 `Articles` 参数后，联网检索将不会执行，`SearchSources` 参数失效。
3. **标题生成上限**：RunTitleGeneration 的 `TitleCount` 最大为 10；`DeduplicatedTitles` 去重集合总字数上限 5000 字。
4. **会话超时**：RunTextPolishing 文档注明同一 TaskId 共享会话，任务超时时间为 12 小时。
5. **SearchNews 数据源**：当前仅支持 `QuarkCommonNews`（夸克检索），返回字段中 `ImageUrls` 和 `UpdateTime` 已不再返回，不建议依赖。
6. **配图任务状态拼写**：GenerateImageTask 和 FetchImageTask 返回的 `TaskStatus` 枚举值存在拼写不一致（如 `SUCCESSED` vs `SUCCEEDED`、`PENDIN` vs `PENDING`），开发时建议做兼容处理。
7. **空间标识差异**：写作/加工类接口使用 `WorkspaceId`，而 SearchNews、ListBuildConfigs、配图、反馈接口使用 `AgentKey`，两者获取方式不同，请勿混淆。

## 来源文档

- [妙笔-创作文章](../../raw/_short/api-aimiaobi-2023-08-01-dir-wonderful-pen-creati-e71b73a5926a7710.md) · [官网](https://help.aliyun.com/zh/model-studio/api-aimiaobi-2023-08-01-dir-wonderful-pen-creative-articles)
- [RunAiHelperWriting](../../raw/_short/api-aimiaobi-2023-08-01-runaihelperwriting-9e965c7e9fdbd13a.md) · [官网](https://help.aliyun.com/zh/model-studio/api-aimiaobi-2023-08-01-runaihelperwriting)
- [RunWriting](../../raw/_short/api-aimiaobi-2023-08-01-runwriting-5e97e8ba3ea2e785.md) · [官网](https://help.aliyun.com/zh/model-studio/api-aimiaobi-2023-08-01-runwriting)
- [RunStepByStepWriting](../../raw/_short/api-aimiaobi-2023-08-01-runstepbystepwriting-4ff99b2db5069654.md) · [官网](https://help.aliyun.com/zh/model-studio/api-aimiaobi-2023-08-01-runstepbystepwriting)
- [RunTranslateGeneration - 中英翻译](../../raw/_short/api-aimiaobi-2023-08-01-runtranslategeneration-2f8d19c9f2356b75.md) · [官网](https://help.aliyun.com/zh/model-studio/api-aimiaobi-2023-08-01-runtranslategeneration)
- [RunTextPolishing - 润色](../../raw/_short/api-aimiaobi-2023-08-01-runtextpolishing-d2237dfca46f820a.md) · [官网](https://help.aliyun.com/zh/model-studio/api-aimiaobi-2023-08-01-runtextpolishing)
- [RunKeywordsExtractionGeneration - 关键词抽取](../../raw/_short/api-aimiaobi-2023-08-01-runkeywordsextractiongen-5ec2ef5a48d0ee19.md) · [官网](https://help.aliyun.com/zh/model-studio/api-aimiaobi-2023-08-01-runkeywordsextractiongeneration)
- [RunContinueContent - 内容续写](../../raw/_short/api-aimiaobi-2023-08-01-runcontinuecontent-ab23bb7881b05f49.md) · [官网](https://help.aliyun.com/zh/model-studio/api-aimiaobi-2023-08-01-runcontinuecontent)
- [RunWriteToneGeneration - 文风改写](../../raw/_short/api-aimiaobi-2023-08-01-runwritetonegeneration-4e42ab315d97d32e.md) · [官网](https://help.aliyun.com/zh/model-studio/api-aimiaobi-2023-08-01-runwritetonegeneration)
- [RunTitleGeneration - 标题生成](../../raw/_short/api-aimiaobi-2023-08-01-runtitlegeneration-a6c45cae66bbca21.md) · [官网](https://help.aliyun.com/zh/model-studio/api-aimiaobi-2023-08-01-runtitlegeneration)
- [RunSummaryGenerate - 摘要生成](../../raw/_short/api-aimiaobi-2023-08-01-runsummarygenerate-4842711c2c69d073.md) · [官网](https://help.aliyun.com/zh/model-studio/api-aimiaobi-2023-08-01-runsummarygenerate)
- [RunWritingV2](../../raw/_short/api-aimiaobi-2023-08-01-runwritingv2-c908f14d478d0459.md) · [官网](https://help.aliyun.com/zh/model-studio/api-aimiaobi-2023-08-01-runwritingv2)
- [SearchNews](../../raw/_short/api-aimiaobi-2023-08-01-searchnews-2c347c0bb8002e65.md) · [官网](https://help.aliyun.com/zh/model-studio/api-aimiaobi-2023-08-01-searchnews)
- [RunQuickWriting - 快速写作](../../raw/_short/api-aimiaobi-2023-08-01-runquickwriting-0e3b4ffec0852cef.md) · [官网](https://help.aliyun.com/zh/model-studio/api-aimiaobi-2023-08-01-runquickwriting)
- [ListBuildConfigs](../../raw/_short/api-aimiaobi-2023-08-01-listbuildconfigs-a6bef156747baddc.md) · [官网](https://help.aliyun.com/zh/model-studio/api-aimiaobi-2023-08-01-listbuildconfigs)
- [GenerateImageTask - 生成智能配图任务](../../raw/_short/api-aimiaobi-2023-08-01-generateimagetask-081ae48bd13db383.md) · [官网](https://help.aliyun.com/zh/model-studio/api-aimiaobi-2023-08-01-generateimagetask)
- [FetchImageTask - 获取图片任务执行结果](../../raw/_short/api-aimiaobi-2023-08-01-fetchimagetask-31305890a48151ef.md) · [官网](https://help.aliyun.com/zh/model-studio/api-aimiaobi-2023-08-01-fetchimagetask)
- [FeedbackDialogue - 反馈对话](../../raw/_short/api-aimiaobi-2023-08-01-feedbackdialogue-924bdb6696987000.md) · [官网](https://help.aliyun.com/zh/model-studio/api-aimiaobi-2023-08-01-feedbackdialogue)
- [RunExpandContent - 内容扩写](../../raw/_short/api-aimiaobi-2023-08-01-runexpandcontent-9ef545004396e6b9.md) · [官网](https://help.aliyun.com/zh/model-studio/api-aimiaobi-2023-08-01-runexpandcontent)
- [RunAbbreviationContent - 内容缩写](../../raw/_short/api-aimiaobi-2023-08-01-runabbreviationcontent-16382e8e5c8d6a6a.md) · [官网](https://help.aliyun.com/zh/model-studio/api-aimiaobi-2023-08-01-runabbreviationcontent)


