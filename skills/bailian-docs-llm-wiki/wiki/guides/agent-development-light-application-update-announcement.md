# agent development light application update announcement

全妙轻应用系列是百炼平台 Agent 开发模块下的一组场景化 AI Agent，涵盖视频理解、文案写作、VOC 挖掘、内容审核等多个业务领域。本文汇总了各轻应用的功能迭代、模型更新、计费变更及关键参数限制，帮助开发者快速了解产品演进并对接最新能力。

## 核心功能模块与更新概览

### 影视传媒视频理解

该模块整合 ASR、VLM 和 LLM 能力，支持视频描述、结构解析、标签分类、视频问答等 8 大应用场景，内置 24 个子任务模板。主要更新包括：

- **2025年10月**：新增视觉模型 Qwen-VL-Post（推理更快、成本更低）；并发上限提升至最高 30 并发。
- **2025年8月**：支持语言从 4 种扩展至 12 种（新增阿拉伯语、韩语、马来语、泰语等）。
- **2025年7月**：新增 OCR 人物识别 PaaS 接口；ASR 文件增加 SRT 格式支持。
- **2025年2月21日**：文本加工步骤新增 [Qwen2.5-7B-1M 模型](../../raw/_short/updated-february-21-2025-video-analysis-8e7b1326772ddc91.md)；优化第三步 token 计费模式，减少重新生成时的费用；补充文字素材输入上限从 400 字扩增至 600 字。
- **2025年2月18日**：上传视频格式扩增，支持 flv、mov、ts、avi、mkv、wmv、mpg、mp4。

> **注意**：[2024年12月商业化预告](../../raw/_short/update-2024-12-20-ai-quanmiao-video-understandin-1927b9ca6755fd07.md)中提及"2025年1月中旬正式开启商业化"，而后续 2025年2月的降价公告已生效，说明商业化已完成。开发者应以最新计费文档为准。

### 泛企业 VOC 挖掘 / 线索挖掘

- **2025年11月**：新增低客单快消类电商反馈、银行/保险客户服务体验分析、文化娱乐评论分析、餐饮用户评论分析四个场景模板。
- **2025年5月**：支持标签溯源，可对每个标签输出 VOC 原文和位置。
- **2025年1月24日**：[泛企业线索挖掘更新](../../raw/_short/pan-enterprise-lead-mining-update-announcement-u-d5fcf8172d632da7.md)新增消费者行为分析和企业合作信息挖掘场景示例；支持批量添加内容标签（分隔符支持 Tab、@@@或自定义）；优化输出格式为 `标签名: 值`，可直接复制到 Excel；新增批处理 API 接口（Java/Python SDK）。

### 网络内容安全审核

[2025年1月24日更新](../../raw/_short/2025-1-24-function-update-announcement-quanmiao--e6c7f49231e9e0e5.md)新增"文章校对场景"示例，支持错别字检测、语病审核、标点错误审核三个维度；同步上线批处理 API 接口，通过任务 ID 轮询获取结果。

### 其他模块

| 模块 | 关键更新 |
|------|----------|
| 一键成片 | 2025年7月：爆款视频模仿、长改短视频剪辑（颗粒度细化到1秒）、素材总长度扩大到20分钟 |
| 视频智能拆条 | 2025年10月正式发布，按内容拆分视频片段并输出时间轴、标题、摘要 |
| 作文批改助手 | 2025年6月上线；7月新增批改模型选择 |
| 电商零售推广文案写作 | 2025年5月支持更多模型（含思考模型） |
| 传媒/零售文章风格与格式学习 | 2025年1月升级学习和写作链路，大幅减少 Token 消耗 |
| 车机网络热点信息互动问答 | 2025年9月优化时效性排序权重 |
| 网络热点信息播报 MCP Server | 2025年6月上线 |

## 关键参数与限制

### 视频理解上传限制

| 参数 | 限制值 |
|------|--------|
| 文件大小 | < 150 MB |
| 分辨率 | < 1080P |
| 时长 | ≤ 60 分钟 |
| 支持格式 | flv、mov、ts、avi、mkv、wmv、mpg、mp4 |
| 最大并发 | 30（用户可自主调整） |
| 补充文字素材 | ≤ 600 字 |

### 计费要点

根据[视频理解调用降价公告](../../raw/_short/update-february-18-2025-video-understanding-call-b07135295b8bbd6c.md)，自 2025年2月18日起：

- **Qwen-Max**：输入 0.0024 元/千 token，输出 0.0096 元/千 token
- 第三步文本加工支持"从第3步开始重新生成（快速）"，可减少 token 计数从而降低费用
- Qwen2.5-7B-1M 作为新增可选模型，具体计费参见对应计费文档

## 使用方式

