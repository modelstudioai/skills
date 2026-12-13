# agent development api quanmiaolightapp 2024 08 01 dir film and 8c271193d0843031

本页汇总百炼轻应用「影视传媒视频理解」（产品码 `QuanMiaoLightApp`，API 版本 `2024-08-01`）的全部 OpenAPI，覆盖视频抽帧分析（VL）、字幕/ASR 提取、文本加工总结、标题生成、思维导图生成与人物角色识别等能力。接口分为**离线异步**（推荐，提交 + 轮询）与**在线同步 SSE**（仅少量体验）两条链路，另提供并发配置与任务取消接口。所有接口均以业务空间 `workspaceId` 作为路径前缀，详见目录页 [影视传媒视频理解](../../raw/_short/api-quanmiaolightapp-2024-08-01-dir-film-and-tel-f33a395f20cdab57.md)。

## 接口总览

| 接口 | 方法与路径 | 用途 | RAM Action |
| --- | --- | --- | --- |
| SubmitVideoAnalysisTask | `POST /{workspaceId}/quanmiao/lightapp/videoAnalysis/submitVideoAnalysisTask` | 提交离线异步任务，立即返回 `taskId` | `quanmiaolightapp:SubmitVideoAnalysisTask` |
| GetVideoAnalysisTask | `GET /{workspaceId}/quanmiao/lightapp/videoAnalysis/getVideoAnalysisTask` | 按 `taskId` 查询状态与结果 | `quanmiaolightapp:GetVideoAnalysisTask` |
| RunVideoAnalysis | `POST /{workspaceId}/quanmiao/lightapp/runVideoAnalysis` | 在线同步（SSE 流式）执行，全局 1 并发 | `quanmiaolightapp:RunVideoAnalysis` |
| GetVideoAnalysisConfig | `GET /{workspaceId}/quanmiao/lightapp/videoAnalysis/getVideoAnalysisConfig` | 查询异步任务并发数 | `quanmiaolightapp:GetVideoAnalysisConfig` |
| UpdateVideoAnalysisConfig | `PUT /{workspaceId}/quanmiao/lightapp/videoAnalysis/updateVideoAnalysisConfig` | 修改异步任务并发数 | `quanmiaolightapp:UpdateVideoAnalysisConfig` |
| UpdateVideoAnalysisTask | `PUT /{workspaceId}/quanmiao/lightapp/videoAnalysis/updateVideoAnalysisTask` | 修改单个任务状态（当前仅 `CANCELED`） | `quanmiaolightapp:UpdateVideoAnalysisTask` |
| UpdateVideoAnalysisTasks | `PUT /{workspaceId}/quanmiao/lightapp/videoAnalysis/updateVideoAnalysisTasks` | 按 `taskIds` 列表批量取消 | `quanmiaolightapp:UpdateVideoAnalysisTasks` |

以上接口均不支持资源级授权，`Resource` 需写 `*`。

## 支持的功能与模型

### 生成任务选项（generateOptions）

数组类型，选项之间存在**自动前置依赖**：

- `videoAnalysis`：视频视觉语言分析（VL）。仅传该值时，跑完 VL 即结束，不执行后续文本加工。
- `videoGenerate`：文本加工—视频总结（**默认**），隐含 `videoAnalysis`。
- `videoTitleGenerate`：标题生成，隐含 `videoAnalysis` + `videoGenerate`。
- `videoMindMappingGenerate`：思维导图生成，隐含 `videoAnalysis` + `videoGenerate`。
- `videoRoleRecognition`：角色自动识别。

### 模型标识

| 参数 | 用途 | 可选值 |
| --- | --- | --- |
| `videoModelId` | 视频 VL 分析 | `quanmiao-vl-turbo`、`quanmiao-vl-plus`、`quanmiao-vl-max`、`quanmiao-vl-max-thinking`、`Qwen-VL-Post` |
| `modelId`（顶层） | 单任务文本加工 | `quanmiao-llm-turbo`、`quanmiao-llm-plus`、`quanmiao-llm-max`、`quanmiao-llm-max-thinking` |
| `textProcessTasks[].modelId` | 多任务文本加工 | `qwen-max-latest`、`qwen-max`、`qwen-plus-latest`、`qwen-plus`、`qwen2.5-7b-instruct-1m` |

