# agent development miaobi miaoce shenjiao

妙笔（AI 妙笔）、妙策（AI 妙策）和智能审校是百炼平台全妙解决方案系列的核心产品，面向传媒、政务、营销等行业提供从选题策划、内容创作到质量审核的端到端 AI 辅助能力。开发者可通过 SaaS 控制台直接使用，也可通过 API 接口将妙策自定义数据源分析、视频混剪等能力集成到自有业务系统中。

---

## 产品矩阵与核心功能

### AI 妙笔——行业化文本创作

AI 妙笔是以文本创作为主、多模态为辅的生成式创作产品，详见 [AI妙笔产品概述](../../raw/_short/product-overview-for-amb-d954dba7c17c8d7a.md)。支持五大写作类别：

| 类别 | 典型文体 |
|------|---------|
| **传媒** | 新闻评论、新闻报道、新闻简讯、报纸文章、解说词、公关稿、演讲稿、视频镜头脚本等 |
| **法定公文** | 国务院规定的 15 种文体：报告、通告、通报、请示、决定、函、决议、公告、公报、命令、批复、议案、意见、纪要、通知 |
| **事务公文** | 公示、工作汇报、调研报告、演讲稿、接待方案、项目书、日周月报、学习心得等 |
| **营销** | 广告词、小红书笔记、商品测评文案、朋友圈文案、微信公众号文案、视频分镜脚本等 |
| **自定义** | 用户自行创建和管理的个性化文体 |

> **注意**：2025年2月更新后，原"公文类"和"办公类"已重新整合为"法定公文类"和"事务公文类"。早期文档中仍使用旧分类名称（如"办公写作场景"），请以最新版本为准。参见 [2025年2月26日更新-妙笔](../../raw/_short/february-26-2025-update-miaobi-94c6559214db2e22.md)。

**三种写作方式：**

1. **直接写作**：所有文体均支持，输入主题后一次性生成文章。可配置文体、篇幅、输出语言、生成篇数（1–3 篇）。
2. **分步骤写作**：流程为 `主题 → 大纲 → 摘编 → 文章`，目前传媒类中的新闻评论和新闻报道支持。每一步均可编辑、删除、重新生成，适合需要精准控制章节内容的场景。
3. **高级模式**：所有文体均支持，通过结构化 prompt（`##角色`、`##技能`、`##限制` 等格式，限 2000 字）灵活控制写作行为。可开启互联网搜索补充素材，或手动添加自定义素材（最多 20 个）。

**辅助功能：**

- **AI 工具箱**：生成标题（原生/文采风格）、生成摘要、全文续写、抽取关键词、用户评论预测、格式排版、文风改写、一键润色、全文翻译、文章审核。
- **智能配图**：支持默认、水彩、油画、中国画、扁平插画、二次元、素描、3D卡通等风格；比例可选 1:1、16:9、9:16。
- **搜索素材**：集成夸克通用搜索引擎，搜索结果可加入公共素材库或个人素材库。
- **文章风格和格式学习**（以稿写稿）：上传参考文章（至少 1 篇，总字数 ≤ 50000 字），零代码训练自定义文体模型。冷门、制式、强格式表格类文章不可学习。
- **长文写作**：最多支持 5000 字以上输出。

### AI 妙策——选题策划

AI 妙策聚合热点话题榜和平台话题榜，提供四个维度的选题切入点分析：

| 维度 | 说明 |
|------|------|
| 网友视角 | 聚合新闻下的网友观点，统计前 80% 的态度分布 |
| 热门视角 | 当前话题下热度最高的多条新闻切入 |
| 时效视角 | 最近发表的前 10 条新闻切入 |
| 新颖视角 | 尚无媒体使用过的切入点 |

基于选定视角可生成策划提案（含主题、摘要、段落大纲），支持思维导图和 Word 下载，并可联动妙笔进行分步骤撰写。详见 [AI妙策](../../raw/_short/ai-miaoce-405655cca16e9a90.md)。

### 智能审校——内容质量审核

基于千问最新系列模型，入口位于妙笔控制台的 **内容理解 Agent > 智能审校**。支持上传 Word/PDF 或粘贴纯文本提交待校对内容。

**审校维度：**
- 内容准确性、格式规范、内容结构
- 政治性问题、安全合规、法律错误
- 其他专业知识错误
- 事实性审核（正确项/错误项，需配置信源，最多 10 个）
- 图片审核（政治敏感、暴恐、色情低俗等）
- 自定义词库、规则库审核

