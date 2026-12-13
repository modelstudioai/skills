# agent development api aimiaobi 2023 08 01 dir wonderful pen video mixed cut

妙笔「视频混剪」是 AiMiaoBi 2023-08-01 版本下的一组智能混剪 OpenAPI，覆盖素材上传与视频理解、口播时间线生成与编辑、成片合成、任务状态查询等完整链路。所有接口均为异步任务模型：提交后返回 `TaskId`，再通过查询接口轮询任务状态与产物（成片地址、视频云 timeline 等）。接口清单见目录页 [妙笔-视频混剪](../../raw/_short/api-aimiaobi-2023-08-01-dir-wonderful-pen-video--6db0e24732c77c0f.md)。

## 接口清单与能力

| 接口 | 用途 | RAM Action（访问级别） |
| --- | --- | --- |
| `AsyncUploadVideo` | 上传剪辑素材、视频理解/分镜、参考视频与人脸识别 | `aimiaobi:AsyncUploadVideo`（create） |
| `AsyncCreateClipsTimeLine` | 生成智能剪辑 timeline（通用口播 / 高光） | `aimiaobi:AsyncCreateClipsTimeLine`（create） |
| `AsyncEditTimeline` | 编辑剪辑口播时间线（增删改片段） | `aimiaobi:AsyncEditTimeline`（update） |
| `AsyncCreateClipsTask` | 基于 timeline 合成成片（音色、音乐、字幕、花字、贴纸、片头片尾） | `aimiaobi:AsyncCreateClipsTask`（create） |
| `GetAutoClipsTaskInfo` | 查询单个任务状态、timeline、成片与理解结果 | `aimiaobi:GetAutoClipsTaskInfo`（get） |
| `ListAutoClipsTask` | 分页列出混剪任务 | 文档未透出授权信息 |
| `GetClipsBuildInResource` | 获取内置资源（音色、背景音） | 文档未透出授权信息 |

> **注意**：`GetClipsBuildInResource` 与 `ListAutoClipsTask` 的文档标注「当前 API 暂无授权信息透出」，但其余接口均要求 `aimiaobi:*` 权限点且资源类型为「全部资源」。做 RAM 最小权限策略时，建议按接口名补齐 Action，并以实际调用返回的 403 `NoPermission` 为准。

## 典型调用流程

1. **上传素材**：`AsyncUploadVideo` 传入 `SourceVideos`（`VideoName` + `VideoUrl`），返回 `TaskId` 与每个素材的 `VideoId`。
2. **生成时间线**：用同一 `TaskId` 调 `AsyncCreateClipsTimeLine`，通过 `ProcessPrompt` 描述口播需求，或用 `TimelineScene=1` 走高光模式。
3. **（可选）人工/程序调整**：`AsyncEditTimeline` 提交修改后的 `Timelines`。
4. **合成成片**：`AsyncCreateClipsTask` 设置音色、音量、分辨率、字幕、花字、贴纸等。
5. **轮询结果**：`GetAutoClipsTaskInfo` 读取 `Status`、`OutputVideoUrl`、`MediaCloudTimeline`；批量场景用 `ListAutoClipsTask`。

## 关键参数

### 素材上传（AsyncUploadVideo）

详见 [AsyncUploadVideo](../../raw/_short/api-aimiaobi-2023-08-01-asyncuploadvideo-9f3f37ee9ab819ca.md)。

- `SourceVideos[]`：必填 `VideoName`、`VideoUrl`；可选 `VideoExtraInfo`（素材补充描述）、`AnlysisPrompt`（视频理解 prompt，注意原文拼写为 `Anlysis`）。
- `ReferenceVideo`：参考视频，用于风格模仿。
- `SplitInterval`：镜头理解时间间隔，默认 1。
- `AdaptiveThreshold`：分镜阈值，越小越敏感，默认 3.0。
- `VideoRoles[]`：`RoleName` / `RoleInfo` / `RoleUrls[]`（`RoleFileName`、`RoleFileUrl`）；配合 `FaceIdentitySimilarityMinScore`（如 0.7）、`VideoShotFaceIdentityCount`（单镜头参与匹配的抽帧数）。
- `RemoveSubtitle`：去除素材原字幕；`TaskName` / `TaskType` 用于后续列表筛选。

### 时间线生成（AsyncCreateClipsTimeLine）

详见 [AsyncCreateClipsTimeLine](../../raw/_short/api-aimiaobi-2023-08-01-asynccreateclipstimeline-2a7e2aa5dfe9623f.md)。

- 必填：`TaskId`、`WorkspaceId`。
- 口播控制：`ProcessPrompt`（生成要求，如时长、结构）、`CustomContent`（直接指定口播文案）、`AdditionalContent`（素材附加信息）、`NoRefVideo`、`RecommendAudio`。
- 场景：`TimelineScene` = `null`/`0` 通用口播，`1` 高光。
- 高光配置 `HighLightConfig`：`HtPrompt`、`HtHighQualityLabel[]`（优选标签）、`HtLowQualityLabel[]`（排除标签，如「画面昏暗」）、`HtMinTimeLength` / `HtMaxTimeLength`、`HtSingleShotLen`、`HtAnalyzeRhythm`。

