# agent development api aimiaobi 2023 08 01 dir wonderful pen video mixed cut

妙笔视频混剪（AiMiaoBi 2023-08-01）是一组异步 OpenAPI，用于把一批素材视频自动加工成带口播、字幕、音乐的成片。整体流程为「上传素材并做视频理解 → 生成剪辑时间线（timeline）→ 可选人工编辑时间线 → 提交合成任务 → 轮询任务状态取成片地址」。本文汇总该目录下 7 个接口的职责、关键参数、调用顺序与已知文档坑点，面向集成开发者。

## 接口清单与职责

目录索引见 [妙笔-视频混剪](../../raw/_short/api-aimiaobi-2023-08-01-dir-wonderful-pen-video--6db0e24732c77c0f.md)。

| 接口 | 作用 | RAM Action / 访问级别 |
| --- | --- | --- |
| AsyncUploadVideo | 提交素材视频 URL，做分镜与视频理解，返回 `TaskId` 与 `VideoId` | `aimiaobi:AsyncUploadVideo` / create |
| AsyncCreateClipsTimeLine | 基于已理解素材生成口播文案与剪辑时间线 | `aimiaobi:AsyncCreateClipsTimeLine` / create |
| AsyncEditTimeline | 用自定义片段数组覆盖/编辑时间线 | `aimiaobi:AsyncEditTimeline` / update |
| AsyncCreateClipsTask | 按时间线合成成片（音色、音乐、字幕、花字、贴纸、片头片尾等） | `aimiaobi:AsyncCreateClipsTask` / create |
| GetAutoClipsTaskInfo | 查询任务状态、时间线、成片地址、素材与理解结果 | `aimiaobi:GetAutoClipsTaskInfo` / get |
| ListAutoClipsTask | 分页列出混剪任务 | 文档未透出 |
| GetClipsBuildInResource | 查询内置资源（音色 / 背景音类型） | 文档未透出 |

所有接口请求语法均为 `POST`，可在 OpenAPI Explorer 中直接调试并生成 SDK 示例。

## 关键参数

### 素材上传：AsyncUploadVideo

详见 [AsyncUploadVideo](../../raw/_short/api-aimiaobi-2023-08-01-asyncuploadvideo-9f3f37ee9ab819ca.md)。

- `WorkspaceId`（必填）：百炼工作空间 Id，形如 `llm-xxxx`。
- `SourceVideos[]`（必填）：`VideoName`、`VideoUrl` 必填；`VideoExtraInfo`（素材补充描述）、`AnlysisPrompt`（视频理解 prompt，注意原文拼写为 `Anlysis`）可选。
- `ReferenceVideo`：参考视频（`VideoName` / `VideoUrl` / `VideoExtraInfo`），用于风格模仿。
- 分镜控制：`SplitInterval`（镜头时间间隔，默认 1）、`AdaptiveThreshold`（分镜阈值，取值 1~10，默认 3，越小越敏感）。
- 人物识别：`VideoRoles[]`（`RoleName`、`RoleInfo`、`RoleUrls[].RoleFileName/RoleFileUrl`）、`FaceIdentitySimilarityMinScore`（如 0.7）、`VideoShotFaceIdentityCount`（单镜头参与匹配的抽帧数，如 2）。
- 其他：`RemoveSubtitle`（去除素材字幕）、`TaskName`、`TaskType`。
- 返回：`Data.TaskId` 与 `Data.VideoInfos[]`（`VideoId`、`VideoName`、`VideoUrl`、`VideoExtraInfo`），后续步骤依赖这些 Id。

### 时间线生成：AsyncCreateClipsTimeLine

详见 [AsyncCreateClipsTimeLine](../../raw/_short/api-aimiaobi-2023-08-01-asynccreateclipstimeline-2a7e2aa5dfe9623f.md)。

