# agent development api quanmiaolightapp 2024 08 01 dir film and c7910e2529853d4a

影视传媒智能拆条是百炼 QuanMiaoLightApp（API 版本 `2024-08-01`）下的视频理解能力，通过 ASR/OCR/VL 对视频分镜进行内容识别，再由大语言模型合并、切分并生成带标题与简介的时间区间。该目录共包含 6 个接口，覆盖在线任务、异步任务的提交/查询/取消，以及离线并发配置的读写。使用前需在百炼控制台免费开通「影视传媒视频理解」应用。

## 接口总览

完整清单见 [影视传媒智能拆条](../../raw/_short/api-quanmiaolightapp-2024-08-01-dir-film-and-tel-ba1dc245c3d4270b.md)。

| 接口 | 方法与路径 | 用途 |
| --- | --- | --- |
| RunVideoDetectShot | `POST /{workspaceId}/quanmiao/lightapp/runVideoDetectShot` | 在线（流式）拆条 |
| SubmitVideoDetectShotTask | `POST /{workspaceId}/quanmiao/lightapp/submitVideoDetectShotTask` | 提交异步任务，返回 taskId |
| GetVideoDetectShotTask | `GET /{workspaceId}/quanmiao/lightapp/getVideoDetectShotTask` | 查询异步任务状态与结果 |
| UpdateVideoDetectShotTask | `PUT /{workspaceId}/quanmiao/lightapp/updateVideoDetectShotTask` | 修改任务状态（当前仅支持取消） |
| GetVideoDetectShotConfig | `GET /{workspaceId}/quanmiao/lightapp/videoAnalysis/getVideoDetectShotConfig` | 读取离线并发数 |
| UpdateVideoDetectShotConfig | `PUT /{workspaceId}/quanmiao/lightapp/videoAnalysis/updateVideoDetectShotConfig` | 设置离线并发数 |

所有接口的 RAM Action 形如 `quanmiaolightapp:<接口名>`，资源类型为「全部资源」，不支持资源级授权。`workspaceId` 为必填路径参数（形如 `llm-xxx`），赋值错误会返回 HTTP 403 `NoPermission`。

## 支持的模型与识别方式

**LLM 模型**（`modelId`、`preModelId` 共用同一取值集合）：

- `quanmiao-llm-max`（前置简化步骤推荐值）
- `quanmiao-llm-max-thinking`（返回 `reasonText` 深度思考内容）
- `quanmiao-llm-plus`
- `quanmiao-llm-turbo`

**分镜方式** `options`：目前仅 `ASR`。

**分镜内容识别** `recognitionOptions`：`ASR`（音频转文字）、`OCR`（画面文字）、`VL`（画面内容理解），可多选，结果分别落在 `videoRecognitionResult[].asr / ocr / vl`。

**语音识别语言** `language`：`chinese`（默认）、`english`、`japanese`、`korean`、`french`、`arabic`、`malay`、`thai`、`portuguese`、`spanish`、`indonesian`、`vietnamese`、`chineseEnglishFreely`（中英文自由说）。

## 关键参数

以 [SubmitVideoDetectShotTask - 智能拆条-提交异步任务](../../raw/_short/api-quanmiaolightapp-2024-08-01-submitvideodetec-f3c972892b17d8bd.md) 为基准：

| 参数 | 类型 | 说明 |
| --- | --- | --- |
| `videoUrl` | string | 必填，视频地址（如 `https://xxx.mp4`） |
| `modelId` | string | 生成拆条结果的 LLM |
| `options` | array\<string\> | 分镜方式，`["ASR"]` |
| `recognitionOptions` | array\<string\> | 内容识别方式，如 `["ASR","VL"]` |
| `prompt` / `modelCustomPromptTemplateId` | string | 自定义 prompt 或内置模板 ID，二选一 |
| `vlPrompt` / `modelVlCustomPromptTemplateId` | string | VL 识别的自定义 prompt 或模板 ID |
| `intelliSimpPrompt` / `intelliSimpPromptTemplateId` | string | LLM 入参文本的前置简化 prompt / 模板 ID |
| `preModelId` | string | 执行前置简化的模型，推荐 `quanmiao-llm-max` |
| `deduplicationId` | string | 业务排重键，相同值在至少 72h 内不允许重复提交（仅异步接口） |
| `taskId` + `originalSessionId` | string | 基于历史任务重跑子任务，复用已生成数据跳过前置步骤 |
| `language` | string | ASR 语言 |

