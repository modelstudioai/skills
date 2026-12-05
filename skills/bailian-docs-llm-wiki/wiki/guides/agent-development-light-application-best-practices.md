# agent development light application best practices

全妙轻应用系列提供视频理解、一键成片、VOC 挖掘等开箱即用的 AI 能力，开发者可通过 API 或工作流将其集成到自有业务中。本文汇总各场景的最佳实践，涵盖模型选择、关键参数配置、集成方式及已知限制。

---

## 支持的能力与模型

| 轻应用能力 | 核心 API | 默认/推荐模型 | SDK 包 |
|---|---|---|---|
| 影视传媒视频理解 | `RunVideoAnalysis`（SSE） | `qwen3-vl-plus`（视觉）、LLM 可自定义 | `alibabacloud-tea-openapi-sse` (Python) / `alibabacloud-quanmiaolightapp20240801` (Python) |
| 一键成片 | `SubmitSmartClipTask` / `GetSmartClipTask` | 平台内置 | `alibabacloud-tea-openapi` (Python) |
| 泛企业 VOC 挖掘 | `SubmitEnterpriseVocAnalysisTask` / `ListAnalysisTagDetailByTaskId` | `qwen-max` | `alibabacloud-aimiaobi20230801` (Java) |
| 析言 GBI（ChatBI） | DataAnalysisGBI SDK | 平台内置 | `alibabacloud-dataanalysisgbi20240823` (Java) |

详细接口说明参见 [应用视频理解和一键成片的最佳实践](../../raw/_short/best-practices-for-applying-video-understanding--bb9cc3a7e4d46e3e.md) 和 [挖掘VOC信息和数据分析的最佳实践](../../raw/_short/best-practices-for-mining-voc-information-and-da-59f6b0b268f73474.md)。

---

## 关键参数

### 视频理解（RunVideoAnalysis）

```json
{
  "videoUrl": "<视频地址>",
  "videoModelId": "qwen3-vl-plus",
  "videoModelCustomPromptTemplate": "<视觉模型 prompt>",
  "modelCustomPromptTemplate": "<LLM prompt>"
}
```

- **Endpoint**: `quanmiaolightapp.cn-beijing.aliyuncs.com`
- **协议**: HTTPS POST，响应格式 SSE
- **API 版本**: `2024-08-01`
- **路径**: `/{workspaceId}/quanmiao/lightapp/runVideoAnalysis`

### 一键成片（SubmitSmartClipTask）

```json
{
  "WorkspaceId": "<workspaceId>",
  "InputConfig": "{\"VideoIds\":[{\"Type\":\"url\",\"Id\":\"<videoUrl>\"}],\"SpeechTexts\":[\"<脚本>\"]}",
  "OutputConfig": "{\"FileName\":\"test_{index}\",\"SaveToGeneratedContent\":true}"
}
```

- **Endpoint**: `aimiaobi.cn-beijing.aliyuncs.com`
- **API 版本**: `2023-08-01`
- 异步任务，需轮询 `GetSmartClipTask`，建议间隔 15s，超时上限 1800s。

### VOC 挖掘（SubmitEnterpriseVocAnalysisTask）

核心 JSON 参数：

| 字段 | 说明 |
|---|---|
| `MaterialType` | 素材类型，如 `dialogue` |
| `ModelId` | 推理模型，如 `qwen-max` |
| `TaskType` | 固定 `lightAppSass` |
| `ContentTags[]` | 标签定义数组，每项含 `TagName`、`TagDefinePrompt`、`TagTaskType`（`singleTagValue` / `multiTagValues` / `summaryAndOverview`）、`TagValueDefinePrompt` |
| `Contents[]` | 待分析文本数组，含 `Text` 和 `ExtraInfo` |

- **Endpoint**: `aimiaobi.cn-beijing.aliyuncs.com`（Java SDK）
- **API 版本**: `2023-08-01`

---

## 使用方式

### 方式一：函数计算 + 云工作流编排（长视频剪短视频）

适用于将视频理解与一键成片串联的场景：

1. 创建两个 FC 事件函数（Python 3.10，超时 600s）：
   - **视频理解函数**：调用 `RunVideoAnalysis`，输出短视频脚本。
   - **一键成片函数**：接收脚本 + 原始视频 URL，调用 `SubmitSmartClipTask` 并轮询结果。
