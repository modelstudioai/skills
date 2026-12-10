# agent development application gallery

应用广场是百炼平台「应用开发（Agent Development）」下的官方应用目录，集中收录了阿里云及通义系列已封装好的行业 Agent 与解决方案类产品。开发者可以直接从这里进入具体应用的能力说明与接入文档，避免从零搭建智能体。本页对 [应用广场](../../raw/application-user-guide/agent-development/application-gallery.md) 的收录范围做结构化梳理，便于按场景快速定位目标应用。

## 收录的应用清单

以下清单来自 [应用广场](../../raw/application-user-guide/agent-development/application-gallery.md) 的目录结构，按能力场景归类（子文档路径均相对于 `application-gallery/`）：

| 场景 | 应用 | 子文档 |
| --- | --- | --- |
| 教育辅导 | 官方应用-通义拍照解题辅导 | `edu-tutor.md` |
| 语音与音频 | 官方应用-通义听悟 Agent | `official-application-tingwu-agent.md` |
| 语音与音频 | 官方应用-通义音频播客生成 | `official-application-aipodcast.md` |
| 多模态 | 官方应用-多模态交互开发套件 | `multimodal-products.md` |
| 多模态 | 官方应用-通义多模态翻译 | `official-application-tongyi-translate.md` |
| 数据分析 / BI | 官方应用-析言 GBI | `xiyan-gbi.md` |
| 数据分析 / BI | 官方应用-通义数据挖掘 | `tongyi-docmining.md` |
| 垂直行业 | 通义法睿（法律） | `tongyi-farui.md` |
| 垂直行业 | 通义点金（金融） | `tongyi-dianjin.md` |
| 客服 / CCAI | 官方应用-伶鹊 CCAI-对话分析 AIO | `official-application-lingque-ccai-dialogue-analysis-aio.md` |
| 客服 / CCAI | 官方应用-伶鹊 CCAI-语音对话机器人 | `official-application-lingque-ccai-voice-dialogue-robot.md` |
| 客服 / CCAI | 官方应用-伶鹊 CCAI-客服对话 Agent | `official-application-voicepica-ccai-beebot-agent.md` |
| 检索 / 搜索 | 官方应用-通义深度搜索 | `tongyi-deepsearch.md` |
| 检索 / 搜索 | 官方应用-千问联网检索 Agent | `web-search-agent.md` |
| 行业解决方案 | 官方应用-全妙解决方案类产品 | `quanmiao-solution-products.md` |
| 行业解决方案 | 官方应用-全妙轻应用系列 | `quanmiao-light-application-series.md` |

## 能力范围

从目录构成可以看出应用广场覆盖的能力类型：

- **多模态输入输出**：图像（拍照解题）、音频（听悟、播客生成）、实时多模态交互套件、多模态翻译。
- **结构化数据与文档理解**：自然语言查询数据（析言 GBI）、文档/数据挖掘。
- **检索增强**：深度搜索与联网检索 Agent，可作为需要实时外部信息的 Agent 组件参考。
- **对话式客服链路**：对话分析、语音对话机器人、客服对话 Agent，覆盖「会话分析 → 语音交互 → 客服应答」的完整链条。
- **垂直领域封装**：法律、金融，以及全妙系列的解决方案与轻应用。

> **注意**：[应用广场](../../raw/application-user-guide/agent-development/application-gallery.md) 本身是一个索引页，**未列出各应用底层使用的模型、上下文长度、并发或计费信息**。选型时不要假设所有官方应用共用同一模型或同一套调用协议，需进入对应子文档确认。

## 使用方式

1. 在百炼控制台进入「应用开发 → 应用广场」，按上表场景定位目标应用。
2. 打开该应用的子文档，确认其形态：是可直接体验的在线应用、可复制的应用模板，还是以 API/SDK 形式提供的服务。
3. 按子文档说明完成开通/授权，获取调用凭证与必要标识（如应用 ID、服务 endpoint）。
4. 在业务侧集成，并对照子文档中的输入输出结构做联调。

## 关键参数确认清单

由于索引页不含参数定义，接入前请在各应用子文档中逐项核对：

- **鉴权方式**：API-Key、AccessKey 或子账号授权，是否需要单独开通服务。
- **调用标识**：`app_id` / 服务编码 / 工作空间（Workspace）等必填标识。
- **接口协议**：HTTP 同步、SSE 流式、WebSocket（实时语音/多模态交互类应用常见）。
- **输入约束**：文件格式与大小、音视频时长、图片分辨率、单次请求条数。
- **输出结构**：是否返回引用来源、中间步骤、结构化 JSON 字段。
- **限流与计费**：QPS/并发上限、免费额度、按 token 或按次计费。

## 限制和注意事项

- 官方应用多为**面向特定场景的封装产品**，可定制程度低于自建 Agent；若需要自定义 Prompt、知识库与工具编排，应走自建应用路径而非直接改造官方应用。
- 部分应用（如伶鹊 CCAI 系列、全妙解决方案类）属于**独立商业化产品**，可能需要单独申请开通或联系商务，不能仅凭百炼 API-Key 直接调用。
- 语音、播客、实时多模态交互类应用对**时延与连接方式**敏感，建议优先使用流式/WebSocket 接口并做好断连重试。
- 联网检索与深度搜索类应用返回的是**外部网页内容**，需自行做事实校验与内容合规过滤。

> **注意**：目录中的应用命名存在新旧混用（如「伶鹊 CCAI-客服对话 Agent」的子文档仍为 `voicepica-ccai-beebot-agent.md`），说明部分产品经历过品牌或命名调整。以子文档中的实际接口名与产品名为准，不要按目录标题推断 API 路径。

> **注意**：应用广场的收录列表会随产品上下线变化，本页清单为 [应用广场](../../raw/application-user-guide/agent-development/application-gallery.md) 的快照。集成前请以控制台实际可见的应用列表和最新子文档为准。

## 来源文档

- [应用广场](../../raw/application-user-guide/agent-development/application-gallery.md) · [官网](https://help.aliyun.com/zh/model-studio/application-gallery)


