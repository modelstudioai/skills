# agent development light application best practices

全妙轻应用系列提供了视频理解、一键成片及 VOC 挖掘等场景化能力，开发者可通过函数计算（FC）或百炼工作流集成这些 API，实现从非结构化数据到结构化洞察的自动化处理。本文档梳理了核心应用场景的技术实现路径、关键参数配置及常见限制，旨在帮助开发者快速构建基于大模型的业务闭环。

## 核心应用场景与实现方式

### 1. 视频理解与一键成片
该场景主要解决长视频剪辑短视频及视频模仿需求。整体架构依赖阿里云百炼的“影视传媒视频理解”轻应用进行内容分析，并结合“全妙-一键成片”功能生成最终视频。

*   **技术链路**：
    1.  **视频分析**：调用 `RunVideoAnalysis` 接口，传入视频 URL 及自定义 Prompt，获取视频脚本或结构化描述。
    2.  **视频生成**：将上一步生成的脚本作为输入，调用 `SubmitSmartClipTask` 接口提交剪辑任务。
    3.  **结果轮询**：通过 `GetSmartClipTask` 接口轮询任务状态，直至返回 `SUCCESSED` 并获取输出 URL。

*   **关键实现细节**：
    *   需创建两个独立的函数计算（FC）事件函数分别处理分析和生成逻辑。
    *   视频理解函数建议使用 Python 3.10，超时时间配置为 600s，SDK 依赖为 `alibabacloud-tea-openapi-sse`。
    *   一键成片函数同样建议 Python 3.10，超时 600s，SDK 依赖为 `alibabacloud-tea-openapi`。
    *   在代码中需替换实际的 `AccessKey`、`SecretKey` 和 `WorkspaceId`。具体接入规范可参考 [最佳实践](../../raw/_short/light-application-best-practices-348bcb465de2d10f.md) 中的详细指引。

### 2. 百炼工作流集成视频理解
对于希望降低代码维护成本的用户，可将视频理解能力封装为百炼工作流组件。

*   **实施步骤**：
    1.  **FC 函数准备**：创建 `SubmitVideoAnalysisTask` 和 `GetVideoAnalysisTask` 两个 FC 函数，运行环境推荐 Python 3.12。
    2.  **工作流配置**：在百炼控制台创建工作流，导入官方提供的“全妙-视频理解-工作流模板”。
    3.  **节点关联**：在工作流编辑器中，将异步提交和查询节点分别关联至上述创建的 FC 函数。
    4.  **组件发布**：可将配置好的工作流发布为组件，支持在其他智能体中以串行或并行方式调用。

> **注意**：根据 [阿里云百炼工作流集成视频理解最佳实践](../../raw/_short/best-practices-for-workflow-integration-video-un-80b790f267a1f67e.md) 的最新说明，当前方案处理的视频时长上限为 **3分钟**。若业务涉及更长视频，需关注后续版本更新或自行拆分视频片段处理。

### 3. VOC 挖掘与数据分析
针对海量非结构化客服对话或工单数据，利用“全妙-泛企业VOC挖掘”提取标签，并结合“析言GBI”进行自然语言查询分析。

*   **技术链路**：
    1.  **标签提取**：调用 `SubmitEnterpriseVocAnalysisTask` 接口，传入对话文本及预定义的标签体系（如产品优缺点、情感倾向、竞品提及等）。
    2.  **结果获取**：轮询任务状态，成功后调用 `ListAnalysisTagDetailByTaskId` 获取结构化标签数据。
    3.  **BI 分析**：将结构化数据导入析言GBI，通过 ChatBI 方式进行实时多维分析。

*   **开发依赖**：
    *   推荐使用 Java SDK (`alibabacloud-aimiaobi20230801`)。
    *   需在 Maven 项目中引入 Lombok、Fastjson2 等辅助库。
    *   RAM 用户必须拥有 `AliyunDataAnalysisGBIFullAccess` 权限策略才能正常调用相关服务。更多权限配置细节请参见 [挖掘VOC信息和数据分析的最佳实践](../../raw/_short/best-practices-for-mining-voc-information-and-da-59f6b0b268f73474.md)。

## 关键参数与配置指南

| 参数/配置项 | 说明 | 注意事项 |
| :--- | :--- | :--- |
| **WorkspaceId** | 业务空间 ID | 所有轻应用 API 调用均必需，需确保与开通产品的空间一致。 |
| **ModelId** | 模型选择 | 视频理解示例中默认使用 `qwen3-vl-plus`；VOC 挖掘示例中使用 `qwen-max`。可根据实际需求调整。 |
| **Prompt Template** | 提示词模板 | `videoModelCustomPromptTemplate` 和 `modelCustomPromptTemplate` 直接影响输出质量，建议根据业务场景微调。 |
| **Timeout** | 函数超时时间 | 视频处理耗时较长，FC 函数超时建议设置为 600s 以上，避免请求中断。 |
| **Poll Interval** | 轮询间隔 | 异步任务建议每 15-30 秒轮询一次状态，最大等待时间建议不超过 1800 秒。 |

## 限制与注意事项

1.  **鉴权安全**：示例代码中直接硬编码 AK/SK 仅用于演示。生产环境强烈建议使用 STS 临时凭证或通过环境变量注入密钥，防止泄露。
2.  **SDK 安装路径**：在函数计算终端安装 SDK 时，命令末尾的 `-t .` 表示安装到当前目录，遗漏此参数可能导致运行时找不到模块。
3.  **视频时长限制**：目前工作流集成的视频理解方案对输入视频有严格时长限制（≤3分钟），超出部分可能无法处理或报错。
4.  **数据格式**：VOC 挖掘接口对输入的 `ContentTags` JSON 结构要求严格，标签定义（`TagDefinePrompt`）和取值范围（`TagValueDefinePrompt`）需预先规划清晰，否则影响打标准确率。

## 来源文档

- [最佳实践](../../raw/_short/light-application-best-practices-348bcb465de2d10f.md) · [官网](https://help.aliyun.com/zh/model-studio/light-application-best-practices)
- [应用视频理解和一键成片的最佳实践](../../raw/_short/best-practices-for-applying-video-understanding--bb9cc3a7e4d46e3e.md) · [官网](https://help.aliyun.com/zh/model-studio/best-practices-for-applying-video-understanding-and-one-click-film)
- [阿里云百炼工作流集成视频理解最佳实践](../../raw/_short/best-practices-for-workflow-integration-video-un-80b790f267a1f67e.md) · [官网](https://help.aliyun.com/zh/model-studio/best-practices-for-workflow-integration-video-understanding)
- [挖掘VOC信息和数据分析的最佳实践](../../raw/_short/best-practices-for-mining-voc-information-and-da-59f6b0b268f73474.md) · [官网](https://help.aliyun.com/zh/model-studio/best-practices-for-mining-voc-information-and-data-analysis)


