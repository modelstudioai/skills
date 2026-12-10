# agent development light application best practices

全妙轻应用（Quanmiao Light Application）系列的最佳实践，围绕三类典型场景展开：长视频剪短视频与视频模仿、VOC（用户声音）打标与数据分析、以及在百炼工作流中集成视频理解能力。这些方案的共同模式是"轻应用 API + 函数计算（FC）封装 + 工作流/云工作流编排"，开发者只需替换 AK/SK、WorkspaceId 与 Prompt 模板即可落地。本页汇总各场景涉及的接口、参数、调用方式与已知限制，索引见 [最佳实践](../../raw/_short/light-application-best-practices-348bcb465de2d10f.md)。

## 场景与依赖产品

| 场景 | 核心能力 | 需开通的产品 |
| --- | --- | --- |
| 长视频剪短视频 / 视频模仿 | 影视传媒视频理解 + 一键成片 | 百炼应用广场「影视传媒视频理解」、全妙团队标准版及以上「一键成片」、云工作流、函数计算 |
| VOC 挖掘与数据分析 | 泛企业 VOC 挖掘 + 析言 GBI（ChatBI） | 百炼「全妙-泛企业VOC挖掘」、析言 GBI |
| 工作流集成视频理解 | 视频理解异步任务（提交 + 查询） | 百炼账号、函数计算 |

公共前提：已获取 AccessKey ID / AccessKey Secret 与 WorkspaceId；VOC 场景的 RAM 用户还需授予 `AliyunDataAnalysisGBIFullAccess` 策略。

## 关键接口与参数

### 视频理解（RunVideoAnalysis）

- Endpoint：`quanmiaolightapp.cn-beijing.aliyuncs.com`
- Action `RunVideoAnalysis`，Version `2024-08-01`，RPC / POST / HTTPS，`auth_type=AK`
- Pathname：`/{workspaceId}/quanmiao/lightapp/runVideoAnalysis`
- 请求体为 `formData`，响应体为 **SSE**（`body_type='sse'`）

请求体字段：

| 字段 | 说明 |
| --- | --- |
| `videoUrl` | 待分析视频地址 |
| `videoModelId` | 视觉理解模型，示例为 `qwen3-vl-plus` |
| `videoModelCustomPromptTemplate` | 视频理解阶段的自定义 Prompt |
| `modelCustomPromptTemplate` | 文本生成阶段（如短视频脚本）的自定义 Prompt |

流式返回中，`header.event == 'task-finished'` 时读取 `payload.output.videoGenerateResult.text` 作为最终结果。

### 一键成片（SubmitSmartClipTask / GetSmartClipTask）

- Endpoint：`aimiaobi.cn-beijing.aliyuncs.com`，Version `2023-08-01`，响应 `json`
- 提交参数：`WorkspaceId`、`InputConfig`（JSON 字符串）、`OutputConfig`（JSON 字符串）
  - `InputConfig.VideoIds`：`[{"Type":"url","Id":<videoUrl>}]`，支持多素材
  - `InputConfig.SpeechTexts`：口播/脚本文本数组，可直接传入视频理解生成的脚本
  - `OutputConfig`：`FileName`（如 `test_{index}`）、`SaveToGeneratedContent`
- 查询参数：`WorkspaceId` + `TaskId`；`Data.Status == "SUCCESSED"` 后从 `Data.SubJobs[0].FileAttr.TmpUrl` 取产物地址

### VOC 挖掘（SubmitEnterpriseVocAnalysisTask）

Java 异步 SDK `alibabacloud-aimiaobi20230801`，签名版本 V3。任务参数要点：

- `MaterialType`：素材类型，如 `dialogue`
- `ModelId`：打标模型，示例 `qwen-max`
- `TaskType`：`lightAppSass`
- `Contents[]`：`Text`（原始工单/对话文本）、`ExtraInfo`（补充上下文）
- `ContentTags[]`：标签体系定义
  - `TagName`：标签名（可分层，如"问题类型一级/二级/三级标签"）
  - `TagDefinePrompt`：标签语义描述
  - `TagTaskType`：`singleTagValue`（单值）/ `multiTagValues`（多值）/ `summaryAndOverview`（概括总结）
  - `TagValueDefinePrompt`：枚举候选值，如 `正向,中立,负向`、`是,否`

任务轮询成功后调用 `ListAnalysisTagDetailByTaskId` 获取结构化明细，再写入析言 GBI（SDK `alibabacloud-dataanalysisgbi20240823`）做 ChatBI 实时标签分析。完整流程见 [挖掘VOC信息和数据分析的最佳实践](../../raw/_short/best-practices-for-mining-voc-information-and-da-59f6b0b268f73474.md)。

## 使用方式

### 方式一：FC + 云工作流编排（长视频剪短视频）

按 [应用视频理解和一键成片的最佳实践](../../raw/_short/best-practices-for-applying-video-understanding--bb9cc3a7e4d46e3e.md) 创建两个 FC 事件函数：

