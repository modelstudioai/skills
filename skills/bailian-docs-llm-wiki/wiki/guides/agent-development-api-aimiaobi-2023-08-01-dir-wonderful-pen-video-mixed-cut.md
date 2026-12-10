# agent development api aimiaobi 2023 08 01 dir wonderful pen video mixed cut

本页汇总百炼「妙笔（AiMiaoBi）2023-08-01」版本下**视频混剪（智能混剪）**目录的 7 个 OpenAPI 接口，覆盖素材上传与视频理解、口播时间线生成与编辑、成片合成、任务状态查询与任务列表。整体为异步任务模型：所有写操作提交后返回 `TaskId`，需通过 `GetAutoClipsTaskInfo` 轮询任务状态与产物。接口目录见 [妙笔-视频混剪](../../raw/_short/api-aimiaobi-2023-08-01-dir-wonderful-pen-video--6db0e24732c77c0f.md)。

## 接口清单

| 接口 | 作用 | RAM Action / 访问级别 | 关键入参 |
| --- | --- | --- | --- |
| `AsyncUploadVideo` | 上传剪辑素材并做视频理解/分镜 | `aimiaobi:AsyncUploadVideo` / create | `SourceVideos`、`WorkspaceId` |
| `AsyncCreateClipsTimeLine` | 生成口播文案与剪辑 timeline | `aimiaobi:AsyncCreateClipsTimeLine` / create | `TaskId`、`WorkspaceId` |
| `AsyncEditTimeline` | 人工编辑 timeline 片段 | `aimiaobi:AsyncEditTimeline` / update | `TaskId`、`Timelines`、`WorkspaceId` |
| `AsyncCreateClipsTask` | 按 timeline 合成成片 | `aimiaobi:AsyncCreateClipsTask` / create | `TaskId`、`WorkspaceId` |
| `GetAutoClipsTaskInfo` | 查询任务状态、timeline、成片地址 | `aimiaobi:GetAutoClipsTaskInfo` / get | `TaskId`、`WorkspaceId` |
| `ListAutoClipsTask` | 分页列出混剪任务 | 暂无授权信息透出 | `WorkspaceId`、分页参数 |
| `GetClipsBuildInResource` | 获取内置音色/背景音资源 | 暂无授权信息透出 | `ResourceType` |

所有接口请求语法均为 `POST HTTP/1.1`，可在 OpenAPI Explorer 中直接调试并生成 SDK 示例。

## 典型调用流程

1. **上传素材**：调用 [AsyncUploadVideo](../../raw/_short/api-aimiaobi-2023-08-01-asyncuploadvideo-9f3f37ee9ab819ca.md) 传入 `SourceVideos`（`VideoName` + `VideoUrl` 必填），返回 `Data.TaskId` 与 `VideoInfos[].VideoId`。
2. **等待理解完成**：轮询 `GetAutoClipsTaskInfo`，可置 `ShowAnalysisResults=true` 查看分镜级 `AnalysisResults[].LensInfos`（起止时间 + `AnalysisContent`）。
3. **生成 timeline**：用同一 `TaskId` 调用 `AsyncCreateClipsTimeLine`，通过 `ProcessPrompt` 描述口播需求（主题、时长、结构）。
4. **（可选）编辑 timeline**：用 `AsyncEditTimeline` 提交修改后的 `Timelines[].Clips[]`。
5. **合成成片**：调用 `AsyncCreateClipsTask` 设置音色、音乐、字幕、花字、贴纸、分辨率等。
6. **取结果**：轮询 `GetAutoClipsTaskInfo`，读取 `OutputVideoUrl` / `OutputVideoFileKey` / `MediaCloudTimeline`。

任务阶段（`Step` / `TaskStep`）取值：`upload` → `clips` → `generate`。

## 关键参数

### 素材与视频理解（AsyncUploadVideo）

| 参数 | 说明 |
| --- | --- |
| `SourceVideos[].VideoUrl` | 公网视频地址；接口**只做理解分析，不转存文件**，需保证任务执行期间地址有效 |
| `SourceVideos[].VideoExtraInfo` / `AnlysisPrompt` | 素材补充描述 / 视频理解 [prompt](prompt.md)（注意字段名拼写为 `AnlysisPrompt`） |
| `ReferenceVideo` | 参考视频（`VideoName`、`VideoUrl`、`VideoExtraInfo`），用于风格模仿 |
| `SplitInterval` | 视频理解镜头时间间隔，默认 1 |
| `AdaptiveThreshold` | 分镜阈值，取值 1~10，默认 3，越小分镜越敏感 |
| `VideoRoles[]` | 角色信息：`RoleName`、`RoleInfo`、`RoleUrls[].RoleFileName/RoleFileUrl` |
| `FaceIdentitySimilarityMinScore` | 人脸识别相似度阈值，如 0.7 |
| `VideoShotFaceIdentityCount` | 单分镜参与人脸匹配的抽帧数量，如 2 |
| `RemoveSubtitle` | 去除素材原字幕 |
| `TaskName` / `TaskType` | 任务名与自定义类型，可用于 `ListAutoClipsTask` 过滤 |