**可配置项：**
- **词典**：设置关键词与建议词的对照关系，支持批量导入。
- **规则库**：上传审校规则文件（`.xlsx`/`.xls`/`.doc`/`.docx`/`.pdf`，≤ 20 MB）。
- **标记样式**：按错误等级（一至四级、词典、规则库、事实性检查）配置标记背景或文字颜色。

详见 [智能审校](../../raw/_short/article-review-d38d3dc065a44b05.md)。

### 深度写作——Multi-Agent 研究报告

基于 multi-agent 框架的 deep research 实例，入口位于 **内容创作 Agent > 深度写作**。

**子 Agent 角色：**

| 角色 | 职责 | 是否必选 |
|------|------|---------|
| 项目经理 | 规划任务、拆解目标、检查阶段成果 | ✅ |
| 数据收集员 | 互联网搜索、阅读资料、整理信息 | ✅ |
| 报告撰写师 | 撰写文档、总结材料 | ✅ |
| 数据分析员 | 分析数据、绘制图表（可选仅图表或图表+原始数据） | ❌ |

**输入限制：**
- 参考文档：最多 10 个，支持 txt/doc/pdf，单文件 ≤ 10 MB
- 数据表：最多 3 个，支持 csv/xlsx，单文件 ≤ 10 MB
- 写作信源：默认互联网搜索，可添加指定网址并开启"限定权威数据源"开关；支持本地上传、API 引入、OSS 授权对接

官方提供案头调研报告、市场分析报告、消费者洞察报告、纪录片脚本等方法论模板。详见 [深度写作](../../raw/_short/deep-writing-f7636424a84693c8.md)。

---

## 关键参数与配置

### 写作参数

| 参数 | 说明 |
|------|------|
| 写作内容或主题 | 必填，上限 2000 字 |
| 文体 | 下拉选择，按五大类别组织 |
| 文章篇幅 | 下拉选择字数范围，最高支持 5000+ 字 |
| 输出语言 | 中文等 |
| 生成篇数 | 1 / 2 / 3 篇 |
| 高级指令（prompt） | 结构化格式，限 2000 字 |
| 自定义素材 | 最多 20 条（分步写作大纲阶段每条大纲最多 3 条） |

### 系统配置

- **干预规则**：支持关键词干预、意图干预、网页链接干预，可设置定向回复和生效时间（永久或指定范围）。干预范围覆盖写作提示词、写作结果、搜索词、搜索结果。
- **写作信源**：可配置夸克搜索、央视网、新华网、人民网等渠道的权重（采信数量），各数据源采信总和不超过 50。默认夸克通用搜索最大采信数量为 20。

### 素材库

分为**公共素材库**（同一技能组共享）和**我的素材库**（个人私有）。支持从本地上传、外部链接添加、粘贴纯文本三种方式新增素材。

---

## 计费模式

### 妙笔（含妙策）

采用"版本费 + 增购服务"模式，详见 [计费说明（妙笔）](../../raw/_short/miaobi-billing-b440ad7a89ae27e6.md)：

| 版本 | 价格 | 推理额度 | 深度写作 | 标书写作 | 并发 |
|------|------|---------|---------|---------|------|
| 体验版 | 0 元/21 天 | 200 次 | — | — | 1 |
| 团队轻量版 | 59 元/月 | 200 次 | — | 1 次 | 1 |
| 团队标准版 | 99 元/月 | 1000 次 | 1 次 | 1 次 | 1 |
| 企业专业版 | 22333 元/月 | 不限额 | 2 次 | 1 次 | 2 |
| 企业定制版 | 62333 元/月 | 不限额 | 4 次 | 2 次 | 2 |

增购：深度写作 20 元/次，标书生成 30 元/次。

### 政务公文配套工具（智能审校 + 套红 + 政务公文库）

后付费模式，商品 code：`sfm_documenttools_public_cn`。

| 功能 | 费用 |
|------|------|
| 文本审校 | 0.05 元/千字/次 |
| 图片审校 | 0.003 元/次 |
| 视频审校 | 0.003 元/张（按抽帧数量计费） |
| 事实性审校 | 0.042 元/次 |
| 政务公文库 | 0.5 元/次（按请求次数） |
| 国标套红 | 0.5 元/次 |
| 定制套红模板 | 8640 元/套 |

