# agent development api quanmiaolightapp 2024 08 01 dir film and c7910e2529853d4a

本页汇总百炼轻应用（QuanMiaoLightApp，API 版本 `2024-08-01`）中「影视传媒智能拆条」目录下的全部 OpenAPI，包括在线拆条、异步任务提交/查询/取消，以及异步并发配置的读取与更新。智能拆条基于 ASR/OCR/VL 对视频分镜与内容识别，再由轻应用 LLM 合并区间并生成标题与简介，适用于节目、新闻及其他类型视频的自动切条。调用前需先在百炼控制台免费开通「影视传媒视频理解」应用。

## 接口清单

| 接口 | 方法与路径 | 用途 |
| --- | --- | --- |
| RunVideoDetectShot | `POST /{workspaceId}/quanmiao/lightapp/runVideoDetectShot` | 在线（流式）拆条 |
| SubmitVideoDetectShotTask | `POST /{workspaceId}/quanmiao/lightapp/submitVideoDetectShotTask` | 提交异步拆条任务 |
| GetVideoDetectShotTask | `GET /{workspaceId}/quanmiao/lightapp/getVideoDetectShotTask` | 查询异步任务状态与结果 |
| UpdateVideoDetectShotTask | `PUT /{workspaceId}/quanmiao/lightapp/updateVideoDetectShotTask` | 修改任务状态（当前仅支持取消） |
| GetVideoDetectShotConfig | `GET /{workspaceId}/quanmiao/lightapp/videoAnalysis/getVideoDetectShotConfig` | 获取异步任务并发数 |
| UpdateVideoDetectShotConfig | `PUT /{workspaceId}/quanmiao/lightapp/videoAnalysis/updateVideoDetectShotConfig` | 更新异步任务并发数 |

目录索引见 [影视传媒智能拆条](../../raw/_short/api-quanmiaolightapp-2024-08-01-dir-film-and-tel-ba1dc245c3d4270b.md)。所有接口均可在 OpenAPI Explorer 中直接调试并生成 SDK 示例。

## 前置条件与授权

- 开通「影视传媒视频理解」轻应用（免费）：`https://bailian.console.aliyun.com/?tab=app#/app/app-market/quanmiao/video-comprehend`。
- `workspaceId` 为百炼业务空间唯一标识（形如 `llm-xxx`），是所有接口的必填路径参数。
- RAM 授权 Action 为 `quanmiaolightapp:<接口名>`，资源类型为「全部资源」，无条件关键字与关联操作。例如 `quanmiaolightapp:SubmitVideoDetectShotTask`（create）、`quanmiaolightapp:GetVideoDetectShotTask`（get）、`quanmiaolightapp:UpdateVideoDetectShotConfig`（update）。
- 常见错误：HTTP 403 `NoPermission`，提示检查 `workspaceId` 的赋值。

## 支持的模型

`modelId`（拆条主 LLM）与 `preModelId`（执行前置简化 [prompt](prompt.md) 的模型）取值相同：

- `quanmiao-llm-max`（`preModelId` 推荐值）
- `quanmiao-llm-max-thinking`（返回 `reasonText` 深度思考内容）
- `quanmiao-llm-plus`
- `quanmiao-llm-turbo`

## 关键参数

### 分镜与识别

| 参数 | 类型 | 说明 |
| --- | --- | --- |
| `videoUrl` | string | 必填，视频地址，如 `https://xxx.mp4` |
| `options` | array\<string> | 分镜方式，当前仅 `ASR` |
| `recognitionOptions` | array\<string> | 分镜内容识别方式，可多选：`ASR`、`OCR`、`VL` |
| `language` | string | 语音识别语言，默认 `chinese`；另支持 `english`、`chineseEnglishFreely`、`japanese`、`korean`、`french`、`arabic`、`malay`、`thai`、`portuguese`、`spanish`、`indonesian`、`vietnamese` |

> **注意**：`options` 与 `recognitionOptions` 在 [RunVideoDetectShot - 智能拆条-在线任务](../../raw/_short/api-quanmiaolightapp-2024-08-01-runvideodetectsh-e22229c3cc33bea4.md) 中标注为**必填**，而在 [SubmitVideoDetectShotTask - 智能拆条-提交异步任务](../../raw/_short/api-quanmiaolightapp-2024-08-01-submitvideodetec-f3c972892b17d8bd.md) 中标注为**选填**。建议两条链路都显式传入，避免依赖默认行为。

### Prompt 相关

