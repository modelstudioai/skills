# agent development api quanmiaolightapp 2024 08 01 dir film and 8c271193d0843031

本页面汇总百炼轻应用「影视传媒视频理解」（QuanMiaoLightApp，API 版本 `2024-08-01`）的全部接口：任务提交、结果查询、并发配置与任务取消。能力覆盖字幕（ASR）提取、分镜视觉分析（VL）、剧情总结、标题生成、思维导图生成和人物角色识别，支持自定义 prompt 模板。推荐通过离线异步接口接入，在线同步接口仅适合少量体验。

## 接口总览

完整目录见 [影视传媒视频理解](../../raw/_short/api-quanmiaolightapp-2024-08-01-dir-film-and-tel-f33a395f20cdab57.md)。所有路径均以 `/{workspaceId}` 开头，`workspaceId` 为百炼业务空间标识（形如 `llm-xxx`）。

| 接口 | 方法与路径 | 用途 |
| --- | --- | --- |
| SubmitVideoAnalysisTask | `POST /{workspaceId}/quanmiao/lightapp/videoAnalysis/submitVideoAnalysisTask` | 提交离线异步任务（推荐） |
| GetVideoAnalysisTask | `GET /{workspaceId}/quanmiao/lightapp/videoAnalysis/getVideoAnalysisTask` | 查询任务状态与结果 |
| RunVideoAnalysis | `POST /{workspaceId}/quanmiao/lightapp/runVideoAnalysis` | 在线同步执行（SSE，不推荐） |
| UpdateVideoAnalysisConfig | `PUT /{workspaceId}/quanmiao/lightapp/videoAnalysis/updateVideoAnalysisConfig` | 修改异步并发数 |
| GetVideoAnalysisConfig | `GET /{workspaceId}/quanmiao/lightapp/videoAnalysis/getVideoAnalysisConfig` | 读取异步并发数 |
| UpdateVideoAnalysisTask | `PUT /{workspaceId}/quanmiao/lightapp/videoAnalysis/updateVideoAnalysisTask` | 取消单个任务 |
| UpdateVideoAnalysisTasks | `PUT /{workspaceId}/quanmiao/lightapp/videoAnalysis/updateVideoAnalysisTasks` | 批量取消任务 |

RAM Action 统一为 `quanmiaolightapp:<接口名>`，资源类型为全部资源（`*`），不支持资源级授权。

## 支持的模型与生成任务

### 模型

- **视觉分析（`videoModelId`）**：`quanmiao-vl-turbo`、`quanmiao-vl-plus`、`quanmiao-vl-max`、`quanmiao-vl-max-thinking`、`Qwen-VL-Post`。
- **文本加工（`modelId`）**：`quanmiao-llm-turbo`、`quanmiao-llm-plus`、`quanmiao-llm-max`、`quanmiao-llm-max-thinking`。
- **多任务文本加工（`textProcessTasks[].modelId`）**：`qwen-max-latest`、`qwen-max`、`qwen-plus-latest`、`qwen-plus`、`qwen2.5-7b-instruct-1m`，最多 3 个任务。传入 `textProcessTasks` 后，外层 `modelId`、`modelCustomPromptTemplateId`、`modelCustomPromptTemplate` 全部失效。

> **注意**：外层 `modelId` 使用 `quanmiao-llm-*` 命名，而 `textProcessTasks` 内使用 `qwen-*` 原生命名，两套取值不可混用。另外 [GetVideoAnalysisTask](../../raw/_short/api-quanmiaolightapp-2024-08-01-getvideoanalysis-376a3898e160c0b7.md) 中的降级说明只提到 `qwen-max` / `qwen-max-latest` 超限降级到 `qwen-plus-latest`（返回 `modelReduce=true`），未覆盖 `quanmiao-llm-max` 系列，实际行为建议以返回的 `modelId` 为准。

### generateOptions（任务链）

选项之间存在前置依赖，选中后置任务会自动执行前置任务：

