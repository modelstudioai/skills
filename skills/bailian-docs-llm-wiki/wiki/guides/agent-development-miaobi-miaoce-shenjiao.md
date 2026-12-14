# agent development miaobi miaoce shenjiao

全妙解决方案中的“妙笔”、“妙策”和“智能审校”构成了面向传媒、政务及营销行业的垂直内容创作闭环。该套件通过集成大模型能力，提供从热点选题策划、多文体自动化写作到内容合规性审校的全链路服务，旨在提升专业内容的生产效率与质量。

## 核心功能模块

### 1. AI妙笔（文本创作）
AI妙笔是核心的生成式创作工具，支持传媒、法定公文、事务公文、营销及自定义五大类写作场景。
*   **写作模式**：支持“直接写作”（一步生成）、“分步骤写作”（主题->大纲->摘编->文章）以及“高级模式”（结构化Prompt控制）。每种文体最多支持3种写作方式，详见 [2025年2月26日更新-妙笔](../../raw/_short/february-26-2025-update-miaobi-94c6559214db2e22.md)。
*   **辅助能力**：集成夸克搜索引擎进行素材检索，支持一键配图、长文写作（最高5000字以上）以及基于已有文章的标题/摘要生成。
*   **风格学习**：提供“文章风格和格式学习”功能，用户上传参考范文后可零代码训练专属文体模型，实现个性化文风模仿。

### 2. AI妙策（选题策划）
AI妙策主要解决创作前的灵感获取与方向确定问题，聚合全网热点话题。
*   **多维视角分析**：提供网友观点、热门度、时效性、新颖度四个维度的选题切入点分析，帮助创作者挖掘高潜力角度。
*   **策划联动**：生成的策划提案（支持思维导图/Word格式）可直接联动AI妙笔进入分步骤撰写流程，实现从选题到成稿的无缝衔接。参见 [AI妙策](../../raw/_short/ai-miaoce-405655cca16e9a90.md)。

### 3. 智能审校（内容合规）
基于千问系列模型，对生成内容进行全方位的质量与安全校验。
*   **审校维度**：涵盖内容准确性、格式规范、政治敏感性、安全合规、法律错误及事实性核查等。
*   **自定义规则**：支持配置专有名词词典、自定义审校规则库（Excel/PDF导入）以及指定事实性审核的信源，确保输出符合特定行业或机构标准。参见 [智能审校](../../raw/_short/article-review-d38d3dc065a44b05.md)。

## 关键参数与使用限制

| 功能项 | 关键参数/限制说明 |
| :--- | :--- |
| **输入长度** | 高级指令面板中 Prompt 限 2000 字；直接写作主题上限 2000 字。 |
| **素材引用** | 自定义素材最多添加 20 个；分步写作大纲阶段自定义素材最多 3 条。 |
| **风格学习** | 上传参考文章总字数需在 50,000 字以内，且不支持冷门、强格式表格类文章。 |
| **并发限制** | 视频混剪默认 2 并发；妙笔版本不同，并发数从 1 到 2 不等。 |
| **深度写作** | 基于 Multi-Agent 架构，必选子Agent包括项目经理、数据收集员、报告撰写师；可选数据分析员。 |

## 计费模式概述

全妙系列产品采用“版本费 + 增购服务”或“按量付费”混合模式，具体取决于功能模块：

1.  **妙笔（含妙策）**：分为体验版、团队轻量/标准版、企业专业/定制版。基础版本包含固定推理额度（如团队标准版1000次/月），超出部分或特定功能（如深度写作、标书生成）需单独购买或按次后付费。参见 [计费说明（妙笔）](../../raw/_short/miaobi-billing-b440ad7a89ae27e6.md)。
2.  **智能审校与政务工具**：通常作为独立商品 `sfm_documenttools_public_cn` 开通，按千字/次或接口调用次数后付费。例如文本审校约 0.05元/千字/次。
3.  **API 调用**：妙策自定义数据源 API 按 Token 消耗后付费，区分 Plus 和 Max 两种模型规格。

> **注意**：
> 1. **版本迭代差异**：早期文档（如2024年V2.2版本）提到的“办公文稿”类别在2025年2月的更新中已重新整合为“事务公文”和“法定公文”，并新增了9个专业文体。开发者在对接时应以最新的分类体系为准。
> 2. **流式与非流式搜索**：AI妙搜在 V2.2.2 版本后引入了 Copilot 模式的流式生成，自动跳过中间停顿直接输出结果，这与旧版的非流式逻辑有显著交互差异，前端适配时需注意状态管理。

## 来源文档

