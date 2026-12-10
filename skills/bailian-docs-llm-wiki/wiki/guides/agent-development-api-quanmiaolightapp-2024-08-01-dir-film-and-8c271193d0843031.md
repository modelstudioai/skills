# agent development api quanmiaolightapp 2024 08 01 dir film and 8c271193d0843031

本页汇总阿里云百炼「轻应用 - 影视传媒视频理解」（OpenAPI 产品 `QuanMiaoLightApp`，版本 `2024-08-01`）的 API 能力：传入一个可下载的视频 URL，即可完成字幕（ASR）提取、分镜视觉分析（VL）、剧情总结、标题生成、思维导图生成与人物角色识别。接口分为**离线异步**（推荐，`SubmitVideoAnalysisTask` + `GetVideoAnalysisTask`）与**在线同步 SSE**（`RunVideoAnalysis`，不推荐）两条链路，另提供并发配置与任务取消接口。完整接口目录见 [影视传媒视频理解](../../raw/_short/api-quanmiaolightapp-2024-08-01-dir-film-and-tel-f33a395f20cdab57.md)。

## 接口清单

| 接口 | 方法与路径（均含 `/{workspaceId}` 前缀） | 用途 |
| --- | --- | --- |
| SubmitVideoAnalysisTask | `POST /quanmiao/lightapp/videoAnalysis/submitVideoAnalysisTask` | 提交离线异步任务，立即返回 taskId |
| GetVideoAnalysisTask | `GET /quanmiao/lightapp/videoAnalysis/getVideoAnalysisTask` | 查询任务状态与结果（`taskId`） |
| RunVideoAnalysis | `POST /quanmiao/lightapp/runVideoAnalysis` | 在线同步（SSE）执行，全局 1 并发 |
| GetVideoAnalysisConfig | `GET /quanmiao/lightapp/videoAnalysis/getVideoAnalysisConfig` | 读取异步并发数 `asyncConcurrency` |
| UpdateVideoAnalysisConfig | `PUT /quanmiao/lightapp/videoAnalysis/updateVideoAnalysisConfig` | 修改异步并发数 |
| UpdateVideoAnalysisTask | `PUT /quanmiao/lightapp/videoAnalysis/updateVideoAnalysisTask` | 单任务状态变更（仅 `CANCELED`） |
| UpdateVideoAnalysisTasks | `PUT /quanmiao/lightapp/videoAnalysis/updateVideoAnalysisTasks` | 批量取消（`taskIds` 数组 + `taskStatus=CANCELED`） |

所有接口路径参数 `workspaceId`（如 `llm-xxx`）必填；RAM Action 形如 `quanmiaolightapp:SubmitVideoAnalysisTask`，资源类型为「全部资源」，不支持资源级授权。

## 支持的模型与生成任务

**视觉分析（VL）模型** `videoModelId`：`quanmiao-vl-turbo`、`quanmiao-vl-plus`、`quanmiao-vl-max`、`quanmiao-vl-max-thinking`、`Qwen-VL-Post`。

**文本加工模型** `modelId`：`quanmiao-llm-turbo`、`quanmiao-llm-plus`、`quanmiao-llm-max`、`quanmiao-llm-max-thinking`。

**多任务文本加工** `textProcessTasks`（最多 3 个）中的 `modelId` 使用通义千问系列：`qwen-max-latest`、`qwen-max`、`qwen-plus-latest`、`qwen-plus`、`qwen2.5-7b-instruct-1m`。

**生成任务选项** `generateOptions`（数组，依赖任务自动前置执行）：

- `videoAnalysis`：仅做分镜视觉分析，执行完即结束，不跑文本加工；
- `videoGenerate`：文本加工/视频总结（默认），含 `videoAnalysis`；
- `videoTitleGenerate`：标题生成，含 `videoAnalysis` + `videoGenerate`；
- `videoMindMappingGenerate`：思维导图生成，含 `videoAnalysis` + `videoGenerate`；
- `videoRoleRecognition`：角色自动识别。

