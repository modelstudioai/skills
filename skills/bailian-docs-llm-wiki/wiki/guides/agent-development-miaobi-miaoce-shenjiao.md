# agent development miaobi miaoce shenjiao

全妙解决方案中的“妙笔”、“妙策”和“智能审校”是面向传媒、政务及营销行业的垂直领域 AI 创作与内容治理工具集。该套件通过深度集成行业知识模型，提供从选题策划、多文体写作、素材搜索到合规审校的全链路自动化能力，旨在提升专业内容的生产效率与质量。

## 核心功能模块

### 1. AI 妙笔 (Miaobi)
AI 妙笔是一款以文本创作为主、多模态为辅的生成式大模型产品，支持传媒、法定公文、事务公文、营销及自定义五大类写作场景 [原文标题](../../raw/_short/february-26-2025-update-miaobi-94c6559214db2e22.md)。

*   **写作模式**：
    *   **直接生成**：输入主题即可一次性生成文章，适用于快速产出。
    *   **分步骤写作**：遵循“主题 -> AI 大纲 -> AI 摘编素材 -> 写文章”的流程，允许用户在每一步进行干预和控制，适合对结构有严格要求的场景 [原文标题](../../raw/_short/step-by-step-generation-42b9bf50c39e61a8.md)。
    *   **高级模式**：支持结构化 Prompt（如 `##角色`、`##技能`），可结合互联网搜索或自定义素材（最多 20 个）进行灵活创作。
*   **辅助功能**：
    *   **智能配图**：支持水彩、油画、3D 卡通等多种风格图片生成。
    *   **AI 工具箱**：提供全文/局部续写、扩写、缩写、生成标题、摘要、翻译及用户评论预测等功能。
    *   **文章风格和格式学习**：用户上传参考范文后，系统可分析并训练出特定的文体模型，实现“以稿写稿” [原文标题](../../raw/_short/style-imitation-4baf049588b3ffb1.md)。

### 2. AI 妙策 (Miaocе)
AI 妙策主要解决创作前的“灵感枯竭”问题，聚焦于热点话题聚合与选题策划。

*   **话题分析**：从网页视角、热门视角、时效视角和新颖视角四个维度分析热点，挖掘潜在的文章切入点。
*   **选题策划**：基于选定的视角和新闻素材，自动生成包含主题、摘要、段落大纲的策划提案，支持导出为思维导图或 Word 格式，并可一键联动 AI 妙笔进行后续创作 [原文标题](../../raw/_short/ai-miaoce-405655cca16e9a90.md)。

### 3. 智能审校 (Shenjiao)
面向内容安全与合规需求，基于千问系列模型提供多维度的审核服务。

*   **审校维度**：涵盖内容准确性、格式规范、政治性问题、安全合规、法律错误及事实性审核等。
*   **自定义规则**：支持配置专有名词词典、自定义审校规则库（Excel/PDF 导入）以及事实性审核的信源配置。
*   **多模态审核**：除文本外，还支持图片（政治敏感、暴恐、色情低俗）和视频关键帧的审核 [原文标题](../../raw/_short/article-review-d38d3dc065a44b05.md)。

## 关键参数与使用限制

| 功能项 | 关键参数/限制 | 说明 |
| :--- | :--- | :--- |
| **长文写作** | 最大支持 5000+ 字 | 适用于演讲稿、报告等长篇幅内容 [原文标题](../../raw/_short/february-26-2025-update-miaobi-94c6559214db2e22.md)。 |
| **自定义素材** | 最多 20 条 | 在高级写作或分步写作中，手动添加的参考素材上限为 20 个。 |
| **大纲素材引用** | 最多 3 条 | 在分步骤写作的“大纲”阶段，单条大纲关联的自定义素材上限为 3 条 [原文标题](../../raw/_short/step-by-step-generation-42b9bf50c39e61a8.md)。 |
| **信源采信数量** | 总和不超过 50 | 在系统配置中，各数据源（如夸克、央视网等）的最大采信数量之和需控制在 50 以内 [原文标题](../../raw/_short/system-configuration-c4d9fbc6cd2e0eed.md)。 |
| **风格学习素材** | 总字数 < 50,000 | 上传用于训练文体模型的参考文章总字数需在 5 万字以内，且不支持冷门、强格式表格类文章。 |
| **深度写作子 Agent** | 必选/可选 | “项目经理”、“数据收集员”、“报告撰写师”为必选；“数据分析员”为可选，启用后可生成图表 [原文标题](../../raw/_short/deep-writing-f7636424a84693c8.md)。 |

## 计费模式概述

全妙系列产品采用“版本费 + 增购服务”或“按量付费”的模式，不同子模块计费逻辑有所差异：

