# agent development light application guidelines for use

全妙轻应用系列是百炼应用广场中一组开箱即用的场景化 Agent 应用，覆盖营销文案生成、文风学习、剧本创作、视频理解、新闻聚合播报、VOC/线索挖掘、内容安全审核和作文批改等场景。每个轻应用均提供「应用详情 → 效果调试 → API」的统一使用路径：先在控制台完成 Prompt 与参数调试，再直接复制生成的 API 示例集成到业务系统。本文汇总各轻应用的模型支持、关键参数、调用方式与限制，供开发者快速选型和接入。

## 应用清单

完整目录见 [使用指南](../../raw/_short/light-application-guidelines-for-use-9c20b0e0235f974c.md)。

| 轻应用 | 核心能力 | 入口卡片 |
| --- | --- | --- |
| 电商文案智能可控生成 | 商品标题/摘要/翻译、7 类营销文体，支持字数控制 | 全妙-电商文案智能可控生成 |
| 传媒/零售文章风格与格式学习 | 零代码分析文风，生成自定义文体文章 | 全妙-传媒/零售文章风格与格式学习 |
| 影视互娱剧本创作 | 长篇剧本、开放式指令、交互式写作 | 全妙-影视互娱剧本创作 |
| 影视传媒视频理解 | ASR+VLM+LLM 串联，视频标签/摘要/问答 | 全妙-影视传媒视频理解 |
| 车机网络热点信息互动问答 | 新闻聚类、聚合摘要、互动播报 | 全妙-车机网络热点信息互动问答 |
| 泛企业 VOC 挖掘 | 非结构化 VOC 智能打标 | 泛企业VOC挖掘 |
| 泛企业线索挖掘 | 用户画像、二次销售机会、竞品线索 | 泛企业线索挖掘 |
| 网络内容安全审核 | 违规内容检测 + 文档校对 | 网络内容安全审核 |
| 作文批改助手 | 评分、评语、修改建议、图片 OCR 提取 | 作文批改助手 |

统一入口：百炼控制台 **应用广场**（`https://bailian.console.aliyun.com/#/app-market`），在卡片上单击「查看详情」或「立即体验」进入轻应用控制台。

## 支持的模型

| 应用 | 可选模型 | 默认值 |
| --- | --- | --- |
| 电商文案智能可控生成 | 千问-Max、千问-Plus（可控式写作使用全妙可控式 LLM 标准/高级模型） | — |
| 传媒/零售文章风格与格式学习 | 通义千问-Max（**不支持修改**） | 通义千问-Max |
| 影视传媒视频理解（VL） | 通义千问VL-Max-Latest、千问VL-Max、千问VL-Plus-Latest、千问VL-Plus | — |
| 影视传媒视频理解（文本加工） | 千问-Max-Latest、千问-Max、千问-Plus-Latest、千问-Plus、DeepSeek-R1、通义千问2.5-7B-1M、Qwen3-235B-A22B（思考/非思考） | — |
| 泛企业 VOC 挖掘 / 网络内容安全审核 | 千问系列 | 千问-Max |
| 泛企业线索挖掘 | 通义千问-Max、Plus、Max-Latest、Plus-Latest、Long | 千问-Max |
| 作文批改助手 | 通义千问3-作业学习强化模型、通义千问-作业学习校对模型V2；视觉模型默认通义千问VL-OCR-Max | 作业学习强化模型 |

> **注意**：[电商文案智能可控生成](../../raw/_short/intelligent-and-controllable-generation-of-e-com-2b318e596c72856a.md) 的「效果调试」章节写明可选千问-Max/Plus，但计费说明中区分的是「全妙可控式 LLM 标准模型/高级模型」。二者对应关系文档未明确，接入前请以控制台实际下拉项与计费页为准。

## 关键参数

### 文本生成类

