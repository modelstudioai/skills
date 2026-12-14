# agent development api quanmiaolightapp 2024 08 01 dir film and 8c271193d0843031

本文档汇总了阿里云百炼轻应用中“影视传媒视频理解”模块的核心 API 接口，涵盖异步任务提交、结果查询、配置管理及在线同步调用等功能。开发者可通过这些接口实现视频内容分析、字幕提取、剧情总结及角色识别等能力，并支持通过自定义 Prompt 进行差异化生成。

## 核心功能与模型支持

该模块主要提供两种调用模式：**离线异步任务**（推荐）和**在线同步接口**。

### 支持的模型
在视频视觉语言分析（VL）阶段，支持以下模型：
*   `quanmiao-vl-turbo`
*   `quanmiao-vl-plus`
*   `quanmiao-vl-max-thinking`
*   `quanmiao-vl-max`
*   `Qwen-VL-Post`

在文本加工/总结阶段，支持的大模型包括：
*   `quanmiao-llm-max` / `quanmiao-llm-max-thinking` / `quanmiao-llm-plus` / `quanmiao-llm-turbo`
*   通用 Qwen 系列：`qwen-max-latest`, `qwen-max`, `qwen-plus-latest`, `qwen-plus`, `qwen2.5-7b-instruct-1m`

> **注意**：不同文档对并发上限的描述存在差异。[SubmitVideoAnalysisTask](../../raw/_short/api-quanmiaolightapp-2024-08-01-submitvideoanaly-ef57ea0fcf15f145.md) 指出默认并发为 2，可调至 30；而 [RunVideoAnalysis](../../raw/_short/api-quanmiaolightapp-2024-08-01-runvideoanalysis-28068209a0c5c2cf.md) 中提到异步 API 可调整并发到 10。建议以控制台实际配置或最新 SDK 说明为准，通常异步任务并发数指后台同时运行的任务数。

### 主要任务类型
通过 `generateOptions` 参数控制执行流程，包含：
*   `videoAnalysis`：仅执行视频语言分析（VL）。
*   `videoGenerate`：执行 VL + 文本总结（默认）。
*   `videoTitleGenerate`：执行 VL + 文本总结 + 标题生成。
*   `videoMindMappingGenerate`：执行 VL + 文本总结 + 思维导图生成。
*   `videoRoleRecognition`：角色自动识别。

## 关键 API 接口详解

### 1. SubmitVideoAnalysisTask (提交异步任务)
这是推荐的接入方式，提交后实时返回 TaskID，无需等待执行结束。

*   **请求路径**: `POST /{workspaceId}/quanmiao/lightapp/videoAnalysis/submitVideoAnalysisTask`
*   **关键参数**:
    *   `videoUrl`: 视频的可下载 URL 地址。
    *   `videoModelId`: 指定 VL 模型。
    *   `modelId`: 指定文本总结模型。
    *   `snapshotInterval`: 抽帧间隔（秒），范围 [1, 10]，默认最佳实践通常为 2。
    *   `language`: 支持中文、英语、日语等多种语言。
    *   `videoRoles`: 可选，传入已知人物信息以提升角色识别准确率。
    *   `textProcessTasks`: 若需并行执行多个文本总结任务（最多 3 个），使用此字段替代单一 `modelId`。

详细参数定义请参考 [SubmitVideoAnalysisTask](../../raw/_short/api-quanmiaolightapp-2024-08-01-submitvideoanaly-ef57ea0fcf15f145.md)。

### 2. GetVideoAnalysisTask (获取任务结果)
用于轮询异步任务的执行状态和最终结果。

*   **请求路径**: `GET /{workspaceId}/quanmiao/lightapp/videoAnalysis/getVideoAnalysisTask`
*   **关键参数**: `taskId` (必填)。
*   **返回结构**:
    *   `header.event`: 任务状态 (`task-finished`, `task-failed`, 或中间态)。
    *   `payload.output.videoAnalysisResult`: VL 分析结果。
    *   `payload.output.videoGenerateResult`: 文本总结结果。
    *   `usage`: Token 消耗统计。

> **注意**：当返回 `header.errorCode = ViolationOfSecurityPolicy` 时，表示触发安全策略限制，业务数据为空，需修改输入内容。详见 [GetVideoAnalysisTask](../../raw/_short/api-quanmiaolightapp-2024-08-01-getvideoanalysis-376a3898e160c0b7.md)。

### 3. RunVideoAnalysis (在线同步接口)
适用于少量体验场景，全局仅支持 1 并发，需保持长连接等待结果。

*   **请求路径**: `POST /{workspaceId}/quanmiao/lightapp/runVideoAnalysis`
*   **特点**: 支持 SSE 协议[流式输出](../concepts/streaming-output.md)，但 OpenAPI 门户调试支持不完善，建议使用 Java/Python SDK。
*   **限制**: 不支持上传本地视频，必须提供公网可访问的 URL。

### 4. 配置管理接口
*   **UpdateVideoAnalysisConfig**: 修改异步任务并发数。
    *   路径: `PUT /{workspaceId}/quanmiao/lightapp/videoAnalysis/updateVideoAnalysisConfig`
    *   参数: `asyncConcurrency` (整数，范围 [2, 30])。