### Timeline 生成（AsyncCreateClipsTimeLine）

- `ProcessPrompt`：口播生成要求；`CustomContent`：直接指定口播文案；`AdditionalContent`：素材附加信息辅助文案生成。
- `NoRefVideo`（boolean）：文档描述为"是否开启模仿能力"，默认开启。
- `RecommendAudio`：是否推荐音频。
- `TimelineScene`：`null`/`0` = 通用口播，`1` = 高光。
- `HighLightConfig`（高光场景）：`HtPrompt`、`HtHighQualityLabel[]`（优选标签）、`HtLowQualityLabel[]`（排除标签，如"画面昏暗""字幕画面"）、`HtMinTimeLength` / `HtMaxTimeLength`（成片时长区间，秒）、`HtSingleShotLen`（单镜头时长）、`HtAnalyzeRhythm`（节奏分析）。

详见 [AsyncCreateClipsTimeLine](../../raw/_short/api-aimiaobi-2023-08-01-asynccreateclipstimeline-2a7e2aa5dfe9623f.md)。

### Timeline 编辑（AsyncEditTimeline）

`Timelines[]` → `TimelineId`（新增可空）、`Clips[]`：

- `ClipId`：新增片段可为空；
- `VideoId`、`VideoName`、`ContentInner`（口播分段文案）：**不可为空**；
- `InEx` / `OutEx`：片段起止时间，替代已废弃的 `In` / `Out`；
- `AutoClips`：是否开启自动调整能力。

返回 `Data.TaskId` 与 `Data.Message`（建议信息）。参数定义见 [AsyncEditTimeline - 编辑剪辑口播时间线](../../raw/_short/api-aimiaobi-2023-08-01-asyncedittimeline-420f22884628bd96.md)。

### 成片合成（AsyncCreateClipsTask）

| 分类 | 参数 |
| --- | --- |
| 口播 | `VoiceStyle`（如 温柔女声、新闻男声、磁性男声等）、`VoiceVolume`（0-10，默认 5）、`CloseVoice` |
| CosyVoice | `CustomVoiceStyle`（如 `longxian_normal`）、`CosyVoiceAppKey`、`CosyVoiceToken` |
| 自定义音轨 | `CustomVoiceUrl`、`CustomVoiceVolume` |
| 音乐 | `MusicStyle`（浪漫/美食/国风/轻快/动感/舒缓/搞怪/时尚）、`MusicUrl`、`MusicVolume`（0-10，默认 5）、`CloseMusic` |
| 字幕 | `SubtitleFontSize`（默认 120）、`CloseSubtitle`、`Alignment`、`AdaptMode`、`TextWidth` |
| 花字 | `ColorWords[]`：`Content`、`TimelineIn/Out`（秒）、`X`/`Y`、`FontSize`（默认 120）、`EffectColorStyle`（如 `CS0002-000007`） |
| 贴纸 | `Stickers[]`：`Url`（gif 公网地址）、`TimelineIn`、`Duration`、`X`/`Y`、`Width`/`Height`、`DyncFrames` |
| 画面 | `Width` / `Height`（如 1080×1920）、`OpeningCreditsUrl` / `ClosingCreditsUrl`（片头/片尾） |
| 高清源 | `HighDefSourceVideos[]`：`VideoId`、`VideoName`、`VideoUrl`，用高清素材替换理解用的低码率素材 |

字幕排版：`Alignment` 支持 `TopLeft`…`BottomRight` 九宫格，精确定位时建议用 `Left`/`Center`/`Right`（分别以字幕左上角、中轴上边界交点、右上角相对视频左上角定位）；`AdaptMode` 支持 `AutoWrap`、`AutoScale`、`AutoWrapAtSpaces`（纯英文场景）；`TextWidth` ∈ (0,1] 表示相对视频宽度，>1 表示绝对像素。

完整参数见 [AsyncCreateClipsTask](../../raw/_short/api-aimiaobi-2023-08-01-asynccreateclipstask-f0727c5910f93f6f.md)。

### 内置资源（GetClipsBuildInResource）

`ResourceType`：`0` = 音色，`1` = 背景音；返回 `Data.ResourceList`（字符串数组，如 `["轻快"]`）。`WorkspaceId` 为可选。可用于填充 `VoiceStyle` / `MusicStyle`。

## 任务状态与查询

`GetAutoClipsTaskInfo` 的 `Data.Status`：

| 值 | 含义 |
| --- | --- |
| 0 | 待执行 |
| 1 | 执行中 |
| 2 | 执行成功 |
| 3 | 暂停 |
| 4 | 执行失败-可重试 |
| 5 | 执行失败-不可重试 |
| 6 | 任务取消 |

失败原因见 `Data.ErrorMessage`。成功产物：`OutputVideoUrl`（成片 HTTP 地址）、`OutputVideoFileKey`（`oss://...`）、`MediaCloudTimeline`（视频云格式 timeline，可二次编辑）。可选开关 `ShowResourceInfo`（返回 `SourceVideos`、`ReferenceVideo`）、`ShowAnalysisResults`（返回 `AnalysisResults`）。字段全集见 [GetAutoClipsTaskInfo](../../raw/_short/api-aimiaobi-2023-08-01-getautoclipstaskinfo-a6fc5ba7dfd32888.md)。