**内置总结模板** `modelCustomPromptTemplateId`：`PlotDetail`（剧情详解，默认）、`Summary`、`ExtractVideoTag`、`ExplosivePointAnalysis`、`MultiTask`。

## 关键参数

| 参数 | 说明 |
| --- | --- |
| `videoUrl` | 可公网下载的视频地址，**不支持本地上传**；同步接口中若传 `originalSessionId` 可不填 |
| `videoModelCustomPromptTemplate` | VL 阶段自定义 [prompt](prompt.md)，**必须包含 `{videoAsrText}`** |
| `modelCustomPromptTemplate` | 总结阶段自定义 [prompt](prompt.md)，**必须同时包含 `{videoAsrText}` 和 `{videoAnalysisText}`**；优先级高于 `modelCustomPromptTemplateId` |
| `textProcessTasks` | 多任务文本加工列表（≤3）。一旦传入，外层 `modelId` / `modelCustomPromptTemplateId` / `modelCustomPromptTemplate` **全部失效** |
| `videoExtraInfo` | 补充文字素材（简介、摘要、ASR 等），需在 [prompt](prompt.md) 中手动加入 `{videoExtraInfo}` 变量才会生效 |
| `snapshotInterval` | 抽帧间隔（秒），取值 `[1,10]`，建议 `1~3`；优先级高于 `frameSampleMethod.interval` |
| `splitInterval` | 分镜最小间隔（秒），`[1,150]`，默认按视频时长取推荐值 |
| `frameSampleMethod` | `methodName`：`standard`（默认）/`fast`（更低成本）/`userdefined`；`interval`、`pixel`（最大边像素，`300~768`）仅 `userdefined` 生效 |
| `language` | `chinese`（默认）、`english`、`japanese`、`korean`、`french`、`arabic`、`malay`、`thai`、`portuguese`、`spanish`、`indonesian`、`vietnamese`、`chineseEnglishFreely` |
| `videoRoles` | 人物身份列表：`roleName`、`roleInfo`、`urls`（头像）、`isAutoRecognition`、`timeIntervals`（`startTime`/`endTime`） |

**自定义抽帧取值范围**（`userdefined`，以「标准」方式对应值为基准，详见 [RunVideoAnalysis](../../raw/_short/api-quanmiaolightapp-2024-08-01-runvideoanalysis-28068209a0c5c2cf.md)）：

- 最小间隔 = `max(标准间隔 - 0.2, 1)`；最大间隔 = `标准间隔 + 5`
- 最小像素 = `max(标准像素 - 50, 300)`；最大像素 = `标准像素 + 50`
- 标准方式按视频时长分档，取时长最接近的档位，距离相同取较大档位。

## 使用方式

### 推荐：离线异步链路

1. `SubmitVideoAnalysisTask` 提交任务，实时返回，不等待执行结束；
2. 周期调用 `GetVideoAnalysisTask` 轮询 `data.header.event`：`task-finished`（成功）、`task-failed`（失败）、其余 `task-xxx` 为中间态可忽略；
3. 需要中止时用 `UpdateVideoAnalysisTask` / `UpdateVideoAnalysisTasks` 置为 `CANCELED`。

**调度最佳实践**（来自 [SubmitVideoAnalysisTask](../../raw/_short/api-quanmiaolightapp-2024-08-01-submitvideoanaly-ef57ea0fcf15f145.md)）：

- 扩并发扩的是**后台任务执行并发**，不是提交接口并发；
- 提交任务理论串行即可，任务多时 2~3 并发提交足够；
- 任务按提交顺序调度，只需轮询最早未完成的 top n（n = 异步并发数），其余必然处于排队中，轮询无意义。

### 结果读取要点

`GetVideoAnalysisTask` 返回 `data.payload.output` 下的分块结果（详见 [GetVideoAnalysisTask](../../raw/_short/api-quanmiaolightapp-2024-08-01-getvideoanalysis-376a3898e160c0b7.md)）：

