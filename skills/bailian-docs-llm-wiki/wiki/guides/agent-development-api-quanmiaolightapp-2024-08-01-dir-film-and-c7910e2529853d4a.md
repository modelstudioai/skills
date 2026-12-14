# agent development api quanmiaolightapp 2024 08 01 dir film and c7910e2529853d4a

影视传媒智能拆条 API 旨在通过大语言模型（LLM）与多模态识别技术，自动将长视频按主题、场景或新闻条目进行结构化分割。该功能支持异步任务提交与在线实时处理两种模式，适用于节目、新闻及其他通用视频场景，能够输出包含时间戳、标题及摘要的结构化数据。开发者需先开通“影视传媒视频理解”服务方可调用相关接口。

## 核心功能与使用方式

智能拆条主要提供两类执行路径：**异步任务**和**在线任务**。

### 1. 异步任务模式
适用于长视频或高并发场景，流程包括提交任务、查询状态/结果、以及可选的任务取消。

*   **提交任务**：调用 `SubmitVideoDetectShotTask` 接口，传入视频 URL 及配置参数，系统返回 `taskId`。详见 [SubmitVideoDetectShotTask - 智能拆条-提交异步任务](../../raw/_short/api-quanmiaolightapp-2024-08-01-submitvideodetec-f3c972892b17d8bd.md)。
*   **获取结果**：轮询调用 `GetVideoDetectShotTask` 接口，根据 `taskId` 获取任务状态及最终拆条结果。详见 [GetVideoDetectShotTask - 智能拆条-获取异步任务状态和结果](../../raw/_short/api-quanmiaolightapp-2024-08-01-getvideodetectsh-75f397fd4cb3dd7a.md)。
*   **取消任务**：若需中断正在运行的异步任务，可调用 `UpdateVideoDetectShotTask` 并将状态设为 `CANCELED`。目前仅支持取消操作。详见 [UpdateVideoDetectShotTask - 智能拆条-修改异步任务状态](../../raw/_short/api-quanmiaolightapp-2024-08-01-updatevideodetec-b6d36bd79b9b35d6.md)。

### 2. 在线任务模式
适用于对实时性要求较高或视频较短的场景，直接同步返回结果。

*   **执行拆条**：调用 `RunVideoDetectShot` 接口，请求参数与异步提交类似，但响应中直接包含 `videoSplitResult` 等完整结果数据。详见 [RunVideoDetectShot - 智能拆条-在线任务](../../raw/_short/api-quanmiaolightapp-2024-08-01-runvideodetectsh-e22229c3cc33bea4.md)。

## 关键参数说明

在调用上述接口时，以下参数对拆条效果有显著影响：

| 参数名 | 类型 | 必填 | 描述与建议 |
| :--- | :--- | :--- | :--- |
| `workspaceId` | string | 是 | 百炼业务空间唯一标识。 |
| `videoUrl` | string | 是 | 待处理视频的公网访问地址。 |
| `modelId` | string | 否 | LLM 模型选择。可选：`quanmiao-llm-max`, `quanmiao-llm-max-thinking`, `quanmiao-llm-plus`, `quanmiao-llm-turbo`。推荐复杂场景使用 `max` 系列。 |
| `options` | array | 否/是* | 分镜方式。目前主要支持 `ASR`（基于语音识别的分镜）。<br>*注：在线任务中通常为必填，异步任务中视具体版本而定，建议显式指定。 |
| `recognitionOptions` | array | 否/是* | 内容识别方式。可选：`ASR`, `OCR`, `VL`。可多选。<br>*注：在线任务中通常为必填。 |
| `prompt` / `modelCustomPromptTemplateId` | string | 否 | 自定义 LLM 提示词或模板 ID。用于控制拆条逻辑（如合并规则、标题生成风格）。 |
| `language` | string | 否 | 语音识别语言。默认 `chinese`，支持英语、日语、法语等多语种。 |
| `deduplicationId` | string | 否 | 排重字段。若重复提交相同 ID 的任务，系统在 72 小时内会拒绝新请求以防止资源浪费。 |

> **注意**：关于 `options` 和 `recognitionOptions` 的必填属性，[SubmitVideoDetectShotTask](../../raw/_short/api-quanmiaolightapp-2024-08-01-submitvideodetec-f3c972892b17d8bd.md) 文档中标记为非必填，而 [RunVideoDetectShot](../../raw/_short/api-quanmiaolightapp-2024-08-01-runvideodetectsh-e22229c3cc33bea4.md) 文档中标记为必填。建议在开发时统一显式传递这两个参数以确保行为一致。

