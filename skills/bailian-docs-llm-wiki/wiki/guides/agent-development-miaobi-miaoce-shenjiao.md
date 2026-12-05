# agent development miaobi miaoce shenjiao

妙笔（AI写作）、妙策（选题策划）和智能审校是百炼平台全妙解决方案中的三大核心产品，面向传媒、政务、营销等行业提供从选题分析、内容创作到质量审核的端到端 AI 辅助工作流。本文汇总其功能架构、写作模式、计费体系及开发接入要点，帮助开发者快速了解和集成这些能力。

## 产品功能概览

### AI 妙笔——行业化文本创作

[AI妙笔产品概述](../../raw/_short/product-overview-for-amb-d954dba7c17c8d7a.md) 中定义其为"以文本创作为主、多模态为辅的生成式创作大模型产品"。2025年2月升级后，首页提供五大写作类别：

| 类别 | 典型文体 |
|------|---------|
| **传媒** | 新闻评论、新闻报道、通用文体 |
| **法定公文** | 国务院规定的15种文体（报告、通告、通报、请示、决定、函等） |
| **事务公文** | 公示、工作汇报、调研报告、演讲稿、日周月报、学习心得等 |
| **营销** | 广告词、小红书笔记、商品测评文案、视频分镜脚本等 |
| **自定义** | 用户自行创建和管理的个性化文体 |

> **注意**：早期文档（如 [妙笔首页概览](../../raw/_short/amb-homepage-overview-e53091d95840d185.md)）将公文分为"公文类"和"办公类"两个类别；2025年2月更新已将其重新整合为"法定公文"和"事务公文"，请以最新分类为准。

此外还集成四项 AI 辅助功能：**AI搜索素材**、**AI选题策划**、**文章风格和格式学习**、**一键成片**。

### AI 妙策——热点选题与策划

[AI妙策](../../raw/_short/ai-miaoce-405655cca16e9a90.md) 聚合热点话题榜和平台话题榜，提供四个维度的选题切入点分析：

- **网友视角**：聚合新闻下的网友观点，统计主要态度分布
- **热门视角**：当前话题下热度最高的新闻切入角度
- **时效视角**：最近发表的前10条新闻切入角度
- **新颖视角**：尚无媒体使用过的切入点

基于选定视角可生成策划提案（含主题、摘要、段落大纲），支持导出为思维导图或 Word，并可联动妙笔进行分步骤撰写。

### 智能审校——多维度内容审核

[智能审校](../../raw/_short/article-review-d38d3dc065a44b05.md) 基于千问系列模型，入口位于妙笔控制台的 **内容理解Agent > 智能审校**。支持的审校维度包括：

- 内容准确性、格式规范、内容结构
- 政治性问题、安全合规、法律错误
- 事实性审核（需配置信源，最多10个）
- 图片审核（政敏、暴恐、色情低俗等）
- 自定义词库和规则库审核

支持上传 Word/PDF 或粘贴纯文本提交待校对内容。词典支持关键词→建议词的纠错映射，规则库支持上传 Excel/Word/PDF 格式文件（≤20MB）。

### 深度写作——Multi-Agent 研究报告

[深度写作](../../raw/_short/deep-writing-f7636424a84693c8.md) 基于开源 multi-agent 框架构建，属于 deep research 类型实例。包含四个子 Agent：

| 子Agent | 职责 | 是否必选 |
|---------|------|---------|
| 项目经理 | 规划任务、拆解目标、检查阶段成果 | ✅ 必选 |
| 数据收集员 | 互联网搜索、阅读资料、整理信息 | ✅ 必选 |
| 报告撰写师 | 撰写文档、总结材料、输出报告 | ✅ 必选 |
| 数据分析员 | 分析数据、绘制图表 | ❌ 可选 |

支持上传参考文档（最多10个，txt/doc/pdf，单文件≤10MB）和数据表（最多3个，csv/xlsx，单文件≤10MB）。写作信源支持互联网搜索（可限定权威数据源）、本地文档、API引入数据源及 OSS 对接。

## 三种写作模式

根据 [2025年2月26日更新-妙笔](../../raw/_short/february-26-2025-update-miaobi-94c6559214db2e22.md)，每种文体最多支持三种写作方式：

### 1. 直接写作
所有文体均支持。输入主题后一次性生成文章，适合快速出稿。可配置参数：
- **写作内容或主题**（必填，上限2000字）
- **文体**选择
- **文章篇幅**（支持5000字以上长文）
- **输出语言**、**生成篇数**（1/2/3篇）
- **引用素材**：自动补充素材（联网搜索）或自定义素材（最多20条）

