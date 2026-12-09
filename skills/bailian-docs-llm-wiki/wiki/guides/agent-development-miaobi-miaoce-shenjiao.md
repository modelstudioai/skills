# agent development miaobi miaoce shenjiao

妙笔（AI 妙笔）、妙策（AI 妙策）与智能审校是百炼应用广场「全妙」解决方案下的三个核心产品，分别面向行业化文本创作、热点选题策划和内容审查校对场景。三者可独立使用，也可串联为「选题 → 写作 → 审校 → 成片/套红」的完整内容生产链路，同时提供 SaaS 控制台和 OpenAPI 两种接入方式。本文汇总各产品的能力边界、关键参数、计费模型与已知限制，供集成开发参考。

## 产品构成与入口

| 产品 | 定位 | 入口 |
| --- | --- | --- |
| AI 妙笔 | 以文本创作为主、多模态为辅的行业化生成式写作工具 | 妙笔控制台 `aimiaobi.console.aliyun.com` |
| AI 妙策 | 热点话题榜聚合 + 多维选题分析 + 策划提案生成 | 妙笔控制台内 |
| 智能审校 | 文稿/图片/视频的内容质量与合规审核 | 妙笔控制台 **内容理解 Agent > 智能审校** |
| 深度写作 | 基于 multi-agent 的 deep research 长文生成 | 妙笔控制台 **内容创作 Agent > 深度写作** |

