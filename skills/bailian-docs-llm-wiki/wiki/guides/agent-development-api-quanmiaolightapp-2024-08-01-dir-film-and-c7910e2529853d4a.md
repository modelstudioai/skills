# agent development api quanmiaolightapp 2024 08 01 dir film and c7910e2529853d4a

影视传媒智能拆条 API 旨在通过大模型能力对视频内容进行自动化分镜与结构化提取，支持节目、新闻及通用场景。该功能提供异步任务提交、状态查询、配置管理及在线同步调用等多种接口模式，开发者可根据业务需求灵活选择处理流程。

## 核心功能与使用方式

智能拆条主要包含两种调用模式：**异步任务模式**和**在线同步模式**。

### 1. 异步任务模式
适用于长视频或高并发场景，通过“提交-轮询”机制获取结果。
*   **提交任务**：调用 `SubmitVideoDetectShotTask` 接口，传入视频 URL 及处理参数，系统返回 `taskId`。详见 [SubmitVideoDetectShotTask - 智能拆条-提交异步任务](../../raw/_short/api-quanmiaolightapp-2024-08-01-submitvideodetec-f3c972892b17d8bd.md)。
*   **获取结果**：使用 `GetVideoDetectShotTask` 接口，传入 `workspaceId` 和 `taskId` 查询任务状态及最终拆条结果。详见 [GetVideoDetectShotTask - 智能拆条-获取异步任务状态和结果](../../raw/_short/api-quanmiaolightapp-2024-08-01-getvideodetectsh-75f397fd4cb3dd7a.md)。
*   **取消任务**：若需中断正在进行的异步任务，可调用 `UpdateVideoDetectShotTask` 将状态更新为 `CANCELED`。

### 2. 在线同步模式
适用于实时性要求较高或短视频场景，直接返回处理结果。
*   **执行任务**：调用 `RunVideoDetectShot` 接口，同步返回视频识别与拆条的结构化数据。详见 [RunVideoDetectShot - 智能拆条-在线任务](../../raw/_short/api-quanmiaolightapp-2024-08-01-runvideodetectsh-e22229c3cc33bea4.md)。

## 关键参数说明

在调用上述接口时，以下参数对处理效果有显著影响：

| 参数名 | 类型 | 描述 | 推荐值/备注 |
| :--- | :--- | :--- | :--- |
| `videoUrl` | string | 待处理视频的公网访问地址 | 必填 |
| `modelId` | string | LLM 模型标识 | 可选：`quanmiao-llm-max`, `quanmiao-llm-plus`, `quanmiao-llm-turbo` 等 |
| `options` | array | 分镜方式 | 目前仅支持 `ASR`（基于语音识别的分镜） |
| `recognitionOptions` | array | 内容识别维度 | 可选：`ASR`, `OCR`, `VL`。根据场景组合使用 |
| `prompt` / `modelCustomPromptTemplateId` | string | 自定义 Prompt 或模板 ID | 用于控制输出格式和内容逻辑，如 `videoDetectShotShowPrompt` |
| `language` | string | 语音识别语言 | 默认 `chinese`，支持多语种 |
| `deduplicationId` | string | 排重字段 | 异步任务专用，防止重复提交相同视频 |

> **注意**：不同文档中关于 `options` 和 `recognitionOptions` 的必填性存在差异。在异步任务接口 [SubmitVideoDetectShotTask](../../raw/_short/api-quanmiaolightapp-2024-08-01-submitvideodetec-f3c972892b17d8bd.md) 中，`options` 为非必填；而在在线任务接口 [RunVideoDetectShot](../../raw/_short/api-quanmiaolightapp-2024-08-01-runvideodetectsh-e22229c3cc33bea4.md) 中，`options` 和 `recognitionOptions` 均标记为必填。建议开发者在集成时以实际接口调试为准，通常显式指定这些参数以获得更稳定的结果。

## 场景化配置建议

根据视频类型，官方提供了不同的最佳实践配置：

