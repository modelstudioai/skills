# agent development miaobi miaoce shenjiao

妙笔（AI 妙笔）、妙策（AI 妙策）和智能审校是百炼应用广场中「全妙」系列解决方案的核心产品，分别面向行业化文本创作、热点选题策划和内容审查校对场景。三者可独立使用，也可串联为「选题 → 写作 → 审校 → 成片」的完整内容生产链路，同时提供 SaaS 控制台与 PaaS API 两种接入方式。本文汇总各产品的功能范围、关键参数、调用方式与计费限制，供开发者集成时参考。

## 产品组成与能力边界

| 产品 | 定位 | 主要入口 |
| --- | --- | --- |
| AI 妙笔 | 以文本创作为主、多模态为辅的行业生成式写作工具 | 妙笔控制台首页 |
| AI 妙策 | 热点话题榜聚合 + 选题视角分析 + 策划提案生成 | 妙笔控制台 / 自定义数据源 API |
| 智能审校 | 文稿质量、安全合规、政敏性、事实性审核 | 内容理解 Agent > 智能审校 |
| 深度写作 | 基于 multi-agent 的 deep research 长文/报告生成 | 内容创作 Agent > 深度写作 |
| 配套服务 | PPT 生成、视频混剪（一键成片）、套红、政务公文库 | 需单独开通 |

产品整体目录见 [妙笔、妙策和审校](../../raw/application-user-guide/agent-development/application-gallery/quanmiao-solution-products/miaobi-miaoce-shenjiao.md)，使用侧文档索引见 [使用指南](../../raw/_short/usage-guide-028e5a8f538cb42e.md)。

### 支持的模型

- **妙笔**：按文体绑定行业模型（传媒模型、政务公文模型），在公文模板表单中可通过「写作模型」下拉框显式选择；2025-01-24 起传媒直接写作、全文续写、选中文本续写均已切换至最新模型。
- **智能审校**：基于千问最新系列模型，详见 [智能审校](../../raw/_short/article-review-d38d3dc065a44b05.md)。
- **妙策自定义数据源 API**：提供 `全妙-Plus`、`全妙-Max` 两档规格，按 Token 后付费。
- **深度写作**：开源 multi-agent 框架实现，子 Agent 分工协作，非单一模型调用。

> **注意**：[AI妙笔产品概述](../../raw/_short/product-overview-for-amb-d954dba7c17c8d7a.md) 与 [妙笔首页概览](../../raw/_short/amb-homepage-overview-e53091d95840d185.md) 仍描述「传媒 / 公文 / 营销 / 办公 / 自定义」五分类，而 [2025年2月26日更新-妙笔](../../raw/_short/february-26-2025-update-miaobi-94c6559214db2e22.md) 已将公文拆分为「法定公文」「事务公文」并新增 9 个文体。以更新公告为准，旧文档中的文体清单可能不完整。

## 妙笔：写作方式与关键参数

### 三种写作方式

1. **直接写作**：所有文体支持。填写主题后一次性生成，速度快但细节控制弱，参见 [直接生成](../../raw/_short/direct-generation-60dffd164a852bf3.md)。
2. **分步骤写作**：`主题 → 大纲 → 摘编 → 文章` 四步，每步可编辑、删除、新增、重新生成并指定素材。目前仅传媒类的新闻评论、新闻报道支持，流程见 [妙笔-分布生成创作文章](../../raw/_short/step-by-step-generation-42b9bf50c39e61a8.md)。
3. **高级模式**：所有文体支持，通过结构化 prompt（`##角色`、`##技能`、`##限制`）自由控制输出。

### 参数上限速查

| 参数 | 取值 / 上限 |
| --- | --- |
| 写作内容或主题 | 必填，≤ 2000 字 |
| 高级模式其他指令（prompt） | ≤ 2000 字 |
| 文章篇幅 | 下拉选择，最长支持 5000 字以上长文 |
| 生成篇数 | 1 / 2 / 3 篇 |
| 输出语言 | 可选（如中文） |
| 自定义素材（主题级 / 高级模式） | 最多 20 条 |
| 自定义素材（单条大纲级） | 最多 3 条 |
| 互联网补充素材 | 开关，默认「自动补充素材」选中 |
| 写作信源采信数量 | 夸克通用搜索默认 20，各信源合计 ≤ 50，不用的填 0 |
| 公文模板字段 | 标题/缘由/事项 ≤ 1000 字，公示时间/主送机关 ≤ 200 字，结语/发文机关 ≤ 500 字 |

### 辅助能力

