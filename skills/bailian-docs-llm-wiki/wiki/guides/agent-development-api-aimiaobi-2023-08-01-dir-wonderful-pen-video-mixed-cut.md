# agent development api aimiaobi 2023 08 01 dir wonderful pen video mixed cut

本页汇总百炼平台 AiMiaoBi（妙笔）`2023-08-01` 版本下「视频混剪」目录的 7 个 API，覆盖素材上传与理解、口播时间线生成与编辑、成片合成、任务状态查询与列表管理。整条链路为异步任务模型：先上传素材拿到 `TaskId`，再生成/编辑 timeline，最后触发合成并轮询任务状态获取成片地址。所有接口均为 `POST`，可在 OpenAPI Explorer 中直接调试并生成 SDK 示例。

## 接口总览

按调用顺序组织（完整目录见 [妙笔-视频混剪](../../raw/_short/api-aimiaobi-2023-08-01-dir-wonderful-pen-video--6db0e24732c77c0f.md)）：

| 阶段 | 接口 | 作用 | RAM Action / 访问级别 |
| --- | --- | --- | --- |
| 资源准备 | `GetClipsBuildInResource` | 获取内置音色 / 背景音资源列表 | 暂无授权信息透出 |
| 素材上传 | `AsyncUploadVideo` | 上传剪辑素材并做视频理解、分镜、人物识别 | `aimiaobi:AsyncUploadVideo` / create |
| 时间线生成 | `AsyncCreateClipsTimeLine` | 生成口播文案与剪辑 timeline（支持高光场景） | `aimiaobi:AsyncCreateClipsTimeLine` / create |
| 时间线编辑 | `AsyncEditTimeline` | 手工调整片段起止时间与口播分段 | `aimiaobi:AsyncEditTimeline` / update |
| 成片合成 | `AsyncCreateClipsTask` | 配置音色、音乐、字幕、花字、贴纸并出片 | `aimiaobi:AsyncCreateClipsTask` / create |
| 状态查询 | `GetAutoClipsTaskInfo` | 查询任务步骤、状态、timeline、成片地址 | `aimiaobi:GetAutoClipsTaskInfo` / get |
| 任务列表 | `ListAutoClipsTask` | 分页列出混剪任务 | 暂无授权信息透出 |

> **注意**：`GetClipsBuildInResource` 与 `ListAutoClipsTask` 文档标注"当前 API 暂无授权信息透出"，但两者仍会返回 `403 NoPermission`。使用 RAM 子账号时建议按 `aimiaobi:*` 或对应 Action 显式授权，不要依赖文档中的授权表判断是否需要权限。

## 典型调用流程

```text
AsyncUploadVideo          → TaskId + VideoInfos[].VideoId
        ↓
AsyncCreateClipsTimeLine  → 生成 Content / Timelines（异步）
        ↓
GetAutoClipsTaskInfo      → 轮询 Status，取 Timelines / Clips
        ↓
AsyncEditTimeline（可选） → 修正 InEx / OutEx / ContentInner
        ↓
AsyncCreateClipsTask      → 提交音色、音乐、字幕等出片参数
        ↓
GetAutoClipsTaskInfo      → Status=2 后读取 OutputVideoUrl / MediaCloudTimeline
```

`TaskId` 在整条链路中复用：`AsyncUploadVideo` 返回的 `TaskId` 作为后续所有接口的必填入参。`WorkspaceId`（百炼业务空间 Id，形如 `llm-az2gglkjauwnnhpq`）除 `GetClipsBuildInResource`、`ListAutoClipsTask` 外均为必填，赋值错误会直接返回 `403 NoPermission`。

## 关键参数

### 素材上传：AsyncUploadVideo

详见 [AsyncUploadVideo](../../raw/_short/api-aimiaobi-2023-08-01-asyncuploadvideo-9f3f37ee9ab819ca.md)。

- `SourceVideos[]`（必填）：`VideoName`、`VideoUrl` 必填；`VideoExtraInfo` 补充画面描述，`AnlysisPrompt` 指定视频理解侧重点（如"重点理解视频中的风景信息"）。
- `ReferenceVideo`：参考视频，用于风格模仿，配合 `AsyncCreateClipsTimeLine` 的 `NoRefVideo` 使用。
- `SplitInterval`：镜头理解时间间隔，默认 1。
- `AdaptiveThreshold`：分镜阈值，取值 1~10，默认 3.0，**越小分镜越敏感**。
- `VideoRoles[]`：角色人脸信息，含 `RoleName`、`RoleInfo`、`RoleUrls[]`（`RoleFileName` / `RoleFileUrl`）。配套 `FaceIdentitySimilarityMinScore`（相似度阈值，示例 0.7）、`VideoShotFaceIdentityCount`（单镜头参与匹配的抽帧数，示例 2）。
- `RemoveSubtitle`：去除素材原字幕。
- `TaskName` / `TaskType`：自定义任务标识，可用于 `ListAutoClipsTask` 过滤。

