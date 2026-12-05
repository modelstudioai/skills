# agent development api aimiaobi 2023 08 01 dir wonderful pen video mixed cut

妙笔视频混剪（AiMiaoBi `2023-08-01`）是一组异步 API，用于把一批公网可访问的视频素材自动理解、分镜、生成口播文案与剪辑时间线，最终合成带口播、字幕、背景音乐、花字和贴纸的成片。整条链路由「上传素材 → 生成 Timeline → （可选）编辑 Timeline → 合成成片」四个阶段组成，每个阶段提交后返回 `TaskId`，需通过轮询任务状态获取结果。本页汇总各接口的职责、关键参数与调用顺序，接口清单见 [妙笔-视频混剪](../../raw/_short/api-aimiaobi-2023-08-01-dir-wonderful-pen-video--6db0e24732c77c0f.md)。

## 接口总览

| 接口 | 作用 | RAM Action / 访问级别 |
| --- | --- | --- |
| `AsyncUploadVideo` | 上传素材并做视频理解、分镜、人脸识别 | `aimiaobi:AsyncUploadVideo` / create |
| `AsyncCreateClipsTimeLine` | 基于素材生成口播文案与剪辑时间线 | `aimiaobi:AsyncCreateClipsTimeLine` / create |
| `AsyncEditTimeline` | 人工修改时间线片段与口播分段 | `aimiaobi:AsyncEditTimeline` / update |
| `AsyncCreateClipsTask` | 按时间线合成成片（配音、音乐、字幕等） | `aimiaobi:AsyncCreateClipsTask` / create |
| `GetAutoClipsTaskInfo` | 查询单个任务的阶段、状态与全部产物 | `aimiaobi:GetAutoClipsTaskInfo` / get |
| `ListAutoClipsTask` | 分页列出任务 | 文档未透出授权信息 |
| `GetClipsBuildInResource` | 获取内置音色 / 背景音资源枚举 | 文档未透出授权信息 |

所有接口均为 `POST`，可在 OpenAPI Explorer 中直接调试并生成 SDK 示例。除 `GetClipsBuildInResource`、`ListAutoClipsTask` 外，`WorkspaceId`（百炼业务空间 Id，形如 `llm-xxxxxxxx`）为必填；权限不足时统一返回 `403 NoPermission`，提示检查 `workspaceId` 赋值。

## 典型调用流程

```text
AsyncUploadVideo        → TaskId（Step=upload）
   ↓ 轮询 GetAutoClipsTaskInfo 直到 Status=2
AsyncCreateClipsTimeLine → 同一 TaskId（Step=clips）
   ↓ 轮询，拿到 Content / Timelines
AsyncEditTimeline（可选，反复调整）
   ↓
AsyncCreateClipsTask     → 同一 TaskId（Step=generate）
   ↓ 轮询，取 OutputVideoUrl / OutputVideoFileKey
```

`TaskId` 在整条链路中复用：`AsyncUploadVideo` 首次创建并返回，后续三个 Async 接口都以它作为必填入参。任务阶段字段 `TaskStep` 取值 `upload` / `clips` / `generate`，与上述三步一一对应，详见 [ListAutoClipsTask](../../raw/_short/api-aimiaobi-2023-08-01-listautoclipstask-3fc611032bbe6624.md)。

### 1. 上传素材：AsyncUploadVideo

核心入参为 `SourceVideos` 数组（`VideoName`、`VideoUrl` 必填），可选 `ReferenceVideo`（参考视频，用于模仿其风格）、`VideoRoles`（角色名 + 人脸图片，用于人物识别）。

关键调优参数：

- `AnlysisPrompt` / `VideoExtraInfo`：引导视频理解的重点与补充描述。
- `SplitInterval`：镜头理解的时间间隔，默认 1。
- `AdaptiveThreshold`：分镜阈值，取值 1~10，默认 3，越小分镜越敏感。
- `FaceIdentitySimilarityMinScore`（如 0.7）、`VideoShotFaceIdentityCount`（单镜头参与匹配的抽帧数，如 2）：控制人脸识别严格度。
- `RemoveSubtitle`：去除素材自带字幕。

