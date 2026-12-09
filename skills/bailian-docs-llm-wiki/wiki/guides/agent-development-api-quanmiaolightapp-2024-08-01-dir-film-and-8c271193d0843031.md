# agent development api quanmiaolightapp 2024 08 01 dir film and 8c271193d0843031

本页面汇总百炼轻应用「影视传媒视频理解」（QuanMiaoLightApp，API 版本 `2024-08-01`）的接口集合与调用要点。该能力基于视频抽帧 + VL 视觉分析 + ASR 字幕 + LLM 文本加工的流水线，支持剧情详解、内容概述、标签提取、爆点分析、标题生成、思维导图和人物角色识别。生产环境推荐使用离线异步任务链路（提交 → 轮询 → 取消），在线同步接口仅适合少量体验。

## 接口总览

完整目录见 [影视传媒视频理解](../../raw/_short/api-quanmiaolightapp-2024-08-01-dir-film-and-tel-f33a395f20cdab57.md)。所有接口路径均以 `/{workspaceId}` 开头，`workspaceId` 为百炼业务空间标识（形如 `llm-xxx`）。

| 接口 | 方法 | 路径后缀 | 用途 |
| --- | --- | --- | --- |
| SubmitVideoAnalysisTask | POST | `/quanmiao/lightapp/videoAnalysis/submitVideoAnalysisTask` | 提交离线异步任务（推荐） |
| GetVideoAnalysisTask | GET | `/quanmiao/lightapp/videoAnalysis/getVideoAnalysisTask` | 查询任务状态与结果 |
| UpdateVideoAnalysisTask | PUT | `/quanmiao/lightapp/videoAnalysis/updateVideoAnalysisTask` | 修改单个任务状态（当前仅支持取消） |
| UpdateVideoAnalysisTasks | PUT | `/quanmiao/lightapp/videoAnalysis/updateVideoAnalysisTasks` | 批量取消任务 |
| GetVideoAnalysisConfig | GET | `/quanmiao/lightapp/videoAnalysis/getVideoAnalysisConfig` | 读取异步并发配置 |
| UpdateVideoAnalysisConfig | PUT | `/quanmiao/lightapp/videoAnalysis/updateVideoAnalysisConfig` | 修改异步并发配置 |
| RunVideoAnalysis | POST | `/quanmiao/lightapp/runVideoAnalysis` | 在线同步（SSE），不推荐 |

RAM Action 统一为 `quanmiaolightapp:<接口名>`，资源类型为「全部资源」，无条件关键字与关联操作。

## 支持的模型与生成任务

### 模型

- **VL 阶段（`videoModelId`）**：`quanmiao-vl-turbo`、`quanmiao-vl-plus`、`quanmiao-vl-max`、`quanmiao-vl-max-thinking`、`Qwen-VL-Post`。
- **文本加工阶段（`modelId`）**：`quanmiao-llm-turbo`、`quanmiao-llm-plus`、`quanmiao-llm-max`、`quanmiao-llm-max-thinking`。
- **多任务模式（`textProcessTasks[].modelId`）**：`qwen-max-latest`、`qwen-max`、`qwen-plus-latest`、`qwen-plus`、`qwen2.5-7b-instruct-1m`，最多 3 个子任务。传入 `textProcessTasks` 后，外层 `modelId` / `modelCustomPromptTemplateId` / `modelCustomPromptTemplate` 全部失效。

> **注意**：单任务与多任务的模型命名体系不同（`quanmiao-llm-*` vs `qwen-*`），不要混用；切换模式时请同步替换模型 ID。

### generateOptions（任务链，自动前置依赖）

| 取值 | 含义 | 隐含前置 |
| --- | --- | --- |
| `videoAnalysis` | 仅做 VL 视觉分析，后续子任务不再执行 | — |
| `videoGenerate` | 文本加工 / 视频总结（默认） | videoAnalysis |
| `videoTitleGenerate` | 标题生成 | videoAnalysis、videoGenerate |
| `videoMindMappingGenerate` | 思维导图生成 | videoAnalysis、videoGenerate |
| `videoRoleRecognition` | 角色自动识别 | — |

