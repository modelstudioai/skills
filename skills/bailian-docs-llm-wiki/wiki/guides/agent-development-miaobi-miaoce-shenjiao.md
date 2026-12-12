# agent development miaobi miaoce shenjiao

全妙系列（妙笔 / 妙策 / 智能审校 / 深度写作）是百炼应用广场中面向传媒、政务、营销等垂直行业的内容创作类 Agent 产品，以行业化写作模型 + 素材检索 + 多智能体编排为核心能力。开发者既可以直接使用 SaaS 控制台完成选题、写作、审校、成片链路，也可以通过 OpenAPI 接入自定义数据源、视频混剪等能力，将全妙能力嵌入自有业务系统。本文汇总各模块的功能边界、关键参数、接入方式与计费/限制，详见 [妙笔、妙策和审校](../../raw/application-user-guide/agent-development/application-gallery/quanmiao-solution-products/miaobi-miaoce-shenjiao.md)。

## 一、模块与能力矩阵

| 模块 | 定位 | 入口 | 主要输出 |
| --- | --- | --- | --- |
| AI 妙笔 | 行业化文本创作（多模态辅助） | 妙笔控制台首页 | 文章、标题/摘要、配图 |
| AI 妙策 | 热点话题分析与选题策划 | 妙笔内选题入口 | 切入点分析、策划提案（文本 / Xmind / Word） |
| 智能审校 | 内容质量与合规审查 | 内容理解 Agent > 智能审校 | 分级标注的审校结果 |
| 深度写作 | multi-agent deep research | 内容创作 Agent > 深度写作 | 研究报告、监控日报、专题片脚本 |
| 配套能力 | 套红、政务公文库、PPT 生成、视频混剪（一键成片） | 独立开通 | 国标公文、PPT、成片视频 |

