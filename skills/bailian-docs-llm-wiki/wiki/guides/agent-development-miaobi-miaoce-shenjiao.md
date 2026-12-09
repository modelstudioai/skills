# agent development miaobi miaoce shenjiao

妙笔、妙策和审校是阿里云百炼平台全妙解决方案系列中的三款核心产品，分别面向 AI 辅助文本创作、热点选题策划和内容审核校对场景。它们基于通义千问系列大模型，为传媒、政务、营销等行业提供从选题到写作再到审校的端到端内容生产工作流。本文汇总各产品的功能特性、使用方式、关键参数及计费规则，供开发者快速了解和集成。

---

## 产品概览与入口

全妙系列产品通过百炼[应用广场](https://bailian.console.aliyun.com/?tab=app#/app-market/all)进入，主要包含以下模块：

| 产品 | 定位 | 控制台入口 |
|------|------|-----------|
| **AI 妙笔** | 行业化文本创作（含深度写作、标书生成） | [妙笔控制台](https://aimiaobi.console.aliyun.com/?product_code=g_broadscope_media&from=bailian#/home) |
| **AI 妙策** | 热点话题分析与选题策划 | 妙笔内集成 |
| **智能审校** | 文稿内容质量、安全合规、事实性审核 | 妙笔 > 内容理解 Agent > 智能审校 |
| **PPT 生成** | 基于文章联动生成 PPT | 独立开通 |
| **视频混剪** | 基于口播脚本和素材批量混剪视频 | API 调用 |

详细的产品目录结构参见 [妙笔、妙策和审校](../../raw/application-user-guide/agent-development/application-gallery/quanmiao-solution-products/miaobi-miaoce-shenjiao.md)。

---

## AI 妙笔：写作功能与文体支持

### 写作场景与文体分类

根据 [2025年2月26日更新-妙笔](../../raw/_short/february-26-2025-update-miaobi-94c6559214db2e22.md)，妙笔已将文体重新整合为五大类别：

- **传媒类**：新闻评论、新闻报道、通用文体
- **法定公文类**：国务院规定的 15 种法定公文（报告、通告、通报、请示、决定、函、决议、公告、公报、命令、批复、议案、意见、纪要、通知）
- **事务公文类**：公示、工作汇报、调研报告、意见建议、演讲稿、接待方案、项目书、征求意见、政府意见信、日周月报、学习心得、通用文体
- **营销类**：广告词生成、小红书笔记、商品测评文案、朋友圈文案、微信公众号文案、营销宣传文案、视频分镜脚本、通用文体
- **自定义**：用户可自行创建和管理个性化写作文体

> **注意**：早期文档（如 [妙笔首页概览](../../raw/_short/amb-homepage-overview-e53091d95840d185.md)）将文体分为"传媒、公文、营销、办公、自定义"五类。2025年2月更新后，原"公文类"和"办公类"已合并重组为"法定公文类"和"事务公文类"，请以最新分类为准。

### 三种写作方式

每种文体最多支持三种写作方式：

| 写作方式 | 说明 | 适用范围 |
|---------|------|---------|
| **直接写作** | 输入主题后一次性生成文章，速度快 | 所有文体 |
| **分步骤写作** | 主题 → AI 大纲 → AI 摘编素材 → 生成文章，可逐步干预 | 部分文体（如新闻评论、新闻报道） |
| **高级模式** | 输入写作主题 + 结构化 [prompt](prompt.md) 指令（限 2000 字），灵活度最高 | 所有文体 |

#### 直接写作关键参数

- **写作内容或主题**（必填，上限 2000 字）
- **文体**：选择具体文体类型
- **文章篇幅**：可选字数范围，最高支持 5000 字以上长文输出
- **输出语言**：中文等
- **生成篇数**：1 / 2 / 3 篇
- **引用素材**：自动补充素材（默认开启）或自定义素材（最多 20 条）

#### 分步骤写作流程

详见 [妙笔-分布生成创作文章](../../raw/_short/step-by-step-generation-42b9bf50c39e61a8.md)：

1. **主题**：填写写作内容、选择场景和文体、添加关键词和引用素材
2. **大纲**：AI 生成大纲，支持编辑、删除、新增、重新生成；每条大纲最多关联 3 条自定义素材
3. **摘编**：AI 根据大纲生成摘编素材列表，可重新生成
4. **文章**：生成完整文章，支持采纳/弃用/换一换（直接换、扩写、缩写）/结果干预

> **注意**：2025年1月更新中，通用文体链路已优化为跳过摘编步骤以节约推理次数。分步骤写作中是否包含摘编环节取决于所选文体。

### AI 工具箱

编辑器内置的辅助工具集，包括：

- 生成标题（原生风格 / 文采风格）
- 生成摘要
- 全文续写 / 选中文本续写
- 全文改写 / 文风改写（抒情、豪放、含蓄、激动、亲切、励志等）
- 全文翻译
- 抽取关键词
- 一键润色
- 文章审核
- 用户评论预测
- 格式排版

### 智能配图

输入内容描述后可生成配图，支持以下参数：

- **图片风格**：默认、水彩、油画、中国画、扁平插画、二次元、素描、3D 卡通
- **比例**：1:1、16:9、9:16
- 每次生成 4 张候选图片

### 文章风格和格式学习（以稿写稿）

零代码训练自定义文体的能力：

1. 上传参考文章（至少 1 篇，总字数 ≤ 50000 字）
2. AI 分析文章风格，生成文体模型
3. 采纳并命名文体后，可在后续写作中选用该文体

**限制**：冷门、制式、强格式的表格类型文章不可学习模仿。

### 搜索素材与素材库

- **搜索素材**：集成夸克通用搜索引擎，搜索结果可加入素材库供写作引用
- **素材库**：分为公共素材库（同技能组共享）和我的素材库（个人私有），支持本地上传、外部链接添加、纯文本粘贴

### 系统配置

- **干预规则**：支持关键词干预、意图干预、网页链接干预，可设置定向回复和生效时间
- **写作信源**：可配置夸克搜索、央视网、新华网、人民网等数据源的采信权重，各数据源采信总和不超过 50

---

## 深度写作

基于 multi-agent 框架的 deep research 类型功能，适用于研究报告、监控日报、市场分析等复杂长文场景。

### 子 Agent 架构

| Agent | 职责 | 是否必选 |
|-------|------|---------|
| 项目经理 | 任务规划与拆解，检查阶段性成果 | ✅ 必选 |
| 数据收集员 | 互联网搜索、资料阅读与信息整理 | ✅ 必选 |
| 报告撰写师 | 撰写文档，形成行文清晰的输出 | ✅ 必选 |
| 数据分析员 | 数据分析与图表绘制 | ❌ 可选 |

### 关键配置

- **上传素材**：参考文档最多 10 个（txt/doc/pdf，单文件 ≤ 10MB）；数据表最多 3 个（csv/xlsx，单文件 ≤ 10MB）
- **写作信源**：互联网搜索（可限定权威数据源）、本地文档、API 引入数据源、OSS 对接
- **方法论**：官方提供案头调研报告、市场分析报告、消费者洞察报告、纪录片脚本等模板

详见 [深度写作](../../raw/_short/deep-writing-f7636424a84693c8.md)。

---

## AI 妙策：选题策划

### 话题分析四维度

| 维度 | 说明 |
|------|------|
| 网友视角 | 聚合新闻下的网友观点，统计前 80% 的态度分布 |
| 热门视角 | 当前话题下热度最高的新闻切入选题 |
| 时效视角 | 最近发表的前 10 条新闻切入选题 |
| 新颖视角 | 尚无媒体使用过的切入点 |

### 选题策划输出

基于选定视角生成策划提案，包含主题、主题摘要、段落大纲、大纲要求描述。支持：
- 导出为思维导图（Xmind）或 Word 格式
- 联动 AI 妙笔进行分步骤撰写

### 自定义数据源 API

妙策支持通过 API 接入自定义数据源进行热点话题分析，提供三个核心接口：

| 接口 | 功能 |
|------|------|
| `SubmitCustomSourceTopicAnalysis` | 提交自定义源话题选题分析任务 |
| `GetCustomSourceTopicAnalysisTask` | 获取分析任务结果 |
| `ExportCustomSourceAnalysisTask` | 导出分析任务结果 |

详见 [计费说明（妙策-自定义数据源）](../../raw/_short/billing-document-miaoce-custom-data-source-11fc07e66a1ed255.md)。

---

## 智能审校

### 审校维度

支持以下审核类型（可按需启用/关闭）：

- 内容准确性
- 格式规范问题
- 内容结构问题
- 政治性问题
- 安全合规问题
- 法律错误
- 其他专业知识错误
- 事实性审核（正确项 / 错误项，需配置信源，最多 10 个）
- 图片审核
- 自定义词库
- 规则库审核

### 配置项

- **词典**：配置关键词与建议词的对照关系，支持批量导入
- **规则库**：上传审校规则文件（xlsx/xls/doc/docx/pdf，≤ 20MB）
- **标记样式**：8 种错误级别的标记方式和颜色可自定义
- **输入格式**：支持 Word、PDF（PDF 内容为图片暂不支持）、纯文本粘贴、素材库引用

详见 [智能审校](../../raw/_short/article-review-d38d3dc065a44b05.md)。

---

## 计费说明

### 妙笔（含妙策）版本费

| 版本 | 月费 | 推理额度 | 深度写作 | 标书写作 | 并发 |
|------|------|---------|---------|---------|------|
| 体验版 | 0 元/21 天 | 200 次 | - | - | 1 |
| 团队轻量版 | 59 元/月 | 200 次 | - | 1 次 | 1 |
| 团队标准版 | 99 元/月 | 1000 次 | 1 次 | 1 次 | 1 |
| 企业专业版 | 22333 元/月 | 不限额 | 2 次 | 1 次 | 2 |
| 企业定制版 | 62333 元/月 | 不限额 | 4 次 | 2 次 | 2 |

增购：深度写作 20 元/次，标书生成 30 元/次。

### 妙策自定义数据源 API

按 Token 后付费：
- 全妙-Plus：0.002 元/千 Token
- 全妙-Max：0.06 元/千 Token

### 智能审校（政务公文配套工具）

| 功能 | 费用 |
|------|------|
| 文本审校 | 0.05 元/千字/次 |
| 图片审校 | 0.003 元/次 |
| 视频审校 | 0.003 元/张（按抽帧数量） |
| 事实性审校 | 0.042 元/次 |
| 国标套红 | 0.5 元/次 |
| 政务公文库 | 0.5 元/次 |

### PPT 生成

独立开通，版本费从 15 元/月（团队轻量版，10 次）到 5000 元/月（企业定制版，6250 次）。增购 1 元/次。

### 视频混剪

按上传视频源素材时长计费：0.5 元/分钟（默认 2 并发），扩并发 0.1 元/分钟。

---

## Prompt 编写建议

根据 [常见FAQ](../../raw/_short/faq-for-using-quanmiao-series-products-4b77482a4997b383.md)，建议按以下层级递进构建 [prompt](prompt.md)：

1. **确定文章类型**：如"新闻写作"
2. **确定文章主题**：如"中美关系的新闻写作"
3. **确定必要提示词**：补充关键事实和数据
4. **确定反向要求**：明确不写的内容
5. **确定立场**：如有立场倾向需明确说明

**何时用分步骤写作**：已有大纲框架、需要精准控制各章节内容时优先使用。

**何时自行引用素材**：已有外部素材来源时优先手动添加，系统会给予更高参考权重（但并非 100% 采纳）。

---

## 限制与注意事项

- 直接写作主题输入上限 **2000 字**
- 高级模式 [prompt](prompt.md) 指令上限 **2000 字**
- 自定义素材最多 **20 条**（分步写作大纲阶段每条大纲最多 3 条）
- 文章风格学习上传素材总字数 ≤ **50000 字**
- 深度写作参考文档最多 **10 个**，单文件 ≤ **10MB**
- 写作信源采信总和不超过 **50**
- 智能审校事实性审核信源最多 **10 个**
- 智能审校规则库文件 ≤ **20MB**
- PDF 内容为纯图片时智能审校暂不支持
- 长文写作最高支持 **5000 字以上**输出

> **注意**：部分早期文档中提到的"办公写作"分类已在 2025 年 2 月更新中被合并至"事务公文类"。如需了解完整的版本演进历史，请参阅 [功能更新](../../raw/_short/miaobi-and-miaoce-function-update-23a520d48406da3d.md) 公告列表。

## 来源文档

- [更新公告](../../raw/_short/update-announcement-8f2c2e996e8ff147.md) · [官网](https://help.aliyun.com/zh/model-studio/update-announcement)
- [功能更新](../../raw/_short/miaobi-and-miaoce-function-update-23a520d48406da3d.md) · [官网](https://help.aliyun.com/zh/model-studio/miaobi-and-miaoce-function-update)
- [2025年1月24日更新-全妙解决方案类产品](../../raw/_short/2025-1-24-function-update-announcement-quanmiao--7545f3acd6e09810.md) · [官网](https://help.aliyun.com/zh/model-studio/2025-1-24-function-update-announcement-quanmiao-saas)
- [妙笔、妙策和审校](../../raw/application-user-guide/agent-development/application-gallery/quanmiao-solution-products/miaobi-miaoce-shenjiao.md) · [官网](https://help.aliyun.com/zh/model-studio/miaobi-miaoce-shenjiao)
- [2024年3月11更新-AI全妙系列 V2.2.2](../../raw/_short/update-2024-03-11-ai-quanmiao-v2-2-e6d559d8d9d16df8.md) · [官网](https://help.aliyun.com/zh/model-studio/update-2024-03-11-ai-quanmiao-v2-2)
- [2024年2月28更新-AI全妙系列 V2.2](../../raw/_short/update-2024-02-28-ai-quanmiao-v2-3ca1e48a72ba42c5.md) · [官网](https://help.aliyun.com/zh/model-studio/update-2024-02-28-ai-quanmiao-v2)
- [2024年3月1更新-AI全妙系列 V2.2.1](../../raw/_short/update-2024-03-01-ai-quanmiao-v2-2-13b6958c10069ace.md) · [官网](https://help.aliyun.com/zh/model-studio/update-2024-03-01-ai-quanmiao-v2-2)
- [计费说明（PPT生成）](../../raw/_short/ppt-generation-billing-8b613b9db93c8881.md) · [官网](https://help.aliyun.com/zh/model-studio/ppt-generation-billing)
- [计费说明（妙策-自定义数据源）](../../raw/_short/billing-document-miaoce-custom-data-source-11fc07e66a1ed255.md) · [官网](https://help.aliyun.com/zh/model-studio/billing-document-miaoce-custom-data-source)
- [计费说明（视频混剪）](../../raw/_short/billing-description-video-mixing-1b92f33a19b84795.md) · [官网](https://help.aliyun.com/zh/model-studio/billing-description-video-mixing)
- [使用指南](../../raw/_short/usage-guide-028e5a8f538cb42e.md) · [官网](https://help.aliyun.com/zh/model-studio/usage-guide)
- [AI妙笔](../../raw/_short/amb-9237b6b96c78a546.md) · [官网](https://help.aliyun.com/zh/model-studio/amb)
- [AI妙笔产品概述](../../raw/_short/product-overview-for-amb-d954dba7c17c8d7a.md) · [官网](https://help.aliyun.com/zh/model-studio/product-overview-for-amb)
- [妙笔首页概览](../../raw/_short/amb-homepage-overview-e53091d95840d185.md) · [官网](https://help.aliyun.com/zh/model-studio/amb-homepage-overview)
- [功能界面](../../raw/_short/function-interface-41685fac48de2ed7.md) · [官网](https://help.aliyun.com/zh/model-studio/function-interface)
- [妙笔-分布生成创作文章](../../raw/_short/step-by-step-generation-42b9bf50c39e61a8.md) · [官网](https://help.aliyun.com/zh/model-studio/step-by-step-generation)
- [直接生成](../../raw/_short/direct-generation-60dffd164a852bf3.md) · [官网](https://help.aliyun.com/zh/model-studio/direct-generation)
- [计费说明（政务公文配套工具）](../../raw/_short/government-document-tool-billing-1afe368b6341784c.md) · [官网](https://help.aliyun.com/zh/model-studio/government-document-tool-billing)
- [智能配图](../../raw/_short/smart-image-generation-e8f9f60ebe3d0d48.md) · [官网](https://help.aliyun.com/zh/model-studio/smart-image-generation)
- [计费说明（妙笔）](../../raw/_short/miaobi-billing-b440ad7a89ae27e6.md) · [官网](https://help.aliyun.com/zh/model-studio/miaobi-billing)
- [搜索素材](../../raw/_short/search-materials-493a0e3d8654901a.md) · [官网](https://help.aliyun.com/zh/model-studio/search-materials)
- [素材库](../../raw/_short/material-library-383c0457cc469650.md) · [官网](https://help.aliyun.com/zh/model-studio/material-library)
- [AI工具箱](../../raw/_short/ai-toolbox-c0542f5b254db330.md) · [官网](https://help.aliyun.com/zh/model-studio/ai-toolbox)
- [系统配置](../../raw/_short/system-configuration-c4d9fbc6cd2e0eed.md) · [官网](https://help.aliyun.com/zh/model-studio/system-configuration)
- [文章风格和格式学习](../../raw/_short/style-imitation-4baf049588b3ffb1.md) · [官网](https://help.aliyun.com/zh/model-studio/style-imitation)
- [AI妙策](../../raw/_short/ai-miaoce-405655cca16e9a90.md) · [官网](https://help.aliyun.com/zh/model-studio/ai-miaoce)
- [深度写作](../../raw/_short/deep-writing-f7636424a84693c8.md) · [官网](https://help.aliyun.com/zh/model-studio/deep-writing)
- [智能审校](../../raw/_short/article-review-d38d3dc065a44b05.md) · [官网](https://help.aliyun.com/zh/model-studio/article-review)
- [快速写一篇传媒稿（prompt一步式撰写）](../../raw/_short/quick-media-writing-prompt-a98bf7879e720748.md) · [官网](https://help.aliyun.com/zh/model-studio/quick-media-writing-prompt)
- [文本写作指导](../../raw/_short/document-writing-best-practices-3f5ef6f1315ceee2.md) · [官网](https://help.aliyun.com/zh/model-studio/document-writing-best-practices)
- [传媒类文体写作指导](../../raw/_short/media-style-writing-best-practices-7e112ab63944ccdb.md) · [官网](https://help.aliyun.com/zh/model-studio/media-style-writing-best-practices)
- [没有思路，要谋篇布局](../../raw/_short/use-amb-to-help-writing-4c75295ae72aa032.md) · [官网](https://help.aliyun.com/zh/model-studio/use-amb-to-help-writing)
- [政务公文写作指导](../../raw/_short/government-document-writing-best-practices-01ee1fe06c61cf15.md) · [官网](https://help.aliyun.com/zh/model-studio/government-document-writing-best-practices)
- [快速写一篇政务稿（prompt一步式撰写）](../../raw/_short/quick-gov-writing-prompt-81f85817a5d40aa6.md) · [官网](https://help.aliyun.com/zh/model-studio/quick-gov-writing-prompt)
- [用已有文章，生成标题摘要等](../../raw/_short/generate-titles-summaries-media-text-922c746830f79a68.md) · [官网](https://help.aliyun.com/zh/model-studio/generate-titles-summaries-media-text)
- [分步式撰写政务稿（精准控制章节内容）](../../raw/_short/step-by-step-gov-writing-240432db332f288d.md) · [官网](https://help.aliyun.com/zh/model-studio/step-by-step-gov-writing)
- [常见FAQ](../../raw/_short/faq-for-using-quanmiao-series-products-4b77482a4997b383.md) · [官网](https://help.aliyun.com/zh/model-studio/faq-for-using-quanmiao-series-products)
- [用已有文章，生成标题摘要等](../../raw/_short/generate-titles-summaries-gov-text-cc218a0f47bffce9.md) · [官网](https://help.aliyun.com/zh/model-studio/generate-titles-summaries-gov-text)
- [2025年2月26日更新-妙笔](../../raw/_short/february-26-2025-update-miaobi-94c6559214db2e22.md) · [官网](https://help.aliyun.com/zh/model-studio/february-26-2025-update-miaobi)
- [2023年12月19更新-AI妙笔V2.1](../../raw/_short/update-2023-12-19-amb-v2-035a588635c05291.md) · [官网](https://help.aliyun.com/zh/model-studio/update-2023-12-19-amb-v2)