| 取值 | 含义 | 隐含前置 |
| --- | --- | --- |
| `videoAnalysis` | 仅做分镜视觉语言分析，到此结束 | — |
| `videoGenerate` | 文本加工／视频总结（默认） | videoAnalysis |
| `videoTitleGenerate` | 标题生成 | videoAnalysis + videoGenerate |
| `videoMindMappingGenerate` | 思维导图生成 | videoAnalysis + videoGenerate |
| `videoRoleRecognition` | 角色自动识别 | — |

## 关键参数

### 输入与抽帧

| 参数 | 类型 | 说明 |
| --- | --- | --- |
| `videoUrl` | string | 可公网下载的视频 URL，不支持本地上传；同步接口中若传 `originalSessionId` 可不填 |
| `snapshotInterval` | number | 抽帧间隔（秒），`[1,10]`，优先级高于 `frameSampleMethod.interval`，建议 1~3 |
| `splitInterval` | integer | 分镜最小间隔（秒），`[1,150]`，默认按视频时长取推荐值 |
| `frameSampleMethod.methodName` | string | `standard`（默认）/ `fast`（更低成本）/ `userdefined` |
| `frameSampleMethod.interval` | number | 仅 `userdefined` 生效 |
| `frameSampleMethod.pixel` | integer | 每帧最大边像素，仅 `userdefined` 生效，`[300,768]` |
| `language` | string | `chinese`（默认）、`english`、`japanese`、`korean`、`french`、`arabic`、`thai`、`malay`、`portuguese`、`spanish`、`indonesian`、`vietnamese`、`chineseEnglishFreely` |
| `videoExtraInfo` | string | 补充文字素材，需在 prompt 中手动加入 `{videoExtraInfo}` 变量才会生效 |

`userdefined` 模式的取值范围由标准模式档位推导（详见 [RunVideoAnalysis](../../raw/_short/api-quanmiaolightapp-2024-08-01-runvideoanalysis-28068209a0c5c2cf.md)）：

```text
最小抽帧间隔 = max(标准间隔 - 0.2, 1)
最大抽帧间隔 = 标准间隔 + 5
最小抽帧像素 = max(标准像素 - 50, 300)
最大抽帧像素 = 标准像素 + 50
```

标准模式按视频时长选择最近档位（相等时取较大档），具体档位可在控制台「效果调试 > 高级功能 > 抽帧方式」查看。

> **注意**：`SubmitVideoAnalysisTask` 对 `snapshotInterval` 的描述为「间隔越大…耗时越长，成本越高」，与抽帧数量随间隔增大而减少的常识相反，疑为文档笔误；同段又建议一般场景改用 `frameSampleMethod` 的 `userdefined` 模式。生产环境请以控制台推荐范围为准并实测耗时。

### Prompt 模板

- `videoModelCustomPromptTemplate`（VL 阶段）：**必须包含** `{videoAsrText}`。
- `modelCustomPromptTemplate`（总结阶段）：**必须同时包含** `{videoAsrText}` 和 `{videoAnalysisText}`。
- `modelCustomPromptTemplateId` 内置模板：`PlotDetail`（剧情详解，默认）、`Summary`（内容概述）、`ExtractVideoTag`（提取标签）、`ExplosivePointAnalysis`（爆点分析）、`MultiTask`（多类任务）。
- 优先级：`modelCustomPromptTemplate` > `modelCustomPromptTemplateId`；两者都不传时使用 `PlotDetail` 默认 prompt。

### 角色识别（videoRoles）

每个元素包含 `roleName`、`roleInfo`（人物描述）、`urls`（头像地址列表）、`isAutoRecognition`、`timeIntervals[{startTime,endTime}]`。

- 默认可识别 **16 个人物，每人 1 张图片**；需要放宽可加钉钉群 `116015001424` 联系产研。
- `isAutoRecognition=true` 表示人脸图来自另一段视频，此时人脸时间无法与目标视频帧时间对齐。
- 单任务内做过多角色匹配存在**超时风险**。

