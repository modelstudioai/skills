# agent development api quanmiaolightapp 2024 08 01 dir film and c7910e2529853d4a

本页汇总百炼「轻应用（QuanMiaoLightApp）」2024-08-01 版本下**影视传媒智能拆条**（视频分镜 + 内容识别 + LLM 合并成条）相关的 6 个 OpenAPI，覆盖在线调用、异步任务提交/查询/取消以及并发配置读写。拆条流程为：按 ASR 分镜 → 对每个分镜做 ASR/OCR/VL 识别 → （可选）简化文本 → LLM 合并生成带起止时间、标题、简介的条目，详见 [影视传媒智能拆条](../../raw/_short/api-quanmiaolightapp-2024-08-01-dir-film-and-tel-ba1dc245c3d4270b.md)。

## 接口总览

| 接口 | 方法与路径 | 用途 | RAM Action（访问级别） |
| --- | --- | --- | --- |
| RunVideoDetectShot | `POST /{workspaceId}/quanmiao/lightapp/runVideoDetectShot` | 在线（流式）拆条 | `quanmiaolightapp:RunVideoDetectShot`（none） |
| SubmitVideoDetectShotTask | `POST /{workspaceId}/quanmiao/lightapp/submitVideoDetectShotTask` | 提交异步任务，返回 taskId | `...:SubmitVideoDetectShotTask`（create） |
| GetVideoDetectShotTask | `GET /{workspaceId}/quanmiao/lightapp/getVideoDetectShotTask` | 查询任务状态与结果 | `...:GetVideoDetectShotTask`（get） |
| UpdateVideoDetectShotTask | `PUT /{workspaceId}/quanmiao/lightapp/updateVideoDetectShotTask` | 修改任务状态（当前仅取消） | `...:UpdateVideoDetectShotTask`（update） |
| GetVideoDetectShotConfig | `GET /{workspaceId}/quanmiao/lightapp/videoAnalysis/getVideoDetectShotConfig` | 读取异步并发数 | `...:GetVideoDetectShotConfig`（get） |
| UpdateVideoDetectShotConfig | `PUT /{workspaceId}/quanmiao/lightapp/videoAnalysis/updateVideoDetectShotConfig` | 设置异步并发数 | `...:UpdateVideoDetectShotConfig`（update） |

所有接口的资源类型均为「全部资源（`*`）」，不支持资源级授权，无条件关键字与关联操作。

## 前置条件

- 需先在百炼控制台开通「影视传媒视频理解」应用（免费开通）：`https://bailian.console.aliyun.com/?tab=app#/app/app-market/quanmiao/video-comprehend`。
- 路径参数 `workspaceId` 为百炼业务空间唯一标识（形如 `llm-xxx`），所有接口必填；赋值错误会返回 `403 NoPermission`。
- 可在 OpenAPI Explorer 中直接调试并生成 SDK 示例，免去手工签名。

## 支持的模型与识别方式

**LLM 模型（`modelId` / `preModelId` 可选值相同）：**

- `quanmiao-llm-max`
- `quanmiao-llm-max-thinking`（带深度思考，结果体现在 `reasonText`）
- `quanmiao-llm-plus`
- `quanmiao-llm-turbo`

`preModelId` 用于执行前置简化 prompt（`intelliSimpPrompt`），官方推荐 `quanmiao-llm-max`。

**分镜方式 `options`：** 当前仅 `ASR`。

**分镜内容识别 `recognitionOptions`：** `ASR`、`OCR`、`VL`，可多选，结果分别落在 `videoRecognitionResult[].asr / ocr / vl`。

**语音识别语言 `language`：** `chinese`（默认）、`english`、`japanese`、`french`、`chineseEnglishFreely`（中英文自由说）、`arabic`、`korean`、`malay`、`thai`、`portuguese`、`spanish`、`indonesian`、`vietnamese`。

## 关键参数

### 拆条请求公共参数（Run / Submit）

| 参数 | 类型 | 说明 |
| --- | --- | --- |
| `videoUrl` | string | 必填，视频地址，如 `https://xxx.mp4` |
| `modelId` | string | 生成拆条结果的 LLM |
| `options` | array\<string> | 分镜方式，`ASR` |
| `recognitionOptions` | array\<string> | 分镜识别方式，`ASR`/`OCR`/`VL` |
| `prompt` | string | 自定义 LLM 拆条 prompt（与模板 ID 二选一） |
| `modelCustomPromptTemplateId` | string | 拆条 prompt 模板 ID，如 `videoDetectShotShowPrompt` |
| `vlPrompt` / `modelVlCustomPromptTemplateId` | string | VL 识别的自定义 prompt / 模板 ID |
| `intelliSimpPrompt` / `intelliSimpPromptTemplateId` | string | 前置简化 LLM 输入文本的 prompt / 模板 ID |
| `preModelId` | string | 执行简化 prompt 的模型 |
| `taskId` | string | 任务唯一标识（可自定义传入） |
| `originalSessionId` | string | 配合历史 `taskId` 复用已生成数据，跳过前置步骤 |
| `language` | string | ASR 语言 |