> **注意**：该接口**只做视频理解与分析，不转存文件**。`VideoUrl` 必须在整个任务执行期间保持公网可访问，临时签名 URL 过期会导致任务失败。

### 时间线生成：AsyncCreateClipsTimeLine

详见 [AsyncCreateClipsTimeLine](../../raw/_short/api-aimiaobi-2023-08-01-asynccreateclipstimeline-2a7e2aa5dfe9623f.md)。

- `ProcessPrompt`：口播生成指令，可写明主题、时长、结构（开头/中段/结尾）。
- `CustomContent`：直接指定口播文案，绕过自动生成。
- `AdditionalContent`：素材附加信息，辅助文案生成。
- `NoRefVideo`：是否开启模仿能力，文档标注"默认开启"。
- `TimelineScene`：`null` / `0` = 通用口播，`1` = 高光。
- `HighLightConfig`（高光场景专用）：
  - `HtPrompt`：高光提取指令；
  - `HtHighQualityLabel[]` / `HtLowQualityLabel[]`：优质 / 劣质镜头标签，如"演出高潮-近景表情【高优】"、"画面昏暗"；
  - `HtMinTimeLength` / `HtMaxTimeLength`：成片时长区间（示例 10 / 20）；
  - `HtSingleShotLen`：单镜头长度（示例 1.5）；
  - `HtAnalyzeRhythm`：是否分析节奏。

> **注意**：`NoRefVideo` 字面语义为"无参考视频"，但描述写作"是否开启模仿能力，默认开启"，语义与字段名相反；`HtSingleShotLen` 声明为 `integer` 而示例值为 `1.5`。这两处建议以实际接口返回为准，联调时先小样本验证。

### 时间线编辑：AsyncEditTimeline

详见 [AsyncEditTimeline - 编辑剪辑口播时间线](../../raw/_short/api-aimiaobi-2023-08-01-asyncedittimeline-420f22884628bd96.md)。

请求体核心是 `Timelines[] → Clips[]`：

| 字段 | 说明 |
| --- | --- |
| `TimelineId` | 时间线 Id，新增可为空 |
| `ClipId` | 片段 Id，新增可为空 |
| `VideoId` / `VideoName` | 不可为空，取自 `AsyncUploadVideo` 返回的 `VideoInfos` |
| `ContentInner` | 口播文案分段，不可为空 |
| `InEx` / `OutEx` | 片段起止时间，float，示例 0.45 / 3.66 |
| `In` / `Out` | **已废弃**的秒级字段 |
| `AutoClips` | 是否开启自动调整能力，默认 false |

> **注意**：`In` / `Out` 在文档中明确标注"已经废弃"，新接入请统一使用 `InEx` / `OutEx`。另外这两个字段描述写的是"毫秒"，但示例值 `0.45` / `3.66` 与 `GetAutoClipsTaskInfo` 中的 `0.33` / `3.45` 更像秒级小数，单位存在歧义，务必以实际返回值原样回传，避免自行换算。

### 成片合成：AsyncCreateClipsTask

详见 [AsyncCreateClipsTask](../../raw/_short/api-aimiaobi-2023-08-01-asynccreateclipstask-f0727c5910f93f6f.md)。

**音频**
- `VoiceStyle`：内置音色，枚举包括 甜美女声、标准女声、温柔女声、资讯女声、新闻女声、萝莉女声、磁性男声、舌尖男声、新闻男声、广告男声、激昂解说、悬疑解说 等。
- `MusicStyle`：推荐音乐类型，枚举 浪漫 / 美食 / 国风 / 轻快 / 动感 / 舒缓 / 搞怪 / 时尚；也可用 `MusicUrl` 直接指定背景音乐。
- `VoiceVolume` / `MusicVolume`：0~10，默认 5。
- `CustomVoiceUrl` + `CustomVoiceVolume`：自定义声道文件及其音量。
- `CustomVoiceStyle` + `CosyVoiceAppKey` + `CosyVoiceToken`：接入 CosyVoice 音色（如 `longxian_normal`），需提供对应 appkey/token。
- `CloseVoice` / `CloseMusic` / `CloseSubtitle`：分别关闭口播、背景音乐、字幕。