- **AI 工具箱**：生成标题（原生/文采两种风格）、生成摘要、全文续写、全文改写、全文翻译、抽取关键词、一键润色、文风改写、文章审核、用户评论预测、格式排版。选中文本后的浮窗还支持局部标题/摘要/续写/扩写/缩写、智能配图。功能清单见 [AI工具箱](../../raw/_short/ai-toolbox-c0542f5b254db330.md)。
- **搜索素材**：集成夸克通用搜索引擎，结果可一键加入公共/我的素材库，详见 [搜索素材](../../raw/_short/search-materials-493a0e3d8654901a.md)。
- **智能配图**：风格含默认、水彩、油画、中国画、扁平插画、二次元、素描、3D 卡通；比例 1:1 / 16:9 / 9:16，单次返回 4 张，参见 [智能配图](../../raw/_short/smart-image-generation-e8f9f60ebe3d0d48.md)。
- **文章风格和格式学习（以稿写稿）**：零代码训练自定义文体。至少上传 1 篇文章、总字数 ≤ 50000 字；冷门、制式、强格式表格类文章不可学习。流程为上传素材 → 开始分析 → 采纳并命名文体 → 使用文体，详见 [文章风格和格式学习](../../raw/_short/style-imitation-4baf049588b3ffb1.md)。
- **系统配置**：干预规则支持关键词（作用于写作提示词/写作结果/搜索词/搜索结果）、意图话术（写作提示词/搜索词）、网页链接（过滤参考文章与搜索来源），可设永久或指定时间生效。配置方式见 [系统配置](../../raw/_short/system-configuration-c4d9fbc6cd2e0eed.md)。

> **注意**：自定义素材数量在不同层级不一致——主题级/高级模式为 20 条，单条大纲级仅 3 条（见分步写作文档的「重要」提示）。集成时勿混用同一上限。

## 妙策：选题分析与策划

妙策聚合热点话题榜与平台话题榜，提供四个选题切入维度：**网友（网页）视角**（聚合网友观点，列出占比前 80% 的态度）、**热门视角**（热度最高的多条新闻）、**时效视角**（最近发表的前 10 条新闻）、**新颖视角**（尚无媒体使用的切入点）。基于选定视角可生成策划提案，包含主题、主题摘要、段落大纲、大纲要求描述，支持思维导图（Xmind）与 Word 导出，并可联动妙笔分步骤撰写。功能说明见 [AI妙策](../../raw/_short/ai-miaoce-405655cca16e9a90.md)。

### 自定义数据源 API

妙策开放三个异步接口，适用于将企业自有舆情/内容数据接入选题分析：

| 用途 | 接口 |
| --- | --- |
| 提交分析任务 | `SubmitCustomSourceTopicAnalysis` |
| 查询任务结果 | `GetCustomSourceTopicAnalysisTask` |
| 导出任务结果 | `ExportCustomSourceAnalysisTask` |

接口版本为 `aimiaobi-2023-08-01`，计费与开通说明见 [计费说明（妙策-自定义数据源）](../../raw/_short/billing-document-miaoce-custom-data-source-11fc07e66a1ed255.md)。调用模式为「提交任务 → 轮询查询 → 导出」，仅开通服务不收费，按输入+输出总 Token 计费。

## 智能审校：维度与配置

入口位于妙笔控制台的 **内容理解 Agent > 智能审校**，支持上传 Word / PDF（PDF 内容为图片的暂不支持）、粘贴纯文本或从素材库选取。

**审校维度**：内容准确性、格式规范问题、内容结构问题、政治性问题、安全合规问题、法律错误、其他专业知识错误、事实性审核（正确项/错误项，需配置信源）、图片审核、自定义词库、规则库审核。

**五个配置区**：

- 审校维度设置：按一级/细分维度控制检查范围。
- 标记样式设置：8 类标记（一至四级错误、词典、规则库、事实性正确项/错误项），可选标记背景或标记文字及颜色。
- 词典：关键词 / 建议词 / 审校依据 / 例外语境，支持单条新增、批量导入、下载全部、批量删除。
- 规则库：上传规则文件，支持 `.xlsx`、`.xls`、`.doc`、`.docx`、`.pdf`，单文件 ≤ 20 MB，推荐按 Excel 模板上传。
- 信源：事实性审核参考源，最多 10 个。

## 深度写作：multi-agent 长文生成

入口位于 **内容创作 Agent > 深度写作**，用于生成监控日报、行业市场分析报告、专题片脚本等复杂长文。配置项与限制见 [深度写作](../../raw/_short/deep-writing-f7636424a84693c8.md)：

- **本地素材**：参考文档最多 10 个（txt/doc/pdf），数据表最多 3 个（csv/xlsx），单文件均 ≤ 10 MB。
- **写作信源**：默认互联网搜索，可添加指定网址并开启「限定权威数据源」；另支持本地文档、API 引入数据源、授权 OSS 对接。
- **子 Agent**：项目经理（任务拆解与阶段校验）、数据收集员、报告撰写师为必选且不可关闭；数据分析员可选，启用后可选择「仅图表」或「图表 + 原始数据表格」两种呈现方式。
- **方法论**：官方提供案头调研报告、市场分析报告、消费者洞察报告、纪录片脚本等模板。

