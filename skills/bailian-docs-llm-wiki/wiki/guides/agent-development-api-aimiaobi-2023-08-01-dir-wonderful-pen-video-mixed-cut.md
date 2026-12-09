# agent development api aimiaobi 2023 08 01 dir wonderful pen video mixed cut

妙笔视频混剪是百炼平台 AiMiaoBi（API 版本 `2023-08-01`）下的一组智能剪辑接口，覆盖素材上传与理解、口播时间线生成、时间线编辑、成片合成以及任务查询的完整链路。所有接口均为异步任务模式：提交后返回 `TaskId`，再通过状态查询接口轮询结果。本页汇总各接口的职责、关键参数与调用顺序，便于开发者快速集成。

## 接口总览

根据 [妙笔-视频混剪](../../raw/_short/api-aimiaobi-2023-08-01-dir-wonderful-pen-video--6db0e24732c77c0f.md) 目录，本模块共包含 7 个接口：

| 接口 | 作用 | RAM Action / 访问级别 |
| --- | --- | --- |
| AsyncUploadVideo | 上传剪辑素材并做视频理解/分镜分析 | `aimiaobi:AsyncUploadVideo` / create |
| AsyncCreateClipsTimeLine | 基于素材智能生成口播剪辑时间线 | `aimiaobi:AsyncCreateClipsTimeLine` / create |
| AsyncEditTimeline | 手动编辑剪辑口播时间线 | `aimiaobi:AsyncEditTimeline` / update |
| AsyncCreateClipsTask | 按时间线合成最终视频（配音、音乐、字幕、花字、贴纸等） | `aimiaobi:AsyncCreateClipsTask` / create |
| GetAutoClipsTaskInfo | 查询单个任务的状态与产出 | `aimiaobi:GetAutoClipsTaskInfo` / get |
| ListAutoClipsTask | 分页列出混剪任务 | 暂无授权信息透出 |
| GetClipsBuildInResource | 获取内置音色 / 背景音资源列表 | 暂无授权信息透出 |

所有接口请求方式均为 `POST`，可在 OpenAPI Explorer 中直接调试并自动生成 SDK 示例代码。

## 典型调用流程

```text
AsyncUploadVideo ──► AsyncCreateClipsTimeLine ──► (可选) AsyncEditTimeline ──► AsyncCreateClipsTask
        │                     │                            │                          │
        └─────────────────────┴──── GetAutoClipsTaskInfo 轮询各阶段状态 ◄───────────────┘
```

1. **上传素材**：调用 [AsyncUploadVideo](../../raw/_short/api-aimiaobi-2023-08-01-asyncuploadvideo-9f3f37ee9ab819ca.md)，传入 `SourceVideos`（`VideoName` + `VideoUrl`），返回 `TaskId` 和每个素材的 `VideoId`。
2. **生成时间线**：用上一步的 `TaskId` 调用 `AsyncCreateClipsTimeLine`，通过 `ProcessPrompt` 描述口播需求（主题、时长、结构）。
3. **编辑时间线（可选）**：用 `AsyncEditTimeline` 调整片段顺序、起止时间和口播分段文案。
4. **合成成片**：调用 `AsyncCreateClipsTask` 配置音色、音乐、字幕、分辨率等，触发渲染。
5. **轮询结果**：全程用 `GetAutoClipsTaskInfo` 查询 `Status`，成功后从 `OutputVideoUrl` / `OutputVideoFileKey` 获取成片。

辅助接口：`GetClipsBuildInResource` 用于在合成前查询可用的内置音色（`ResourceType=0`）和背景音（`ResourceType=1`）；`ListAutoClipsTask` 用于任务管理页的分页检索。

## 关键参数说明

### 素材上传（AsyncUploadVideo）

- `SourceVideos[]`：必填，每项含 `VideoName`、`VideoUrl`；可附 `VideoExtraInfo`（额外描述）和 `AnlysisPrompt`（视频理解提示词，如"重点理解视频中的风景信息"）。
- `ReferenceVideo`：参考视频，配合时间线接口的模仿能力使用。
- `SplitInterval`：镜头理解时间间隔，默认 1。
- `AdaptiveThreshold`：分镜阈值，取值 1~10，默认 3，越小分镜越敏感。
- `VideoRoles[]`：角色人脸信息（`RoleName`、`RoleInfo`、`RoleUrls`），配合 `FaceIdentitySimilarityMinScore`（相似度阈值，如 0.7）和 `VideoShotFaceIdentityCount`（单镜头参与匹配的抽帧数）做人物识别。
- `RemoveSubtitle`：去除素材原有字幕。
- `TaskName` / `TaskType`：自定义任务名与类型，可用于后续 `ListAutoClipsTask` 过滤。