- 必填：`TaskId`（来自上传接口）、`WorkspaceId`。
- 文案控制：`ProcessPrompt`（生成要求，可指定主题、时长、结构）、`CustomContent`（直接指定口播文案）、`AdditionalContent`（素材附加信息）。
- `NoRefVideo`：是否开启模仿能力，默认开启。
- `RecommendAudio`：是否推荐音频。
- `TimelineScene`：`null`/`0` 通用口播，`1` 高光。
- `HighLightConfig`（高光场景）：`HtPrompt`、`HtHighQualityLabel[]`（优选镜头标签）、`HtLowQualityLabel[]`（排除标签，如「画面昏暗」「字幕画面」）、`HtMinTimeLength` / `HtMaxTimeLength`（成片时长区间，秒）、`HtSingleShotLen`（单镜头长度）、`HtAnalyzeRhythm`（节奏分析）。

### 时间线编辑：AsyncEditTimeline

详见 [AsyncEditTimeline - 编辑剪辑口播时间线](../../raw/_short/api-aimiaobi-2023-08-01-asyncedittimeline-420f22884628bd96.md)。

- 必填：`TaskId`、`WorkspaceId`、`Timelines[]`。
- `Timelines[].TimelineId`：新增时间线可为空；`Timelines[].Clips[]` 为片段数组。
- 片段字段：`ClipId`（新增可空）、`VideoId`、`VideoName`、`ContentInner`（口播分段文案）、`InEx` / `OutEx`（片段起止时间）。
- `AutoClips`：是否开启自动调整能力。
- 返回 `Data.TaskId` 与 `Data.Message`（建议信息）。

### 成片合成：AsyncCreateClipsTask

详见 [AsyncCreateClipsTask](../../raw/_short/api-aimiaobi-2023-08-01-asynccreateclipstask-f0727c5910f93f6f.md)。

- 必填：`TaskId`、`WorkspaceId`。
- 口播：`VoiceStyle`（如 温柔女声、新闻男声、激昂解说、磁性男声等）、`VoiceVolume`（0~10，默认 5）、`CloseVoice`；自定义音轨 `CustomVoiceUrl` + `CustomVoiceVolume`；CosyVoice 音色 `CustomVoiceStyle`（如 `longxian_normal`）配合 `CosyVoiceAppKey`、`CosyVoiceToken`。
- 音乐：`MusicStyle`（浪漫/美食/国风/轻快/动感/舒缓/搞怪/时尚）、`MusicUrl`、`MusicVolume`（0~10，默认 5）、`CloseMusic`。
- 字幕：`SubtitleFontSize`（默认 120）、`CloseSubtitle`；`Alignment`（TopLeft/CenterCenter/BottomRight 等九宫格，或 Left/Center/Right 文本对齐）、`AdaptMode`（`AutoWrap` / `AutoScale` / `AutoWrapAtSpaces`）、`TextWidth`（0<x≤1 为相对视频宽度，>1 为绝对像素）。
- 画布：`Width`、`Height`（示例 1080×1920，竖屏）。
- 花字 `ColorWords[]`：`Content`、`TimelineIn`/`TimelineOut`（秒）、`X`/`Y`（相对坐标，如 0.2/0.5）、`FontSize`（默认 120）、`EffectColorStyle`（如 `CS0002-000007`，参考智能媒体服务花字效果示例）。
- 贴纸 `Stickers[]`：`Url`（公网 gif）、`TimelineIn`、`Duration`（秒）、`X`/`Y`（像素）、`Width`/`Height`、`DyncFrames`（gif 动态帧数）。
- 片头片尾：`OpeningCreditsUrl`、`ClosingCreditsUrl`。
- `HighDefSourceVideos[]`：高清源视频（`VideoId`/`VideoName`/`VideoUrl`），用于替换低清理解素材出片。

### 状态查询与列表

