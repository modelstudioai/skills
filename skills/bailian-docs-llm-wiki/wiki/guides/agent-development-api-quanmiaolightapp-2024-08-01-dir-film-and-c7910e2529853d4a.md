# agent development api quanmiaolightapp 2024 08 01 dir film and c7910e2529853d4a

本页汇总百炼轻应用（QuanMiaoLightApp）`2024-08-01` 版本下「影视传媒智能拆条」目录的 API，用于将长视频按节目/新闻主题自动切分为带时间区间、标题和简介的片段。该能力提供在线（同步流式）与异步任务两种调用方式，并配套任务状态查询、取消及并发配置接口。使用前需先在百炼控制台免费开通「影视传媒视频理解」应用。

## 前置条件与接口总览

- 开通入口：`https://bailian.console.aliyun.com/?tab=app#/app/app-market/quanmiao/video-comprehend`
- 所有接口的路径均以 `workspaceId`（百炼业务空间标识，形如 `llm-xxx`）开头，RAM 授权 Action 前缀为 `quanmiaolightapp:`，资源类型为全部资源（不支持资源级授权）。
- 支持三种视频场景：**节目场景**、**新闻场景**、**其他场景**，不同场景的分镜方式与 [prompt](prompt.md) 模板选择差异较大。

接口清单见 [影视传媒智能拆条](../../raw/_short/api-quanmiaolightapp-2024-08-01-dir-film-and-tel-ba1dc245c3d4270b.md)：

| 接口 | 方法与路径 | 用途 |
| --- | --- | --- |
| RunVideoDetectShot | `POST /{workspaceId}/quanmiao/lightapp/runVideoDetectShot` | 在线任务，流式返回拆条结果 |
| SubmitVideoDetectShotTask | `POST /{workspaceId}/quanmiao/lightapp/submitVideoDetectShotTask` | 提交异步任务，返回 `taskId` |
| GetVideoDetectShotTask | `GET /{workspaceId}/quanmiao/lightapp/getVideoDetectShotTask` | 查询异步任务状态与结果 |
| UpdateVideoDetectShotTask | `PUT /{workspaceId}/quanmiao/lightapp/updateVideoDetectShotTask` | 修改任务状态（当前仅支持取消） |
| GetVideoDetectShotConfig | `GET /{workspaceId}/quanmiao/lightapp/videoAnalysis/getVideoDetectShotConfig` | 获取异步任务并发数 |
| UpdateVideoDetectShotConfig | `PUT /{workspaceId}/quanmiao/lightapp/videoAnalysis/updateVideoDetectShotConfig` | 设置异步任务并发数 |

> **注意**：配置类接口路径带有 `videoAnalysis` 段，而任务类接口没有，拼接 URL 时不要混用。

## 支持的模型与识别能力

LLM 模型（`modelId`、`preModelId` 共用同一组可选值）：

- `quanmiao-llm-max`（`preModelId` 推荐值）
- `quanmiao-llm-max-thinking`（返回中含 `reasonText` 深度思考内容）
- `quanmiao-llm-plus`
- `quanmiao-llm-turbo`

处理链路分三段，可分别控制：

1. **分镜** `options`：目前仅支持 `ASR`（按语音断句切分）。
2. **分镜内容识别** `recognitionOptions`：`ASR`（音频转文字）、`OCR`（画面文字）、`VL`（画面内容理解），可多选。
3. **LLM 合并拆条**：由 `prompt` / `modelCustomPromptTemplateId` 决定；可选前置简化步骤 `intelliSimpPrompt` / `intelliSimpPromptTemplateId` + `preModelId`，用于压缩送入 LLM 的文本。

语音识别语言 `language` 默认 `chinese`，另支持 `english`、`japanese`、`korean`、`french`、`arabic`、`malay`、`thai`、`portuguese`、`spanish`、`indonesian`、`vietnamese`、`chineseEnglishFreely`（中英文自由说）。

## 关键参数

### 公共参数（在线与异步一致）