异步接口独有：`deduplicationId`（业务排重键，相同值在**至少 72 小时**内不允许重复提交）。

> **注意**：`options` 与 `recognitionOptions` 在 [SubmitVideoDetectShotTask - 智能拆条-提交异步任务](../../raw/_short/api-quanmiaolightapp-2024-08-01-submitvideodetec-f3c972892b17d8bd.md) 中标注为「否」（选填），而在 [RunVideoDetectShot - 智能拆条-在线任务](../../raw/_short/api-quanmiaolightapp-2024-08-01-runvideodetectsh-e22229c3cc33bea4.md) 中标注为「是」（必填）。建议两端都显式传值，避免依赖默认行为。

> **注意**：`originalSessionId` 的说明提到「重跑 `generateOptions` 字段指定的子任务」，但两个接口的请求参数表中均无 `generateOptions` 字段，属于文档遗留描述；实际使用时只需传历史 `taskId` + `originalSessionId`。历史数据超过约 7 天可能查询失败，此时后台会自动重跑前置依赖子任务。

### 配置接口参数

- `UpdateVideoDetectShotConfig`：`asyncConcurrency`（integer，必填），离线任务并发数，取值范围 **[2, 10]**。
- `GetVideoDetectShotConfig`：仅需 `workspaceId`，返回 `data.asyncConcurrency`。

> **注意**：[GetVideoDetectShotConfig - 智能拆条-获取配置](../../raw/_short/api-quanmiaolightapp-2024-08-01-getvideodetectsh-9cd22ac53507d103.md) 中 `code` 声明为 string，但示例返回的是数字 `200`；解析时建议做宽松类型处理，业务成功判定以 `success` / `httpStatusCode` 为准。

## 使用方式

### 异步流程（推荐用于长视频/批量）

1. `SubmitVideoDetectShotTask` 提交，取 `data.taskId`；建议同时传 `deduplicationId` 防重复。
2. 轮询 `GetVideoDetectShotTask`（`workspaceId` + `taskId`），读取 `data.taskStatus`（成功态示例为 `SUCCESSED`）与 `data.payload.output.videoSplitResult`。
3. 需要中止时调用 `UpdateVideoDetectShotTask`，`taskStatus=CANCELED`。
4. 批量场景先用 `UpdateVideoDetectShotConfig` 调整并发（2~10），用 `GetVideoDetectShotConfig` 校验。

异步查询返回还包含 `data.header`（`event`、`sessionId`、`traceId`、`errorCode/errorMessage`）、`data.payload.usage`（token 用量）、`data.taskRunInfo`（`responseTime` 运行时长、`concurrentChargeEnable` 为 true 时按实际运行时长计量）以及 `data.errorMessage`。

### 在线流程

`RunVideoDetectShot` 为流式输出，返回体由 `header` + `payload` + `requestId` 组成，`header.event` 用于标识事件（如 `task-finished`），最终结果同样位于 `payload.output.videoSplitResult`。在线接口不返回 `taskStatus`，需以事件与 `header.errorCode` 判断结束与异常。

### 结果结构

```json
{
  "payload": {
    "output": {
      "videoSplitResult": {
        "text": "拆条结果原文",
        "reasonText": "深度思考结果",
        "videoParts": [{ "startTime": "HH:mm:ss", "endTime": "HH:mm:ss", "title": "...", "summary": "..." }],
        "videoRecognitionResult": [
          { "startTime": 1756433675000, "endTime": 1756433679000, "asr": "...", "ocr": "...", "vl": "..." }
        ]
      }
    },
    "usage": { "inputTokens": 4546, "outputTokens": 820, "totalTokens": 5366 }
  }
}
```

- `videoParts` 为结构化拆条结果，**结构化失败时该字段不存在**，此时必须回退解析 `text`。字段结构由 prompt 决定，可通过 `modelCustomPromptTemplateId`（模板可经 `/getLightAppGeneralConfig` 获取）或自定义 `prompt` 改写。
- `videoRecognitionResult[].startTime/endTime` 为毫秒时间戳（long），与 prompt 输出中的 `HH:mm:ss` 字符串格式不同，需分别处理。

## 场景化配置建议

| 场景 | 分镜 `options` | 识别 `recognitionOptions` | 拆条模板 | VL 模板 | 前置简化 |
| --- | --- | --- | --- | --- | --- |
| 节目 | ASR | ASR + VL | `videoDetectShotShowPrompt` | `videoDetectShotVlShowPrompt` | 建议开启 |
| 新闻 | ASR | 仅 ASR（不推荐启用 VL） | `videoDetectShotNewsPrompt` | 启用时用 `videoDetectShotVlNewsPrompt` | 按需 |
| 其他 | ASR（音频清晰且信息覆盖充分时） | ASR | 自定义 `prompt` | — | 信息量少时建议不开启 |

