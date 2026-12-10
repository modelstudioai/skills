# agent development miaobi miaoce shenjiao

全妙解决方案类产品在百炼应用广场中以「全妙-妙策、妙搜、妙笔、妙读」形式提供，其中妙笔负责行业化文本生成（传媒、公文、营销等），妙策负责热点话题分析与选题策划，智能审校负责内容质量与合规校验。三者可通过控制台 UI 使用，妙策自定义数据源、视频混剪等能力另提供 OpenAPI（`aimiaobi 2023-08-01`）供集成。本页汇总功能边界、关键参数、调用方式与计费限制，便于开发者做集成选型。

## 产品构成与入口

| 模块 | 定位 | 入口 |
| --- | --- | --- |
| AI 妙笔 | 文本创作为主、多模态为辅的行业写作工具 | 妙笔控制台首页「文体写作工具」 |
| AI 妙策 | 热点话题榜/平台话题榜聚合 + 选题策划 | 妙笔内联动，或自定义数据源 API |
| 智能审校 | 文稿/图片/视频的质量、合规、事实性审核 | 内容理解 Agent > 智能审校 |
| 深度写作 | 基于 multi-agent 的 deep research 长文生成 | 内容创作 Agent > 深度写作 |
| 配套能力 | 智能配图、搜索素材、一键成片（视频混剪）、PPT 生成、套红、政务公文库 | 各自独立开通/计费 |

产品总入口与文档索引见 [妙笔、妙策和审校](../../raw/application-user-guide/agent-development/application-gallery/quanmiao-solution-products/miaobi-miaoce-shenjiao.md)，功能分解见 [使用指南](../../raw/_short/usage-guide-028e5a8f538cb42e.md)。控制台地址：`https://aimiaobi.console.aliyun.com`；也可从百炼应用广场「全部应用」进入产品详情页。

## 写作文体与写作方式

### 文体分类

2025-02-26 妙笔全量升级后，首页划分为**传媒、法定公文、事务公文、营销、自定义**五大类，详见 [2025年2月26日更新-妙笔](../../raw/_short/february-26-2025-update-miaobi-94c6559214db2e22.md)：

- 法定公文：国务院规定的 15 种文体（报告、通告、通报、请示、决定、函、决议、公告、公报、命令、批复、议案、意见、纪要、通知）。
- 事务公文：公示、工作汇报、调研报告、意见建议、演讲稿、接待方案、项目书、征求意见、政府意见信、日周月报、学习心得、通用文体。
- 传媒：新闻评论、新闻报道、通用文体。
- 营销：广告词、小红书笔记、商品测评、朋友圈、微信公众号、营销宣传、视频分镜脚本、通用文体。
- 自定义：用户自建文体（含「文章风格和格式学习」产出的文体模型）。

> **注意**：[妙笔首页概览](../../raw/_short/amb-homepage-overview-e53091d95840d185.md) 与 [AI妙笔产品概述](../../raw/_short/product-overview-for-amb-d954dba7c17c8d7a.md) 仍沿用旧分类（传媒/公文/营销/办公/自定义），并列出报纸文章、公关稿、短诗歌、小说等文体；这些属于升级前的口径。集成时应以 2025-02-26 更新公告的分类为准，实际可选文体以控制台下拉框返回值为准。

### 三种写作方式

| 方式 | 流程 | 适用范围 |
| --- | --- | --- |
| 直接写作 | 主题 → 一次性成文 | 全部文体 |
| 分步骤写作 | 主题 → AI 写大纲 → AI 摘编素材 → 成文 | 更新公告口径：传媒类新闻评论、新闻报道 |
| 高级模式 | 主题 + 结构化 [prompt](prompt.md) | 全部文体 |

> **注意**：[妙笔-分布生成创作文章](../../raw/_short/step-by-step-generation-42b9bf50c39e61a8.md) 描述分步生成支持四个写作场景，而 2025-02-26 更新公告明确分步骤写作当前仅传媒类的新闻评论与新闻报道支持。以更新公告为准，其余文体走直接写作或高级模式。

### 关键参数与上限

