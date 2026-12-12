# agent development light application best practices

全妙轻应用（Quanmiao Light Application）系列的最佳实践，围绕三类典型场景展开：长视频剪短视频与一键成片、在百炼工作流中集成视频理解、以及 VOC 信息挖掘与结构化数据分析。这些方案的共同模式是「轻应用 API 负责非结构化内容理解 → 函数计算（FC）封装调用 → 百炼工作流/下游产品消费结果」，开发者可按需替换 Prompt 模板与模型 ID 复用同一套骨架。本页汇总各方案的依赖、关键参数、接入步骤与已知限制，索引见 [最佳实践](../../raw/_short/light-application-best-practices-348bcb465de2d10f.md)。

## 场景与能力对照

| 场景 | 核心轻应用/产品 | 调用方式 | 主要产物 |
| --- | --- | --- | --- |
| 长视频剪短视频、视频模仿 | 影视传媒视频理解 + 全妙一键成片 | FC 事件函数（Python）+ 云工作流 | 短视频脚本、成片 URL |
| 工作流内视频理解 | 影视传媒视频理解 | FC 提交/查询双函数 + 百炼工作流节点 | 视频理解文本结果 |
| VOC 打标与数据分析 | 全妙-泛企业 VOC 挖掘 + 析言 GBI | Java 异步 SDK | 结构化标签明细、ChatBI 分析 |

## 前置开通与权限

- **百炼应用广场**：按场景开通「影视传媒视频理解」或「全妙-泛企业 VOC 挖掘」。
- **全妙规格**：一键成片需要 **全妙-团队标准版或以上**；VOC 场景需额外开通 **析言 GBI**。
- **云产品**：长视频剪短视频链路需开通 **云工作流（FnF）** 与 **函数计算（FC）**；工作流集成方案至少需要 FC。
- **凭证**：AccessKey ID / AccessKey Secret、WorkspaceId（业务空间 ID）。
- **RAM 授权**：VOC + GBI 场景的 RAM 用户需附加 `AliyunDataAnalysisGBIFullAccess` 策略。

## 关键参数

### 视频理解（同步 SSE）

参见 [应用视频理解和一键成片的最佳实践](../../raw/_short/best-practices-for-applying-video-understanding--bb9cc3a7e4d46e3e.md)。

| 项 | 值 |
| --- | --- |
| Endpoint | `quanmiaolightapp.cn-beijing.aliyuncs.com` |
| Action / Version | `RunVideoAnalysis` / `2024-08-01` |
| Pathname | `/{workspaceId}/quanmiao/lightapp/runVideoAnalysis` |
| 协议 / 方法 / 风格 | HTTPS / POST / RPC，`auth_type=AK` |
| 请求体 / 响应体 | `formData` / `sse` |
| SDK | `alibabacloud-tea-openapi-sse==1.0.2` |

请求体字段：

- `videoUrl`：待分析视频地址。
- `videoModelId`：视觉理解模型，示例为 `qwen3-vl-plus`。
- `videoModelCustomPromptTemplate`：VL 阶段自定义 Prompt（画面理解）。
- `modelCustomPromptTemplate`：LLM 阶段自定义 Prompt（如生成短视频脚本）。

结果从 SSE 事件流中提取：当 `header.event == "task-finished"` 时，读取 `payload.output.videoGenerateResult.text`。

### 一键成片（异步提交 + 轮询）

| 项 | 值 |
| --- | --- |
| Endpoint | `aimiaobi.cn-beijing.aliyuncs.com` |
| Action / Version | `SubmitSmartClipTask`、`GetSmartClipTask` / `2023-08-01` |
| 响应体 | `json` |
| SDK | `alibabacloud-tea-openapi` |