- **电商文案**（[原文](../../raw/_short/intelligent-and-controllable-generation-of-e-com-2b318e596c72856a.md)）
  - 基础配置：创作类型（小红书笔记、测评文案、朋友圈推广、活动宣传、广告词、旅游推广、其他；可控式为商品标题/摘要/标题翻译）、创作主题及参考素材、模型。
  - 高级配置：核心技能（局部要求）、优先原则和限制约束（全局约束）、正面样本（few-shot 风格对齐）。高级配置与内置 Prompt 合并输入，**冲突时以用户输入为准**。
- **文风学习**（[原文](../../raw/_short/media-retail-article-style-and-format-learning-8c4530ece55cc26f.md)）
  - 文章样例：最多 10 篇，总字数 ≤ 4000 字。
  - 参考素材：最多 10 篇，总字数 ≤ 4000 字。
  - 支持把「文章特点分析结果」回填到**已有分析结果**框，跳过分析直接重跑学习，节省 Token。
- **剧本创作**（[原文](../../raw/_short/film-and-television-script-creation-2960efd1c55bbf3d.md)）：接口对齐 OpenAI 规范，输入 prompt 即可；内置 agent 链路解决长上下文逻辑对齐与细节遗忘。支持「整理剧本」「下载/复制剧本」「开启新剧本」（**会清空原剧本，需二次确认**）。

### 打标/审核类（VOC、线索、内容安全）

三者参数结构一致：**素材 → 任务描述 → 标签/维度定义 → 输出格式 →（可选）高级功能**。

- 标签定义：标签名称 + 标签含义（线索挖掘还需取值），支持单条添加与批量粘贴自动识别。
  - VOC 支持两级标签，层级用 `-` 分隔，如 `品牌名称-产品功能`。
  - 线索挖掘：任务描述 ≤ 500 字，标签名称 ≤ 20 字符，标签含义和取值 ≤ 2000 字符；批量分隔符可选 Tab / `@@@` / 自定义。
- 输出格式：推荐 JSON，KEY 需与标签一一对应；可点击「智能生成 JSON 格式」由模型生成后自行校验。
- 补充业务知识：填写业务背景、注意事项、任务示例。
- VOC 高级功能：筛选维度（先筛后挖）、保存输入项（**仅存浏览器本地，换账号或清缓存即丢失**）。
- VOC 批量素材：`.xlsx/.xls/.txt/.csv/.pdf/.docx/.md`，单文件 ≤ 20MB。

### 影视传媒视频理解

详见 [影视传媒视频理解](../../raw/_short/media-video-understanding-88ff09e6c563b210.md)。

- 处理链路：视频处理 → ASR → 抽帧 → VL 分析（中间结果，输出较长）→ 文本加工（最多 3 个文本模型任务）。
- 内置 10 大场景模板：内容描述、结构解析、标签分类、问答、内容挖掘、视频检索、分析、营销、学习示例、游戏赛事。
- 其他可选输出：视频时间戳+字幕、思维导图、视频标题。
- 高级功能关键取值：
  - 抽帧策略：快速 / 标准 / 自定义；`snapshotInterval` 取值 1~10，间隔越大 Token 越省、细节越少。
  - 多语言识别：中文、英语、法语、日语、中英文自由说。
  - 人物身份识别：最多 3 人，每人 1 张图片。
  - 人脸相似度阈值：0.1~1，默认 0.5，推荐 0.45~0.65。
  - 每片段匹配角色抽帧数：1~5，默认与推荐值 3。
- 并发与配额通过 `GetVideoAnalysisConfig` / `UpdateVideoAnalysisConfig` 查看和扩缩。

### 车机网络热点信息互动问答

参见 [车机网络热点信息互动问答](../../raw/_short/car-machine-content-platform-news-hot-list-inter-5e947327d29f600b.md)。

- 官方播报单覆盖科技、娱乐、经济、社会、体育、教育、旅游、文化 8 个频道，**每 4 小时更新**（约 00:30、04:30、08:30、12:30、16:30、20:30），API 读取的是离线预备数据，请按更新时间调度。
- 每频道新闻数量：全量（默认）或热度前 20 以内自定义。
- 聚合摘要 Prompt 变量：`{hotTopic}`、`{titleSummaries}`，可自定义人设、格式、字数。
- 互动数据范围（多选）：仅播报单内信息 / 允许检索原始素材与互联网开放域（后者额外返回 3 个推荐 query）。
- 配图：不配图或 1~3 张；对话模式可选「AI 先抛话题」或「用户先提问」。
- 个性化推荐策略需联系官方以离线方式测试。

