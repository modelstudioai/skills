# agent development api quanmiaolightapp 2024 08 01 dir film and c7910e2529853d4a

影视传媒智能拆条是百炼平台 QuanMiaoLightApp（2024-08-01 版本）提供的视频理解能力，通过 ASR、OCR、VL 等多模态识别与大语言模型结合，将长视频自动按内容主题拆分为独立片段。该功能支持节目、新闻和其他三种场景，提供在线同步和异步任务两种调用模式，并允许开发者自定义 prompt 模板以适配不同业务需求。使用前需在百炼控制台免费开通"影视传媒视频理解"服务。

## API 总览

智能拆条共包含 6 个接口，完整列表见 [影视传媒智能拆条](../../raw/_short/api-quanmiaolightapp-2024-08-01-dir-film-and-tel-ba1dc245c3d4270b.md)：

| 接口 | 方法 | 路径 | 用途 |
|------|------|------|------|
| RunVideoDetectShot | POST | `/{workspaceId}/quanmiao/lightapp/runVideoDetectShot` | 在线同步拆条 |
| SubmitVideoDetectShotTask | POST | `/{workspaceId}/quanmiao/lightapp/submitVideoDetectShotTask` | 提交异步拆条任务 |
| GetVideoDetectShotTask | GET | `/{workspaceId}/quanmiao/lightapp/getVideoDetectShotTask` | 查询异步任务状态与结果 |
| UpdateVideoDetectShotTask | PUT | `/{workspaceId}/quanmiao/lightapp/updateVideoDetectShotTask` | 修改任务状态（仅支持取消） |
| GetVideoDetectShotConfig | GET | `/{workspaceId}/quanmiao/lightapp/videoAnalysis/getVideoDetectShotConfig` | 获取并发配置 |
| UpdateVideoDetectShotConfig | PUT | `/{workspaceId}/quanmiao/lightapp/videoAnalysis/updateVideoDetectShotConfig` | 更新并发配置 |

所有接口的 RAM 授权 Action 前缀为 `quanmiaolightapp:`，资源类型均为全部资源（`*`），不支持资源级授权。

## 支持的模型

拆条流程涉及两个 LLM 调用环节，均可从以下模型中选择：

- **quanmiao-llm-max** — 推荐用于前置简化（`preModelId`）及主拆条生成
- **quanmiao-llm-max-thinking** — 带深度思考能力，返回结果中包含 `reasonText`
- **quanmiao-llm-plus**
- **quanmiao-llm-turbo**

此外，VL（视觉语言）模型用于画面内容识别，通过 `recognitionOptions` 中的 `VL` 选项启用。

## 关键参数说明

### 核心请求参数

详细参数定义见 [SubmitVideoDetectShotTask - 智能拆条-提交异步任务](../../raw/_short/api-quanmiaolightapp-2024-08-01-submitvideodetec-f3c972892b17d8bd.md)。

| 参数 | 类型 | 说明 |
|------|------|------|
| `workspaceId` | string | 百炼业务空间 ID，必填 |
| `videoUrl` | string | 视频地址（如 `https://xxx.mp4`），必填 |
| `modelId` | string | 主拆条 LLM 模型 |
| `options` | array\<string\> | 分镜方式，当前仅支持 `ASR` |
| `recognitionOptions` | array\<string\> | 内容识别方式，可选 `ASR`、`OCR`、`VL`，支持多选 |
| `language` | string | 语音识别语言，默认 `chinese`，支持英、日、韩、法、阿拉伯等 13 种语言 |
| `prompt` | string | 自定义主拆条 prompt |
| `vlPrompt` | string | 自定义 VL 识别 prompt |
| `modelCustomPromptTemplateId` | string | 内置拆条 prompt 模板 ID |
| `modelVlCustomPromptTemplateId` | string | 内置 VL prompt 模板 ID |
| `intelliSimpPromptTemplateId` | string | 前置简化 prompt 模板 ID |
| `intelliSimpPrompt` | string | 自定义前置简化 prompt |
| `preModelId` | string | 执行前置简化的模型，推荐 `quanmiao-llm-max` |
| `deduplicationId` | string | 排重标识，相同值 72 小时内不允许重复提交（仅异步接口） |
| `originalSessionId` | string | 历史任务会话 ID，用于跳过前置步骤加速重跑（数据超过 7 天可能失效） |

> **注意**：在线接口 [RunVideoDetectShot](../../raw/_short/api-quanmiaolightapp-2024-08-01-runvideodetectsh-e22229c3cc33bea4.md) 中 `options` 和 `recognitionOptions` 为**必填**，而异步接口 SubmitVideoDetectShotTask 中这两个字段为**选填**。开发时请注意区分。

### 内置 Prompt 模板配对关系

| 场景 | modelCustomPromptTemplateId | modelVlCustomPromptTemplateId | intelliSimpPromptTemplateId |
|------|---------------------------|------------------------------|----------------------------|
| 节目 | `videoDetectShotShowPrompt` | `videoDetectShotVlShowPrompt` | `intelliSimpShowPrompt` |
| 节目（二次拆分） | `videoDetectShotSecondShowPrompt` | — | `intelliSimpSecondShowPrompt` |
| 新闻 | `videoDetectShotNewsPrompt` | `videoDetectShotVlNewsPrompt` | — |

使用 `intelliSimpShowPrompt` 时应搭配 `videoDetectShotShowPrompt`；使用 `intelliSimpSecondShowPrompt` 时应搭配 `videoDetectShotSecondShowPrompt`。