> **注意**：顶层 `modelId` 与 `textProcessTasks[].modelId` 的可选模型列表并不一致（前者为 `quanmiao-llm-*` 系列，后者为 `qwen-*` 系列）。一旦传入 `textProcessTasks`，顶层 `modelId`、`modelCustomPromptTemplateId`、`modelCustomPromptTemplate` **全部失效**，请按对应列表取值，不要混用。

### 内置 prompt 模板（modelCustomPromptTemplateId）

`PlotDetail`（剧情详解，默认）、`Summary`（内容概述）、`ExtractVideoTag`（提取标签）、`ExplosivePointAnalysis`（爆点分析）、`MultiTask`（多类任务）。

## 关键参数

### 输入与 prompt

- `videoUrl`：可公网下载的视频 URL，**不支持本地文件上传**。同步接口中若填写 `originalSessionId`，`videoUrl` 可省略。
- `videoModelCustomPromptTemplate`：VL 阶段自定义 prompt，**必须包含 `{videoAsrText}`**。
- `modelCustomPromptTemplate`：文本加工阶段自定义 prompt，**必须同时包含 `{videoAsrText}` 和 `{videoAnalysisText}`**；优先级高于 `modelCustomPromptTemplateId`。
- `videoExtraInfo`：补充文字素材（简介、摘要、ASR 转录等）。需自行在 prompt 中加入 `{videoExtraInfo}` 变量才会生效。
- `textProcessTasks`：文本加工多任务列表，**最多 3 个**，每项可独立指定模型与 prompt。
- `language`：`chinese`（默认）、`english`、`japanese`、`korean`、`french`、`arabic`、`malay`、`thai`、`portuguese`、`spanish`、`indonesian`、`vietnamese`、`chineseEnglishFreely`。

### 抽帧与分镜

- `frameSampleMethod.methodName`：`standard`（默认，系统内置参数）、`fast`（更快/更低成本，内置系数运算）、`userdefined`（自定义）。
- `frameSampleMethod.interval` / `pixel`：仅 `userdefined` 生效。`pixel` 为每帧最大边像素，取值 300~768。
- `userdefined` 的取值区间由视频时长对应的“标准”档位推导（见 [RunVideoAnalysis](../../raw/_short/api-quanmiaolightapp-2024-08-01-runvideoanalysis-28068209a0c5c2cf.md)）：
  - 最小间隔 = `max(标准间隔 - 0.2, 1)`；最大间隔 = `标准间隔 + 5`
  - 最小像素 = `max(标准像素 - 50, 300)`；最大像素 = `标准像素 + 50`
  - 档位匹配规则：取与视频时长最接近的档；距离相同时取时长较大的档。
- `snapshotInterval`：旧版抽帧间隔字段，取值 [1, 10]，**优先级高于 `frameSampleMethod.interval`**，建议 1~3；新接入建议直接用 `frameSampleMethod` 的 `userdefined` 模式。
- `splitInterval`：分镜最小间隔，单位秒，取值 [1, 150]，默认按视频长度取推荐值。

> **注意**：`SubmitVideoAnalysisTask` 中 `snapshotInterval` 的描述为“间隔越大模型能提取到的信息越少，耗时越长，成本越高”，前后逻辑自相矛盾（抽帧越稀疏通常耗时与成本越低）。以实际控制台推荐值与计费为准，建议保持默认。

### 角色识别（videoRoles）

每项包含 `roleName`、`roleInfo`（人物描述）、`urls`（头像地址数组）、`isAutoRecognition`、`timeIntervals`（`startTime` / `endTime` 出场时间段）。

- 默认可识别 **16 个人物，每人 1 张图片**；需放宽可加钉钉群 `116015001424` 联系产研。
- `isAutoRecognition = true` 表示头像来自另一段视频，此时人脸图片时间无法与目标视频帧时间对齐。
- 单个任务中做过多次数的人物匹配存在**超时风险**。

### 结果读取（GetVideoAnalysisTask）

- `data.header.event`：`task-finished`（成功结束）、`task-failed`（失败结束）、`task-xxx`（中间态，可忽略）；失败原因见 `errorCode` / `errorMessage`。
- `data.payload.output` 下按子任务分块：`videoAnalysisResult`、`videoShotAnalysisResults`（分镜级结果）、`videoCaptionResult.videoCaptions`（字幕，含 `speaker`、毫秒时间与格式化时间）、`videoGenerateResult`、`videoTitleGenerateResult`、`videoMindMappingGenerateResult`（树形 `childNodes`）。
- 每块含 `generateFinished` 与 `usage`（`inputTokens` / `outputTokens` / `totalTokens` / `imageTokens`）。
- **大结果走文件**：`videoShotAnalysisResults` 内容较大，请从 `resultJsonFileUrl` 下载；多任务文本加工结果请读 `videoGenerateResults`（而非单个 `videoGenerateResult`），通过 `index`（从 1 开始）区分。
- `modelReduce`：当使用 `qwen-max` / `qwen-max-latest` 且 prompt 超出输入上限时，会自动降级到 `qwen-plus-latest` 以保证信息完整性；`reasonText` 为思考过程。