直接写作（参见 [直接生成](../../raw/_short/direct-generation-60dffd164a852bf3.md)、[快速写一篇传媒稿（prompt一步式撰写）](../../raw/_short/quick-media-writing-prompt-a98bf7879e720748.md)）：

- `写作内容或主题`：必填，上限 2000 字。
- `文体`：如「新闻类 / 新闻写作」。
- `文章篇幅`：字数档位（如 600 字左右），长文可选 5000 字以上。
- `输出语言`、`生成文章篇数`（1/2/3 篇）。
- `引用素材`：`自动补充素材`（默认开启，走写作信源检索）或 `自定义素材`（最多 20 条）。

高级模式：

- `其他指令（prompt）`：支持 `##角色`、`##技能`、`##限制` 结构化写法，限 2000 字。
- `通过互联网搜索来补充素材` 开关；`自定义素材` 最多 20 个；`文章篇幅` 下拉框。

分步骤写作：

- 大纲支持编辑、删除、新建、重新生成、按条目关联素材；**单条大纲的自定义素材最多 3 条**（与主题级 20 条上限不同，勿混用）。
- 摘编可重新生成；成文后可采纳/弃用/换一换（直接换、扩写、缩写）/结果干预（改素材源后重生成），编辑区底部展示与参考资料的相似比。

公文模板输入：事务公文类（如「公示」）提供结构化表单——标题/缘由/事项各限 1000 字，公示时间 200 字，结语 500 字，主送机关 200 字，发文机关 500 字，发文时间为日期选择器，另可选写作模型。

## 深度写作（multi-agent）

[深度写作](../../raw/_short/deep-writing-f7636424a84693c8.md) 是基于开源 multi-agent 框架的 deep research 实例，用于生成监控日报、行业市场分析报告、专题片脚本等长文。

- 输入素材：参考文档最多 10 个（txt/doc/pdf，单文件 ≤10 MB）；数据表最多 3 个（csv/xlsx，单文件 ≤10 MB）。
- 写作信源：默认「互联网搜索」，可添加指定网址并开启「限定权威数据源」；也支持本地上传、API 引入数据源、授权 OSS 对接。
- 子 Agent：项目经理（任务规划与拆解）、数据收集员、报告撰写师为**必选且不可关闭**；数据分析员可选，启用后可选择「仅图表」或「图表 + 原始数据表格」。
- 方法论：内置案头调研报告、市场分析报告、消费者洞察报告、纪录片脚本等模板。

## 妙策：话题分析与 API 集成

[AI妙策](../../raw/_short/ai-miaoce-405655cca16e9a90.md) 提供四个选题切入维度：

- 网页（网友）视角：聚合新闻下的网友观点，列出占比前 80% 的态度。
- 热门视角：当前话题下热度最高的多条新闻。
- 时效视角：最近发表的前 10 条新闻。
- 新颖视角：尚无媒体使用过的切入点。

基于所选视角生成策划提案（主题、主题摘要、段落大纲、大纲要求描述），支持思维导图（Xmind）/Word 导出，并可联动妙笔分步骤撰写。

自定义数据源走异步任务型 API（提交 → 查询 → 导出），接口清单与计费见 [计费说明（妙策-自定义数据源）](../../raw/_short/billing-document-miaoce-custom-data-source-11fc07e66a1ed255.md)：

| 接口 | 用途 |
| --- | --- |
| `SubmitCustomSourceTopicAnalysis` | 提交自定义源话题选题分析任务 |
| `GetCustomSourceTopicAnalysisTask` | 获取任务结果 |
| `ExportCustomSourceAnalysisTask` | 导出任务结果 |

视频混剪同样为异步接口（`AsyncCreateClipsTimeline`），详见 [计费说明（视频混剪）](../../raw/_short/billing-description-video-mixing-1b92f33a19b84795.md)。

## 智能审校

[智能审校](../../raw/_short/article-review-d38d3dc065a44b05.md) 基于千问系列模型，输入支持 Word/PDF（**图片型 PDF 暂不支持**）、粘贴纯文本、素材库选取。

审校维度：内容准确性、格式规范、内容结构、政治性、安全合规、法律错误、其他专业知识错误、事实性审核（正确项/错误项，需配信源）、图片审核、自定义词库、规则库审核。

配置项要点：

