# agent development light application best practices

全妙轻应用（QuanMiao Light Application）系列提供视频理解、一键成片、企业 VOC 挖掘等开箱即用的能力，开发者可通过 OpenAPI 将其嵌入自有系统、函数计算（FC）或百炼工作流中。本页汇总官方三篇最佳实践的技术要点：所需开通的产品、核心接口与参数、三种典型集成方式，以及落地时的限制与坑点。完整索引见 [最佳实践](../../raw/_short/light-application-best-practices-348bcb465de2d10f.md)。

## 一、场景与方案总览

| 场景 | 组合能力 | 集成形态 | 参考文档 |
| --- | --- | --- | --- |
| 长视频剪短视频 / 视频模仿 | 影视传媒视频理解 + 全妙一键成片 | 云工作流 + 2 个 FC 函数 | [应用视频理解和一键成片的最佳实践](../../raw/_short/best-practices-for-applying-video-understanding--bb9cc3a7e4d46e3e.md) |
| VOC 打标 + ChatBI 分析 | 全妙-泛企业 VOC 挖掘 + 析言 GBI | Java SDK 直调（异步任务 + 轮询） | [挖掘VOC信息和数据分析的最佳实践](../../raw/_short/best-practices-for-mining-voc-information-and-da-59f6b0b268f73474.md) |
| 工作流中调用视频理解 | 视频理解 API | 百炼 Workflow + FC 函数节点（可发布为组件） | [阿里云百炼工作流集成视频理解最佳实践](../../raw/_short/best-practices-for-workflow-integration-video-un-80b790f267a1f67e.md) |

## 二、前置条件

**通用**

- 开通阿里云百炼；获取 `AccessKey ID` / `AccessKey Secret` 与 `WorkspaceId`。
- 建议使用 STS 临时凭证而非硬编码 AK/SK；FC 场景可直接从 `context.credentials` 取 `access_key_id`、`access_key_secret`、`security_token`。

**按场景额外开通**

- 视频剪辑链路：应用广场「影视传媒视频理解」、全妙**团队标准版或以上**（一键成片）、云工作流（FnF）、函数计算（FC）。
- VOC 链路：「全妙-泛企业 VOC 挖掘」、析言 GBI；RAM 用户需授予 `AliyunDataAnalysisGBIFullAccess` 权限策略。
- 工作流集成：百炼账号 + 函数计算。

## 三、关键接口与参数

### 3.1 视频理解（SSE 流式）

| 项 | 值 |
| --- | --- |
| Endpoint | `quanmiaolightapp.cn-beijing.aliyuncs.com` |
| Action / Version | `RunVideoAnalysis` / `2024-08-01` |
| Pathname | `/{workspaceId}/quanmiao/lightapp/runVideoAnalysis` |
| 协议 / 方法 | HTTPS / POST，`req_body_type=formData`，`body_type=sse` |
| SDK | `alibabacloud-tea-openapi-sse==1.0.2` |

请求体核心字段：

- `videoUrl`：待分析视频地址。
- `videoModelId`：视觉理解模型，示例为 `qwen3-vl-plus`。
- `videoModelCustomPromptTemplate`：VL 阶段的自定义 Prompt（画面理解）。
- `modelCustomPromptTemplate`：LLM 阶段的自定义 Prompt（如生成短视频脚本）。

响应为 SSE 事件流，需解析 `header.event`，在 `task-finished` 时读取 `payload.output.videoGenerateResult.text`。

### 3.2 一键成片（异步提交 + 轮询）

| 项 | 值 |
| --- | --- |
| Endpoint | `aimiaobi.cn-beijing.aliyuncs.com` |
| Action / Version | `SubmitSmartClipTask`、`GetSmartClipTask` / `2023-08-01` |
| SDK | `alibabacloud-tea-openapi` |

- `InputConfig.VideoIds`：`[{"Type":"url","Id":<长视频 URL>}]`
- `InputConfig.SpeechTexts`：口播/脚本文本数组，即视频理解产出的短视频脚本。
- `OutputConfig`：`FileName`（支持 `test_{index}`）、`SaveToGeneratedContent`。
- 提交返回 `Data.TaskId`；轮询 `Data.Status == "SUCCESSED"` 后取 `Data.SubJobs[0].FileAttr.TmpUrl`。
- 示例轮询策略：间隔 15s，最长等待 1800s。