| 参数 | 类型 | 说明 |
| --- | --- | --- |
| `workspaceId` | string | 必填，业务空间标识 |
| `videoUrl` | string | 必填，视频地址（如 `https://xxx.mp4`） |
| `options` | array\<string\> | 分镜方式，取值 `ASR` |
| `recognitionOptions` | array\<string\> | 识别方式，`ASR`/`OCR`/`VL` 多选 |
| `modelId` | string | 拆条 LLM 模型 |
| `prompt` / `modelCustomPromptTemplateId` | string | 自定义 [prompt](prompt.md) 或内置模板 ID |
| `vlPrompt` / `modelVlCustomPromptTemplateId` | string | VL 识别 [prompt](prompt.md) 或模板 ID |
| `intelliSimpPrompt` / `intelliSimpPromptTemplateId` / `preModelId` | string | 前置文本简化配置 |
| `taskId` | string | 任务唯一标识 |
| `originalSessionId` | string | 配合历史 `taskId` 复用已生成数据，跳过前置步骤 |
| `language` | string | ASR 语言 |

> **注意**：`options` 与 `recognitionOptions` 在 [RunVideoDetectShot - 智能拆条-在线任务](../../raw/_short/api-quanmiaolightapp-2024-08-01-runvideodetectsh-e22229c3cc33bea4.md) 中标记为**必填**，而在 [SubmitVideoDetectShotTask - 智能拆条-提交异步任务](../../raw/_short/api-quanmiaolightapp-2024-08-01-submitvideodetec-f3c972892b17d8bd.md) 中为选填。建议两条链路都显式传入，避免依赖默认行为。

### 异步任务专有参数

- `deduplicationId`：业务排重键，相同值在**至少 72 小时**内不允许重复提交。
- `originalSessionId`：历史数据超过 **7 天**可能查询失败，此时后台会自动重跑前置依赖子任务。

### 内置 prompt 模板与场景搭配

| 场景 | 分镜 / 识别 | `modelCustomPromptTemplateId` | `modelVlCustomPromptTemplateId` |
| --- | --- | --- | --- |
| 节目 | ASR / ASR+VL | `videoDetectShotShowPrompt` | `videoDetectShotVlShowPrompt` |
| 节目（二级细分） | ASR / ASR+VL | `videoDetectShotSecondShowPrompt` | 同上 |
| 新闻 | ASR / 仅 ASR（不推荐启用 VL） | `videoDetectShotNewsPrompt` | `videoDetectShotVlNewsPrompt` |
| 其他 | ASR / ASR | 按需自定义 | — |

模板配对约束：`intelliSimpPromptTemplateId=intelliSimpShowPrompt` 时搭配 `videoDetectShotShowPrompt`；`=intelliSimpSecondShowPrompt` 时搭配 `videoDetectShotSecondShowPrompt`。信息量小的视频建议**不开启**前置简化。完整模板列表可通过 `/getLightAppGeneralConfig` 接口获取。

## 使用方式

### 在线调用

直接 POST `runVideoDetectShot`，以流式事件返回，`header.event` 为 `task-finished` 表示结束，结果位于 `payload.output.videoSplitResult`。适合短视频、交互式调试。

### 异步调用

1. `submitVideoDetectShotTask` 提交，取回 `data.taskId`；
2. 轮询 `getVideoDetectShotTask`（入参 `workspaceId` + `taskId`），读取 `data.taskStatus`（成功态示例值 `SUCCESSED`）与 `data.payload.output.videoSplitResult`；
3. 需要中止时调用 `updateVideoDetectShotTask`，传 `taskStatus=CANCELED`（详见 [UpdateVideoDetectShotTask - 智能拆条-修改异步任务状态](../../raw/_short/api-quanmiaolightapp-2024-08-01-updatevideodetec-b6d36bd79b9b35d6.md)）。

### 结果结构

```json
{
  "payload": {
    "output": {
      "videoSplitResult": {
        "text": "拆条原始文本",
        "reasonText": "深度思考内容",
        "videoParts": [{ "startTime": "00:00:04", "endTime": "00:00:26", "title": "天气预报", "summary": "..." }],
        "videoRecognitionResult": [
          { "startTime": 1758108425000, "endTime": 1748483740000, "asr": "...", "ocr": "...", "vl": "..." }
        ]
      }
    },
    "usage": { "inputTokens": 4546, "outputTokens": 820, "totalTokens": 5366 }
  }
}
```

