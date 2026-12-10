# agent development api quanmiaolightapp 2024 08 01 dir film and 8c271193d0843031

本页面汇总百炼轻应用「影视传媒视频理解」（QuanMiaoLightApp，API 版本 `2024-08-01`）的全部接口，覆盖视频字幕提取、视觉语言分析（VL）、文本总结、标题生成、思维导图生成及角色识别等能力。接口分为**离线异步**（推荐）与**在线同步**两种调用模式，开发者可根据业务场景选择。

---

## 接口总览

根据 [影视传媒视频理解](../../raw/_short/api-quanmiaolightapp-2024-08-01-dir-film-and-tel-f33a395f20cdab57.md) 目录，共包含以下 7 个接口：

| 接口 | HTTP 方法 | 路径 | 用途 |
|------|-----------|------|------|
| **SubmitVideoAnalysisTask** | POST | `/{workspaceId}/quanmiao/lightapp/videoAnalysis/submitVideoAnalysisTask` | 提交离线异步任务 |
| **GetVideoAnalysisTask** | GET | `/{workspaceId}/quanmiao/lightapp/videoAnalysis/getVideoAnalysisTask` | 查询异步任务状态与结果 |
| **RunVideoAnalysis** | POST | `/{workspaceId}/quanmiao/lightapp/runVideoAnalysis` | 在线同步调用（SSE） |
| **UpdateVideoAnalysisConfig** | PUT | `/{workspaceId}/quanmiao/lightapp/videoAnalysis/updateVideoAnalysisConfig` | 更新异步并发配置 |
| **GetVideoAnalysisConfig** | GET | `/{workspaceId}/quanmiao/lightapp/videoAnalysis/getVideoAnalysisConfig` | 获取当前并发配置 |
| **UpdateVideoAnalysisTask** | PUT | `/{workspaceId}/quanmiao/lightapp/videoAnalysis/updateVideoAnalysisTask` | 取消单个任务 |
| **UpdateVideoAnalysisTasks** | PUT | `/{workspaceId}/quanmiao/lightapp/videoAnalysis/updateVideoAnalysisTasks` | 批量取消任务 |

所有接口的路径参数 `workspaceId`（string，必填）为百炼业务空间唯一标识。

---

## 支持的模型

### 视觉语言分析（VL）模型 — `videoModelId`

| 模型 ID | 说明 |
|---------|------|
| `quanmiao-vl-turbo` | 轻量快速 |
| `quanmiao-vl-plus` | 均衡 |
| `quanmiao-vl-max` | 高质量 |
| `quanmiao-vl-max-thinking` | 带思考链的高质量 |
| `Qwen-VL-Post` | Qwen VL 后处理 |

### 文本加工（LLM）模型 — `modelId`

单任务模式下可选：

- `quanmiao-llm-max` / `quanmiao-llm-max-thinking`
- `quanmiao-llm-plus` / `quanmiao-llm-turbo`

多任务模式（`textProcessTasks`，最多 3 个子任务）下可选：

- `qwen-max-latest` / `qwen-max`
- `qwen-plus-latest` / `qwen-plus`
- `qwen2.5-7b-instruct-1m`

> **注意**：传入 `textProcessTasks` 后，顶层的 `modelId`、`modelCustomPromptTemplateId`、`modelCustomPromptTemplate` 将不再生效。当使用 `qwen-max` 或 `qwen-max-latest` 且 prompt 超过输入上限时，系统会自动降级到 `qwen-plus-latest`，返回字段 `modelReduce` 会标记此行为。

---

## 生成任务选项 — `generateOptions`

通过数组指定需要执行的任务，各选项存在前置依赖关系：

| 选项值 | 含义 | 自动前置 |
|--------|------|----------|
| `videoAnalysis` | 仅做 VL 视觉分析，到此结束 | — |
| `videoGenerate`（默认） | 文本加工 / 视频总结 | videoAnalysis |
| `videoTitleGenerate` | 视频标题生成 | videoAnalysis + videoGenerate |
| `videoMindMappingGenerate` | 思维导图生成 | videoAnalysis + videoGenerate |
| `videoRoleRecognition` | 角色自动识别 | — |

---

## 关键参数详解

