# agent development light application best practices

全妙轻应用系列提供视频理解、一键成片、VOC 挖掘等开箱即用的 AI 能力，开发者可通过 API 将其集成到函数计算、百炼工作流或自有业务系统中。本文汇总三大典型场景的最佳实践，涵盖环境准备、核心参数配置、调用流程及已知限制，帮助开发者快速完成端到端集成。

---

## 支持的轻应用与模型

| 轻应用 | 核心能力 | 推荐模型 |
|--------|---------|----------|
| 影视传媒视频理解 | 长视频内容分析、短视频脚本生成 | `qwen3-vl-plus`（视觉语言）、LLM 文本生成 |
| 一键成片（全妙） | 基于脚本自动剪辑合成短视频 | — |
| 泛企业 VOC 挖掘 | 非结构化客户反馈打标、标签提取 | `qwen-max` |
| 析言 GBI | 结构化数据的 ChatBI 实时分析 | — |

> **注意**：[应用视频理解和一键成片的最佳实践](../../raw/_short/best-practices-for-applying-video-understanding--bb9cc3a7e4d46e3e.md) 中视频理解函数使用 Python 3.10 + SSE SDK（`alibabacloud-tea-openapi-sse`），而 [阿里云百炼工作流集成视频理解最佳实践](../../raw/_short/best-practices-for-workflow-integration-video-un-80b790f267a1f67e.md) 中使用 Python 3.12 + 标准 SDK（`alibabacloud_quanmiaolightapp20240801`）。两种方案的运行时版本和依赖包不同，请根据实际集成方式选择对应方案，不要混用。

---

## 关键参数

### 视频理解 API（RunVideoAnalysis）

| 参数 | 说明 |
|------|------|
| `videoUrl` | 待分析视频的公网可访问 URL |
| `videoModelId` | 视觉语言模型 ID，如 `qwen3-vl-plus` |
| `videoModelCustomPromptTemplate` | 视觉模型的自定义 Prompt 模板 |
| `modelCustomPromptTemplate` | LLM 文本生成的自定义 Prompt 模板 |
| `workspaceId` | 百炼业务空间 ID |

- **Endpoint**：`quanmiaolightapp.cn-beijing.aliyuncs.com`
- **API 版本**：`2024-08-01`
- **响应格式**：SSE 流式，监听 `task-finished` 事件获取最终结果

### 一键成片 API（SubmitSmartClipTask / GetSmartClipTask）

| 参数 | 说明 |
|------|------|
| `InputConfig.VideoIds` | 视频素材列表，支持 URL 类型 |
| `InputConfig.SpeechTexts` | 短视频脚本文本（由视频理解生成） |
| `OutputConfig.FileName` | 输出文件名模板，如 `test_{index}` |
| `WorkspaceId` | 百炼业务空间 ID |

- **Endpoint**：`aimiaobi.cn-beijing.aliyuncs.com`
- **API 版本**：`2023-08-01`
- **任务轮询**：提交后每 15 秒查询状态，最大等待 1800 秒，状态为 `SUCCESSED` 时取 `SubJobs[0].FileAttr.TmpUrl`

### VOC 挖掘 API（SubmitEnterpriseVocAnalysisTask）

| 参数 | 说明 |
|------|------|
| `MaterialType` | 素材类型，如 `dialogue`（对话） |
| `ModelId` | 使用的模型，如 `qwen-max` |
| `TaskType` | 任务类型，如 `lightAppSass` |
| `ContentTags` | 标签定义数组，每项含 `TagName`、`TagDefinePrompt`、`TagTaskType`、`TagValueDefinePrompt` |
| `Contents` | 待分析内容数组，每项含 `Text` 和 `ExtraInfo` |

`TagTaskType` 取值：
- `singleTagValue`：单值标签（如情感正负向）
- `multiTagValues`：多值标签（如产品优缺点）
- `summaryAndOverview`：摘要概括类标签

---

## 使用方式

### 场景一：长视频剪短视频

整体流程：**长视频 → 视频理解生成脚本 → 一键成片输出短视频**。

详细步骤参见 [应用视频理解和一键成片的最佳实践](../../raw/_short/best-practices-for-applying-video-understanding--bb9cc3a7e4d46e3e.md)。

**需要开通的产品**：
1. 百炼应用广场 → 影视传媒视频理解
2. 全妙团队标准版或以上 → 一键成片
3. 云工作流（FnF）
4. 函数计算（FC）