### 内置 Prompt 模板（`modelCustomPromptTemplateId`）

`PlotDetail`（剧情详解，默认）、`Summary`（内容概述）、`ExtractVideoTag`（提取标签）、`ExplosivePointAnalysis`（爆点分析）、`MultiTask`（多类任务）。

自定义模板优先级：`modelCustomPromptTemplate` > `modelCustomPromptTemplateId`。变量约束必须满足，否则模板不可用：

- `videoModelCustomPromptTemplate`：必须包含 `{videoAsrText}`。
- `modelCustomPromptTemplate`：必须同时包含 `{videoAsrText}` 和 `{videoAnalysisText}`。
- 使用 `videoExtraInfo` 补充素材时，需手动在模板中加入 `{videoExtraInfo}` 变量。

## 关键参数

以 [SubmitVideoAnalysisTask](../../raw/_short/api-quanmiaolightapp-2024-08-01-submitvideoanaly-ef57ea0fcf15f145.md) 为准（RunVideoAnalysis 入参基本一致）：

| 参数 | 类型 | 说明 |
| --- | --- | --- |
| `videoUrl` | string | 可公网下载的视频 URL，不支持本地上传；RunVideoAnalysis 中若传 `originalSessionId` 可不填 |
| `snapshotInterval` | number | 抽帧间隔秒数，`[1, 10]`，建议 `1~3`；优先级高于 `frameSampleMethod.interval` |
| `splitInterval` | integer | 分镜最小间隔秒数，`[1, 150]`，默认按视频时长取推荐值 |
| `frameSampleMethod.methodName` | string | `fast`（低成本）/ `standard`（默认）/ `userdefined` |
| `frameSampleMethod.interval` | number | 仅 `userdefined` 生效 |
| `frameSampleMethod.pixel` | integer | 每帧最大边像素，仅 `userdefined` 生效，`300~768` |
| `language` | string | `chinese`（默认）、`english`、`japanese`、`korean`、`french`、`arabic`、`malay`、`thai`、`portuguese`、`spanish`、`indonesian`、`vietnamese`、`chineseEnglishFreely` |
| `videoRoles[]` | array\<object\> | 人物身份：`roleName`、`roleInfo`、`urls`（头像）、`isAutoRecognition`、`timeIntervals[{startTime,endTime}]` |
| `textProcessTasks[]` | array\<object\> | 文本加工多任务，最多 3 个 |
| `taskId` | string | RunVideoAnalysis 可选，不传自动生成 |

### 自定义抽帧取值范围计算

`userdefined` 模式的合法区间由 `standard` 模式对应档位推导（详见 [RunVideoAnalysis](../../raw/_short/api-quanmiaolightapp-2024-08-01-runvideoanalysis-28068209a0c5c2cf.md)）：

```text
最小抽帧间隔 = max(标准间隔 - 0.2, 1)
最大抽帧间隔 = 标准间隔 + 5
最小抽帧像素 = max(标准像素 - 50, 300)
最大抽帧像素 = 标准像素 + 50
```

标准档位按视频时长就近匹配（相同则取较大档），具体档位可在控制台「效果调试 → 高级功能 → 抽帧方式 → 自定义」的提示中查看。

> **注意**：`snapshotInterval` 的描述称「间隔越大…耗时越长，成本越高」，与抽帧数量随间隔增大而减少的常识相反，疑为文档笔误。实际调参请以控制台效果与账单为准，不要据此推断成本方向。

## 使用方式

### 推荐链路：离线异步

1. `SubmitVideoAnalysisTask` 提交，立即返回 `taskId`，无需等待执行。
2. 周期调用 `GetVideoAnalysisTask` 轮询，直到 `data.header.event` 为 `task-finished` 或 `task-failed`。
3. 需要中止时用 `UpdateVideoAnalysisTask`（单个）或 `UpdateVideoAnalysisTasks`（批量），`taskStatus` 传 `CANCELED`。