> **注意**：该接口只做视频理解与分析，**不会转存文件**。`VideoUrl` 必须在整个任务执行期间保持公网可访问，否则后续阶段会失败。参见 [AsyncUploadVideo](../../raw/_short/api-aimiaobi-2023-08-01-asyncuploadvideo-9f3f37ee9ab819ca.md)。

返回 `Data.TaskId` 与 `Data.VideoInfos[]`（含系统分配的 `VideoId`），后续编辑时间线时需要用到这些 `VideoId`。

### 2. 生成时间线：AsyncCreateClipsTimeLine

用 `ProcessPrompt` 描述成片意图（题材、时长、结构），例如「口播内容是乌镇旅游宣传广告，时长约 1 分钟……」。其他常用参数：

- `CustomContent`：直接指定口播文案，跳过自动生成。
- `AdditionalContent`：素材附加信息，辅助文案生成。
- `NoRefVideo`：是否开启模仿能力（默认开启）。
- `RecommendAudio`：是否推荐音频。
- `TimelineScene`：`null`/`0` 通用口播，`1` 高光剪辑。

选择高光场景（`TimelineScene=1`）时，通过 `HighLightConfig` 精细控制：`HtPrompt`（提取指令）、`HtHighQualityLabel` / `HtLowQualityLabel`（优先/排除的镜头标签，如「演出高潮-近景表情【高优】」「画面昏暗」）、`HtMinTimeLength` / `HtMaxTimeLength`（成片时长区间）、`HtSingleShotLen`（单镜头长度）、`HtAnalyzeRhythm`（节奏分析）。完整参数见 [AsyncCreateClipsTimeLine](../../raw/_short/api-aimiaobi-2023-08-01-asynccreateclipstimeline-2a7e2aa5dfe9623f.md)。

> **注意**：`NoRefVideo` 字面含义为「不使用参考视频」，但原文描述为「是否开启模仿能力，默认开启」，语义与命名相反；接入前建议先用 OpenAPI Explorer 实测确认取值方向。

### 3. 编辑时间线：AsyncEditTimeline

传入 `TaskId` + `Timelines[]`，每条时间线包含 `TimelineId`（新增可空）与 `Clips[]`。单个片段字段：

| 字段 | 说明 |
| --- | --- |
| `ClipId` | 片段 ID，新增可为空 |
| `VideoId` / `VideoName` | 素材标识，不可为空 |
| `ContentInner` | 该片段对应的口播文案分段，不可为空 |
| `InEx` / `OutEx` | 片段起止时间，float |
| `In` / `Out` | 旧版秒级起止时间，**已废弃** |

`AutoClips=true` 可开启自动调整能力，由服务端补齐/校正片段。返回 `Data.TaskId` 与 `Data.Message`（建议信息）。

> **注意**：原文将 `InEx`/`OutEx` 标注为「毫秒」，但示例值为 `0.45`、`3.66`，且被替代的 `In`/`Out` 是秒级整数（0、5）。从数值量级看应为**秒（支持小数）**，文档单位标注疑有误，请以实际返回的 Timeline 数值为准。另外原文多处把「秒」误写为「妙」。

### 4. 合成成片：AsyncCreateClipsTask

在时间线确定后提交合成，参数最多，按用途分组：

- **口播**：`VoiceStyle`（内置音色，如甜美女声、新闻男声、磁性男声等）、`VoiceVolume`（0~10，默认 5）、`CloseVoice`；自定义音轨用 `CustomVoiceUrl` + `CustomVoiceVolume`；使用 CosyVoice 时传 `CustomVoiceStyle`（如 `longxian_normal`）、`CosyVoiceAppKey`、`CosyVoiceToken`。
- **音乐**：`MusicStyle`（浪漫/美食/国风/轻快/动感/舒缓/搞怪/时尚）或 `MusicUrl`，`MusicVolume`（0~10，默认 5）、`CloseMusic`。
- **字幕**：`SubtitleFontSize`（默认 120）、`CloseSubtitle`，以及 `Alignment`（九宫格定位或 Left/Center/Right 文本对齐）、`AdaptMode`（`AutoWrap` / `AutoScale` / `AutoWrapAtSpaces`）、`TextWidth`（≤1 为相对视频宽度比例，>1 为绝对像素）。
- **花字** `ColorWords[]`：`Content`、`TimelineIn`/`TimelineOut`（秒）、`X`/`Y`、`FontSize`（默认 120）、`EffectColorStyle`（样式编码如 `CS0002-000007`，参考智能媒体服务的花字效果示例）。
- **贴纸** `Stickers[]`：`Url`（公网 GIF）、`TimelineIn`、`Duration`、`X`/`Y`、`Width`/`Height`、`DyncFrames`（GIF 动态帧数）。
- **画幅与片头片尾**：`Width`/`Height`（如 1080×1920）、`OpeningCreditsUrl`、`ClosingCreditsUrl`。
- **高清源** `HighDefSourceVideos[]`：`VideoId`/`VideoName`/`VideoUrl`，用于以高清素材替换分析用的低码率版本出片。