- `InputConfig.VideoIds`：`[{"Type":"url","Id":videoUrl}]`。
- `InputConfig.SpeechTexts`：口播/脚本文本数组，通常填入视频理解产出的短视频脚本。
- `OutputConfig`：`FileName`（支持 `{index}` 占位）、`SaveToGeneratedContent`。
- 提交返回 `Data.TaskId`；轮询 `Data.Status == "SUCCESSED"` 后取 `Data.SubJobs[0].FileAttr.TmpUrl`。

### 工作流集成（异步双函数）

参见 [阿里云百炼工作流集成视频理解最佳实践](../../raw/_short/best-practices-for-workflow-integration-video-un-80b790f267a1f67e.md)。

- 依赖：`alibabacloud_endpoint_util`、`alibabacloud_tea_openapi`、`alibabacloud_quanmiaolightapp20240801`（也可用 FC「自定义层」安装）。
- 两个事件函数与请求处理程序：
  - `SubmitVideoAnalysisTask` → `FCVideoAnalysisTask.submit_video_analysis_task`
  - `GetVideoAnalysisTask` → `FCVideoAnalysisTask.get_video_analysis_task`
- 可自行调整的入参：`prompt` 模板、`modelId`，以及 AK/SK、`workspaceId`。

### VOC 挖掘（Java 异步 SDK）

参见 [挖掘VOC信息和数据分析的最佳实践](../../raw/_short/best-practices-for-mining-voc-information-and-da-59f6b0b268f73474.md)。

- Maven 依赖：`alibabacloud-dataanalysisgbi20240823`、`alibabacloud-aimiaobi20230801`（取最新版本），辅以 `fastjson2`、`lombok`、`junit-jupiter`。
- 客户端：`AsyncClient` + `StaticCredentialProvider`，`SignatureVersion.V3`，HTTPS，Endpoint `aimiaobi.cn-beijing.aliyuncs.com`。
- 主接口：`SubmitEnterpriseVocAnalysisTask` 提交 → 轮询任务 → `ListAnalysisTagDetailByTaskId` 拉取标签明细。
- 任务 JSON 关键字段：
  - `MaterialType`：素材类型，示例 `dialogue`（客服对话）。
  - `ModelId`：示例 `qwen-max`。
  - `TaskType`：示例 `lightAppSass`。
  - `ContentTags[]`：标签定义，含 `TagName`、`TagDefinePrompt`（标签语义）、`TagValueDefinePrompt`（枚举候选值，如「正向,中立,负向」）、`TagTaskType`（`singleTagValue` / `multiTagValues` / `summaryAndOverview`）。
  - `Contents[]`：`Text`（原始工单/对话文本）+ `ExtraInfo`（补充上下文）。

## 使用方式

### 长视频剪短视频

1. 创建两个 FC 事件函数：**视频理解函数**（SSE SDK，流式读取脚本）与**一键成片函数**（提交 + 轮询）。
2. 视频理解函数入参：`videoUrl`、`vlPrompt`、`llmPrompt`；输出 `{"videoContent": ...}`。
3. 一键成片函数入参：`videoUrl`、`speech`（上游脚本）；输出 `{"outputUrl": ...}`。
4. 用云工作流串联两个函数，实现「长视频 → 脚本 → 短视频」的自动化链路。

依赖安装示例（在 FC 代码编辑页 Terminal 执行）：

```bash
pip install alibabacloud-tea-openapi-sse==1.0.2 -t .
pip install alibabacloud-tea-openapi -t .
```

### 百炼工作流集成视频理解

1. 在 FC 创建提交/查询两个事件函数，上传示例 ZIP 或自行实现，安装依赖。
2. 在百炼创建工作流应用，导入「全妙-视频理解-工作流模板」。
3. 将「视频理解-提交异步任务」「视频理解-查询异步任务结果」两个节点分别关联到对应 FC 函数。
4. 可选：把工作流**发布为组件**，供其他智能体/工作流复用；官方提供**串行**与**并行**两种组件示例，批量视频处理优先选并行模板。

### VOC 洞察闭环

