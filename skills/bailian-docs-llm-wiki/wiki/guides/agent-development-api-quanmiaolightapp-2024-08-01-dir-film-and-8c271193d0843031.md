# agent development api quanmiaolightapp 2024 08 01 dir film and 8c271193d0843031

阿里云百炼轻应用“影视传媒视频理解”模块提供了一套完整的 API，用于对视频进行离线异步或在线同步分析。该功能支持字幕提取、内容总结、标题生成、思维导图构建及角色识别等任务，开发者可通过配置不同的模型和 Prompt 模板实现差异化的视频内容处理需求。

## 核心功能与接口概览

视频理解能力主要通过以下接口组合使用，推荐优先采用**离线异步模式**以获取更好的并发支持和稳定性：

| 接口名称 | 方法 | 描述 |
| :--- | :--- | :--- |
| **SubmitVideoAnalysisTask** | POST | 提交视频理解离线异步任务，实时返回 TaskID，无需等待执行结束。 |
| **GetVideoAnalysisTask** | GET | 查询异步任务的状态和结果（包括 VL 分析、文本总结、脑图等）。 |
| **RunVideoAnalysis** | POST | 在线同步调用接口，需保持连接等待结果，仅支持 Java/Python SDK，不推荐生产环境使用。 |
| **UpdateVideoAnalysisConfig** | PUT | 更新异步任务的并发配置。 |
| **GetVideoAnalysisConfig** | GET | 获取当前的异步任务并发配置。 |
| **UpdateVideoAnalysisTask** | PUT | 修改单个异步任务状态（目前仅支持取消 `CANCELED`）。 |
| **UpdateVideoAnalysisTasks** | PUT | 批量取消异步任务。 |

> **注意**：关于并发上限，[SubmitVideoAnalysisTask](../../raw/_short/api-quanmiaolightapp-2024-08-01-submitvideoanaly-ef57ea0fcf15f145.md) 文档指出默认并发为 2，可通过配置调整至 30；而 [RunVideoAnalysis](../../raw/_short/api-quanmiaolightapp-2024-08-01-runvideoanalysis-28068209a0c5c2cf.md) 文档中提到异步 API 可调整并发到 10。建议以控制台实际配置或最新官方公告为准，通常异步任务并发数越高，后台排队压力越小。

## 关键参数说明

在调用 `SubmitVideoAnalysisTask` 或 `RunVideoAnalysis` 时，以下参数决定了分析的效果和成本：

### 1. 模型选择 (`videoModelId` & `modelId`)
*   **视觉语言模型 (VL)**：用于画面分析。支持 `quanmiao-vl-turbo`, `quanmiao-vl-plus`, `quanmiao-vl-max-thinking`, `quanmiao-vl-max`, `Qwen-VL-Post`。
*   **大语言模型 (LLM)**：用于文本总结和加工。支持 `quanmiao-llm-max`, `quanmiao-llm-plus`, `qwen-max-latest`, `qwen-plus-latest` 等。
    *   *降级机制*：若使用 `qwen-max` 系列且输入超过 Prompt 上限，系统可能自动降级至 `qwen-plus-latest` 以保证信息完整性（见 [GetVideoAnalysisTask](../../raw/_short/api-quanmiaolightapp-2024-08-01-getvideoanalysis-376a3898e160c0b7.md) 返回字段 `modelReduce`）。

### 2. 任务选项 (`generateOptions`)
指定需要执行的子任务，包含关系如下：
*   `videoAnalysis`: 仅做视频语言分析（VL），耗时最短。
*   `videoGenerate`: **默认值**。包含 VL 分析和文本总结。
*   `videoTitleGenerate`: 包含 VL、文本总结及标题生成。
*   `videoMindMappingGenerate`: 包含 VL、文本总结及思维导图生成。
*   `videoRoleRecognition`: 角色自动识别。

### 3. 抽帧配置 (`frameSampleMethod`)
影响分析精度、耗时和成本的核心参数：
*   **standard (标准)**: 系统根据视频时长自动选择最佳间隔和像素，推荐大多数场景使用。
*   **fast (快速)**: 更低成本，精度略降。
*   **userdefined (自定义)**: 允许手动设置 `interval` (秒) 和 `pixel` (最大边像素)。
    *   *约束*：自定义模式的取值范围受限于标准模式对应的基准值（例如最小间隔 = max(标准间隔 - 0.2, 1)）。

### 4. Prompt 模板
*   **VL Prompt**: 必须包含 `{videoAsrText}` 变量。
*   **LLM Prompt**: 必须同时包含 `{videoAsrText}` 和 `{videoAnalysisText}` 变量。
*   若不传自定义 Prompt，系统将使用预设模板（如 `PlotDetail` 剧情详解、`Summary` 内容概述等）。

## 使用方式与最佳实践

