# agent development light application best practices

全妙轻应用系列提供视频理解、一键成片、VOC 挖掘等开箱即用的 AI 能力，开发者可通过 API 将其集成到自有业务流程中。本文汇总三类典型场景的最佳实践：长视频剪短视频、VOC 信息挖掘与数据分析、百炼工作流集成视频理解，涵盖所需产品开通、关键参数配置及代码调用方式。

---

## 支持的轻应用能力与模型

| 轻应用 | 核心能力 | 默认/示例模型 | API 版本 |
|--------|---------|-------------|----------|
| 影视传媒视频理解 | 视频内容分析、脚本生成 | `qwen3-vl-plus`（视觉）+ LLM prompt | `2024-08-01` |
| 一键成片（全妙） | 基于脚本自动剪辑短视频 | — | `2023-08-01` |
| 泛企业 VOC 挖掘 | 非结构化文本标签提取 | `qwen-max` | `2023-08-01` |
| 析言 GBI | 结构化数据 ChatBI 分析 | — | `2024-08-23` |

视频理解的视觉模型可通过 `videoModelId` 参数切换，支持百炼平台上的其他视觉模型。VOC 挖掘的 `ModelId` 同样可自定义。

---

## 场景一：长视频剪短视频

详细步骤参见 [应用视频理解和一键成片的最佳实践](../../raw/_short/best-practices-for-applying-video-understanding--bb9cc3a7e4d46e3e.md)。

### 整体流程

```
长视频 → 视频理解轻应用(分析+生成脚本) → 一键成片(脚本+原视频→短视频)
```

### 需要开通的产品

- **阿里云百炼** > 应用广场 > 影视传媒视频理解
- **全妙 - 团队标准版或以上** > 一键成片
- **云工作流**（编排调度）
- **函数计算 FC**（承载 API 调用逻辑）

### 关键参数

**视频理解函数：**

| 参数 | 说明 |
|------|------|
| `videoUrl` | 待分析的长视频 URL |
| `videoModelId` | 视觉模型 ID，如 `qwen3-vl-plus` |
| `videoModelCustomPromptTemplate` | 视觉模型的自定义 prompt |
| `modelCustomPromptTemplate` | LLM 的自定义 prompt（用于生成短视频脚本） |
| `workspace_id` | 百炼业务空间 ID |

- SDK：`alibabacloud-tea-openapi-sse==1.0.2`（SSE 流式响应）
- Endpoint：`quanmiaolightapp.cn-beijing.aliyuncs.com`
- Action：`RunVideoAnalysis`
- 函数超时建议：**600s**

**一键成片函数：**

| 参数 | 说明 |
|------|------|
| `videoUrl` | 原始长视频 URL |
| `speech` | 视频理解生成的短视频脚本文本 |
| `WorkspaceId` | 百炼业务空间 ID |

- SDK：`alibabacloud-tea-openapi`
- Endpoint：`aimiaobi.cn-beijing.aliyuncs.com`
- Action：`SubmitSmartClipTask`（提交）/ `GetSmartClipTask`（轮询）
- 轮询间隔：15s，最大等待：1800s
- 任务成功状态值：`SUCCESSED`

### 鉴权方式

两个函数均通过函数计算的 `context.credentials` 获取临时 AK/SK/Token（STS），避免硬编码密钥。需确保 FC 服务角色拥有对应 API 的调用权限。

---

## 场景二：VOC 信息挖掘与数据分析

详细步骤参见 [挖掘VOC信息和数据分析的最佳实践](../../raw/_short/best-practices-for-mining-voc-information-and-da-59f6b0b268f73474.md)。

### 整体流程

```
非结构化 VOC 数据(工单/对话) → 泛企业 VOC 挖掘(标签提取) → 结构化标签数据 → 析言 GBI(ChatBI 分析)
```

### 前提条件

- 开通 **全妙 - 泛企业 VOC 挖掘** 和 **析言 GBI**
- RAM 用户需添加 `AliyunDataAnalysisGBIFullAccess` 权限策略
- 获取 WorkspaceID、AccessKey ID / Secret

### 关键参数（VOC 挖掘）

核心接口：`SubmitEnterpriseVocAnalysisTask`

| 参数 | 说明 |
|------|------|
| `MaterialType` | 素材类型，如 `dialogue`（对话） |
| `ModelId` | 使用的 LLM，如 `qwen-max` |
| `TaskType` | 任务类型，如 `lightAppSass` |
| `ContentTags` | 标签定义数组（见下文） |
| `Contents` | 待分析的内容数组，含 `Text` 和 `ExtraInfo` |

**标签定义结构（`ContentTags` 中的每项）：**

