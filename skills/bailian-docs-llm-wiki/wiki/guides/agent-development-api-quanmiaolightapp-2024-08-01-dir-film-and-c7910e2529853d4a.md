# agent development api quanmiaolightapp 2024 08 01 dir film and c7910e2529853d4a

影视传媒智能拆条是百炼平台 QuanMiaoLightApp（2024-08-01 版本）提供的视频理解能力，通过 ASR、OCR、VL 等多模态识别与大语言模型结合，自动将长视频按内容主题拆分为独立片段。该 API 组支持节目、新闻及其他场景的视频处理，提供在线同步和异步两种调用模式，并允许开发者自定义 prompt 模板以适配不同业务需求。

## 前置条件

使用智能拆条 API 前，需在百炼控制台免费开通「影视传媒视频理解」服务：`https://bailian.console.aliyun.com/?tab=app#/app/app-market/quanmiao/video-comprehend`。所有接口均需传入 `workspaceId`（百炼业务空间唯一标识）。

## API 总览

根据 [影视传媒智能拆条](../../raw/_short/api-quanmiaolightapp-2024-08-01-dir-film-and-tel-ba1dc245c3d4270b.md) 目录，共包含 6 个接口：

| 接口 | 方法 | 路径 | 用途 |
|------|------|------|------|
| RunVideoDetectShot | POST | `/{workspaceId}/quanmiao/lightapp/runVideoDetectShot` | 在线同步拆条 |
| SubmitVideoDetectShotTask | POST | `/{workspaceId}/quanmiao/lightapp/submitVideoDetectShotTask` | 提交异步任务 |
| GetVideoDetectShotTask | GET | `/{workspaceId}/quanmiao/lightapp/getVideoDetectShotTask` | 查询异步任务状态与结果 |
| UpdateVideoDetectShotTask | PUT | `/{workspaceId}/quanmiao/lightapp/updateVideoDetectShotTask` | 修改任务状态（仅支持取消） |
| GetVideoDetectShotConfig | GET | `/{workspaceId}/quanmiao/lightapp/videoAnalysis/getVideoDetectShotConfig` | 获取并发配置 |
| UpdateVideoDetectShotConfig | PUT | `/{workspaceId}/quanmiao/lightapp/videoAnalysis/updateVideoDetectShotConfig` | 更新并发配置 |

## 支持的模型

LLM 模型（`modelId` / `preModelId`）可选值：

- `quanmiao-llm-max` — 推荐用于前置简化步骤
- `quanmiao-llm-max-thinking` — 支持深度思考（返回 `reasonText`）
- `quanmiao-llm-plus`
- `quanmiao-llm-turbo`

## 关键参数说明

### 分镜与识别方式

| 参数 | 说明 |
|------|------|
| `options` | 分镜方式，当前仅支持 `["ASR"]` |
| `recognitionOptions` | 内容识别方式，可多选：`ASR`（语音转文字）、`OCR`（画面文字）、`VL`（视觉理解） |
| `language` | 语音识别语言，默认 `chinese`，支持 english、japanese、korean、french 等 13 种语言及 `chineseEnglishFreely`（中英自由说） |

> **注意**：在线接口 [RunVideoDetectShot](../../raw/_short/api-quanmiaolightapp-2024-08-01-runvideodetectsh-e22229c3cc33bea4.md) 中 `options` 和 `recognitionOptions` 为**必填**，而异步接口 [SubmitVideoDetectShotTask](../../raw/_short/api-quanmiaolightapp-2024-08-01-submitvideodetec-f3c972892b17d8bd.md) 中这两个字段为**选填**。调用时请注意区分。

### Prompt 模板体系

系统内置多套 prompt 模板，通过 ID 引用或自定义覆盖：

| 参数 | 作用 | 内置模板示例 |
|------|------|-------------|
| `modelCustomPromptTemplateId` | LLM 生成拆条结果的 prompt | `videoDetectShotShowPrompt`（节目）、`videoDetectShotNewsPrompt`（新闻）、`videoDetectShotSecondShowPrompt`（节目二次拆分） |
| `modelVlCustomPromptTemplateId` | VL 视觉识别 prompt | `videoDetectShotVlShowPrompt`（节目）、`videoDetectShotVlNewsPrompt`（新闻） |
| `intelliSimpPromptTemplateId` | 前置简化输入的 prompt | `intelliSimpShowPrompt`、`intelliSimpSecondShowPrompt` |
| `prompt` | 自定义 LLM prompt（覆盖模板） | — |
| `vlPrompt` | 自定义 VL prompt（覆盖模板） | — |
| `intelliSimpPrompt` | 自定义简化 prompt（覆盖模板） | — |

模板搭配建议：
- `intelliSimpShowPrompt` → 配合 `videoDetectShotShowPrompt`
- `intelliSimpSecondShowPrompt` → 配合 `videoDetectShotSecondShowPrompt`

### 异步任务专属参数

| 参数 | 说明 |
|------|------|
| `deduplicationId` | 排重标识，相同值 72 小时内不允许重复提交 |
| `originalSessionId` | 基于历史任务重跑子任务时传入，可跳过前置步骤；历史数据超过 7 天可能失效，届时自动重跑全部步骤 |

## 场景化使用建议

### 节目场景

- 分镜：ASR
- 识别：ASR + VL
- 开启前置简化（`intelliSimpPromptTemplateId`），`preModelId` 推荐 `quanmiao-llm-max`
- 模板：`videoDetectShotShowPrompt` + `videoDetectShotVlShowPrompt`