以下参数适用于 [SubmitVideoAnalysisTask](../../raw/_short/api-quanmiaolightapp-2024-08-01-submitvideoanaly-ef57ea0fcf15f145.md) 和 [RunVideoAnalysis](../../raw/_short/api-quanmiaolightapp-2024-08-01-runvideoanalysis-28068209a0c5c2cf.md)。

### Prompt 模板

| 参数 | 必须包含的变量 | 说明 |
|------|---------------|------|
| `videoModelCustomPromptTemplate` | `{videoAsrText}` | VL 阶段 prompt，控制视觉分析输出 |
| `modelCustomPromptTemplate` | `{videoAsrText}` + `{videoAnalysisText}` | 文本加工阶段 prompt；优先级高于 `modelCustomPromptTemplateId` |
| `modelCustomPromptTemplateId` | — | 预置模板 ID：`PlotDetail`（默认）、`Summary`、`ExtractVideoTag`、`ExplosivePointAnalysis`、`MultiTask` |
| `videoExtraInfo` | 需在 prompt 中手动加入 `{videoExtraInfo}` | 补充文字资料（摘要、简介等） |

### 抽帧配置 — `frameSampleMethod`

| 字段 | 类型 | 说明 |
|------|------|------|
| `methodName` | string | `standard`（默认）、`fast`（低成本）、`userdefined`（自定义） |
| `interval` | number | 抽帧间隔（秒），仅 `userdefined` 有效 |
| `pixel` | integer | 每帧最大边像素，仅 `userdefined` 有效，范围 300–768 |

自定义模式的取值范围基于标准模式动态计算：
- 最小间隔 = max(标准间隔 − 0.2, 1)，最大间隔 = 标准间隔 + 5
- 最小像素 = max(标准像素 − 50, 300)，最大像素 = 标准像素 + 50

顶层 `snapshotInterval`（范围 [1, 10]）优先级高于 `frameSampleMethod.interval`，一般无需修改。

### 其他重要参数

| 参数 | 类型 | 说明 |
|------|------|------|
| `videoUrl` | string | 视频可下载 URL，不支持本地上传 |
| `splitInterval` | integer | 分镜最小间隔（秒），范围 [1, 150] |
| `language` | string | 支持 chinese（默认）、english、japanese、korean、french、arabic 等 13 种语言 |
| `videoRoles` | array\<object\> | 人物识别列表，含 `roleName`、`roleInfo`、`urls`（头像）、`timeIntervals` |

---

## 两种调用模式对比

| 维度 | 离线异步（推荐） | 在线同步 |
|------|------------------|----------|
| 提交接口 | `SubmitVideoAnalysisTask` | `RunVideoAnalysis` |
| 结果获取 | `GetVideoAnalysisTask` 轮询 | SSE 流式返回 |
| 默认并发 | 2（可调至 30） | 全局 1 |
| SDK 支持 | 绝大部分语言 | 仅 Java（异步 SDK）、Python |
| OpenAPI 门户调试 | ✅ 支持 | ❌ 不支持（SSE 限制） |

### 异步调度最佳实践

1. **提交任务**：串行即可，任务量大时可 2–3 并发提交
2. **结果轮询**：只需周期轮询最早未完成的 top N（N = 异步并发数），排队中的任务轮询无意义
3. **扩并发**：通过 [UpdateVideoAnalysisConfig](../../raw/_short/api-quanmiaolightapp-2024-08-01-updatevideoanaly-44a9b5fcf77ca530.md) 调整 `asyncConcurrency`，更高并发需联系客服

> **注意**：关于异步并发上限，不同文档存在差异——`SubmitVideoAnalysisTask` 文档标注可调至 **30**，而 `RunVideoAnalysis` 文档描述为可调至 **10**，`GetVideoAnalysisConfig` 返回值说明中标注范围为 **[2, 10]**。以 `UpdateVideoAnalysisConfig` 接口定义的范围 **[2, 30]** 为准，建议实际调用验证。

---

## 任务管理

### 查询任务结果

通过 `GetVideoAnalysisTask` 传入 `taskId` 查询，返回结构核心字段：

- `header.event`：`task-finished`（成功）/ `task-failed`（失败）/ `task-xxx`（中间态）
- `payload.output.videoAnalysisResult`：VL 分析结果（含分镜详情 `videoShotAnalysisResults`）
- `payload.output.videoGenerateResult`：文本总结结果（多任务时从 `videoGenerateResults` 获取）
- `payload.output.videoTitleGenerateResult`：标题生成结果
- `payload.output.videoMindMappingGenerateResult`：思维导图结果
- `payload.output.videoCaptionResult`：字幕结果（含时间戳、说话者）

