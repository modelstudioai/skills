# agent development api aimiaobi 2023 08 01 dir wonderful pen video mixed cut

妙笔视频混剪是 AiMiaoBi（API 版本 `2023-08-01`）下的一组异步接口，覆盖「素材上传与理解 → 生成口播时间线 → 编辑时间线 → 合成成片」的完整链路。所有接口均为 POST 请求，以 `WorkspaceId`（百炼业务空间 Id）+ `TaskId` 串联同一任务，通过轮询任务状态获取结果。本页汇总各接口的职责、关键参数与调用顺序，便于开发者快速集成。

## 接口总览

按典型调用顺序排列（详见 [妙笔-视频混剪](../../raw/_short/api-aimiaobi-2023-08-01-dir-wonderful-pen-video--6db0e24732c77c0f.md)）：

| 接口 | 作用 | RAM Action / 访问级别 |
| --- | --- | --- |
| AsyncUploadVideo | 上传剪辑素材并做视频理解、分镜、人脸识别 | `aimiaobi:AsyncUploadVideo` / create |
| GetClipsBuildInResource | 查询内置音色、背景音资源 | 暂无授权信息透出 |
| AsyncCreateClipsTimeLine | 基于素材生成口播/高光时间线 | `aimiaobi:AsyncCreateClipsTimeLine` / create |
| AsyncEditTimeline | 手动编辑时间线片段 | `aimiaobi:AsyncEditTimeline` / update |
| AsyncCreateClipsTask | 按时间线合成成片（配音、音乐、字幕、花字、贴纸等） | `aimiaobi:AsyncCreateClipsTask` / create |
| GetAutoClipsTaskInfo | 查询任务状态与全部产出 | `aimiaobi:GetAutoClipsTaskInfo` / get |
| ListAutoClipsTask | 分页列出混剪任务 | 暂无授权信息透出 |

所有接口均可在 OpenAPI Explorer 中直接调试并自动生成 SDK 示例；统一错误码 `403 NoPermission` 通常意味着 `WorkspaceId` 赋值有误或无权限。

## 使用方式（推荐流程）

1. **上传素材**：调用 [AsyncUploadVideo](../../raw/_short/api-aimiaobi-2023-08-01-asyncuploadvideo-9f3f37ee9ab819ca.md)，传入 `SourceVideos`（`VideoName` + `VideoUrl`），返回 `TaskId` 与各素材的 `VideoId`。可选传入参考视频 `ReferenceVideo`、角色人脸 `VideoRoles`、去字幕 `RemoveSubtitle` 等。
2. **查询内置资源**（可选）：`GetClipsBuildInResource`，`ResourceType=0` 取音色列表、`=1` 取背景音列表，供后续步骤选择。
3. **生成时间线**：`AsyncCreateClipsTimeLine`，必填 `TaskId` + `WorkspaceId`，用 `ProcessPrompt` 描述口播需求（主题、时长、结构），或用 `CustomContent` 直接给定口播文案。
4. **编辑时间线**（可选）：`AsyncEditTimeline`，提交 `Timelines[].Clips[]` 调整片段起止与文案。
5. **合成成片**：`AsyncCreateClipsTask`，配置音色、音量、分辨率、字幕、花字、贴纸、片头片尾等。
6. **轮询结果**：`GetAutoClipsTaskInfo` 查看 `Status` 与 `OutputVideoUrl`；批量管理用 `ListAutoClipsTask`。

### 任务状态机

`GetAutoClipsTaskInfo` 返回的 `Status`：

| 值 | 含义 |
| --- | --- |
| 0 | 待执行 |
| 1 | 执行中 |
| 2 | 执行成功 |
| 3 | 暂停 |
| 4 | 执行失败（可重试） |
| 5 | 执行失败（不可重试） |
| 6 | 任务取消 |

`Step` / `TaskStep` 标识阶段：`upload`（素材理解）→ `clips`（时间线）→ `generate`（成片）。失败时读取 `ErrorMessage`。

## 关键参数

### 素材上传与理解（AsyncUploadVideo）