> **注意**：`options` 与 `recognitionOptions` 在异步提交接口中标注为「否」（可选），但在 [RunVideoDetectShot - 智能拆条-在线任务](../../raw/_short/api-quanmiaolightapp-2024-08-01-runvideodetectsh-e22229c3cc33bea4.md) 中标注为「是」（必填）。建议两种调用方式都显式传入这两个字段，避免依赖默认行为。

> **注意**：`originalSessionId` 的说明提到由 `generateOptions` 字段指定要重跑的子任务，但两个接口的请求参数表中均未列出 `generateOptions`。该描述可能来自其他轻应用接口的复用文案，实际使用前请以 OpenAPI Explorer 的最新元数据为准。

### 内置 Prompt 模板配对

| 场景 | `modelCustomPromptTemplateId` | `modelVlCustomPromptTemplateId` | `intelliSimpPromptTemplateId` |
| --- | --- | --- | --- |
| 节目 | `videoDetectShotShowPrompt` | `videoDetectShotVlShowPrompt` | `intelliSimpShowPrompt` |
| 节目（细粒度二次切分） | `videoDetectShotSecondShowPrompt` | 同上 | `intelliSimpSecondShowPrompt` |
| 新闻 | `videoDetectShotNewsPrompt` | `videoDetectShotVlNewsPrompt`（不推荐启用 VL） | — |

简化模板与拆条模板需成对使用：`intelliSimpShowPrompt` → `videoDetectShotShowPrompt`；`intelliSimpSecondShowPrompt` → `videoDetectShotSecondShowPrompt`。模板全文可通过 `/getLightAppGeneralConfig` 获取后改写为自定义 `prompt`。

## 使用方式

### 在线调用

直接调用 `runVideoDetectShot`，响应为流式结构，`header.event` 标识事件（如 `task-finished`），`payload.output.videoSplitResult` 承载结果，`payload.usage` 给出 token 消耗。适合短视频、需要即时反馈的场景。

### 异步调用

1. `submitVideoDetectShotTask` 提交，取返回的 `data.taskId`；
2. 轮询 `getVideoDetectShotTask`（入参 `workspaceId` + `taskId`），读取 `data.taskStatus`（成功态示例值 `SUCCESSED`）与 `data.payload.output.videoSplitResult`；
3. 需要中止时调用 `updateVideoDetectShotTask`，传 `taskStatus=CANCELED`。详见 [UpdateVideoDetectShotTask - 智能拆条-修改异步任务状态](../../raw/_short/api-quanmiaolightapp-2024-08-01-updatevideodetec-b6d36bd79b9b35d6.md)。

### 并发配置

`updateVideoDetectShotConfig` 的 `asyncConcurrency` 为必填整数，取值范围 `[2, 10]`，控制视频理解离线任务的并发数；用 `getVideoDetectShotConfig` 读回当前值（默认示例为 2）。注意这两个接口的路径多一层 `videoAnalysis`，与任务类接口不同。

### 结果解析

```json
{
  "videoSplitResult": {
    "text": "拆条原始文本",
    "reasonText": "深度思考内容",
    "videoParts": [{ "startTime": "00:00:04", "endTime": "00:00:26", "title": "天气预报", "summary": "..." }],
    "videoRecognitionResult": [
      { "startTime": 1758108425000, "endTime": 1748483740000, "asr": "...", "ocr": "...", "vl": "..." }
    ]
  }
}
```

- `videoParts` 是结构化拆条结果，**结构化失败时该字段不存在**，必须回退解析 `text`。其字段结构由 prompt 决定，自定义 prompt 时需同步调整解析逻辑。
- `videoRecognitionResult` 中的 `startTime`/`endTime` 为毫秒时间戳（long），而 prompt 输出的 `videoParts` 时间为 `HH:mm:ss` 字符串，两者格式不同，不要混用。
- 异步返回额外包含 `taskRunInfo.concurrentChargeEnable`（为 `true` 时按实际运行时长计量）与 `taskRunInfo.responseTime`。