1. 用 VOC 挖掘接口对海量非结构化工单/对话批量打标，标签体系通过 `ContentTags` 自定义（产品反馈、服务评价、需求痛点、竞品比较、品牌口碑，以及业务字段如问题类型多级标签、故障件、经销商等）。
2. 轮询任务成功后拉取标签明细，落成结构化表。
3. 将结构化标签数据接入析言 GBI，通过 ChatBI 做实时标签分析与洞察。

## 限制与注意事项

- **视频时长**：工作流集成方案当前支持的视频时长 **不超过 3 分钟**。

> **注意**：3 分钟限制出自工作流集成方案的 FAQ，而「长视频剪短视频」方案面向长视频输入。两者约束口径不一致，长链路场景请以实际接口返回为准，或先做分片处理。

- **运行时版本不一致**：

> **注意**：一键成片方案示例使用 **Python 3.10**，工作流集成方案要求 **Python 3.12**。两套示例代码不可直接混用同一函数环境，迁移时需校验 SDK 兼容性。

- **函数超时与轮询时长冲突**：

> **注意**：一键成片函数建议超时 600s，但示例轮询逻辑 `max_wait_time = 1800`（每 15s 一次）。实际执行会先被 FC 超时中断。请将函数超时调大，或改为「提交函数 + 独立查询函数」的异步模式（参考工作流集成方案）。

- **Endpoint 与注释不一致**：

> **注意**：VOC 示例代码注释写的是 `aimiaobi.cn-hangzhou.aliyuncs.com`，实际赋值为 `aimiaobi.cn-beijing.aliyuncs.com`。请以代码中的实际 Endpoint 为准，并与 WorkspaceId 所在地域保持一致。

- **凭证字段**：示例从 `context.credentials` 读取 `workspace_id`，但 FC 上下文凭证通常只包含 AK/SK/SecurityToken。`workspaceId` 建议通过环境变量或事件入参显式传入。
- **依赖安装**：`pip install ... -t .` 末尾的 `.` 表示安装到当前目录，遗漏会导致 FC 找不到依赖。
- **文档笔误**：一键成片函数章节写的是「安装视频理解轻应用的 SDK」，实际应安装 `alibabacloud-tea-openapi`；VOC 的 `pom.xml` 示例中 `alibabacloud-aimiaobi20230801` 缺少 `<dependency>` 包裹标签，复制后需补全。
- **安全**：不要在代码中硬编码 AK/SK。示例中的静态凭证仅供演示，生产环境建议使用 STS 临时凭证或 FC 服务角色。
- **状态枚举**：一键成片成功状态拼写为 `SUCCESSED`（非 `SUCCEEDED`），判断时勿自行"纠正"。
- **Prompt 与模型可替换**：`videoModelId` / `ModelId` / 各类 Prompt 模板均为可调参数，切换模型时请对照百炼模型列表确认可用性。

## 来源文档

- [最佳实践](../../raw/_short/light-application-best-practices-348bcb465de2d10f.md) · [官网](https://help.aliyun.com/zh/model-studio/light-application-best-practices)
- [应用视频理解和一键成片的最佳实践](../../raw/_short/best-practices-for-applying-video-understanding--bb9cc3a7e4d46e3e.md) · [官网](https://help.aliyun.com/zh/model-studio/best-practices-for-applying-video-understanding-and-one-click-film)
- [阿里云百炼工作流集成视频理解最佳实践](../../raw/_short/best-practices-for-workflow-integration-video-un-80b790f267a1f67e.md) · [官网](https://help.aliyun.com/zh/model-studio/best-practices-for-workflow-integration-video-understanding)
- [挖掘VOC信息和数据分析的最佳实践](../../raw/_short/best-practices-for-mining-voc-information-and-da-59f6b0b268f73474.md) · [官网](https://help.aliyun.com/zh/model-studio/best-practices-for-mining-voc-information-and-data-analysis)