调度最佳实践：

- 扩并发扩的是**后台任务运行并发**，不是提交接口的调用并发。
- 提交任务理论串行即可，量大时 2~3 并发提交足够。
- 任务按提交顺序调度，只需轮询最早未完成的 top n（n = 异步并发数），其余任务必然处于排队态，轮询无意义。

### 并发配置

通过 `UpdateVideoAnalysisConfig` 的 `asyncConcurrency` 调整，默认 2；`GetVideoAnalysisConfig` 返回当前值。超出并发的任务自动后台排队。更高并发需联系客服/运营申请。

> **注意**：并发上限在三处文档中不一致——[UpdateVideoAnalysisConfig - 视频理解-更新配置](../../raw/_short/api-quanmiaolightapp-2024-08-01-updatevideoanaly-44a9b5fcf77ca530.md) 与 SubmitVideoAnalysisTask 均写 `[2, 30]`，而 [GetVideoAnalysisConfig - 视频理解-获取配置](../../raw/_short/api-quanmiaolightapp-2024-08-01-getvideoanalysis-f3d16ffdaca923e2.md) 与 RunVideoAnalysis 的说明写 `[2, 10]`。以写入接口的 `[2, 30]` 为较新口径，设置 >10 后请用 Get 接口回读确认实际生效值。

### 在线同步（RunVideoAnalysis）

全局仅 **1 并发**，需保持连接等待 SSE 流式结果；SDK 仅支持 Java（异步 SDK）与 Python，OpenAPI 门户不支持 SSE 调试，生成的代码无法直接运行。Java 依赖：

```xml
<dependency>
  <groupId>com.aliyun</groupId>
  <artifactId>alibabacloud-quanmiaolightapp20240801</artifactId>
  <version>取最新版本</version>
</dependency>
```

