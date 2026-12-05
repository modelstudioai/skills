# agent development api aimiaobi 2023 08 01 dir wonderful pen video mixed cut

妙笔视频混剪是百炼平台 AiMiaoBi（API 版本 `2023-08-01`）下的一组异步接口，用于把上传的视频素材自动理解、生成口播文案与剪辑时间线，并最终合成带配音、字幕、花字、贴纸的成片。整条链路由「上传素材 → 生成时间线 → （可选）编辑时间线 → 生成成片」四个异步任务串接，配合任务状态查询和任务列表接口完成轮询与管理。完整接口清单见 [妙笔-视频混剪](../../raw/_short/api-aimiaobi-2023-08-01-dir-wonderful-pen-video--6db0e24732c77c0f.md)。

## 接口总览

| 接口 | 作用 | RAM Action / 访问级别 |
| --- | --- | --- |
| AsyncUploadVideo | 上传剪辑素材并做视频理解/分镜 | `aimiaobi:AsyncUploadVideo` / create |
| AsyncCreateClipsTimeLine | 基于素材生成口播与剪辑时间线 | `aimiaobi:AsyncCreateClipsTimeLine` / create |
| AsyncEditTimeline | 人工修改已有时间线 | `aimiaobi:AsyncEditTimeline` / update |
| AsyncCreateClipsTask | 按时间线渲染输出成片 | `aimiaobi:AsyncCreateClipsTask` / create |
| GetAutoClipsTaskInfo | 查询单个任务的阶段、状态与结果 | `aimiaobi:GetAutoClipsTaskInfo` / get |
| ListAutoClipsTask | 分页列出混剪任务 | 暂无授权信息透出 |
| GetClipsBuildInResource | 获取内置音色 / 背景音资源 | 暂无授权信息透出 |

所有接口均为 `POST`，可在 OpenAPI Explorer 中直接调试并生成 SDK 示例。除 `GetClipsBuildInResource`、`ListAutoClipsTask` 外，其余接口的 `WorkspaceId`（百炼业务空间 Id，形如 `llm-xxxxxxxx`）为必填；这两个接口的 `WorkspaceId` 标注为非必填，但缺失或错误同样会返回 `403 NoPermission`。

## 典型调用流程

1. **上传素材**：调用 [AsyncUploadVideo](../../raw/_short/api-aimiaobi-2023-08-01-asyncuploadvideo-9f3f37ee9ab819ca.md)，传入 `SourceVideos`（`VideoName` + `VideoUrl`），拿到 `TaskId` 与各素材的 `VideoId`。
2. **等待理解完成**：用 `GetAutoClipsTaskInfo` 轮询，`Step=upload` 且 `Status=2` 表示素材分析就绪；置 `ShowAnalysisResults=true` 可取回镜头级理解结果。
3. **生成时间线**：以同一 `TaskId` 调用 `AsyncCreateClipsTimeLine`，通过 `ProcessPrompt` 描述口播主题、时长与结构，或用 `CustomContent` 直接给定口播文案。
4. **（可选）编辑时间线**：`Step=clips` 完成后，从任务详情取出 `Timelines`，调整后回传 `AsyncEditTimeline`。
5. **生成成片**：调用 `AsyncCreateClipsTask` 指定音色、音乐、分辨率、花字、贴纸等渲染参数。
6. **取结果**：`Step=generate`、`Status=2` 时，从 `OutputVideoUrl` / `OutputVideoFileKey` 获取成片，`MediaCloudTimeline` 为视频云格式的时间线，可用于二次编辑。

> **注意**：`AsyncUploadVideo` 只做视频理解与分析，**不会转存文件**。必须保证 `VideoUrl` 在整个任务执行期间公网可访问，否则后续阶段会失败。

## 关键参数

### 素材上传与视频理解（AsyncUploadVideo）

| 参数 | 说明 |
| --- | --- |
| `SourceVideos[].VideoExtraInfo` | 素材附加描述，辅助文案生成 |
| `SourceVideos[].AnlysisPrompt` | 单素材的理解 prompt（字段名拼写即为 `AnlysisPrompt`） |
| `ReferenceVideo` | 参考视频，用于风格模仿 |
| `SplitInterval` | 镜头理解时间间隔，默认 1 |
| `AdaptiveThreshold` | 分镜阈值，取值 1~10，默认 3，越小分镜越敏感 |
| `RemoveSubtitle` | 去除素材原有字幕 |
| `VideoRoles` | 角色人脸信息：`RoleName`、`RoleInfo`、`RoleUrls`（人脸图公网地址） |
| `FaceIdentitySimilarityMinScore` | 人物识别相似度阈值，示例 0.7 |
| `VideoShotFaceIdentityCount` | 单分镜参与人脸匹配的抽帧数，示例 2 |
| `TaskName` / `TaskType` | 任务命名与分类，供列表接口过滤 |