### 新闻场景

- 分镜：ASR
- 识别：仅 ASR（新闻音频通常清晰标准，不推荐启用 VL）
- 模板：`videoDetectShotNewsPrompt`
- `preModelId` 推荐 `quanmiao-llm-max`

### 其他场景

- 音频清晰时优先 ASR 分镜 + ASR 识别
- 视频信息量较小时，建议**不使用**前置简化功能

## 返回结果结构

拆条结果位于 `payload.output.videoSplitResult`：

```json
{
  "text": "LLM 原始输出文本",
  "reasonText": "深度思考过程（thinking 模型）",
  "videoParts": [
    {
      "startTime": "HH:mm:ss",
      "endTime": "HH:mm:ss",
      "title": "片段标题",
      "summary": "片段简介"
    }
  ],
  "videoRecognitionResult": [
    {
      "startTime": 1758108425000,
      "endTime": 1758108500000,
      "asr": "语音转文字内容",
      "ocr": "画面文字",
      "vl": "视觉描述"
    }
  ]
}
```

> **注意**：`videoParts` 为结构化解析结果，若解析失败则该字段不存在，需自行从 `text` 字段解析 JSON。`videoRecognitionResult` 中的时间戳为毫秒级 long 类型，而 `videoParts` 中的时间为 `HH:mm:ss` 字符串格式，两者格式不同。

Token 消耗通过 `usage` 对象返回（`inputTokens`、`outputTokens`、`totalTokens`）。

## 异步任务管理

典型流程：

1. 调用 `SubmitVideoDetectShotTask` 提交任务，获取 `taskId`
2. 轮询 `GetVideoDetectShotTask` 查询状态，`taskStatus` 为 `SUCCESSED` 时读取结果
3. 如需取消，调用 `UpdateVideoDetectShotTask`，传入 `taskStatus: "CANCELED"`

并发配置通过 [GetVideoDetectShotConfig](../../raw/_short/api-quanmiaolightapp-2024-08-01-getvideodetectsh-9cd22ac53507d103.md) 查询、[UpdateVideoDetectShotConfig](../../raw/_short/api-quanmiaolightapp-2024-08-01-updatevideodetec-4e8f4cc6d43a8ca0.md) 修改，`asyncConcurrency` 取值范围为 **[2, 10]**。

## 限制与注意事项

- 所有接口的 RAM 授权 Action 前缀为 `quanmiaolightapp:`，资源类型为全部资源（不支持资源级授权）
- 常见错误码 `403 NoPermission`：检查 `workspaceId` 是否正确赋值
- 异步任务排重窗口为 72 小时；历史任务数据保留约 7 天
- 在线接口为流式返回（header 中含 `event` 字段如 `task-finished`），异步接口为标准 JSON 响应
- 自定义 prompt 中需保留 `{query}` 占位符，系统会将识别结果注入该位置
- 所有接口于 2025-10-20 新增上线

## 来源文档

- [影视传媒智能拆条](../../raw/_short/api-quanmiaolightapp-2024-08-01-dir-film-and-tel-ba1dc245c3d4270b.md) · [官网](https://help.aliyun.com/zh/model-studio/api-quanmiaolightapp-2024-08-01-dir-film-and-television-media-intelligent-strip)
- [SubmitVideoDetectShotTask - 智能拆条-提交异步任务](../../raw/_short/api-quanmiaolightapp-2024-08-01-submitvideodetec-f3c972892b17d8bd.md) · [官网](https://help.aliyun.com/zh/model-studio/api-quanmiaolightapp-2024-08-01-submitvideodetectshottask)
- [GetVideoDetectShotTask - 智能拆条-获取异步任务状态和结果](../../raw/_short/api-quanmiaolightapp-2024-08-01-getvideodetectsh-75f397fd4cb3dd7a.md) · [官网](https://help.aliyun.com/zh/model-studio/api-quanmiaolightapp-2024-08-01-getvideodetectshottask)
- [UpdateVideoDetectShotConfig - 智能拆条-更新配置](../../raw/_short/api-quanmiaolightapp-2024-08-01-updatevideodetec-4e8f4cc6d43a8ca0.md) · [官网](https://help.aliyun.com/zh/model-studio/api-quanmiaolightapp-2024-08-01-updatevideodetectshotconfig)
- [UpdateVideoDetectShotTask - 智能拆条-修改异步任务状态](../../raw/_short/api-quanmiaolightapp-2024-08-01-updatevideodetec-b6d36bd79b9b35d6.md) · [官网](https://help.aliyun.com/zh/model-studio/api-quanmiaolightapp-2024-08-01-updatevideodetectshottask)
- [GetVideoDetectShotConfig - 智能拆条-获取配置](../../raw/_short/api-quanmiaolightapp-2024-08-01-getvideodetectsh-9cd22ac53507d103.md) · [官网](https://help.aliyun.com/zh/model-studio/api-quanmiaolightapp-2024-08-01-getvideodetectshotconfig)
- [RunVideoDetectShot - 智能拆条-在线任务](../../raw/_short/api-quanmiaolightapp-2024-08-01-runvideodetectsh-e22229c3cc33bea4.md) · [官网](https://help.aliyun.com/zh/model-studio/api-quanmiaolightapp-2024-08-01-runvideodetectshot)


