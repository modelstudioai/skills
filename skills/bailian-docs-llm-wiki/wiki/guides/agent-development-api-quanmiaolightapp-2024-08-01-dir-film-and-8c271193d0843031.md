# agent development api quanmiaolightapp 2024 08 01 dir film and 8c271193d0843031

本页面汇总百炼轻应用「影视传媒视频理解」（QuanMiaoLightApp，API 版本 `2024-08-01`）的接口集合与调用要点。该能力接收一个可下载的视频 URL，串联执行抽帧视觉分析（VL）、ASR 字幕提取、文本加工总结、标题生成、思维导图生成与人物角色识别等子任务，支持自定义 prompt 模板实现差异化输出。生产场景推荐使用离线异步接口（提交 + 轮询），在线同步接口仅适合少量体验。

## 接口总览

完整目录见 [影视传媒视频理解](../../raw/_short/api-quanmiaolightapp-2024-08-01-dir-film-and-tel-f33a395f20cdab57.md)。所有接口均以 `workspaceId`（百炼业务空间 ID，形如 `llm-xxx`）作为路径前缀。

| 接口 | 方法与路径 | 用途 |
| --- | --- | --- |
| SubmitVideoAnalysisTask | `POST /{workspaceId}/quanmiao/lightapp/videoAnalysis/submitVideoAnalysisTask` | 提交离线异步任务（推荐） |
| GetVideoAnalysisTask | `GET /{workspaceId}/quanmiao/lightapp/videoAnalysis/getVideoAnalysisTask` | 查询任务状态与结果 |
| RunVideoAnalysis | `POST /{workspaceId}/quanmiao/lightapp/runVideoAnalysis` | 在线同步（SSE）执行 |
| UpdateVideoAnalysisConfig | `PUT /{workspaceId}/quanmiao/lightapp/videoAnalysis/updateVideoAnalysisConfig` | 修改异步并发数 |
| GetVideoAnalysisConfig | `GET /{workspaceId}/quanmiao/lightapp/videoAnalysis/getVideoAnalysisConfig` | 查询异步并发数 |
| UpdateVideoAnalysisTask | `PUT /{workspaceId}/quanmiao/lightapp/videoAnalysis/updateVideoAnalysisTask` | 取消单个任务 |
| UpdateVideoAnalysisTasks | `PUT /{workspaceId}/quanmiao/lightapp/videoAnalysis/updateVideoAnalysisTasks` | 批量取消任务 |

RAM Action 统一为 `quanmiaolightapp:<接口名>`，资源类型均为「全部资源」，不支持资源级授权。

## 支持的模型与生成任务

### 模型标识

- **视觉分析阶段（`videoModelId`）**：`quanmiao-vl-turbo`、`quanmiao-vl-plus`、`quanmiao-vl-max`、`quanmiao-vl-max-thinking`、`Qwen-VL-Post`。
- **文本加工阶段（`modelId`）**：`quanmiao-llm-turbo`、`quanmiao-llm-plus`、`quanmiao-llm-max`、`quanmiao-llm-max-thinking`。
- **多任务模式（`textProcessTasks[].modelId`）**：`qwen-max-latest`、`qwen-max`、`qwen-plus-latest`、`qwen-plus`、`qwen2.5-7b-instruct-1m`，最多 3 个任务。

> **注意**：单任务与多任务的模型命名体系不同（`quanmiao-llm-*` vs `qwen-*`）。一旦传入 `textProcessTasks`，外层 `modelId`、`modelCustomPromptTemplateId`、`modelCustomPromptTemplate` 全部失效；多任务结果需从 `videoGenerateResults` 读取，而非 `videoGenerateResult`。

### generateOptions（任务链）

选项之间存在自动前置依赖，传入下游任务会自动执行上游任务：

| 取值 | 含义 | 隐含前置 |
| --- | --- | --- |
| `videoAnalysis` | 仅做 VL 视觉分析，之后结束 | — |
| `videoGenerate` | 文本加工/视频总结（默认） | videoAnalysis |
| `videoTitleGenerate` | 标题生成 | videoAnalysis、videoGenerate |
| `videoMindMappingGenerate` | 思维导图生成 | videoAnalysis、videoGenerate |
| `videoRoleRecognition` | 角色自动识别 | — |

### 内置 prompt 模板（modelCustomPromptTemplateId）

`PlotDetail`（剧情详解，默认）、`Summary`（内容概述）、`ExtractVideoTag`（提取标签）、`ExplosivePointAnalysis`（爆点分析）、`MultiTask`（多类任务）。

自定义模板优先级高于模板 ID，且必须包含约定变量：

