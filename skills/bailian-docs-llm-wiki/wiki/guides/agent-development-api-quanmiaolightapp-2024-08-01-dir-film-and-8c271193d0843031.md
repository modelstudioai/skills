# agent development api quanmiaolightapp 2024 08 01 dir film and 8c271193d0843031

本页汇总百炼轻应用「影视传媒视频理解」（QuanMiaoLightApp，API 版本 `2024-08-01`）的接口集合与调用要点。该能力接收一个可下载的视频 URL，完成字幕（ASR）提取、分镜视觉语言分析（VL）、文本总结、标题抽取、思维导图生成与人物角色识别，并支持自定义 [prompt](prompt.md) 实现差异化生成。推荐通过离线异步接口接入，在线同步接口仅用于少量体验。

## 接口总览

完整目录见 [影视传媒视频理解](../../raw/_short/api-quanmiaolightapp-2024-08-01-dir-film-and-tel-f33a395f20cdab57.md)。所有接口均以 `workspaceId`（百炼业务空间 ID，形如 `llm-xxx`）作为路径参数。

| 接口 | 方法与路径 | 用途 |
| --- | --- | --- |
| SubmitVideoAnalysisTask | `POST /{workspaceId}/quanmiao/lightapp/videoAnalysis/submitVideoAnalysisTask` | 提交离线异步任务（推荐） |
| GetVideoAnalysisTask | `GET /{workspaceId}/quanmiao/lightapp/videoAnalysis/getVideoAnalysisTask` | 查询任务状态与结果 |
| RunVideoAnalysis | `POST /{workspaceId}/quanmiao/lightapp/runVideoAnalysis` | 在线同步执行（SSE，不推荐） |
| UpdateVideoAnalysisConfig | `PUT .../videoAnalysis/updateVideoAnalysisConfig` | 修改异步并发数 |
| GetVideoAnalysisConfig | `GET .../videoAnalysis/getVideoAnalysisConfig` | 查询异步并发数 |
| UpdateVideoAnalysisTask | `PUT .../videoAnalysis/updateVideoAnalysisTask` | 取消单个任务 |
| UpdateVideoAnalysisTasks | `PUT .../videoAnalysis/updateVideoAnalysisTasks` | 批量取消任务 |

RAM Action 统一为 `quanmiaolightapp:<接口名>`，资源类型为全部资源（`*`），不支持资源级授权。

## 支持的模型与生成任务

### 模型

- **VL（视觉分析）阶段** `videoModelId`：`quanmiao-vl-turbo`、`quanmiao-vl-plus`、`quanmiao-vl-max`、`quanmiao-vl-max-thinking`、`Qwen-VL-Post`。
- **文本加工阶段** `modelId`：`quanmiao-llm-turbo`、`quanmiao-llm-plus`、`quanmiao-llm-max`、`quanmiao-llm-max-thinking`。
- **多任务文本加工** `textProcessTasks[].modelId`（最多 3 个任务）：`qwen-max-latest`、`qwen-max`、`qwen-plus-latest`、`qwen-plus`、`qwen2.5-7b-instruct-1m`。传入 `textProcessTasks` 后，外层 `modelId`、`modelCustomPromptTemplateId`、`modelCustomPromptTemplate` 均失效。

### generateOptions（任务选项，含依赖自动前置执行）

| 取值 | 说明 |
| --- | --- |
| `videoAnalysis` | 仅做 VL 分析，后续文本加工不再执行 |
| `videoGenerate` | 文本加工/视频总结（默认），含 `videoAnalysis` |
| `videoTitleGenerate` | 标题生成，含 `videoAnalysis` + `videoGenerate` |
| `videoMindMappingGenerate` | 思维导图生成，含 `videoAnalysis` + `videoGenerate` |
| `videoRoleRecognition` | 角色自动识别 |

### Prompt 模板

- `videoModelCustomPromptTemplate`：必须包含 `{videoAsrText}`。
- `modelCustomPromptTemplate`：必须同时包含 `{videoAsrText}` 与 `{videoAnalysisText}`。
- `modelCustomPromptTemplateId` 内置模板：`PlotDetail`（剧情详解，默认）、`Summary`、`ExtractVideoTag`、`ExplosivePointAnalysis`、`MultiTask`。自定义模板优先级高于模板 ID。
- `videoExtraInfo`：补充文字素材（简介、摘要等），需在模板中手动加入 `{videoExtraInfo}` 变量才会生效。

## 关键参数