`ListAutoClipsTask` 支持按 `TaskName`、`TaskType`、`TaskStatus`、`CreateTimeStart`/`CreateTimeEnd`（`yyyy-MM-dd HH:mm:ss`）过滤，分页用 `Current` + `Size`（默认 10），返回 `Total` 与 `Data[]`（含 `TaskId`、`TaskStep`）。

## 限制和注意事项

- **素材不转存**：`AsyncUploadVideo` 仅做理解分析，源视频 URL 必须在整个任务生命周期内可访问，建议使用带较长有效期的签名 URL。
- **WorkspaceId 必填性不一致**：`AsyncUploadVideo`、`AsyncCreateClipsTimeLine`、`AsyncEditTimeline`、`AsyncCreateClipsTask`、`GetAutoClipsTaskInfo` 中为必填；`GetClipsBuildInResource`、`ListAutoClipsTask` 中为可选。
- **统一错误码**：各接口均返回 `403 / NoPermission`（`You are not authorized to perform this action.`），排查方向为 `WorkspaceId` 取值与 RAM 授权。
- **异步语义**：`Async*` 接口返回成功仅代表任务已提交，必须以 `Status=2` 作为完成判据；`Status=4` 可重试，`5` 不可重试。

> **注意**：`In` / `Out`（秒）在 `AsyncEditTimeline` 与 `GetAutoClipsTaskInfo` 中均标注"已废弃"，请统一使用 `InEx` / `OutEx`。但两处文档把 `InEx`/`OutEx` 描述为"毫秒"，示例值却是 `0.33`、`3.45`、`3.66`（更像秒）。接入前请以实际返回值验证单位，不要直接按毫秒换算。

> **注意**：`ListAutoClipsTask` 的 `Skip`、`MaxResults`、`NextToken`（请求）与 `MaxResults`、`NextToken`、`TotalCount`（响应）均已废弃，分页请使用 `Current`/`Size`/`Total`。

> **注意**：`AsyncCreateClipsTimeLine` 中 `HtSingleShotLen` 声明为 integer，但示例值为 `1.5`；`NoRefVideo` 字段名（"无参考视频"）与描述"是否开启模仿能力，默认开启"语义相反。这两处建议以 OpenAPI Explorer 的实际元数据/联调结果为准。

> **注意**：各接口 `Code` / `Message` 的示例值不统一（`successful` 与 `success` 混用，`ListAutoClipsTask` 中甚至互换）。判断成功请使用 `Success` 布尔字段与 `HttpStatusCode`，不要对 `Code`/`Message` 做字符串相等比较。

## 来源文档

- [GetClipsBuildInResource](../../raw/_short/api-aimiaobi-2023-08-01-getclipsbuildinresource-d1ab0d82b9ba11de.md) · [官网](https://help.aliyun.com/zh/model-studio/api-aimiaobi-2023-08-01-getclipsbuildinresource)
- [AsyncCreateClipsTimeLine](../../raw/_short/api-aimiaobi-2023-08-01-asynccreateclipstimeline-2a7e2aa5dfe9623f.md) · [官网](https://help.aliyun.com/zh/model-studio/api-aimiaobi-2023-08-01-asynccreateclipstimeline)
- [AsyncEditTimeline - 编辑剪辑口播时间线](../../raw/_short/api-aimiaobi-2023-08-01-asyncedittimeline-420f22884628bd96.md) · [官网](https://help.aliyun.com/zh/model-studio/api-aimiaobi-2023-08-01-asyncedittimeline)
- [AsyncUploadVideo](../../raw/_short/api-aimiaobi-2023-08-01-asyncuploadvideo-9f3f37ee9ab819ca.md) · [官网](https://help.aliyun.com/zh/model-studio/api-aimiaobi-2023-08-01-asyncuploadvideo)
- [GetAutoClipsTaskInfo](../../raw/_short/api-aimiaobi-2023-08-01-getautoclipstaskinfo-a6fc5ba7dfd32888.md) · [官网](https://help.aliyun.com/zh/model-studio/api-aimiaobi-2023-08-01-getautoclipstaskinfo)
- [AsyncCreateClipsTask](../../raw/_short/api-aimiaobi-2023-08-01-asynccreateclipstask-f0727c5910f93f6f.md) · [官网](https://help.aliyun.com/zh/model-studio/api-aimiaobi-2023-08-01-asynccreateclipstask)
- [ListAutoClipsTask](../../raw/_short/api-aimiaobi-2023-08-01-listautoclipstask-3fc611032bbe6624.md) · [官网](https://help.aliyun.com/zh/model-studio/api-aimiaobi-2023-08-01-listautoclipstask)
- [妙笔-视频混剪](../../raw/_short/api-aimiaobi-2023-08-01-dir-wonderful-pen-video--6db0e24732c77c0f.md) · [官网](https://help.aliyun.com/zh/model-studio/api-aimiaobi-2023-08-01-dir-wonderful-pen-video-mixed-cut)