| 参数 | 说明 |
| --- | --- |
| `modelCustomPromptTemplateId` | 拆条结果生成 [prompt](prompt.md) 模板 ID，如 `videoDetectShotShowPrompt`、`videoDetectShotNewsPrompt`、`videoDetectShotSecondShowPrompt` |
| `prompt` | 自定义拆条 [prompt](prompt.md)（与模板 ID 二选一） |
| `modelVlCustomPromptTemplateId` | VL 识别 prompt 模板 ID，如 `videoDetectShotVlShowPrompt`、`videoDetectShotVlNewsPrompt` |
| `vlPrompt` | 自定义 VL 识别 prompt |
| `intelliSimpPromptTemplateId` | 前置「简化 LLM 入参文本」模板 ID，如 `intelliSimpShowPrompt`、`intelliSimpSecondShowPrompt` |
| `intelliSimpPrompt` | 自定义简化 prompt |
| `preModelId` | 执行简化 prompt 的模型，推荐 `quanmiao-llm-max` |

模板配对约定：`intelliSimpShowPrompt` → `videoDetectShotShowPrompt`；`intelliSimpSecondShowPrompt` → `videoDetectShotSecondShowPrompt`。模板列表可通过 `/getLightAppGeneralConfig` 接口获取。

### 任务控制（异步/在线通用部分）

- `taskId`：任务唯一标识，可自定义传入。
- `originalSessionId`：源任务会话标识。与历史 `taskId` 一起传入可复用历史任务已生成的数据、跳过前置子任务以提速；后台数据过期（如超过 7 天）时会自动重跑前置依赖。
- `deduplicationId`（仅异步提交）：业务排重键，相同值的数据在**至少 72 小时**内不允许重复提交。

> **注意**：`originalSessionId` 的说明中提到由 `generateOptions` 指定要重跑的子任务，但两个接口的请求参数表中均未列出 `generateOptions` 字段，属于文档滞后信息，实际以 OpenAPI 元数据为准。

## 使用方式

### 在线拆条

调用 `RunVideoDetectShot`，流式返回。响应体为 `header` + `payload` 结构：

- `header.event`：事件类型，结束为 `task-finished`；异常时 `errorCode`/`errorMessage` 有值（如 `InvalidParam`）。
- `header.sessionId`、`header.taskId`、`header.traceId`：用于后续复用与排障。
- `payload.output.videoSplitResult`：拆条结果。
- `payload.usage`：`inputTokens` / `outputTokens` / `totalTokens`。

### 异步拆条

1. `SubmitVideoDetectShotTask` 提交，返回 `data.taskId`。
2. 轮询 `GetVideoDetectShotTask`（入参 `workspaceId` + `taskId`），读取 `data.taskStatus`（成功示例值 `SUCCESSED`）、`data.errorMessage`，成功后从 `data.payload.output.videoSplitResult` 取结果。
3. 需要终止时调用 `UpdateVideoDetectShotTask`，`taskStatus=CANCELED`（当前仅支持取消），返回 `data.taskStatus` 与 `data.taskErrorMessage`。

异步链路的完整参数与场景建议见 [SubmitVideoDetectShotTask - 智能拆条-提交异步任务](../../raw/_short/api-quanmiaolightapp-2024-08-01-submitvideodetec-f3c972892b17d8bd.md)，结果字段定义见 [GetVideoDetectShotTask - 智能拆条-获取异步任务状态和结果](../../raw/_short/api-quanmiaolightapp-2024-08-01-getvideodetectsh-75f397fd4cb3dd7a.md)。

### 并发配置

- `GetVideoDetectShotConfig` 返回 `data.asyncConcurrency`。
- `UpdateVideoDetectShotConfig` 必填 `asyncConcurrency`，取值范围 **[2, 10]**，用于控制视频理解离线任务并发数。

详见 [UpdateVideoDetectShotConfig - 智能拆条-更新配置](../../raw/_short/api-quanmiaolightapp-2024-08-01-updatevideodetec-4e8f4cc6d43a8ca0.md)。

## 结果结构

`videoSplitResult` 主要字段：

| 字段 | 说明 |
| --- | --- |
| `text` | 拆条结果原文（通常为 JSON 字符串） |
| `reasonText` | 深度思考结果（thinking 模型） |
| `videoParts` | 结构化拆条数组；**结构化失败时该字段不存在**，需回退解析 `text`。字段随 prompt 自定义而变化 |
| `videoRecognitionResult` | 分镜识别结果列表，含 `startTime`、`endTime`（毫秒时间戳）、`asr`、`ocr`、`vl`，按 `recognitionOptions` 返回对应内容 |

默认 prompt 模板输出的每条结果包含 `startTime`、`endTime`（`HH:mm:ss`）、`title`、`summary`。异步接口额外返回 `taskRunInfo`（`concurrentChargeEnable` 为 true 时按实际运行时长计量、`responseTime` 运行时长）。

## 场景化配置建议

