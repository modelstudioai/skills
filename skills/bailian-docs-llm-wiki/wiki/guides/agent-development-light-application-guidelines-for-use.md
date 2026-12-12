# agent development light application guidelines for use

全妙轻应用系列是百炼应用广场中一组面向具体业务场景的预置应用（文案生成、剧本创作、视频理解、VOC/线索挖掘、内容审核、作文批改等），无需搭建工作流即可在控制台完成配置与效果调试。每个轻应用在调试完成后都会生成对应的 API 示例，可直接复制到业务代码中调用。本文汇总各轻应用的可用模型、关键参数、调用方式与限制。

## 应用清单

完整列表见 [使用指南](../../raw/_short/light-application-guidelines-for-use-9c20b0e0235f974c.md)：

| 应用 | 主要能力 |
| --- | --- |
| 电商文案智能可控生成 | 7 类营销文体 + 可控式生成（商品标题/摘要/标题翻译），支持字数控制 |
| 传媒/零售文章风格与格式学习 | 零代码分析样例文章文风，产出文体分析结果并按该文风创作 |
| 影视互娱剧本创作 | 开放式指令 + 交互式长剧本写作，内置 agent 链路保持上下文一致 |
| 影视传媒视频理解 | ASR + 抽帧 VL 分析 + LLM 文本加工，一次视觉理解复用多个下游任务 |
| 车机网络热点信息互动问答 | 官方聚合新闻播报单、聚合摘要改写、围绕新闻的互动问答 |
| 泛企业 VOC 挖掘 | 对评论/客服记录等非结构化数据按自定义标签打标 |
| 泛企业线索挖掘 | 从对话/通话记录提取用户画像与销售线索 |
| 网络内容安全审核 | 违规内容检测 + 文字标点校对与修改建议 |
| 作文批改助手 | 结构化评分、评语、改进建议，支持照片 OCR 输入 |

## 支持的模型

| 应用 | 可选模型 |
| --- | --- |
| 电商文案智能可控生成 | 千问-Max、千问-Plus；可控式生成使用全妙可控式 LLM 标准/高级模型 |
| 传媒/零售文章风格与格式学习 | 固定通义千问-Max，**不支持修改** |
| 影视传媒视频理解（VL） | 通义千问 VL-Max-Latest、千问 VL-Max、千问 VL-Plus-Latest、千问 VL-Plus |
| 影视传媒视频理解（LLM） | 千问-Max-Latest / Max / Plus-Latest / Plus、DeepSeek-R1、通义千问 2.5-7B-1M、Qwen3-235B-A22B（思考/非思考） |
| 泛企业 VOC 挖掘 / 网络内容安全审核 | 默认千问-Max |
| 泛企业线索挖掘 | 通义千问-Max / Plus / Max-Latest / Plus-Latest / Long，默认千问-Max |
| 作文批改助手 | 通义千问 3-作业学习强化模型、通义千问-作业学习校对模型 V2；OCR 默认通义千问 VL-OCR-Max |

模型选择与调试步骤详见 [电商文案智能可控生成](../../raw/_short/intelligent-and-controllable-generation-of-e-com-2b318e596c72856a.md) 与 [影视传媒视频理解](../../raw/_short/media-video-understanding-88ff09e6c563b210.md)。

## 关键参数

### 文本类应用（VOC / 线索 / 内容审核）

- **任务描述**：说明打标任务背景，线索挖掘限 500 字。
- **标签定义**：`标签名称 + 标签含义/取值`，支持单条添加与批量粘贴；批量输入每行一组，分隔符可选 Tab（适配 Excel）、`@@@` 或自定义。线索挖掘中标签名称限 20 字符、含义与取值限 2000 字符。
- **多级标签**：VOC 挖掘目前支持两级，用 `-` 连接，如 `品牌名称-产品功能`。
- **补充业务知识**：输入业务背景、注意事项、few-shot 示例。
- **输出格式**：推荐 JSON，KEY 需与标签一一对应；可点击「智能生成 JSON 格式」由模型生成后自行校验。
- **筛选维度**（VOC 可选）：先筛选再挖掘，仅命中条件的 VOC 参与打标。
- **批量素材**：支持 `.xlsx/.xls/.txt/.csv/.pdf/.docx/.md`，单文件 ≤ 20 MB。