> **注意**：该接口只做视频理解与分析，**不转存文件**。必须保证 `VideoUrl` 在整个任务执行期间公网可访问，否则任务会失败。

### 时间线生成（AsyncCreateClipsTimeLine）

详见 [AsyncCreateClipsTimeLine](../../raw/_short/api-aimiaobi-2023-08-01-asynccreateclipstimeline-2a7e2aa5dfe9623f.md)。核心参数：

- `TaskId`、`WorkspaceId`：必填。
- `ProcessPrompt`：口播生成提示词，建议写明主题、目标时长和内容结构。
- `CustomContent`：直接指定口播文案，跳过自动生成。
- `NoRefVideo`：是否开启模仿能力（默认开启）。
- `TimelineScene`：场景选择，`null`/`0` 为通用口播，`1` 为高光混剪。
- `HighLightConfig`：高光场景专用配置，包括 `HtPrompt`（提取指令）、`HtHighQualityLabel` / `HtLowQualityLabel`（优选/排除镜头标签）、`HtMinTimeLength` / `HtMaxTimeLength`（成片时长范围）、`HtSingleShotLen`（单镜头长度）、`HtAnalyzeRhythm`（节奏分析）。

### 时间线编辑（AsyncEditTimeline）

- `Timelines[].Clips[]`：每个片段需给出 `VideoId`、`VideoName`、`ContentInner`（口播分段文案），新增片段时 `ClipId` / `TimelineId` 可为空。
- 片段起止时间使用 `InEx` / `OutEx`（float）。
- `AutoClips`：是否开启自动调整能力。

> **注意**：旧字段 `In` / `Out`（整型秒）已废弃，请使用 `InEx` / `OutEx`。另外文档将 `InEx` / `OutEx` 单位标注为"毫秒"，但示例值为 `0.45`、`3.66` 等小数值，与毫秒语义不符（疑似实际为秒），集成时建议以真实返回值验证单位后再做换算。

### 成片合成（AsyncCreateClipsTask）

详见 [AsyncCreateClipsTask](../../raw/_short/api-aimiaobi-2023-08-01-asynccreateclipstask-f0727c5910f93f6f.md)。主要能力分组：

- **配音**：`VoiceStyle`（内置音色，如温柔女声、新闻男声、磁性男声等）、`CustomVoiceStyle`（CosyVoice 音色，如 `longxian_normal`，需配套 `CosyVoiceAppKey` / `CosyVoiceToken`）、`CustomVoiceUrl`（自定义声道文件）、`CloseVoice`。
- **音乐**：`MusicUrl` 直接指定，或 `MusicStyle` 按风格推荐（浪漫、美食、国风、轻快、动感、舒缓、搞怪、时尚）；`MusicVolume` / `VoiceVolume` 取值 0~10，默认 5。
- **画面**：`Width` / `Height`（如 1080×1920 竖屏）、`OpeningCreditsUrl` / `ClosingCreditsUrl`（片头/片尾）、`HighDefSourceVideos`（高清源替换）。
- **字幕与花字**：`SubtitleFontSize`（默认 120）、`CloseSubtitle`；`ColorWords[]` 定义花字内容、时间区间、坐标、样式（`EffectColorStyle` 参考 IMS 花字效果示例）；`Alignment` / `AdaptMode` / `TextWidth` 控制字幕对齐与自动换行/缩放。
- **贴纸**：`Stickers[]`，传 gif 公网地址、出现时间、时长、位置尺寸和 `DyncFrames`（动态帧数）。

### 任务查询

[GetAutoClipsTaskInfo](../../raw/_short/api-aimiaobi-2023-08-01-getautoclipstaskinfo-a6fc5ba7dfd32888.md) 返回完整的任务快照：