1.  **妙笔（含基础写作）**：
    *   分为体验版、团队轻量/标准版、企业专业/定制版。
    *   配额包括推理次数、深度写作次数及并发数。例如，团队标准版月费 99 元，包含 1000 次推理额度和 1 次深度写作额度 [原文标题](../../raw/_short/miaobi-billing-b440ad7a89ae27e6.md)。
    *   深度写作和标书生成支持按次后付费增购。

2.  **政务公文配套工具（审校/套红/公文库）**：
    *   **智能审校**：文本审校约 0.05 元/千字/次，图片/视频审校约 0.003 元/次。
    *   **套红**：国标套红 0.5 元/次，定制模板 8640 元/套。
    *   **政务公文库**：接口调用 0.5 元/次 [原文标题](../../raw/_short/government-document-tool-billing-1afe368b6341784c.md)。

3.  **妙策 - 自定义数据源 API**：
    *   按 Token 消耗后付费。全妙-Plus 模型 0.002 元/千 Token，全妙-Max 模型 0.06 元/千 Token [原文标题](../../raw/_short/billing-document-miaoce-custom-data-source-11fc07e66a1ed255.md)。

4.  **PPT 生成**：
    *   独立开通，按版本配额或单次生成扣费。企业定制版全年购买可免费享有一次模板导入服务 [原文标题](../../raw/_short/ppt-generation-billing-8b613b9db93c8881.md)。

> **注意**：
> 关于“分步骤写作”的支持范围存在文档更新差异。早期文档指出仅传媒类中的新闻评论和新闻报道支持分步骤写作，但 2025 年 2 月的更新公告显示，所有文体均支持“直接写作”和“高级模式”，部分文体（如新闻报道）明确支持“分步骤写作”。建议开发者在实际接入时，优先测试目标文体是否具备完整的四步流程（主题-大纲-摘编-文章）。此外，深度写作功能需要单独购买配额或通过 API 调用，其计费方式与普通妙笔写作不同，请勿混淆。

## 来源文档

- [妙笔、妙策和审校](../../raw/application-user-guide/agent-development/application-gallery/quanmiao-solution-products/miaobi-miaoce-shenjiao.md) · [官网](https://help.aliyun.com/zh/model-studio/miaobi-miaoce-shenjiao)
- [更新公告](../../raw/_short/update-announcement-8f2c2e996e8ff147.md) · [官网](https://help.aliyun.com/zh/model-studio/update-announcement)
- [功能更新](../../raw/_short/miaobi-and-miaoce-function-update-23a520d48406da3d.md) · [官网](https://help.aliyun.com/zh/model-studio/miaobi-and-miaoce-function-update)
- [2025年2月26日更新-妙笔](../../raw/_short/february-26-2025-update-miaobi-94c6559214db2e22.md) · [官网](https://help.aliyun.com/zh/model-studio/february-26-2025-update-miaobi)
- [2025年1月24日更新-全妙解决方案类产品](../../raw/_short/2025-1-24-function-update-announcement-quanmiao--7545f3acd6e09810.md) · [官网](https://help.aliyun.com/zh/model-studio/2025-1-24-function-update-announcement-quanmiao-saas)
- [2024年3月1更新-AI全妙系列 V2.2.1](../../raw/_short/update-2024-03-01-ai-quanmiao-v2-2-13b6958c10069ace.md) · [官网](https://help.aliyun.com/zh/model-studio/update-2024-03-01-ai-quanmiao-v2-2)
- [2024年3月11更新-AI全妙系列 V2.2.2](../../raw/_short/update-2024-03-11-ai-quanmiao-v2-2-e6d559d8d9d16df8.md) · [官网](https://help.aliyun.com/zh/model-studio/update-2024-03-11-ai-quanmiao-v2-2)
- [计费说明（妙笔）](../../raw/_short/miaobi-billing-b440ad7a89ae27e6.md) · [官网](https://help.aliyun.com/zh/model-studio/miaobi-billing)
- [2024年2月28更新-AI全妙系列 V2.2](../../raw/_short/update-2024-02-28-ai-quanmiao-v2-3ca1e48a72ba42c5.md) · [官网](https://help.aliyun.com/zh/model-studio/update-2024-02-28-ai-quanmiao-v2)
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
- [搜索素材](../../raw/_short/search-materials-493a0e3d8654901a.md) · [官网](https://help.aliyun.com/zh/model-studio/search-materials)
- [智能配图](../../raw/_short/smart-image-generation-e8f9f60ebe3d0d48.md) · [官网](https://help.aliyun.com/zh/model-studio/smart-image-generation)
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
- [2023年12月19更新-AI妙笔V2.1](../../raw/_short/update-2023-12-19-amb-v2-035a588635c05291.md) · [官网](https://help.aliyun.com/zh/model-studio/update-2023-12-19-amb-v2)