从百炼[应用广场](https://bailian.console.aliyun.com/?tab=app#/app-market/all)的「全妙-妙策、妙搜、妙笔、妙读」卡片进入产品详情页，再点击对应子产品即可。产品定位与架构说明见 [AI妙笔产品概述](../../raw/_short/product-overview-for-amb-d954dba7c17c8d7a.md)。

## 支持的文体与写作方式

### 文体分类

2025 年 2 月版本将文体重新划分为五大类：**传媒**、**法定公文**、**事务公文**、**营销**、**自定义**。

- **法定公文**：国务院规定的 15 种文体——报告、通告、通报、请示、决定、函、决议、公告、公报、命令、批复、议案、意见、纪要、通知。
- **事务公文**：公示、工作汇报、调研报告、意见建议、演讲稿、接待方案、项目书、征求意见、政府意见信、日周月报、学习心得、通用文体。
- **传媒**：新闻评论、新闻报道、通用文体。
- **营销**：广告词生成、小红书笔记、商品测评文案、朋友圈文案、微信公众号文案、营销宣传文案、视频分镜脚本、通用文体。
- **自定义**：用户自行创建和管理个性化文体。

> **注意**：[妙笔首页概览](../../raw/_short/amb-homepage-overview-e53091d95840d185.md) 仍按「传媒 / 公文 / 营销 / 办公 / 自定义」五类描述，且列出的文体清单（如报纸文章、短诗歌、漫画脚本、小说等）与 [2025年2月26日更新-妙笔](../../raw/_short/february-26-2025-update-miaobi-94c6559214db2e22.md) 中的新分类不一致。以最新更新公告为准，旧文档中的「办公类」已并入「事务公文类」。

### 三种写作方式

每种文体最多支持 3 种写作方式：

1. **直接写作**（所有文体支持）：一次性生成，速度快，细节控制弱。配置项包括写作内容或主题、文体、文章篇幅、输出语言、生成篇数（1/2/3 篇）、引用素材。
2. **分步骤写作**（目前仅传媒类的新闻评论、新闻报道支持）：`主题 → 大纲 → 摘编 → 文章` 四步，每步可编辑、删除、新增、重新生成，适合已有大纲框架或需要精准控制章节内容的场景。详见 [妙笔-分布生成创作文章](../../raw/_short/step-by-step-generation-42b9bf50c39e61a8.md)。
3. **高级模式**（所有文体支持）：以「写作主题 + 结构化 [prompt](prompt.md)」的方式写作，[prompt](prompt.md) 支持 `##角色`、`##技能`、`##限制` 等结构化格式。

## 关键参数与配额限制

| 参数 | 取值 / 上限 | 出处 |
| --- | --- | --- |
| 写作内容或主题 | ≤ 2000 字 | 直接写作面板 |
| 高级模式其他指令（[prompt](prompt.md)） | ≤ 2000 字 | 高级指令面板 |
| 自定义素材条数（整体） | ≤ 20 条 | 高级模式 / 自定义素材弹窗 |
| 单条大纲的自定义素材 | ≤ 3 条 | 分步写作大纲步骤 |
| 文章篇幅 | 最长支持 5000 字以上（如演讲稿） | 篇幅下拉框 |
| 写作信源采信总数 | 各数据源之和 ≤ 50，不需要的填 0 | 系统配置 > 写作信源 |
| 夸克通用搜索默认最大采信数 | 20 | 同上 |
| 风格学习素材 | ≥ 1 篇，总字数 ≤ 50000 字 | 以稿写稿 |
| 深度写作参考文档 | ≤ 10 个，txt/doc/pdf，单文件 ≤ 10 MB | 深度写作配置页 |
| 深度写作数据表 | ≤ 3 个，csv/xlsx，单文件 ≤ 10 MB | 同上 |
| 审校规则库文件 | xlsx/xls/doc/docx/pdf，≤ 20 MB | 审校设置 > 规则库 |
| 事实性审核信源 | ≤ 10 个 | 审校设置 > 信源 |
| 视频混剪并发 | 默认 2 并发，可购买扩并发 | 后付费服务 |

公文类文体额外支持**模板输入**，例如「事务公文 / 公示」表单字段及限长：标题（1000 字）、缘由（1000 字）、事项（1000 字）、公示时间（200 字）、结语（500 字）、主送机关（200 字）、发文机关（500 字）、发文时间（日期选择器）、写作模型（下拉框）。

## 辅助功能

### AI 工具箱

编辑器右上角展开，包含：生成标题（原生风格 / 文采风格）、生成摘要、全文续写、全文改写、全文翻译、抽取关键词、一键润色、文风改写（抒情/豪放/含蓄/激动/亲切/励志）、文章审核、用户评论预测、格式排版。选中文本后的浮窗菜单提供局部生成小标题、摘要、续写、扩写、缩写、翻译、抽取关键词、智能配图。

### 素材与搜索

- **搜索素材**：集成夸克通用搜索引擎，输入关键词后返回 AI 摘要 + 网络结果，可一键加入公共素材库或我的素材库。
- **素材库**：分「公共素材库」（同技能组共享）与「我的素材库」（个人）。新增方式支持本地上传、外部链接添加、粘贴纯文本。
- **智能配图**：风格可选默认、水彩、油画、中国画、扁平插画、二次元、素描、3D 卡通；比例 1:1 / 16:9 / 9:16；单次生成 4 张候选。
- **文章风格和格式学习**（以稿写稿）：零代码训练自定义文体模型，流程为上传素材 → 开始分析 → 手动调整/重新生成 → 采纳并命名文体 → 使用文体创作。冷门、制式、强格式的表格类文章不支持学习模仿。

### 系统配置

干预规则支持三种类型，均可设置永久生效或指定时间范围：

- **关键词干预**：作用范围为写作提示词、写作结果、搜索词、搜索结果，可配置定向回复文案。
- **意图干预**：按一句话或多句相似话术触发，作用范围为写作提示词、搜索词。
- **网页链接干预**：填入 URL 后在搜索召回和内容召回中过滤，作用范围为参考文章、搜索来源。

写作信源可配置夸克搜索、央视网、新华网、人民网等，权重（采信数量）越高被参考越多。信源渠道网站取决于所提供的检索 API。

## AI 妙策

妙策由早期的「热点管理」升级而来，聚合热点话题榜与平台话题榜，提供四个维度的选题切入点分析：

- **网友视角**：聚合选题下全部新闻的网友观点，列出占比前 80% 的态度。
- **热门视角**：当前话题下热度最高的多条新闻切入。
- **时效视角**：最近发表的前 10 条新闻切入。
- **新颖视角**：尚无媒体使用过的切入点。

基于选定视角生成策划提案（含主题、主题摘要、段落大纲、大纲要求描述），支持思维导图（Xmind）和 Word 下载，并可联动妙笔进行分步骤撰写。功能细节见 [AI妙策](../../raw/_short/ai-miaoce-405655cca16e9a90.md)。

### 自定义数据源 API

妙策支持通过 API 使用自有数据源做话题分析，接口为异步任务模式：

| 接口 | 用途 |
| --- | --- |
| `SubmitCustomSourceTopicAnalysis` | 提交自定义源话题选题分析任务 |
| `GetCustomSourceTopicAnalysisTask` | 查询任务结果 |
| `ExportCustomSourceAnalysisTask` | 导出任务结果 |

API 版本为 `AiMiaoBi 2023-08-01`。计费与开通说明见 [计费说明（妙策-自定义数据源）](../../raw/_short/billing-document-miaoce-custom-data-source-11fc07e66a1ed255.md)。

## 智能审校

基于千问系列模型，支持 Word / PDF 上传（**PDF 内容为图片的场景暂不支持**）、粘贴纯文本、从素材库选取三种输入方式。

审校维度：内容准确性、格式规范问题、内容结构问题、政治性问题、安全合规问题、法律错误、其他专业知识错误、事实性审核（正确项/错误项，需配置信源）、图片审核、自定义词库、规则库审核。每个一级维度下有细分维度，可按需开关。

配置项共五部分：

1. **审校维度设置**：控制审校范围。
2. **标记样式设置**：八类标记（一级至四级错误、词典、规则库、事实性检查正确项/错误项），可选标记背景或标记文字及颜色。
3. **词典**：配置「关键词 / 建议词 / 审校依据 / 例外语境」，支持单条新增、批量导入、下载全部、批量删除。
4. **规则库**：上传审校规则文件，按官方 Excel 模板格式上传效果更佳。
5. **信源**：事实性审核的参考来源，最多 10 个。

完整操作说明见 [智能审校](../../raw/_short/article-review-d38d3dc065a44b05.md)。

## 深度写作

基于开源 multi-agent 框架的 deep research 实例，用于生成新媒体账号监控日报、行业市场分析报告、专题片脚本等复杂长文。

**子 Agent 组成**：

| Agent | 职责 | 是否必选 |
| --- | --- | --- |
| 项目经理 | 任务规划、目标拆解、分发与阶段成果检查 | 必选，不可关闭 |
| 数据收集员 | 联网搜索、阅读资料、整理有效信息成文档 | 必选，不可关闭 |
| 报告撰写师 | 汇总材料、撰写行文清晰的文档 | 必选，不可关闭 |
| 数据分析员 | 离线/在线数据分析并绘制图表 | 可选 |

启用数据分析员后，可通过右上角齿轮图标选择「仅生成图表」或「图表 + 原始数据表格」两种呈现方式。

**写作信源**：默认互联网搜索，可添加指定网址并开启「限定权威数据源」开关，仅从信任站点检索；另支持本地上传文档、API 引入数据源、授权 OSS 对接三种自定义数据源方式。

**方法论**：官方案头调研报告、市场分析报告、消费者洞察报告、纪录片脚本等模板。

详见 [深度写作](../../raw/_short/deep-writing-f7636424a84693c8.md)。

## 计费模型

### 妙笔（含妙策）：版本费 + 增购

| 版本 | 价格 | 推理额度 | 深度写作 | 标书写作 | 并发 |
| --- | --- | --- | --- | --- | --- |
| 体验版 | 0 元 / 21 天 | 200 次 | - | - | 1 |
| 团队轻量版 | 59 元/月 | 200 次 | - | 1 次 | 1 |
| 团队标准版 | 99 元/月 | 1000 次 | 1 次 | 1 次 | 1 |
| 企业专业版 | 22333 元/月 | 不限额 | 2 次 | 1 次 | 2 |
| 企业定制版 | 62333 元/月 | 不限额 | 4 次 | 2 次 | 2 |

增购：深度写作 20 元/次，标书生成 30 元/次（均为后付费）。完整说明见 [计费说明（妙笔）](../../raw/_short/miaobi-billing-b440ad7a89ae27e6.md)。

### 政务公文配套工具（后付费）

商品 code：`sfm_documenttools_public_cn`，包含智能审校、套红、政务公文库三项。

| 计费项 | 价格 |
| --- | --- |
| 文本审校 | 0.05 元/千字/次 |
| 图片审校 | 0.003 元/次 |
| 视频审校 | 0.003 元/张（按时长与抽帧频率自动抽关键帧，按实际审核图片数计费） |
| 事实性审校 | 0.042 元/次 |
| 政务公文库 | 0.5 元/次（按接口及页面请求次数，含首页 feed 流加载） |
| 国标套红 | 0.5 元/次（成功套红才计费） |
| 定制套红模板 | 8640 元/套 |

政务公文库覆盖中央级、国家级、省市级 3000+ 组织官网，每月更新一次、每次新增 10~15 万篇，重大事件期间可达 T+7。国标套红覆盖 15 种法定公文模板。

### PPT 生成（独立开通）

| 版本 | 价格 | 配额 |
| --- | --- | --- |
| 体验版 | 0 元 / 21 天 | 20 次 |
| 团队轻量版 | 15 元/月 | 10 次 |
| 团队标准版 | 100 元/月 | 100 次 |
| 企业专业版 | 1000 元/月 | 1110 次 |
| 企业定制版 | 5000 元/月 | 6250 次 |

增购 1 元/次；客户自有模板导入 6000 元/套（购买企业定制版全年服务可免费享一次导入）。**额度消耗时点**：生成大纲不计费，点击「基于大纲生成 PPT」才产生一次消耗。PPT 生成可搭配妙笔 SaaS 与 PaaS 使用，也支持通过 API 对接客户已建成的 RAG 知识库。

> **注意**：体验版配额（20 次）高于团队轻量版（10 次），属于试用策略而非阶梯定价，评估用量时不要按版本序推断配额单调递增。

### 妙策自定义数据源 API（按 Token 后付费）

- 全妙-Plus：0.002 元/千 Token
- 全妙-Max：0.06 元/千 Token

按接口调用模型的输入 + 输出总 Token 计费，仅开通不收费。开通入口商品 code：`sfm_quanmiaoAPI_public_cn`。

### 视频混剪（后付费）

按上传的视频源素材时长计费：视频混剪 0.5 元/分钟（默认 2 并发），扩并发 0.1 元/分钟。接口为 `AsyncCreateClipsTimeLine`（异步创建剪辑时间线）。

## Prompt 编写建议

官方推荐按五级递进构造 prompt：确定文章类型 → 确定文章主题 → 确定必要提示词 → 确定反向要求（不写什么）→ 确定立场。示例见 [常见FAQ](../../raw/_short/faq-for-using-quanmiao-series-products-4b77482a4997b383.md)。

选型建议：

- 已有明确大纲框架、或需要逐章可控生成 → 用**分步骤写作**。
- 追求速度、主题清晰 → 用**直接写作**。
- 需要指定角色/技能/约束、或文体不在预置列表中 → 用**高级模式**。
- 已有外部素材（链接、纯文本）→ 优先手动添加**自定义素材**，模型会给予更高参考权重（但并非 1

## 来源文档

- [更新公告](../../raw/_short/update-announcement-8f2c2e996e8ff147.md) · [官网](https://help.aliyun.com/zh/model-studio/update-announcement)
- [妙笔、妙策和审校](../../raw/application-user-guide/agent-development/application-gallery/quanmiao-solution-products/miaobi-miaoce-shenjiao.md) · [官网](https://help.aliyun.com/zh/model-studio/miaobi-miaoce-shenjiao)
- [功能更新](../../raw/_short/miaobi-and-miaoce-function-update-23a520d48406da3d.md) · [官网](https://help.aliyun.com/zh/model-studio/miaobi-and-miaoce-function-update)
- [2025年2月26日更新-妙笔](../../raw/_short/february-26-2025-update-miaobi-94c6559214db2e22.md) · [官网](https://help.aliyun.com/zh/model-studio/february-26-2025-update-miaobi)
- [2024年3月11更新-AI全妙系列 V2.2.2](../../raw/_short/update-2024-03-11-ai-quanmiao-v2-2-e6d559d8d9d16df8.md) · [官网](https://help.aliyun.com/zh/model-studio/update-2024-03-11-ai-quanmiao-v2-2)
- [2025年1月24日更新-全妙解决方案类产品](../../raw/_short/2025-1-24-function-update-announcement-quanmiao--7545f3acd6e09810.md) · [官网](https://help.aliyun.com/zh/model-studio/2025-1-24-function-update-announcement-quanmiao-saas)
- [2024年2月28更新-AI全妙系列 V2.2](../../raw/_short/update-2024-02-28-ai-quanmiao-v2-3ca1e48a72ba42c5.md) · [官网](https://help.aliyun.com/zh/model-studio/update-2024-02-28-ai-quanmiao-v2)
- [2024年3月1更新-AI全妙系列 V2.2.1](../../raw/_short/update-2024-03-01-ai-quanmiao-v2-2-13b6958c10069ace.md) · [官网](https://help.aliyun.com/zh/model-studio/update-2024-03-01-ai-quanmiao-v2-2)
- [2023年12月19更新-AI妙笔V2.1](../../raw/_short/update-2023-12-19-amb-v2-035a588635c05291.md) · [官网](https://help.aliyun.com/zh/model-studio/update-2023-12-19-amb-v2)
- [计费说明（妙笔）](../../raw/_short/miaobi-billing-b440ad7a89ae27e6.md) · [官网](https://help.aliyun.com/zh/model-studio/miaobi-billing)
- [计费说明（政务公文配套工具）](../../raw/_short/government-document-tool-billing-1afe368b6341784c.md) · [官网](https://help.aliyun.com/zh/model-studio/government-document-tool-billing)
- [计费说明（PPT生成）](../../raw/_short/ppt-generation-billing-8b613b9db93c8881.md) · [官网](https://help.aliyun.com/zh/model-studio/ppt-generation-billing)
- [计费说明（妙策-自定义数据源）](../../raw/_short/billing-document-miaoce-custom-data-source-11fc07e66a1ed255.md) · [官网](https://help.aliyun.com/zh/model-studio/billing-document-miaoce-custom-data-source)
- [计费说明（视频混剪）](../../raw/_short/billing-description-video-mixing-1b92f33a19b84795.md) · [官网](https://help.aliyun.com/zh/model-studio/billing-description-video-mixing)
- [使用指南](../../raw/_short/usage-guide-028e5a8f538cb42e.md) · [官网](https://help.aliyun.com/zh/model-studio/usage-guide)
- [AI妙笔](../../raw/_short/amb-9237b6b96c78a546.md) · [官网](https://help.aliyun.com/zh/model-studio/amb)
- [妙笔首页概览](../../raw/_short/amb-homepage-overview-e53091d95840d185.md) · [官网](https://help.aliyun.com/zh/model-studio/amb-homepage-overview)
- [妙笔-分布生成创作文章](../../raw/_short/step-by-step-generation-42b9bf50c39e61a8.md) · [官网](https://help.aliyun.com/zh/model-studio/step-by-step-generation)
- [功能界面](../../raw/_short/function-interface-41685fac48de2ed7.md) · [官网](https://help.aliyun.com/zh/model-studio/function-interface)
- [直接生成](../../raw/_short/direct-generation-60dffd164a852bf3.md) · [官网](https://help.aliyun.com/zh/model-studio/direct-generation)
- [AI妙笔产品概述](../../raw/_short/product-overview-for-amb-d954dba7c17c8d7a.md) · [官网](https://help.aliyun.com/zh/model-studio/product-overview-for-amb)
- [搜索素材](../../raw/_short/search-materials-493a0e3d8654901a.md) · [官网](https://help.aliyun.com/zh/model-studio/search-materials)
- [智能配图](../../raw/_short/smart-image-generation-e8f9f60ebe3d0d48.md) · [官网](https://help.aliyun.com/zh/model-studio/smart-image-generation)
- [AI工具箱](../../raw/_short/ai-toolbox-c0542f5b254db330.md) · [官网](https://help.aliyun.com/zh/model-studio/ai-toolbox)
- [系统配置](../../raw/_short/system-configuration-c4d9fbc6cd2e0eed.md) · [官网](https://help.aliyun.com/zh/model-studio/system-configuration)
- [素材库](../../raw/_short/material-library-383c0457cc469650.md) · [官网](https://help.aliyun.com/zh/model-studio/material-library)
- [文章风格和格式学习](../../raw/_short/style-imitation-4baf049588b3ffb1.md) · [官网](https://help.aliyun.com/zh/model-studio/style-imitation)
- [智能审校](../../raw/_short/article-review-d38d3dc065a44b05.md) · [官网](https://help.aliyun.com/zh/model-studio/article-review)
- [AI妙策](../../raw/_short/ai-miaoce-405655cca16e9a90.md) · [官网](https://help.aliyun.com/zh/model-studio/ai-miaoce)
- [深度写作](../../raw/_short/deep-writing-f7636424a84693c8.md) · [官网](https://help.aliyun.com/zh/model-studio/deep-writing)
- [文本写作指导](../../raw/_short/document-writing-best-practices-3f5ef6f1315ceee2.md) · [官网](https://help.aliyun.com/zh/model-studio/document-writing-best-practices)
- [传媒类文体写作指导](../../raw/_short/media-style-writing-best-practices-7e112ab63944ccdb.md) · [官网](https://help.aliyun.com/zh/model-studio/media-style-writing-best-practices)
- [快速写一篇传媒稿（prompt一步式撰写）](../../raw/_short/quick-media-writing-prompt-a98bf7879e720748.md) · [官网](https://help.aliyun.com/zh/model-studio/quick-media-writing-prompt)
- [没有思路，要谋篇布局](../../raw/_short/use-amb-to-help-writing-4c75295ae72aa032.md) · [官网](https://help.aliyun.com/zh/model-studio/use-amb-to-help-writing)
- [用已有文章，生成标题摘要等](../../raw/_short/generate-titles-summaries-media-text-922c746830f79a68.md) · [官网](https://help.aliyun.com/zh/model-studio/generate-titles-summaries-media-text)
- [快速写一篇政务稿（prompt一步式撰写）](../../raw/_short/quick-gov-writing-prompt-81f85817a5d40aa6.md) · [官网](https://help.aliyun.com/zh/model-studio/quick-gov-writing-prompt)
- [政务公文写作指导](../../raw/_short/government-document-writing-best-practices-01ee1fe06c61cf15.md) · [官网](https://help.aliyun.com/zh/model-studio/government-document-writing-best-practices)
- [分步式撰写政务稿（精准控制章节内容）](../../raw/_short/step-by-step-gov-writing-240432db332f288d.md) · [官网](https://help.aliyun.com/zh/model-studio/step-by-step-gov-writing)
- [用已有文章，生成标题摘要等](../../raw/_short/generate-titles-summaries-gov-text-cc218a0f47bffce9.md) · [官网](https://help.aliyun.com/zh/model-studio/generate-titles-summaries-gov-text)
- [常见FAQ](../../raw/_short/faq-for-using-quanmiao-series-products-4b77482a4997b383.md) · [官网](https://help.aliyun.com/zh/model-studio/faq-for-using-quanmiao-series-products)


