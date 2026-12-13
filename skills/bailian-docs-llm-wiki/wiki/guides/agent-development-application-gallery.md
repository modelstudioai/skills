# agent development application gallery

应用广场（Application Gallery）是百炼平台「应用开发」下的官方应用目录，集中收录了阿里云提供的开箱即用 Agent 与行业解决方案类产品。根据 [应用广场](../../raw/application-user-guide/agent-development/application-gallery.md) 的目录结构，广场本身是一个索引页，每个官方应用的能力说明、接入方式与参数定义都位于其独立子文档中。开发者可从这里定位目标应用，再进入对应文档完成体验与集成。

## 收录的官方应用

下表按用途归类整理自 [应用广场](../../raw/application-user-guide/agent-development/application-gallery.md) 的目录条目，路径均相对于 `raw/application-user-guide/agent-development/`。

### 教育与内容生成

| 应用 | 子文档路径 |
| --- | --- |
| 通义拍照解题辅导 | `application-gallery/edu-tutor.md` |
| 通义听悟 Agent | `application-gallery/official-application-tingwu-agent.md` |
| 通义音频播客生成 | `application-gallery/official-application-aipodcast.md` |

### 多模态与翻译

| 应用 | 子文档路径 |
| --- | --- |
| 多模态交互开发套件 | `application-gallery/multimodal-products.md` |
| 通义多模态翻译 | `application-gallery/official-application-tongyi-translate.md` |

### 数据分析与检索

| 应用 | 子文档路径 |
| --- | --- |
| 析言 GBI | `application-gallery/xiyan-gbi.md` |
| 通义数据挖掘 | `application-gallery/tongyi-docmining.md` |
| 通义深度搜索 | `application-gallery/tongyi-deepsearch.md` |
| 千问联网检索 Agent | `application-gallery/web-search-agent.md` |

### 行业垂直（法律 / 金融）

| 应用 | 子文档路径 |
| --- | --- |
| 通义法睿 | `application-gallery/tongyi-farui.md` |
| 通义点金 | `application-gallery/tongyi-dianjin.md` |

### 客服与对话（伶鹊 CCAI）

| 应用 | 子文档路径 |
| --- | --- |
| 对话分析 AIO | `application-gallery/official-application-lingque-ccai-dialogue-analysis-aio.md` |
| 语音对话机器人 | `application-gallery/official-application-lingque-ccai-voice-dialogue-robot.md` |
| 客服对话 Agent | `application-gallery/official-application-voicepica-ccai-beebot-agent.md` |

### 全妙系列

| 应用 | 子文档路径 |
| --- | --- |
| 全妙解决方案类产品 | `application-gallery/quanmiao-solution-products.md` |
| 全妙轻应用系列 | `application-gallery/quanmiao-light-application-series.md` |

## 支持的模型与功能

应用广场中的应用按形态可分为三类：

- **单体 Agent**：面向单一任务的官方 Agent，如联网检索、深度搜索、拍照解题辅导。
- **多模态套件 / 生成类应用**：涉及音频、图像、视频输入输出，如多模态交互开发套件、音频播客生成、多模态翻译。
- **行业解决方案与轻应用系列**：以产品族形式提供（全妙系列、伶鹊 CCAI 系列），内部包含多个子能力。

> **注意**：[应用广场](../../raw/application-user-guide/agent-development/application-gallery.md) 索引页未列出各应用底层使用的模型（如 qwen-max / qwen-plus / 多模态模型）及其版本。模型支持范围、上下文长度、是否支持流式与工具调用等信息，必须以对应应用子文档为准，不要按通用文本生成模型的假设进行开发。

## 关键参数

应用广场目录页不定义任何请求参数。集成时需从各应用子文档中获取以下类型的信息：

- 应用标识（如 `app_id` / 产品码）与所属业务空间；
- 该应用特有的输入结构（例如图像/音频输入字段、检索 query、数据库连接配置等）；
- 会话与流式相关开关、返回结构定义；
- 计费与配额口径。

> **注意**：不同官方应用的调用协议并不统一——部分为百炼应用调用协议，部分（如析言 GBI、伶鹊 CCAI、全妙系列）为独立产品 API。请勿将某一应用的参数模板直接套用到其他应用。

## 使用方式

1. 在百炼控制台进入「应用开发 → 应用广场」，按上表分类定位目标官方应用。
2. 打开该应用的详情页/子文档，确认其能力边界、开通条件与计费方式。
3. 按子文档说明完成开通或授权（部分行业类产品需单独开通或申请）。
4. 在广场中在线体验，验证输入输出是否符合业务预期。
5. 依据子文档给出的 API/SDK 说明进行服务端集成；若需要自定义 Prompt、知识库或工具编排，则改用自建应用而非直接调用官方应用。

## 限制与注意事项

- **目录页不含实现细节**：本页仅做导航与分类，所有可执行信息来自子文档，参见 [应用广场](../../raw/application-user-guide/agent-development/application-gallery.md) 中的链接列表。
- **官方应用可定制性有限**：广场应用为预置能力，通常不开放底层 Prompt、模型替换与工具链修改；需要深度定制时应走自建 Agent 应用路径。
- **开通与地域差异**：行业类产品（法律、金融、客服、GBI）可能存在独立开通流程、地域限制或商务准入要求。
- **命名不一致**：目录中「伶鹊 CCAI-客服对话 Agent」对应的文件名为 `official-application-voicepica-ccai-beebot-agent.md`，产品名与文件名不一致，检索文档时建议按目录链接跳转而非按名称猜测路径。
- **文档时效性**：广场条目会随产品上下线变动，集成前请以线上控制台可见的应用列表为准。

## 来源文档

- [应用广场](../../raw/application-user-guide/agent-development/application-gallery.md) · [官网](https://help.aliyun.com/zh/model-studio/application-gallery)