| 字段 | 说明 |
|------|------|
| `TagName` | 标签名称，如"产品反馈-产品名称" |
| `TagDefinePrompt` | 标签含义的自然语言描述 |
| `TagTaskType` | `singleTagValue`（单选）/ `multiTagValues`（多选）/ `summaryAndOverview`（摘要） |
| `TagValueDefinePrompt` | 预设枚举值（逗号分隔），为空则由模型自由生成 |

### SDK 依赖（Java）

```xml
<dependency>
  <groupId>com.aliyun</groupId>
  <artifactId>alibabacloud-aimiaobi20230801</artifactId>
  <version>最新版本</version>
</dependency>
<dependency>
  <groupId>com.aliyun</groupId>
  <artifactId>alibabacloud-dataanalysisgbi20240823</artifactId>
  <version>1.0.0</version>
</dependency>
```

调用模式为异步提交 + 轮询：先调用 `SubmitEnterpriseVocAnalysisTask` 获取 `taskId`，轮询任务完成后通过 `ListAnalysisTagDetailByTaskId` 获取标签明细。

---

## 场景三：百炼工作流集成视频理解

详细步骤参见 [阿里云百炼工作流集成视频理解最佳实践](../../raw/_short/best-practices-for-workflow-integration-video-un-80b790f267a1f67e.md)。

### 整体流程

```
百炼工作流节点 → FC 函数(提交视频分析任务) → FC 函数(轮询结果) → 后续节点处理
```

### 操作步骤概要

1. **创建两个 FC 事件函数**：`SubmitVideoAnalysisTask`（提交）和 `GetVideoAnalysisTask`（查询），运行环境 Python 3.12。
2. **安装依赖**：`pip3 install alibabacloud_endpoint_util alibabacloud_tea_openapi alibabacloud_quanmiaolightapp20240801 -t .`
3. **创建百炼工作流**，导入官方模板 ZIP，将两个函数节点分别关联到对应 FC 函数。
4. **可选**：将工作流发布为组件，供其他智能体或工作流复用；支持串行和并行两种组件模式。

### 与场景一的差异

| 对比项 | 场景一（云工作流） | 场景三（百炼工作流） |
|--------|------------------|-------------------|
| 编排引擎 | 阿里云云工作流（FnF） | 百炼可视化工作流 |
| SDK | `alibabacloud-tea-openapi-sse`（SSE 流式） | `alibabacloud_quanmiaolightapp20240801`（异步提交+轮询） |
| Python 版本 | 3.10 | 3.12 |
| 是否包含一键成片 | 是 | 否（仅视频理解） |

> **注意**：场景一使用 SSE 流式 SDK 同步等待结果，场景三使用异步提交+轮询模式，两者的 SDK 包和调用方式不同。集成时请根据实际编排引擎选择对应方案，不要混用。

---

## 限制与注意事项

1. **视频时长限制**：当前视频理解支持处理的视频时长**不超过 3 分钟**。长视频场景需自行做预处理或分段。
2. **函数超时配置**：视频理解和一键成片的 FC 函数超时建议设为 **600s**；一键成片内部轮询最大等待 1800s，需确保外层编排的超时大于此值。
3. **SDK 安装路径**：在 FC 中安装依赖时，`pip install ... -t .` 末尾的 `.` 不可遗漏，否则依赖不会安装到函数代码目录。
4. **鉴权安全**：生产环境务必使用 STS 临时凭证（通过 FC context.credentials 获取），不要在代码中硬编码 AK/SK。
5. **Endpoint 区域**：视频理解和一键成片的 Endpoint 均为 `cn-beijing`，请确保 FC 函数部署在对应区域或网络可达。
6. **VOC 标签设计**：`TagValueDefinePrompt` 为空时模型自由生成标签值，填写枚举值（逗号分隔）则限定输出范围。合理设计标签层级和枚举可显著提升提取准确率。

## 来源文档

- [最佳实践](../../raw/_short/light-application-best-practices-348bcb465de2d10f.md) · [官网](https://help.aliyun.com/zh/model-studio/light-application-best-practices)
- [应用视频理解和一键成片的最佳实践](../../raw/_short/best-practices-for-applying-video-understanding--bb9cc3a7e4d46e3e.md) · [官网](https://help.aliyun.com/zh/model-studio/best-practices-for-applying-video-understanding-and-one-click-film)
- [挖掘VOC信息和数据分析的最佳实践](../../raw/_short/best-practices-for-mining-voc-information-and-da-59f6b0b268f73474.md) · [官网](https://help.aliyun.com/zh/model-studio/best-practices-for-mining-voc-information-and-data-analysis)
- [阿里云百炼工作流集成视频理解最佳实践](../../raw/_short/best-practices-for-workflow-integration-video-un-80b790f267a1f67e.md) · [官网](https://help.aliyun.com/zh/model-studio/best-practices-for-workflow-integration-video-understanding)