1. **视频理解函数**：`pip install alibabacloud-tea-openapi-sse==1.0.2 -t .`，通过 `call_sse_api_async` 消费 SSE，返回 `{'videoContent': ...}`。
2. **一键成片函数**：`pip install alibabacloud-tea-openapi -t .`，提交任务后按固定间隔轮询（示例：15s 一次，最长 1800s），返回 `{'outputUrl': ...}`。

再由云工作流串联：长视频 → 视频理解生成短视频脚本 → 脚本 + 原视频送入一键成片 → 输出短视频。

> **注意**：`pip install ... -t .` 末尾的 `.` 表示安装到当前目录，遗漏会导致 FC 运行时找不到依赖。

### 方式二：百炼工作流集成（异步双函数）

参见 [阿里云百炼工作流集成视频理解最佳实践](../../raw/_short/best-practices-for-workflow-integration-video-un-80b790f267a1f67e.md)：

1. 创建两个 FC 事件函数 `SubmitVideoAnalysisTask` 与 `GetVideoAnalysisTask`，请求处理程序分别为 `FCVideoAnalysisTask.submit_video_analysis_task` 和 `FCVideoAnalysisTask.get_video_analysis_task`；依赖 `alibabacloud_endpoint_util alibabacloud_tea_openapi alibabacloud_quanmiaolightapp20240801`（也可用自定义层安装）。
2. 在百炼新建任务型工作流，导入官方视频理解工作流模板 ZIP。
3. 将"提交异步任务""查询异步任务结果"两个节点分别关联上述函数。
4. 可选：把工作流**发布为组件**，供其他智能体/工作流复用；官方提供串行与并行两种组件示例，批量视频处理优先选并行组件。

### 方式三：Java 服务端直连（VOC）

Maven 引入 `alibabacloud-aimiaobi20230801`、`alibabacloud-dataanalysisgbi20240823` 及 fastjson2 等依赖，使用 `AsyncClient` + `StaticCredentialProvider`，`CompletableFuture.get()` 获取结果，适合已有 Java 业务系统批量处理工单数据。

## 限制与注意事项

- **视频时长**：工作流集成方案当前支持的视频时长**不超过 3 分钟**。
  > **注意**：长视频剪短视频场景以"长视频"为输入，与工作流方案的 3 分钟限制不一致，两者可处理时长上限应以各自链路的实际能力为准，长视频场景建议先做分片或抽帧预处理。
- **运行时版本不统一**：一键成片/视频理解 SSE 示例使用 **Python 3.10**，工作流集成示例使用 **Python 3.12**。
  > **注意**：请按所选示例的 SDK 与运行时配套配置，跨版本混用可能出现依赖编译或兼容问题。
- **超时配置冲突**：FC 函数超时建议 600s，但一键成片示例的最大轮询等待为 1800s。
  > **注意**：同步轮询超过函数超时会被强制中断，长耗时任务应改为异步任务 + 工作流轮询节点，或将函数超时调至大于最大等待时间。
- **地域与 Endpoint**：示例统一使用 `cn-beijing`（`quanmiaolightapp.cn-beijing.aliyuncs.com`、`aimiaobi.cn-beijing.aliyuncs.com`），VOC 代码注释中出现的 `aimiaobi.cn-hangzhou.aliyuncs.com` 仅为备选说明，需与业务空间所在地域保持一致。
- **凭证安全**：示例中的 AK/SK 为占位符，切勿硬编码进代码仓库。FC 内优先使用 `context.credentials`（含 STS Token）；注意 `workspace_id` 并非凭证字段，需通过事件入参或环境变量单独传入。
- **SDK 版本**：Java SDK 版本号需到 OpenAPI 门户查询最新版本后替换，`<version>取最新版本</version>` 为占位写法。
- **结果解析健壮性**：SSE 流中可能出现非 JSON 数据帧，示例已捕获 `json.JSONDecodeError` 并跳过，自行实现时不要省略该分支。
- **产物地址时效**：一键成片返回的 `TmpUrl` 为临时地址，需及时转存；如需长期留存可开启 `SaveToGeneratedContent`。

## 来源文档

- [应用视频理解和一键成片的最佳实践](../../raw/_short/best-practices-for-applying-video-understanding--bb9cc3a7e4d46e3e.md) · [官网](https://help.aliyun.com/zh/model-studio/best-practices-for-applying-video-understanding-and-one-click-film)
- [挖掘VOC信息和数据分析的最佳实践](../../raw/_short/best-practices-for-mining-voc-information-and-da-59f6b0b268f73474.md) · [官网](https://help.aliyun.com/zh/model-studio/best-practices-for-mining-voc-information-and-data-analysis)
- [最佳实践](../../raw/_short/light-application-best-practices-348bcb465de2d10f.md) · [官网](https://help.aliyun.com/zh/model-studio/light-application-best-practices)
- [阿里云百炼工作流集成视频理解最佳实践](../../raw/_short/best-practices-for-workflow-integration-video-un-80b790f267a1f67e.md) · [官网](https://help.aliyun.com/zh/model-studio/best-practices-for-workflow-integration-video-understanding)


