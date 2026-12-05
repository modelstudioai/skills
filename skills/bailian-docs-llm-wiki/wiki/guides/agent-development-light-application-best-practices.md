# agent development light application best practices

全妙轻应用系列提供视频理解、一键成片、VOC 挖掘等开箱即用的 AI 能力，开发者可通过 API 或工作流将其集成到自有业务中。本文汇总各场景的最佳实践，涵盖模型选择、关键参数配置、集成方式及已知限制，帮助开发者快速完成端到端的应用搭建。

---

## 支持的能力与模型

| 轻应用能力 | 核心 API | 推荐模型 | SDK / 协议 |
|---|---|---|---|
| 影视传媒视频理解 | `RunVideoAnalysis`（SSE） | `qwen3-vl-plus` | `alibabacloud-tea-openapi-sse` (Python) |
| 一键成片 | `SubmitSmartClipTask` / `GetSmartClipTask` | — | `alibabacloud-tea-openapi` (Python) |
| 泛企业 VOC 挖掘 | `SubmitEnterpriseVocAnalysisTask` / `ListAnalysisTagDetailByTaskId` | `qwen-max` | `alibabacloud-aimiaobi20230801` (Java) |
| 析言 GBI（ChatBI） | DataAnalysisGBI SDK | — | `alibabacloud-dataanalysisgbi20240823` (Java) |

> **注意**：[应用视频理解和一键成片的最佳实践](../../raw/_short/best-practices-for-applying-video-understanding--bb9cc3a7e4d46e3e.md) 中视频理解函数使用 Python 3.10 + SSE SDK，而 [阿里云百炼工作流集成视频理解最佳实践](../../raw/_short/best-practices-for-workflow-integration-video-un-80b790f267a1f67e.md) 中使用 Python 3.12 + `alibabacloud_quanmiaolightapp20240801` SDK。两者为不同集成路径，SDK 和运行环境不可混用，请根据实际场景选择对应方案。

---

## 前提条件

所有场景均需完成以下准备：

1. **开通百炼账号**并获取 `WorkspaceID`。
2. **获取 AccessKey ID / Secret**（建议使用 STS 临时凭证，避免硬编码 AK/SK）。
3. **按需开通产品**：
   - 视频理解 → 百炼应用广场「影视传媒视频理解」
   - 一键成片 → 全妙团队标准版或以上
   - VOC 挖掘 → 百炼应用广场「全妙-泛企业VOC挖掘」+ 「析言GBI」
4. **RAM 权限**：VOC + GBI 场景需为 RAM 用户添加 `AliyunDataAnalysisGBIFullAccess` 策略。
5. **基础设施**：工作流集成场景需额外开通函数计算（FC）；长视频剪短视频场景还需开通云工作流（FnF）。

---

## 场景一：视频理解 + 一键成片（长视频剪短视频）

详细步骤参见 [应用视频理解和一键成片的最佳实践](../../raw/_short/best-practices-for-applying-video-understanding--bb9cc3a7e4d46e3e.md)。

### 整体流程

```
长视频 URL → 视频理解(RunVideoAnalysis) → 短视频脚本 → 一键成片(SubmitSmartClipTask) → 短视频 URL
```

### 关键参数

**视频理解函数：**

| 参数 | 说明 |
|---|---|
| `videoUrl` | 待分析视频的公网可访问 URL |
| `videoModelId` | 视觉模型，当前推荐 `qwen3-vl-plus` |
| `videoModelCustomPromptTemplate` | 视觉模型的自定义 prompt |
| `modelCustomPromptTemplate` | 文本模型的自定义 prompt（用于生成脚本） |

- Endpoint：`quanmiaolightapp.cn-beijing.aliyuncs.com`
- 响应格式：SSE 流式，监听 `task-finished` 事件获取最终结果。

**一键成片函数：**

| 参数 | 说明 |
|---|---|
| `InputConfig.VideoIds` | 视频素材列表，Type 为 `url` |
| `InputConfig.SpeechTexts` | 脚本/旁白文本数组 |
| `OutputConfig.FileName` | 输出文件名模板，支持 `{index}` 占位符 |

- Endpoint：`aimiaobi.cn-beijing.aliyuncs.com`
- 异步轮询：每 15 秒查询一次，最大等待 1800 秒。

### FC 函数配置要点