### 妙策-自定义数据源 API

按 Token 后付费，仅开通不收费：
- **全妙-Plus**：0.002 元/千 Token
- **全妙-Max**：0.06 元/千 Token

核心接口：`SubmitCustomSourceTopicAnalysis`（提交分析任务）、`GetCustomSourceTopicAnalysisTask`（查询结果）、`ExportCustomSourceAnalysisTask`（导出结果）。

### PPT 生成

独立开通，可搭配妙笔使用。体验版 0 元/21 天（20 次），团队轻量版 15 元/月（10 次）起。增购 1 元/次，客户自有模板导入 6000 元/套。额度消耗节点：点击"基于大纲生成 PPT"时计一次。

### 视频混剪

按上传视频源素材时长计费：0.5 元/分钟（默认 2 并发），扩并发 0.1 元/分钟。

---

## API 接入方式

开发者可通过以下路径集成全妙能力：

1. **妙策自定义数据源**：通过 API 提交热点话题分析任务，获取和导出分析结果。开通地址为全妙智能检索生成应用后付费 API（`sfm_quanmiaoAPI_public_cn`）。
2. **视频混剪**：通过 `AsyncCreateClipsTimeline` 接口异步创建混剪任务。
3. **PPT 生成知识库对接**：若已有 RAG 系统，可通过 API 直接对接；否则建议开通妙搜服务完成数据预处理。
4. **深度写作数据源**：支持本地上传、API 引入和 OSS 授权三种方式接入自定义数据。

---

## 使用建议与注意事项

### Prompt 编写最佳实践

按层级递进丰富 prompt：确定文章类型 → 确定主题 → 补充必要提示词 → 设定反向要求（不写什么） → 明确立场。

### 何时选择分步写作

- 已有大致大纲框架时优先使用分步写作，生成结果更接近预期。
- 需要对各章节精准控制时，分步写作允许在每一步编辑、删除、新增大纲和素材。

### 素材引用策略

已有外部素材来源时，优先自行添加引用素材（自定义素材），系统会以较高权重参考指定素材，使生成内容更可控。

> **注意**：分步写作中，大纲阶段每条大纲最多添加 3 条自定义素材，而直接写作/高级模式中全局最多可添加 20 条自定义素材，两处限制不同，开发集成时需注意区分。

### 其他限制