当 `header.errorCode = ViolationOfSecurityPolicy` 时，表示触发安全策略，业务数据为空。

### 取消任务

- **单个取消**：`UpdateVideoAnalysisTask`，传入 `taskId` + `taskStatus=CANCELED`
- **批量取消**：`UpdateVideoAnalysisTasks`，传入 `taskIds` 数组 + `taskStatus=CANCELED`

---

## 角色识别限制

- 默认可识别 **16 个人物**，每个角色 **1 张图片**
- 如需放宽限制，联系钉钉群 `116015001424`
- 单次任务中过多角色匹配存在**超时风险**

---

## 权限配置

子账号调用需同时在 **RAM 控制台**和**百炼控制台**授权：

**快捷方式**：授予内置策略 `AliyunQuanMiaoLightAppFullAccess`；若需访问控制台，额外授予 `AliyunAiMiaoBiFullAccess`。

**精细授权示例**（仅允许异步提交）：

```json
{
  "Version": "1",
  "Statement": [{
    "Effect": "Allow",
    "Action": "quanmiaolightapp:SubmitVideoAnalysisTask",
    "Resource": "*"
  }]
}
```

各接口对应的 RAM Action 格式为 `quanmiaolightapp:<接口名>`。

---

## Agent 集成

Agent 可通过 Skill 直接调用视频理解能力：

- **Skill 名称**：`alibabacloud-bailian-videoanalysis`
- **Skill 地址**：https://skills.aliyun.com/skills/alibabacloud-bailian-videoanalysis

## 来源文档

- [影视传媒视频理解](../../raw/_short/api-quanmiaolightapp-2024-08-01-dir-film-and-tel-f33a395f20cdab57.md) · [官网](https://help.aliyun.com/zh/model-studio/api-quanmiaolightapp-2024-08-01-dir-film-and-television-media-video-understanding)
- [SubmitVideoAnalysisTask](../../raw/_short/api-quanmiaolightapp-2024-08-01-submitvideoanaly-ef57ea0fcf15f145.md) · [官网](https://help.aliyun.com/zh/model-studio/api-quanmiaolightapp-2024-08-01-submitvideoanalysistask)
- [GetVideoAnalysisTask](../../raw/_short/api-quanmiaolightapp-2024-08-01-getvideoanalysis-376a3898e160c0b7.md) · [官网](https://help.aliyun.com/zh/model-studio/api-quanmiaolightapp-2024-08-01-getvideoanalysistask)
- [UpdateVideoAnalysisConfig - 视频理解-更新配置](../../raw/_short/api-quanmiaolightapp-2024-08-01-updatevideoanaly-44a9b5fcf77ca530.md) · [官网](https://help.aliyun.com/zh/model-studio/api-quanmiaolightapp-2024-08-01-updatevideoanalysisconfig)
- [GetVideoAnalysisConfig - 视频理解-获取配置](../../raw/_short/api-quanmiaolightapp-2024-08-01-getvideoanalysis-f3d16ffdaca923e2.md) · [官网](https://help.aliyun.com/zh/model-studio/api-quanmiaolightapp-2024-08-01-getvideoanalysisconfig)
- [RunVideoAnalysis](../../raw/_short/api-quanmiaolightapp-2024-08-01-runvideoanalysis-28068209a0c5c2cf.md) · [官网](https://help.aliyun.com/zh/model-studio/api-quanmiaolightapp-2024-08-01-runvideoanalysis)
- [UpdateVideoAnalysisTask - 视频理解-修改异步任务状态](../../raw/_short/api-quanmiaolightapp-2024-08-01-updatevideoanaly-7af534ecee14a75d.md) · [官网](https://help.aliyun.com/zh/model-studio/api-quanmiaolightapp-2024-08-01-updatevideoanalysistask)
- [UpdateVideoAnalysisTasks - 视频理解-批量取消任务](../../raw/_short/api-quanmiaolightapp-2024-08-01-updatevideoanaly-c6982c38d7bb314f.md) · [官网](https://help.aliyun.com/zh/model-studio/api-quanmiaolightapp-2024-08-01-updatevideoanalysistasks)


