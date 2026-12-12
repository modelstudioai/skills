# agent development api quanmiaolightapp 2024 08 01 dir film and 8c271193d0843031

本页汇总百炼轻应用「影视传媒视频理解」（产品码 `QuanMiaoLightApp`，API 版本 `2024-08-01`）的接口族用法：传入一个可下载的视频 URL，即可完成字幕（ASR）提取、分镜视觉分析（VL）、剧情总结、标题生成、思维导图生成与角色识别。接口分为**离线异步**（推荐）与**在线同步 SSE**（不推荐）两条链路，另提供并发配置与任务取消接口。完整接口清单见 [影视传媒视频理解](../../raw/_short/api-quanmiaolightapp-2024-08-01-dir-film-and-tel-f33a395f20cdab57.md)。

## 接口总览

| 接口 | 方法与路径 | 用途 |
| --- | --- | --- |
| SubmitVideoAnalysisTask | `POST /{workspaceId}/quanmiao/lightapp/videoAnalysis/submitVideoAnalysisTask` | 提交离线异步任务，立即返回 taskId |
| GetVideoAnalysisTask | `GET /{workspaceId}/quanmiao/lightapp/videoAnalysis/getVideoAnalysisTask` | 按 taskId 查询任务状态与结果 |
| RunVideoAnalysis | `POST /{workspaceId}/quanmiao/lightapp/runVideoAnalysis` | 在线同步（SSE）执行，需保持连接 |
| GetVideoAnalysisConfig | `GET /{workspaceId}/quanmiao/lightapp/videoAnalysis/getVideoAnalysisConfig` | 查询异步并发配置 |
| UpdateVideoAnalysisConfig | `PUT /{workspaceId}/quanmiao/lightapp/videoAnalysis/updateVideoAnalysisConfig` | 修改异步并发数 `asyncConcurrency` |
| UpdateVideoAnalysisTask | `PUT /{workspaceId}/quanmiao/lightapp/videoAnalysis/updateVideoAnalysisTask` | 单任务状态变更（仅 `CANCELED`） |
| UpdateVideoAnalysisTasks | `PUT /{workspaceId}/quanmiao/lightapp/videoAnalysis/updateVideoAnalysisTasks` | 批量取消（`taskIds` 数组） |

所有接口的路径参数 `workspaceId`（形如 `llm-xxx`）为必填，RAM Action 前缀统一为 `quanmiaolightapp:`，资源类型为「全部资源」（不支持资源级授权）。

## 支持的模型

- **视觉分析（`videoModelId`）**：`quanmiao-vl-turbo`、`quanmiao-vl-plus`、`quanmiao-vl-max`、`quanmiao-vl-max-thinking`、`Qwen-VL-Post`。
- **文本加工（`modelId`，单任务）**：`quanmiao-llm-turbo`、`quanmiao-llm-plus`、`quanmiao-llm-max`、`quanmiao-llm-max-thinking`。
- **文本加工（`textProcessTasks[].modelId`，多任务）**：`qwen-max-latest`、`qwen-max`、`qwen-plus-latest`、`qwen-plus`、`qwen2.5-7b-instruct-1m`，最多 3 个任务。

> **注意**：单任务 `modelId` 与多任务 `textProcessTasks[].modelId` 的可选模型列表并不相同（前者为 `quanmiao-llm-*` 系列，后者为 `qwen-*` 系列）。一旦传入 `textProcessTasks`，顶层 `modelId`、`modelCustomPromptTemplateId`、`modelCustomPromptTemplate` 全部失效，结果需从 `videoGenerateResults` 数组读取而非 `videoGenerateResult`。详见 [SubmitVideoAnalysisTask](../../raw/_short/api-quanmiaolightapp-2024-08-01-submitvideoanaly-ef57ea0fcf15f145.md)。

## 关键参数

### 生成任务选项 generateOptions

数组，被包含的任务会自动前置执行：

