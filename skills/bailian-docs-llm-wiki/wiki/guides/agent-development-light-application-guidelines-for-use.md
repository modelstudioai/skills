# agent development light application guidelines for use

全妙轻应用系列是百炼「应用广场」中一组开箱即用的场景化应用，覆盖营销文案生成、文风学习、剧本创作、视频理解、新闻聚合播报、VOC/线索挖掘、内容安全审核和作文批改。每个应用都提供「应用详情 → 效果调试 → API」的统一路径：先在控制台调好参数与 Prompt，再直接复制生成的 API 示例集成到业务系统。本页汇总各应用的模型选择、关键参数、输入限制与调用方式，便于开发者快速选型和落地。

## 应用清单

完整目录见 [使用指南](../../raw/_short/light-application-guidelines-for-use-9c20b0e0235f974c.md)。

| 应用 | 核心能力 | 典型输入 |
| --- | --- | --- |
| 电商文案智能可控生成 | 7 类营销文体 + 商品标题/摘要/标题翻译，支持字数控制 | 创作主题、参考素材 |
| 传媒/零售文章风格与格式学习 | 零代码分析文风，产出可复用的文体分析结果 | 文章样例 + 写作主题 |
| 影视互娱剧本创作 | 长篇剧本交互式写作，内置 agent 链路保持上下文一致 | 对话式 [prompt](prompt.md) |
| 影视传媒视频理解 | ASR + 抽帧 VL 分析 + LLM 文本加工串联 | 视频文件 |
| 车机网络热点信息互动问答 | 新闻聚类、聚合摘要、互动问答 | 官方/自定义播报单 |
| 泛企业 VOC 挖掘 | 非结构化 VOC 智能打标 | 单条文本 / 批量文件 |
| 泛企业线索挖掘 | 用户画像、二次销售机会、竞品与行业线索 | 对话/通话记录 |
| 网络内容安全审核 | 违规内容检测 + 文档校对 | 文章、评论 |
| 作文批改助手 | 评分、评语、修改建议 | 作文文本或照片 |

## 通用使用方式

### 控制台流程