| 参数 | 取值/约束 |
| --- | --- |
| `videoUrl` | 必填（RunVideoAnalysis 中若传 `originalSessionId` 可不填）；不支持本地上传，须为可下载 URL |
| `snapshotInterval` | 抽帧间隔秒，`[1, 10]`，建议 1~3；优先级高于 `frameSampleMethod.interval` |
| `splitInterval` | 分镜最小间隔秒，`[1, 150]`，默认按视频长度取推荐值 |
| `frameSampleMethod.methodName` | `standard`（默认）/ `fast`（更低成本）/ `userdefined` |
| `frameSampleMethod.interval` / `pixel` | 仅 `userdefined` 有效；`pixel` 为每帧最大边像素，`[300, 768]` |
| `language` | `chinese`（默认）、`english`、`japanese`、`korean`、`french`、`arabic`、`malay`、`thai`、`portuguese`、`spanish`、`indonesian`、`vietnamese`、`chineseEnglishFreely` |
| `videoRoles[]` | `roleName`、`roleInfo`、`urls`（头像）、`isAutoRecognition`、`timeIntervals[{startTime,endTime}]` |
| `taskId` | 任务唯一标识；RunVideoAnalysis 不传则自动生成 |

自定义抽帧的取值范围由标准档位推导（详见 [RunVideoAnalysis](../../raw/_short/api-quanmiaolightapp-2024-08-01-runvideoanalysis-28068209a0c5c2cf.md)）：

```text
最小抽帧间隔 = max(标准间隔 - 0.2, 1)
最大抽帧间隔 = 标准间隔 + 5
最小抽帧像素 = max(标准像素 - 50, 300)
最大抽帧像素 = 标准像素 + 50
```

标准档位按视频时长就近匹配（相同则取较大档），具体档位可在控制台「效果调试 > 高级功能 > 抽帧方式」查看。

> **注意**：`SubmitVideoAnalysisTask` 文档对 `snapshotInterval` 的描述为「间隔越大…耗时越长，成本越高」，与抽帧常识相反（间隔越大帧数越少）。实际调参请以控制台推荐范围与实测为准。

## 使用方式

### 异步流程（推荐）

1. `SubmitVideoAnalysisTask` 提交任务，立即返回 `taskId`，后台排队调度。参数细节见 [SubmitVideoAnalysisTask](../../raw/_short/api-quanmiaolightapp-2024-08-01-submitvideoanaly-ef57ea0fcf15f145.md)。
2. 周期调用 `GetVideoAnalysisTask` 轮询，判断 `data.header.event`：`task-finished`（成功）、`task-failed`（失败），其余 `task-xxx` 为中间态可忽略。
3. 需要中止时用 `UpdateVideoAnalysisTask`（`taskStatus=CANCELED`）或 `UpdateVideoAnalysisTasks`（`taskIds` 数组批量取消）。

**轮询最佳实践**：任务按提交顺序调度，只需轮询最早未完成的 top n（n = 异步并发数），其余任务必然处于排队中；提交侧理论串行即可，任务量大时 2~3 并发提交足够。扩并发扩的是后台执行并发，不是提交接口并发。

### 结果结构要点

`data.payload.output` 下主要字段：

- `videoAnalysisResult`：VL 文本结果 + `usage`（含 `imageTokens`）。
- `videoShotAnalysisResults[]`：各分镜结果（`startTime`/`endTime` 毫秒、`text`）；内容较大，建议从 `resultJsonFileUrl` 文件读取。
- `videoCaptionResult.videoCaptions[]`：字幕，含格式化时间与 `speaker`。
- `videoGenerateResult`：总结文本、`modelId`、`reasonText`（思考过程）、`index`（多任务序号，从 1 开始）；多任务时改读 `videoGenerateResults`。
- `videoTitleGenerateResult`、`videoMindMappingGenerateResult`（含多级 `childNodes`）。
- `modelReduce`：当使用 `qwen-max`/`qwen-max-latest` 且输入超 [prompt](prompt.md) 上限时，会自动降级到 `qwen-plus-latest` 以保证信息完整性。

### 同步接口与 SDK

`RunVideoAnalysis` 走 SSE，全局仅 1 并发，需保持连接等待结果；SDK 仅支持 Java（异步 SDK）与 Python，OpenAPI 门户不支持直接调试。Java 依赖：

```xml
<dependency>
  <groupId>com.aliyun</groupId>
  <artifactId>alibabacloud-quanmiaolightapp20240801</artifactId>
  <version>取最新版本</version>
</dependency>
```

