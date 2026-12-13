# agent development api quanmiaolightapp 2024 08 01 dir film and c7910e2529853d4a

本页汇总百炼「全妙轻应用」`QuanMiaoLightApp / 2024-08-01` 版本下**影视传媒智能拆条**（Video Detect Shot）相关的 6 个 OpenAPI，包括在线拆条、异步任务提交/查询/取消，以及异步并发配置的读写。拆条能力基于 ASR/OCR/VL 对视频分镜与内容识别，再由全妙 LLM 合并区间并生成标题与简介，适用于节目、新闻及其他类型视频的自动化条目切分。

## 接口总览

接口清单见 [影视传媒智能拆条](../../raw/_short/api-quanmiaolightapp-2024-08-01-dir-film-and-tel-ba1dc245c3d4270b.md)。

| 接口 | 方法与路径 | 用途 | RAM Action（访问级别） |
| --- | --- | --- | --- |
| RunVideoDetectShot | `POST /{workspaceId}/quanmiao/lightapp/runVideoDetectShot` | 在线（流式）拆条 | `quanmiaolightapp:RunVideoDetectShot`（none） |
| SubmitVideoDetectShotTask | `POST /{workspaceId}/quanmiao/lightapp/submitVideoDetectShotTask` | 提交异步任务，返回 `taskId` | `...:SubmitVideoDetectShotTask`（create） |
| GetVideoDetectShotTask | `GET /{workspaceId}/quanmiao/lightapp/getVideoDetectShotTask` | 查询任务状态与结果 | `...:GetVideoDetectShotTask`（get） |
| UpdateVideoDetectShotTask | `PUT /{workspaceId}/quanmiao/lightapp/updateVideoDetectShotTask` | 修改任务状态（当前仅支持取消） | `...:UpdateVideoDetectShotTask`（update） |
| GetVideoDetectShotConfig | `GET /{workspaceId}/quanmiao/lightapp/videoAnalysis/getVideoDetectShotConfig` | 读取异步并发数 | `...:GetVideoDetectShotConfig`（get） |
| UpdateVideoDetectShotConfig | `PUT /{workspaceId}/quanmiao/lightapp/videoAnalysis/updateVideoDetectShotConfig` | 设置异步并发数 | `...:UpdateVideoDetectShotConfig`（update） |

所有接口均以 `workspaceId`（百炼业务空间标识，形如 `llm-xxx`）作为路径参数，且不支持资源级授权（资源类型为「全部资源」）。可在 OpenAPI Explorer 中直接调试并生成 SDK 示例。

## 支持的模型与识别方式

- **LLM 模型（`modelId` / `preModelId`）**：`quanmiao-llm-max`、`quanmiao-llm-max-thinking`、`quanmiao-llm-plus`、`quanmiao-llm-turbo`。`preModelId` 用于执行前置简化 prompt，官方推荐 `quanmiao-llm-max`。
- **分镜方式（`options`）**：当前仅 `ASR`。
- **分镜内容识别（`recognitionOptions`）**：`ASR`、`OCR`、`VL`，可多选。
- **语音识别语言（`language`）**：`chinese`（默认）、`english`、`japanese`、`korean`、`french`、`arabic`、`malay`、`thai`、`portuguese`、`spanish`、`indonesian`、`vietnamese`、`chineseEnglishFreely`（中英文自由说）。

## 关键参数

在线与异步提交接口共享大部分参数，完整定义见 [SubmitVideoDetectShotTask - 智能拆条-提交异步任务](../../raw/_short/api-quanmiaolightapp-2024-08-01-submitvideodetec-f3c972892b17d8bd.md) 与 [RunVideoDetectShot - 智能拆条-在线任务](../../raw/_short/api-quanmiaolightapp-2024-08-01-runvideodetectsh-e22229c3cc33bea4.md)。