*   **GetVideoAnalysisConfig**: 查看当前并发配置。
    *   路径: `GET /{workspaceId}/quanmiao/lightapp/videoAnalysis/getVideoAnalysisConfig`
    *   参考: [UpdateVideoAnalysisConfig - 视频理解-更新配置](../../raw/_short/api-quanmiaolightapp-2024-08-01-updatevideoanaly-44a9b5fcf77ca530.md)

### 5. 任务取消接口
*   **UpdateVideoAnalysisTask**: 取消单个任务。
    *   参数: `taskId`, `taskStatus` (固定为 `CANCELED`)。
*   **UpdateVideoAnalysisTasks**: 批量取消任务。
    *   参数: `taskIds` (数组), `taskStatus` (固定为 `CANCELED`)。
    *   参考: [UpdateVideoAnalysisTasks - 视频理解-批量取消任务](../../raw/_short/api-quanmiaolightapp-2024-08-01-updatevideoanaly-c6982c38d7bb314f.md)

## 使用方式与最佳实践

### 权限配置
子账号调用需同时在 RAM 控制台和百炼控制台授权。
*   **RAM 策略**: 授予 `AliyunQuanMiaoLightAppFullAccess` 或自定义 Action (如 `quanmiaolightapp:SubmitVideoAnalysisTask`)。
*   **百炼控制台**: 在权限管理中添加子账号。

### 调度轮询建议
由于异步任务有并发限制，建议采用以下策略优化性能：
1.  **提交任务**: 串行提交即可，高负载时可适当 2~3 并发提交。
2.  **轮询结果**: 只需周期轮询最早未完成的 Top N 个任务（N = 配置的异步并发数）。后续任务处于排队状态，频繁轮询无意义且浪费配额。

### Agent 集成
Agent 可直接通过 Skill 调用视频理解能力：
*   **Skill Name**: `alibabacloud-bailian-videoanalysis`
*   **Skill URL**: https://skills.aliyun.com/skills/alibabacloud-bailian-videoanalysis

## 限制与注意事项

1.  **角色识别限制**: 默认可识别 16 个人物，每个角色 1 张图片。如需放宽限制或处理复杂多人场景，需联系产研团队。过多角色匹配可能导致超时。
2.  **视频格式**: 仅支持通过 URL 访问的视频文件，不支持直接上传本地二进制流。
3.  **Prompt 变量**:
    *   VL 阶段 Prompt 必须包含 `{videoAsrText}`。
    *   文本总结阶段 Prompt 必须包含 `{videoAsrText}` 和 `{videoAnalysisText}`。
4.  **模型降级**: 在文本总结阶段，如果输入超过 `qwen-max` 的上下文限制，系统可能自动降级到 `qwen-plus-latest` 以保证完整性，返回结果中 `modelReduce` 字段会标记此行为。
5.  **并发定义**: “并发”指的是后台同时运行的任务数量，而非 API 接口的 QPS 限制。超过并发数的任务会自动进入队列等待。

## 来源文档

- [影视传媒视频理解](../../raw/_short/api-quanmiaolightapp-2024-08-01-dir-film-and-tel-f33a395f20cdab57.md) · [官网](https://help.aliyun.com/zh/model-studio/api-quanmiaolightapp-2024-08-01-dir-film-and-television-media-video-understanding)
- [SubmitVideoAnalysisTask](../../raw/_short/api-quanmiaolightapp-2024-08-01-submitvideoanaly-ef57ea0fcf15f145.md) · [官网](https://help.aliyun.com/zh/model-studio/api-quanmiaolightapp-2024-08-01-submitvideoanalysistask)
- [GetVideoAnalysisTask](../../raw/_short/api-quanmiaolightapp-2024-08-01-getvideoanalysis-376a3898e160c0b7.md) · [官网](https://help.aliyun.com/zh/model-studio/api-quanmiaolightapp-2024-08-01-getvideoanalysistask)
- [UpdateVideoAnalysisConfig - 视频理解-更新配置](../../raw/_short/api-quanmiaolightapp-2024-08-01-updatevideoanaly-44a9b5fcf77ca530.md) · [官网](https://help.aliyun.com/zh/model-studio/api-quanmiaolightapp-2024-08-01-updatevideoanalysisconfig)
- [GetVideoAnalysisConfig - 视频理解-获取配置](../../raw/_short/api-quanmiaolightapp-2024-08-01-getvideoanalysis-f3d16ffdaca923e2.md) · [官网](https://help.aliyun.com/zh/model-studio/api-quanmiaolightapp-2024-08-01-getvideoanalysisconfig)
- [RunVideoAnalysis](../../raw/_short/api-quanmiaolightapp-2024-08-01-runvideoanalysis-28068209a0c5c2cf.md) · [官网](https://help.aliyun.com/zh/model-studio/api-quanmiaolightapp-2024-08-01-runvideoanalysis)
- [UpdateVideoAnalysisTask - 视频理解-修改异步任务状态](../../raw/_short/api-quanmiaolightapp-2024-08-01-updatevideoanaly-7af534ecee14a75d.md) · [官网](https://help.aliyun.com/zh/model-studio/api-quanmiaolightapp-2024-08-01-updatevideoanalysistask)
- [UpdateVideoAnalysisTasks - 视频理解-批量取消任务](../../raw/_short/api-quanmiaolightapp-2024-08-01-updatevideoanaly-c6982c38d7bb314f.md) · [官网](https://help.aliyun.com/zh/model-studio/api-quanmiaolightapp-2024-08-01-updatevideoanalysistasks)