1. 进入 **[应用广场](https://bailian.console.aliyun.com/#/app-market)**，找到「全妙-xxx」卡片，单击**查看详情** / **立即体验**进入轻应用控制台（也可用右上角**搜索应用**定位）。
2. **应用详情**页签：查看功能描述、目标客群、最佳实践、计费规则。
3. **效果调试**页签：按分步表单填写素材、模型、Prompt、标签/维度、输出格式，点击**创作** / **开始挖掘** / **开始分析**，右侧查看结果。
4. **API**页签：查看与当前调试配置一一对应的调用示例（多数应用提供 Java 与 Python 两种语言）。

### API 调用模式

- **单条实时流式 API**：一次请求输入一段文本，实时流式返回，协议为 Server-Sent Events（SSE）。VOC 挖掘、线索挖掘、内容安全审核、作文批改均支持。
- **批处理 API**：提交文件或多段文本后创建后台任务，通过任务 ID 轮询状态直至结束再取结果。
- **视频理解**额外区分实时（在线）与异步（离线）两种模式，异步支持通过 `GetVideoAnalysisConfig` / `UpdateVideoAnalysisConfig` 查看与扩缩并发配额。
- 鉴权使用阿里云 AccessKey，示例中通过 `System.getenv` 读取 `accessKeyId` / `accessKeySecret`；作文批改示例的默认 endpoint 为 `quanmiaolightapp.cn-beijing.aliyuncs.com`，SDK 包名形如 `quanmiaolightapp20240801`。
- [影视互娱剧本创作](../../raw/_short/film-and-television-script-creation-2960efd1c55bbf3d.md) 的接口标准与 OpenAI 规范对齐，用法接近直接调用大模型（输入 [prompt](prompt.md) 即可），创作路径更自由。

## 支持的模型

| 应用 | 可选模型 | 默认 |
| --- | --- | --- |
| 电商文案智能可控生成 | 千问-Max、千问-Plus；可控式生成另涉及全妙可控式 LLM 标准/高级模型 | — |
| 传媒/零售文章风格与格式学习 | 通义千问-Max（**不支持修改**） | 通义千问-Max |
| 影视传媒视频理解（VL） | 通义千问 VL-Max-Latest、千问 VL-Max、千问 VL-Plus-Latest、千问 VL-Plus | — |
| 影视传媒视频理解（LLM） | 千问-Max-Latest / Max / Plus-Latest / Plus、DeepSeek-R1、通义千问 2.5-7B-1M、Qwen3-235B-A22B（思考/非思考） | — |
| 泛企业 VOC 挖掘 | 千问系列 | 千问-Max |
| 泛企业线索挖掘 | 通义千问-Max、Plus、Max-Latest、Plus-Latest、Long | 千问-Max |
| 网络内容安全审核 | 千问系列 | 千问-Max |
| 作文批改助手 | 通义千问3-作业学习强化模型、通义千问-作业学习校对模型V2；OCR 视觉模型默认通义千问VL-OCR-Max | 千问3-作业学习强化模型 |

## 关键参数与输入限制

### 文本类应用

- **文风学习**（[传媒/零售文章风格与格式学习](../../raw/_short/media-retail-article-style-and-format-learning-8c4530ece55cc26f.md)）：文章样例最多 10 篇、总字数 ≤ 4000；参考素材最多 10 篇、总字数 ≤ 4000。可将已有分析结果回填到**已有分析结果**框，仅重跑学习步骤以节省 Token。
- **电商文案**：高级配置中的「核心技能」「优先原则和限制约束」「正面样本」会与内置提示词合并输入模型，**冲突时以用户输入为准**。
- **标签/维度定义**：VOC 挖掘支持两级标签，层级用 `-` 分隔（如 `品牌名称-产品功能`）；线索挖掘的任务描述 ≤ 500 字，标签名称 ≤ 20 字符、标签含义和取值 ≤ 2000 字符，批量粘贴分隔符可选 Tab、`@@@` 或自定义。
- **输出格式**：推荐 JSON，KEY 需与标签一一对应；可点击**智能生成JSON格式**由模型生成草稿，但必须人工核对。
- **VOC 批量素材**：支持 `.xlsx`、`.xls`、`.txt`、`.csv`、`.pdf`、`.docx`、`.md`，单文件 ≤ 20MB。
- **筛选维度**（VOC）：开启后先筛选再挖掘，仅符合条件的 VOC 参与打标。勾选**保存输入项**后配置存于浏览器本地，切换账号或清理本地存储会丢失。
- **作文批改**：年级覆盖初一至高三；照片输入仅支持 1 张、≤ 10MB；开启**补充其他评阅要点**会额外触发一次模型推理并消耗 Token。

### 视频理解

详见 [影视传媒视频理解](../../raw/_short/media-video-understanding-88ff09e6c563b210.md)。

- **格式**：`.flv`、`.ts`、`.avi`、`.wmv`、`.mpg`、`.mkv`、`.mov`、`.mp4`，支持中英文视频。
- **链路**：视频处理 → ASR → 抽帧 → VL 分析（中间结果，输出较长）→ 文本加工（最终业务结果）。一次 VL 理解可复用给多个下游子任务，**文本模型任务最多添加 3 个**。
- **抽帧策略**：快速 / 标准 / 自定义；`snapshotInterval` 取值 1~10，间隔越长 Token 越省、细节越少。
- **人物识别**：控制台最多识别 3 个人物，每人 1 张图片；人脸相似度阈值 0.1~1（推荐 0.45~0.65，默认 0.5）；每片段抽帧数 1~5（默认与推荐 3）。
- **多语言**：控制台列出中文、英语、法语、日语、中英文自由说。
- **内置输出项**：视频时间戳+字幕、思维导图、视频标题；参考示例覆盖内容描述、结构解析、标签分类、问答、内容挖掘、视频检索、分析、营销、学习示例、游戏赛事等大类 Prompt 模板。
- **降本手段**：VL/LLM 换小尺寸模型、增大抽帧间隔与调小图片像素、有字幕时关闭 ASR、并发控制在 2 以内（2 并发不收并发费用）。

> **注意**：视频大小/时长限制在原文中存在多处不一致——「效果调试」写在线 <512MB、≤60 分钟，离线 <1G；「API 示例」写实时 <200MB、≤30 分钟，异步 <450MB、≤60 分钟；「常见问题」写 <200MB、≤10 分钟；对比表又写在线最长 60 分钟、异步可扩至 4 小时、默认 1G 最高 4G。集成前请以控制台 API 页面与最新接口文档为准，或先用小视频实测。

> **注意**：人物识别数量（3 人 vs 对比表 16 个自定义角色）、多语言数量（5 种 vs 10+ 种）、模板数量（10 大类 vs 11 个场景 29 个模板）在不同章节口径不同，属于文档版本差异，建议以控制台实际可选项为准。

### 车机网络热点信息互动问答

详见 [车机网络热点信息互动问答](../../raw/_short/car-machine-content-platform-news-hot-list-inter-5e947327d29f600b.md)。

- **默认播报单**：覆盖科技、娱乐、经济、社会、体育、教育、旅游、文化 8 个频道，每条含热点名称、新闻数量、官方热度指数；数据离线生成，**每 4 小时更新一次**（约 00:30、04:30、08:30、12:30、16:30、20:30），请按更新时间调度调用。
- **自定义播报单**：可配置每频道新闻数量，默认「全部」，或取热度前 20 以内。
- **聚合摘要风格**：开关打开后自定义 [prompt](prompt.md)，支持 `{hotTopic}`、`{titleSummaries}` 占位符，可指定任务描述、人设风格、输出格式、字数。
- **互动问答**：数据范围二选/多选——仅播报单内信息，或允许检索原始素材与互联网开放域（后者会附带 3 个推荐 query）；配图可选不配图或 1~3 张；交互模式可选「AI 先抛出话题」或「等待用户先提问」。
- **个性化推荐策略**：暂不支持自助调试，需通过钉钉群（群号 116015001424）以离线形式支持测试。

## 计费要点

- 多数应用（文风学习、剧本创作、车机热点问答）为**限时免费**，额度用完后按实际调用模型的输入/输出 Token 后付费。
- [电商文案智能可控生成](../../raw/_short/intelligent-and-controllable-generation-of-e-com-2b318e596c72856a.md)：除全妙可控式 LLM 标准模型、高级模型外，其他模型参与新用户限时免费福利；可控式模型走独立计费文档。
- 影视传媒视频理解按 Token 后付费，需先单独开通商品。
- 作文批改助手当前使用的通义千问3-作业学习强化模型输入输出限时免费。
- 线索挖掘应用详情页给出的参考价（千问-Plus-Latest 输入 ¥0.0008/千 tokens、输出 ¥0.002/千 tokens；Max-Latest 输入 ¥0.0024、输出 ¥0.0096；Qwen-Long 输入 ¥0.0005、输出 ¥0.002）仅为文档快照。

> **注意**：上述价格与「限时免费」状态均可能随官方调价变化，计费口径请以百炼计费项文档和各应用「应用详情」页签的实时展示为准，不要硬编码到成本估算逻辑中。

## 开发注意事项

- **Token 消耗点**：文风学习中「文章特点分析」和「学习效果测试」都消耗 Token；点击**重新分析特点并学习**会重复计费，若只想改写作结果，请回填已有分析结果仅重跑学习步骤。视频理解中 VL 分析随视频时长和抽帧密度近似线性增长，文本加工受时长影响较小。
- **并发**：视频理解实时模式共享资源池、最多 1 并发；异步模式每个主账号 2 个免费并发，可扩至 10，单任务 ≤ 1 万个视频、24 小时内完成。

> **注意**：视频理解「常见问题」建议并行调用控制在 20 QPM 以内，与 API 章节的 1 并发（实时）/ 2~10 并发（异步）描述不一致，且计费建议将并发控制在 2 以内。实际压测前请确认账号配额，必要时联系官方扩缩。

- **结果可靠性**：智能生成的 JSON 输出格式、模型打标结果都需人工抽检；内容安全审核定位为**辅助人工审核**，不应作为唯一合规判定依据。
- **状态易失**：剧本创作点击**开启新剧本**会清空原剧本，需先**下载剧本**；VOC 的「保存输入项」依赖浏览器本地存储，不适合多人协作场景，配置应通过 API 参数固化。
- **长视频处理**：超过在线时长上限的视频需走异步 API，功能相同但控制台不支持预览结果。

## 来源文档

- [传媒/零售文章风格与格式学习](../../raw/_short/media-retail-article-style-and-format-learning-8c4530ece55cc26f.md) · [官网](https://help.aliyun.com/zh/model-studio/media-retail-article-style-and-format-learning)
- [使用指南](../../raw/_short/light-application-guidelines-for-use-9c20b0e0235f974c.md) · [官网](https://help.aliyun.com/zh/model-studio/light-application-guidelines-for-use)
- [电商文案智能可控生成](../../raw/_short/intelligent-and-controllable-generation-of-e-com-2b318e596c72856a.md) · [官网](https://help.aliyun.com/zh/model-studio/intelligent-and-controllable-generation-of-e-commerce-copywriting)
- [影视互娱剧本创作](../../raw/_short/film-and-television-script-creation-2960efd1c55bbf3d.md) · [官网](https://help.aliyun.com/zh/model-studio/film-and-television-script-creation)
- [车机网络热点信息互动问答](../../raw/_short/car-machine-content-platform-news-hot-list-inter-5e947327d29f600b.md) · [官网](https://help.aliyun.com/zh/model-studio/car-machine-content-platform-news-hot-list-interaction)
- [影视传媒视频理解](../../raw/_short/media-video-understanding-88ff09e6c563b210.md) · [官网](https://help.aliyun.com/zh/model-studio/media-video-understanding)
- [泛企业VOC挖掘](../../raw/_short/pan-enterprise-voc-mining-24240a9c49d3d7b5.md) · [官网](https://help.aliyun.com/zh/model-studio/pan-enterprise-voc-mining)
- [泛企业线索挖掘](../../raw/_short/pan-enterprise-clue-mining-ac62dc5c4b8992ae.md) · [官网](https://help.aliyun.com/zh/model-studio/pan-enterprise-clue-mining)
- [作文批改助手](../../raw/_short/composition-correction-assistant-026b16e12789aa24.md) · [官网](https://help.aliyun.com/zh/model-studio/composition-correction-assistant)
- [网络内容安全审核](../../raw/_short/network-content-security-audit-d7f9cf239f3d3564.md) · [官网](https://help.aliyun.com/zh/model-studio/network-content-security-audit)