- 标记样式：8 类（一~四级错误、词典、规则库、事实性正确/错误），可选标记背景或标记文字及颜色。
- 词典：关键词 / 建议词 / 审校依据 / 例外语境，支持单条新增与批量导入、下载、删除。
- 规则库：上传规则文件，支持 `.xlsx/.xls/.doc/.docx/.pdf`，单文件 ≤20 MB，按模板 Excel 上传效果更佳。
- 信源：事实性审核参考信源**最多 10 个**。

## 素材、信源与干预配置

- 素材库分「公共」（同技能组共享）与「我的」；新增方式包括本地上传、外部链接、粘贴纯文本。搜索素材集成夸克通用搜索引擎，结果可一键加入素材库。
- 写作信源（[系统配置](../../raw/_short/system-configuration-c4d9fbc6cd2e0eed.md)）：夸克通用搜索默认最大采信数量 20；**各数据源采信数量总和不超过 50**，不需要的填 0。信源渠道取决于所提供的检索 API。
- 干预规则三类：关键词（干预范围覆盖写作提示词、写作结果、搜索词、搜索结果）、意图（写作提示词、搜索词）、网页链接（过滤参考文章与搜索来源 URL）。均需配置规则名称、回复方式（如定向回复）与生效时间（永久或指定区间）。
- 文章风格和格式学习（以稿写稿）：至少上传 1 篇、总字数 ≤50000 字；冷门、制式、强格式表格类文章不可学习。分析结果可重新生成、手动调整或弃用，采纳后命名生成自定义文体。
- 智能配图：风格含默认/水彩/油画/中国画/扁平插画/二次元/素描/3D 卡通，比例 1:1、16:9、9:16，单次返回 4 张，可换一换/采纳。
- AI 工具箱：生成标题（原生/文采风格）、生成摘要、全文续写、全文改写、全文翻译、抽取关键词、一键润色、文风改写、文章审核（事实性/重复性）、用户评论预测、格式排版。

## 计费与配额

妙笔（含妙策）采用「版本费 + 增购服务」，详见 [计费说明（妙笔）](../../raw/_short/miaobi-billing-b440ad7a89ae27e6.md)：

| 版本 | 价格 | 推理额度 | 深度写作 | 标书写作 | 并发 |
| --- | --- | --- | --- | --- | --- |
| 体验版 | 0 元/21 天 | 200 次 | - | - | 1 |
| 团队轻量版 | 59 元/月 | 200 次 | - | 1 次 | 1 |
| 团队标准版 | 99 元/月 | 1000 次 | 1 次 | 1 次 | 1 |
| 企业专业版 | 22333 元/月 | 不限额 | 2 次 | 1 次 | 2 |
| 企业定制版 | 62333 元/月 | 不限额 | 4 次 | 2 次 | 2 |

增购：深度写作 20 元/次，标书生成 30 元/次（后付费）。

其他模块独立计费：

- 政务公文配套工具（商品 code `sfm_documenttools_public_cn`）：文本审校 0.05 元/千字/次；图片审校 0.003 元/次；视频审校 0.003 元/张（按抽帧实际图片数）；事实性审校 0.042 元/次；政务公文库 0.5 元/次（含 feed 流加载请求）；国标套红 0.5 元/次，定制模板 8640 元/套。参见 [计费说明（政务公文配套工具）](../../raw/_short/government-document-tool-billing-1afe368b6341784c.md)。
- PPT 生成：需单独开通，体验版 0 元/21 天含 20 次；团队轻量版 15 元/月 10 次、团队标准版 100 元/月 100 次、企业专业版 1000 元/月 1110 次、企业定制版 5000 元/月 6250 次；超量 1 元/次，自有模板导入 6000 元/套。**额度在「基于大纲生成 PPT」时扣减，仅生成大纲不计费**。
- 妙策自定义数据源 API：按输入+输出总 Token 后付费，全妙-Plus 0.002 元/千 Token、全妙-Max 0.06 元/千 Token，仅开通不收费。
- 视频混剪：按上传源素材时长 0.5 元/分钟，默认 2 并发；扩并发 0.1 元/分钟（同样按素材时长计费）。