详见 [AsyncCreateClipsTask](../../raw/_short/api-aimiaobi-2023-08-01-asynccreateclipstask-f0727c5910f93f6f.md)。

### 5. 查询与列举

`GetAutoClipsTaskInfo` 是唯一的进度与产物出口，必填 `TaskId` + `WorkspaceId`，可选 `ShowResourceInfo`（返回素材信息）、`ShowAnalysisResults`（返回镜头级视频理解结果 `AnalysisResults[].LensInfos[]`，含起止时间与 `AnalysisContent`）。返回体覆盖 `Step`、`Status`、`Content`、`Timelines`、音视频配置、`OutputVideoUrl`、`OutputVideoFileKey`（`oss://...`）、`MediaCloudTimeline`（视频云格式时间线）与 `ErrorMessage`。字段定义见 [GetAutoClipsTaskInfo](../../raw/_short/api-aimiaobi-2023-08-01-getautoclipstaskinfo-a6fc5ba7dfd32888.md)。

`Status` 取值：

| 值 | 含义 | 建议处理 |
| --- | --- | --- |
| 0 | 待执行 | 继续轮询 |
| 1 | 执行中 | 继续轮询 |
| 2 | 执行成功 | 进入下一阶段 / 取产物 |
| 3 | 暂停 | 人工介入 |
| 4 | 执行失败-可重试 | 重新提交当前阶段 |
| 5 | 执行失败-不可重试 | 读 `ErrorMessage`，修正入参后重建任务 |
| 6 | 任务取消 | 结束 |

`ListAutoClipsTask` 支持按 `TaskName`、`TaskType`、`TaskStatus`、`CreateTimeStart`/`CreateTimeEnd` 过滤，分页用 `Current` + `Size`（默认 10），总数读 `Total`。

> **注意**：`ListAutoClipsTask` 中的 `Skip`、`MaxResults`、`NextToken`、`TotalCount` 均已标注废弃，请勿使用游标式分页，统一改用 `Current`/`Size`/`Total`。

### 6. 内置资源：GetClipsBuildInResource

按 `ResourceType` 拉取枚举：`0` = 音色，`1` = 背景音，返回 `Data.ResourceList`（字符串数组，如「轻快」）。可用于在 UI 中渲染可选项，再回填到 `AsyncCreateClipsTask` 的 `VoiceStyle` / `MusicStyle`。参数说明见 [GetClipsBuildInResource](../../raw/_short/api-aimiaobi-2023-08-01-getclipsbuildinresource-d1ab0d82b9ba11de.md)。

## 通用响应结构与错误处理

所有接口返回统一信封：

```json
{
  "RequestId": "1813ceee-7fe5-41b4-87e5-982a4d18cca5",
  "Code": "successful",
  "Data": { "TaskId": "3f7045e099474ba28ceca1b4eb6d6e21" },
  "HttpStatusCode": 200,
  "Message": "success",
  "Success": true
}
```

判定成功请以 `Success` / `HttpStatusCode` 为准。

> **注意**：`Code` 字段在不同接口示例中取值不一致（多数为 `successful`，`ListAutoClipsTask` 为 `success`），不要硬编码字符串比较。此外 `AsyncEditTimeline` 的返回结构中出现了两个 `Message`（`Data.Message` 为建议信息，外层 `Message` 为错误说明），解析时注意层级。