完整字段见 [GetVideoAnalysisTask](../../raw/_short/api-quanmiaolightapp-2024-08-01-getvideoanalysis-376a3898e160c0b7.md)。

> **注意**：`header.event` 的示例值写作 `task-finshed`（拼写错误），枚举定义才是 `task-finished`。判断任务结束时请以枚举值为准，或同时兼容两种拼写。

## 使用方式

### 推荐链路：异步提交 + 轮询

1. 准备 AccessKey ID/Secret 与 `workspaceId`（形如 `llm-xxx`）。
2. 调用 [SubmitVideoAnalysisTask](../../raw/_short/api-quanmiaolightapp-2024-08-01-submitvideoanaly-ef57ea0fcf15f145.md) 提交，拿到 `taskId`（接口实时返回，不等待执行）。
3. 周期调用 `GetVideoAnalysisTask` 轮询，直到 `event` 为 `task-finished` / `task-failed`。
4. 需要中止时用 `UpdateVideoAnalysisTask`（单个）或 `UpdateVideoAnalysisTasks`（批量），`taskStatus` 传 `CANCELED`。

**调度最佳实践**：

- 扩并发扩的是**后台任务执行并发**，不是提交接口的调用并发。
- 提交任务理论上串行即可，任务量大时 2~3 并发提交足够。
- 任务按提交顺序调度，只需轮询**最早未完成的 top n**（n = 异步并发数）；其余任务必然处于排队中，轮询无意义。

### 在线同步（不推荐）

`RunVideoAnalysis` 走 SSE，需保持连接等待结果，**全局仅 1 并发**；SDK 仅推荐 Java（异步 SDK）与 Python，OpenAPI 门户对 SSE 支持不完善（页面无法直接调试，复制出的代码不可直接用）。Java 依赖：

```xml
<dependency>
  <groupId>com.aliyun</groupId>
  <artifactId>alibabacloud-quanmiaolightapp20240801</artifactId>
  <version>取最新版本</version>
</dependency>
```