- `Status`：`0` 待执行、`1` 执行中、`2` 执行成功、`3` 暂停、`4` 失败可重试、`5` 失败不可重试、`6` 任务取消。
- `Step`：当前阶段（对应列表接口的 `TaskStep`：`upload` / `clips` / `generate`）。
- 成功时读取 `OutputVideoUrl`（成片地址）、`OutputVideoFileKey`（OSS fileKey）、`MediaCloudTimeline`（视频云格式 timeline，可用于二次编辑）。
- `ShowResourceInfo=true` 返回素材列表，`ShowAnalysisResults=true` 返回逐镜头的视频理解结果（`LensInfos` 含起止时间与 `AnalysisContent`）。

`ListAutoClipsTask` 支持按 `TaskName`、`TaskType`、`TaskStatus`、创建时间区间过滤，分页使用 `Current` + `Size`（默认每页 10），总数读 `Total`。

## 限制与注意事项

- **权限**：所有接口在 `WorkspaceId` 校验失败时统一返回 `403 NoPermission`，请先确认工作空间 Id 正确且 RAM 用户具备对应 `aimiaobi:*` Action 权限。`GetClipsBuildInResource` 与 `ListAutoClipsTask` 暂无授权信息透出，但仍受 workspace 校验约束。
- **废弃字段**：
  - 片段时间：`In` / `Out` → 改用 `InEx` / `OutEx`；
  - 列表分页：`Skip`、`MaxResults`、`NextToken` 及返回中的 `TotalCount` 均已废弃 → 改用 `Current` / `Size` / `Total`。
- **素材可用性**：视频 URL 不做转存，任务全程需保持有效；建议使用带足够有效期的 OSS 签名地址。
- **异步语义**：`Async*` 接口返回成功仅代表任务受理，务必轮询 `GetAutoClipsTaskInfo` 直到 `Status=2` 再取成片；`Status=4` 可重试，`Status=5` 需检查 `ErrorMessage` 排查原因。

> **注意**：各接口成功响应的 `Code` 字段取值不一致——多数接口示例为 `"successful"`，而 `ListAutoClipsTask` 为 `"success"`。判断请求结果请以 `Success`（boolean）和 `HttpStatusCode` 为准，不要对 `Code` 做字符串精确匹配。

## 来源文档

- [妙笔-视频混剪](../../raw/_short/api-aimiaobi-2023-08-01-dir-wonderful-pen-video--6db0e24732c77c0f.md) · [官网](https://help.aliyun.com/zh/model-studio/api-aimiaobi-2023-08-01-dir-wonderful-pen-video-mixed-cut)
- [AsyncCreateClipsTimeLine](../../raw/_short/api-aimiaobi-2023-08-01-asynccreateclipstimeline-2a7e2aa5dfe9623f.md) · [官网](https://help.aliyun.com/zh/model-studio/api-aimiaobi-2023-08-01-asynccreateclipstimeline)
- [AsyncEditTimeline - 编辑剪辑口播时间线](../../raw/_short/api-aimiaobi-2023-08-01-asyncedittimeline-420f22884628bd96.md) · [官网](https://help.aliyun.com/zh/model-studio/api-aimiaobi-2023-08-01-asyncedittimeline)
- [AsyncUploadVideo](../../raw/_short/api-aimiaobi-2023-08-01-asyncuploadvideo-9f3f37ee9ab819ca.md) · [官网](https://help.aliyun.com/zh/model-studio/api-aimiaobi-2023-08-01-asyncuploadvideo)
- [GetClipsBuildInResource](../../raw/_short/api-aimiaobi-2023-08-01-getclipsbuildinresource-d1ab0d82b9ba11de.md) · [官网](https://help.aliyun.com/zh/model-studio/api-aimiaobi-2023-08-01-getclipsbuildinresource)
- [GetAutoClipsTaskInfo](../../raw/_short/api-aimiaobi-2023-08-01-getautoclipstaskinfo-a6fc5ba7dfd32888.md) · [官网](https://help.aliyun.com/zh/model-studio/api-aimiaobi-2023-08-01-getautoclipstaskinfo)
- [AsyncCreateClipsTask](../../raw/_short/api-aimiaobi-2023-08-01-asynccreateclipstask-f0727c5910f93f6f.md) · [官网](https://help.aliyun.com/zh/model-studio/api-aimiaobi-2023-08-01-asynccreateclipstask)
- [ListAutoClipsTask](../../raw/_short/api-aimiaobi-2023-08-01-listautoclipstask-3fc611032bbe6624.md) · [官网](https://help.aliyun.com/zh/model-studio/api-aimiaobi-2023-08-01-listautoclipstask)