调用 Demo 可在[视频理解控制台](https://bailian.console.aliyun.com/#/app/app-market/quanmiao/video-comprehend)的「API」页签获取。Agent 侧可通过 Skill `alibabacloud-bailian-videoanalysis` 直接集成。

### 权限配置

- 主账号默认拥有全部 API 权限；子账号默认 `AccessForbid`。
- RAM 侧：授予内置策略 `AliyunQuanMiaoLightAppFullAccess`（需访问控制台再加 `AliyunAiMiaoBiFullAccess`），或自定义策略精确到 `quanmiaolightapp:RunVideoAnalysis` 等 Action。
- 百炼侧：在「权限管理 > 用户管理」添加该子账号，两侧授权缺一不可。

## 限制与注意事项

- **并发**：异步默认 2 并发，超出部分自动排队；可通过配置接口上调，更高需求联系客服/运营。
- **角色识别**：默认可识别 16 个人物、每角色 1 张图片；单任务内过多角色匹配存在超时风险；放宽限制需联系产研（钉钉群 `116015001424`）。
- **文本加工多任务**：`textProcessTasks` 最多 3 个。
- **安全策略**：`GetVideoAnalysisTask` 返回 `header.errorCode = ViolationOfSecurityPolicy` 时表示触发安全限制，`videoAnalysisResult` 等业务数据为空，需修改输入内容，参见 [GetVideoAnalysisTask](../../raw/_short/api-quanmiaolightapp-2024-08-01-getvideoanalysis-376a3898e160c0b7.md)。
- **输入形式**：仅支持公网可下载视频 URL，不支持本地文件直传。

> **注意**：并发上限在各文档中不一致——[UpdateVideoAnalysisConfig](../../raw/_short/api-quanmiaolightapp-2024-08-01-updatevideoanaly-44a9b5fcf77ca530.md) 标注 `asyncConcurrency` 取值 `[2, 30]`，而 `GetVideoAnalysisConfig` 返回说明写 `[2~10]`、`RunVideoAnalysis` 概述写「可调整到 10」。以配置接口的 `[2, 30]` 为准，实际生效值建议用 `GetVideoAnalysisConfig` 回读确认。

> **注意**：`RunVideoAnalysis` 的自定义授权示例中，控制台配套权限写作 `aimiaobi:GetVideoAnalysisConfig`，与其他接口统一的 `quanmiaolightapp:` 前缀不一致，疑为历史遗留。配置精细策略时建议同时覆盖 `quanmiaolightapp:GetVideoAnalysisConfig`，或直接使用内置 FullAccess 策略。

## 来源文档

- [影视传媒视频理解](../../raw/_short/api-quanmiaolightapp-2024-08-01-dir-film-and-tel-f33a395f20cdab57.md) · [官网](https://help.aliyun.com/zh/model-studio/api-quanmiaolightapp-2024-08-01-dir-film-and-television-media-video-understanding)
- [SubmitVideoAnalysisTask](../../raw/_short/api-quanmiaolightapp-2024-08-01-submitvideoanaly-ef57ea0fcf15f145.md) · [官网](https://help.aliyun.com/zh/model-studio/api-quanmiaolightapp-2024-08-01-submitvideoanalysistask)
- [GetVideoAnalysisTask](../../raw/_short/api-quanmiaolightapp-2024-08-01-getvideoanalysis-376a3898e160c0b7.md) · [官网](https://help.aliyun.com/zh/model-studio/api-quanmiaolightapp-2024-08-01-getvideoanalysistask)
- [UpdateVideoAnalysisConfig - 视频理解-更新配置](../../raw/_short/api-quanmiaolightapp-2024-08-01-updatevideoanaly-44a9b5fcf77ca530.md) · [官网](https://help.aliyun.com/zh/model-studio/api-quanmiaolightapp-2024-08-01-updatevideoanalysisconfig)
- [GetVideoAnalysisConfig - 视频理解-获取配置](../../raw/_short/api-quanmiaolightapp-2024-08-01-getvideoanalysis-f3d16ffdaca923e2.md) · [官网](https://help.aliyun.com/zh/model-studio/api-quanmiaolightapp-2024-08-01-getvideoanalysisconfig)
- [RunVideoAnalysis](../../raw/_short/api-quanmiaolightapp-2024-08-01-runvideoanalysis-28068209a0c5c2cf.md) · [官网](https://help.aliyun.com/zh/model-studio/api-quanmiaolightapp-2024-08-01-runvideoanalysis)
- [UpdateVideoAnalysisTask - 视频理解-修改异步任务状态](../../raw/_short/api-quanmiaolightapp-2024-08-01-updatevideoanaly-7af534ecee14a75d.md) · [官网](https://help.aliyun.com/zh/model-studio/api-quanmiaolightapp-2024-08-01-updatevideoanalysistask)
- [UpdateVideoAnalysisTasks - 视频理解-批量取消任务](../../raw/_short/api-quanmiaolightapp-2024-08-01-updatevideoanaly-c6982c38d7bb314f.md) · [官网](https://help.aliyun.com/zh/model-studio/api-quanmiaolightapp-2024-08-01-updatevideoanalysistasks)