- [GetAutoClipsTaskInfo](../../raw/_short/api-aimiaobi-2023-08-01-getautoclipstaskinfo-a6fc5ba7dfd32888.md)：入参 `TaskId`、`WorkspaceId` 必填，`ShowResourceInfo`、`ShowAnalysisResults` 控制是否返回素材列表与视频理解结果。返回 `Step`（当前阶段）、`Status`、`Content`（全量口播）、`Timelines[]`（含 `Clips[]`）、音频/字幕/花字/贴纸配置、`OutputVideoUrl`（成片地址）、`OutputVideoFileKey`（`oss://...`）、`MediaCloudTimeline`（视频云格式 timeline）、`ErrorMessage`，以及 `AnalysisResults[].LensInfos[]`（镜头 `StartTime`/`EndTime` 的时/分/秒/毫秒 + `AnalysisContent`）。
- `Status` 取值：`0` 待执行、`1` 执行中、`2` 执行成功、`3` 暂停、`4` 执行失败-可重试、`5` 执行失败-不可重试、`6` 任务取消。
- [ListAutoClipsTask](../../raw/_short/api-aimiaobi-2023-08-01-listautoclipstask-3fc611032bbe6624.md)：按 `TaskName`、`TaskType`、`TaskStatus`、`CreateTimeStart`/`CreateTimeEnd`（`yyyy-MM-dd HH:mm:ss`）过滤，分页用 `Current` + `Size`（默认 10），返回 `Total` 与 `Data[]`（`TaskId`、`TaskName`、`TaskType`、`TaskStatus`、`TaskStep`）。`TaskStep` 枚举为 `upload` / `clips` / `generate`。
- [GetClipsBuildInResource](../../raw/_short/api-aimiaobi-2023-08-01-getclipsbuildinresource-d1ab0d82b9ba11de.md)：`ResourceType` 为 `0` 音色、`1` 背景音，返回 `Data.ResourceList[]`（字符串数组，如「轻快」）。可用于校验 `VoiceStyle` / `MusicStyle` 取值。

## 使用方式

典型调用链（全部为异步接口，返回的 `TaskId` 在各步骤间复用）：

1. `AsyncUploadVideo` 提交素材 URL → 得到 `TaskId` 与各素材 `VideoId`。
2. 轮询 `GetAutoClipsTaskInfo`（可带 `ShowAnalysisResults=true`）直到素材理解完成。
3. `AsyncCreateClipsTimeLine` 传 `TaskId` + `ProcessPrompt`（或 `CustomContent`）生成口播与时间线；高光场景设置 `TimelineScene=1` 与 `HighLightConfig`。
4. 轮询 `GetAutoClipsTaskInfo` 拿到 `Timelines`，如需人工调整，用 `AsyncEditTimeline` 提交修改后的 `Timelines`（片段用 `VideoId` + `InEx`/`OutEx` + `ContentInner`）。
5. `AsyncCreateClipsTask` 设置音色、音乐、字幕、花字、贴纸、分辨率等并提交合成。
6. 轮询 `GetAutoClipsTaskInfo`，`Status=2` 时读取 `OutputVideoUrl` / `OutputVideoFileKey`；`Status=4` 可重试，`5` 不可重试，失败原因见 `ErrorMessage`。

统一响应结构：`RequestId`、`Code`、`Data`、`HttpStatusCode`、`Message`、`Success`。判断成功建议以 `Success` / `HttpStatusCode` 为准。

## 限制和注意事项

- **素材不转存**：`AsyncUploadVideo` 只做视频理解与分析，不转存文件，必须保证 `VideoUrl` 在整个任务执行期间公网可访问（含后续合成阶段）。
- **权限**：所有接口在 `WorkspaceId` 赋值错误时统一返回 `403 NoPermission`（`You are not authorized to perform this action.`）。写操作需授予对应 `aimiaobi:*` Action，资源类型为「全部资源 `*`」，不支持资源级授权。
- **时间字段单位以文档为准但存在歧义**：`InEx`/`OutEx` 文档标注为「毫秒」，示例值却是 `0.45`、`3.66` 这类秒级小数，接入前建议实测确认量纲。

> **注意**：`In` / `Out`（秒）在 [AsyncEditTimeline - 编辑剪辑口播时间线](../../raw/_short/api-aimiaobi-2023-08-01-asyncedittimeline-420f22884628bd96.md) 与 GetAutoClipsTaskInfo 中已标注「已经废弃」，新接入请只用 `InEx` / `OutEx`；但 AsyncEditTimeline 的参数表在标注废弃的同时仍写着「不可为空」，两处描述互相矛盾，建议以实际接口校验为准（必要时同时传 `In`/`Out` 兼容）。

> **注意**：AsyncEditTimeline 中 `VideoId`、`VideoName`、`ContentInner` 的「必填」列为「否」，但描述明确写「不可为空」；`Clips` 数组元素同样标为「否」。实际应视为必填，否则片段无法定位素材。