- 运行时超时设置为 **600 秒**。
- 安装依赖时末尾的 `-t .` 不可遗漏，确保包安装到函数当前目录。

---

## 场景二：工作流集成视频理解

详细步骤参见 [阿里云百炼工作流集成视频理解最佳实践](../../raw/_short/best-practices-for-workflow-integration-video-un-80b790f267a1f67e.md)。

### 整体流程

```
百炼工作流节点 → FC(SubmitVideoAnalysisTask) → 异步任务 → FC(GetVideoAnalysisTask) → 结果回传工作流
```

### 操作步骤摘要

1. **创建两个 FC 事件函数**（Python 3.12），分别负责提交任务和查询结果。
2. **安装依赖**：`pip3 install alibabacloud_endpoint_util alibabacloud_tea_openapi alibabacloud_quanmiaolightapp20240801 -t .`，或通过自定义层安装。
3. **导入工作流模板**（官方提供 ZIP 模板），将节点关联到对应 FC 函数。
4. **可选**：将工作流发布为组件，支持串行/并行复用。

### 可自定义项

- `prompt` 模板：控制视频分析的输出内容和格式。
- `modelId`：可按需切换视觉模型。

---

## 场景三：VOC 挖掘 + 数据分析

详细步骤参见 [挖掘VOC信息和数据分析的最佳实践](../../raw/_short/best-practices-for-mining-voc-information-and-da-59f6b0b268f73474.md)。

### 整体流程

```
非结构化工单/对话 → VOC挖掘(标签提取) → 结构化标签数据 → 析言GBI(ChatBI实时分析)
```

### 关键参数（JSON 请求体）

| 字段 | 说明 |
|---|---|
| `MaterialType` | 素材类型，如 `dialogue`（对话） |
| `ModelId` | 推理模型，示例使用 `qwen-max` |
| `TaskType` | 固定 `lightAppSass` |
| `ContentTags[]` | 标签定义数组，每项包含 `TagName`、`TagDefinePrompt`、`TagTaskType`、`TagValueDefinePrompt` |
| `Contents[]` | 待分析内容，含 `Text`（原文）和 `ExtraInfo`（补充说明） |

**TagTaskType 取值：**

- `singleTagValue`：单值标签（如情感倾向：正向/中立/负向）
- `multiTagValues`：多值标签（如产品优点可提取多条）
- `summaryAndOverview`：摘要概括型

### Java SDK 依赖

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

### 调用模式

提交任务 → 轮询任务状态 → 调用 `ListAnalysisTagDetailByTaskId` 获取明细。

---

## 限制与注意事项

| 项目 | 限制 |
|---|---|
| 视频时长（工作流集成方案） | ≤ 3 分钟 |
| 一键成片轮询超时 | 1800 秒 |
| FC 函数超时建议 | 600 秒 |
| Endpoint 区域 | 统一使用 `cn-beijing`（代码注释中出现的 `cn-hangzhou` 为历史遗留，以实际 endpoint 为准） |

> **注意**：VOC 挖掘文档中 Maven 依赖的 XML 片段存在格式问题（第二个 `<dependency>` 缺少开标签），实际使用时请补全 `<dependency>` 包裹。

### 安全建议

- 生产环境使用 STS 临时凭证或 FC 内置 `context.credentials`，禁止在代码中硬编码长期 AK/SK。
- 通过环境变量或密钥管理服务注入敏感信息。

## 来源文档

- [挖掘VOC信息和数据分析的最佳实践](../../raw/_short/best-practices-for-mining-voc-information-and-da-59f6b0b268f73474.md) · [官网](https://help.aliyun.com/zh/model-studio/best-practices-for-mining-voc-information-and-data-analysis)
- [最佳实践](../../raw/_short/light-application-best-practices-348bcb465de2d10f.md) · [官网](https://help.aliyun.com/zh/model-studio/light-application-best-practices)
- [阿里云百炼工作流集成视频理解最佳实践](../../raw/_short/best-practices-for-workflow-integration-video-un-80b790f267a1f67e.md) · [官网](https://help.aliyun.com/zh/model-studio/best-practices-for-workflow-integration-video-understanding)
- [应用视频理解和一键成片的最佳实践](../../raw/_short/best-practices-for-applying-video-understanding--bb9cc3a7e4d46e3e.md) · [官网](https://help.aliyun.com/zh/model-studio/best-practices-for-applying-video-understanding-and-one-click-film)