- `videoModelCustomPromptTemplate`：必须含 `{videoAsrText}`。
- `modelCustomPromptTemplate`：必须同时含 `{videoAsrText}` 与 `{videoAnalysisText}`。
- 使用 `videoExtraInfo` 补充素材时，需手动在模板中加入 `{videoExtraInfo}` 变量，否则不生效。

## 关键参数

| 参数 | 说明 |
| --- | --- |
| `videoUrl` | 可公网下载的视频地址，不支持本地上传；填写 `originalSessionId` 时可省略 |
| `snapshotInterval` | 抽帧间隔（秒），范围 `[1, 10]`，建议 `1~3`；优先级高于 `frameSampleMethod.interval` |
| `splitInterval` | 分镜最小间隔（秒），范围 `[1, 150]`，默认按视频时长取推荐值 |
| `frameSampleMethod.methodName` | `standard`（默认）/ `fast`（更低成本）/ `userdefined` |
| `frameSampleMethod.interval` / `pixel` | 仅 `userdefined` 生效；`pixel` 为每帧最大边像素，范围 `300~768` |
| `language` | `chinese`（默认）、`english`、`japanese`、`korean`、`french`、`arabic`、`malay`、`thai`、`portuguese`、`spanish`、`indonesian`、`vietnamese`、`chineseEnglishFreely` |
| `videoRoles[]` | 人物身份列表：`roleName`、`roleInfo`、`urls`（头像）、`timeIntervals`（出场时间段）、`isAutoRecognition` |
| `taskId` | 不传则自动生成 |

自定义抽帧的取值边界由「标准」档位推导（详见 [RunVideoAnalysis](../../raw/_short/api-quanmiaolightapp-2024-08-01-runvideoanalysis-28068209a0c5c2cf.md)）：

```text
最小抽帧间隔 = max(标准间隔 - 0.2, 1)
最大抽帧间隔 = 标准间隔 + 5
最小抽帧像素 = max(标准像素 - 50, 300)
最大抽帧像素 = 标准像素 + 50
```

标准档位按视频时长就近匹配（相同则取较大档），具体映射见控制台「效果调试 > 高级功能 > 抽帧方式」的提示信息。

## 使用方式

### 异步流程（推荐）

1. `SubmitVideoAnalysisTask` 提交，立即返回 `taskId`，无需等待执行。
2. 周期调用 `GetVideoAnalysisTask` 查询，依据 `data.header.event` 判断终态：`task-finished`（成功）、`task-failed`（失败），其余 `task-*` 为中间态可忽略。
3. 需要中止时用 `UpdateVideoAnalysisTask`（`taskStatus=CANCELED`）或 `UpdateVideoAnalysisTasks`（`taskIds` 数组）批量取消。

轮询最佳实践（见 [SubmitVideoAnalysisTask](../../raw/_short/api-quanmiaolightapp-2024-08-01-submitvideoanaly-ef57ea0fcf15f145.md)）：

- 扩容的是**后台任务运行并发**，不是提交接口的调用并发。
- 提交理论串行即可，任务量大时 2~3 并发提交足够。
- 任务按提交顺序调度，只需轮询最早未完成的 top n（n = 异步并发数），其余必然处于排队中。

### 结果结构要点

`data.payload.output` 下按子任务分块返回：`videoAnalysisResult`、`videoShotAnalysisResults`（分镜，含 `startTime`/`endTime`，毫秒）、`videoCaptionResult.videoCaptions`（字幕，含 `speaker`、格式化时间）、`videoGenerateResult`、`videoTitleGenerateResult`、`videoMindMappingGenerateResult`（树形 `childNodes`）。各块均带 `generateFinished` 与 `usage`（input/output/total/image tokens）。

- 分镜结果体积较大，应从 `resultJsonFileUrl` 指向的文件获取，不要依赖内联字段。
- `modelReduce=true` 表示 `qwen-max`/`qwen-max-latest` 因超出 prompt 输入上限被降级到 `qwen-plus-latest`。
- `reasonText` 为思考型模型的推理过程。

### SDK 与 Agent 集成