### 作文批改助手

参见 [作文批改助手](../../raw/_short/composition-correction-assistant-026b16e12789aa24.md)。

- 年级：初一至高三共 6 档；可设置作文总分与题目。
- 作文输入：直接文本，或图片 OCR 提取（默认通义千问VL-OCR-Max，**仅 1 张照片，≤ 10MB**）。
- 预置评阅点：打分、优点总结、改进建议、评语；开启「补充其他评阅要点」会**额外触发一次模型推理并消耗 Token**。

## 使用方式

1. 应用广场进入目标轻应用控制台。
2. **应用详情**页签：查看功能描述、目标客群、最佳实践、计费规则。
3. **效果调试**页签：按分步配置填写素材、模型、Prompt、标签/维度与输出格式，可用官方示例一键填充；点击「创作 / 开始挖掘 / 开始分析」查看右侧结果。
4. **API**页签：复制自动生成的调用示例（多数应用提供 Java 与 Python 两种语言）。
   - Endpoint 示例：`quanmiaolightapp.cn-beijing.aliyuncs.com`；SDK 包 `quanmiaolightapp20240801`（含 `AsyncClient`）。
   - AK/SK 建议通过 `System.getenv` 等环境变量注入，不要硬编码。

### 调用模式

| 模式 | 说明 | 适用应用 |
| --- | --- | --- |
| 单条实时流式 | 一次请求一段文本，SSE（Server-Sent Events）流式返回 | VOC 挖掘、线索挖掘、内容安全审核、作文批改 |
| 批处理（异步） | 提交文件或多段文本创建任务，用任务 ID 轮询状态直至结束取结果 | 同上 |
| 实时在线 / 异步离线 | 视频理解专用，配额与视频规格不同 | 影视传媒视频理解 |

视频理解异步模式：每个阿里云主账号 2 个免费并发，可扩至 10 并发；任务 24 小时内完成；单次任务 ≤ 1 万个视频文件。批量场景可并行调用 API 提升吞吐，官方建议并发控制在 20 QPM 以内。

## 限制与注意事项

### 视频规格（存在多处不一致，务必以控制台/API 文档为准）

> **注意**：[影视传媒视频理解](../../raw/_short/media-video-understanding-88ff09e6c563b210.md) 内部对视频上限的描述互相冲突：
> - 「效果调试」：在线单视频 < 512MB、< 1080P、≤ 60 分钟；离线 < 1G，时长可通过 `UpdateVideoAnalysisConfig` 扩缩。
> - 「查看 API 示例」：实时 ≤ 30 分钟且 < 200MB；异步每视频 ≤ 60 分钟且 < 450MB。
> - 「常见问题 1」：< 200MB、≤ 10 分钟。
> - 「与基模对比」表：在线最长 60 分钟、异步可扩至 4 小时，默认 3 个视频可扩展，大小默认 1G 最高 4G。
>
> 这些数值明显来自不同版本，建议按最保守值（200MB / 30 分钟 / 1080P）做兜底校验，超限走异步 API，并在接入前向控制台确认当前配额。

> **注意**：同一文档中「人物身份识别最多 3 人」「多语言支持 5 种」与对比表中的「16 个自定义角色人脸」「10+ 种语言」矛盾；对比表还提到未上线的 `qwen3.6-thinking` 基模数据，属推测性内容，不应作为容量规划依据。

其他限制：

- 支持视频格式：`.flv`、`.ts`、`.avi`、`.wmv`、`.mpg`、`.mkv`、`.mov`、`.mp4`；支持中英文视频。
- 超过在线时长上限的视频需走异步 API，**异步结果目前不支持页面预览**。
- 文风学习的文章样例与参考素材各自 ≤ 10 篇 / 4000 字，超出需自行裁剪。
- 剧本创作「开启新剧本」不可撤销，先下载或复制原稿。
- VOC「保存输入项」为浏览器本地存储，不能作为持久化配置方案。