> **注意**：`NoRefVideo` 字面为「不使用参考视频」，但文档描述为「是否开启模仿能力，默认开启」，语义与命名相反；`HtSingleShotLen` 声明为 integer 而示例值为 `1.5`。这两处建议以 OpenAPI Explorer 的实际元数据/联调结果为准，不要按字面推断。

### 时间线编辑（AsyncEditTimeline）

结构为 `Timelines[] → Clips[]`，详见 [AsyncEditTimeline - 编辑剪辑口播时间线](../../raw/_short/api-aimiaobi-2023-08-01-asyncedittimeline-420f22884628bd96.md)。

- 片段字段：`VideoId`、`VideoName`、`ContentInner`（口播分段文案）不可为空；`ClipId`、`TimelineId` 新增时可为空。
- 时间字段使用 `InEx` / `OutEx`；`In` / `Out` 已废弃。
- `AutoClips`：是否开启自动调整能力。
- 返回 `Data.Message` 可能携带调整建议信息，与外层 `Message`（错误说明）不同。

### 成片合成（AsyncCreateClipsTask）

详见 [AsyncCreateClipsTask](../../raw/_short/api-aimiaobi-2023-08-01-asynccreateclipstask-f0727c5910f93f6f.md)。

- 音频：`VoiceStyle`（如温柔女声、新闻男声、磁性男声等）、`VoiceVolume` / `MusicVolume`（0–10，默认 5）、`MusicUrl` 或 `MusicStyle`（浪漫/美食/国风/轻快/动感/舒缓/搞怪/时尚）、`CustomVoiceUrl` + `CustomVoiceVolume`；CosyVoice 音色用 `CustomVoiceStyle`（如 `longxian_normal`）配合 `CosyVoiceAppKey`、`CosyVoiceToken`。
- 画面：`Width` / `Height`（示例 1080×1920）、`OpeningCreditsUrl` / `ClosingCreditsUrl`、`HighDefSourceVideos[]`（高清源替换）。
- 文字：`SubtitleFontSize`（默认 120）、`Alignment`（TopLeft…BottomRight，字幕定位可用 Left/Center/Right）、`AdaptMode`（`AutoWrap` / `AutoScale` / `AutoWrapAtSpaces`）、`TextWidth`（≤1 为相对宽度，>1 为绝对像素）。
- 装饰：`ColorWords[]`（`Content`、`TimelineIn/Out`、`X/Y`、`FontSize` 默认 120、`EffectColorStyle` 如 `CS0002-000007`）、`Stickers[]`（gif `Url`、`TimelineIn`、`Duration`、`X/Y`、`Width/Height`、`DyncFrames`）。
- 开关：`CloseVoice`、`CloseMusic`、`CloseSubtitle`。

### 任务查询

`GetAutoClipsTaskInfo` 必填 `TaskId` + `WorkspaceId`，可选 `ShowResourceInfo`、`ShowAnalysisResults` 以返回素材列表与逐镜头理解结果（`LensInfos` 含 `StartTime`/`EndTime` 的时/分/秒/毫秒与 `AnalysisContent`）。返回还包含 `Step`、`Status`、`Content`、`Timelines`、`OutputVideoUrl`、`OutputVideoFileKey`（`oss://...`）、`MediaCloudTimeline`、`ErrorMessage`。

`Status` 取值：`0` 待执行、`1` 执行中、`2` 成功、`3` 暂停、`4` 失败可重试、`5` 失败不可重试、`6` 已取消。

`ListAutoClipsTask` 支持 `TaskName`、`TaskType`、`TaskStatus`、`CreateTimeStart` / `CreateTimeEnd`（`yyyy-MM-dd HH:mm:ss`）过滤，分页用 `Current` + `Size`（默认 10），返回 `Total` 与 `Data[]`（含 `TaskStep`：upload / clips / generate）。`Skip`、`MaxResults`、`NextToken`、`TotalCount` 均已废弃。

### 内置资源

`GetClipsBuildInResource` 通过 `ResourceType` 区分：`0` 音色、`1` 背景音，返回 `Data.ResourceList`（字符串数组，如「轻快」）。可用于填充 `VoiceStyle` / `MusicStyle` 的候选值。

## 使用方式

- 协议：全部为 `POST`，属于阿里云 OpenAPI（产品 `AiMiaoBi`，版本 `2023-08-01`），可在 OpenAPI Explorer 中直接调试并自动生成 SDK 示例，免去手工签名。
- 身份与空间：除 `GetClipsBuildInResource`、`ListAutoClipsTask` 中 `WorkspaceId` 标为非必填外，其余接口 `WorkspaceId` 均为必填（形如 `llm-xxxxxxxx`）。建议所有调用统一显式传入。
- 异步模式：`Async*` 接口只返回 `TaskId`，不返回最终产物；必须轮询 `GetAutoClipsTaskInfo` 直到 `Status=2`（或 4/5/6 终止），再取 `OutputVideoUrl`。
- 错误处理：所有接口统一返回 `RequestId`、`Code`、`HttpStatusCode`、`Message`、`Success`；常见错误为 HTTP 403 `NoPermission`（提示检查 `workspaceId`）。更多错误码见错误中心 `AiMiaoBi/2023-08-01/errorCode`。