| 参数 | 类型 | 说明 |
| --- | --- | --- |
| `videoUrl` | string | 必填，视频地址（如 `https://xxx.mp4`） |
| `options` | array\<string\> | 分镜方式，取值 `ASR` |
| `recognitionOptions` | array\<string\> | 内容识别方式，`ASR`/`OCR`/`VL` |
| `modelId` | string | 拆条 LLM 模型 |
| `prompt` | string | 自定义拆条 prompt（与模板 ID 二选一） |
| `modelCustomPromptTemplateId` | string | 拆条 prompt 模板 ID，如 `videoDetectShotShowPrompt` |
| `vlPrompt` / `modelVlCustomPromptTemplateId` | string | VL 识别的自定义 prompt / 模板 ID，如 `videoDetectShotVlShowPrompt` |
| `intelliSimpPrompt` / `intelliSimpPromptTemplateId` | string | 前置「简化 LLM 入参文本」的 prompt / 模板 ID，如 `intelliSimpShowPrompt` |
| `preModelId` | string | 执行前置简化的模型 |
| `taskId` | string | 任务唯一标识（可自定义传入） |
| `originalSessionId` | string | 源任务会话标识，配合历史 `taskId` 复用已生成数据、跳过前置步骤 |
| `deduplicationId` | string | **仅异步提交接口**：业务排重键，重复值 72h 内不允许重复提交 |
| `language` | string | ASR 语言 |

> **注意**：`options` 与 `recognitionOptions` 在异步提交接口中标注为「否」（非必填），在在线接口 `RunVideoDetectShot` 中标注为「是」（必填）。为避免默认行为差异，建议两条链路都显式传入这两个字段。

### 模板配对约束

- `intelliSimpPromptTemplateId = intelliSimpShowPrompt` → `modelCustomPromptTemplateId` 建议 `videoDetectShotShowPrompt`；
- `intelliSimpPromptTemplateId = intelliSimpSecondShowPrompt` → `modelCustomPromptTemplateId` 建议 `videoDetectShotSecondShowPrompt`；
- 模板全集可通过 `/getLightAppGeneralConfig` 接口获取。

## 使用方式

### 前置条件

需先在百炼控制台开通「影视传媒视频理解」应用（免费开通）：
`https://bailian.console.aliyun.com/?tab=app#/app/app-market/quanmiao/video-comprehend`

### 异步链路（推荐用于长视频/批量）

1. 可选：调用 `UpdateVideoDetectShotConfig` 设置 `asyncConcurrency`（取值范围 **[2, 10]**），用 `GetVideoDetectShotConfig` 校验当前值。
2. `SubmitVideoDetectShotTask` 提交任务，从 `data.taskId` 取得任务 ID；建议同时传 `deduplicationId` 做幂等。
3. 轮询 `GetVideoDetectShotTask`（入参 `workspaceId` + `taskId`），读取 `data.taskStatus`（成功态示例值 `SUCCESSED`）与 `data.payload.output.videoSplitResult`。
4. 需要中止时调用 `UpdateVideoDetectShotTask`，`taskStatus=CANCELED`。

### 在线链路

`RunVideoDetectShot` 为流式输出，响应体由 `header`（含 `event`、`sessionId`、`taskId`、`traceId`、`errorCode`/`errorMessage`）与 `payload` 组成，结束事件示例为 `task-finished`。适合短视频、交互式调试场景。

### 结果结构

`payload.output.videoSplitResult` 包含：

- `text`：拆条结果文本（通常为 JSON 字符串，含 `results[].startTime/endTime/title/summary`，时间格式 `HH:mm:ss`）；
- `reasonText`：思考型模型的深度思考内容；
- `videoParts`：结构化拆条数组，字段随 prompt 变化；
- `videoRecognitionResult[]`：各分镜的 `startTime`/`endTime`（毫秒时间戳）与 `asr`/`ocr`/`vl` 文本。

另有 `payload.usage`（`inputTokens`/`outputTokens`/`totalTokens`）；异步接口额外返回 `taskRunInfo`（`concurrentChargeEnable`、`responseTime`）。

> **注意**：`videoParts` 在结构化解析失败时**不会返回**，此时必须回退解析 `text`。自定义 prompt 会改变结构化字段，消费端不要硬编码字段名。

## 场景化配置建议

| 场景 | 分镜 | 识别 | 拆条模板 | VL 模板 | 前置简化 |
| --- | --- | --- | --- | --- | --- |
| 节目 | ASR | ASR + VL | `videoDetectShotShowPrompt` | `videoDetectShotVlShowPrompt` | 建议开启 |
| 新闻 | ASR | 仅 ASR（不推荐启用 VL） | `videoDetectShotNewsPrompt` | 若启用则 `videoDetectShotVlNewsPrompt` | 可选 |
| 其他 | ASR（音频清晰且信息充分时） | ASR | 自定义 `prompt` | — | 信息量少时建议**不开启** |