2. 通过阿里云云工作流（FnF）编排两个函数的调用顺序。
3. 将 AK/SK、WorkspaceId 替换为实际值；生产环境建议使用 STS 临时凭证。

完整代码示例见 [应用视频理解和一键成片的最佳实践](../../raw/_short/best-practices-for-applying-video-understanding--bb9cc3a7e4d46e3e.md)。

### 方式二：百炼工作流集成视频理解

适用于在百炼可视化工作流中嵌入视频理解节点：

1. 创建两个 FC 事件函数（**Python 3.12**）：
   - `SubmitVideoAnalysisTask`：提交异步任务。
   - `GetVideoAnalysisTask`：查询任务结果。
2. 安装依赖：`pip3 install alibabacloud_endpoint_util alibabacloud_tea_openapi alibabacloud_quanmiaolightapp20240801 -t .`
3. 在百炼工作流编辑器中导入模板，将节点关联到对应 FC 函数。
4. 可选：发布为组件，支持串行/并行复用。

详见 [阿里云百炼工作流集成视频理解最佳实践](../../raw/_short/best-practices-for-workflow-integration-video-un-80b790f267a1f67e.md)。

> **注意**：方式一使用 Python 3.10 + `alibabacloud-tea-openapi-sse`（SSE 同步流式），方式二使用 Python 3.12 + `alibabacloud-quanmiaolightapp20240801`（异步提交/轮询）。两者 SDK 和调用模式不同，请根据集成场景选择对应方案，不要混用。

### 方式三：Java SDK 直接调用（VOC + GBI）

适用于后端服务批量处理 VOC 数据：

1. Maven 引入 `alibabacloud-aimiaobi20230801` 和 `alibabacloud-dataanalysisgbi20240823`。
2. 构造 `ContentTags` 定义标签体系，提交 `SubmitEnterpriseVocAnalysisTask`。
3. 轮询任务状态，成功后调用 `ListAnalysisTagDetailByTaskId` 获取结构化标签。
4. 将标签数据导入析言 GBI，通过 ChatBI 进行实时分析。

前提：RAM 用户需添加 `AliyunDataAnalysisGBIFullAccess` 权限策略。

---

## 限制和注意事项

| 项目 | 限制 |
|---|---|
| 视频时长 | 工作流集成方案当前支持 ≤ 3 分钟 |
| 一键成片轮询超时 | 建议最大等待 1800s |
| FC 函数超时 | 视频理解/一键成片函数建议设置 600s |
| 凭证安全 | 禁止硬编码 AK/SK，生产环境使用 FC context.credentials（STS） |
| 地域 | 视频理解和一键成片 Endpoint 均为 `cn-beijing`；VOC Java SDK 示例也指向 `cn-beijing` |

> **注意**：VOC 挖掘文档中 Java SDK 的 domain 注释写的是 `aimiaobi.cn-hangzhou.aliyuncs.com`，但实际代码赋值为 `aimiaobi.cn-beijing.aliyuncs.com`。以代码中的 `cn-beijing` 为准，注释可能未及时更新。

- 所有轻应用均需先在百炼控制台开通对应产品，否则 API 调用会返回权限错误。
- `pip install ... -t .` 末尾的 `.` 不可遗漏，否则依赖不会安装到函数目录。
- 视频理解的 `videoModelId` 可根据需求替换为其他支持的视觉模型，参考[模型列表](https://help.aliyun.com/zh/model-studio/getting-started/models)。

## 来源文档

- [挖掘VOC信息和数据分析的最佳实践](../../raw/_short/best-practices-for-mining-voc-information-and-da-59f6b0b268f73474.md) · [官网](https://help.aliyun.com/zh/model-studio/best-practices-for-mining-voc-information-and-data-analysis)
- [最佳实践](../../raw/_short/light-application-best-practices-348bcb465de2d10f.md) · [官网](https://help.aliyun.com/zh/model-studio/light-application-best-practices)
- [阿里云百炼工作流集成视频理解最佳实践](../../raw/_short/best-practices-for-workflow-integration-video-un-80b790f267a1f67e.md) · [官网](https://help.aliyun.com/zh/model-studio/best-practices-for-workflow-integration-video-understanding)
- [应用视频理解和一键成片的最佳实践](../../raw/_short/best-practices-for-applying-video-understanding--bb9cc3a7e4d46e3e.md) · [官网](https://help.aliyun.com/zh/model-studio/best-practices-for-applying-video-understanding-and-one-click-film)