| 取值 | 含义与依赖 |
| --- | --- |
| `videoAnalysis` | 仅做 VL 视觉分析，执行完即结束，不跑文本加工 |
| `videoGenerate` | 文本加工/视频总结（默认），含 `videoAnalysis` |
| `videoTitleGenerate` | 标题生成，含 `videoAnalysis` + `videoGenerate` |
| `videoMindMappingGenerate` | 思维导图生成，含 `videoAnalysis` + `videoGenerate` |
| `videoRoleRecognition` | 角色自动识别 |

### Prompt 模板

- `videoModelCustomPromptTemplate`（VL 阶段）：**必须包含 `{videoAsrText}`**。
- `modelCustomPromptTemplate`（总结阶段）：**必须同时包含 `{videoAsrText}` 和 `{videoAnalysisText}`**。
- `modelCustomPromptTemplateId`：内置模板 `PlotDetail`（剧情详解，默认）、`Summary`（内容概述）、`ExtractVideoTag`（提取标签）、`ExplosivePointAnalysis`（爆点分析）、`MultiTask`（多类任务）。自定义模板优先级高于模板 ID。
- `videoExtraInfo`：补充文字素材（简介、摘要、ASR 等），需在模板中手动加入 `{videoExtraInfo}` 变量才会生效。

### 抽帧与分镜

- `frameSampleMethod.methodName`：`standard`（默认）、`fast`（更快/更低成本）、`userdefined`（自定义）。
- `userdefined` 下需传 `interval`（秒）与 `pixel`（每帧最大边像素，300~768）。取值范围随视频时长动态计算（以 standard 档位为基准）：
  - 最小间隔 = `max(标准间隔 - 0.2, 1)`；最大间隔 = `标准间隔 + 5`
  - 最小像素 = `max(标准像素 - 50, 300)`；最大像素 = `标准像素 + 50`
- `snapshotInterval`：顶层抽帧间隔，取值 [1, 10]，**优先级高于 `frameSampleMethod.interval`**；一般无需修改，如需调整建议 1~3 秒。
- `splitInterval`：分镜最小间隔，单位秒，[1, 150]，默认按视频长度取推荐值。
- `language`：`chinese`（默认）、`english`、`japanese`、`korean`、`french`、`arabic`、`malay`、`thai`、`portuguese`、`spanish`、`indonesian`、`vietnamese`、`chineseEnglishFreely`。

> **注意**：[SubmitVideoAnalysisTask](../../raw/_short/api-quanmiaolightapp-2024-08-01-submitvideoanaly-ef57ea0fcf15f145.md) 中 `snapshotInterval` 的描述为「间隔越大模型能提取到的信息越少，耗时越长，成本越高」，与抽帧常识（间隔越大帧数越少、成本越低）不一致，疑为文档笔误；调参时请以控制台「效果调试 > 高级功能 > 抽帧方式」的推荐范围与实测为准。

### 角色识别 videoRoles

每个元素包含 `roleName`、`roleInfo`、`urls`（头像地址数组）、`isAutoRecognition`、`timeIntervals`（`startTime`/`endTime` 出场时间段）。

- 默认可识别 **16 个人物，每个角色 1 张图片**；需放宽可加钉钉群 `116015001424` 联系产研。
- `isAutoRecognition=true` 表示人脸图片来自另一段视频，此时人脸时间无法与目标视频帧时间对齐。
- 单个任务中做过多角色匹配存在**超时风险**。

## 使用方式

### 推荐链路：异步提交 + 轮询

1. `SubmitVideoAnalysisTask` 提交，拿到 `taskId`（接口立即返回，不等待执行）。
2. 周期性调用 `GetVideoAnalysisTask` 查询，直到 `data.header.event` 为 `task-finished` 或 `task-failed`；`task-xxx` 为中间态可忽略。
3. 需要中止时用 `UpdateVideoAnalysisTask`（单个）或 `UpdateVideoAnalysisTasks`（批量），`taskStatus=CANCELED`。

**调度最佳实践**（来自 SubmitVideoAnalysisTask 接口说明）：

- 扩并发扩的是**后台异步任务运行并发**，不是提交接口的调用并发。
- 提交任务理论上串行即可，任务多时 2~3 并发提交足够。
- 任务按提交顺序调度，只需轮询最早未完成的 top n（n = 异步并发数），其余任务只会是排队中，轮询无意义。