## 使用方式

### 异步流程（推荐）

1. `SubmitVideoAnalysisTask` 提交，立即返回 `taskId`，不等待执行。
2. 周期调用 `GetVideoAnalysisTask` 轮询，直到 `data.header.event` 为 `task-finished` 或 `task-failed`。
3. 需要中止时用 `UpdateVideoAnalysisTask`（`taskStatus=CANCELED`）或 `UpdateVideoAnalysisTasks`（`taskIds` 数组）批量取消。

轮询最佳实践（来自 [SubmitVideoAnalysisTask](../../raw/_short/api-quanmiaolightapp-2024-08-01-submitvideoanaly-ef57ea0fcf15f145.md)）：

- 提交侧理论串行即可，任务多时 2~3 并发提交足够；扩容扩的是**后台任务运行并发**，不是提交接口并发。
- 任务按提交顺序调度，只需轮询最早未完成的 top N（N = 异步并发数），其余任务必然处于排队态，轮询无意义。

### 结果结构要点

`data.payload.output` 下按子任务分块，各块均带 `generateFinished` 与 `usage`（`inputTokens` / `outputTokens` / `totalTokens`，VL 块另有 `imageTokens`）：

- `videoAnalysisResult`：VL 汇总文本。
- `videoShotAnalysisResults[]`：分镜级结果（`startTime` / `endTime` 毫秒 + `text`）；**内容较大，应从 `resultJsonFileUrl` 指向的文件获取**。
- `videoCaptionResult.videoCaptions[]`：字幕，含 `startTimeFormat` / `endTimeFormat` 与 `speaker`。
- `videoGenerateResult`：总结文本；多任务时改从 `videoGenerateResults` 取，按 `index`（从 1 开始）区分，`reasonText` 为思考过程。
- `videoTitleGenerateResult`、`videoMindMappingGenerateResult`（`videoMindMappings` 为多层 `childNodes` 树）。

错误判定分两层：HTTP 层看 `success` / `httpStatusCode` / `code`；业务层看 `data.header.errorCode` / `errorMessage`。当 `errorCode = ViolationOfSecurityPolicy` 时表示触发安全策略，`videoAnalysisResult` 等业务数据为空，需修改输入内容后重试。

### 同步接口与 SDK

`RunVideoAnalysis` 走 SSE 流式返回，全局仅 **1 并发**，需保持连接等待结果，SDK 仅支持 Java（异步 SDK）与 Python，OpenAPI 门户不支持直接调试。Java 依赖：

```xml
<dependency>
  <groupId>com.aliyun</groupId>
  <artifactId>alibabacloud-quanmiaolightapp20240801</artifactId>
  <version>取最新版本</version>
</dependency>
```