1.  **节目场景**：
    *   分镜方式：`ASR`
    *   识别选项：`ASR` + `VL`
    *   Prompt 模板：建议使用 `videoDetectShotShowPrompt`（LLM）和 `videoDetectShotVlShowPrompt`（VL）。
    *   优化：开启 `intelliSimpPromptTemplateId` 简化输入文本以提升效率。

2.  **新闻场景**：
    *   分镜方式：`ASR`
    *   识别选项：仅 `ASR`（新闻音频清晰，VL 成本高且收益低）
    *   Prompt 模板：建议使用 `videoDetectShotNewsPrompt`。

3.  **其他场景**：
    *   若音频信息丰富，优先尝试 `ASR` 分镜 + `ASR` 识别。
    *   若视频信息量少，建议不使用前置简化 Prompt (`intelliSimpPrompt`)。

## 限制与注意事项

*   **服务开通**：使用前需在百炼控制台免费开通“影视传媒视频理解”服务。
*   **并发控制**：异步任务的并发数可通过 `UpdateVideoDetectShotConfig` 接口调整，取值范围为 `[2, 10]`。详见 [UpdateVideoDetectShotConfig - 智能拆条-更新配置](../../raw/_short/api-quanmiaolightapp-2024-08-01-updatevideodetec-4e8f4cc6d43a8ca0.md)。
*   **历史任务复用**：支持通过 `originalSessionId` 和 `taskId` 基于历史任务重跑子步骤，但后台数据保留期通常为 7 天，超时则自动重跑前置依赖。
*   **错误处理**：常见错误码 `403 NoPermission` 通常由 `workspaceId` 配置错误或 RAM 权限不足导致，请检查授权策略。

## 来源文档

- [影视传媒智能拆条](../../raw/_short/api-quanmiaolightapp-2024-08-01-dir-film-and-tel-ba1dc245c3d4270b.md) · [官网](https://help.aliyun.com/zh/model-studio/api-quanmiaolightapp-2024-08-01-dir-film-and-television-media-intelligent-strip)
- [GetVideoDetectShotTask - 智能拆条-获取异步任务状态和结果](../../raw/_short/api-quanmiaolightapp-2024-08-01-getvideodetectsh-75f397fd4cb3dd7a.md) · [官网](https://help.aliyun.com/zh/model-studio/api-quanmiaolightapp-2024-08-01-getvideodetectshottask)
- [SubmitVideoDetectShotTask - 智能拆条-提交异步任务](../../raw/_short/api-quanmiaolightapp-2024-08-01-submitvideodetec-f3c972892b17d8bd.md) · [官网](https://help.aliyun.com/zh/model-studio/api-quanmiaolightapp-2024-08-01-submitvideodetectshottask)
- [UpdateVideoDetectShotConfig - 智能拆条-更新配置](../../raw/_short/api-quanmiaolightapp-2024-08-01-updatevideodetec-4e8f4cc6d43a8ca0.md) · [官网](https://help.aliyun.com/zh/model-studio/api-quanmiaolightapp-2024-08-01-updatevideodetectshotconfig)
- [UpdateVideoDetectShotTask - 智能拆条-修改异步任务状态](../../raw/_short/api-quanmiaolightapp-2024-08-01-updatevideodetec-b6d36bd79b9b35d6.md) · [官网](https://help.aliyun.com/zh/model-studio/api-quanmiaolightapp-2024-08-01-updatevideodetectshottask)
- [GetVideoDetectShotConfig - 智能拆条-获取配置](../../raw/_short/api-quanmiaolightapp-2024-08-01-getvideodetectsh-9cd22ac53507d103.md) · [官网](https://help.aliyun.com/zh/model-studio/api-quanmiaolightapp-2024-08-01-getvideodetectshotconfig)
- [RunVideoDetectShot - 智能拆条-在线任务](../../raw/_short/api-quanmiaolightapp-2024-08-01-runvideodetectsh-e22229c3cc33bea4.md) · [官网](https://help.aliyun.com/zh/model-studio/api-quanmiaolightapp-2024-08-01-runvideodetectshot)