调用 Demo 请在[视频理解控制台](https://bailian.console.aliyun.com/#/app/app-market/quanmiao/video-comprehend)切换到 **API** 页签获取。

### 并发配置

`UpdateVideoAnalysisConfig` 的 `asyncConcurrency` 为必填整型；`GetVideoAnalysisConfig` 返回 `data.asyncConcurrency`。

> **注意**：并发上限在各文档中不一致——`SubmitVideoAnalysisTask` 与 [UpdateVideoAnalysisConfig](../../raw/_short/api-quanmiaolightapp-2024-08-01-updatevideoanaly-44a9b5fcf77ca530.md) 标注取值范围 **[2, 30]**，而 `GetVideoAnalysisConfig` 的返回说明与 `RunVideoAnalysis` 的接口说明仍写 **[2, 10]**（后者疑为旧版残留）。默认值为 2；实际可设上限建议以 `UpdateVideoAnalysisConfig` 的 [2, 30] 为准，超出部分联系客服/运营申请。

### 权限配置（子账号）

主账号默认拥有全部权限；子账号默认 `AccessForbid`，需**同时**在 RAM 控制台与百炼控制台授权：

- RAM 方案一（推荐）：授予 `AliyunQuanMiaoLightAppFullAccess`；若还需访问控制台，追加 `AliyunAiMiaoBiFullAccess`。
- RAM 方案二：自定义策略，按接口粒度授权，例如：

```json
{
  "Version": "1",
  "Statement": [
    { "Effect": "Allow", "Action": "quanmiaolightapp:RunVideoAnalysis", "Resource": "*" }
  ]
}
```

- 百炼控制台：由主账号或管理员在「权限管理-用户管理」中添加该子账号。

> **注意**：`RunVideoAnalysis` 文档中“同时访问控制台”的自定义策略示例写的是 `aimiaobi:GetVideoAnalysisConfig`，与本页视频理解接口的 `quanmiaolightapp:GetVideoAnalysisConfig` 属于不同产品命名空间。做接口级细粒度授权时请按实际调用的产品码填写，避免授权无效。

### Agent 集成

Agent 可通过 Skill 直接调用视频理解能力：

- Skill 名称：`alibabacloud-bailian-videoanalysis`
- 地址：`https://skills.aliyun.com/skills/alibabacloud-bailian-videoanalysis`

## 限制与注意事项

- **并发**：异步默认 2 并发（执行并发），超出自动排队；同步接口全局 1 并发，不适合生产批量场景。
- **视频输入**：仅支持可下载 URL，不支持本地上传；URL 下载失败会在 `errorMessage` 中体现（如 `url download error: http://xx`）。
- **安全策略**：返回 `header.errorCode = ViolationOfSecurityPolicy` 表示触发内容安全限制，此时 `videoAnalysisResult` 等业务数据为空，需修改输入内容后重试。
- **多任务上限**：`textProcessTasks` 最多 3 个；与顶层单任务参数互斥。
- **角色识别**：默认 16 人 / 每人 1 图，匹配次数过多可能超时。
- **大结果**：分镜级结果与多任务总结需分别从 `resultJsonFileUrl`、`videoGenerateResults` 获取，不要只解析单数字段。
- **模型降级**：`qwen-max` 系列超长输入会降级到 `qwen-plus-latest`，对输出质量敏感的场景需检查 `modelReduce`。
- **取消语义**：`UpdateVideoAnalysisTask(s)` 目前仅支持 `CANCELED`；任务不存在时返回 `code = DataNotExists`、`success = false`（HTTP 仍为 200），需按业务字段而非 HTTP 状态判断成败。
- **错误码**：统一参见 [错误中心](https://api.aliyun.com/document/QuanMiaoLightApp/2024-08-01/errorCode)。

## 来源文档

- [SubmitVideoAnalysisTask](../../raw/_short/api-quanmiaolightapp-2024-08-01-submitvideoanaly-ef57ea0fcf15f145.md) · [官网](https://help.aliyun.com/zh/model-studio/api-quanmiaolightapp-2024-08-01-submitvideoanalysistask)
- [GetVideoAnalysisTask](../../raw/_short/api-quanmiaolightapp-2024-08-01-getvideoanalysis-376a3898e160c0b7.md) · [官网](https://help.aliyun.com/zh/model-studio/api-quanmiaolightapp-2024-08-01-getvideoanalysistask)
- [UpdateVideoAnalysisConfig - 视频理解-更新配置](../../raw/_short/api-quanmiaolightapp-2024-08-01-updatevideoanaly-44a9b5fcf77ca530.md) · [官网](https://help.aliyun.com/zh/model-studio/api-quanmiaolightapp-2024-08-01-updatevideoanalysisconfig)
- [GetVideoAnalysisConfig - 视频理解-获取配置](../../raw/_short/api-quanmiaolightapp-2024-08-01-getvideoanalysis-f3d16ffdaca923e2.md) · [官网](https://help.aliyun.com/zh/model-studio/api-quanmiaolightapp-2024-08-01-getvideoanalysisconfig)
- [RunVideoAnalysis](../../raw/_short/api-quanmiaolightapp-2024-08-01-runvideoanalysis-28068209a0c5c2cf.md) · [官网](https://help.aliyun.com/zh/model-studio/api-quanmiaolightapp-2024-08-01-runvideoanalysis)
- [UpdateVideoAnalysisTask - 视频理解-修改异步任务状态](../../raw/_short/api-quanmiaolightapp-2024-08-01-updatevideoanaly-7af534ecee14a75d.md) · [官网](https://help.aliyun.com/zh/model-studio/api-quanmiaolightapp-2024-08-01-updatevideoanalysistask)
- [UpdateVideoAnalysisTasks - 视频理解-批量取消任务](../../raw/_short/api-quanmiaolightapp-2024-08-01-updatevideoanaly-c6982c38d7bb314f.md) · [官网](https://help.aliyun.com/zh/model-studio/api-quanmiaolightapp-2024-08-01-updatevideoanalysistasks)
- [影视传媒视频理解](../../raw/_short/api-quanmiaolightapp-2024-08-01-dir-film-and-tel-f33a395f20cdab57.md) · [官网](https://help.aliyun.com/zh/model-studio/api-quanmiaolightapp-2024-08-01-dir-film-and-television-media-video-understanding)