### 异步任务调度策略
由于接口调用本身有 QPS 限制，但后台处理是并行的，建议遵循以下轮询逻辑（参考 [SubmitVideoAnalysisTask](../../raw/_short/api-quanmiaolightapp-2024-08-01-submitvideoanaly-ef57ea0fcf15f145.md)）：
1.  **提交阶段**：串行或低并发（2~3）提交任务。
2.  **轮询阶段**：只需周期性地查询最早提交的 Top N 个未完成任务（N = 当前配置的异步并发数）。后续任务处于排队状态，频繁轮询无意义且浪费配额。

### Agent 集成
Agent 开发者可直接通过 Skill 调用视频理解能力，无需自行封装 HTTP 请求：
*   **Skill Name**: `alibabacloud-bailian-videoanalysis`
*   **地址**: https://skills.aliyun.com/skills/alibabacloud-bailian-videoanalysis

### 权限配置
*   **主账号**：默认拥有所有权限。
*   **子账号/RAM 用户**：需在 RAM 控制台授予 `AliyunQuanMiaoLightAppFullAccess` 或自定义策略（Action: `quanmiaolightapp:*`），并在百炼控制台添加用户权限。

## 限制与注意事项

1.  **视频来源**：不支持上传本地文件，必须提供公网可访问的 URL (`videoUrl`)。
2.  **角色识别限制**：默认识别 16 个人物，每人 1 张参考图。如需放宽限制或处理复杂多人场景，需联系产研团队（钉钉群 `116015001424`）。过多的人物匹配可能导致超时。
3.  **安全策略拦截**：若 `GetVideoAnalysisTask` 返回 `header.errorCode = ViolationOfSecurityPolicy`，表示内容触发安全风控，业务数据将为空，需检查视频内容合规性。
4.  **同步接口局限**：`RunVideoAnalysis` 全局仅 1 并发，且 OpenAPI 门户不支持 SSE 调试，SDK 支持语言有限，仅建议用于少量体验或非生产环境。
5.  **Token 消耗**：视频越长、抽帧越密、Prompt 越复杂，消耗的 Token 越多。建议在 `snapshotInterval` 上权衡精度与成本，一般建议 1~3 秒一帧。

## 来源文档

- [SubmitVideoAnalysisTask](../../raw/_short/api-quanmiaolightapp-2024-08-01-submitvideoanaly-ef57ea0fcf15f145.md) · [官网](https://help.aliyun.com/zh/model-studio/api-quanmiaolightapp-2024-08-01-submitvideoanalysistask)
- [影视传媒视频理解](../../raw/_short/api-quanmiaolightapp-2024-08-01-dir-film-and-tel-f33a395f20cdab57.md) · [官网](https://help.aliyun.com/zh/model-studio/api-quanmiaolightapp-2024-08-01-dir-film-and-television-media-video-understanding)
- [UpdateVideoAnalysisConfig - 视频理解-更新配置](../../raw/_short/api-quanmiaolightapp-2024-08-01-updatevideoanaly-44a9b5fcf77ca530.md) · [官网](https://help.aliyun.com/zh/model-studio/api-quanmiaolightapp-2024-08-01-updatevideoanalysisconfig)
- [GetVideoAnalysisTask](../../raw/_short/api-quanmiaolightapp-2024-08-01-getvideoanalysis-376a3898e160c0b7.md) · [官网](https://help.aliyun.com/zh/model-studio/api-quanmiaolightapp-2024-08-01-getvideoanalysistask)
- [GetVideoAnalysisConfig - 视频理解-获取配置](../../raw/_short/api-quanmiaolightapp-2024-08-01-getvideoanalysis-f3d16ffdaca923e2.md) · [官网](https://help.aliyun.com/zh/model-studio/api-quanmiaolightapp-2024-08-01-getvideoanalysisconfig)
- [RunVideoAnalysis](../../raw/_short/api-quanmiaolightapp-2024-08-01-runvideoanalysis-28068209a0c5c2cf.md) · [官网](https://help.aliyun.com/zh/model-studio/api-quanmiaolightapp-2024-08-01-runvideoanalysis)
- [UpdateVideoAnalysisTask - 视频理解-修改异步任务状态](../../raw/_short/api-quanmiaolightapp-2024-08-01-updatevideoanaly-7af534ecee14a75d.md) · [官网](https://help.aliyun.com/zh/model-studio/api-quanmiaolightapp-2024-08-01-updatevideoanalysistask)
- [UpdateVideoAnalysisTasks - 视频理解-批量取消任务](../../raw/_short/api-quanmiaolightapp-2024-08-01-updatevideoanaly-c6982c38d7bb314f.md) · [官网](https://help.aliyun.com/zh/model-studio/api-quanmiaolightapp-2024-08-01-updatevideoanalysistasks)