调用 Demo 请在[视频理解控制台](https://bailian.console.aliyun.com/#/app/app-market/quanmiao/video-comprehend)的「API」页签获取。

### Agent 集成

Agent 可通过 Skill 直接调用视频理解能力：

- Skill 名称：`alibabacloud-bailian-videoanalysis`
- 地址：`https://skills.aliyun.com/skills/alibabacloud-bailian-videoanalysis`

## 结果结构要点

`GetVideoAnalysisTask` 返回体核心字段（见 [GetVideoAnalysisTask](../../raw/_short/api-quanmiaolightapp-2024-08-01-getvideoanalysis-376a3898e160c0b7.md)）：

- `data.header.event`：`task-finished` / `task-failed`，其余 `task-*` 为中间态可忽略；异常看 `errorCode` / `errorMessage`。
- `data.payload.output.videoAnalysisResult`：VL 文本结果 + `usage`（含 `imageTokens`）。
- `videoShotAnalysisResults[]`：分镜级结果（`startTime` / `endTime` 毫秒）；内容较大，建议从 `resultJsonFileUrl` 文件读取。
- `videoCaptionResult.videoCaptions[]`：字幕，含 `speaker`、格式化时间。
- `videoGenerateResult`：文本总结；**多任务场景请改读 `videoGenerateResults`**，通过 `index`（从 1 开始）区分子任务。
- `videoTitleGenerateResult`、`videoMindMappingGenerateResult`（树形 `childNodes` / `name`）。
- `modelReduce`：当模型为 `qwen-max` / `qwen-max-latest` 且输入超 [prompt](prompt.md) 上限时，会自动降级到 `qwen-plus-latest` 以保证信息完整性；`reasonText` 为思考过程。

> **注意**：外层 `code` / `success` / `httpStatusCode` 仅代表 HTTP 请求状态，业务成败必须判断 `data.header.event` 与 `errorCode`。另外原文 `event` 示例值写作 `task-finshed`（缺字母 i），枚举定义为 `task-finished`，实现时请以枚举为准并对拼写做容错。

## 限制与注意事项

- **安全策略**：返回 `header.errorCode = ViolationOfSecurityPolicy` 表示触发内容安全限制，此时 `videoAnalysisResult` 等业务数据为空，需修改输入内容后重试。
- **角色识别**：默认可识别 16 个人物、每角色 1 张图片；单任务内做过多角色匹配存在超时风险。放宽限制需联系产研（钉钉群 `116015001424`）。`isAutoRecognition = true` 时人脸图片可能来自另一段视频，时间戳无法与视频帧对齐。
- **视频输入**：仅支持可下载 URL，不支持本地文件上传。
- **子账号权限**：默认 `AccessForbid`，需同时在 RAM 控制台与百炼控制台授权。
  - 方案一（推荐）：授予 `AliyunQuanMiaoLightAppFullAccess`；需访问控制台再加 `AliyunAiMiaoBiFullAccess`。
  - 方案二：自定义策略，`Action` 精确到 `quanmiaolightapp:RunVideoAnalysis` 等；随后在百炼控制台「权限管理-用户管理」添加该子账号。
- **错误码**：统一查阅 `https://api.aliyun.com/document/QuanMiaoLightApp/2024-08-01/errorCode`。

> **注意**：RunVideoAnalysis 的自定义授权示例中，控制台配套权限写为 `aimiaobi:GetVideoAnalysisConfig`，与其他接口文档中的 `quanmiaolightapp:GetVideoAnalysisConfig` 不一致，疑为历史遗留。建议优先使用内置策略，或两个 Action 一并授予后再验证。

## 来源文档

- [影视传媒视频理解](../../raw/_short/api-quanmiaolightapp-2024-08-01-dir-film-and-tel-f33a395f20cdab57.md) · [官网](https://help.aliyun.com/zh/model-studio/api-quanmiaolightapp-2024-08-01-dir-film-and-television-media-video-understanding)
- [SubmitVideoAnalysisTask](../../raw/_short/api-quanmiaolightapp-2024-08-01-submitvideoanaly-ef57ea0fcf15f145.md) · [官网](https://help.aliyun.com/zh/model-studio/api-quanmiaolightapp-2024-08-01-submitvideoanalysistask)
- [UpdateVideoAnalysisConfig - 视频理解-更新配置](../../raw/_short/api-quanmiaolightapp-2024-08-01-updatevideoanaly-44a9b5fcf77ca530.md) · [官网](https://help.aliyun.com/zh/model-studio/api-quanmiaolightapp-2024-08-01-updatevideoanalysisconfig)
- [GetVideoAnalysisTask](../../raw/_short/api-quanmiaolightapp-2024-08-01-getvideoanalysis-376a3898e160c0b7.md) · [官网](https://help.aliyun.com/zh/model-studio/api-quanmiaolightapp-2024-08-01-getvideoanalysistask)
- [GetVideoAnalysisConfig - 视频理解-获取配置](../../raw/_short/api-quanmiaolightapp-2024-08-01-getvideoanalysis-f3d16ffdaca923e2.md) · [官网](https://help.aliyun.com/zh/model-studio/api-quanmiaolightapp-2024-08-01-getvideoanalysisconfig)
- [RunVideoAnalysis](../../raw/_short/api-quanmiaolightapp-2024-08-01-runvideoanalysis-28068209a0c5c2cf.md) · [官网](https://help.aliyun.com/zh/model-studio/api-quanmiaolightapp-2024-08-01-runvideoanalysis)
- [UpdateVideoAnalysisTasks - 视频理解-批量取消任务](../../raw/_short/api-quanmiaolightapp-2024-08-01-updatevideoanaly-c6982c38d7bb314f.md) · [官网](https://help.aliyun.com/zh/model-studio/api-quanmiaolightapp-2024-08-01-updatevideoanalysistasks)
- [UpdateVideoAnalysisTask - 视频理解-修改异步任务状态](../../raw/_short/api-quanmiaolightapp-2024-08-01-updatevideoanaly-7af534ecee14a75d.md) · [官网](https://help.aliyun.com/zh/model-studio/api-quanmiaolightapp-2024-08-01-updatevideoanalysistask)