### Token 与成本

- 文风学习：分析结果与学习结果均消耗 Token；点击「重新分析特点并学习」两者都重新计费；若回填已有分析结果只跑学习，则仅学习结果计费。
- 视频理解：VL 分析消耗视觉模型 Token，文本加工消耗文本模型 Token。视频越长、抽帧间隔越短，VL Token 近似线性增长；视频时长对文本加工 Token 影响不大。
- 降本手段：VL/LLM 选用小尺寸模型、增大抽帧间隔并调小图片像素、视频自带字幕时关闭 ASR、并发控制在 2 以内（2 并发不收并发费）。
- 作文批改：开启「补充其他评阅要点」额外一次推理计费。

### 计费口径

- 电商文案：全妙可控式 LLM 标准/高级模型**不参与**新用户限时免费，其余模型参与；详见对应轻应用计费文档。
- 文风学习、剧本创作、车机热点：限时免费，额度用尽后按输入/输出 Token 后付费。
- 视频理解：按实际调用模型 Token 后付费，需先开通商品。
- 作文批改：当前使用通义千问3-作业学习强化模型，输入输出限时免费。
- 线索挖掘文档给出的单价（Plus-Latest 输入 ¥0.0008/千 tokens、输出 ¥0.002/千 tokens；Max-Latest 输入 ¥0.0024、输出 ¥0.0096；Qwen-Long 输入 ¥0.0005、输出 ¥0.002）为文档快照。

> **注意**：上述价格与「限时免费」政策均可能随官方调整而变化，且不同轻应用引用的计费文档入口不统一（部分指向「计费项」，部分指向「妙搜妙读 API 计费」）。生产接入前请以百炼控制台计费页与对应轻应用计费文档的最新版本为准。

## 来源文档

- [使用指南](../../raw/_short/light-application-guidelines-for-use-9c20b0e0235f974c.md) · [官网](https://help.aliyun.com/zh/model-studio/light-application-guidelines-for-use)
- [电商文案智能可控生成](../../raw/_short/intelligent-and-controllable-generation-of-e-com-2b318e596c72856a.md) · [官网](https://help.aliyun.com/zh/model-studio/intelligent-and-controllable-generation-of-e-commerce-copywriting)
- [传媒/零售文章风格与格式学习](../../raw/_short/media-retail-article-style-and-format-learning-8c4530ece55cc26f.md) · [官网](https://help.aliyun.com/zh/model-studio/media-retail-article-style-and-format-learning)
- [影视互娱剧本创作](../../raw/_short/film-and-television-script-creation-2960efd1c55bbf3d.md) · [官网](https://help.aliyun.com/zh/model-studio/film-and-television-script-creation)
- [影视传媒视频理解](../../raw/_short/media-video-understanding-88ff09e6c563b210.md) · [官网](https://help.aliyun.com/zh/model-studio/media-video-understanding)
- [车机网络热点信息互动问答](../../raw/_short/car-machine-content-platform-news-hot-list-inter-5e947327d29f600b.md) · [官网](https://help.aliyun.com/zh/model-studio/car-machine-content-platform-news-hot-list-interaction)
- [泛企业VOC挖掘](../../raw/_short/pan-enterprise-voc-mining-24240a9c49d3d7b5.md) · [官网](https://help.aliyun.com/zh/model-studio/pan-enterprise-voc-mining)
- [泛企业线索挖掘](../../raw/_short/pan-enterprise-clue-mining-ac62dc5c4b8992ae.md) · [官网](https://help.aliyun.com/zh/model-studio/pan-enterprise-clue-mining)
- [作文批改助手](../../raw/_short/composition-correction-assistant-026b16e12789aa24.md) · [官网](https://help.aliyun.com/zh/model-studio/composition-correction-assistant)
- [网络内容安全审核](../../raw/_short/network-content-security-audit-d7f9cf239f3d3564.md) · [官网](https://help.aliyun.com/zh/model-studio/network-content-security-audit)