### 3.3 企业 VOC 挖掘（Java 异步 SDK）

| 项 | 值 |
| --- | --- |
| Endpoint | `aimiaobi.cn-beijing.aliyuncs.com` |
| 接口 | `SubmitEnterpriseVocAnalysisTask`、`ListAnalysisTagDetailByTaskId` |
| SDK | `alibabacloud-aimiaobi20230801`、`alibabacloud-dataanalysisgbi20240823` |
| 签名 | `SignatureVersion.V3`，协议 HTTPS |

任务 JSON 主要字段：

- `MaterialType`：如 `dialogue`（工单对话）。
- `ModelId`：如 `qwen-max`。
- `TaskType`：`lightAppSass`。
- `Contents[]`：`Text`（原始文本）+ `ExtraInfo`（补充说明）。
- `ContentTags[]`：标签体系定义，每项含
  - `TagName`：标签名（支持「问题类型一级/二级/三级标签」这类层级设计）；
  - `TagDefinePrompt`：标签语义定义；
  - `TagValueDefinePrompt`：枚举候选值（如 `正向,中立,负向`、`是,否`），留空表示开放抽取；
  - `TagTaskType`：`singleTagValue` / `multiTagValues` / `summaryAndOverview`。

流程：提交任务 → 轮询任务状态 → `ListAnalysisTagDetailByTaskId` 拉取结构化标签明细 → 写入数据表交由析言 GBI 做 ChatBI 分析。

## 四、使用方式

### 4.1 云工作流串联「视频理解 → 一键成片」

1. 创建两个 FC 事件函数（Python 3.10，超时 600s）：
   - 视频理解函数：`pip install alibabacloud-tea-openapi-sse==1.0.2 -t .`，入参 `videoUrl` / `vlPrompt` / `llmPrompt`，返回 `{"videoContent": <脚本文本>}`。
   - 一键成片函数：`pip install alibabacloud-tea-openapi -t .`，入参 `videoUrl` / `speech`，返回 `{"outputUrl": <成片临时地址>}`。
2. 用云工作流编排：长视频 URL → 视频理解函数产出脚本 → 脚本 + 原视频送入一键成片函数 → 输出短视频 URL。

> **注意**：安装命令末尾的 `.` 表示安装到当前目录，遗漏会导致 FC 运行时找不到依赖。

### 4.2 百炼工作流集成视频理解

1. 在 FC 创建两个事件函数（**Python 3.12**，可用官方 `FCVideoAnalysisTask.zip` 上传）：
   - `SubmitVideoAnalysisTask`，处理程序 `FCVideoAnalysisTask.submit_video_analysis_task`；
   - `GetVideoAnalysisTask`，处理程序 `FCVideoAnalysisTask.get_video_analysis_task`。
2. 安装依赖：`pip3 install alibabacloud_endpoint_util alibabacloud_tea_openapi alibabacloud_quanmiaolightapp20240801 -t .`，或以「自定义层」方式挂载。
3. 在百炼创建工作流应用，导入官方「全妙-视频理解-工作流模板.zip」，将「提交异步任务」「查询异步任务结果」两个节点分别关联上述函数。
4. 可选：将工作流**发布为组件**，供其他智能体/工作流复用；官方另提供串行、并行两种组件示例包，多视频批量处理可用并行版本。

### 4.3 Java 直调 VOC + GBI

在 Maven `pom.xml` 中引入 `alibabacloud-aimiaobi20230801`（取最新版本）、`alibabacloud-dataanalysisgbi20240823`、`fastjson2`、`lombok` 等依赖，使用 `AsyncClient` + `StaticCredentialProvider` 构造客户端，按「提交—轮询—拉明细」三步执行。详见 [挖掘VOC信息和数据分析的最佳实践](../../raw/_short/best-practices-for-mining-voc-information-and-da-59f6b0b268f73474.md)。