- `AnlysisPrompt`：视频理解 prompt，如"重点理解视频中的风景信息"；`VideoExtraInfo` 补充素材描述。
- `SplitInterval`：镜头切分时间间隔，默认 1。
- `AdaptiveThreshold`：分镜阈值，取值 1~10，默认 3，越小分镜越敏感。
- `VideoRoles`：角色名 + 描述 + 人脸图片 URL；`FaceIdentitySimilarityMinScore`（如 0.7）控制识别相似度阈值，`VideoShotFaceIdentityCount` 控制单镜头参与匹配的抽帧数。

> **注意**：该接口只做视频理解与分析，**不转存文件**。必须保证 `VideoUrl` 在整个任务执行期间公网可访问，否则后续分镜与合成会失败。

### 时间线生成（AsyncCreateClipsTimeLine）

- `TimelineScene`：`null`/`0` 通用口播，`1` 高光混剪。
- `NoRefVideo`：是否开启模仿能力，默认开启；`RecommendAudio` 控制是否推荐背景音乐。
- 高光场景通过 `HighLightConfig` 精细控制：`HtPrompt`（提取指令）、`HtHighQualityLabel` / `HtLowQualityLabel`（优选/排除镜头标签）、`HtMinTimeLength` / `HtMaxTimeLength`（成片时长范围）、`HtSingleShotLen`（单镜头长度）、`HtAnalyzeRhythm`（节奏分析）。

### 时间线编辑（AsyncEditTimeline）

- 片段定位使用 `InEx` / `OutEx`（浮点）；新增片段时 `ClipId`、`TimelineId` 可为空，但 `VideoId`、`VideoName`、`ContentInner` 不可为空。
- `AutoClips`：是否开启自动调整能力。

> **注意**：`In` / `Out`（整型秒）字段已废弃，请改用 `InEx` / `OutEx`。另外 [AsyncEditTimeline - 编辑剪辑口播时间线](../../raw/_short/api-aimiaobi-2023-08-01-asyncedittimeline-420f22884628bd96.md) 将 `InEx`/`OutEx` 标注为"毫秒"，但示例值（0.45、3.66）与 `GetAutoClipsTaskInfo` 中的用法更接近秒级小数，接入时建议以实际返回数据为准做单位验证。

### 成片合成（AsyncCreateClipsTask）

- **配音**：`VoiceStyle` 内置音色（甜美女声、温柔女声、磁性男声、新闻男声等十余种）；或使用 CosyVoice 自定义音色 `CustomVoiceStyle`（如 `longxian_normal`，需配 `CosyVoiceAppKey` / `CosyVoiceToken`）；也可用 `CustomVoiceUrl` 直接提供音频文件。`CloseVoice=true` 关闭口播。
- **音乐**：`MusicStyle` 推荐类型（浪漫、美食、国风、轻快、动感、舒缓、搞怪、时尚）或指定 `MusicUrl`；`CloseMusic` 关闭。
- **音量**：`VoiceVolume` / `MusicVolume` / `CustomVoiceVolume` 取值 0~10，默认 5。
- **画面**：`Width` / `Height`（如 1080×1920 竖屏）；`HighDefSourceVideos` 可替换为高清源；`OpeningCreditsUrl` / `ClosingCreditsUrl` 设置片头片尾。
- **字幕与花字**：`SubtitleFontSize` 默认 120，`CloseSubtitle` 关闭字幕；`ColorWords[]` 定义花字（内容、起止秒、X/Y 坐标、`EffectColorStyle` 样式码）；`Alignment`（九宫格对齐 + Left/Center/Right）、`AdaptMode`（AutoWrap / AutoScale / AutoWrapAtSpaces）、`TextWidth`（≤1 为相对宽度，>1 为绝对像素）控制文本布局。
- **贴纸**：`Stickers[]` 传 gif 公网地址、出现时间、时长、位置尺寸与 `DyncFrames` 动态帧数。

### 结果查询与列表

