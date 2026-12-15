# agent development light application best practices

本文档汇总了阿里云百炼平台中全妙系列轻应用（视频理解、一键成片、VOC挖掘）在 Agent 开发中的集成最佳实践。内容涵盖通过函数计算（FC）与工作流引擎对接轻应用 API 的标准流程，以及针对长短视频处理、非结构化数据打标等典型场景的代码实现与配置指南。开发者可参考以下方案快速构建具备多模态分析与数据处理能力的智能体应用。

## 核心应用场景与架构

### 1. 视频理解与一键成片
该场景旨在实现“长视频剪短视频”或“视频模仿”。整体架构采用 **云工作流 + 函数计算** 的模式，串联两个独立的轻应用能力：
1.  **影视传媒视频理解**：分析长视频并生成短视频脚本。
2.  **全妙-一键成片**：基于生成的脚本和原始视频素材，合成最终短视频。

> **注意**：此方案需要开通阿里云百炼的“影视传媒视频理解”轻应用，以及全妙团队标准版以上的“一键成片”功能。同时依赖云工作流和函数计算服务。

### 2. VOC 信息挖掘与数据分析
针对海量非结构化客服工单或评论数据，利用 **全妙-泛企业VOC挖掘** 进行标签提取，并结合 **析言GBI** 进行实时 ChatBI 分析。该流程将非结构化文本转化为结构化标签数据，支持多维度情感倾向、痛点及竞品对比分析。

### 3. 工作流集成视频理解
在百炼工作流（Workflow）中直接引用视频理解能力。通过创建自定义 FC 函数封装 API 调用逻辑，在工作流节点中关联这些函数，实现拖拽式的复杂任务编排。

## 关键参数与 SDK 配置

不同场景下需安装特定的 SDK 并配置相应的 Endpoint 和鉴权信息。所有示例代码均需替换实际的 `AccessKey ID`、`AccessKey Secret` 和 `WorkspaceId`。

| 场景 | 推荐语言/环境 | 关键 SDK 包 | Endpoint 示例 | 备注 |
| :--- | :--- | :--- | :--- | :--- |
| **视频理解 (Python)** | Python 3.10+ | `alibabacloud-tea-openapi-sse==1.0.2` | `quanmiaolightapp.cn-beijing.aliyuncs.com` | 使用 SSE 异步接收结果 |
| **一键成片 (Python)** | Python 3.10+ | `alibabacloud-tea-openapi` | `aimiaobi.cn-beijing.aliyuncs.com` | 提交任务后需轮询状态 |
| **VOC 挖掘 (Java)** | Java 8+ | `alibabacloud-aimiaobi20230801`<br>`alibabacloud-dataanalysisgbi20240823` | `aimiaobi.cn-beijing.aliyuncs.com` | 需添加 RAM 权限策略 |
| **工作流集成 (Python)** | Python 3.12 | `alibabacloud_quanmiaolightapp20240801` | - | 建议通过 ZIP 包上传代码 |

*   **模型选择**：在视频理解场景中，示例代码使用了 `qwen3-vl-plus` 作为视觉模型 ID。开发者可根据 [支持的模型列表](../../raw/_short/best-practices-for-applying-video-understanding--bb9cc3a7e4d46e3e.md) 调整 `videoModelId`。
*   **超时设置**：由于视频处理耗时较长，函数计算的运行时超时时间建议配置为 **600s** 或更高。

## 使用方式与实施步骤

### 方案一：基于函数计算的视频处理流水线
适用于需要高度定制化处理逻辑的场景。具体步骤如下：

1.  **创建视频理解函数**：
    *   在 FC 控制台创建事件函数，安装 SSE SDK。
    *   编写代码调用 `RunVideoAnalysis` 接口，解析返回的 `task-finished` 事件获取文本脚本。
    *   详细代码实现请参考 [应用视频理解和一键成片的最佳实践](../../raw/_short/best-practices-for-applying-video-understanding--bb9cc3a7e4d46e3e.md)。

