# agent development api quanmiaolightapp 2024 08 01 dir film and c7910e2529853d4a

影视传媒智能拆条是百炼轻应用（QuanMiaoLightApp）API 版本 `2024-08-01` 下的一组接口，用于将长视频按内容主题自动切分为带时间区间、标题和摘要的片段。该能力支持节目、新闻和其他三类场景，提供在线同步调用与异步任务两种模式，并允许通过 ASR/OCR/VL 识别组合及自定义 [prompt](prompt.md) 控制拆条粒度。使用前需在百炼控制台免费开通「影视传媒视频理解」应用。

## 接口总览

根据 [影视传媒智能拆条](../../raw/_short/api-quanmiaolightapp-2024-08-01-dir-film-and-tel-ba1dc245c3d4270b.md)，本目录共包含 6 个 OpenAPI：

| 接口 | 方法 | 路径（相对 `/{workspaceId}/quanmiao/lightapp/`） | 用途 |
| --- | --- | --- | --- |
| RunVideoDetectShot | POST | `runVideoDetectShot` | 在线任务，流式返回拆条结果 |
| SubmitVideoDetectShotTask | POST | `submitVideoDetectShotTask` | 提交异步任务，返回 taskId |
| GetVideoDetectShotTask | GET | `getVideoDetectShotTask` | 查询异步任务状态与结果 |
| UpdateVideoDetectShotTask | PUT | `updateVideoDetectShotTask` | 修改任务状态（目前仅支持取消） |
| GetVideoDetectShotConfig | GET | `videoAnalysis/getVideoDetectShotConfig` | 获取离线任务并发数配置 |
| UpdateVideoDetectShotConfig | PUT | `videoAnalysis/updateVideoDetectShotConfig` | 更新离线任务并发数配置 |

所有接口的 RAM Action 前缀为 `quanmiaolightapp:`，资源类型为全部资源（不支持资源级授权）。`workspaceId` 为路径参数，取值为百炼业务空间标识（形如 `llm-xxx`）。

> **注意**：配置类接口路径带有 `videoAnalysis/` 前缀，而任务类接口没有，拼接 URL 时不要混用。

## 支持的模型与识别方式

### LLM 模型（`modelId` / `preModelId`）

- `quanmiao-llm-max`（前置简化步骤推荐）
- `quanmiao-llm-max-thinking`（支持深度思考，结果中体现为 `reasonText`）
- `quanmiao-llm-plus`
- `quanmiao-llm-turbo`

### 分镜与内容识别

- `options`：分镜方式，当前仅支持 `ASR`。
- `recognitionOptions`：每个分镜的内容识别方式，可多选 `ASR`（语音转文字）、`OCR`（画面文字）、`VL`（画面内容理解）。
- `language`：ASR 语言，默认 `chinese`，另支持 english、japanese、korean、french、arabic、malay、thai、portuguese、spanish、indonesian、vietnamese 及 `chineseEnglishFreely`（中英自由说）。

> **注意**：`options` 与 `recognitionOptions` 在 [RunVideoDetectShot - 智能拆条-在线任务](../../raw/_short/api-quanmiaolightapp-2024-08-01-runvideodetectsh-e22229c3cc33bea4.md) 中标记为**必填**，而在 [SubmitVideoDetectShotTask - 智能拆条-提交异步任务](../../raw/_short/api-quanmiaolightapp-2024-08-01-submitvideodetec-f3c972892b17d8bd.md) 中为可选。建议两个接口都显式传入这两个字段，避免依赖默认行为。

## 关键参数

### 任务提交参数（Submit / Run 共有）

| 参数 | 类型 | 说明 |
| --- | --- | --- |
| `videoUrl` | string | 必填，视频地址（如 `https://xxx.mp4`） |
| `modelId` | string | 拆条 LLM 模型 |
| `prompt` | string | 自定义拆条 [prompt](prompt.md)，与 `modelCustomPromptTemplateId` 二选一 |
| `modelCustomPromptTemplateId` | string | 内置拆条模板 ID，如 `videoDetectShotShowPrompt`、`videoDetectShotNewsPrompt` |
| `vlPrompt` / `modelVlCustomPromptTemplateId` | string | VL 识别的自定义 [prompt](prompt.md) / 内置模板 ID |
| `intelliSimpPrompt` / `intelliSimpPromptTemplateId` | string | 前置简化 LLM 输入文本的 prompt / 模板 ID |
| `preModelId` | string | 执行前置简化的模型，推荐 `quanmiao-llm-max` |
| `taskId` | string | 任务唯一标识 |
| `originalSessionId` | string | 配合历史 `taskId` 复用已生成数据、跳过前置步骤；历史数据超过约 7 天会失效并自动重跑 |

异步接口额外支持 `deduplicationId`：相同排重标识的任务在至少 72 小时内不允许重复提交，可用于业务幂等。

### 模板搭配约束

- `intelliSimpPromptTemplateId = intelliSimpShowPrompt` → `modelCustomPromptTemplateId` 建议 `videoDetectShotShowPrompt`
- `intelliSimpPromptTemplateId = intelliSimpSecondShowPrompt` → 建议 `videoDetectShotSecondShowPrompt`
- 模板全文可通过 `/getLightAppGeneralConfig` 接口获取，作为自定义 prompt 的参考基底。

## 使用方式

### 在线任务

调用 `RunVideoDetectShot`，以流式方式返回，`header.event` 为 `task-finished` 时表示结束。适合短视频或需要即时结果的交互场景。

### 异步任务