参见 [泛企业VOC挖掘](../../raw/_short/pan-enterprise-voc-mining-24240a9c49d3d7b5.md) 和 [泛企业线索挖掘](../../raw/_short/pan-enterprise-clue-mining-ac62dc5c4b8992ae.md)。

### 视频理解

- **文本加工任务**：最多添加 3 个，每个任务独立 Prompt；内置内容描述、结构解析、标签分类、问答、内容挖掘、视频检索、分析、营销、学习示例、游戏赛事等模板。
- **抽帧策略**：快速 / 标准 / 自定义；`snapshotInterval` 取值 1~10，间隔越长 Token 越少、细节损失越大。
- **人物身份识别**：最多 3 个人物，每人 1 张图片；人脸相似度阈值 0.1~1（推荐 0.45~0.65，默认 0.5）；每片段抽帧数 1~5（默认 3）。
- **多语言识别**：中文、英语、法语、日语、中英文自由说。
- **其他输出项**：时间戳+字幕、思维导图、视频标题。
- **并发配置**：通过 `GetVideoAnalysisConfig` / `UpdateVideoAnalysisConfig` 查看与扩缩。

### 其他应用

- **文风学习**：文章样例最多 10 篇、总字数 ≤ 4000；参考素材最多 10 篇、总字数 ≤ 4000。可将分析结果回填「已有分析结果」，仅重跑创作以节省 Token。
- **车机问答**：8 个频道（科技/娱乐/经济/社会/体育/教育/旅游/文化），每频道可选全量或热度前 20；答案配图 0~3 张；可选「AI 先抛话题」或「等待用户提问」。
- **作文批改**：年级（初一至高三）、作文总分、题目；照片输入仅支持 1 张、≤ 10 MB。

## 使用方式

1. **入口**：百炼控制台 → 应用广场 → 找到「全妙-xxx」卡片 → 查看详情/立即体验。
2. **效果调试**：按页面步骤填写素材、模型、Prompt/标签、输出格式，点击「创作 / 开始挖掘 / 开始分析」，右侧查看结果。
3. **API 页签**：调试完成后自动生成调用示例（多数应用提供 Java 与 Python），复制即可集成。
   - Endpoint 示例：`quanmiaolightapp.cn-beijing.aliyuncs.com`；SDK 客户端如 `quanmiaolightapp20240801.AsyncClient`。
   - AK/SK 建议通过 `System.getenv` 等方式从环境变量读取，不要硬编码。
4. **调用模式**：
   - 单条实时流式 API：一次请求一段文本，SSE（Server-Sent Events）流式返回。
   - 批处理 API：提交文件或多段文本后创建任务，用任务 ID 轮询状态直至结束再取结果。
   - 视频理解额外区分实时（在线）与异步（离线）模式，超过在线时长上限的视频需走异步 API，页面不支持预览异步结果。
   - 剧本创作接口与 OpenAI 规范对齐，输入 prompt 即可使用。
5. **车机播报单**：官方聚合数据每 4 小时离线更新（约 00:30、04:30、08:30、12:30、16:30、20:30），按更新时间按需调用；个性化推荐策略需通过钉钉群（116015001424）以离线方式支持测试。

## 限制与注意事项

### 视频规格与并发

> **注意**：[影视传媒视频理解](../../raw/_short/media-video-understanding-88ff09e6c563b210.md) 内部对视频规格的描述不一致：效果调试章节写「在线 <512 MB、≤60 分钟；离线 <1 GB」；API 章节写「实时 <200 MB、≤30 分钟、最多 1 并发；异步 <450 MB、≤60 分钟、单任务 ≤1 万个视频」；常见问题写「<200 MB、≤10 分钟」；对比表又写「在线最长 60 分钟、异步可扩至 4 小时、默认 1 GB 可扩至 4 GB」。人物识别数量（3 人 vs 16 人）、多语言数量（5 种 vs 10+ 种）同样存在出入。以控制台 API 页面与最新计费/接口文档为准，接入前建议实测确认。