已知错误码：`403 / NoPermission / You are not authorized to perform this action.` —— 检查 `WorkspaceId` 是否正确、RAM 用户是否被授予对应 `aimiaobi:*` Action。其余错误码查阅 AiMiaoBi 2023-08-01 错误中心。

## 限制与注意事项

- **异步语义**：Async* 接口只表示「已受理」，返回的 `TaskId` 不代表完成；必须轮询 `GetAutoClipsTaskInfo` 至 `Status=2` 再进入下一步，建议采用退避轮询而非固定高频请求。
- **素材可用性**：视频、音乐、GIF、片头片尾、自定义音轨均为 URL 引用且不转存，需保证任务全程可访问；建议使用有效期足够长的签名 URL。
- **时间字段**：新代码一律使用 `InEx`/`OutEx`，忽略已废弃的 `In`/`Out`；花字与贴纸的 `TimelineIn`/`TimelineOut`/`Duration` 为秒级整数。
- **坐标系不统一**：花字 `X`/`Y` 示例为 `0.2`/`0.5`（相对比例），贴纸 `X`/`Y` 示例为 `200`（像素），接入时按各自字段示例取值，勿混用。
- **音量范围**：`VoiceVolume`、`MusicVolume` 为 0~10（默认 5），`CustomVoiceVolume` 独立控制；关闭某类音轨请用 `CloseVoice`/`CloseMusic`/`CloseSubtitle` 而非置零音量。
- **分辨率**：`Width`/`Height` 决定输出画幅（竖屏常用 1080×1920），素材画幅与之不符时注意 `Alignment` 与 `AdaptMode` 的配合。
- **文档缺项**：`TimelineScene`、`RecommendAudio`、`CloseSubtitle`、`RemoveSubtitle` 等字段在原文中缺少描述或默认值，`HighLightConfig.HtSingleShotLen` 声明为 integer 但示例为 `1.5`，此类字段建议先小流量验证再上线。

## 来源文档

- [妙笔-视频混剪](../../raw/_short/api-aimiaobi-2023-08-01-dir-wonderful-pen-video--6db0e24732c77c0f.md) · [官网](https://help.aliyun.com/zh/model-studio/api-aimiaobi-2023-08-01-dir-wonderful-pen-video-mixed-cut)
- [GetClipsBuildInResource](../../raw/_short/api-aimiaobi-2023-08-01-getclipsbuildinresource-d1ab0d82b9ba11de.md) · [官网](https://help.aliyun.com/zh/model-studio/api-aimiaobi-2023-08-01-getclipsbuildinresource)
- [AsyncEditTimeline - 编辑剪辑口播时间线](../../raw/_short/api-aimiaobi-2023-08-01-asyncedittimeline-420f22884628bd96.md) · [官网](https://help.aliyun.com/zh/model-studio/api-aimiaobi-2023-08-01-asyncedittimeline)
- [AsyncCreateClipsTimeLine](../../raw/_short/api-aimiaobi-2023-08-01-asynccreateclipstimeline-2a7e2aa5dfe9623f.md) · [官网](https://help.aliyun.com/zh/model-studio/api-aimiaobi-2023-08-01-asynccreateclipstimeline)
- [AsyncCreateClipsTask](../../raw/_short/api-aimiaobi-2023-08-01-asynccreateclipstask-f0727c5910f93f6f.md) · [官网](https://help.aliyun.com/zh/model-studio/api-aimiaobi-2023-08-01-asynccreateclipstask)
- [GetAutoClipsTaskInfo](../../raw/_short/api-aimiaobi-2023-08-01-getautoclipstaskinfo-a6fc5ba7dfd32888.md) · [官网](https://help.aliyun.com/zh/model-studio/api-aimiaobi-2023-08-01-getautoclipstaskinfo)
- [ListAutoClipsTask](../../raw/_short/api-aimiaobi-2023-08-01-listautoclipstask-3fc611032bbe6624.md) · [官网](https://help.aliyun.com/zh/model-studio/api-aimiaobi-2023-08-01-listautoclipstask)
- [AsyncUploadVideo](../../raw/_short/api-aimiaobi-2023-08-01-asyncuploadvideo-9f3f37ee9ab819ca.md) · [官网](https://help.aliyun.com/zh/model-studio/api-aimiaobi-2023-08-01-asyncuploadvideo)


