# agent development api aimiaobi 2023 08 01 dir wonderful pen sty 910fa6942f5fa0c3

本文档汇总了阿里云百炼平台“妙笔”产品中关于**文体仿写（Style Imitation Writing）**的核心 API 接口。该功能模块允许开发者通过上传素材或自定义文本，分析并学习特定写作风格，进而生成符合该风格的 AIGC 内容。主要涵盖文体特征分析、学习结果的管理（增删改查）以及系统预置文体列表的获取。

## 核心功能与接口概览

文体仿写功能主要由以下六个 API 组成，覆盖了从风格学习到结果管理的全生命周期：

| 接口名称 | 功能描述 | 访问级别 |
| :--- | :--- | :--- |
| **RunStyleFeatureAnalysis** | 对输入的内容进行特点分析，提取文体特征 | get |
| **SaveStyleLearningResult** | 保存文体学习分析的结果，创建自定义文体 | create |
| **ListStyleLearningResult** | 分页获取已保存的文体学习分析结果列表 | list |
| **GetStyleLearningResult** | 根据 ID 获取具体的文体学习分析详情 | get |
| **DeleteStyleLearningResult** | 删除指定的自定义文体 | delete |
| **ListWritingStyles** | 获取系统预置或当前可用的写作文体列表 | list |

详细接口定义请参考 [妙笔-文体仿写](../../raw/_short/api-aimiaobi-2023-08-01-dir-wonderful-pen-style--2643c6b1d17d4109.md)。

## 关键参数说明

### 1. 身份标识参数
不同接口使用的业务空间标识字段存在差异，调用时需特别注意：
*   **AgentKey**: 用于 `ListStyleLearningResult`、`GetStyleLearningResult`、`DeleteStyleLearningResult` 和 `SaveStyleLearningResult`。这是业务空间的唯一标识。
*   **WorkspaceId**: 用于 `RunStyleFeatureAnalysis` 和 `ListWritingStyles`。需确保传入正确的阿里云百炼业务空间 ID。

> **注意**：在 [RunStyleFeatureAnalysis](../../raw/_short/api-aimiaobi-2023-08-01-runstylefeatureanalysis-9944b2eede7623b9.md) 中，若返回 403 NoPermission 错误，通常是因为 `WorkspaceId` 赋值错误或权限不足，请重点检查此参数。

### 2. 内容输入参数 (`RunStyleFeatureAnalysis`)
在进行文体特征分析时，支持两种输入方式：
*   **Contents**: 直接传入自定义内容文本数组。
*   **MaterialIds**: 传入素材库中的 ID 集合，系统将基于这些素材进行分析。

### 3. 文体管理参数
*   **TaskId**: 在 `SaveStyleLearningResult` 中，建议保持与 SSE 流式接口返回的 `TaskId` 一致，以便追踪任务状态。
*   **RewriteResult / AigcResult**: 分别代表用户修订后的内容和 AI 生成的原始内容，保存时可同时提交以保留完整上下文。

## 使用流程示例

典型的文体仿写开发流程如下：

1.  **分析阶段**：调用 `RunStyleFeatureAnalysis`，传入参考文本或素材 ID，获取文体特征分析结果及 `TaskId`。
2.  **保存阶段**：调用 `SaveStyleLearningResult`，传入 `AgentKey`、`TaskId` 以及生成的 `AigcResult` 和用户可能修改的 `RewriteResult`，将此次学习固化为一个自定义文体。
3.  **查询与管理**：
    *   使用 `ListStyleLearningResult` 查看历史学习记录。
    *   使用 `GetStyleLearningResult` 获取特定文体的详细元数据（如关联的素材信息、创建时间等）。
    *   如需清理，调用 `DeleteStyleLearningResult` 删除不再需要的自定义文体。
4.  **应用阶段**：在实际写作场景中，可通过 `ListWritingStyles` 获取可用文体列表，选择对应的 `StyleKey` 进行后续生成。

具体参数结构可参考 [ListStyleLearningResult](../../raw/_short/api-aimiaobi-2023-08-01-liststylelearningresult-6c5e1f83a5872222.md) 和 [SaveStyleLearningResult](../../raw/_short/api-aimiaobi-2023-08-01-savestylelearningresult-da5242a6d765f766.md) 的文档定义。

## 限制与注意事项

1.  **RAM 权限配置**：所有接口均需在 RAM 策略中授予相应的 Action 权限（如 `aimiaobi:RunStyleFeatureAnalysis`）。若未授权，调用将失败。
2.  **iframe 嵌入支持**：全妙产品部分功能支持 iframe 嵌入，若前端集成涉及此场景，请参考官方提供的客户对接方案文档。
3.  **分页处理**：`ListStyleLearningResult` 和 `ListWritingStyles` 均支持分页。前者使用 `Current` 和 `Size`，后者使用 `MaxResults` 和 `NextToken`，请注意区分两者的分页机制。
4.  **数据一致性**：在 `GetStyleLearningResult` 返回的数据结构中，包含详细的素材信息（`MaterialInfoList`）和自定义内容（`ContentList`），开发者需注意解析嵌套对象以获取完整的文体背景信息。

## 来源文档

- [妙笔-文体仿写](../../raw/_short/api-aimiaobi-2023-08-01-dir-wonderful-pen-style--2643c6b1d17d4109.md) · [官网](https://help.aliyun.com/zh/model-studio/api-aimiaobi-2023-08-01-dir-wonderful-pen-style-imitation-writing)
- [ListStyleLearningResult](../../raw/_short/api-aimiaobi-2023-08-01-liststylelearningresult-6c5e1f83a5872222.md) · [官网](https://help.aliyun.com/zh/model-studio/api-aimiaobi-2023-08-01-liststylelearningresult)
- [RunStyleFeatureAnalysis](../../raw/_short/api-aimiaobi-2023-08-01-runstylefeatureanalysis-9944b2eede7623b9.md) · [官网](https://help.aliyun.com/zh/model-studio/api-aimiaobi-2023-08-01-runstylefeatureanalysis)
- [DeleteStyleLearningResult - 删除自定义文体](../../raw/_short/api-aimiaobi-2023-08-01-deletestylelearningresul-6b84f0160aafcb9d.md) · [官网](https://help.aliyun.com/zh/model-studio/api-aimiaobi-2023-08-01-deletestylelearningresult)
- [GetStyleLearningResult - 获取文体学习分析结果](../../raw/_short/api-aimiaobi-2023-08-01-getstylelearningresult-5360d3dde2c4474f.md) · [官网](https://help.aliyun.com/zh/model-studio/api-aimiaobi-2023-08-01-getstylelearningresult)
- [ListWritingStyles - 获取写作文体列表](../../raw/_short/api-aimiaobi-2023-08-01-listwritingstyles-00ef4732c20d15a3.md) · [官网](https://help.aliyun.com/zh/model-studio/api-aimiaobi-2023-08-01-listwritingstyles)
- [SaveStyleLearningResult - 保存文体学习分析结果](../../raw/_short/api-aimiaobi-2023-08-01-savestylelearningresult-da5242a6d765f766.md) · [官网](https://help.aliyun.com/zh/model-studio/api-aimiaobi-2023-08-01-savestylelearningresult)


