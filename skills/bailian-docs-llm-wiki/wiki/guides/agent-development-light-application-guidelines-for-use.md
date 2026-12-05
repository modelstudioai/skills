# agent development light application guidelines for use

百炼平台的全妙轻应用系列提供了一组面向特定业务场景的预置 AI 应用，涵盖营销文案生成、视频理解、内容审核、数据挖掘等方向。开发者可通过控制台进行效果调试，确认参数后直接获取 API 示例代码集成到业务系统中。本文汇总各轻应用的模型支持、关键配置、调用方式及使用限制，帮助开发者快速选型和接入。

## 轻应用总览

根据 [使用指南](../../raw/_short/light-application-guidelines-for-use-9c20b0e0235f974c.md)，当前全妙轻应用系列包含以下 9 个应用：

| 应用名称 | 核心能力 | 默认/可选模型 |
|---------|---------|-------------|
| 电商文案智能可控生成 | 商品标题、摘要、多类型营销文案 | 千问-Max / 千问-Plus |
| 传媒/零售文章风格与格式学习 | 零代码文风学习，自定义文体创作 | 通义千问-Max（不可修改） |
| 影视互娱剧本创作 | 交互式长篇剧本构建 | 内置 Agent 链路 |
| 影视传媒视频理解 | ASR + VLM + LLM 串联的视频分析 | VL: 千问VL-Max/Plus；LLM: 千问-Max/Plus、DeepSeek-R1、Qwen3-235B-A22B 等 |
| 车机网络热点信息互动问答 | 新闻聚合播报、互动问答 | 系统预置 |
| 泛企业VOC挖掘 | 非结构化评论/通话数据的标签化处理 | 千问-Max |
| 泛企业线索挖掘 | 用户画像与销售线索提取 | 千问-Max / Plus / Max-Latest / Plus-Latest / Long |
| 网络内容安全审核 | 涉黄暴恐侵权检测、文档校对 | 千问-Max |
| 作文批改助手 | 作文评分、语法检查、评语生成 | 通义千问3-作业学习强化模型 / 作业学习校对模型V2 |