1. `SubmitVideoDetectShotTask` 提交，响应 `data.taskId` 为任务标识。
2. 轮询 [GetVideoDetectShotTask - 智能拆条-获取异步任务状态和结果](../../raw/_short/api-quanmiaolightapp-2024-08-01-getvideodetectsh-75f397fd4cb3dd7a.md)，读取 `data.taskStatus`（成功态示例值为 `SUCCESSED`）与 `data.payload.output.videoSplitResult`。
3. 需要中止时调用 `UpdateVideoDetectShotTask`，传 `taskStatus=CANCELED`（当前唯一支持的取值）。

### 结果结构

`videoSplitResult` 核心字段：

- `text`：拆条结果原文（通常为 JSON 字符串，含 `results[]`，每项包含 `startTime`/`endTime`（HH:mm:ss）、`title`、`summary`）。
- `reasonText`：thinking 模型的深度思考内容。
- `videoParts`：结构化拆条数组；**若结构化失败该字段不存在**，需回退解析 `text`。字段结构随 prompt 变化，自定义 prompt 时需同步调整解析逻辑。
- `videoRecognitionResult[]`：各分镜的识别结果，含 `startTime`/`endTime`（毫秒时间戳）、`asr`、`ocr`、`vl`。
- `usage`：`inputTokens` / `outputTokens` / `totalTokens`。

异步结果还包含 `taskRunInfo`：`concurrentChargeEnable=true` 时按实际运行时长（`responseTime`）计量付费并发。

### 并发配置

通过 `UpdateVideoDetectShotConfig` 设置 `asyncConcurrency`（离线任务并发数），取值范围 **[2, 10]**；用 `GetVideoDetectShotConfig` 查询当前值。

## 场景化配置建议

| 场景 | 分镜 | 识别 | 拆条模板 | 前置简化 |
| --- | --- | --- | --- | --- |
| 节目 | ASR | ASR + VL | `videoDetectShotShowPrompt`（VL 用 `videoDetectShotVlShowPrompt`） | 建议开启 |
| 新闻 | ASR | 仅 ASR（不推荐启用 VL） | `videoDetectShotNewsPrompt`（VL 用 `videoDetectShotVlNewsPrompt`） | 可选 |
| 其他 | ASR（音频清晰且信息覆盖充分时） | ASR | 自定义 | 信息量少时建议不开启 |

自定义 prompt 的输出必须保持 `{"results":[{"startTime","endTime","title","summary"}]}` 的 JSON 结构，时间格式 `HH:mm:ss`，否则会影响 `videoParts` 的结构化解析。

## 限制与注意事项

- **开通前提**：必须先在百炼应用市场开通「影视传媒视频理解」（免费），否则无法调用。
- **权限**：`workspaceId` 赋值错误会返回 HTTP 403 `NoPermission`；RAM 授权需覆盖对应 `quanmiaolightapp:*` Action。
- **幂等窗口**：`deduplicationId` 去重保证期至少 72 小时；`originalSessionId` 依赖的历史数据约 7 天后可能失效。
- **状态枚举**：文档示例中的成功状态拼写为 `SUCCESSED`（非 `SUCCESS`），解析时请以接口实际返回为准。
- **变更历史**：全部 6 个接口均于 2025-10-20 新增，属于较新 API，字段可能持续演进，建议以 OpenAPI Explorer 调试结果为最终依据。

## 来源文档

- [SubmitVideoDetectShotTask - 智能拆条-提交异步任务](../../raw/_short/api-quanmiaolightapp-2024-08-01-submitvideodetec-f3c972892b17d8bd.md) · [官网](https://help.aliyun.com/zh/model-studio/api-quanmiaolightapp-2024-08-01-submitvideodetectshottask)
- [影视传媒智能拆条](../../raw/_short/api-quanmiaolightapp-2024-08-01-dir-film-and-tel-ba1dc245c3d4270b.md) · [官网](https://help.aliyun.com/zh/model-studio/api-quanmiaolightapp-2024-08-01-dir-film-and-television-media-intelligent-strip)
- [UpdateVideoDetectShotTask - 智能拆条-修改异步任务状态](../../raw/_short/api-quanmiaolightapp-2024-08-01-updatevideodetec-b6d36bd79b9b35d6.md) · [官网](https://help.aliyun.com/zh/model-studio/api-quanmiaolightapp-2024-08-01-updatevideodetectshottask)
- [GetVideoDetectShotTask - 智能拆条-获取异步任务状态和结果](../../raw/_short/api-quanmiaolightapp-2024-08-01-getvideodetectsh-75f397fd4cb3dd7a.md) · [官网](https://help.aliyun.com/zh/model-studio/api-quanmiaolightapp-2024-08-01-getvideodetectshottask)
- [UpdateVideoDetectShotConfig - 智能拆条-更新配置](../../raw/_short/api-quanmiaolightapp-2024-08-01-updatevideodetec-4e8f4cc6d43a8ca0.md) · [官网](https://help.aliyun.com/zh/model-studio/api-quanmiaolightapp-2024-08-01-updatevideodetectshotconfig)
- [GetVideoDetectShotConfig - 智能拆条-获取配置](../../raw/_short/api-quanmiaolightapp-2024-08-01-getvideodetectsh-9cd22ac53507d103.md) · [官网](https://help.aliyun.com/zh/model-studio/api-quanmiaolightapp-2024-08-01-getvideodetectshotconfig)
- [RunVideoDetectShot - 智能拆条-在线任务](../../raw/_short/api-quanmiaolightapp-2024-08-01-runvideodetectsh-e22229c3cc33bea4.md) · [官网](https://help.aliyun.com/zh/model-studio/api-quanmiaolightapp-2024-08-01-runvideodetectshot)