- 文章风格和格式学习不支持冷门、制式、强格式表格类文章。
- 智能审校的 PDF 上传暂不支持内容为纯图片的 PDF。
- 政务公文库每月更新一次（每次新增 10–15 万篇），重大事件期间可达 T+7 更新频率。
- 写作信源各数据源采信总和上限为 50，不需要的数据源填 0。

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
- [计费说明（政务公文配套工具）](../../raw/_short/government-document-tool-billing-1afe368b6341784c.md) · [官网](https://help.aliyun.com/zh/model-studio/government-document-tool-billing)
- [计费说明（PPT生成）](../../raw/_short/ppt-generation-billing-8b613b9db93c8881.md) · [官网](https://help.aliyun.com/zh/model-studio/ppt-generation-billing)
- [计费说明（妙策-自定义数据源）](../../raw/_short/billing-document-miaoce-custom-data-source-11fc07e66a1ed255.md) · [官网](https://help.aliyun.com/zh/model-studio/billing-document-miaoce-custom-data-source)
- [计费说明（视频混剪）](../../raw/_short/billing-description-video-mixing-1b92f33a19b84795.md) · [官网](https://help.aliyun.com/zh/model-studio/billing-description-video-mixing)
- [使用指南](../../raw/_short/usage-guide-028e5a8f538cb42e.md) · [官网](https://help.aliyun.com/zh/model-studio/usage-guide)
- [AI妙笔](../../raw/_short/amb-9237b6b96c78a546.md) · [官网](https://help.aliyun.com/zh/model-studio/amb)
- [AI妙笔产品概述](../../raw/_short/product-overview-for-amb-d954dba7c17c8d7a.md) · [官网](https://help.aliyun.com/zh/model-studio/product-overview-for-amb)
- [妙笔首页概览](../../raw/_short/amb-homepage-overview-e53091d95840d185.md) · [官网](https://help.aliyun.com/zh/model-studio/amb-homepage-overview)
- [功能界面](../../raw/_short/function-interface-41685fac48de2ed7.md) · [官网](https://help.aliyun.com/zh/model-studio/function-interface)
- [2023年12月19更新-AI妙笔V2.1](../../raw/_short/update-2023-12-19-amb-v2-035a588635c05291.md) · [官网](https://help.aliyun.com/zh/model-studio/update-2023-12-19-amb-v2)
- [智能配图](../../raw/_short/smart-image-generation-e8f9f60ebe3d0d48.md) · [官网](https://help.aliyun.com/zh/model-studio/smart-image-generation)
- [妙笔-分布生成创作文章](../../raw/_short/step-by-step-generation-42b9bf50c39e61a8.md) · [官网](https://help.aliyun.com/zh/model-studio/step-by-step-generation)
- [AI工具箱](../../raw/_short/ai-toolbox-c0542f5b254db330.md) · [官网](https://help.aliyun.com/zh/model-studio/ai-toolbox)
- [直接生成](../../raw/_short/direct-generation-60dffd164a852bf3.md) · [官网](https://help.aliyun.com/zh/model-studio/direct-generation)
- [系统配置](../../raw/_short/system-configuration-c4d9fbc6cd2e0eed.md) · [官网](https://help.aliyun.com/zh/model-studio/system-configuration)
- [文章风格和格式学习](../../raw/_short/style-imitation-4baf049588b3ffb1.md) · [官网](https://help.aliyun.com/zh/model-studio/style-imitation)
- [AI妙策](../../raw/_short/ai-miaoce-405655cca16e9a90.md) · [官网](https://help.aliyun.com/zh/model-studio/ai-miaoce)
- [智能审校](../../raw/_short/article-review-d38d3dc065a44b05.md) · [官网](https://help.aliyun.com/zh/model-studio/article-review)
- [深度写作](../../raw/_short/deep-writing-f7636424a84693c8.md) · [官网](https://help.aliyun.com/zh/model-studio/deep-writing)
- [文本写作指导](../../raw/_short/document-writing-best-practices-3f5ef6f1315ceee2.md) · [官网](https://help.aliyun.com/zh/model-studio/document-writing-best-practices)
- [传媒类文体写作指导](../../raw/_short/media-style-writing-best-practices-7e112ab63944ccdb.md) · [官网](https://help.aliyun.com/zh/model-studio/media-style-writing-best-practices)
- [快速写一篇传媒稿（prompt一步式撰写）](../../raw/_short/quick-media-writing-prompt-a98bf7879e720748.md) · [官网](https://help.aliyun.com/zh/model-studio/quick-media-writing-prompt)
- [搜索素材](../../raw/_short/search-materials-493a0e3d8654901a.md) · [官网](https://help.aliyun.com/zh/model-studio/search-materials)
- [没有思路，要谋篇布局](../../raw/_short/use-amb-to-help-writing-4c75295ae72aa032.md) · [官网](https://help.aliyun.com/zh/model-studio/use-amb-to-help-writing)
- [用已有文章，生成标题摘要等](../../raw/_short/generate-titles-summaries-media-text-922c746830f79a68.md) · [官网](https://help.aliyun.com/zh/model-studio/generate-titles-summaries-media-text)
- [政务公文写作指导](../../raw/_short/government-document-writing-best-practices-01ee1fe06c61cf15.md) · [官网](https://help.aliyun.com/zh/model-studio/government-document-writing-best-practices)
- [快速写一篇政务稿（prompt一步式撰写）](../../raw/_short/quick-gov-writing-prompt-81f85817a5d40aa6.md) · [官网](https://help.aliyun.com/zh/model-studio/quick-gov-writing-prompt)
- [分步式撰写政务稿（精准控制章节内容）](../../raw/_short/step-by-step-gov-writing-240432db332f288d.md) · [官网](https://help.aliyun.com/zh/model-studio/step-by-step-gov-writing)
- [用已有文章，生成标题摘要等](../../raw/_short/generate-titles-summaries-gov-text-cc218a0f47bffce9.md) · [官网](https://help.aliyun.com/zh/model-studio/generate-titles-summaries-gov-text)
- [常见FAQ](../../raw/_short/faq-for-using-quanmiao-series-products-4b77482a4997b383.md) · [官网](https://help.aliyun.com/zh/model-studio/faq-for-using-quanmiao-series-products)
- [素材库](../../raw/_short/material-library-383c0457cc469650.md) · [官网](https://help.aliyun.com/zh/model-studio/material-library)