2.  **创建一键成片函数**：
    *   创建另一个 FC 函数，安装标准 OpenAPI SDK。
    *   调用 `SubmitSmartClipTask` 提交任务，并通过 `GetSmartClipTask` 轮询直至状态变为 `SUCCESSED`。
    *   最大等待时间建议设置为 1800 秒，轮询间隔 15 秒。

3.  **编排工作流**：
    *   使用云工作流串联上述两个函数，将第一个函数的输出（脚本）作为第二个函数的输入。

### 方案二：百炼工作流原生集成
适用于希望降低运维成本、直接使用可视化编排的场景。

1.  **部署 FC 函数**：
    *   下载官方提供的 `FCVideoAnalysisTask.zip` 模板。
    *   修改代码中的 AK/SK 和 WorkspaceID。
    *   分别创建“提交任务”和“查询结果”两个入口函数。

2.  **配置工作流节点**：
    *   在百炼控制台创建工作流应用。
    *   导入“全妙-视频理解-工作流模板”。
    *   将模板中的节点关联至已创建的 FC 函数。
    *   支持串行或并行组件模式，详见 [阿里云百炼工作流集成视频理解最佳实践](../../raw/_short/best-practices-for-workflow-integration-video-un-80b790f267a1f67e.md)。

### 方案三：VOC 数据挖掘与分析
适用于企业级客户之声分析。

1.  **准备环境**：
    *   开通全妙-VOC挖掘和析言GBI。
    *   确保 RAM 用户拥有 `AliyunDataAnalysisGBIFullAccess` 权限。

2.  **执行挖掘任务**：
    *   使用 Java SDK 调用 `SubmitEnterpriseVocAnalysisTask`。
    *   定义详细的 `ContentTags` JSON 结构，包括产品反馈、服务评价、用户需求等维度。
    *   轮询任务状态，成功后调用 `ListAnalysisTagDetailByTaskId` 获取结构化标签数据。
    *   完整标签定义示例及代码参见 [挖掘VOC信息和数据分析的最佳实践](../../raw/_short/best-practices-for-mining-voc-information-and-da-59f6b0b268f73474.md)。

## 限制与注意事项

*   **视频时长限制**：目前工作流集成的视频理解方案仅支持处理时长不超过 **3分钟** 的视频。若需处理更长视频，请评估是否采用分片处理或其他专用工具。
*   **安全性**：示例代码中直接硬编码 AK/SK 仅用于演示。生产环境强烈建议使用 STS 临时凭证或通过环境变量注入敏感信息，避免密钥泄露。
*   **SDK 版本**：部分文档提到的 SDK 版本号可能随时间更新，建议在 Maven 仓库或 PyPI 中查询最新稳定版本。例如，VOC 挖掘场景中 `alibabacloud-aimiaobi20230801` 的版本号应取最新可用版本。
*   **地域一致性**：Endpoint 通常指定为 `cn-beijing` 或 `cn-hangzhou`，请确保你的 Workspace 所在区域与 API Endpoint 匹配，否则可能导致调用失败。

## 来源文档

- [最佳实践](../../raw/_short/light-application-best-practices-348bcb465de2d10f.md) · [官网](https://help.aliyun.com/zh/model-studio/light-application-best-practices)
- [应用视频理解和一键成片的最佳实践](../../raw/_short/best-practices-for-applying-video-understanding--bb9cc3a7e4d46e3e.md) · [官网](https://help.aliyun.com/zh/model-studio/best-practices-for-applying-video-understanding-and-one-click-film)
- [挖掘VOC信息和数据分析的最佳实践](../../raw/_short/best-practices-for-mining-voc-information-and-da-59f6b0b268f73474.md) · [官网](https://help.aliyun.com/zh/model-studio/best-practices-for-mining-voc-information-and-data-analysis)
- [阿里云百炼工作流集成视频理解最佳实践](../../raw/_short/best-practices-for-workflow-integration-video-un-80b790f267a1f67e.md) · [官网](https://help.aliyun.com/zh/model-studio/best-practices-for-workflow-integration-video-understanding)