## 限制与注意事项

- **素材地址不做转存**：`AsyncUploadVideo` 只做视频理解与分析，不转存文件，`VideoUrl` 必须在整个任务执行期间保持公网可访问（含参考视频、角色人脸图、音乐、贴纸、片头片尾）。
- **时间字段单位不一致**：`InEx` / `OutEx` 文档标注为「毫秒」，但示例值为 `0.33` / `3.45` / `0.45`，量级更像秒。

> **注意**：`In` / `Out`（秒）在 `AsyncEditTimeline` 与 `GetAutoClipsTaskInfo` 中均标注「已经废弃」，应改用 `InEx` / `OutEx`；但两者单位在文档中写作毫秒而示例为小数秒，存在自相矛盾。集成前务必用一条真实任务校验单位，避免片段裁剪错位。花字与贴纸的 `TimelineIn` / `TimelineOut` / `Duration` 则明确为秒。

> **注意**：返回码字面量在各文档间不统一——多数接口 `Code` 示例为 `successful`、`Message` 为 `success`，而 `ListAutoClipsTask` 为 `Code: success`、`Message: successful`。判断成功请以 `Success`（boolean）与 `HttpStatusCode` 为准，不要硬编码 `Code == "successful"`。

- **文档笔误**：`AdaptiveThreshold` 取值范围写作「1·10」（应为 1~10）；`In`/`Out` 描述中的「妙」应为「秒」；`Stickers.DyncFrames` 在查询接口中被描述为「贴纸高度」，实际含义是 gif 动态帧数。
- **废弃参数**：`ListAutoClipsTask` 的 `Skip`、`MaxResults`、`NextToken` 及返回中的 `MaxResults`、`NextToken`、`TotalCount` 不要使用，分页统一走 `Current` / `Size` / `Total`。
- **权限粒度**：已透出的 Action 资源类型均为「全部资源」，不支持资源级授权，无条件关键字与关联操作。
- **变更追踪**：各接口文档均提供「变更历史」链接（`api.aliyun.com/document/AiMiaoBi/2023-08-01/<Action>#workbench-doc-change-demo`），字段口径以线上最新元数据为准。

## 来源文档

- [妙笔-视频混剪](../../raw/_short/api-aimiaobi-2023-08-01-dir-wonderful-pen-video--6db0e24732c77c0f.md) · [官网](https://help.aliyun.com/zh/model-studio/api-aimiaobi-2023-08-01-dir-wonderful-pen-video-mixed-cut)
- [GetClipsBuildInResource](../../raw/_short/api-aimiaobi-2023-08-01-getclipsbuildinresource-d1ab0d82b9ba11de.md) · [官网](https://help.aliyun.com/zh/model-studio/api-aimiaobi-2023-08-01-getclipsbuildinresource)
- [AsyncCreateClipsTimeLine](../../raw/_short/api-aimiaobi-2023-08-01-asynccreateclipstimeline-2a7e2aa5dfe9623f.md) · [官网](https://help.aliyun.com/zh/model-studio/api-aimiaobi-2023-08-01-asynccreateclipstimeline)
- [AsyncEditTimeline - 编辑剪辑口播时间线](../../raw/_short/api-aimiaobi-2023-08-01-asyncedittimeline-420f22884628bd96.md) · [官网](https://help.aliyun.com/zh/model-studio/api-aimiaobi-2023-08-01-asyncedittimeline)
- [AsyncUploadVideo](../../raw/_short/api-aimiaobi-2023-08-01-asyncuploadvideo-9f3f37ee9ab819ca.md) · [官网](https://help.aliyun.com/zh/model-studio/api-aimiaobi-2023-08-01-asyncuploadvideo)
- [GetAutoClipsTaskInfo](../../raw/_short/api-aimiaobi-2023-08-01-getautoclipstaskinfo-a6fc5ba7dfd32888.md) · [官网](https://help.aliyun.com/zh/model-studio/api-aimiaobi-2023-08-01-getautoclipstaskinfo)
- [AsyncCreateClipsTask](../../raw/_short/api-aimiaobi-2023-08-01-asynccreateclipstask-f0727c5910f93f6f.md) · [官网](https://help.aliyun.com/zh/model-studio/api-aimiaobi-2023-08-01-asynccreateclipstask)
- [ListAutoClipsTask](../../raw/_short/api-aimiaobi-2023-08-01-listautoclipstask-3fc611032bbe6624.md) · [官网](https://help.aliyun.com/zh/model-studio/api-aimiaobi-2023-08-01-listautoclipstask)