所有应用均通过 **[应用广场](https://bailian.console.aliyun.com/#/app-market)** 进入，点击对应卡片的"查看详情"或"立即体验"即可打开控制台。

## 通用使用流程

各轻应用遵循统一的三步工作流：

1. **应用详情** — 查看功能描述、目标客群、最佳实践和计费规则。
2. **效果调试** — 在控制台配置输入素材、模型选择、Prompt 及高级参数，点击执行按钮预览结果。
3. **API 页签** — 调试完成后切换到 API 页签，获取自动生成的 Java / Python 调用示例代码，复制到项目中集成。

## 各应用关键参数与配置

### 电商文案智能可控生成

详见 [电商文案智能可控生成](../../raw/_short/intelligent-and-controllable-generation-of-e-com-2b318e596c72856a.md)。

分为两种创作模式：

- **基础营销文案写作**：支持 7 种创作类型（小红书笔记、商品测评、朋友圈推广、活动宣传、广告词、旅游推广、其他）。基础配置包括创作类型、主题及参考素材、模型选择。高级配置可补充核心技能要求、优先原则与限制约束、正面样本。
- **可控式营销文案写作**：支持生成商品标题、商品摘要、商品标题翻译，可精准控制输出字数范围。

高级配置中的自定义 Prompt 会与内置提示词合并输入模型，如有冲突以用户输入为准。

### 传媒/零售文章风格与格式学习

- 模型固定为通义千问-Max，不支持切换。
- **文章样例**：最多 10 篇，总字数 ≤ 4000 字。
- **参考素材**：最多 10 篇，总字数 ≤ 4000 字。
- 执行流程分两步：先分析文章特点，再测试学习效果。对分析结果不满意可点击"重新分析特点并学习"；仅对学习结果不满意时，可将已有分析结果粘贴到"已有分析结果"框中单独重跑学习步骤。

> **注意**：文章特点分析和学习效果测试均消耗 Token。仅执行"测试学习结果"时，已有的文章特点分析结果不消耗 Token，但学习效果测试结果仍会消耗 Token。

### 影视互娱剧本创作

- 接口标准与 OpenAI 规范对齐，输入 prompt 即可调用。
- 内置 Agent 链路解决长篇剧本的上下文逻辑对齐和细节遗忘问题。
- 支持两种交互方式：通过"怎么提问？"按钮按引导逐步构建（人物设定→场面设计→主题→剧本），或直接在对话框自由输入。
- 提供"整理剧本"功能，边写边合并到对应模块；支持下载和逐段复制。
- "开启新剧本"会清空当前内容，需二次确认。

### 影视传媒视频理解

详见 [影视传媒视频理解](../../raw/_short/media-video-understanding-88ff09e6c563b210.md)。

处理流程为：**视频上传 → ASR 提取 → 切片抽帧 → VL 视觉分析 → LLM 文本加工**。

**关键配置项：**

- **VL 模型**：千问VL-Max-Latest、千问VL-Max、千问VL-Plus-Latest、千问VL-Plus。
- **LLM 模型**：千问-Max-Latest、千问-Max、千问-Plus-Latest、千问-Plus、DeepSeek-R1、Qwen3-235B-A22B（思考/非思考模式）等。
- **文本加工任务**：最多添加 3 个并行任务，内置 10 大应用场景（内容描述、结构解析、标签分类、问答、内容挖掘、视频检索、分析、营销、学习示例、游戏赛事）。
- **抽帧策略**：快速 / 标准 / 自定义，间隔参数 `snapshotInterval` 取值 1~10，间隔越长 Token 消耗越少但精细度降低。
- **多语言识别**：中文、英语、法语、日语、中英文自由说。
- **人物身份识别**：最多 3 人，每人 1 张图片；人脸相似度阈值 0.1~1（推荐 0.45~0.65，默认 0.5）；每片段抽帧数 1~5（默认 3）。
- **附加输出**：视频时间戳+字幕、思维导图、自动生成视频标题。

**视频格式与大小限制：**

支持 `.flv`、`.ts`、`.avi`、`.wmv`、`.mpg`、`.mkv`、`.mov`、`.mp4`。

| 调用模式 | 单视频大小 | 分辨率 | 时长上限 | 并发 |
|---------|----------|-------|---------|-----|
| 实时（在线） | < 200 MB | < 1080P | ≤ 30 分钟 | 最多 1 并发 |
| 异步（离线） | < 450 MB | < 1080P | ≤ 60 分钟 | 默认 2 免费并发，可扩展至 10 |

> **注意**：原始文档中关于视频限制存在多处不一致。效果调试部分提到在线任务"小于 512MB、时长不超过 60 分钟"，而 API 说明部分明确实时模式为"< 200MB、≤ 30 分钟"；常见问题部分又写"小于 200MB、时长不超过 10 分钟"。异步模式在效果调试部分写"< 1G"，API 说明部分写"< 450MB"。**建议以 API 页签中的实际接口限制为准**，并在接入前通过 `GetVideoAnalysisConfig` 接口确认当前配额。

**降低 Token 消耗的方法：**
1. 增大抽帧间隔（`snapshotInterval`）。
2. VL 和 LLM 选用小尺寸模型。
3. 缩小抽帧图片像素尺寸。
4. 视频自带字幕时可关闭 ASR。
5. 并发控制在 2 以内（2 并发不收并发费用）。

### 车机网络热点信息互动问答

四步配置流程：

1. **配置播报单**：官方聚合新闻每 4 小时更新（约 00:30/04:30/08:30/12:30/16:30/20:30），覆盖科技、娱乐、经济等 8 个频道。可自定义每频道新闻数量（全量或热度前 20）。
2. **聚合摘要写作风格**：通过 Prompt 自定义人设风格、输出格式、字数、配图等。
3. **个性化推荐**：需联系官方以离线形式测试。
4. **互动问答**：支持两种数据范围——仅播报单内信息 / 允许搜索原始素材和开放域。可配置 1~3 张配图，选择"AI 先抛出话题"或"等待用户提问"模式。

### 泛企业 VOC 挖掘 & 泛企业线索挖掘

两者流程相似，核心差异在于挖掘目标：

| 配置项 | VOC 挖掘 | 线索挖掘 |
|-------|---------|---------|
| 输入方式 | 单条文本 / 批量文件（xlsx/xls/txt/csv/pdf/docx/md，≤ 20MB） | 单条文本（对话/通话记录） |
| 标签体系 | 支持两级标签，用"-"分隔（如"品牌名称-产品功能"） | 标签名称限 20 字符，含义和取值限 2000 字符 |
| 筛选维度 | 支持设置前置筛选条件 | 无 |
| 输出格式 | 推荐 JSON，支持智能生成 | JSON / Text，支持智能生成 |
| 任务描述 | 无字数限制说明 | 最多 500 字 |

两者均支持批量输入标签（换行分组，分隔符隔开名称与含义）、补充业务知识、保存输入项配置。

> **注意**：VOC 挖掘的"保存输入项"功能依赖浏览器本地存储，切换账号或清除存储后配置丢失。

### 网络内容安全审核

- 输入待审核文本（文章、评论等），默认模型千问-Max。
- 自定义审核维度和审核标准，支持单个添加或批量粘贴。
- 可补充业务知识作为上下文。
- 输出格式支持智能生成 JSON。

### 作文批改助手

- **年级**：初一至高三共 6 个选项。
- **输入方式**：直接输入文字 / 上传作文照片（AI OCR 提取，视觉模型默认通义千问VL-OCR-Max，支持 1 张照片，≤ 10MB）。
- **评阅模型**：通义千问3-作业学习强化模型 / 通义千问-作业学习校对模型V2。
- 预置评阅要点：打分、优点总结、改进建议、评语。开启"补充其他评阅要点"会额外触发一次模型推理，消耗额外 Token。

## API 调用方式

所有轻应用在效果调试完成后均可在 API 页签获取调用示例。根据应用类型，API 分为以下几种模式：

| 模式 | 协议 | 适用应用 | 说明 |
|-----|------|---------|-----|
| 单条实时流式 | SSE (Server-Sent Events) | VOC 挖掘、线索挖掘、内容审核、作文批改 | 输入一段文本，实时流式返回结果 |
| 批处理 | 异步任务轮询 | VOC 挖掘、线索挖掘、内容审核、作文批改 | 提交文件或多段文本，通过任务 ID 轮询状态和结果 |
| 实时在线 | SSE | 视频理解 | 共享资源池，最多 1 并发 |
| 异步离线 | 任务提交 + 轮询 | 视频理解 | 默认 2 免费并发，可扩展至 10；单次任务 ≤ 1 万个视频 |
| OpenAI 兼容 | 标准 Chat API | 影视互娱剧本创作 | 输入 prompt 即可调用 |

API 示例通常提供 Java 和 Python 两种语言。Java SDK 的 endpoint 一般为 `quanmiaolightapp.cn-beijing.aliyuncs.com`，认证使用阿里云 AccessKey（建议通过环境变量注入）。

## 计费概要

| 应用 | 计费方式 |
|-----|---------|
| 电商文案智能可控生成 | 全妙可控式 LLM 标准/高级模型单独计费；其他模型参与新用户限时免费 |
| 传媒/零售文章风格与格式学习 | 限时免费，额度用完后按 Token 后付费 |
| 影视互娱剧本创作 | 限时免费，额度用完后按 Token 后付费 |
| 影视传媒视频理解 | 按实际调用模型的输入/输出 Token 后付费，需单独开通 |
| 车机网络热点信息互动问答 | 限时免费，额度用完后按 Token 后付费 |
| 泛企业线索挖掘 | 按模型定价（如千问-Plus-Latest 输入 ¥0.0008/千tokens，输出 ¥0.002/千tokens） |
| 作文批改助手 | 当前限时免费 |
| VOC 挖掘 / 内容审核 | 按 Token 计费 |

> **注意**：多个应用的"限时免费"政策只针对新用户且有额度上限，生产环境接入前务必确认当前计费状态，避免超额产生意外费用。

## 开发注意事项

1. **Prompt 优先级**：电商文案等应用的高级配置 Prompt 与内置提示词合并时，用户输入优先。其他应用的自定义 Prompt 同样会覆盖默认行为，调试时注意验证边界情况。
2. **Token 消耗控制**：视频理解应用中，视频时长增长主要影响 VL 阶段的 Token 消耗（近似线性增长），对 LLM 文本加工阶段影响较小。合理设置抽帧间隔是降本的关键手段。
3. **并发与配额**：视频理解的离线并发可通过 `UpdateVideoAnalysisConfig` 接口扩缩；大量视频处理建议并发控制在 20 QPM 以内。
4. **数据持久化**：VOC 挖掘的"保存输入项"依赖浏览器 localStorage，不适用于多设备协作场景，生产环境应通过 API 管理配置。
5. **视频理解开通**：该应用需要单独开通，可通过[开通链接](https://common-buy.aliyun.com/?commodityCode=sfm_videoanalysis_public_cn)完成。

## 来源文档

- [电商文案智能可控生成](../../raw/_short/intelligent-and-controllable-generation-of-e-com-2b318e596c72856a.md) · [官网](https://help.aliyun.com/zh/model-studio/intelligent-and-controllable-generation-of-e-commerce-copywriting)
- [使用指南](../../raw/_short/light-application-guidelines-for-use-9c20b0e0235f974c.md) · [官网](https://help.aliyun.com/zh/model-studio/light-application-guidelines-for-use)
- [传媒/零售文章风格与格式学习](../../raw/_short/media-retail-article-style-and-format-learning-8c4530ece55cc26f.md) · [官网](https://help.aliyun.com/zh/model-studio/media-retail-article-style-and-format-learning)
- [影视互娱剧本创作](../../raw/_short/film-and-television-script-creation-2960efd1c55bbf3d.md) · [官网](https://help.aliyun.com/zh/model-studio/film-and-television-script-creation)
- [影视传媒视频理解](../../raw/_short/media-video-understanding-88ff09e6c563b210.md) · [官网](https://help.aliyun.com/zh/model-studio/media-video-understanding)
- [车机网络热点信息互动问答](../../raw/_short/car-machine-content-platform-news-hot-list-inter-5e947327d29f600b.md) · [官网](https://help.aliyun.com/zh/model-studio/car-machine-content-platform-news-hot-list-interaction)
- [泛企业VOC挖掘](../../raw/_short/pan-enterprise-voc-mining-24240a9c49d3d7b5.md) · [官网](https://help.aliyun.com/zh/model-studio/pan-enterprise-voc-mining)
- [泛企业线索挖掘](../../raw/_short/pan-enterprise-clue-mining-ac62dc5c4b8992ae.md) · [官网](https://help.aliyun.com/zh/model-studio/pan-enterprise-clue-mining)
- [作文批改助手](../../raw/_short/composition-correction-assistant-026b16e12789aa24.md) · [官网](https://help.aliyun.com/zh/model-studio/composition-correction-assistant)
- [网络内容安全审核](../../raw/_short/network-content-security-audit-d7f9cf239f3d3564.md) · [官网](https://help.aliyun.com/zh/model-studio/network-content-security-audit)