产品入口：百炼[应用广场](https://bailian.console.aliyun.com/?tab=app#/app-market/all) → **全妙-妙策、妙搜、妙笔、妙读** → 妙笔；或直接访问 `aimiaobi.console.aliyun.com`。

## 二、妙笔：写作方式与关键参数

### 2.1 三种写作方式

依据 [2025年2月26日更新-妙笔](../../raw/_short/february-26-2025-update-miaobi-94c6559214db2e22.md)：

- **直接写作**：全文体支持。填写主题 → 选择文体/篇幅/语言/篇数 → 一次性生成，速度快但细节可控性弱。
- **分步骤写作**：`主题 → 大纲 → 摘编 → 文章` 四步，每步可编辑、删除、新增、重新生成，并可为大纲条目绑定素材，适合已有大纲框架或要求可控生成的场景。
- **高级模式**：全文体支持。以「主题 + prompt」写作，prompt 支持 `##角色 / ##技能 / ##限制` 结构化写法，可开启互联网搜索补素材、挂载自定义素材、限制篇幅。

> **注意**：分步骤写作的覆盖范围在各文档中不一致。2025-02-26 更新公告称仅传媒类的新闻评论、新闻报道支持分步骤写作，而 [分步式撰写政务稿（精准控制章节内容）](../../raw/_short/step-by-step-gov-writing-240432db332f288d.md) 等最佳实践仍描述公文类的分步流程。以控制台实际弹出的「选择写作方式」对话框为准。

> **注意**：文体分类存在新旧两套口径。[妙笔首页概览](../../raw/_short/amb-homepage-overview-e53091d95840d185.md) 与 2024/2025-01 公告使用「传媒 / 公文 / 营销 / 办公 / 自定义」；2025-02-26 全量升级后改为「传媒 / 法定公文 / 事务公文 / 营销 / 自定义」，原办公类文体并入事务公文。集成时不要硬编码旧分类名。

### 2.2 参数与上限速查

| 参数 | 取值 / 上限 |
| --- | --- |
| 写作内容或主题 | 必填，≤ 2000 字 |
| 高级模式其他指令（prompt） | ≤ 2000 字 |
| 自定义素材（整体） | 最多 20 条 |
| 自定义素材（单条大纲） | 最多 3 条 |
| 文章篇幅 | 下拉选择，最长支持 5000 字以上长文 |
| 生成文章篇数 | 1 / 2 / 3 篇 |
| 输出语言 | 中文等，下拉选择 |
| 智能配图 | 8 种风格（默认/水彩/油画/中国画/扁平插画/二次元/素描/3D卡通），比例 1:1、16:9、9:16，单次返回 4 张 |
| 风格学习语料 | ≥ 1 篇，总字数 ≤ 50000 字 |
| 公文模板字段 | 标题/缘由/事项 ≤1000 字，公示时间/主送机关 ≤200 字，结语/发文机关 ≤500 字 |

### 2.3 编辑期能力（AI 工具箱）

生成标题（原生/文采两种风格）、生成摘要、全文续写、全文改写、全文翻译、抽取关键词、一键润色、文风改写（抒情/豪放/含蓄/激动/亲切/励志等）、文章审核（事实性、重复性）、用户评论预测、格式排版。选中文本后的浮窗支持局部标题/摘要/续写/扩写/缩写/翻译/智能配图。生成结果底部会展示与参考资料的**相似比**，可作为原创性参考指标。

### 2.4 风格与格式学习（以稿写稿）

零代码训练自定义文体：上传本地素材或从素材库添加 → 开始分析（可终止/重新生成/手动调整）→ 采纳并命名文体 → 使用文体创作。冷门、制式、强格式的表格类文章不可学习模仿，详见 [文章风格和格式学习](../../raw/_short/style-imitation-4baf049588b3ffb1.md)。

## 三、素材、信源与干预配置

- **素材库**：分公共素材库（同技能组共享）与我的素材库；新增方式包括本地上传、外部链接、粘贴纯文本。
- **搜索素材**：集成夸克通用搜索，结果可一键加入素材库并在写作时作为自定义素材引用。
- **写作信源**：在系统配置中设置各信源的「最大采信数量」（权重），夸克通用搜索默认 20，**所有信源采信总和不超过 50**，不需要的信源填 0。信源渠道取决于所提供的检索 API。
- **干预规则**：支持关键词干预（作用于写作提示词、写作结果、搜索词、搜索结果）、意图干预（相似话术，作用于提示词与搜索词）、网页链接干预（过滤参考文章与搜索来源）；可配置定向回复内容与生效时间（永久或指定区间）。

配置细节见 [系统配置](../../raw/_short/system-configuration-c4d9fbc6cd2e0eed.md)。

> **注意**：自定义素材并非强制采信。FAQ 明确说明「系统会有一定机率参考其数据」，仅权重较高；对事实性要求严格的场景应配合审校与信源限定，不要假设素材内容必然出现在成文中。

## 四、妙策：选题分析与策划

聚合热点话题榜与平台话题榜，提供四个切入点维度：

- **网页（网友）视角**：聚合选题下新闻的网友观点，列出占比前 80% 的态度；
- **热门视角**：当前话题下热度最高的多条新闻切入点；
- **时效视角**：最近发表的前 10 条新闻切入点；
- **新颖视角**：尚无媒体使用过的切入点。

基于所选视角生成策划提案（主题、主题摘要、段落大纲、大纲要求描述），支持思维导图 / Word 下载，并可联动妙笔分步骤写作。

**API 接入（自定义数据源）**：按 Token 后付费，仅开通不收费。

| 接口 | 用途 |
| --- | --- |
| `SubmitCustomSourceTopicAnalysis` | 提交自定义源话题选题分析任务 |
| `GetCustomSourceTopicAnalysisTask` | 查询任务结果 |
| `ExportCustomSourceAnalysisTask` | 导出任务结果 |

模型规格：全妙-Plus 0.002 元/千 Token；全妙-Max 0.06 元/千 Token（输入+输出总 Token 计费）。详见 [计费说明（妙策-自定义数据源）](../../raw/_short/billing-document-miaoce-custom-data-source-11fc07e66a1ed255.md)。

## 五、智能审校

基于千问最新系列模型，入口为**内容理解 Agent > 智能审校**。支持上传 Word / PDF（**PDF 中图片形式的内容暂不支持**）、粘贴纯文本或从素材库选取。

审校设置分五部分：

1. **审校维度**：内容准确性、格式规范、内容结构、政治性问题、安全合规、法律错误、其他专业知识错误、事实性审核（正确项/错误项，需配信源）、图片审核、自定义词库、规则库审核；每个一级维度下有细分维度。
2. **标记样式**：8 类标记（一级至四级错误、词典、规则库、事实性正确/错误），可设标记背景或标记文字及颜色。
3. **词典**：关键词、建议词、审校依据、例外语境；支持新增、批量导入、下载全部、批量删除。
4. **规则库**：上传 `.xlsx/.xls/.doc/.docx/.pdf`，**单文件 ≤ 20 MB**，建议按模板 Excel 上传以获得更好效果。
5. **信源**：事实性审核参考信源，**最多 10 个**。

计费（后付费，商品 code `sfm_documenttools_public_cn`）：文本审校 0.05 元/千字/次；图片审校 0.003 元/次；视频审校 0.003 元/张（按抽帧实际图片数计费）；事实性审校 0.042 元/次。同商品还包含政务公文库（0.5 元/次请求）与套红（国标 0.5 元/次成功套红，定制模板 8640 元/套）。详见 [计费说明（政务公文配套工具）](../../raw/_short/government-document-tool-billing-1afe368b6341784c.md)。

## 六、深度写作（multi-agent）

基于开源 multi-agent 框架的 deep research 实例，入口 **内容创作 Agent > 深度写作**。

- **子 Agent**：项目经理（任务规划与阶段成果检查）、数据收集员（联网检索与资料整理）、报告撰写师（成文）为**必选且不可关闭**；数据分析员（离线/在线数据分析与图表绘制）为可选，可选择「仅图表」或「图表 + 原始数据表格」两种呈现方式。
- **素材上传**：参考文档最多 10 个（txt/doc/pdf，单文件 ≤10 MB）；数据表最多 3 个（csv/xlsx，单文件 ≤10 MB）。
- **写作信源**：默认互联网搜索，可添加指定网址并开启「限定权威数据源」开关，仅从可信站点检索；也支持本地文档、API 引入数据源、授权 OSS 对接。
- **方法论**：官方提供案头调研报告、市场分析报告、消费者洞察报告、纪录片脚本等模板。

详见 [深度写作](../../raw/_short/deep-writing-f7636424a84693c8.md)。

## 七、计费与配额

妙笔采用「版本费 + 增购服务」模式，版本内含额度（见 [计费说明（妙笔）](../../raw/_short/miaobi-billing-b440ad7a89ae27e6.md)）：

| 版本 | 价格 | 推理额度 | 深度写作 | 标书写作 | 并发 |
| --- | --- | --- | --- | --- | --- |
| 体验版 | 0 元/21 天 | 200 次 | - | - | 1 |
| 团队轻量版 | 59 元/月 | 200 次 | - | 1 次 | 1 |
| 团队标准版 | 99 元/月 | 1000 次 | 1 次 | 1 次 | 1 |
| 企业专业版 | 22333 元/月 | 不限额 | 2 次 | 1 次 | 2 |
| 企业定制版 | 62333 元/月 | 不限额 | 4 次 | 2 次 | 2 |

增购：深度写作 20 元/次，标书生成 30 元/次（后付费）。

其他独立开通项：

- **PPT 生成**（`sfm_pptgeneration_public_cn`）：体验版 0 元/21 天 20 次；轻量 15 元/月 10 次；标准 100 元/月 100 次；专业 1000 元/月 1110 次；定制 5000 元/月 6250 次。超量 1 元/次，自有模板导入 6000 元/套（定制版购满 12 个月赠 1 次导入）。**额度消耗点为「基于大纲生成 PPT」，仅生成大纲不计次**。
- **视频混剪**：按上传视频源素材时长计费，0.5 元/分钟，默认 2 并发；扩并发 0.1 元/分钟。接口 `AsyncCreateClipsTimeline`。

> **注意**：SaaS 与 API 计费口径不同——妙笔 SaaS 按「推理次数」计配额，妙策自定义数据源 API 按 Token 后付费，视频混剪按素材时长计费。做成本估算时不要混用单位。

> **注意**：PPT 体验版配额（20 次）高于团队轻量版（10 次），属文档中的既有数值，实际以购买页为准。

## 八、使用方式建议（面向集成方）

1. **纯 SaaS 场景**：控制台完成「妙策选题 → 妙笔写作 → 智能审校 → 套红/PPT/一键成片」链路，无需开发。
2. **数据接入场景**：已有 RAG（切片、向量化、检索）能力时，通过 API 引入自有数据源；否则建议先开通妙搜完成存储与索引构建。
3. **任务型 API 场景**：妙策自定义数据源与视频混剪均为**异步任务**模式（提交 → 查询 → 导出），需自行实现轮询与超时重试。
4. **Prompt 组织**：按「文章类型 → 主题 → 必要提示词 → 反向要求（不写什么）→ 立场」逐级补全；已有大纲或要求可控生成时优先分步写作；已有外部素材时优先手动引用。参考 [常见FAQ](../../raw/_short/faq-for-using-quanmiao-series-products-4b77482a4997b383.md)。

## 九、限制与注意事项

- 生成内容不保证事实正确，政务/传媒等强合规场景必须经过智能审校（含事实性审核并配置信源）后再发布。
- 公文类文体建议使用模板输入（标题、缘由、事项、主送机关、发文机关、发文时间等），以保证关键信息完整；国标套红仅覆盖 15 种法定公文。
- 强格式表格类文档不支持风格学习；PDF 中以图片承载的内容不支持审校。
- 素材、信源、规则库均有硬性数量/体积上限（见第二、五、六节），超限需拆分任务。
- 政务公文库为第三方公开公文聚合，按月更新（重大事件期间可达 T+7），按请求次数计费，**首页 feed 流加载也计次**，高频轮询会显著抬高成本。
- 免费试用额度（妙笔、政务公文配套工具）需通过官方渠道申领，配套工具试用联系钉群 166725003249。

## 来源文档

- [妙笔、妙策和审校](../../raw/application-user-guide/agent-development/application-gallery/quanmiao-solution-products/miaobi-miaoce-shenjiao.md) · [官网](https://help.aliyun.com/zh/model-studio/miaobi-miaoce-shenjiao)
- [更新公告](../../raw/_short/update-announcement-8f2c2e996e8ff147.md) · [官网](https://help.aliyun.com/zh/model-studio/update-announcement)
- [功能更新](../../raw/_short/miaobi-and-miaoce-function-update-23a520d48406da3d.md) · [官网](https://help.aliyun.com/zh/model-studio/miaobi-and-miaoce-function-update)
- [2025年2月26日更新-妙笔](../../raw/_short/february-26-2025-update-miaobi-94c6559214db2e22.md) · [官网](https://help.aliyun.com/zh/model-studio/february-26-2025-update-miaobi)
- [2025年1月24日更新-全妙解决方案类产品](../../raw/_short/2025-1-24-function-update-announcement-quanmiao--7545f3acd6e09810.md) · [官网](https://help.aliyun.com/zh/model-studio/2025-1-24-function-update-announcement-quanmiao-saas)
- [2024年3月11更新-AI全妙系列 V2.2.2](../../raw/_short/update-2024-03-11-ai-quanmiao-v2-2-e6d559d8d9d16df8.md) · [官网](https://help.aliyun.com/zh/model-studio/update-2024-03-11-ai-quanmiao-v2-2)
- [2024年2月28更新-AI全妙系列 V2.2](../../raw/_short/update-2024-02-28-ai-quanmiao-v2-3ca1e48a72ba42c5.md) · [官网](https://help.aliyun.com/zh/model-studio/update-2024-02-28-ai-quanmiao-v2)
- [2023年12月19更新-AI妙笔V2.1](../../raw/_short/update-2023-12-19-amb-v2-035a588635c05291.md) · [官网](https://help.aliyun.com/zh/model-studio/update-2023-12-19-amb-v2)
- [计费说明（妙笔）](../../raw/_short/miaobi-billing-b440ad7a89ae27e6.md) · [官网](https://help.aliyun.com/zh/model-studio/miaobi-billing)
- [计费说明（政务公文配套工具）](../../raw/_short/government-document-tool-billing-1afe368b6341784c.md) · [官网](https://help.aliyun.com/zh/model-studio/government-document-tool-billing)
- [计费说明（PPT生成）](../../raw/_short/ppt-generation-billing-8b613b9db93c8881.md) · [官网](https://help.aliyun.com/zh/model-studio/ppt-generation-billing)
- [计费说明（妙策-自定义数据源）](../../raw/_short/billing-document-miaoce-custom-data-source-11fc07e66a1ed255.md) · [官网](https://help.aliyun.com/zh/model-studio/billing-document-miaoce-custom-data-source)
- [计费说明（视频混剪）](../../raw/_short/billing-description-video-mixing-1b92f33a19b84795.md) · [官网](https://help.aliyun.com/zh/model-studio/billing-description-video-mixing)
- [使用指南](../../raw/_short/usage-guide-028e5a8f538cb42e.md) · [官网](https://help.aliyun.com/zh/model-studio/usage-guide)
- [AI妙笔](../../raw/_short/amb-9237b6b96c78a546.md) · [官网](https://help.aliyun.com/zh/model-studio/amb)
- [AI妙笔产品概述](../../raw/_short/product-overview-for-amb-d954dba7c17c8d7a.md) · [官网](https://help.aliyun.com/zh/model-studio/product-overview-for-amb)
- [功能界面](../../raw/_short/function-interface-41685fac48de2ed7.md) · [官网](https://help.aliyun.com/zh/model-studio/function-interface)
- [妙笔首页概览](../../raw/_short/amb-homepage-overview-e53091d95840d185.md) · [官网](https://help.aliyun.com/zh/model-studio/amb-homepage-overview)
- [直接生成](../../raw/_short/direct-generation-60dffd164a852bf3.md) · [官网](https://help.aliyun.com/zh/model-studio/direct-generation)
- [妙笔-分布生成创作文章](../../raw/_short/step-by-step-generation-42b9bf50c39e61a8.md) · [官网](https://help.aliyun.com/zh/model-studio/step-by-step-generation)
- [智能配图](../../raw/_short/smart-image-generation-e8f9f60ebe3d0d48.md) · [官网](https://help.aliyun.com/zh/model-studio/smart-image-generation)
- [AI工具箱](../../raw/_short/ai-toolbox-c0542f5b254db330.md) · [官网](https://help.aliyun.com/zh/model-studio/ai-toolbox)
- [搜索素材](../../raw/_short/search-materials-493a0e3d8654901a.md) · [官网](https://help.aliyun.com/zh/model-studio/search-materials)
- [素材库](../../raw/_short/material-library-383c0457cc469650.md) · [官网](https://help.aliyun.com/zh/model-studio/material-library)
- [2024年3月1更新-AI全妙系列 V2.2.1](../../raw/_short/update-2024-03-01-ai-quanmiao-v2-2-13b6958c10069ace.md) · [官网](https://help.aliyun.com/zh/model-studio/update-2024-03-01-ai-quanmiao-v2-2)
- [文章风格和格式学习](../../raw/_short/style-imitation-4baf049588b3ffb1.md) · [官网](https://help.aliyun.com/zh/model-studio/style-imitation)
- [系统配置](../../raw/_short/system-configuration-c4d9fbc6cd2e0eed.md) · [官网](https://help.aliyun.com/zh/model-studio/system-configuration)
- [AI妙策](../../raw/_short/ai-miaoce-405655cca16e9a90.md) · [官网](https://help.aliyun.com/zh/model-studio/ai-miaoce)
- [深度写作](../../raw/_short/deep-writing-f7636424a84693c8.md) · [官网](https://help.aliyun.com/zh/model-studio/deep-writing)
- [智能审校](../../raw/_short/article-review-d38d3dc065a44b05.md) · [官网](https://help.aliyun.com/zh/model-studio/article-review)
- [文本写作指导](../../raw/_short/document-writing-best-practices-3f5ef6f1315ceee2.md) · [官网](https://help.aliyun.com/zh/model-studio/document-writing-best-practices)
- [传媒类文体写作指导](../../raw/_short/media-style-writing-best-practices-7e112ab63944ccdb.md) · [官网](https://help.aliyun.com/zh/model-studio/media-style-writing-best-practices)
- [没有思路，要谋篇布局](../../raw/_short/use-amb-to-help-writing-4c75295ae72aa032.md) · [官网](https://help.aliyun.com/zh/model-studio/use-amb-to-help-writing)
- [用已有文章，生成标题摘要等](../../raw/_short/generate-titles-summaries-media-text-922c746830f79a68.md) · [官网](https://help.aliyun.com/zh/model-studio/generate-titles-summaries-media-text)
- [政务公文写作指导](../../raw/_short/government-document-writing-best-practices-01ee1fe06c61cf15.md) · [官网](https://help.aliyun.com/zh/model-studio/government-document-writing-best-practices)
- [快速写一篇传媒稿（prompt一步式撰写）](../../raw/_short/quick-media-writing-prompt-a98bf7879e720748.md) · [官网](https://help.aliyun.com/zh/model-studio/quick-media-writing-prompt)
- [用已有文章，生成标题摘要等](../../raw/_short/generate-titles-summaries-gov-text-cc218a0f47bffce9.md) · [官网](https://help.aliyun.com/zh/model-studio/generate-titles-summaries-gov-text)
- [常见FAQ](../../raw/_short/faq-for-using-quanmiao-series-products-4b77482a4997b383.md) · [官网](https://help.aliyun.com/zh/model-studio/faq-for-using-quanmiao-series-products)
- [快速写一篇政务稿（prompt一步式撰写）](../../raw/_short/quick-gov-writing-prompt-81f85817a5d40aa6.md) · [官网](https://help.aliyun.com/zh/model-studio/quick-gov-writing-prompt)
- [分步式撰写政务稿（精准控制章节内容）](../../raw/_short/step-by-step-gov-writing-240432db332f288d.md) · [官网](https://help.aliyun.com/zh/model-studio/step-by-step-gov-writing)