调用示例请在[视频理解控制台](https://bailian.console.aliyun.com/#/app/app-market/quanmiao/video-comprehend)切换到「API」页签获取，不要直接复制 OpenAPI 门户生成的 SSE 代码。

### Agent 集成

Agent 可通过 Skill `alibabacloud-bailian-videoanalysis` 直接调用视频理解能力：<https://skills.aliyun.com/skills/alibabacloud-bailian-videoanalysis>。

## 并发与配置

- 默认异步并发 **2**，指后台同时运行的任务数，超出部分自动排队。
- 通过 `UpdateVideoAnalysisConfig` 的 `asyncConcurrency` 调整；`GetVideoAnalysisConfig` 返回当前值。
- 更高并发需联系客服或运营申请。

> **注意**：并发上限在各文档中不一致——`UpdateVideoAnalysisConfig` 标注取值范围 `[2,30]`，`SubmitVideoAnalysisTask` 也称可调至 30，但 `GetVideoAnalysisConfig` 返回说明写 `[2~10]`，`RunVideoAnalysis` 正文同样写「调整并发到 10」。以配置接口的 `[2,30]` 为准，超过 10 的设置建议先小步验证是否生效。

## 权限与限制

**权限**：主账号默认拥有全部 API 权限；子账号默认 `AccessForbid`，需**同时**在 RAM 控制台和百炼控制台授权。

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

- 百炼控制台：在「权限管理 > 用户管理」中添加该子账号。

> **注意**：`RunVideoAnalysis` 文档中控制台配套权限写作 `aimiaobi:GetVideoAnalysisConfig`，与本页面的 `quanmiaolightapp:GetVideoAnalysisConfig` 属于不同产品命名空间，疑为历史遗留写法。若自定义策略后控制台仍报无权限，可同时授予两个 Action 排查。

**其他限制与注意事项**：

- 视频必须是可下载的 URL，不支持本地文件上传。
- 文本加工多任务最多 3 个；角色识别默认 16 人 × 1 图。
- 自定义 prompt 缺少必需变量会导致模板不生效或结果异常。
- `UpdateVideoAnalysisTask` / `UpdateVideoAnalysisTasks` 目前**仅支持 `CANCELED`**，不能用于恢复或改写其他状态；任务不存在时返回 `code=DataNotExists`（HTTP 仍为 200），务必判断 `success` 字段而非 HTTP 状态码。
- 抽帧间隔与像素直接影响信息完整度、耗时与成本，默认标准模式已是最佳实践，非必要不改。

## 来源文档

- [影视传媒视频理解](../../raw/_short/api-quanmiaolightapp-2024-08-01-dir-film-and-tel-f33a395f20cdab57.md) · [官网](https://help.aliyun.com/zh/model-studio/api-quanmiaolightapp-2024-08-01-dir-film-and-television-media-video-understanding)
- [SubmitVideoAnalysisTask](../../raw/_short/api-quanmiaolightapp-2024-08-01-submitvideoanaly-ef57ea0fcf15f145.md) · [官网](https://help.aliyun.com/zh/model-studio/api-quanmiaolightapp-2024-08-01-submitvideoanalysistask)
- [GetVideoAnalysisTask](../../raw/_short/api-quanmiaolightapp-2024-08-01-getvideoanalysis-376a3898e160c0b7.md) · [官网](https://help.aliyun.com/zh/model-studio/api-quanmiaolightapp-2024-08-01-getvideoanalysistask)
- [UpdateVideoAnalysisConfig - 视频理解-更新配置](../../raw/_short/api-quanmiaolightapp-2024-08-01-updatevideoanaly-44a9b5fcf77ca530.md) · [官网](https://help.aliyun.com/zh/model-studio/api-quanmiaolightapp-2024-08-01-updatevideoanalysisconfig)
- [RunVideoAnalysis](../../raw/_short/api-quanmiaolightapp-2024-08-01-runvideoanalysis-28068209a0c5c2cf.md) · [官网](https://help.aliyun.com/zh/model-studio/api-quanmiaolightapp-2024-08-01-runvideoanalysis)
- [GetVideoAnalysisConfig - 视频理解-获取配置](../../raw/_short/api-quanmiaolightapp-2024-08-01-getvideoanalysis-f3d16ffdaca923e2.md) · [官网](https://help.aliyun.com/zh/model-studio/api-quanmiaolightapp-2024-08-01-getvideoanalysisconfig)
- [UpdateVideoAnalysisTask - 视频理解-修改异步任务状态](../../raw/_short/api-quanmiaolightapp-2024-08-01-updatevideoanaly-7af534ecee14a75d.md) · [官网](https://help.aliyun.com/zh/model-studio/api-quanmiaolightapp-2024-08-01-updatevideoanalysistask)
- [UpdateVideoAnalysisTasks - 视频理解-批量取消任务](../../raw/_short/api-quanmiaolightapp-2024-08-01-updatevideoanaly-c6982c38d7bb314f.md) · [官网](https://help.aliyun.com/zh/model-studio/api-quanmiaolightapp-2024-08-01-updatevideoanalysistasks)