## 计费与配额

### 妙笔（含妙策）版本

采用「版本费 + 增购服务」模式，详见 [计费说明（妙笔）](../../raw/_short/miaobi-billing-b440ad7a89ae27e6.md)。

| 版本 | 价格 | 推理额度 | 深度写作 | 标书写作 | 并发 |
| --- | --- | --- | --- | --- | --- |
| 体验版 | 0 元 / 21 天 | 200 次 | - | - | 1 |
| 团队轻量版 | 59 元/月 | 200 次 | - | 1 次 | 1 |
| 团队标准版 | 99 元/月 | 1000 次 | 1 次 | 1 次 | 1 |
| 企业专业版 | 22333 元/月 | 不限额 | 2 次 | 1 次 | 2 |
| 企业定制版 | 62333 元/月 | 不限额 | 4 次 | 2 次 | 2 |

增购：深度写作 20 元/次，标书生成 30 元/次（后付费）。

### 配套服务单价

| 服务 | 计费 |
| --- | --- |
| 妙策自定义数据源 API | 全妙-Plus 0.002 元/千 Token；全妙-Max 0.06 元/千 Token |
| 文本审校 | 0.05 元/千字/次 |
| 图片审校 | 0.003 元/次 |
| 视频审校 | 0.003 元/张（按时长与抽帧频率自动抽帧，按实际图片数计费） |
| 事实性审校 | 0.042 元/次 |
| 政务公文库 | 0.5 元/次（含首页 feed 流加载） |
| 国标套红 | 0.5 元/次（成功套红计费）；定制模板 8640 元/套 |
| PPT 生成 | 版本费 15 / 100 / 1000 / 5000 元/月，对应 10 / 100 / 1110 / 6250 次；增购 1 元/次；自有模板导入 6000 元/套 |
| 视频混剪 | 0.5 元/分钟（默认 2 并发）；扩并发 0.1 元/分钟 |

政务类工具明细见 [计费说明（政务公文配套工具）](../../raw/_short/government-document-tool-billing-1afe368b6341784c.md)，PPT 与视频混剪分别见 [计费说明（PPT生成）](../../raw/_short/ppt-generation-billing-8b613b9db93c8881.md) 和 [计费说明（视频混剪）](../../raw/_short/billing-description-video-mixing-1b92f33a19b84795.md)。

> **注意**：PPT 生成的体验版为 20 次，高于团队轻量版的 10 次；体验期结束后降档会减少可用次数，压测/演示场景需提前确认版本。另外 PPT 额度在「基于大纲生成 PPT」时才扣减，仅生成大纲不计费。

## 使用方式

### SaaS 控制台

1. 进入百炼 [应用广场](https://bailian.console.aliyun.com/?tab=app#/app-market/all)，在「全部应用」中找到 **全妙-妙策、妙搜、妙笔、妙读** 卡片。
2. 点击「妙笔」进入 [妙笔控制台](https://aimiaobi.console.aliyun.com/?product_code=g_broadscope_media&from=bailian#/home)。
3. 左侧导航包含首页、内容管理、素材库、配置等入口；首页右上角为「搜索素材」。

### API 接入

- 妙策自定义数据源、视频混剪等均通过 `aimiaobi-2023-08-01` 版本 API 调用，开通入口为「全妙智能检索生成应用后付费 API」（商品 code `sfm_quanmiaoAPI_public_cn`）。
- 政务公文配套工具商品 code 为 `sfm_documenttools_public_cn`；妙笔版本商品 code 为 `sfm_miaobi_public_cn`；PPT 为 `sfm_pptgeneration_public_cn`。
- 若已有 RAG 系统（完成切片、向量化与检索），PPT 生成与深度写作可直接通过 API 对接自有知识库；否则建议开通妙搜完成预处理。

### Prompt 编写建议

按 [常见FAQ](../../raw/_short/faq-for-using-quanmiao-series-products-4b77482a4997b383.md) 的层级递进法组织 prompt：**文章类型 → 文章主题 → 必要提示词（关键事实/数据）→ 反向要求（不写什么）→ 立场说明**。已有大纲框架或需要精准控制章节时优先用分步骤写作；已有外部素材时优先自行引用，模型会给予更高参考权重（但不保证必然采纳）。实操示例可参考 [快速写一篇传媒稿（prompt一步式撰写）](../../raw/_short/quick-media-writing-prompt-a98bf7879e720748.md) 与 [分步式撰写政务稿（精准控制章节内容）](../../raw/application-user-guide/agent-development/application-gallery/quanmiao-solution-products/miaobi-miaoce-shenjiao/document-writing-best-practices/government-document-writing-best-practices/step-by-step-gov-writing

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