- `GetAutoClipsTaskInfo`：`ShowResourceInfo` / `ShowAnalysisResults` 控制是否返回素材信息与逐镜头理解结果（`AnalysisResults[].LensInfos[]` 含起止时间与 `AnalysisContent`）。核心产出为 `OutputVideoUrl`（成片地址）、`OutputVideoFileKey`（OSS fileKey）与 `MediaCloudTimeline`（视频云格式 timeline，可用于二次编辑）。
- `ListAutoClipsTask`：支持按 `TaskName` / `TaskType` / `TaskStatus` / 创建时间区间过滤，分页用 `Current` + `Size`（默认每页 10），总数读 `Total`。

> **注意**：`ListAutoClipsTask` 的 `Skip`、`MaxResults`、`NextToken`、`TotalCount` 均已废弃，请勿依赖游标分页，统一使用 `Current`/`Size`/`Total`。

## 限制和注意事项

- **异步模型**：所有 `Async*` 接口仅返回受理结果与 `TaskId`，实际处理需轮询 `GetAutoClipsTaskInfo` 直到 `Status=2`（成功）或终态失败；`Status=4` 可重试，`Status=5` 不可重试。
- **URL 有效性**：素材、参考视频、音乐、贴纸、片头片尾等均传公网 URL 且不做转存，需保证任务全程可访问。
- **权限**：写操作需在 RAM 策略中授予对应 `aimiaobi:*` Action（资源类型为全部资源 `*`）；`GetClipsBuildInResource` 与 `ListAutoClipsTask` 文档未透出授权信息，遇到 403 先核对 `WorkspaceId`。
- **响应判断**：以 `Success` 布尔值为准；不同接口的 `Code`/`Message` 示例存在 `successful` 与 `success` 混用，不建议对字符串做精确匹配。

## 来源文档

- [妙笔-视频混剪](../../raw/_short/api-aimiaobi-2023-08-01-dir-wonderful-pen-video--6db0e24732c77c0f.md) · [官网](https://help.aliyun.com/zh/model-studio/api-aimiaobi-2023-08-01-dir-wonderful-pen-video-mixed-cut)
- [GetClipsBuildInResource](../../raw/_short/api-aimiaobi-2023-08-01-getclipsbuildinresource-d1ab0d82b9ba11de.md) · [官网](https://help.aliyun.com/zh/model-studio/api-aimiaobi-2023-08-01-getclipsbuildinresource)
- [AsyncCreateClipsTimeLine](../../raw/_short/api-aimiaobi-2023-08-01-asynccreateclipstimeline-2a7e2aa5dfe9623f.md) · [官网](https://help.aliyun.com/zh/model-studio/api-aimiaobi-2023-08-01-asynccreateclipstimeline)
- [AsyncEditTimeline - 编辑剪辑口播时间线](../../raw/_short/api-aimiaobi-2023-08-01-asyncedittimeline-420f22884628bd96.md) · [官网](https://help.aliyun.com/zh/model-studio/api-aimiaobi-2023-08-01-asyncedittimeline)
- [AsyncUploadVideo](../../raw/_short/api-aimiaobi-2023-08-01-asyncuploadvideo-9f3f37ee9ab819ca.md) · [官网](https://help.aliyun.com/zh/model-studio/api-aimiaobi-2023-08-01-asyncuploadvideo)
- [GetAutoClipsTaskInfo](../../raw/_short/api-aimiaobi-2023-08-01-getautoclipstaskinfo-a6fc5ba7dfd32888.md) · [官网](https://help.aliyun.com/zh/model-studio/api-aimiaobi-2023-08-01-getautoclipstaskinfo)
- [AsyncCreateClipsTask](../../raw/_short/api-aimiaobi-2023-08-01-asynccreateclipstask-f0727c5910f93f6f.md) · [官网](https://help.aliyun.com/zh/model-studio/api-aimiaobi-2023-08-01-asynccreateclipstask)
- [ListAutoClipsTask](../../raw/_short/api-aimiaobi-2023-08-01-listautoclipstask-3fc611032bbe6624.md) · [官网](https://help.aliyun.com/zh/model-studio/api-aimiaobi-2023-08-01-listautoclipstask)