- [妙笔、妙策和审校](../../raw/application-user-guide/agent-development/application-gallery/quanmiao-solution-products/miaobi-miaoce-shenjiao.md) · [官网](https://help.aliyun.com/zh/model-studio/miaobi-miaoce-shenjiao)
- [更新公告](../../raw/_short/update-announcement-8f2c2e996e8ff147.md) · [官网](https://help.aliyun.com/zh/model-studio/update-announcement)
- [功能更新](../../raw/_short/miaobi-and-miaoce-function-update-23a520d48406da3d.md) · [官网](https://help.aliyun.com/zh/model-studio/miaobi-and-miaoce-function-update)
- [2025年2月26日更新-妙笔](../../raw/_short/february-26-2025-update-miaobi-94c6559214db2e22.md) · [官网](https://help.aliyun.com/zh/model-studio/february-26-2025-update-miaobi)
- [2025年1月24日更新-全妙解决方案类产品](../../raw/_short/2025-1-24-function-update-announcement-quanmiao--7545f3acd6e09810.md) · [官网](https://help.aliyun.com/zh/model-studio/2025-1-24-function-update-announcement-quanmiao-saas)
- [2024年3月11更新-AI全妙系列 V2.2.2](../../raw/_short/update-2024-03-11-ai-quanmiao-v2-2-e6d559d8d9d16df8.md) · [官网](https://help.aliyun.com/zh/model-studio/update-2024-03-11-ai-quanmiao-v2-2)
- [2024年3月1更新-AI全妙系列 V2.2.1](../../raw/_short/update-2024-03-01-ai-quanmiao-v2-2-13b6958c10069ace.md) · [官网](https://help.aliyun.com/zh/model-studio/update-2024-03-01-ai-quanmiao-v2-2)
- [2024年2月28更新-AI全妙系列 V2.2](../../raw/_short/update-2024-02-28-ai-quanmiao-v2-3ca1e48a72ba42c5.md) · [官网](https://help.aliyun.com/zh/model-studio/update-2024-02-28-ai-quanmiao-v2)
- [2023年12月19更新-AI妙笔V2.1](../../raw/_short/update-2023-12-19-amb-v2-035a588635c05291.md) · [官网](https://help.aliyun.com/zh/model-studio/update-2023-12-19-amb-v2)
- [计费说明（妙笔）](../../raw/_short/miaobi-billing-b440ad7a89ae27e6.md) · [官网](https://help.aliyun.com/zh/model-studio/miaobi-billing)
- [计费说明（PPT生成）](../../raw/_short/ppt-generation-billing-8b613b9db93c8881.md) · [官网](https://help.aliyun.com/zh/model-studio/ppt-generation-billing)
- [计费说明（政务公文配套工具）](../../raw/_short/government-document-tool-billing-1afe368b6341784c.md) · [官网](https://help.aliyun.com/zh/model-studio/government-document-tool-billing)
- [AI妙笔产品概述](../../raw/_short/product-overview-for-amb-d954dba7c17c8d7a.md) · [官网](https://help.aliyun.com/zh/model-studio/product-overview-for-amb)
- [妙笔首页概览](../../raw/_short/amb-homepage-overview-e53091d95840d185.md) · [官网](https://help.aliyun.com/zh/model-studio/amb-homepage-overview)
- [功能界面](../../raw/_short/function-interface-41685fac48de2ed7.md) · [官网](https://help.aliyun.com/zh/model-studio/function-interface)
- [使用指南](../../raw/_short/usage-guide-028e5a8f538cb42e.md) · [官网](https://help.aliyun.com/zh/model-studio/usage-guide)
- [直接生成](../../raw/_short/direct-generation-60dffd164a852bf3.md) · [官网](https://help.aliyun.com/zh/model-studio/direct-generation)
- [智能配图](../../raw/_short/smart-image-generation-e8f9f60ebe3d0d48.md) · [官网](https://help.aliyun.com/zh/model-studio/smart-image-generation)
- [搜索素材](../../raw/_short/search-materials-493a0e3d8654901a.md) · [官网](https://help.aliyun.com/zh/model-studio/search-materials)
- [AI工具箱](../../raw/_short/ai-toolbox-c0542f5b254db330.md) · [官网](https://help.aliyun.com/zh/model-studio/ai-toolbox)
- [AI妙笔](../../raw/_short/amb-9237b6b96c78a546.md) · [官网](https://help.aliyun.com/zh/model-studio/amb)
- [素材库](../../raw/_short/material-library-383c0457cc469650.md) · [官网](https://help.aliyun.com/zh/model-studio/material-library)
- [文章风格和格式学习](../../raw/_short/style-imitation-4baf049588b3ffb1.md) · [官网](https://help.aliyun.com/zh/model-studio/style-imitation)
- [系统配置](../../raw/_short/system-configuration-c4d9fbc6cd2e0eed.md) · [官网](https://help.aliyun.com/zh/model-studio/system-configuration)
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
- [妙笔-分布生成创作文章](../../raw/_short/step-by-step-generation-42b9bf50c39e61a8.md) · [官网](https://help.aliyun.com/zh/model-studio/step-by-step-generation)
- [计费说明（妙策-自定义数据源）](../../raw/_short/billing-document-miaoce-custom-data-source-11fc07e66a1ed255.md) · [官网](https://help.aliyun.com/zh/model-studio/billing-document-miaoce-custom-data-source)
- [计费说明（视频混剪）](../../raw/_short/billing-description-video-mixing-1b92f33a19b84795.md) · [官网](https://help.aliyun.com/zh/model-studio/billing-description-video-mixing)
- [AI妙策](../../raw/_short/ai-miaoce-405655cca16e9a90.md) · [官网](https://help.aliyun.com/zh/model-studio/ai-miaoce)