**画面与文字**
- `Width` / `Height`：输出分辨率，示例 1080 × 1920（竖屏）。
- `SubtitleFontSize`：默认 120。
- `Alignment`：九宫格定位（`TopLeft` … `BottomRight`）或文本对齐（`Left` / `Center` / `Right`），不同对齐方式下 X、Y 的参考锚点不同。
- `AdaptMode`：`AutoWrap`（自动换行）/ `AutoScale`（自动缩放）/ `AutoWrapAtSpaces`（仅空格处换行，适合纯英文）。
- `TextWidth`：文本框宽度，`(0,1]` 表示相对视频宽度比例，`>1` 表示绝对像素；不填按视频宽度处理。
- `ColorWords[]`：花字，含 `Content`、`TimelineIn` / `TimelineOut`（秒）、`X` / `Y`、`FontSize`（默认 120）、`EffectColorStyle`（如 `CS0002-000007`，样式码参见智能媒体服务花字效果示例）。
- `Stickers[]`：GIF 贴纸，含 `Url`、`TimelineIn`、`Duration`、`X` / `Y`、`Width` / `Height`、`DyncFrames`（动态帧数）。
- `OpeningCreditsUrl` / `ClosingCreditsUrl`：片头、片尾视频地址。
- `HighDefSourceVideos[]`：高清源视频替换列表（`VideoId` / `VideoName` / `VideoUrl`），用于低清理解、高清出片。

### 内置资源：GetClipsBuildInResource

`ResourceType`：`0` = 音色，`1` = 背景音；返回 `Data.ResourceList`（字符串数组）。用于在调用 `AsyncCreateClipsTask` 前校验 `VoiceStyle` / `MusicStyle` 取值是否可用。

> **注意**：该接口示例中 `ResourceType=0`（音色）却返回 `["轻快"]`（属于 `MusicStyle` 音乐风格枚举），示例数据与字段语义不一致，请以线上实际返回为准。

### 任务查询与列表

[GetAutoClipsTaskInfo](../../raw/_short/api-aimiaobi-2023-08-01-getautoclipstaskinfo-a6fc5ba7dfd32888.md) 是整条链路的状态中枢：

- 入参：`TaskId`、`WorkspaceId` 必填；`ShowResourceInfo`（返回素材信息）、`ShowAnalysisResults`（返回视频理解结果）默认 false，按需开启以减小响应体。
- `Step`：当前阶段，取值 `upload` / `clips` / `generate`。
- `Status`：`0` 待执行、`1` 执行中、`2` 执行成功、`3` 暂停、`4` 执行失败-可重试、`5` 执行失败-不可重试、`6` 任务取消。
- 产物：`OutputVideoUrl`（成片地址）、`OutputVideoFileKey`（`oss://...`）、`MediaCloudTimeline`（视频云格式 timeline，可对接 IMS 二次编辑）。
- 明细：`Content`（全量口播）、`Timelines[].Clips[]`、`ColorWords[]`、`Stickers[]`、`SourceVideos[]`、`ReferenceVideo`、`AnalysisResults[].LensInfos[]`（含 `StartTime` / `EndTime` 的 Hour/Minute/Second/MillSecond 结构与 `AnalysisContent`）。
- 失败时读取 `ErrorMessage`；`Status=4` 可重试，`5` 需重新建任务。

[ListAutoClipsTask](../../raw/_short/api-aimiaobi-2023-08-01-listautoclipstask-3fc611032bbe6624.md) 支持按 `TaskName`、`TaskType`、`TaskStatus`、`CreateTimeStart` / `CreateTimeEnd`（格式 `2023-02-19 07:28:11`）过滤，分页用 `Current` + `Size`（默认 10），返回 `Total` 与各任务的 `TaskId` / `TaskStep`。

> **注意**：`ListAutoClipsTask` 的 `Skip`、`MaxResults`、`NextToken` 以及返回中的 `MaxResults`、`NextToken`、`TotalCount` 均已标注废弃，分页请使用 `Current` / `Size` / `Total`，不要沿用游标式分页逻辑。

## 使用方式