| 场景 | 分镜 | 内容识别 | 拆条模板 | VL 模板 | 简化入参 |
| --- | --- | --- | --- | --- | --- |
| 节目 | ASR | ASR + VL | `videoDetectShotShowPrompt` | `videoDetectShotVlShowPrompt` | 建议开启 |
| 新闻 | ASR | 仅 ASR（不推荐启用 VL） | `videoDetectShotNewsPrompt` | 如需 VL 用 `videoDetectShotVlNewsPrompt` | 可选 |
| 其他 | ASR（音频清晰且覆盖主要信息时优先） | ASR | 自定义 `prompt` | — | 信息量少时建议**不开启** |

三类场景均推荐 `preModelId=quanmiao-llm-max`。自定义 prompt 可参考原文给出的 `videoDetectShotNewsPrompt`（相邻同主题片段顺序合并、不合并时前段结束时间取后段开始时间减 1 秒）与 `videoDetectShotShowPrompt`（节目区间合并、转场/广告独立成区间且标题统一为「转场」、简介 ≤20 字）等模板，输入占位符为 `{query}`，输出须为 `{"results": [...]}` JSON。

## 限制与注意事项

- 分镜方式目前仅支持 `ASR`；`recognitionOptions` 仅在 `ASR`/`OCR`/`VL` 中选择。
- 异步任务修改状态仅支持 `CANCELED`，不能通过该接口重试或改参。
- 排重窗口至少 72 小时；历史任务数据复用窗口约 7 天，超期自动重跑前置步骤。
- 异步并发上限 10、下限 2，超出范围会校验失败。
- `videoParts` 不保证存在，客户端必须实现 `text` 兜底解析；自定义 prompt 会改变结构化字段。
- 调用前务必确认已开通视频理解应用且 `workspaceId` 与授权匹配，否则返回 403 `NoPermission`。

> **注意**：文档示例存在若干不一致，集成时不要以示例值为准：`GetVideoDetectShotConfig` 的 `code` 声明为 string 但示例返回数字 `200`；`videoRecognitionResult` 示例中 `endTime` 小于 `startTime`；任务成功状态拼写为 `SUCCESSED`（非 `SUCCEEDED`），判断状态时请按接口实际返回字符串匹配。本目录接口变更历史均记录为 2025-10-20「新增 OpenAPI」。

## 来源文档

- [影视传媒智能拆条](../../raw/_short/api-quanmiaolightapp-2024-08-01-dir-film-and-tel-ba1dc245c3d4270b.md) · [官网](https://help.aliyun.com/zh/model-studio/api-quanmiaolightapp-2024-08-01-dir-film-and-television-media-intelligent-strip)
- [SubmitVideoDetectShotTask - 智能拆条-提交异步任务](../../raw/_short/api-quanmiaolightapp-2024-08-01-submitvideodetec-f3c972892b17d8bd.md) · [官网](https://help.aliyun.com/zh/model-studio/api-quanmiaolightapp-2024-08-01-submitvideodetectshottask)
- [GetVideoDetectShotTask - 智能拆条-获取异步任务状态和结果](../../raw/_short/api-quanmiaolightapp-2024-08-01-getvideodetectsh-75f397fd4cb3dd7a.md) · [官网](https://help.aliyun.com/zh/model-studio/api-quanmiaolightapp-2024-08-01-getvideodetectshottask)
- [UpdateVideoDetectShotTask - 智能拆条-修改异步任务状态](../../raw/_short/api-quanmiaolightapp-2024-08-01-updatevideodetec-b6d36bd79b9b35d6.md) · [官网](https://help.aliyun.com/zh/model-studio/api-quanmiaolightapp-2024-08-01-updatevideodetectshottask)
- [UpdateVideoDetectShotConfig - 智能拆条-更新配置](../../raw/_short/api-quanmiaolightapp-2024-08-01-updatevideodetec-4e8f4cc6d43a8ca0.md) · [官网](https://help.aliyun.com/zh/model-studio/api-quanmiaolightapp-2024-08-01-updatevideodetectshotconfig)
- [GetVideoDetectShotConfig - 智能拆条-获取配置](../../raw/_short/api-quanmiaolightapp-2024-08-01-getvideodetectsh-9cd22ac53507d103.md) · [官网](https://help.aliyun.com/zh/model-studio/api-quanmiaolightapp-2024-08-01-getvideodetectshotconfig)
- [RunVideoDetectShot - 智能拆条-在线任务](../../raw/_short/api-quanmiaolightapp-2024-08-01-runvideodetectsh-e22229c3cc33bea4.md) · [官网](https://help.aliyun.com/zh/model-studio/api-quanmiaolightapp-2024-08-01-runvideodetectshot)