## 场景选型建议

- **节目场景**：`options=["ASR"]`，`recognitionOptions=["ASR","VL"]`，开启前置简化，`preModelId=quanmiao-llm-max`。转场/广告会被单独成段，标题统一为「转场」。
- **新闻场景**：音频通常清晰标准，`recognitionOptions` 只选 `ASR`，不推荐启用 VL；使用新闻模板按主题合并片段。
- **其他场景**：音频能覆盖主要信息时优先纯 ASR；若视频信息量本身较小或识别所得信息较少，建议**不使用** `intelliSimpPromptTemplateId` / `intelliSimpPrompt`，避免简化步骤丢失有效信息。

## 限制与注意事项

- 必须先在百炼应用市场开通「影视传媒视频理解」（免费开通），否则无法调用。
- 分镜方式当前只有 `ASR` 一种，无音频或音频质量差的视频效果会显著下降。
- `deduplicationId` 的去重窗口为「至少 72 小时」，重试逻辑需考虑该约束；`originalSessionId` 依赖的历史数据超过约 7 天可能查询失败，此时系统会自动重跑前置子任务，耗时增加。
- `updateVideoDetectShotTask` 目前只接受 `CANCELED`，不能用于恢复或重置任务。
- 异步并发上限为 10，超出范围的 `asyncConcurrency` 会被拒绝。
- 常见错误：HTTP 403 `NoPermission`（检查 `workspaceId`）；完整错误码见 QuanMiaoLightApp 2024-08-01 错误中心。
- 本组接口均于 2025-10-20 新增，属于较新能力，参数与模板 ID 可能持续演进，建议在 OpenAPI Explorer 中调试并生成 SDK 示例后再集成。

## 来源文档

- [影视传媒智能拆条](../../raw/_short/api-quanmiaolightapp-2024-08-01-dir-film-and-tel-ba1dc245c3d4270b.md) · [官网](https://help.aliyun.com/zh/model-studio/api-quanmiaolightapp-2024-08-01-dir-film-and-television-media-intelligent-strip)
- [SubmitVideoDetectShotTask - 智能拆条-提交异步任务](../../raw/_short/api-quanmiaolightapp-2024-08-01-submitvideodetec-f3c972892b17d8bd.md) · [官网](https://help.aliyun.com/zh/model-studio/api-quanmiaolightapp-2024-08-01-submitvideodetectshottask)
- [GetVideoDetectShotTask - 智能拆条-获取异步任务状态和结果](../../raw/_short/api-quanmiaolightapp-2024-08-01-getvideodetectsh-75f397fd4cb3dd7a.md) · [官网](https://help.aliyun.com/zh/model-studio/api-quanmiaolightapp-2024-08-01-getvideodetectshottask)
- [UpdateVideoDetectShotTask - 智能拆条-修改异步任务状态](../../raw/_short/api-quanmiaolightapp-2024-08-01-updatevideodetec-b6d36bd79b9b35d6.md) · [官网](https://help.aliyun.com/zh/model-studio/api-quanmiaolightapp-2024-08-01-updatevideodetectshottask)
- [UpdateVideoDetectShotConfig - 智能拆条-更新配置](../../raw/_short/api-quanmiaolightapp-2024-08-01-updatevideodetec-4e8f4cc6d43a8ca0.md) · [官网](https://help.aliyun.com/zh/model-studio/api-quanmiaolightapp-2024-08-01-updatevideodetectshotconfig)
- [GetVideoDetectShotConfig - 智能拆条-获取配置](../../raw/_short/api-quanmiaolightapp-2024-08-01-getvideodetectsh-9cd22ac53507d103.md) · [官网](https://help.aliyun.com/zh/model-studio/api-quanmiaolightapp-2024-08-01-getvideodetectshotconfig)
- [RunVideoDetectShot - 智能拆条-在线任务](../../raw/_short/api-quanmiaolightapp-2024-08-01-runvideodetectsh-e22229c3cc33bea4.md) · [官网](https://help.aliyun.com/zh/model-studio/api-quanmiaolightapp-2024-08-01-runvideodetectshot)


