# agent development application gallery

应用广场是百炼（Model Studio）智能体开发模块下的官方应用索引入口，集中列出平台已封装好的官方 Agent、行业垂类应用与解决方案类产品。开发者可以直接复用这些成品能力，而不必从零编排提示词、工具与工作流。本页对 [应用广场](../../raw/application-user-guide/agent-development/application-gallery.md) 的目录做分类整理，并给出接入前需要确认的信息清单。

## 应用清单与分类

以下条目与 [应用广场](../../raw/application-user-guide/agent-development/application-gallery.md) 目录一一对应，子文档路径均相对于 `application-gallery/`。

### 多模态与音视频生成

| 应用 | 能力方向 | 子文档 |
| --- | --- | --- |
| 通义拍照解题辅导 | 图像输入 + 题目解析/辅导 | `edu-tutor.md` |
| 通义听悟 Agent | 语音转写与会议/音频内容理解 | `official-application-tingwu-agent.md` |
| 通义音频播客生成 | 文本到播客音频生成 | `official-application-aipodcast.md` |
| 多模态交互开发套件 | 多模态实时交互的集成套件 | `multimodal-products.md` |
| 通义多模态翻译 | 含非文本模态的翻译 | `official-application-tongyi-translate.md` |

### 数据分析与检索

| 应用 | 能力方向 | 子文档 |
| --- | --- | --- |
| 析言 GBI | 自然语言到数据查询/BI 分析 | `xiyan-gbi.md` |
| 通义数据挖掘 | 文档/数据结构化抽取 | `tongyi-docmining.md` |
| 通义深度搜索 | 多轮检索与研究报告式输出 | `tongyi-deepsearch.md` |
| 千问联网检索 Agent | 联网搜索增强的问答 | `web-search-agent.md` |

### 行业垂类

| 应用 | 能力方向 | 子文档 |
| --- | --- | --- |
| 通义法睿 | 法律场景 | `tongyi-farui.md` |
| 通义点金 | 金融场景 | `tongyi-dianjin.md` |

### 全妙系列

| 应用 | 说明 | 子文档 |
| --- | --- | --- |
| 全妙解决方案类产品 | 面向完整业务场景的解决方案集合 | `quanmiao-solution-products.md` |
| 全妙轻应用系列 | 粒度更小的单点能力应用集合 | `quanmiao-light-application-series.md` |

### 伶鹊 CCAI（客服与对话）

| 应用 | 能力方向 | 子文档 |
| --- | --- | --- |
| 对话分析 AIO | 会话质检与对话分析 | `official-application-lingque-ccai-dialogue-analysis-aio.md` |
| 语音对话机器人 | 语音链路的外呼/接待机器人 | `official-application-lingque-ccai-voice-dialogue-robot.md` |
| 客服对话 Agent | 文本客服对话 Agent | `official-application-voicepica-ccai-beebot-agent.md` |

## 支持的模型与功能

应用广场中的应用以**官方封装的成品服务**形式提供，而非裸模型接口：调用方通常只需传入业务输入（文本、图片、音频、会话记录等），由应用内部完成模型选择、工具编排与后处理。

> **注意**：[应用广场](../../raw/application-user-guide/agent-development/application-gallery.md) 本身只是一个目录页，不声明任何底层模型名称、模型版本或能力边界。各应用实际使用的模型、是否支持流式输出、支持的输入模态与语种，必须以对应子文档为准，不要按应用名称推断。

## 关键参数（接入前确认清单）

目录页不提供参数定义。在集成任一应用前，请在其子文档中逐项确认：

- **应用标识**：应用 ID / 方案编码，以及是否需要先在控制台创建或开通实例。
- **鉴权与归属**：API Key 获取方式、Workspace（业务空间）与地域要求。
- **调用形态**：同步 API、异步任务（提交 + 轮询/回调）、还是 SDK/套件集成。音视频与深度搜索类应用多为异步长耗时任务。
- **输入约束**：文件格式、大小/时长上限、单次并发与 QPS 限制。
- **输出结构**：返回字段 schema、中间过程是否可见、结果文件的有效期。
- **计费口径**：按 token、按调用次数还是按音视频时长计费，是否有免费额度。

## 使用方式

1. 在应用广场目录中按上文分类定位目标应用。
2. 打开对应子文档，确认开通条件（部分行业应用与解决方案可能需要申请或商务开通）与调用协议。
3. 准备 API Key 与业务空间信息，按子文档给出的端点/SDK 完成一次最小调用验证。
4. 将应用调用嵌入自有业务链路；若成品能力不满足需求，再转向自定义智能体/工作流开发。

## 限制与注意事项

- **本页仅为索引**：不包含 API 签名、请求示例与错误码，任何实现细节都需下钻到子文档。
- **命名前缀不统一**：目录中「通义法睿」「通义点金」未带 `官方应用-` 前缀，而多数条目带有该前缀；按名称检索或做自动化目录同步时需做前缀归一化。
- **条目性质不一致**：「多模态交互开发套件」「全妙解决方案类产品」「全妙轻应用系列」是**集合/套件**而非单个应用，其子文档下可能还有二级列表，接入成本与单应用不同。
- **目录可能滞后**：应用广场的上线/下线以控制台实际展示为准。

> **注意**：文档中的链接均为 `application-gallery/*.md` 相对路径，属于原始文档目录结构。在 Wiki 中引用原始文档时需使用两级回溯（`../../raw/...`），直接复制目录中的相对路径会导致链接失效。

## 来源文档

- [应用广场](../../raw/application-user-guide/agent-development/application-gallery.md) · [官网](https://help.aliyun.com/zh/model-studio/application-gallery)