- `videoParts` 为结构化拆条结果，**结构化失败时该字段不存在**，需回退解析 `text`；其字段由 prompt 决定，自定义 prompt 时必须保持约定的 JSON 输出格式（`results` 数组含 `startTime`/`endTime`/`title`/`summary`，时间为 `HH:mm:ss`）。
- `videoRecognitionResult` 的时间戳为毫秒级 long，与 `videoParts` 的字符串时间格式不同。
- 异步返回额外包含 `taskRunInfo.concurrentChargeEnable`（为 `true` 时按实际运行时长计量）与 `responseTime`。

### 并发配置

`updateVideoDetectShotConfig` 的 `asyncConcurrency` 取值范围 **[2, 10]**，默认示例为 2；通过 `getVideoDetectShotConfig` 查询当前值。批量提交前先确认并发上限，避免任务排队。

## 限制与注意事项

- 未开通「影视传媒视频理解」或 `workspaceId` 赋值错误会返回 HTTP 403 `NoPermission`。
- 分镜方式目前只有 `ASR`，纯画面无音频的视频不适用。
- 排重窗口 72 小时、历史会话复用窗口约 7 天，重试逻辑需据此设计。
- 所有接口均可在 OpenAPI Explorer 中直接调试并生成 SDK 示例，免去手工签名。
- 本目录接口变更历史记录均为 2025-10-20「新增 OpenAPI」，属较新能力，字段可能继续演进，集成时建议对未知字段做兼容处理。

## 来源文档

- [SubmitVideoDetectShotTask - 智能拆条-提交异步任务](../../raw/_short/api-quanmiaolightapp-2024-08-01-submitvideodetec-f3c972892b17d8bd.md) · [官网](https://help.aliyun.com/zh/model-studio/api-quanmiaolightapp-2024-08-01-submitvideodetectshottask)
- [影视传媒智能拆条](../../raw/_short/api-quanmiaolightapp-2024-08-01-dir-film-and-tel-ba1dc245c3d4270b.md) · [官网](https://help.aliyun.com/zh/model-studio/api-quanmiaolightapp-2024-08-01-dir-film-and-television-media-intelligent-strip)
- [GetVideoDetectShotTask - 智能拆条-获取异步任务状态和结果](../../raw/_short/api-quanmiaolightapp-2024-08-01-getvideodetectsh-75f397fd4cb3dd7a.md) · [官网](https://help.aliyun.com/zh/model-studio/api-quanmiaolightapp-2024-08-01-getvideodetectshottask)
- [UpdateVideoDetectShotTask - 智能拆条-修改异步任务状态](../../raw/_short/api-quanmiaolightapp-2024-08-01-updatevideodetec-b6d36bd79b9b35d6.md) · [官网](https://help.aliyun.com/zh/model-studio/api-quanmiaolightapp-2024-08-01-updatevideodetectshottask)
- [GetVideoDetectShotConfig - 智能拆条-获取配置](../../raw/_short/api-quanmiaolightapp-2024-08-01-getvideodetectsh-9cd22ac53507d103.md) · [官网](https://help.aliyun.com/zh/model-studio/api-quanmiaolightapp-2024-08-01-getvideodetectshotconfig)
- [UpdateVideoDetectShotConfig - 智能拆条-更新配置](../../raw/_short/api-quanmiaolightapp-2024-08-01-updatevideodetec-4e8f4cc6d43a8ca0.md) · [官网](https://help.aliyun.com/zh/model-studio/api-quanmiaolightapp-2024-08-01-updatevideodetectshotconfig)
- [RunVideoDetectShot - 智能拆条-在线任务](../../raw/_short/api-quanmiaolightapp-2024-08-01-runvideodetectsh-e22229c3cc33bea4.md) · [官网](https://help.aliyun.com/zh/model-studio/api-quanmiaolightapp-2024-08-01-runvideodetectshot)