### 在线同步链路（不推荐）

`RunVideoAnalysis` 为 SSE 流式接口，**全局仅 1 并发**，需保持连接等待结果；SDK 仅支持 Java（异步 SDK）与 Python，OpenAPI 门户不支持 SSE 调试，复制出的代码无法直接运行。请参照控制台「API」页签的调用示例。Java 依赖：

```xml
<dependency>
  <groupId>com.aliyun</groupId>
  <artifactId>alibabacloud-quanmiaolightapp20240801</artifactId>
  <version>取最新版本</version>
</dependency>
```

`videoUrl` 必填（若传了 `originalSessionId` 可省略），**不支持本地视频上传**，必须是可下载的 URL。详见 [RunVideoAnalysis](../../raw/_short/api-quanmiaolightapp-2024-08-01-runvideoanalysis-28068209a0c5c2cf.md)。

### 并发配置

默认 2 并发，通过 `UpdateVideoAnalysisConfig` 的 `asyncConcurrency` 调整；更高并发需联系客服/运营申请。

> **注意**：并发上限在不同文档中口径不一致——[UpdateVideoAnalysisConfig - 视频理解-更新配置](../../raw/_short/api-quanmiaolightapp-2024-08-01-updatevideoanaly-44a9b5fcf77ca530.md) 与 SubmitVideoAnalysisTask 标注可调至 **30**（取值范围 [2, 30]），而 [GetVideoAnalysisConfig - 视频理解-获取配置](../../raw/_short/api-quanmiaolightapp-2024-08-01-getvideoanalysis-f3d16ffdaca923e2.md) 的返回字段说明与 RunVideoAnalysis 的接口说明仍写 **[2, 10]**，应为未同步更新的旧描述。以更新接口的 [2, 30] 为准，超出部分走人工申请。

### 权限配置（子账号）

主账号默认拥有全部权限；子账号默认 `AccessForbid`，需**同时**在 RAM 控制台和百炼控制台授权：

- RAM 方案一（推荐）：授予 `AliyunQuanMiaoLightAppFullAccess`；若还需访问控制台，追加 `AliyunAiMiaoBiFullAccess`。
- RAM 方案二（细粒度）：自定义策略，例如：

```json
{
  "Version": "1",
  "Statement": [
    { "Effect": "Allow", "Action": "quanmiaolightapp:RunVideoAnalysis", "Resource": "*" }
  ]
}
```

  控制台访问还需 `aimiaobi:GetVideoAnalysisConfig` 权限。
- 百炼控制台：由主账号或管理员在「权限管理-用户管理」中添加该子账号。

### Agent 集成

Agent 可通过 Skill 直接调用视频理解能力：Skill 名 `alibabacloud-bailian-videoanalysis`，地址 `https://skills.aliyun.com/skills/alibabacloud-bailian-videoanalysis`。

## 返回结果要点

`GetVideoAnalysisTask` 的 `data` 分为 `header`（事件与错误）与 `payload.output`（业务结果）：

| 字段 | 说明 |
| --- | --- |
| `header.event` | `task-finished` / `task-failed` / `task-xxx`（中间态） |
| `header.errorCode` / `errorMessage` | 异常码与信息，如 `url download error` |
| `videoAnalysisResult` | VL 分析文本 + `usage`（含 `imageTokens`） |
| `videoShotAnalysisResults` | 各分镜结果（`startTime`/`endTime` 毫秒），**内容较大，建议从 `resultJsonFileUrl` 文件获取** |
| `videoCaptionResult.videoCaptions` | 字幕列表，含 `text`、`speaker`、格式化时间 |
| `videoGenerateResult` / `videoGenerateResults` | 单任务 / 多任务总结结果，含 `modelId`、`modelReduce`、`reasonText`、`index` |
| `videoTitleGenerateResult` | 标题生成结果 |
| `videoMindMappingGenerateResult.videoMindMappings` | 多层 `childNodes` 树形脑图 |

- `modelReduce=true` 表示发生模型降级：使用 `qwen-max`/`qwen-max-latest` 且超出 prompt 输入上限时，会自动降级到 `qwen-plus-latest` 以保证信息完整性。
- 各子结果均带 `generateFinished` 标识与 `usage`（input/output/total tokens），可用于计费核对。

