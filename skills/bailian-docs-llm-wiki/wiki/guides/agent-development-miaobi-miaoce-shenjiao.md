# agent development miaobi miaoce shenjiao

妙笔、妙策、智能审校是百炼应用广场中「全妙」系列面向传媒与政务场景的内容生产 Agent 组合：妙策负责热点选题与策划提案，妙笔负责文体化写作与多模态加工，智能审校负责成稿的合规与事实性校验，深度写作则以 multi-agent 方式产出研究型长文。本文汇总各能力的入口、写作链路、关键参数配额、计费与 API 接入方式，供集成开发者参考。

## 能力构成与入口

统一入口：百炼[应用广场](https://bailian.console.aliyun.com/?tab=app#/app-market/all) → **全妙-妙策、妙搜、妙笔、妙读** → 选择子产品；也可直接访问[妙笔控制台](https://aimiaobi.console.aliyun.com/?product_code=g_broadscope_media&from=bailian#/home)。

| 能力 | 定位 | 入口 |
| --- | --- | --- |
| AI 妙笔 | 行业化文体写作（传媒/公文/营销/事务/自定义） | 首页写作卡片 |
| AI 妙策 | 热点话题榜、话题分析、选题策划提案 | 妙策页面 |
| 智能审校 | 内容质量、政敏、事实性、图片审核 | 内容理解 Agent > 智能审校 |
| 深度写作 | deep research 型多智能体长文/报告 | 内容创作 Agent > 深度写作 |
| 配套能力 | 智能配图、搜索素材、素材库、AI 工具箱、一键成片、PPT 生成、视频混剪 | 编辑器内 / 独立开通 |

产品定位与写作场景说明见 [AI妙笔产品概述](../../raw/_short/product-overview-for-amb-d954dba7c17c8d7a.md)。

## 写作链路与支持的文体

妙笔提供三种写作方式（每种文体最多支持 3 种）：

- **直接写作**：所有文体支持。输入主题 + 标题，选择文体、篇幅、输出语言、生成篇数后一次性出稿，速度快但细节可控性弱。
- **分步骤写作**：主题 → 大纲 → 摘编 → 文章。每一步可编辑、删除、新增、重新生成，并可对单条大纲绑定素材，适合已有大纲框架或需要精准控制章节的场景。
- **高级模式**：所有文体支持。以「写作主题 + 结构化 prompt」驱动，prompt 支持 `##角色`、`##技能`、`##限制` 等分节写法。

文体分类（2025-02-26 全量升级后）：

- **法定公文**：国务院规定的 15 种（报告、通告、通报、请示、决定、函、决议、公告、公报、命令、批复、议案、意见、纪要、通知）。
- **事务公文**：公示、工作汇报、调研报告、意见建议、演讲稿、接待方案、项目书、征求意见、政府意见信、日周月报、学习心得、通用文体。
- **传媒**：新闻评论、新闻报道、通用文体。
- **营销**：广告词、小红书笔记、商品测评、朋友圈、公众号、营销宣传文案、视频分镜脚本等。
- **自定义**：用户自建文体，或通过「文章风格和格式学习」零代码训练文体模型。

> **注意**：文体分类存在版本差异。[妙笔首页概览](../../raw/_short/amb-homepage-overview-e53091d95840d185.md) 与 2025-01-24 更新公告仍使用「传媒/公文/营销/办公」旧四分类，而 [2025年2月26日更新-妙笔](../../raw/_short/february-26-2025-update-miaobi-94c6559214db2e22.md) 已将公文拆分为「法定公文 + 事务公文」并新增 9 个文体。以最新控制台为准。

> **注意**：分步骤写作的适用范围表述不一致。2025-02-26 公告称仅传媒类的新闻评论、新闻报道支持分步骤写作，但 [分步式撰写政务稿（精准控制章节内容）](../../raw/_short/step-by-step-gov-writing-240432db332f288d.md) 仍给出公文分步流程。集成前请在控制台确认目标文体是否提供该入口。

## 关键参数与配额

### 写作输入

| 参数 | 约束 |
| --- | --- |
| 写作内容或主题 / 其他指令 prompt | ≤ 2000 字 |
| 公文模板字段（以「公示」为例） | 标题/缘由/事项各 ≤1000 字；公示时间 ≤200 字；结语 ≤500 字；主送机关 ≤200 字；发文机关 ≤500 字 |
| 文章篇幅 | 下拉选择，最高支持 5000 字以上长文 |
| 生成文章篇数 | 1 / 2 / 3 篇 |
| 自定义素材（主题步骤、高级模式） | 最多 20 条 |
| 自定义素材（单条大纲） | 最多 3 条 |
| 智能配图 | 风格 8 种（默认/水彩/油画/中国画/扁平插画/二次元/素描/3D卡通），比例 1:1、16:9、9:16，单次返回 4 张 |

### 素材与信源

- 素材库分**公共素材库**（同技能组共享）与**我的素材库**；新增方式支持本地上传、外部链接、粘贴纯文本。
- 搜索素材基于夸克通用搜索引擎，结果可一键加入素材库并在写作时引用。
- 系统配置 > 写作信源：各数据源「最大采信数量」之和 ≤ 50，不需要的填 0；夸克通用搜索默认 20。权重越高被参考越多。详见 [系统配置](../../raw/_short/system-configuration-c4d9fbc6cd2e0eed.md)。
- 干预规则支持三类：关键词（作用于写作提示词、写作结果、搜索词、搜索结果）、意图话术（写作提示词、搜索词）、网页链接（过滤参考文章与搜索来源），可设置永久或指定时间范围生效。

### 文章风格和格式学习

至少上传 1 篇文章，总字数 ≤ 50000 字；冷门、制式、强格式表格类文章不可学习。流程为上传素材 → 开始分析（可终止/重新生成/手动调整）→ 采纳并命名文体 → 使用文体创作。

### 深度写作

基于开源 multi-agent 框架的 deep research 实例，配置项见 [深度写作](../../raw/_short/deep-writing-f7636424a84693c8.md)：

- 本地参考文档 ≤10 个（txt/doc/pdf，单文件 ≤10MB）；数据表 ≤3 个（csv/xlsx，单文件 ≤10MB）。
- 写作信源：互联网搜索（可指定网址并开启「限定权威数据源」）、本地文档、API 引入数据源、授权 OSS 对接。
- 子 Agent：项目经理、数据收集员、报告撰写师**必选且不可关闭**；数据分析员可选，开启后可选择「仅图表」或「图表 + 原始数据表格」。
- 方法论模板：案头调研报告、市场分析报告、消费者洞察报告、纪录片脚本等。

### 智能审校

入口在「内容理解 Agent > 智能审校」，支持 Word/PDF 上传（**PDF 内容为图片暂不支持**）、粘贴纯文本、素材库选取。审校设置含五部分：审校维度、标记样式、词典、规则库、信源。

- 维度：内容准确性、格式规范、内容结构、政治性、安全合规、法律错误、其他专业知识错误、事实性审核（正确项/错误项，需配信源）、图片审核、自定义词库、规则库。
- 规则库文件支持 `.xlsx/.xls/.doc/.docx/.pdf`，≤20MB，建议按官方 Excel 模板上传。
- 事实性审核信源最多 10 个。

## 妙策：选题到成稿的联动

话题分析提供四个切入视角：网友（网页）观点聚合、热门、时效（最近 10 条新闻）、新颖（尚无媒体使用的角度）。基于所选视角与素材生成策划提案，内容含主题、主题摘要、段落大纲、大纲要求描述，支持思维导图（Xmind）与 Word 导出，并可**联动妙笔分步骤撰写**。

> **注意**：视角命名在不同文档中不一致——2024-02-28 公告写作「网友、热门、时效、新颖度」，[AI妙策](../../raw/_short/ai-miaoce-405655cca16e9a90.md) 中同一维度称为「网页视角选题」，实际含义为聚合新闻下的网友观点。

## API 与集成

妙策自定义数据源提供异步任务式接口（提交 → 查询 → 导出）：

| 接口 | 用途 |
| --- | --- |
| `SubmitCustomSourceTopicAnalysis` | 用自定义数据源创建热点话题分析任务 |
| `GetCustomSourceTopicAnalysisTask` | 查询任务结果 |
| `ExportCustomSourceAnalysisTask` | 导出任务结果 |

视频混剪通过 `AsyncCreateClipsTimeLine` 异步创建。PPT 生成可对接客户自有知识库：若已完成切片、向量化与检索（自建 RAG），可直接通过 API 引入数据源；否则建议开通「妙搜」完成预处理。

## 计费要点

- **妙笔（含妙策）/深度写作/标书生成**：版本费 + 增购。体验版 0 元/21 天（200 次推理、1 并发）；团队轻量版 59 元/月（200 次）；团队标准版 99 元/月（1000 次、深度写作 1 次）；企业专业版 22333 元/月（不限推理额度、2 并发）；企业定制版 62333 元/月。增购：深度写作 20 元/次，标书生成 30 元/次。
- **政务公文配套工具**（商品 code `sfm_documenttools_public_cn`，含智能审校/套红/政务公文库）：文本审校 0.05 元/千字/次，图片审校 0.003 元/次，视频审校 0.003 元/张（按抽帧数量），事实性审校 0.042 元/次；政务公文库 0.5 元/次（含 feed 流加载）；国标套红 0.5 元/次，定制模板 8640 元/套。详见 [计费说明（政务公文配套工具）](../../raw/_short/government-document-tool-billing-1afe368b6341784c.md)。
- **PPT 生成**：需单独开通。体验版 20 次；轻量版 15 元/月（10 次）；标准版 100 元/月（100 次）；专业版 1000 元/月（1110 次）；定制版 5000 元/月（6250 次）。增购 1 元/次，自有模板导入 6000 元/套。**额度在点击「基于大纲生成 PPT」时消耗**，仅生成大纲不计费。
- **妙策-自定义数据源 API**：按输入+输出总 Token 后付费，仅开通不收费。全妙-Plus 0.002 元/千 Token，全妙-Max 0.06 元/千 Token。
- **视频混剪**：按上传源素材时长 0.5 元/分钟，默认 2 并发；扩并发 0.1 元/分钟。

## 使用建议与限制

1. **prompt 分层构造**：文章类型 → 主题 → 必要提示词 → 反向要求（不写什么）→ 立场说明，逐级细化，参考 [常见FAQ](../../raw/_short/faq-for-using-quanmiao-series-products-4b77482a4997b383.md)。
2. **链路选型**：追求速度用直接写作；已有大纲或需精准控制章节用分步骤写作；需要角色/技能/限制等复杂约束用高级模式。通用文体链路已跳过摘编环节以节约推理次数。
3. **素材优先级**：自定义素材权重高于自动补充素材，但系统只是「有一定机率参考」，并非强制引用；对事实性要求高的场景应配合审校的事实性校验与信源限定。
4. **成稿加工**：AI 工具箱提供生成标题（原生/文采两种风格）、摘要、全文续写/改写/翻译、抽取关键词、一键润色、文风改写、文章审核、用户评论预测、格式排版；划选文本可快捷生成小标题、摘要、续写、扩写、缩写、翻译、智能配图。
5. **结果评估**：生成完成后编辑区底部展示与参考资料的相似比，可作为原创性初筛指标；不满意可用「结果干预」删改引用源后重新生成，或「换一换」直接换/扩写/缩写。
6. **并发限制**：体验版至标准版均为 1 并发，专业版及以上 2 并发；批量集成需评估排队与重试策略。
7. **存储**：公共云版本支持自定义存储（OSS 对象存储）。

## 来源文档

- [更新公告](../../raw/_short/update-announcement-8f2c2e996e8ff147.md) · [官网](https://help.aliyun.com/zh/model-studio/update-announcement)
- [功能更新](../../raw/_short/miaobi-and-miaoce-function-update-23a520d48406da3d.md) · [官网](https://help.aliyun.com/zh/model-studio/miaobi-and-miaoce-function-update)
- [2025年2月26日更新-妙笔](../../raw/_short/february-26-2025-update-miaobi-94c6559214db2e22.md) · [官网](https://help.aliyun.com/zh/model-studio/february-26-2025-update-miaobi)
- [2025年1月24日更新-全妙解决方案类产品](../../raw/_short/2025-1-24-function-update-announcement-quanmiao--7545f3acd6e09810.md) · [官网](https://help.aliyun.com/zh/model-studio/2025-1-24-function-update-announcement-quanmiao-saas)
- [2024年3月11更新-AI全妙系列 V2.2.2](../../raw/_short/update-2024-03-11-ai-quanmiao-v2-2-e6d559d8d9d16df8.md) · [官网](https://help.aliyun.com/zh/model-studio/update-2024-03-11-ai-quanmiao-v2-2)
- [2024年3月1更新-AI全妙系列 V2.2.1](../../raw/_short/update-2024-03-01-ai-quanmiao-v2-2-13b6958c10069ace.md) · [官网](https://help.aliyun.com/zh/model-studio/update-2024-03-01-ai-quanmiao-v2-2)
- [2024年2月28更新-AI全妙系列 V2.2](../../raw/_short/update-2024-02-28-ai-quanmiao-v2-3ca1e48a72ba42c5.md) · [官网](https://help.aliyun.com/zh/model-studio/update-2024-02-28-ai-quanmiao-v2)
- [2023年12月19更新-AI妙笔V2.1](../../raw/_short/update-2023-12-19-amb-v2-035a588635c05291.md) · [官网](https://help.aliyun.com/zh/model-studio/update-2023-12-19-amb-v2)
- [计费说明（政务公文配套工具）](../../raw/_short/government-document-tool-billing-1afe368b6341784c.md) · [官网](https://help.aliyun.com/zh/model-studio/government-document-tool-billing)
- [计费说明（妙笔）](../../raw/_short/miaobi-billing-b440ad7a89ae27e6.md) · [官网](https://help.aliyun.com/zh/model-studio/miaobi-billing)
- [计费说明（PPT生成）](../../raw/_short/ppt-generation-billing-8b613b9db93c8881.md) · [官网](https://help.aliyun.com/zh/model-studio/ppt-generation-billing)
- [计费说明（妙策-自定义数据源）](../../raw/_short/billing-document-miaoce-custom-data-source-11fc07e66a1ed255.md) · [官网](https://help.aliyun.com/zh/model-studio/billing-document-miaoce-custom-data-source)
- [计费说明（视频混剪）](../../raw/_short/billing-description-video-mixing-1b92f33a19b84795.md) · [官网](https://help.aliyun.com/zh/model-studio/billing-description-video-mixing)
- [使用指南](../../raw/_short/usage-guide-028e5a8f538cb42e.md) · [官网](https://help.aliyun.com/zh/model-studio/usage-guide)
- [AI妙笔](../../raw/_short/amb-9237b6b96c78a546.md) · [官网](https://help.aliyun.com/zh/model-studio/amb)
- [AI妙笔产品概述](../../raw/_short/product-overview-for-amb-d954dba7c17c8d7a.md) · [官网](https://help.aliyun.com/zh/model-studio/product-overview-for-amb)
- [功能界面](../../raw/_short/function-interface-41685fac48de2ed7.md) · [官网](https://help.aliyun.com/zh/model-studio/function-interface)
- [妙笔首页概览](../../raw/_short/amb-homepage-overview-e53091d95840d185.md) · [官网](https://help.aliyun.com/zh/model-studio/amb-homepage-overview)
- [直接生成](../../raw/_short/direct-generation-60dffd164a852bf3.md) · [官网](https://help.aliyun.com/zh/model-studio/direct-generation)
- [智能配图](../../raw/_short/smart-image-generation-e8f9f60ebe3d0d48.md) · [官网](https://help.aliyun.com/zh/model-studio/smart-image-generation)
- [搜索素材](../../raw/_short/search-materials-493a0e3d8654901a.md) · [官网](https://help.aliyun.com/zh/model-studio/search-materials)
- [AI工具箱](../../raw/_short/ai-toolbox-c0542f5b254db330.md) · [官网](https://help.aliyun.com/zh/model-studio/ai-toolbox)
- [素材库](../../raw/_short/material-library-383c0457cc469650.md) · [官网](https://help.aliyun.com/zh/model-studio/material-library)
- [系统配置](../../raw/_short/system-configuration-c4d9fbc6cd2e0eed.md) · [官网](https://help.aliyun.com/zh/model-studio/system-configuration)
- [文章风格和格式学习](../../raw/_short/style-imitation-4baf049588b3ffb1.md) · [官网](https://help.aliyun.com/zh/model-studio/style-imitation)
- [AI妙策](../../raw/_short/ai-miaoce-405655cca16e9a90.md) · [官网](https://help.aliyun.com/zh/model-studio/ai-miaoce)
- [智能审校](../../raw/_short/article-review-d38d3dc065a44b05.md) · [官网](https://help.aliyun.com/zh/model-studio/article-review)
- [深度写作](../../raw/_short/deep-writing-f7636424a84693c8.md) · [官网](https://help.aliyun.com/zh/model-studio/deep-writing)
- [文本写作指导](../../raw/_short/document-writing-best-practices-3f5ef6f1315ceee2.md) · [官网](https://help.aliyun.com/zh/model-studio/document-writing-best-practices)
- [妙笔-分布生成创作文章](../../raw/_short/step-by-step-generation-42b9bf50c39e61a8.md) · [官网](https://help.aliyun.com/zh/model-studio/step-by-step-generation)
- [妙笔、妙策和审校](../../raw/application-user-guide/agent-development/application-gallery/quanmiao-solution-products/miaobi-miaoce-shenjiao.md) · [官网](https://help.aliyun.com/zh/model-studio/miaobi-miaoce-shenjiao)
- [没有思路，要谋篇布局](../../raw/_short/use-amb-to-help-writing-4c75295ae72aa032.md) · [官网](https://help.aliyun.com/zh/model-studio/use-amb-to-help-writing)
- [用已有文章，生成标题摘要等](../../raw/_short/generate-titles-summaries-media-text-922c746830f79a68.md) · [官网](https://help.aliyun.com/zh/model-studio/generate-titles-summaries-media-text)
- [政务公文写作指导](../../raw/_short/government-document-writing-best-practices-01ee1fe06c61cf15.md) · [官网](https://help.aliyun.com/zh/model-studio/government-document-writing-best-practices)
- [快速写一篇政务稿（prompt一步式撰写）](../../raw/_short/quick-gov-writing-prompt-81f85817a5d40aa6.md) · [官网](https://help.aliyun.com/zh/model-studio/quick-gov-writing-prompt)
- [分步式撰写政务稿（精准控制章节内容）](../../raw/_short/step-by-step-gov-writing-240432db332f288d.md) · [官网](https://help.aliyun.com/zh/model-studio/step-by-step-gov-writing)
- [用已有文章，生成标题摘要等](../../raw/_short/generate-titles-summaries-gov-text-cc218a0f47bffce9.md) · [官网](https://help.aliyun.com/zh/model-studio/generate-titles-summaries-gov-text)
- [常见FAQ](../../raw/_short/faq-for-using-quanmiao-series-products-4b77482a4997b383.md) · [官网](https://help.aliyun.com/zh/model-studio/faq-for-using-quanmiao-series-products)
- [传媒类文体写作指导](../../raw/_short/media-style-writing-best-practices-7e112ab63944ccdb.md) · [官网](https://help.aliyun.com/zh/model-studio/media-style-writing-best-practices)
- [快速写一篇传媒稿（prompt一步式撰写）](../../raw/_short/quick-media-writing-prompt-a98bf7879e720748.md) · [官网](https://help.aliyun.com/zh/model-studio/quick-media-writing-prompt)