> **注意**：体验版与团队轻量版的推理额度同为 200 次，但体验版仅 21 天有效且不含深度写作/标书写作额度；按量评估时不要将体验版额度等同于长期可用配额。

## 限制与注意事项

1. **额度消耗按大模型推理次数计**，分步写作、风格学习、生成标题等链路均消耗额度。2025-01-24 更新已通过跳过通用文体的摘编步骤、优化风格学习链路来降低消耗，参见 [2025年1月24日更新-全妙解决方案类产品](../../raw/_short/2025-1-24-function-update-announcement-quanmiao--7545f3acd6e09810.md)。
2. **素材条数上限分层**：主题级/高级模式 20 条，单条大纲 3 条；风格学习总字数 50000 字；深度写作文档 10 个 + 数据表 3 个，单文件 10 MB。
3. **自定义素材不保证被完全采纳**：FAQ 明确系统「有一定机率参考」自定义素材，但权重较高；对事实性强约束的场景应叠加审校环节。
4. **信源采信总量 ≤50**，审校事实性信源 ≤10；超限配置无法保存。
5. **并发受限**：妙笔按版本 1~2 并发，视频混剪默认 2 并发，批量任务需自行做队列与重试。
6. 政务公文库按月更新（每次新增 10~15 万篇），重大事件期间可达 T+7；对时效性要求高的检索需叠加互联网搜索信源。
7. Prompt 建议按「文章类型 → 主题 → 必要提示词 → 反向要求 → 立场」逐级细化；已有大纲框架或需要精准控制章节时优先分步写作，其余场景用直接写作以节省推理额度，详见 [常见FAQ](../../raw/_short/faq-for-using-quanmiao-series-products-4b77482a4997b383.md)。
8. 公共云版本支持自定义存储（OSS 对象存储），自 2024-02-28 V2.2 起提供；旧版更新公告（V2.1/V2.2.x）中的界面与文体名称多已变更，仅作历史参考。

## 来源文档