三类场景均推荐 `preModelId = quanmiao-llm-max`。自定义 prompt 可参考原文中的 `videoDetectShotNewsPrompt`（按新闻主题顺序合并、不合并时结束时间取下一段起始时间减 1 秒）与 `videoDetectShotShowPrompt`（节目区间合并、转场独立成段并统一命名为「转场」、简介 ≤20 字）模板，输入占位符为 `{query}`，输出须为 `{"results":[{startTime,endTime,title,summary}]}`。

## 限制与注意事项

- **并发**：异步并发数仅支持 `[2, 10]`；`taskRunInfo.concurrentChargeEnable=true` 时按实际运行时长计量。
- **排重与复用**：`deduplicationId` 保证至少 72 小时内不重复提交；`originalSessionId` 复用历史数据，但后台数据过久（如超过 7 天）查询失败时会重跑前置子任务。
- **任务状态修改**：`UpdateVideoDetectShotTask` 目前**仅支持 `CANCELED`**，不能用于置成功或重试。
- **权限**：`workspaceId` 赋值错误会返回 `403 NoPermission`（`You are not authorized to perform this action, Please check the assignment of the workspaceId.`）。
- **变更历史**：本组接口均标注为 2025-10-20「新增 OpenAPI」，属较新能力，字段可能继续演进。

> **注意**：文档示例存在若干不一致，集成时以实际返回为准：
> 1. `UpdateVideoDetectShotTask` 仅接受 `CANCELED`，但返回示例中 `taskStatus` 为 `SUCCESSED`；
> 2. `GetVideoDetectShotConfig` 的 `code` 声明为 string，示例中却是数字 `200`；
> 3. `GetVideoDetectShotTask` 的 `videoRecognitionResult` 示例里 `startTime` 大于 `endTime`，且 `header.errorMessage`/`data.errorMessage` 在成功示例中仍填充了异常文案（如 `TIMEOUT_CLOSE_ORDER`、Flink UUID 报错），这些均为占位示例，不应作为判定成功的依据——请以 `success`、`taskStatus` 与 `header.errorCode` 综合判断。

## 来源文档

- [影视传媒智能拆条](../../raw/_short/api-quanmiaolightapp-2024-08-01-dir-film-and-tel-ba1dc245c3d4270b.md) · [官网](https://help.aliyun.com/zh/model-studio/api-quanmiaolightapp-2024-08-01-dir-film-and-television-media-intelligent-strip)
- [SubmitVideoDetectShotTask - 智能拆条-提交异步任务](../../raw/_short/api-quanmiaolightapp-2024-08-01-submitvideodetec-f3c972892b17d8bd.md) · [官网](https://help.aliyun.com/zh/model-studio/api-quanmiaolightapp-2024-08-01-submitvideodetectshottask)
- [GetVideoDetectShotTask - 智能拆条-获取异步任务状态和结果](../../raw/_short/api-quanmiaolightapp-2024-08-01-getvideodetectsh-75f397fd4cb3dd7a.md) · [官网](https://help.aliyun.com/zh/model-studio/api-quanmiaolightapp-2024-08-01-getvideodetectshottask)
- [UpdateVideoDetectShotTask - 智能拆条-修改异步任务状态](../../raw/_short/api-quanmiaolightapp-2024-08-01-updatevideodetec-b6d36bd79b9b35d6.md) · [官网](https://help.aliyun.com/zh/model-studio/api-quanmiaolightapp-2024-08-01-updatevideodetectshottask)
- [UpdateVideoDetectShotConfig - 智能拆条-更新配置](../../raw/_short/api-quanmiaolightapp-2024-08-01-updatevideodetec-4e8f4cc6d43a8ca0.md) · [官网](https://help.aliyun.com/zh/model-studio/api-quanmiaolightapp-2024-08-01-updatevideodetectshotconfig)
- [GetVideoDetectShotConfig - 智能拆条-获取配置](../../raw/_short/api-quanmiaolightapp-2024-08-01-getvideodetectsh-9cd22ac53507d103.md) · [官网](https://help.aliyun.com/zh/model-studio/api-quanmiaolightapp-2024-08-01-getvideodetectshotconfig)
- [RunVideoDetectShot - 智能拆条-在线任务](../../raw/_short/api-quanmiaolightapp-2024-08-01-runvideodetectsh-e22229c3cc33bea4.md) · [官网](https://help.aliyun.com/zh/model-studio/api-quanmiaolightapp-2024-08-01-runvideodetectshot)


