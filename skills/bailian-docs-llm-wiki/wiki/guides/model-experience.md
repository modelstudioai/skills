# model experience

模型体验（Model Experience）是百炼平台文档中「模型调用」部分的入口，按模态把可用模型划分为文本、视觉、语音、向量、全模态五类。开发者可先按业务所需的输入/输出模态定位类别，再进入对应子文档查看具体模型列表、调用示例与参数说明。本页仅做导航与选型说明，具体接口细节以子文档为准，参见 [模型调用](../../raw/model-user-guide/model-experience.md)。

## 支持的模型类别

[模型调用](../../raw/model-user-guide/model-experience.md) 原文给出的分类与子文档路径如下（路径相对于原文所在目录 `raw/model-user-guide/`）：

| 类别 | 典型任务 | 子文档路径 |
| --- | --- | --- |
| 文本 | 文本生成、对话、推理类任务 | `model-experience/text-generation-model.md` |
| 视觉 | 图像/视频理解与生成 | `model-experience/image-and-video-generation.md` |
| 语音 | 语音识别、语音合成等音频处理 | `model-experience/speech-and-audio.md` |
| 向量 | Embedding 向量化与 Rerank 排序 | `model-experience/embedding-rerank-model.md` |
| 全模态 | 多模态混合输入/输出（Omni） | `model-experience/omni-modal.md` |

选型建议：

- 检索增强（RAG）、语义相似度、召回排序 → 向量类（Embedding + Rerank 组合）。
- 单一模态任务优先选专用模型；只有确实需要跨模态混合输入输出时才选全模态。
- 图像/视频相关需求注意区分「理解」与「生成」，两者在视觉类子文档中通常对应不同模型系列。

## 关键参数

> **注意**：[模型调用](../../raw/model-user-guide/model-experience.md) 原文为目录页，**不包含任何模型 ID、请求参数或返回值定义**。请勿以本页作为参数依据。

进入子文档后，建议按以下清单确认接入所需信息：

- 模型标识：`model` 取值、是否有 `-latest` / 快照版本、上下文长度上限。
- 输入输出契约：消息结构（如多模态 content 数组）、图片/音频的传入方式（URL 或 Base64）、输出格式与流式（`stream`）支持情况。
- 生成控制：`temperature`、`top_p`、`max_tokens` 等是否被该模型支持（不同模态差异较大）。
- 向量类特有：向量维度、批量条数上限、是否支持指定输出类型。
- 配额与计费：QPS/限流、免费额度、按 token 或按时长计费。

## 使用方式

1. 确定模态：根据输入（文本/图像/音频/视频）与期望输出选择上表中的类别。
2. 查阅子文档：按 [模型调用](../../raw/model-user-guide/model-experience.md) 中的链接进入对应页面，获取模型列表与示例代码。
3. 先在控制台体验区验证 prompt 与参数效果，再切换为 API/SDK 调用，减少调试成本。
4. 固化版本：生产环境尽量使用带版本快照的模型名，避免 `-latest` 行为变更导致效果漂移。

## 限制和注意事项

- 本页为导航性汇总，能力边界、参数与错误码均需回到子文档核对。
- 全模态与文本、视觉、语音类别在能力上存在重叠，同一任务可能有多条实现路径；对比时以子文档中标注的模型能力矩阵为准。
- 原文中的子文档链接为相对路径，脱离原站点目录结构后可能失效；引用时请补全为 `raw/model-user-guide/model-experience/...`。

> **注意**：原文未标注更新时间与版本信息，模型列表与参数可能已迭代。上线前请以百炼控制台模型广场及最新子文档为唯一准绳。

## 来源文档

- [模型调用](../../raw/model-user-guide/model-experience.md) · [官网](https://help.aliyun.com/zh/model-studio/model-experience)