## 五、限制与注意事项

> **注意**：**视频时长限制存在冲突**。[阿里云百炼工作流集成视频理解最佳实践](../../raw/_short/best-practices-for-workflow-integration-video-un-80b790f267a1f67e.md) 明确「目前支持处理的视频时长不超过 3 分钟」，而剪辑实践以「长视频剪短视频」为目标。落地前请按 3 分钟上限评估，或先自行分段/抽帧预处理，不要假设可直接投喂长片。

> **注意**：**函数超时与轮询时长不匹配**。一键成片示例函数超时配置为 600s，但内部轮询最长等待 1800s，超过 600s 会被 FC 强制中断。请将函数超时调至 ≥1800s，或改为「提交任务」与「查询结果」分离的异步编排（参考工作流集成方案的双函数设计）。

> **注意**：**运行时与 SDK 版本不统一**。剪辑实践使用 Python 3.10 + 通用 `alibabacloud-tea-openapi(-sse)` 手工拼装 API；工作流集成实践使用 Python 3.12 + 产品化 SDK `alibabacloud_quanmiaolightapp20240801`。新项目建议优先采用产品化 SDK 与 Python 3.12，旧示例代码需自行核对兼容性。

> **注意**：**Endpoint 与注释不一致**。VOC 示例代码注释写的是 `aimiaobi.cn-hangzhou.aliyuncs.com`，实际赋值为 `aimiaobi.cn-beijing.aliyuncs.com`；FC 控制台链接也指向杭州地域。请以代码中的 `cn-beijing` 为准，并保证百炼业务空间、FC 函数与 Endpoint 地域一致。

> **注意**：**VOC 文档的 Maven 片段有语法缺失**。`alibabacloud-aimiaobi20230801` 依赖块缺少外层 `<dependency>` 开闭标签，直接复制会导致 `pom.xml` 解析失败，需手动补全。

其他要点：

- **凭证安全**：示例中的 AK/SK 为占位符，切勿硬编码进代码仓库；FC 场景优先使用 `context.credentials` 的 STS 临时凭证。示例代码从 `creds.workspace_id` 取值，实际 `credentials` 并不包含业务空间 ID，需通过环境变量或事件入参单独传入。
- **Prompt 决定产出质量**：视频理解的 `videoModelCustomPromptTemplate`（看画面）与 `modelCustomPromptTemplate`（写脚本）职责分离；一键成片的 `SpeechTexts` 必须与期望时长、节奏匹配。
- **VOC 标签设计**：枚举型标签务必填写 `TagValueDefinePrompt`，否则模型自由生成会造成后续 GBI 分析口径不一致；层级标签需在 `TagDefinePrompt` 中显式描述父子归属关系。
- **产物地址为临时 URL**：一键成片返回的 `TmpUrl` 有时效性，需及时转存至 OSS 或自有存储。
- **解析健壮性**：SSE 流中可能出现非 JSON 数据帧，示例已对 `json.JSONDecodeError` 做跳过处理，生产环境应补充重试与超时兜底。

## 来源文档

- [最佳实践](../../raw/_short/light-application-best-practices-348bcb465de2d10f.md) · [官网](https://help.aliyun.com/zh/model-studio/light-application-best-practices)
- [应用视频理解和一键成片的最佳实践](../../raw/_short/best-practices-for-applying-video-understanding--bb9cc3a7e4d46e3e.md) · [官网](https://help.aliyun.com/zh/model-studio/best-practices-for-applying-video-understanding-and-one-click-film)
- [挖掘VOC信息和数据分析的最佳实践](../../raw/_short/best-practices-for-mining-voc-information-and-da-59f6b0b268f73474.md) · [官网](https://help.aliyun.com/zh/model-studio/best-practices-for-mining-voc-information-and-data-analysis)
- [阿里云百炼工作流集成视频理解最佳实践](../../raw/_short/best-practices-for-workflow-integration-video-un-80b790f267a1f67e.md) · [官网](https://help.aliyun.com/zh/model-studio/best-practices-for-workflow-integration-video-understanding)