- `videoAnalysisResult`：VL 汇总文本 + `usage`（含 `imageTokens`）；
- `videoShotAnalysisResults`：分镜级结果（`startTime`/`endTime` 为**相对毫秒**），内容较大，**建议从 `resultJsonFileUrl` 文件中获取**；
- `videoCaptionResult.videoCaptions`：字幕，含 `speaker`、格式化时间 `startTimeFormat`/`endTimeFormat`；
- `videoGenerateResult`：总结结果；**多任务场景请改读 `videoGenerateResults`**，用 `index`（从 1 开始）区分；`reasonText` 为思考过程；`modelReduce` 标识是否发生模型降级；
- `videoTitleGenerateResult`、`videoMindMappingGenerateResult`（含多级 `childNodes`）。

每块均带 `generateFinished` 标识该子任务是否结束；外层 `code`/`httpStatusCode` 仅代表 HTTP 请求状态，业务成败需看 `header.event` 与 `errorCode`。

### 在线同步（SSE）

`RunVideoAnalysis` 全局仅 1 并发，需保持连接等待结果，SDK 仅支持 Java（异步 SDK）、Python，OpenAPI 门户不支持 SSE 调试。Java 依赖：

```xml
<dependency>
  <groupId>com.aliyun</groupId>
  <artifactId>alibabacloud-quanmiaolightapp20240801</artifactId>
  <version>取最新版本</version>
</dependency>
```

