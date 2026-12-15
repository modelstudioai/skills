# agent development api aimiaobi 2023 08 01 dir wonderful pen video mixed cut

妙笔视频混剪 API 提供了一套完整的异步工作流，用于自动化生成短视频内容。该功能涵盖从素材上传、智能时间线构建、人工/自动编辑到最终视频合成的全流程，支持口播文案生成、高光片段提取及多种视觉特效配置。开发者需通过百炼业务空间（WorkspaceId）进行资源隔离与权限管理。

## 核心工作流与接口概览

视频混剪任务通常遵循“上传素材 -> 创建时间线 -> (可选)编辑时间线 -> 生成视频 -> 查询状态”的逻辑链路。所有主要操作均为异步接口，调用后返回 `TaskId`，需通过轮询或回调获取最终结果。

根据 [妙笔-视频混剪](../../raw/_short/api-aimiaobi-2023-08-01-dir-wonderful-pen-video--6db0e24732c77c0f.md)，主要包含以下关键接口：
*   **AsyncUploadVideo**: 上传并分析视频素材。
*   **AsyncCreateClipsTimeLine**: 基于 AI 理解自动生成剪辑时间线。
*   **AsyncEditTimeline**: 对生成的时间线进行精细化调整。
*   **AsyncCreateClipsTask**: 提交最终渲染任务，合成视频。
*   **GetAutoClipsTaskInfo** / **ListAutoClipsTask**: 查询任务进度与列表。
*   **GetClipsBuildInResource**: 获取内置音色和背景音资源。

## 关键参数说明

### 1. 素材上传与分析 (AsyncUploadVideo)
在调用此接口时，必须提供 `SourceVideos` 数组，其中每个对象需包含 `VideoName` 和 `VideoUrl`。
*   **注意**：目前该接口仅进行视频理解和分析，**不对文件进行转存**。请确保提供的 `VideoUrl` 在整个任务执行期间保持有效且可访问 [AsyncUploadVideo](../../raw/_short/api-aimiaobi-2023-08-01-asyncuploadvideo-9f3f37ee9ab819ca.md)。
*   **高级配置**：支持传入 `ReferenceVideo` 以启用模仿能力，或通过 `VideoRoles` 定义角色人脸信息以提升人物识别准确率。`AdaptiveThreshold` 参数控制分镜敏感度，默认值为 3.0。

### 2. 时间线生成 (AsyncCreateClipsTimeLine)
此接口利用 AI 根据口播内容自动匹配视频片段。
*   **必填项**：`TaskId`（来自上传步骤）、`WorkspaceId`。
*   **Prompt 工程**：`ProcessPrompt` 用于指导 AI 如何组织口播逻辑（如开头、中间、结尾的结构要求）。
*   **场景模式**：通过 `TimelineScene` 区分通用口播（0/null）和高光集锦（1）。若选择高光模式，可通过 `HighLightConfig` 设置高优标签（如“高清演员近景特写”）和低质过滤标签（如“画面昏暗”），以及最小/最大时长限制。

### 3. 时间线编辑 (AsyncEditTimeline)
允许开发者手动修正 AI 生成的时间线。
*   **数据结构**：`Timelines` 数组包含多个时间线，每个时间线下有 `Clips` 数组。
*   **废弃字段警告**：`In` 和 `Out` 字段（单位为秒）已标记为**废弃**，请使用 `InEx` 和 `OutEx`（单位为毫秒）来精确控制片段的起止时间 [AsyncEditTimeline - 编辑剪辑口播时间线](../../raw/_short/api-aimiaobi-2023-08-01-asyncedittimeline-420f22884628bd96.md)。
*   **自动调整**：设置 `AutoClips=true` 可开启自动对齐能力，减少手动微调工作量。

### 4. 视频合成 (AsyncCreateClipsTask)
最终渲染阶段，配置音频、字幕及视觉效果。
*   **音频控制**：支持 `VoiceStyle`（如“温柔女声”、“新闻男声”等预设音色）或 `CustomVoiceUrl`（自定义配音）。可通过 `CloseVoice`、`CloseMusic`、`CloseSubtitle` 分别关闭对应轨道。
*   **CosyVoice 集成**：若使用 CosyVoice 模型，需额外提供 `CosyVoiceAppKey` 和 `CosyVoiceToken`。
*   **视觉元素**：
    *   **花字 (ColorWords)**：支持设置位置 (X, Y)、大小、样式代码 (`EffectColorStyle`) 及出现时间段。
    *   **贴纸 (Stickers)**：支持 GIF 动图，需指定 URL、持续时间、位置及动态帧数。
    *   **分辨率**：通过 `Width` 和 `Height` 指定输出视频尺寸（如 1920x1080）。