## 限制与注意事项

- **安全策略**：返回 `header.errorCode = ViolationOfSecurityPolicy` 表示触发内容安全限制，`videoAnalysisResult` 等业务数据为空，需修改输入内容后重试（见 [GetVideoAnalysisTask](../../raw/_short/api-quanmiaolightapp-2024-08-01-getvideoanalysis-376a3898e160c0b7.md)）。
- **HTTP 状态 ≠ 业务成功**：`httpStatusCode=200` 时 `success` 仍可能为 `false`（如 `code=DataNotExists`，任务不存在），务必判断 `success` 与 `header.errorCode`。
- **视频来源**：仅支持可公网下载的 URL，不支持本地文件上传；下载失败会以 `url download error` 形式返回。
- **任务取消**：`taskStatus` 目前仅支持 `CANCELED`，无暂停/恢复能力；批量接口逐条返回 `taskStatus`/`taskErrorCode`。
- **多任务上限**：`textProcessTasks` 最多 3 个。
- **角色识别上限**：默认 16 人 × 1 图，过多匹配可能导致任务超时。
- **模板变量强约束**：缺少必需变量（`{videoAsrText}` / `{videoAnalysisText}`）会导致自定义 prompt 不生效或结果异常。
- **调试渠道**：异步接口可在 OpenAPI Explorer 直接调试；SSE 的 `RunVideoAnalysis` 不支持门户调试，请使用控制台「API」页签的 Demo。

## 来源文档

- [影视传媒视频理解](../../raw/_short/api-quanmiaolightapp-2024-08-01-dir-film-and-tel-f33a395f20cdab57.md) · [官网](https://help.aliyun.com/zh/model-studio/api-quanmiaolightapp-2024-08-01-dir-film-and-television-media-video-understanding)
- [SubmitVideoAnalysisTask](../../raw/_short/api-quanmiaolightapp-2024-08-01-submitvideoanaly-ef57ea0fcf15f145.md) · [官网](https://help.aliyun.com/zh/model-studio/api-quanmiaolightapp-2024-08-01-submitvideoanalysistask)
- [GetVideoAnalysisTask](../../raw/_short/api-quanmiaolightapp-2024-08-01-getvideoanalysis-376a3898e160c0b7.md) · [官网](https://help.aliyun.com/zh/model-studio/api-quanmiaolightapp-2024-08-01-getvideoanalysistask)
- [UpdateVideoAnalysisConfig - 视频理解-更新配置](../../raw/_short/api-quanmiaolightapp-2024-08-01-updatevideoanaly-44a9b5fcf77ca530.md) · [官网](https://help.aliyun.com/zh/model-studio/api-quanmiaolightapp-2024-08-01-updatevideoanalysisconfig)
- [GetVideoAnalysisConfig - 视频理解-获取配置](../../raw/_short/api-quanmiaolightapp-2024-08-01-getvideoanalysis-f3d16ffdaca923e2.md) · [官网](https://help.aliyun.com/zh/model-studio/api-quanmiaolightapp-2024-08-01-getvideoanalysisconfig)
- [UpdateVideoAnalysisTask - 视频理解-修改异步任务状态](../../raw/_short/api-quanmiaolightapp-2024-08-01-updatevideoanaly-7af534ecee14a75d.md) · [官网](https://help.aliyun.com/zh/model-studio/api-quanmiaolightapp-2024-08-01-updatevideoanalysistask)
- [RunVideoAnalysis](../../raw/_short/api-quanmiaolightapp-2024-08-01-runvideoanalysis-28068209a0c5c2cf.md) · [官网](https://help.aliyun.com/zh/model-studio/api-quanmiaolightapp-2024-08-01-runvideoanalysis)
- [UpdateVideoAnalysisTasks - 视频理解-批量取消任务](../../raw/_short/api-quanmiaolightapp-2024-08-01-updatevideoanaly-c6982c38d7bb314f.md) · [官网](https://help.aliyun.com/zh/model-studio/api-quanmiaolightapp-2024-08-01-updatevideoanalysistasks)