调用 Demo 请在[视频理解控制台](https://bailian.console.aliyun.com/#/app/app-market/quanmiao/video-comprehend)的「API」页签获取。

### 权限配置

- 主账号默认拥有全部 API 权限；子账号默认 `AccessForbid`，需**同时**在 RAM 控制台和百炼控制台授权。
- RAM 侧推荐授予内置策略 `AliyunQuanMiaoLightAppFullAccess`；需访问控制台再加 `AliyunAiMiaoBiFullAccess`。精细化场景可自定义策略，例如 `Action: quanmiaolightapp:RunVideoAnalysis`、`Resource: "*"`。
- 百炼侧在「权限管理-用户管理」中添加该子账号。

### Agent 集成

Agent 可通过 Skill `alibabacloud-bailian-videoanalysis` 直接调用视频理解能力：`https://skills.aliyun.com/skills/alibabacloud-bailian-videoanalysis`。

## 限制与注意事项

- **并发**：异步默认 2 并发，超出部分自动后台排队；可通过 `UpdateVideoAnalysisConfig` 调整，更高并发需联系客服/运营申请。
- **角色识别**：默认最多 16 个人物、每人 1 张图片；放宽限制需联系产研（钉钉群 `116015001424`）。单任务中人物匹配次数过多存在**超时风险**。`isAutoRecognition=true` 时人脸图片来自另一段视频，无法与主视频帧做时间对齐。
- **内容安全**：返回 `header.errorCode = ViolationOfSecurityPolicy` 表示触发安全策略，此时 `videoAnalysisResult` 等业务数据为空，需修改输入内容。
- **模型降级**：使用 `qwen-max` / `qwen-max-latest` 且 prompt 超输入上限时，会自动降级到 `qwen-plus-latest` 以保证信息完整性，可通过 `modelReduce` 判断。
- **取消语义**：`UpdateVideoAnalysisTask(s)` 目前**仅支持取消**，不支持其他状态变更；任务不存在时返回 `code=DataNotExists`、`success=false`（HTTP 仍为 200）。

> **注意**：并发上限在各文档中不一致。[SubmitVideoAnalysisTask](../../raw/_short/api-quanmiaolightapp-2024-08-01-submitvideoanaly-ef57ea0fcf15f145.md) 与 [UpdateVideoAnalysisConfig - 视频理解-更新配置](../../raw/_short/api-quanmiaolightapp-2024-08-01-updatevideoanaly-44a9b5fcf77ca530.md) 标注可调至 **30**（`[2,30]`），而 [GetVideoAnalysisConfig - 视频理解-获取配置](../../raw/_short/api-quanmiaolightapp-2024-08-01-getvideoanalysis-f3d16ffdaca923e2.md) 的返回说明与 `RunVideoAnalysis` 文中仍写 **10**（`[2,10]`），后者应为旧版描述。以更新接口的 `[2,30]` 为准，实际生效值建议用 `GetVideoAnalysisConfig` 回读确认。

> **注意**：`snapshotInterval` 的原文描述「间隔越大模型能提取到的信息越少，耗时越长，成本越高」自相矛盾——抽帧间隔越大帧数越少，通常耗时与成本更低。该字段默认值已是最佳实践，一般无需修改；如需精细控制，优先使用 `frameSampleMethod` 的 `userdefined` 模式（其 interval 受视频时长对应的取值范围约束）。

> **注意**：文本加工模型命名存在两套体系：外层 `modelId` 用 `quanmiao-llm-*`，而 `textProcessTasks[].modelId` 用 `qwen-*`。两者不可混用，且传入 `textProcessTasks` 后外层模型与 prompt 配置全部失效，迁移到多任务时需同步搬迁 prompt。

> **注意**：`RunVideoAnalysis` 权限章节中，控制台配套授权示例写的是 `aimiaobi:GetVideoAnalysisConfig`（AiMiaoBi 产品），与视频理解自身的 `quanmiaolightapp:GetVideoAnalysisConfig` 不同，疑为沿用旧文档。按最小权限原则配置时请以各接口「授权信息」表中的 Action 为准。

> **注意**：文档示例值存在笔误，`GetVideoAnalysisTask` 的 `event` 示例写作 `task-finshed`（正确枚举为 `task-finished`），`modelReduce`（boolean）示例值写作 `qwen-plus-latest`。请以字段类型与枚举定义为准，勿直接照抄示例。

## 来源文档

- [SubmitVideoAnalysisTask](../../raw/_short/api-quanmiaolightapp-2024-08-01-submitvideoanaly-ef57ea0fcf15f145.md) · [官网](https://help.aliyun.com/zh/model-studio/api-quanmiaolightapp-2024-08-01-submitvideoanalysistask)
- [影视传媒视频理解](../../raw/_short/api-quanmiaolightapp-2024-08-01-dir-film-and-tel-f33a395f20cdab57.md) · [官网](https://help.aliyun.com/zh/model-studio/api-quanmiaolightapp-2024-08-01-dir-film-and-television-media-video-understanding)
- [GetVideoAnalysisTask](../../raw/_short/api-quanmiaolightapp-2024-08-01-getvideoanalysis-376a3898e160c0b7.md) · [官网](https://help.aliyun.com/zh/model-studio/api-quanmiaolightapp-2024-08-01-getvideoanalysistask)
- [GetVideoAnalysisConfig - 视频理解-获取配置](../../raw/_short/api-quanmiaolightapp-2024-08-01-getvideoanalysis-f3d16ffdaca923e2.md) · [官网](https://help.aliyun.com/zh/model-studio/api-quanmiaolightapp-2024-08-01-getvideoanalysisconfig)
- [UpdateVideoAnalysisConfig - 视频理解-更新配置](../../raw/_short/api-quanmiaolightapp-2024-08-01-updatevideoanaly-44a9b5fcf77ca530.md) · [官网](https://help.aliyun.com/zh/model-studio/api-quanmiaolightapp-2024-08-01-updatevideoanalysisconfig)
- [RunVideoAnalysis](../../raw/_short/api-quanmiaolightapp-2024-08-01-runvideoanalysis-28068209a0c5c2cf.md) · [官网](https://help.aliyun.com/zh/model-studio/api-quanmiaolightapp-2024-08-01-runvideoanalysis)
- [UpdateVideoAnalysisTasks - 视频理解-批量取消任务](../../raw/_short/api-quanmiaolightapp-2024-08-01-updatevideoanaly-c6982c38d7bb314f.md) · [官网](https://help.aliyun.com/zh/model-studio/api-quanmiaolightapp-2024-08-01-updatevideoanalysistasks)
- [UpdateVideoAnalysisTask - 视频理解-修改异步任务状态](../../raw/_short/api-quanmiaolightapp-2024-08-01-updatevideoanaly-7af534ecee14a75d.md) · [官网](https://help.aliyun.com/zh/model-studio/api-quanmiaolightapp-2024-08-01-updatevideoanalysistask)


