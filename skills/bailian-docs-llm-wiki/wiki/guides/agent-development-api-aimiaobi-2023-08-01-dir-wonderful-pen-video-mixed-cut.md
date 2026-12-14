# agent development api aimiaobi 2023 08 01 dir wonderful pen video mixed cut

妙笔视频混剪 API 提供了一套完整的异步工作流，支持从素材上传、智能时间线生成、人工编辑到最终视频合成的全流程自动化处理。该模块允许开发者通过 Prompt 控制口播内容生成逻辑，并集成高光识别、角色人脸匹配及自定义音频/贴纸等高级剪辑能力。所有接口均基于百炼工作空间（WorkspaceId）进行隔离管理，需配合 RAM 权限策略使用。

## 核心功能与 API 列表

视频混剪功能由以下 7 个核心 API 组成，覆盖了任务生命周期的各个阶段：

| API 名称 | 功能描述 | 关键操作类型 |
| :--- | :--- | :--- |
| **AsyncUploadVideo** | 上传剪辑素材并进行视频理解分析 | Create |
| **GetClipsBuildInResource** | 获取内置的音色和背景音资源列表 | Read |
| **AsyncCreateClipsTimeLine** | 根据 Prompt 自动生成智能剪辑时间线 | Create |
| **AsyncEditTimeline** | 手动编辑或调整已生成的剪辑时间线 | Update |
| **AsyncCreateClipsTask** | 提交最终的视频合成渲染任务 | Create |
| **GetAutoClipsTaskInfo** | 查询特定任务的执行状态及详细结果 | Get |
| **ListAutoClipsTask** | 列出历史混剪任务列表 | List |

> **注意**：`AsyncUploadVideo` 仅对视频地址进行理解和解析，**不会转存文件**。请确保传入的 `VideoUrl` 在整个任务执行期间保持公网可访问且有效。详见 [AsyncUploadVideo](../../raw/_short/api-aimiaobi-2023-08-01-asyncuploadvideo-9f3f37ee9ab819ca.md)。

## 关键参数说明

### 1. 通用必填参数
*   **WorkspaceId**: 百炼业务空间 ID，格式如 `llm-xxxx`。所有接口均需此参数以区分租户数据。
*   **TaskId**: 任务唯一标识符，用于串联上传、生成时间线和最终渲染的各个步骤。

### 2. 智能时间线生成 (AsyncCreateClipsTimeLine)
该接口是自动化的核心，支持通过自然语言指令控制剪辑逻辑：
*   **ProcessPrompt**: 定义口播内容的主题、时长及结构要求。例如：“开头描述乌镇水乡，中间体现手工艺，最后号召旅游”。
*   **TimelineScene**: 场景模式选择。
    *   `null` / `0`: 通用口播模式。
    *   `1`: 高光模式（适用于音乐演出等场景）。
*   **HighLightConfig**: 当启用高光模式时，可配置：
    *   `HtPrompt`: 指定高光提取的视觉/情感标准。
    *   `HtHighQualityLabel` / `HtLowQualityLabel`: 定义高质量和低质量片段的标签数组。
    *   `HtMinTimeLength` / `HtMaxTimeLength`: 片段时长限制。

### 3. 视频合成渲染 (AsyncCreateClipsTask)
在时间线确认无误后，调用此接口生成最终视频，支持丰富的后期效果参数：
*   **VoiceStyle**: 预置口播音色（如“温柔女声”、“新闻男声”等），也可通过 `CustomVoiceStyle` 指定 CosyVoice 音色。
*   **ColorWords**: 花字特效数组，包含内容、出现时间 (`TimelineIn/Out`)、坐标 (`X/Y`) 及样式代码 (`EffectColorStyle`)。
*   **Stickers**: 动态贴纸数组，支持 GIF 格式，可设置位置、大小及帧数 (`DyncFrames`)。
*   **Audio Control**: 可通过 `CloseVoice`, `CloseMusic`, `CloseSubtitle` 布尔值独立关闭对应轨道，或通过 `VoiceVolume`/`MusicVolume` (0-10) 调节音量。

### 4. 任务状态查询 (GetAutoClipsTaskInfo)
返回数据结构中包含了完整的剪辑上下文，便于前端展示或二次开发：
*   **Status**: 整数枚举值。
    *   `0`: 待执行
    *   `1`: 执行中
    *   `2`: 执行成功
    *   `3`: 暂停
    *   `4`: 执行失败-可重试
    *   `5`: 执行失败-不可重试
    *   `6`: 任务取消
*   **OutputVideoUrl**: 成片下载地址（仅在 Status=2 时有效）。
*   **AnalysisResults**: 若请求时设置 `ShowAnalysisResults=true`，将返回详细的镜头级视频理解信息（起止时间、分析内容）。