- 异步接口支持绝大部分语言 SDK，可在 OpenAPI Explorer 直接调试。
- 同步接口为 SSE，OpenAPI 门户对 SSE 支持不完善，生成的代码不能直接使用；仅推荐 Java（异步 SDK）与 Python，示例请从[视频理解控制台](https://bailian.console.aliyun.com/#/app/app-market/quanmiao/video-comprehend)的「API」页签获取。Java 依赖坐标：`com.aliyun:alibabacloud-quanmiaolightapp20240801`。
- Agent 可通过 Skill `alibabacloud-bailian-videoanalysis` 直接调用该能力。

### 权限配置

主账号默认拥有全部权限；子账号默认 `AccessForbid`，需**同时**在 RAM 控制台和百炼控制台授权：

- RAM 侧：授予内置策略 `AliyunQuanMiaoLightAppFullAccess`（需访问控制台再加 `AliyunAiMiaoBiFullAccess`），或自定义策略精确到单个 Action。
- 百炼侧：由主账号/管理员在「权限管理-用户管理」添加该子账号。

## 限制与注意事项

- **并发**：异步默认 2 并发，超出部分自动排队；同步接口全局仅 1 并发且需保持连接。
- **角色识别**：默认可识别 16 个人物、每角色 1 张图片；单任务内做过多次人物匹配存在超时风险。放宽限制需联系产研（钉钉群 `116015001424`）。
- **安全策略**：返回 `header.errorCode = ViolationOfSecurityPolicy` 时表示触发内容安全限制，`videoAnalysisResult` 等业务数据为空，需修改输入内容后重试。
- **抽帧权衡**：间隔越大提取信息越少；官方默认值已是最佳实践，非必要不修改。
- **错误码**：统一查阅[错误中心](https://api.aliyun.com/document/QuanMiaoLightApp/2024-08-01/errorCode)。

> **注意**：并发上限在各文档中不一致。[UpdateVideoAnalysisConfig](../../raw/_short/api-quanmiaolightapp-2024-08-01-updatevideoanaly-44a9b5fcf77ca530.md) 与 SubmitVideoAnalysisTask 标注 `asyncConcurrency` 范围为 `[2, 30]`，而 GetVideoAnalysisConfig 返回参数说明仍写作 `[2~10]`，RunVideoAnalysis 正文也称「可调整并发到 10」。以配置接口的 `[2, 30]` 为准，`[2, 10]` 应为过时描述；超过 30 需联系客服/运营申请。

> **注意**：`snapshotInterval` 的原文描述存在自相矛盾——「间隔越大模型能提取到的信息越少，耗时越长，成本越高」。按抽帧逻辑，间隔增大应减少帧数从而降低耗时与成本，此处耗时/成本的表述疑为笔误，实际调参请以控制台推荐范围与小样本实测为准。

## 来源文档

- [影视传媒视频理解](../../raw/_short/api-quanmiaolightapp-2024-08-01-dir-film-and-tel-f33a395f20cdab57.md) · [官网](https://help.aliyun.com/zh/model-studio/api-quanmiaolightapp-2024-08-01-dir-film-and-television-media-video-understanding)
- [SubmitVideoAnalysisTask](../../raw/_short/api-quanmiaolightapp-2024-08-01-submitvideoanaly-ef57ea0fcf15f145.md) · [官网](https://help.aliyun.com/zh/model-studio/api-quanmiaolightapp-2024-08-01-submitvideoanalysistask)
- [GetVideoAnalysisTask](../../raw/_short/api-quanmiaolightapp-2024-08-01-getvideoanalysis-376a3898e160c0b7.md) · [官网](https://help.aliyun.com/zh/model-studio/api-quanmiaolightapp-2024-08-01-getvideoanalysistask)
- [UpdateVideoAnalysisConfig - 视频理解-更新配置](../../raw/_short/api-quanmiaolightapp-2024-08-01-updatevideoanaly-44a9b5fcf77ca530.md) · [官网](https://help.aliyun.com/zh/model-studio/api-quanmiaolightapp-2024-08-01-updatevideoanalysisconfig)
- [RunVideoAnalysis](../../raw/_short/api-quanmiaolightapp-2024-08-01-runvideoanalysis-28068209a0c5c2cf.md) · [官网](https://help.aliyun.com/zh/model-studio/api-quanmiaolightapp-2024-08-01-runvideoanalysis)
- [GetVideoAnalysisConfig - 视频理解-获取配置](../../raw/_short/api-quanmiaolightapp-2024-08-01-getvideoanalysis-f3d16ffdaca923e2.md) · [官网](https://help.aliyun.com/zh/model-studio/api-quanmiaolightapp-2024-08-01-getvideoanalysisconfig)
- [UpdateVideoAnalysisTask - 视频理解-修改异步任务状态](../../raw/_short/api-quanmiaolightapp-2024-08-01-updatevideoanaly-7af534ecee14a75d.md) · [官网](https://help.aliyun.com/zh/model-studio/api-quanmiaolightapp-2024-08-01-updatevideoanalysistask)
- [UpdateVideoAnalysisTasks - 视频理解-批量取消任务](../../raw/_short/api-quanmiaolightapp-2024-08-01-updatevideoanaly-c6982c38d7bb314f.md) · [官网](https://help.aliyun.com/zh/model-studio/api-quanmiaolightapp-2024-08-01-updatevideoanalysistasks)