1. **控制台体验**：前往百炼平台 [应用广场](https://bailian.console.aliyun.com/#/app-market)，选择对应轻应用的"查看详情"进入效果调试页面。
2. **API 调用**：在应用页面顶部切换至 **API** 页签，支持单次调用和批处理两种模式。批处理接口通过创建任务 → 轮询任务状态 → 获取结果的异步模式工作，提供 Java 和 Python SDK 示例。
3. **MCP Server 集成**：网络热点信息播报已上线 MCP Server，可在 MCP 市场中直接接入。

## 注意事项

- 批处理 API 的 Maven 依赖包名为 `alibababcloud-quanmiaolightapp20240801`，请确保版本匹配。
- 泛企业线索挖掘的批量标签输入要求每行一组标签，组内用 2 个空格分隔标签名、标签值和含义。
- 视频理解的 OCR 人物识别为 PaaS 接口能力，需通过 API 调用而非控制台直接使用。
- 各模块支持的模型列表持续扩展，建议在控制台下拉列表中确认当前可用模型。

## 来源文档

- [全妙轻应用更新公告](../../raw/_short/light-application-update-announcement-4629117437323bd9.md) · [官网](https://help.aliyun.com/zh/model-studio/light-application-update-announcement)
- [售卖策略更新](../../raw/_short/light-application-sales-strategy-update-94dedc0fe5d8e887.md) · [官网](https://help.aliyun.com/zh/model-studio/light-application-sales-strategy-update)
- [2025年3月11日更新-视频理解宣传视频新增公告](../../raw/_short/march-11-2025-update-video-analysis-understandin-9058712ca9ba991f.md) · [官网](https://help.aliyun.com/zh/model-studio/march-11-2025-update-video-analysis-understanding-new-announcement)
- [2024年12月20日更新-视频理解商业化预告](../../raw/_short/update-2024-12-20-ai-quanmiao-video-understandin-1927b9ca6755fd07.md) · [官网](https://help.aliyun.com/zh/model-studio/update-2024-12-20-ai-quanmiao-video-understanding)
- [2025年2月18日更新-视频理解调用降价公告](../../raw/_short/update-february-18-2025-video-understanding-call-b07135295b8bbd6c.md) · [官网](https://help.aliyun.com/zh/model-studio/update-february-18-2025-video-understanding-call-price-reduction-announcement)
- [电商零售推广文案写作更新公告](../../raw/_short/e-commerce-retail-promotion-copy-writing-update--44023e2204f1d082.md) · [官网](https://help.aliyun.com/zh/model-studio/e-commerce-retail-promotion-copy-writing-update-announcement)
- [功能更新](../../raw/_short/light-application-function-update-a243a78655af9f76.md) · [官网](https://help.aliyun.com/zh/model-studio/light-application-function-update)
- [传媒/零售文章风格与格式学习更新公告](../../raw/_short/media-retail-article-style-and-format-learning-u-41ee4716344b4303.md) · [官网](https://help.aliyun.com/zh/model-studio/media-retail-article-style-and-format-learning-update-announcement)
- [影视互娱剧本创作更新公告](../../raw/_short/announcement-on-update-of-film-and-television-mu-df06aec55b2848ba.md) · [官网](https://help.aliyun.com/zh/model-studio/announcement-on-update-of-film-and-television-mutual-entertainment-script-creation)
- [2025年1月24日更新](../../raw/_short/updated-january-24-2025-79dd9231b655c624.md) · [官网](https://help.aliyun.com/zh/model-studio/updated-january-24-2025)
- [影视传媒视频理解更新公告](../../raw/_short/film-and-television-media-video-understanding-up-8e53736d71cc6cc6.md) · [官网](https://help.aliyun.com/zh/model-studio/film-and-television-media-video-understanding-update-announcement)
- [2025年2月21日更新](../../raw/_short/updated-february-21-2025-video-analysis-8e7b1326772ddc91.md) · [官网](https://help.aliyun.com/zh/model-studio/updated-february-21-2025-video-analysis)
- [车机/内容平台新闻热榜互动更新公告](../../raw/_short/car-machine-content-platform-news-hot-list-inter-949ecae077f1d86f.md) · [官网](https://help.aliyun.com/zh/model-studio/car-machine-content-platform-news-hot-list-interactive-update-announcement)
- [2025年2月18日更新](../../raw/_short/updated-february-18-2025-video-analysis-eebee05e2f8a7703.md) · [官网](https://help.aliyun.com/zh/model-studio/updated-february-18-2025-video-analysis)
- [泛企业VOC挖掘更新公告](../../raw/_short/pan-enterprise-voc-mining-update-announcement-86eceaaf41130013.md) · [官网](https://help.aliyun.com/zh/model-studio/pan-enterprise-voc-mining-update-announcement)
- [泛企业线索挖掘更新公告](../../raw/_short/pan-enterprise-lead-mining-update-announcement-3d3c12e5da69f4a6.md) · [官网](https://help.aliyun.com/zh/model-studio/pan-enterprise-lead-mining-update-announcement)
- [网络内容安全审核更新公告](../../raw/_short/network-content-security-audit-update-announceme-5ef02312469ac059.md) · [官网](https://help.aliyun.com/zh/model-studio/network-content-security-audit-update-announcement)
- [2025年1月24日更新](../../raw/_short/pan-enterprise-lead-mining-update-announcement-u-d5fcf8172d632da7.md) · [官网](https://help.aliyun.com/zh/model-studio/pan-enterprise-lead-mining-update-announcement-updated-january-24-2025)
- [2025年1月24日更新](../../raw/_short/2025-1-24-function-update-announcement-quanmiao--e6c7f49231e9e0e5.md) · [官网](https://help.aliyun.com/zh/model-studio/2025-1-24-function-update-announcement-quanmiao-light-application)