**实施要点**：
- 创建两个 FC 事件函数（Python 3.10），超时均设为 **600 秒**
- 视频理解函数安装 `alibabacloud-tea-openapi-sse==1.0.2`，通过 SSE 异步接收分析结果
- 一键成片函数安装 `alibabacloud-tea-openapi`，采用提交+轮询模式
- 使用云工作流编排两个函数的串行调用
- AK/SK 建议通过 FC 的 `context.credentials`（STS 临时凭证）获取，避免硬编码

### 场景二：VOC 挖掘与数据分析

整体流程：**非结构化工单/对话 → VOC 标签提取 → 结构化数据入库 → 析言 GBI ChatBI 分析**。

详细步骤参见 [挖掘VOC信息和数据分析的最佳实践](../../raw/_short/best-practices-for-mining-voc-information-and-da-59f6b0b268f73474.md)。

**前提条件**：
- 开通全妙-泛企业 VOC 挖掘和析言 GBI
- RAM 用户需添加 `AliyunDataAnalysisGBIFullAccess` 权限策略
- 获取 WorkspaceID、AccessKey ID/Secret

**实施要点**：
- 使用 Java SDK（`alibabacloud-aimiaobi20230801` + `alibabacloud-dataanalysisgbi20240823`）
- 通过 `SubmitEnterpriseVocAnalysisTask` 提交挖掘任务，轮询完成后调用 `ListAnalysisTagDetailByTaskId` 获取标签明细
- 标签体系支持多级分类（如问题类型一级/二级/三级标签），可灵活自定义
- 结构化结果导入析言 GBI 后即可通过自然语言进行数据分析

### 场景三：百炼工作流集成视频理解

适用于在百炼工作流（Workflow）中以节点方式调用视频理解能力。

**实施要点**：
- 创建两个 FC 事件函数（**Python 3.12**）：`SubmitVideoAnalysisTask`（提交）和 `GetVideoAnalysisTask`（查询）
- 安装依赖：`alibabacloud_endpoint_util`、`alibabacloud_tea_openapi`、`alibabacloud_quanmiaolightapp20240801`
- 在百炼工作流编辑器中导入官方模板，将函数节点关联到对应 FC 函数
- 可将工作流发布为**组件**，供其他智能体或工作流复用
- 支持**串行**和**并行**两种组件调用模式

---

## 限制与注意事项

1. **视频时长限制**：当前视频理解支持处理的视频时长**不超过 3 分钟**，后续会扩展。
2. **函数超时配置**：视频理解和一键成片的 FC 函数超时建议设为 600 秒；一键成片内部轮询最大等待 1800 秒，需确保上层编排（云工作流/百炼工作流）的超时大于此值。
3. **凭证安全**：所有示例代码中的 AK/SK 仅为演示，生产环境务必使用 STS 临时凭证或 RAM 角色授权，禁止硬编码。
4. **SDK 安装路径**：FC 中 `pip install ... -t .` 末尾的 `.` 不可遗漏，否则依赖不会安装到函数代码目录。
5. **Endpoint 区域**：视频理解和一键成片的 Endpoint 均为 `cn-beijing`，请确保 FC 函数部署在相同区域或网络可达。

> **注意**：一键成片要求开通**全妙团队标准版或以上规格**，仅开通百炼基础账号不够。VOC 挖掘场景额外需要析言 GBI 的独立权限策略（`AliyunDataAnalysisGBIFullAccess`），请在集成前确认权限配置完整。

## 来源文档

- [最佳实践](../../raw/_short/light-application-best-practices-348bcb465de2d10f.md) · [官网](https://help.aliyun.com/zh/model-studio/light-application-best-practices)
- [应用视频理解和一键成片的最佳实践](../../raw/_short/best-practices-for-applying-video-understanding--bb9cc3a7e4d46e3e.md) · [官网](https://help.aliyun.com/zh/model-studio/best-practices-for-applying-video-understanding-and-one-click-film)
- [挖掘VOC信息和数据分析的最佳实践](../../raw/_short/best-practices-for-mining-voc-information-and-da-59f6b0b268f73474.md) · [官网](https://help.aliyun.com/zh/model-studio/best-practices-for-mining-voc-information-and-data-analysis)
- [阿里云百炼工作流集成视频理解最佳实践](../../raw/_short/best-practices-for-workflow-integration-video-un-80b790f267a1f67e.md) · [官网](https://help.aliyun.com/zh/model-studio/best-practices-for-workflow-integration-video-understanding)