- 视频格式：`.flv/.ts/.avi/.wmv/.mpg/.mkv/.mov/.mp4`，分辨率 <1080P，支持中英文。
- 异步模式每个主账号默认 2 个免费并发，可扩至 10；任务 24 小时内完成；2 并发以内不收并发费用。
- 常见问题建议并行调用控制在 20 QPM 以内，与「实时最多 1 并发」的表述口径不同，需按实际配额规划。

### Token 与成本

- 视频链路中 VL 分析与文本加工分别消耗对应模型 Token；视频越长、抽帧间隔越短，VL Token 近似线性增长。降本手段：小尺寸模型、增大抽帧间隔与减小图片像素、有字幕时关闭 ASR、并发控制在 2 以内。
- 文风学习中「重新分析特点并学习」会同时消耗分析与创作 Token；仅重跑创作时复用已有分析结果不额外计费。
- 作文批改开启「补充其他评阅要点」会额外触发一次模型推理并消耗 Token。

### 计费口径

> **注意**：各应用计费策略不统一。文风学习、剧本创作、车机问答标注为「限时免费，额度用完后按 Token 后付费」；作文批改标注输入输出限时免费；视频理解为纯后付费且需单独开通；电商文案中全妙可控式 LLM 标准/高级模型**不参与**新用户限时免费福利。免费额度与价格随时可能调整，请以控制台「应用详情 → 计费规则」和官方计费文档为准。

### 其他

- VOC 挖掘勾选「保存输入项」后配置存于浏览器本地，切换账号或清除本地存储会丢失。
- 剧本创作点击「开启新剧本」并二次确认后会清空原剧本内容，请先下载或复制。
- 电商文案的高级配置会与内置提示词合并，冲突时以用户输入为准。
- 内容审核结果为辅助人工审核的建议，不应作为唯一合规判定依据。

## 来源文档

- [使用指南](../../raw/_short/light-application-guidelines-for-use-9c20b0e0235f974c.md) · [官网](https://help.aliyun.com/zh/model-studio/light-application-guidelines-for-use)
- [传媒/零售文章风格与格式学习](../../raw/_short/media-retail-article-style-and-format-learning-8c4530ece55cc26f.md) · [官网](https://help.aliyun.com/zh/model-studio/media-retail-article-style-and-format-learning)
- [电商文案智能可控生成](../../raw/_short/intelligent-and-controllable-generation-of-e-com-2b318e596c72856a.md) · [官网](https://help.aliyun.com/zh/model-studio/intelligent-and-controllable-generation-of-e-commerce-copywriting)
- [影视互娱剧本创作](../../raw/_short/film-and-television-script-creation-2960efd1c55bbf3d.md) · [官网](https://help.aliyun.com/zh/model-studio/film-and-television-script-creation)
- [车机网络热点信息互动问答](../../raw/_short/car-machine-content-platform-news-hot-list-inter-5e947327d29f600b.md) · [官网](https://help.aliyun.com/zh/model-studio/car-machine-content-platform-news-hot-list-interaction)
- [影视传媒视频理解](../../raw/_short/media-video-understanding-88ff09e6c563b210.md) · [官网](https://help.aliyun.com/zh/model-studio/media-video-understanding)
- [泛企业VOC挖掘](../../raw/_short/pan-enterprise-voc-mining-24240a9c49d3d7b5.md) · [官网](https://help.aliyun.com/zh/model-studio/pan-enterprise-voc-mining)
- [网络内容安全审核](../../raw/_short/network-content-security-audit-d7f9cf239f3d3564.md) · [官网](https://help.aliyun.com/zh/model-studio/network-content-security-audit)
- [泛企业线索挖掘](../../raw/_short/pan-enterprise-clue-mining-ac62dc5c4b8992ae.md) · [官网](https://help.aliyun.com/zh/model-studio/pan-enterprise-clue-mining)
- [作文批改助手](../../raw/_short/composition-correction-assistant-026b16e12789aa24.md) · [官网](https://help.aliyun.com/zh/model-studio/composition-correction-assistant)