> **注意**：`WorkspaceId` 在 AsyncUploadVideo / AsyncCreateClipsTimeLine / AsyncEditTimeline / AsyncCreateClipsTask / GetAutoClipsTaskInfo 中为必填，而在 GetClipsBuildInResource 与 ListAutoClipsTask 中标为可选。为避免跨空间数据不可见或 403，建议所有接口都显式传入。

> **注意**：`ListAutoClipsTask` 的 `Skip`、`MaxResults`、`NextToken` 入参及 `MaxResults`、`NextToken`、`TotalCount` 出参均已废弃，分页请使用 `Current` / `Size` / `Total`，不要沿用 token 式分页逻辑。

> **注意**：`Code` 字段在不同文档中示例不一致（多数为 `successful`，ListAutoClipsTask 为 `success`，且其 `Message` 示例为 `successful`）。不要用字符串等值判断业务成功，应以 `Success` 布尔值为准。

> **注意**：`AsyncCreateClipsTimeLine` 的 `HtSingleShotLen` 类型标为 integer，但示例值为 `1.5`；`NoRefVideo` 字面为「无参考视频」，描述却是「是否开启模仿能力，默认开启」，语义与命名相反，取值前建议先小样本验证。

- GetClipsBuildInResource 与 ListAutoClipsTask 文档「暂无授权信息透出」，若使用 RAM 子账号调用失败，需按错误中心补充授权或改用主账号验证。
- 花字坐标 `X`/`Y` 为相对比例（0~1），贴纸 `X`/`Y`/`Width`/`Height` 为像素，两者坐标系不同，混用会导致位置异常。
- 更多错误码见 AiMiaoBi 2023-08-01 错误中心；各接口的字段增删以官方「变更历史」为准。

## 来源文档

- [妙笔-视频混剪](../../raw/_short/api-aimiaobi-2023-08-01-dir-wonderful-pen-video--6db0e24732c77c0f.md) · [官网](https://help.aliyun.com/zh/model-studio/api-aimiaobi-2023-08-01-dir-wonderful-pen-video-mixed-cut)
- [GetClipsBuildInResource](../../raw/_short/api-aimiaobi-2023-08-01-getclipsbuildinresource-d1ab0d82b9ba11de.md) · [官网](https://help.aliyun.com/zh/model-studio/api-aimiaobi-2023-08-01-getclipsbuildinresource)
- [AsyncCreateClipsTimeLine](../../raw/_short/api-aimiaobi-2023-08-01-asynccreateclipstimeline-2a7e2aa5dfe9623f.md) · [官网](https://help.aliyun.com/zh/model-studio/api-aimiaobi-2023-08-01-asynccreateclipstimeline)
- [AsyncEditTimeline - 编辑剪辑口播时间线](../../raw/_short/api-aimiaobi-2023-08-01-asyncedittimeline-420f22884628bd96.md) · [官网](https://help.aliyun.com/zh/model-studio/api-aimiaobi-2023-08-01-asyncedittimeline)
- [AsyncUploadVideo](../../raw/_short/api-aimiaobi-2023-08-01-asyncuploadvideo-9f3f37ee9ab819ca.md) · [官网](https://help.aliyun.com/zh/model-studio/api-aimiaobi-2023-08-01-asyncuploadvideo)
- [GetAutoClipsTaskInfo](../../raw/_short/api-aimiaobi-2023-08-01-getautoclipstaskinfo-a6fc5ba7dfd32888.md) · [官网](https://help.aliyun.com/zh/model-studio/api-aimiaobi-2023-08-01-getautoclipstaskinfo)
- [AsyncCreateClipsTask](../../raw/_short/api-aimiaobi-2023-08-01-asynccreateclipstask-f0727c5910f93f6f.md) · [官网](https://help.aliyun.com/zh/model-studio/api-aimiaobi-2023-08-01-asynccreateclipstask)
- [ListAutoClipsTask](../../raw/_short/api-aimiaobi-2023-08-01-listautoclipstask-3fc611032bbe6624.md) · [官网](https://help.aliyun.com/zh/model-studio/api-aimiaobi-2023-08-01-listautoclipstask)