### 时间线生成（AsyncCreateClipsTimeLine）

- `ProcessPrompt`：口播需求描述（主题、时长、开头/中段/结尾结构）。
- `CustomContent`：自定义口播内容；`AdditionalContent`：素材附加信息。
- `NoRefVideo`：是否开启模仿能力，文档标注「默认开启」。
- `RecommendAudio`：是否推荐音频。
- `TimelineScene`：`null`/`0` 通用口播，`1` 高光。
- `HighLightConfig`（高光场景）：`HtPrompt`、`HtHighQualityLabel`（优选标签数组）、`HtLowQualityLabel`（排除标签数组）、`HtMinTimeLength` / `HtMaxTimeLength`（成片时长区间）、`HtSingleShotLen`（单镜头长度）、`HtAnalyzeRhythm`（节奏分析）。

详见 [AsyncCreateClipsTimeLine](../../raw/_short/api-aimiaobi-2023-08-01-asynccreateclipstimeline-2a7e2aa5dfe9623f.md)。

### 时间线编辑（AsyncEditTimeline）

必填 `TaskId`、`WorkspaceId`、`Timelines`。每条 timeline 含 `TimelineId`（新增可空）与 `Clips` 数组，片段字段：

- `ClipId`：新增片段可为空；
- `VideoId`、`VideoName`、`ContentInner`（口播分段文案）：**不可为空**；
- `InEx` / `OutEx`：片段起止时间，float；
- `AutoClips`：是否开启自动调整能力。

> **注意**：`In` / `Out`（整型秒）在 [AsyncEditTimeline - 编辑剪辑口播时间线](../../raw/_short/api-aimiaobi-2023-08-01-asyncedittimeline-420f22884628bd96.md) 与 `GetAutoClipsTaskInfo` 中均已标注**废弃**，新接入请统一使用 `InEx` / `OutEx`。另外原文对 `InEx`/`OutEx` 的单位写作「毫秒」，但示例值为 `0.45`、`3.66`，与秒级量纲一致，接入前建议以实际返回值校验单位。

### 成片渲染（AsyncCreateClipsTask）

| 分组 | 参数 |
| --- | --- |
| 画面 | `Width`（如 1080）、`Height`（如 1920）、`OpeningCreditsUrl`、`ClosingCreditsUrl`、`HighDefSourceVideos`（高清源替换：`VideoId`/`VideoName`/`VideoUrl`） |
| 口播 | `VoiceStyle`（甜美女声、新闻男声、磁性男声等内置音色）、`VoiceVolume`（0~10，默认 5）、`CloseVoice` |
| 自定义音色 | `CustomVoiceStyle`（CosyVoice 音色，如 `longxian_normal`）、`CosyVoiceAppKey`、`CosyVoiceToken`；或 `CustomVoiceUrl` + `CustomVoiceVolume` 走独立声道 |
| 音乐 | `MusicStyle`（浪漫/美食/国风/轻快/动感/舒缓/搞怪/时尚）、`MusicUrl`、`MusicVolume`（0~10，默认 5）、`CloseMusic` |
| 字幕 | `SubtitleFontSize`（默认 120）、`CloseSubtitle`、`Alignment`（TopLeft…BottomRight 及 Left/Center/Right）、`AdaptMode`（AutoWrap / AutoScale / AutoWrapAtSpaces）、`TextWidth`（≤1 为相对宽度，>1 为绝对像素） |
| 花字 `ColorWords[]` | `Content`、`TimelineIn`/`TimelineOut`（秒）、`X`/`Y`、`FontSize`（默认 120）、`EffectColorStyle`（如 `CS0002-000007`，参见智能媒体服务花字效果示例） |
| 贴纸 `Stickers[]` | `Url`（gif 公网地址）、`TimelineIn`、`Duration`（秒）、`X`/`Y`、`Width`/`Height`、`DyncFrames`（gif 动态帧数） |

内置音色与背景音枚举可通过 [GetClipsBuildInResource](../../raw/_short/api-aimiaobi-2023-08-01-getclipsbuildinresource-d1ab0d82b9ba11de.md) 获取：`ResourceType=0` 音色，`ResourceType=1` 背景音，返回 `Data.ResourceList` 字符串数组。

## 任务状态与查询

`GetAutoClipsTaskInfo` 必填 `TaskId` + `WorkspaceId`，可选 `ShowResourceInfo`（返回 `SourceVideos`、`ReferenceVideo`）、`ShowAnalysisResults`（返回 `AnalysisResults`，含 `LensInfos` 的 `StartTime`/`EndTime`（Hour/Minute/Second/MillSecond）与 `AnalysisContent`）。