### 2. 分步骤写作
流程：**主题 → AI写大纲 → AI摘编素材 → 生成文章**。目前传媒类中的新闻评论和新闻报道支持此模式。每一步均可编辑、删除、重新生成，实现精准可控的内容生产。大纲阶段每条最多添加3条自定义素材。

### 3. 高级模式
所有文体均支持。通过结构化 prompt（`##角色`、`##技能`、`##限制` 等格式，限2000字）灵活控制写作行为，可开启互联网搜索补充素材，也可手动添加自定义素材（最多20个）。

## 关键参数与配置

### 系统配置

在 [系统配置](../../raw/_short/system-configuration-c4d9fbc6cd2e0eed.md) 中可设置：

- **干预规则**：关键词干预（触发后定向回复）、意图干预（相似话术匹配）、网页链接干预（过滤指定URL）。干预范围覆盖写作提示词、写作结果、搜索词、搜索结果。
- **写作信源**：默认夸克通用搜索（最大采信数量20），可添加央视网、新华网、人民网等。各数据源采信总和不超过50，权重越高参考越多。

### 文章风格和格式学习

通过 [文章风格和格式学习](../../raw/_short/style-imitation-4baf049588b3ffb1.md) 功能，上传至少一篇文章（总字数≤50000字），系统自动分析文风并生成可复用的文体模型。注意：冷门、制式、强格式的表格类文章不可学习模仿。

### AI 工具箱

编辑器内置的全局优化功能集，包括：生成标题（原生/文采风格）、生成摘要、全文续写、抽取关键词、用户评论预测、格式排版、文风改写、全文翻译、一键润色、文章审核等。支持对选中文本进行局部操作（续写、扩写、缩写、翻译、智能配图）。

## 计费体系

### 妙笔（含妙策）版本费

| 版本 | 月费 | 推理额度 | 深度写作 | 标书写作 | 并发 |
|------|------|---------|---------|---------|------|
| 体验版 | 0元/21天 | 200次 | - | - | 1 |
| 团队轻量版 | 59元 | 200次 | - | 1次 | 1 |
| 团队标准版 | 99元 | 1000次 | 1次 | 1次 | 1 |
| 企业专业版 | 22,333元 | 不限额 | 2次 | 1次 | 2 |
| 企业定制版 | 62,333元 | 不限额 | 4次 | 2次 | 2 |

增购：深度写作 20元/次，标书生成 30元/次。详见 [计费说明（妙笔）](../../raw/_short/miaobi-billing-b440ad7a89ae27e6.md)。

### 政务公文配套工具（后付费）

| 功能 | 费用 |
|------|------|
| 文本审校 | 0.05元/千字/次 |
| 图片审校 | 0.003元/次 |
| 视频审校 | 0.003元/张（按抽帧数量） |
| 事实性审校 | 0.042元/次 |
| 政务公文库 | 0.5元/次 |
| 国标套红 | 0.5元/次 |
| 定制套红模板 | 8,640元/套 |

### 妙策-自定义数据源 API（按Token后付费）

- **全妙-Plus**：0.002元/千Token
- **全妙-Max**：0.06元/千Token

提供三个接口：创建话题分析任务、查询分析结果、导出分析结果。开通地址为全妙智能检索生成应用后付费API。

### PPT 生成（独立开通）

体验版免费20次，团队轻量版15元/月（10次），企业定制版5000元/月（6250次）。增购1元/次，自有模板导入6000元/套。额度消耗节点：点击"基于大纲生成PPT"时计费。

### 视频混剪（后付费）

按上传视频源素材时长计费：0.5元/分钟（默认2并发），扩并发0.1元/分钟。

## API 接入与开发要点

- **妙策自定义数据源**：通过 `SubmitCustomSourceTopicAnalysis` 提交分析任务，`GetCustomSourceTopicAnalysisTask` 查询结果，`ExportCustomSourceAnalysisTask` 导出结果。
- **视频混剪**：通过 `AsyncCreateClipsTimeline` 异步创建混剪任务。
- **PPT生成知识库对接**：若已有 RAG 系统，可通过 API 直接对接；否则建议开通妙搜服务完成数据预处理。
- **深度写作数据源**：支持本地上传、API引入和 OSS 授权三种方式。
- **存储**：公共云版本支持自定义 OSS 对象存储。

## 限制与注意事项