模板配对约束：`intelliSimpPromptTemplateId=intelliSimpShowPrompt` → `modelCustomPromptTemplateId=videoDetectShotShowPrompt`；`intelliSimpPromptTemplateId=intelliSimpSecondShowPrompt` → `modelCustomPromptTemplateId=videoDetectShotSecondShowPrompt`。两类场景均推荐 `preModelId=quanmiao-llm-max`。

自定义 prompt 可参考官方示例模板（`videoDetectShotNewsPrompt` / `videoDetectShotShowPrompt` / `videoDetectShotSecondShowPrompt`），其核心约定为：输入形如「时间区间：`HH:mm:ss`-`HH:mm:ss`，当前时间段内容：X，话者 id：Y」，用 `{query}` 占位；输出固定为 `{"results":[{"startTime","endTime","title","summary"}]}`；保持原始时间顺序，同主题连续区间合并，转场/广告独立成段且禁止与节目内容合并。

## 限制与注意事项

- 分镜方式目前只支持 `ASR`，无音频或音频质量差的视频效果会显著下降。
- 异步并发上限为 10，下限为 2；超出范围的 `asyncConcurrency` 取值不被支持。
- `deduplicationId` 排重窗口至少 72 小时，重跑同一业务标识需更换该值或改用新的 `taskId`。
- `UpdateVideoDetectShotTask` **当前仅支持 `CANCELED`**，不能用于置成功/失败等其他状态。

> **注意**：[UpdateVideoDetectShotTask - 智能拆条-修改异步任务状态](../../raw/_short/api-quanmiaolightapp-2024-08-01-updatevideodetec-b6d36bd79b9b35d6.md) 的返回示例中 `taskStatus` 为 `SUCCESSED`，与「仅支持取消」的入参约束不一致，示例仅为字段占位；请以实际返回的状态为准。另注意状态字面量为 `SUCCESSED`（非 `SUCCESS`/`SUCCEEDED`），字符串比较时不要写错。

> **注意**：`GetVideoDetectShotTask` 与 `RunVideoDetectShot` 文档中 `videoRecognitionResult` 的示例时间戳存在 `endTime` 小于 `startTime` 的情况，属示例数据错误，不代表真实语义；`header.errorCode`/`errorMessage` 的示例（如 `InvalidParam`、`Pop sign mismatch`）同样出现在「正常返回示例」中，仅用于展示字段，不应作为成功响应的判断依据。

- 全部 6 个接口的变更历史均记录为 **2025-10-20 新增 OpenAPI**；错误码统一参见 `https://api.aliyun.com/document/QuanMiaoLightApp/2024-08-01/errorCode`，最常见的是 `403 NoPermission`（检查 `workspaceId` 与 RAM 授权）。

## 来源文档

- [影视传媒智能拆条](../../raw/_short/api-quanmiaolightapp-2024-08-01-dir-film-and-tel-ba1dc245c3d4270b.md) · [官网](https://help.aliyun.com/zh/model-studio/api-quanmiaolightapp-2024-08-01-dir-film-and-television-media-intelligent-strip)
- [SubmitVideoDetectShotTask - 智能拆条-提交异步任务](../../raw/_short/api-quanmiaolightapp-2024-08-01-submitvideodetec-f3c972892b17d8bd.md) · [官网](https://help.aliyun.com/zh/model-studio/api-quanmiaolightapp-2024-08-01-submitvideodetectshottask)
- [GetVideoDetectShotTask - 智能拆条-获取异步任务状态和结果](../../raw/_short/api-quanmiaolightapp-2024-08-01-getvideodetectsh-75f397fd4cb3dd7a.md) · [官网](https://help.aliyun.com/zh/model-studio/api-quanmiaolightapp-2024-08-01-getvideodetectshottask)
- [UpdateVideoDetectShotTask - 智能拆条-修改异步任务状态](../../raw/_short/api-quanmiaolightapp-2024-08-01-updatevideodetec-b6d36bd79b9b35d6.md) · [官网](https://help.aliyun.com/zh/model-studio/api-quanmiaolightapp-2024-08-01-updatevideodetectshottask)
- [UpdateVideoDetectShotConfig - 智能拆条-更新配置](../../raw/_short/api-quanmiaolightapp-2024-08-01-updatevideodetec-4e8f4cc6d43a8ca0.md) · [官网](https://help.aliyun.com/zh/model-studio/api-quanmiaolightapp-2024-08-01-updatevideodetectshotconfig)
- [RunVideoDetectShot - 智能拆条-在线任务](../../raw/_short/api-quanmiaolightapp-2024-08-01-runvideodetectsh-e22229c3cc33bea4.md) · [官网](https://help.aliyun.com/zh/model-studio/api-quanmiaolightapp-2024-08-01-runvideodetectshot)
- [GetVideoDetectShotConfig - 智能拆条-获取配置](../../raw/_short/api-quanmiaolightapp-2024-08-01-getvideodetectsh-9cd22ac53507d103.md) · [官网](https://help.aliyun.com/zh/model-studio/api-quanmiaolightapp-2024-08-01-getvideodetectshotconfig)