## 场景化配置建议

根据视频类型不同，官方提供了不同的最佳实践配置：

1.  **节目场景**：
    *   分镜方式：推荐 `ASR`。
    *   识别方式：推荐 `ASR` + `VL`（视觉语言模型）。
    *   Prompt 模板：建议使用 `videoDetectShotShowPrompt` 或自定义。
    *   优化：开启 `intelliSimpPromptTemplateId` 以简化输入给 LLM 的数据量，提升效率。

2.  **新闻场景**：
    *   分镜方式：推荐 `ASR`。
    *   识别方式：通常仅需 `ASR`，因为新闻音频清晰且信息密度高。不推荐启用 VL。
    *   Prompt 模板：建议使用 `videoDetectShotNewsPrompt`。

3.  **其他场景**：
    *   若音频清晰，优先尝试 `ASR` 分镜 + `ASR` 识别。
    *   若视频信息量少，建议不使用前置简化 Prompt (`intelliSimpPrompt`)，以免丢失细节。

## 限制与注意事项

*   **服务开通**：使用前必须在百炼控制台免费开通“影视传媒视频理解”应用。
*   **并发控制**：可通过 `UpdateVideoDetectShotConfig` 接口调整离线任务的并发数（范围 2-10），详见 [UpdateVideoDetectShotConfig - 智能拆条-更新配置](../../raw/_short/api-quanmiaolightapp-2024-08-01-updatevideodetec-4e8f4cc6d43a8ca0.md)。
*   **历史任务复用**：支持通过 `originalSessionId` 和 `taskId` 基于历史任务重跑子步骤，但若后台数据超过 7 天，可能因过期导致查询失败并触发全量重跑。
*   **错误处理**：常见错误码 `403 NoPermission` 通常由 `workspaceId` 赋值错误或 RAM 权限不足引起。请确保调用的 AK/SK 拥有 `quanmiaolightapp:*` 相关权限。

## 来源文档

- [影视传媒智能拆条](../../raw/_short/api-quanmiaolightapp-2024-08-01-dir-film-and-tel-ba1dc245c3d4270b.md) · [官网](https://help.aliyun.com/zh/model-studio/api-quanmiaolightapp-2024-08-01-dir-film-and-television-media-intelligent-strip)
- [GetVideoDetectShotTask - 智能拆条-获取异步任务状态和结果](../../raw/_short/api-quanmiaolightapp-2024-08-01-getvideodetectsh-75f397fd4cb3dd7a.md) · [官网](https://help.aliyun.com/zh/model-studio/api-quanmiaolightapp-2024-08-01-getvideodetectshottask)
- [SubmitVideoDetectShotTask - 智能拆条-提交异步任务](../../raw/_short/api-quanmiaolightapp-2024-08-01-submitvideodetec-f3c972892b17d8bd.md) · [官网](https://help.aliyun.com/zh/model-studio/api-quanmiaolightapp-2024-08-01-submitvideodetectshottask)
- [UpdateVideoDetectShotTask - 智能拆条-修改异步任务状态](../../raw/_short/api-quanmiaolightapp-2024-08-01-updatevideodetec-b6d36bd79b9b35d6.md) · [官网](https://help.aliyun.com/zh/model-studio/api-quanmiaolightapp-2024-08-01-updatevideodetectshottask)
- [UpdateVideoDetectShotConfig - 智能拆条-更新配置](../../raw/_short/api-quanmiaolightapp-2024-08-01-updatevideodetec-4e8f4cc6d43a8ca0.md) · [官网](https://help.aliyun.com/zh/model-studio/api-quanmiaolightapp-2024-08-01-updatevideodetectshotconfig)
- [GetVideoDetectShotConfig - 智能拆条-获取配置](../../raw/_short/api-quanmiaolightapp-2024-08-01-getvideodetectsh-9cd22ac53507d103.md) · [官网](https://help.aliyun.com/zh/model-studio/api-quanmiaolightapp-2024-08-01-getvideodetectshotconfig)
- [RunVideoDetectShot - 智能拆条-在线任务](../../raw/_short/api-quanmiaolightapp-2024-08-01-runvideodetectsh-e22229c3cc33bea4.md) · [官网](https://help.aliyun.com/zh/model-studio/api-quanmiaolightapp-2024-08-01-runvideodetectshot)