- `Step`：`upload` → `clips` → `generate`。
- `Status`：`0` 待执行、`1` 执行中、`2` 执行成功、`3` 暂停、`4` 执行失败（可重试）、`5` 执行失败（不可重试）、`6` 任务取消。
- 失败原因见 `Data.ErrorMessage`；成功结果见 `OutputVideoUrl`、`OutputVideoFileKey`（`oss://...`）。

`ListAutoClipsTask` 支持按 `TaskName`、`TaskType`、`TaskStatus`、`CreateTimeStart`/`CreateTimeEnd`（`yyyy-MM-dd HH:mm:ss`）过滤，分页用 `Current` + `Size`（默认 10），总数读 `Total`。

> **注意**：`ListAutoClipsTask` 中的 `Skip`、`MaxResults`、`NextToken`、`TotalCount` 已标注废弃，请勿依赖游标分页；同时该接口成功码示例为 `success`，而其他接口为 `successful`，判断成功请以 `Success` 布尔字段为准，不要硬编码 `Code` 字符串。

## 限制与注意事项

- **异步语义**：`Async*` 接口返回的 `TaskId` 仅表示任务已受理，必须轮询 `GetAutoClipsTaskInfo` 确认 `Status=2` 后再进入下一阶段。
- **素材可用性**：所有 URL（素材、参考视频、人脸图、音乐、片头片尾、贴纸 gif）需公网可访问且在任务生命周期内有效。
- **权限**：统一错误码 `403 NoPermission`（`You are not authorized to perform this action.`），优先排查 `WorkspaceId` 是否正确、RAM 是否授予对应 `aimiaobi:*` Action；这些接口均为「全部资源」级授权，不支持资源级细分。
- **字段拼写**：`AnlysisPrompt`、`DyncFrames`、`AsyncCreateClipsTimeLine`（TimeLine 大写 L）等为接口原始命名，SDK 中需严格照抄。
- **音量与尺寸**：音量取值 0~10；花字/贴纸坐标 `X`/`Y` 在花字中为相对比例（示例 0.2/0.5），贴纸中为像素（示例 100/200），两者语义不同，勿混用。

## 来源文档

- [妙笔-视频混剪](../../raw/_short/api-aimiaobi-2023-08-01-dir-wonderful-pen-video--6db0e24732c77c0f.md) · [官网](https://help.aliyun.com/zh/model-studio/api-aimiaobi-2023-08-01-dir-wonderful-pen-video-mixed-cut)
- [GetClipsBuildInResource](../../raw/_short/api-aimiaobi-2023-08-01-getclipsbuildinresource-d1ab0d82b9ba11de.md) · [官网](https://help.aliyun.com/zh/model-studio/api-aimiaobi-2023-08-01-getclipsbuildinresource)
- [AsyncEditTimeline - 编辑剪辑口播时间线](../../raw/_short/api-aimiaobi-2023-08-01-asyncedittimeline-420f22884628bd96.md) · [官网](https://help.aliyun.com/zh/model-studio/api-aimiaobi-2023-08-01-asyncedittimeline)
- [AsyncCreateClipsTimeLine](../../raw/_short/api-aimiaobi-2023-08-01-asynccreateclipstimeline-2a7e2aa5dfe9623f.md) · [官网](https://help.aliyun.com/zh/model-studio/api-aimiaobi-2023-08-01-asynccreateclipstimeline)
- [AsyncCreateClipsTask](../../raw/_short/api-aimiaobi-2023-08-01-asynccreateclipstask-f0727c5910f93f6f.md) · [官网](https://help.aliyun.com/zh/model-studio/api-aimiaobi-2023-08-01-asynccreateclipstask)
- [GetAutoClipsTaskInfo](../../raw/_short/api-aimiaobi-2023-08-01-getautoclipstaskinfo-a6fc5ba7dfd32888.md) · [官网](https://help.aliyun.com/zh/model-studio/api-aimiaobi-2023-08-01-getautoclipstaskinfo)
- [ListAutoClipsTask](../../raw/_short/api-aimiaobi-2023-08-01-listautoclipstask-3fc611032bbe6624.md) · [官网](https://help.aliyun.com/zh/model-studio/api-aimiaobi-2023-08-01-listautoclipstask)
- [AsyncUploadVideo](../../raw/_short/api-aimiaobi-2023-08-01-asyncuploadvideo-9f3f37ee9ab819ca.md) · [官网](https://help.aliyun.com/zh/model-studio/api-aimiaobi-2023-08-01-asyncuploadvideo)