- [妙笔、妙策和审校](../../raw/application-user-guide/agent-development/application-gallery/quanmiao-solution-products/miaobi-miaoce-shenjiao.md) · [官网](https://help.aliyun.com/zh/model-studio/miaobi-miaoce-shenjiao)
- [功能更新](../../raw/_short/miaobi-and-miaoce-function-update-23a520d48406da3d.md) · [官网](https://help.aliyun.com/zh/model-studio/miaobi-and-miaoce-function-update)
- [更新公告](../../raw/_short/update-announcement-8f2c2e996e8ff147.md) · [官网](https://help.aliyun.com/zh/model-studio/update-announcement)
- [2025年2月26日更新-妙笔](../../raw/_short/february-26-2025-update-miaobi-94c6559214db2e22.md) · [官网](https://help.aliyun.com/zh/model-studio/february-26-2025-update-miaobi)
- [2025年1月24日更新-全妙解决方案类产品](../../raw/_short/2025-1-24-function-update-announcement-quanmiao--7545f3acd6e09810.md) · [官网](https://help.aliyun.com/zh/model-studio/2025-1-24-function-update-announcement-quanmiao-saas)
- [2024年3月11更新-AI全妙系列 V2.2.2](../../raw/_short/update-2024-03-11-ai-quanmiao-v2-2-e6d559d8d9d16df8.md) · [官网](https://help.aliyun.com/zh/model-studio/update-2024-03-11-ai-quanmiao-v2-2)
- [2024年3月1更新-AI全妙系列 V2.2.1](../../raw/_short/update-2024-03-01-ai-quanmiao-v2-2-13b6958c10069ace.md) · [官网](https://help.aliyun.com/zh/model-studio/update-2024-03-01-ai-quanmiao-v2-2)
- [2024年2月28更新-AI全妙系列 V2.2](../../raw/_short/update-2024-02-28-ai-quanmiao-v2-3ca1e48a72ba42c5.md) · [官网](https://help.aliyun.com/zh/model-studio/update-2024-02-28-ai-quanmiao-v2)
- [2023年12月19更新-AI妙笔V2.1](../../raw/_short/update-2023-12-19-amb-v2-035a588635c05291.md) · [官网](https://help.aliyun.com/zh/model-studio/update-2023-12-19-amb-v2)
- [计费说明（妙笔）](../../raw/_short/miaobi-billing-b440ad7a89ae27e6.md) · [官网](https://help.aliyun.com/zh/model-studio/miaobi-billing)
- [计费说明（PPT生成）](../../raw/_short/ppt-generation-billing-8b613b9db93c8881.md) · [官网](https://help.aliyun.com/zh/model-studio/ppt-generation-billing)
- [计费说明（政务公文配套工具）](../../raw/_short/government-document-tool-billing-1afe368b6341784c.md) · [官网](https://help.aliyun.com/zh/model-studio/government-document-tool-billing)
- [计费说明（妙策-自定义数据源）](../../raw/_short/billing-document-miaoce-custom-data-source-11fc07e66a1ed255.md) · [官网](https://help.aliyun.com/zh/model-studio/billing-document-miaoce-custom-data-source)
- [AI妙笔](../../raw/_short/amb-9237b6b96c78a546.md) · [官网](https://help.aliyun.com/zh/model-studio/amb)
- [AI妙笔产品概述](../../raw/_short/product-overview-for-amb-d954dba7c17c8d7a.md) · [官网](https://help.aliyun.com/zh/model-studio/product-overview-for-amb)
- [妙笔首页概览](../../raw/_short/amb-homepage-overview-e53091d95840d185.md) · [官网](https://help.aliyun.com/zh/model-studio/amb-homepage-overview)
- [功能界面](../../raw/_short/function-interface-41685fac48de2ed7.md) · [官网](https://help.aliyun.com/zh/model-studio/function-interface)
- [妙笔-分布生成创作文章](../../raw/_short/step-by-step-generation-42b9bf50c39e61a8.md) · [官网](https://help.aliyun.com/zh/model-studio/step-by-step-generation)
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
- [传媒类文体写作指导](../../raw/_short/media-style-writing-best-practices-7e112ab63944ccdb.md) · [官网](https://help.aliyun.com/zh/model-studio/media-style-writing-best-practices)
- [快速写一篇传媒稿（prompt一步式撰写）](../../raw/_short/quick-media-writing-prompt-a98bf7879e720748.md) · [官网](https://help.aliyun.com/zh/model-studio/quick-media-writing-prompt)
- [没有思路，要谋篇布局](../../raw/_short/use-amb-to-help-writing-4c75295ae72aa032.md) · [官网](https://help.aliyun.com/zh/model-studio/use-amb-to-help-writing)
- [用已有文章，生成标题摘要等](../../raw/_short/generate-titles-summaries-media-text-922c746830f79a68.md) · [官网](https://help.aliyun.com/zh/model-studio/generate-titles-summaries-media-text)
- [政务公文写作指导](../../raw/_short/government-document-writing-best-practices-01ee1fe06c61cf15.md) · [官网](https://help.aliyun.com/zh/model-studio/government-document-writing-best-practices)
- [快速写一篇政务稿（prompt一步式撰写）](../../raw/_short/quick-gov-writing-prompt-81f85817a5d40aa6.md) · [官网](https://help.aliyun.com/zh/model-studio/quick-gov-writing-prompt)
- [分步式撰写政务稿（精准控制章节内容）](../../raw/_short/step-by-step-gov-writing-240432db332f288d.md) · [官网](https://help.aliyun.com/zh/model-studio/step-by-step-gov-writing)
- [用已有文章，生成标题摘要等](../../raw/_short/generate-titles-summaries-gov-text-cc218a0f47bffce9.md) · [官网](https://help.aliyun.com/zh/model-studio/generate-titles-summaries-gov-text)
- [常见FAQ](../../raw/_short/faq-for-using-quanmiao-series-products-4b77482a4997b383.md) · [官网](https://help.aliyun.com/zh/model-studio/faq-for-using-quanmiao-series-products)
- [计费说明（视频混剪）](../../raw/_short/billing-description-video-mixing-1b92f33a19b84795.md) · [官网](https://help.aliyun.com/zh/model-studio/billing-description-video-mixing)
- [使用指南](../../raw/_short/usage-guide-028e5a8f538cb42e.md) · [官网](https://help.aliyun.com/zh/model-studio/usage-guide)