## 使用方式

### 在线同步调用

调用 `RunVideoDetectShot`，以流式方式返回拆条结果。适用于短视频或需要即时响应的场景。返回结构包含 `header`（事件信息）和 `payload`（拆条结果 + token 用量）。

### 异步任务调用

1. **提交任务**：调用 `SubmitVideoDetectShotTask`，获得 `taskId`
2. **轮询结果**：调用 `GetVideoDetectShotTask`，传入 `taskId`，检查 `taskStatus` 字段（成功值为 `SUCCESSED`）
3. **取消任务**（可选）：调用 `UpdateVideoDetectShotTask`，将 `taskStatus` 设为 `CANCELED`

异步任务的并发数可通过 [GetVideoDetectShotConfig](../../raw/_short/api-quanmiaolightapp-2024-08-01-getvideodetectsh-9cd22ac53507d103.md) 查询，通过 UpdateVideoDetectShotConfig 修改，取值范围为 **[2, 10]**。

### 返回结果结构

拆条结果位于 `payload.output.videoSplitResult`：

- **`text`**：拆条结果的文本形式（始终存在）
- **`reasonText`**：深度思考过程（使用 thinking 模型时返回）
- **`videoParts`**：结构化拆条数组，每项包含 `startTime`、`endTime`、`title`、`summary`。**如果结构化解析失败，该字段不存在**，需自行解析 `text`
- **`videoRecognitionResult`**：各分镜的识别结果列表，包含 `startTime`、`endTime`、`asr`、`ocr`、`vl` 字段（按 `recognitionOptions` 选项填充）

Token 用量在 `payload.usage` 中返回（`inputTokens`、`outputTokens`、`totalTokens`）。

## 场景最佳实践

| 场景 | 分镜方式 | 识别方式 | 是否启用前置简化 | 备注 |
|------|---------|---------|----------------|------|
| 节目 | ASR | ASR + VL | 推荐开启 | VL 用于捕捉画面信息辅助判断转场 |
| 新闻 | ASR | 仅 ASR | 视情况 | 新闻音频通常清晰，不推荐启用 VL |
| 其他 | ASR | ASR | 信息量少时不建议开启 | 优先尝试纯 ASR，效果不足再加 VL |

## 限制与注意事项

- **前置条件**：必须先在百炼控制台开通"影视传媒视频理解"服务（免费）
- **排重机制**：异步接口的 `deduplicationId` 相同时，72 小时内拒绝重复提交
- **历史数据有效期**：`originalSessionId` 引用的历史任务数据超过约 7 天后可能失效，系统会自动重跑前置步骤
- **并发限制**：异步任务并发数范围 [2, 10]，超出范围的设置无效
- **任务取消**：UpdateVideoDetectShotTask 当前仅支持 `CANCELED` 状态，不支持暂停或恢复
- **权限错误**：HTTP 403 / `NoPermission` 通常由 `workspaceId` 赋值错误或 RAM 权限不足导致
- **结构化降级**：`videoParts` 字段可能因 LLM 输出格式异常而缺失，业务侧应做好 fallback 到 `text` 字段的解析逻辑

## 来源文档

- [影视传媒智能拆条](../../raw/_short/api-quanmiaolightapp-2024-08-01-dir-film-and-tel-ba1dc245c3d4270b.md) · [官网](https://help.aliyun.com/zh/model-studio/api-quanmiaolightapp-2024-08-01-dir-film-and-television-media-intelligent-strip)
- [SubmitVideoDetectShotTask - 智能拆条-提交异步任务](../../raw/_short/api-quanmiaolightapp-2024-08-01-submitvideodetec-f3c972892b17d8bd.md) · [官网](https://help.aliyun.com/zh/model-studio/api-quanmiaolightapp-2024-08-01-submitvideodetectshottask)
- [GetVideoDetectShotTask - 智能拆条-获取异步任务状态和结果](../../raw/_short/api-quanmiaolightapp-2024-08-01-getvideodetectsh-75f397fd4cb3dd7a.md) · [官网](https://help.aliyun.com/zh/model-studio/api-quanmiaolightapp-2024-08-01-getvideodetectshottask)
- [UpdateVideoDetectShotConfig - 智能拆条-更新配置](../../raw/_short/api-quanmiaolightapp-2024-08-01-updatevideodetec-4e8f4cc6d43a8ca0.md) · [官网](https://help.aliyun.com/zh/model-studio/api-quanmiaolightapp-2024-08-01-updatevideodetectshotconfig)
- [UpdateVideoDetectShotTask - 智能拆条-修改异步任务状态](../../raw/_short/api-quanmiaolightapp-2024-08-01-updatevideodetec-b6d36bd79b9b35d6.md) · [官网](https://help.aliyun.com/zh/model-studio/api-quanmiaolightapp-2024-08-01-updatevideodetectshottask)
- [GetVideoDetectShotConfig - 智能拆条-获取配置](../../raw/_short/api-quanmiaolightapp-2024-08-01-getvideodetectsh-9cd22ac53507d103.md) · [官网](https://help.aliyun.com/zh/model-studio/api-quanmiaolightapp-2024-08-01-getvideodetectshotconfig)
- [RunVideoDetectShot - 智能拆条-在线任务](../../raw/_short/api-quanmiaolightapp-2024-08-01-runvideodetectsh-e22229c3cc33bea4.md) · [官网](https://help.aliyun.com/zh/model-studio/api-quanmiaolightapp-2024-08-01-runvideodetectshot)


