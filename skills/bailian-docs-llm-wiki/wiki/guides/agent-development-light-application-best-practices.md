# agent development light application best practices

全妙轻应用系列提供视频理解、一键成片、VOC 挖掘等开箱即用的 AI 能力，开发者可通过 API 将其集成到自有业务流程中。本文汇总三类典型场景的最佳实践：长视频剪短视频、VOC 信息挖掘与数据分析、百炼工作流集成视频理解，涵盖所需产品开通、关键参数配置及代码调用方式。

---

## 支持的轻应用能力与模型

| 轻应用 | 核心能力 | 默认/推荐模型 |
|--------|---------|--------------|
| 影视传媒视频理解 | 长视频内容分析、脚本生成 | `qwen3-vl-plus`（视觉）+ LLM [prompt](prompt.md) |
| 一键成片（全妙团队标准版+） | 根据脚本自动剪辑生成短视频 | — |
| 泛企业 VOC 挖掘 | 非结构化文本标签提取 | `qwen-max` |
| 析言 GBI | 结构化数据 ChatBI 分析 | — |

详细接口说明参见 [最佳实践](../../raw/_short/light-application-best-practices-348bcb465de2d10f.md) 索引页。

---

## 场景一：长视频剪短视频

### 前置依赖

- 阿里云百炼 > 应用广场 > **影视传媒视频理解**
- 全妙团队标准版或以上 > **一键成片**
- **云工作流**（编排调度）
- **函数计算 FC**（承载调用逻辑）

### 总体流程

1. 调用视频理解轻应用分析长视频，输出短视频脚本。
2. 将脚本 + 原始长视频传入一键成片接口，生成短视频。

完整代码与步骤见 [应用视频理解和一键成片的最佳实践](../../raw/_short/best-practices-for-applying-video-understanding--bb9cc3a7e4d46e3e.md)。

### 关键参数

**视频理解函数（SSE 流式）**

```python
body = {
    'videoUrl': '<视频地址>',
    'videoModelId': 'qwen3-vl-plus',
    'videoModelCustomPromptTemplate': '<VL prompt>',
    'modelCustomPromptTemplate': '<LLM prompt>'
}
```

- SDK：`alibabacloud-tea-openapi-sse==1.0.2`
- Endpoint：`quanmiaolightapp.cn-beijing.aliyuncs.com`
- Action：`RunVideoAnalysis`，版本 `2024-08-01`
- 响应格式：SSE，监听 `task-finished` 事件获取结果

**一键成片函数（异步轮询）**

- SDK：`alibabacloud-tea-openapi`
- Endpoint：`aimiaobi.cn-beijing.aliyuncs.com`
- 提交：`SubmitSmartClipTask`（版本 `2023-08-01`）
- 查询：`GetSmartClipTask`，状态为 `SUCCESSED` 时取 `TmpUrl`
- 轮询间隔 15 s，最大等待 1800 s

### FC 函数配置

- 运行时：Python 3.10
- 超时时间：600 s
- 鉴权：通过 `context.credentials` 获取 STS 临时凭证（AK/SK/Token）

---

## 场景二：VOC 信息挖掘与数据分析

### 前置依赖

- 百炼 > **全妙-泛企业 VOC 挖掘**
- 百炼 > **析言 GBI**
- RAM 用户需添加 `AliyunDataAnalysisGBIFullAccess` 权限策略

### 流程概要

1. 调用 `SubmitEnterpriseVocAnalysisTask` 提交 VOC 挖掘任务，定义标签体系（`ContentTags`）。
2. 轮询任务完成后，调用 `ListAnalysisTagDetailByTaskId` 获取结构化标签明细。
3. 将标签数据导入析言 GBI，通过自然语言进行实时分析。

完整 Java 示例与标签定义见 [挖掘VOC信息和数据分析的最佳实践](../../raw/_short/best-practices-for-mining-voc-information-and-da-59f6b0b268f73474.md)。

### 关键参数

```json
{
  "MaterialType": "dialogue",
  "ModelId": "qwen-max",
  "TaskType": "lightAppSass",
  "ContentTags": [ ... ],
  "Contents": [{ "Text": "...", "ExtraInfo": "..." }]
}
```

- `TagTaskType` 支持：`singleTagValue`、`multiTagValues`、`summaryAndOverview`
- `TagValueDefinePrompt`：枚举值用逗号分隔（如 `"正向,中立,负向"`），留空则由模型自由生成
- Java SDK：`alibabacloud-aimiaobi20230801`（取最新版本）、`alibabacloud-dataanalysisgbi20240823`

---

## 场景三：百炼工作流集成视频理解

### 前置依赖

- 阿里云百炼账号
- 函数计算 FC

### 操作步骤

1. **创建两个 FC 函数**：`SubmitVideoAnalysisTask`（提交）和 `GetVideoAnalysisTask`（查询），运行时 Python 3.12。
2. **安装依赖**：`pip3 install alibabacloud_endpoint_util alibabacloud_tea_openapi alibabacloud_quanmiaolightapp20240801 -t .`
3. **创建百炼工作流**，导入官方模板 ZIP，将节点关联到对应 FC 函数。
4. （可选）发布工作流为组件，支持串行/并行复用。

详细配置与模板下载见 [阿里云百炼工作流集成视频理解最佳实践](../../raw/_short/best-practices-for-workflow-integration-video-un-80b790f267a1f67e.md)。

> **注意**：工作流集成方案当前支持处理的视频时长**不超过 3 分钟**。长视频剪短视频场景（场景一）无此限制说明，两者适用场景不同，请根据实际视频时长选择方案。

---

## 通用注意事项

1. **鉴权安全**：生产环境务必使用 STS 临时凭证或 RAM 角色，避免在代码中硬编码 AK/SK。
2. **WorkspaceId**：所有接口均需传入业务空间 ID，获取方式参见百炼控制台。
3. **SDK 安装路径**：FC 环境下 `pip install ... -t .` 末尾的 `.` 不可遗漏，否则依赖不会安装到函数目录。

> **注意**：场景一（长视频剪短视频）使用 Python 3.10 + SSE SDK (`alibabacloud-tea-openapi-sse`)，而场景三（工作流集成）使用 Python 3.12 + 标准 SDK (`alibabacloud_quanmiaolightapp20240801`)。两者调用模式不同（流式 vs 异步提交/查询），请勿混用 SDK 和运行时版本。

## 来源文档

- [最佳实践](../../raw/_short/light-application-best-practices-348bcb465de2d10f.md) · [官网](https://help.aliyun.com/zh/model-studio/light-application-best-practices)
- [应用视频理解和一键成片的最佳实践](../../raw/_short/best-practices-for-applying-video-understanding--bb9cc3a7e4d46e3e.md) · [官网](https://help.aliyun.com/zh/model-studio/best-practices-for-applying-video-understanding-and-one-click-film)
- [挖掘VOC信息和数据分析的最佳实践](../../raw/_short/best-practices-for-mining-voc-information-and-da-59f6b0b268f73474.md) · [官网](https://help.aliyun.com/zh/model-studio/best-practices-for-mining-voc-information-and-data-analysis)
- [阿里云百炼工作流集成视频理解最佳实践](../../raw/_short/best-practices-for-workflow-integration-video-un-80b790f267a1f67e.md) · [官网](https://help.aliyun.com/zh/model-studio/best-practices-for-workflow-integration-video-understanding)