1. **鉴权**：使用阿里云 AK/SK 按 AiMiaoBi `2023-08-01` 签名，或直接用官方 SDK；OpenAPI Explorer 可免签名调试并导出示例代码。
2. **准备 WorkspaceId**：从百炼控制台获取业务空间 Id，全链路保持一致。
3. **保证素材可达**：所有 `VideoUrl`、`RoleFileUrl`、`MusicUrl`、`Stickers[].Url`、片头片尾地址均需公网可访问且在任务生命周期内有效。
4. **异步轮询**：`AsyncUploadVideo`、`AsyncCreateClipsTimeLine`、`AsyncEditTimeline`、`AsyncCreateClipsTask` 均只返回 `TaskId`，实际结果通过 `GetAutoClipsTaskInfo` 轮询 `Status` 获取，建议带退避的轮询而非固定高频请求。
5. **统一响应结构**：`RequestId`、`Code`、`HttpStatusCode`、`Message`、`Success`、`Data`。判断成功以 `Success=true` 为准。

> **注意**：`Code` 字段在不同接口示例中取值不一致——多数接口为 `successful`，而 `ListAutoClipsTask` 返回 `Code: "success"` / `Message: "successful"`。**不要用字符串 equality 判断 `Code == "successful"`**，应以 `Success` 布尔值或 `HttpStatusCode` 判定。

## 限制与注意事项

- **不做文件转存**：素材、音乐、贴纸、片头片尾均由调用方托管，链接失效即任务失败。
- **废弃字段清单**：`Clips[].In` / `Clips[].Out`（秒级）、`ListAutoClipsTask` 的 `Skip` / `MaxResults` / `NextToken` / `TotalCount`。
- **单位歧义**：`InEx` / `OutEx` 文档写"毫秒"但示例为小数秒；`Stickers[].TimelineIn` 描述中出现"妙"（秒）的错别字。跨接口传递时间值时保持原样，不要自行乘除 1000。
- **权限**：所有接口统一可能返回 `403 NoPermission`，提示"请检查 workspaceId 的赋值"；排查顺序为 WorkspaceId 是否正确 → RAM 是否授予对应 `aimiaobi:*` Action → 空间与账号是否匹配。
- **高光场景**：`TimelineScene=1` 时才会生效 `HighLightConfig`，通用口播场景传入该对象无意义。
- **CosyVoice**：使用

## 来源文档

- [GetClipsBuildInResource](../../raw/_short/api-aimiaobi-2023-08-01-getclipsbuildinresource-d1ab0d82b9ba11de.md) · [官网](https://help.aliyun.com/zh/model-studio/api-aimiaobi-2023-08-01-getclipsbuildinresource)
- [妙笔-视频混剪](../../raw/_short/api-aimiaobi-2023-08-01-dir-wonderful-pen-video--6db0e24732c77c0f.md) · [官网](https://help.aliyun.com/zh/model-studio/api-aimiaobi-2023-08-01-dir-wonderful-pen-video-mixed-cut)
- [AsyncCreateClipsTimeLine](../../raw/_short/api-aimiaobi-2023-08-01-asynccreateclipstimeline-2a7e2aa5dfe9623f.md) · [官网](https://help.aliyun.com/zh/model-studio/api-aimiaobi-2023-08-01-asynccreateclipstimeline)
- [AsyncEditTimeline - 编辑剪辑口播时间线](../../raw/_short/api-aimiaobi-2023-08-01-asyncedittimeline-420f22884628bd96.md) · [官网](https://help.aliyun.com/zh/model-studio/api-aimiaobi-2023-08-01-asyncedittimeline)
- [AsyncUploadVideo](../../raw/_short/api-aimiaobi-2023-08-01-asyncuploadvideo-9f3f37ee9ab819ca.md) · [官网](https://help.aliyun.com/zh/model-studio/api-aimiaobi-2023-08-01-asyncuploadvideo)
- [GetAutoClipsTaskInfo](../../raw/_short/api-aimiaobi-2023-08-01-getautoclipstaskinfo-a6fc5ba7dfd32888.md) · [官网](https://help.aliyun.com/zh/model-studio/api-aimiaobi-2023-08-01-getautoclipstaskinfo)
- [AsyncCreateClipsTask](../../raw/_short/api-aimiaobi-2023-08-01-asynccreateclipstask-f0727c5910f93f6f.md) · [官网](https://help.aliyun.com/zh/model-studio/api-aimiaobi-2023-08-01-asynccreateclipstask)
- [ListAutoClipsTask](../../raw/_short/api-aimiaobi-2023-08-01-listautoclipstask-3fc611032bbe6624.md) · [官网](https://help.aliyun.com/zh/model-studio/api-aimiaobi-2023-08-01-listautoclipstask)