## 任务状态查询

使用 `GetAutoClipsTaskInfo` 获取单个任务的详细状态。
*   **Status 枚举值**：
    *   0: 待执行
    *   1: 执行中
    *   2: 执行成功
    *   3: 暂停
    *   4: 执行失败-可重试
    *   5: 执行失败-不可重试
    *   6: 任务取消
*   **返回数据**：成功后，`Data.OutputVideoUrl` 将包含成片下载地址。同时返回详细的 `AnalysisResults`（视频理解镜头信息）和最终的 `Timelines` 结构，便于前端展示或二次编辑。

> **注意**：部分文档中提到 `Skip`, `MaxResults`, `NextToken` 等分页参数在 `ListAutoClipsTask` 中标记为“废弃”，建议使用 `Current` 和 `Size` 进行标准分页查询 [ListAutoClipsTask](../../raw/_short/api-aimiaobi-2023-08-01-listautoclipstask-3fc611032bbe6624.md)。

## 限制与注意事项

1.  **权限校验**：所有接口均依赖有效的 `WorkspaceId`。若返回 403 `NoPermission`，请首先检查 Workspace ID 是否正确以及 RAM 用户是否拥有对应的 `aimiaobi:*` 权限。
2.  **URL 有效性**：由于不转存素材，输入的视频 URL 必须是公网可访问的直链，且在任务处理期间不能失效。
3.  **单位一致性**：在时间线编辑中，务必区分秒（旧字段，已废弃）和毫秒（新字段 `InEx`/`OutEx`），混用会导致剪辑点错误。
4.  **资源类型**：调用 `GetClipsBuildInResource` 时，`ResourceType` 参数决定返回的是音色列表（0）还是背景音列表（1）。

## 来源文档

- [妙笔-视频混剪](../../raw/_short/api-aimiaobi-2023-08-01-dir-wonderful-pen-video--6db0e24732c77c0f.md) · [官网](https://help.aliyun.com/zh/model-studio/api-aimiaobi-2023-08-01-dir-wonderful-pen-video-mixed-cut)
- [GetClipsBuildInResource](../../raw/_short/api-aimiaobi-2023-08-01-getclipsbuildinresource-d1ab0d82b9ba11de.md) · [官网](https://help.aliyun.com/zh/model-studio/api-aimiaobi-2023-08-01-getclipsbuildinresource)
- [AsyncCreateClipsTimeLine](../../raw/_short/api-aimiaobi-2023-08-01-asynccreateclipstimeline-2a7e2aa5dfe9623f.md) · [官网](https://help.aliyun.com/zh/model-studio/api-aimiaobi-2023-08-01-asynccreateclipstimeline)
- [AsyncEditTimeline - 编辑剪辑口播时间线](../../raw/_short/api-aimiaobi-2023-08-01-asyncedittimeline-420f22884628bd96.md) · [官网](https://help.aliyun.com/zh/model-studio/api-aimiaobi-2023-08-01-asyncedittimeline)
- [GetAutoClipsTaskInfo](../../raw/_short/api-aimiaobi-2023-08-01-getautoclipstaskinfo-a6fc5ba7dfd32888.md) · [官网](https://help.aliyun.com/zh/model-studio/api-aimiaobi-2023-08-01-getautoclipstaskinfo)
- [AsyncUploadVideo](../../raw/_short/api-aimiaobi-2023-08-01-asyncuploadvideo-9f3f37ee9ab819ca.md) · [官网](https://help.aliyun.com/zh/model-studio/api-aimiaobi-2023-08-01-asyncuploadvideo)
- [AsyncCreateClipsTask](../../raw/_short/api-aimiaobi-2023-08-01-asynccreateclipstask-f0727c5910f93f6f.md) · [官网](https://help.aliyun.com/zh/model-studio/api-aimiaobi-2023-08-01-asynccreateclipstask)
- [ListAutoClipsTask](../../raw/_short/api-aimiaobi-2023-08-01-listautoclipstask-3fc611032bbe6624.md) · [官网](https://help.aliyun.com/zh/model-studio/api-aimiaobi-2023-08-01-listautoclipstask)