1. **Prompt 长度**：高级模式的指令文本限2000字；直接写作的主题输入上限2000字。
2. **素材数量**：自定义素材最多20条（分步写作大纲阶段每条大纲最多3条）。
3. **风格学习限制**：上传文章总字数≤50000字；表格类、制式类文章不支持学习。
4. **审校文件格式**：PDF 内容为纯图片的暂不支持审校；规则库文件≤20MB。
5. **深度写作文件**：参考文档最多10个（单文件≤10MB），数据表最多3个（单文件≤10MB）。
6. **信源采信上限**：各数据源采信总和不超过50。
7. **并发限制**：体验版和团队版均为1并发，企业版为2并发；视频混剪默认2并发，可付费扩展。

> **注意**：部分早期文档中提到的"办公类文体"分类已在2025年2月更新中被合并至"事务公文类"，开发者在调用相关接口或参考旧文档时应注意文体分类的变化。

## 来源文档

- [妙笔、妙策和审校](../../raw/application-user-guide/agent-development/application-gallery/quanmiao-solution-products/miaobi-miaoce-shenjiao.md) · [官网](https://help.aliyun.com/zh/model-studio/miaobi-miaoce-shenjiao)
- [更新公告](../../raw/_short/update-announcement-8f2c2e996e8ff147.md) · [官网](https://help.aliyun.com/zh/model-studio/update-announcement)
- [功能更新](../../raw/_short/miaobi-and-miaoce-function-update-23a520d48406da3d.md) · [官网](https://help.aliyun.com/zh/model-studio/miaobi-and-miaoce-function-update)
- [2025年2月26日更新-妙笔](../../raw/_short/february-26-2025-update-miaobi-94c6559214db2e22.md) · [官网](https://help.aliyun.com/zh/model-studio/february-26-2025-update-miaobi)
- [2025年1月24日更新-全妙解决方案类产品](../../raw/_short/2025-1-24-function-update-announcement-quanmiao--7545f3acd6e09810.md) · [官网](https://help.aliyun.com/zh/model-studio/2025-1-24-function-update-announcement-quanmiao-saas)
- [2024年3月1更新-AI全妙系列 V2.2.1](../../raw/_short/update-2024-03-01-ai-quanmiao-v2-2-13b6958c10069ace.md) · [官网](https://help.aliyun.com/zh/model-studio/update-2024-03-01-ai-quanmiao-v2-2)
- [2024年3月11更新-AI全妙系列 V2.2.2](../../raw/_short/update-2024-03-11-ai-quanmiao-v2-2-e6d559d8d9d16df8.md) · [官网](https://help.aliyun.com/zh/model-studio/update-2024-03-11-ai-quanmiao-v2-2)
- [2024年2月28更新-AI全妙系列 V2.2](../../raw/_short/update-2024-02-28-ai-quanmiao-v2-3ca1e48a72ba42c5.md) · [官网](https://help.aliyun.com/zh/model-studio/update-2024-02-28-ai-quanmiao-v2)
- [计费说明（妙笔）](../../raw/_short/miaobi-billing-b440ad7a89ae27e6.md) · [官网](https://help.aliyun.com/zh/model-studio/miaobi-billing)
- [2023年12月19更新-AI妙笔V2.1](../../raw/_short/update-2023-12-19-amb-v2-035a588635c05291.md) · [官网](https://help.aliyun.com/zh/model-studio/update-2023-12-19-amb-v2)
- [计费说明（政务公文配套工具）](../../raw/_short/government-document-tool-billing-1afe368b6341784c.md) · [官网](https://help.aliyun.com/zh/model-studio/government-document-tool-billing)
- [计费说明（PPT生成）](../../raw/_short/ppt-generation-billing-8b613b9db93c8881.md) · [官网](https://help.aliyun.com/zh/model-studio/ppt-generation-billing)
- [计费说明（妙策-自定义数据源）](../../raw/_short/billing-document-miaoce-custom-data-source-11fc07e66a1ed255.md) · [官网](https://help.aliyun.com/zh/model-studio/billing-document-miaoce-custom-data-source)
- [计费说明（视频混剪）](../../raw/_short/billing-description-video-mixing-1b92f33a19b84795.md) · [官网](https://help.aliyun.com/zh/model-studio/billing-description-video-mixing)
- [使用指南](../../raw/_short/usage-guide-028e5a8f538cb42e.md) · [官网](https://help.aliyun.com/zh/model-studio/usage-guide)
- [AI妙笔产品概述](../../raw/_short/product-overview-for-amb-d954dba7c17c8d7a.md) · [官网](https://help.aliyun.com/zh/model-studio/product-overview-for-amb)
- [AI妙笔](../../raw/_short/amb-9237b6b96c78a546.md) · [官网](https://help.aliyun.com/zh/model-studio/amb)
- [妙笔首页概览](../../raw/_short/amb-homepage-overview-e53091d95840d185.md) · [官网](https://help.aliyun.com/zh/model-studio/amb-homepage-overview)
- [功能界面](../../raw/_short/function-interface-41685fac48de2ed7.md) · [官网](https://help.aliyun.com/zh/model-studio/function-interface)
- [妙笔-分布生成创作文章](../../raw/_short/step-by-step-generation-42b9bf50c39e61a8.md) · [官网](https://help.aliyun.com/zh/model-studio/step-by-step-generation)
- [直接生成](../../raw/_short/direct-generation-60dffd164a852bf3.md) · [官网](https://help.aliyun.com/zh/model-studio/direct-generation)
- [搜索素材](../../raw/_short/search-materials-493a0e3d8654901a.md) · [官网](https://help.aliyun.com/zh/model-studio/search-materials)
- [智能配图](../../raw/_short/smart-image-generation-e8f9f60ebe3d0d48.md) · [官网](https://help.aliyun.com/zh/model-studio/smart-image-generation)
- [AI工具箱](../../raw/_short/ai-toolbox-c0542f5b254db330.md) · [官网](https://help.aliyun.com/zh/model-studio/ai-toolbox)
- [素材库](../../raw/_short/material-library-383c0457cc469650.md) · [官网](https://help.aliyun.com/zh/model-studio/material-library)
- [系统配置](../../raw/_short/system-configuration-c4d9fbc6cd2e0eed.md) · [官网](https://help.aliyun.com/zh/model-studio/system-configuration)
- [智能审校](../../raw/_short/article-review-d38d3dc065a44b05.md) · [官网](https://help.aliyun.com/zh/model-studio/article-review)
- [文章风格和格式学习](../../raw/_short/style-imitation-4baf049588b3ffb1.md) · [官网](https://help.aliyun.com/zh/model-studio/style-imitation)
- [AI妙策](../../raw/_short/ai-miaoce-405655cca16e9a90.md) · [官网](https://help.aliyun.com/zh/model-studio/ai-miaoce)
- [文本写作指导](../../raw/_short/document-writing-best-practices-3f5ef6f1315ceee2.md) · [官网](https://help.aliyun.com/zh/model-studio/document-writing-best-practices)
- [深度写作](../../raw/_short/deep-writing-f7636424a84693c8.md) · [官网](https://help.aliyun.com/zh/model-studio/deep-writing)
- [传媒类文体写作指导](../../raw/_short/media-style-writing-best-practices-7e112ab63944ccdb.md) · [官网](https://help.aliyun.com/zh/model-studio/media-style-writing-best-practices)
- [快速写一篇传媒稿（prompt一步式撰写）](../../raw/_short/quick-media-writing-prompt-a98bf7879e720748.md) · [官网](https://help.aliyun.com/zh/model-studio/quick-media-writing-prompt)
- [用已有文章，生成标题摘要等](../../raw/_short/generate-titles-summaries-media-text-922c746830f79a68.md) · [官网](https://help.aliyun.com/zh/model-studio/generate-titles-summaries-media-text)
- [没有思路，要谋篇布局](../../raw/_short/use-amb-to-help-writing-4c75295ae72aa032.md) · [官网](https://help.aliyun.com/zh/model-studio/use-amb-to-help-writing)
- [政务公文写作指导](../../raw/_short/government-document-writing-best-practices-01ee1fe06c61cf15.md) · [官网](https://help.aliyun.com/zh/model-studio/government-document-writing-best-practices)
- [分步式撰写政务稿（精准控制章节内容）](../../raw/_short/step-by-step-gov-writing-240432db332f288d.md) · [官网](https://help.aliyun.com/zh/model-studio/step-by-step-gov-writing)
- [快速写一篇政务稿（prompt一步式撰写）](../../raw/_short/quick-gov-writing-prompt-81f85817a5d40aa6.md) · [官网](https://help.aliyun.com/zh/model-studio/quick-gov-writing-prompt)
- [用已有文章，生成标题摘要等](../../raw/_short/generate-titles-summaries-gov-text-cc218a0f47bffce9.md) · [官网](https://help.aliyun.com/zh/model-studio/generate-titles-summaries-gov-text)
- [常见FAQ](../../raw/_short/faq-for-using-quanmiao-series-products-4b77482a4997b383.md) · [官网](https://help.aliyun.com/zh/model-studio/faq-for-using-quanmiao-series-products)