## 使用流程示例

典型的视频混剪工作流如下：

1.  **上传素材**：调用 [AsyncUploadVideo](../../raw/_short/api-aimiaobi-2023-08-01-asyncuploadvideo-9f3f37ee9ab819ca.md)，传入 `SourceVideos` 数组，获取 `TaskId` 和 `VideoId`。
2.  **生成时间线**：调用 `AsyncCreateClipsTimeLine`，传入上一步的 `TaskId` 和 `ProcessPrompt`。系统将根据 Prompt 自动匹配素材片段并生成口播文案。
3.  **查询与编辑**：
    *   轮询 `GetAutoClipsTaskInfo` 直到时间线生成完成。
    *   如需微调，调用 `AsyncEditTimeline` 修改 `Timelines` 中的 `Clips` 结构（如调整 `InEx`/`OutEx` 毫秒级时间点或替换 `ContentInner` 文案）。
4.  **渲染输出**：调用 `AsyncCreateClipsTask`，传入最终的 `TaskId` 及所需的音效、花字、贴纸配置。
5.  **获取结果**：再次轮询 `GetAutoClipsTaskInfo`，当 `Status` 为 `2` 时，读取 `OutputVideoUrl`。

## 限制与注意事项

*   **废弃字段**：在 `AsyncEditTimeline` 和 `GetAutoClipsTaskInfo` 中，`In` 和 `Out` 字段（单位为秒）已被标记为**废弃**，请务必使用 `InEx` 和 `OutEx`（单位为毫秒）进行精确的时间点控制。
*   **分页参数**：`ListAutoClipsTask` 接口中，`Skip`, `MaxResults`, `NextToken` 均为废弃参数，请使用 `Current` (页码) 和 `Size` (每页条数) 进行分页查询。
*   **权限错误**：若遇到 `403 NoPermission` 错误，通常是因为 `WorkspaceId` 填写错误或当前 RAM 用户未授予对应的 `aimiaobi:*` Action 权限。请参考各 API 文档中的授权信息表配置 RAM 策略。
*   **资源依赖**：使用 `GetClipsBuildInResource` 获取内置音色/背景音时，建议缓存结果以减少网络开销。详见 [GetClipsBuildInResource](../../raw/_short/api-aimiaobi-2023-08-01-getclipsbuildinresource-d1ab0d82b9ba11de.md)。

## 来源文档

- [妙笔-视频混剪](../../raw/_short/api-aimiaobi-2023-08-01-dir-wonderful-pen-video--6db0e24732c77c0f.md) · [官网](https://help.aliyun.com/zh/model-studio/api-aimiaobi-2023-08-01-dir-wonderful-pen-video-mixed-cut)
- [AsyncCreateClipsTimeLine](../../raw/_short/api-aimiaobi-2023-08-01-asynccreateclipstimeline-2a7e2aa5dfe9623f.md) · [官网](https://help.aliyun.com/zh/model-studio/api-aimiaobi-2023-08-01-asynccreateclipstimeline)
- [GetClipsBuildInResource](../../raw/_short/api-aimiaobi-2023-08-01-getclipsbuildinresource-d1ab0d82b9ba11de.md) · [官网](https://help.aliyun.com/zh/model-studio/api-aimiaobi-2023-08-01-getclipsbuildinresource)
- [AsyncEditTimeline - 编辑剪辑口播时间线](../../raw/_short/api-aimiaobi-2023-08-01-asyncedittimeline-420f22884628bd96.md) · [官网](https://help.aliyun.com/zh/model-studio/api-aimiaobi-2023-08-01-asyncedittimeline)
- [AsyncUploadVideo](../../raw/_short/api-aimiaobi-2023-08-01-asyncuploadvideo-9f3f37ee9ab819ca.md) · [官网](https://help.aliyun.com/zh/model-studio/api-aimiaobi-2023-08-01-asyncuploadvideo)
- [GetAutoClipsTaskInfo](../../raw/_short/api-aimiaobi-2023-08-01-getautoclipstaskinfo-a6fc5ba7dfd32888.md) · [官网](https://help.aliyun.com/zh/model-studio/api-aimiaobi-2023-08-01-getautoclipstaskinfo)
- [AsyncCreateClipsTask](../../raw/_short/api-aimiaobi-2023-08-01-asynccreateclipstask-f0727c5910f93f6f.md) · [官网](https://help.aliyun.com/zh/model-studio/api-aimiaobi-2023-08-01-asynccreateclipstask)
- [ListAutoClipsTask](../../raw/_short/api-aimiaobi-2023-08-01-listautoclipstask-3fc611032bbe6624.md) · [官网](https://help.aliyun.com/zh/model-studio/api-aimiaobi-2023-08-01-listautoclipstask)


