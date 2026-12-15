# agent development light application update announcement

全妙轻应用系列持续迭代，近期重点更新了影视传媒视频理解、泛企业VOC挖掘及作文批改助手等核心 Agent 能力。本次更新涵盖了新模型接入（如 Qwen-VL-Post）、并发上限提升、多语言支持扩展以及批处理 API 的完善，旨在降低推理成本并提升复杂场景下的处理效率。开发者可通过百炼控制台体验最新功能，或调用相应 API 集成至业务系统中。

## 核心功能与模型更新

### 影视传媒视频理解
该模块在近期进行了多项关键升级，显著增强了视频处理能力：
*   **新增视觉模型**：引入 `Qwen-VL-Post` 模型，提供更快的推理速度和更低的成本，专门优化了影视作品的描述能力 [全妙轻应用更新公告](../../raw/_short/light-application-update-announcement-4629117437323bd9.md)。
*   **并发与格式支持**：用户可自主调整并发上限至最高 30；上传视频格式扩展至 flv、mov、ts、avi、mkv、wmv、mpg、mp4，且单文件大小限制为 150 MB，时长不超过 60 分钟 [2025年2月18日更新](../../raw/_short/updated-february-18-2025-video-analysis-eebee05e2f8a7703.md)。
*   **多语言与OCR能力**：支持的语言从 4 种扩展至 12 种（新增阿拉伯语、韩语等）；新增通过 OCR 自动识别出场人物角色的 PaaS 接口能力 [全妙轻应用更新公告](../../raw/_short/light-application-update-announcement-4629117437323bd9.md)。
*   **文本加工模型**：在第三步文本加工中增加了 `Qwen2.5-7B-1M` 模型选项，以提供更优的文本分析效果 [2025年2月21日更新](../../raw/_short/updated-february-21-2025-video-analysis-8e7b1326772ddc91.md)。

> **注意**：关于视频理解的计费策略，自 2025年2月18日起，由于基础模型价格下调，《影视传媒视频理解》中 Qwen-Max 模型的 token 输入/输出价格已同步调整（输入 0.0024元/千token，输出 0.0096元/千token）。请开发者在估算成本时参考最新的基模价格 [2025年2月18日更新-视频理解调用降价公告](../../raw/_short/update-february-18-2025-video-understanding-call-b07135295b8bbd6c.md)。

### 泛企业 VOC 挖掘与线索挖掘
针对企业客户反馈和线索获取场景，功能得到了进一步丰富：
*   **模板扩充**：新增低客单快消类电商反馈、银行/保险客户服务体验分析、文化娱乐行业评论分析及餐饮用户评论分析四个场景模板 [全妙轻应用更新公告](../../raw/_short/light-application-update-announcement-4629117437323bd9.md)。
*   **标签溯源与批量操作**：支持对每个标签输出 VOC 原文和位置；新增批量添加内容标签功能，支持通过制表符、@@@ 或自定义分隔符一键粘贴标签定义 [2025年1月24日更新](../../raw/_short/pan-enterprise-lead-mining-update-announcement-u-d5fcf8172d632da7.md)。
*   **输出格式优化**：挖掘结果调整为每行一条 `标签名: 值` 的结构化文本，便于直接复制至 Excel [2025年1月24日更新](../../raw/_short/pan-enterprise-lead-mining-update-announcement-u-d5fcf8172d632da7.md)。

### 其他重要更新
*   **作文批改助手**：于 2025年6月正式上线，支持基于偏好选择批改输出结构，提供结构化评分评语及修改建议 [全妙轻应用更新公告](../../raw/_short/light-application-update-announcement-4629117437323bd9.md)。
*   **网络内容安全审核**：新增“文章校对场景”示例，支持错别字、语病及标点错误检测；同时上线批处理接口，支持异步任务轮询 [2025年1月24日更新](../../raw/_short/2025-1-24-function-update-announcement-quanmiao--e6c7f49231e9e0e5.md)。
*   **一键成片**：支持爆款视频模仿、长改短视频剪辑（视频理解颗粒度细化到 1 秒），素材总长度扩大至 20 分钟 [全妙轻应用更新公告](../../raw/_short/light-application-update-announcement-4629117437323bd9.md)。

## 使用方式与 API 集成

开发者可通过以下方式接入更新后的功能：

1.  **控制台体验**：访问百炼平台应用广场，进入对应轻应用（如[影视传媒视频理解](https://bailian.console.aliyun.com/#/app/app-market/quanmiao/video-comprehend)或[泛企业VOC挖掘](https://bailian.console.aliyun.com/?tab=app#/app/app-market/quanmiao/voc)）进行调试。
2.  **API 调用**：
    *   **批处理接口**：泛企业线索挖掘和网络内容安全审核均新增了批处理 API。开发者需引入 Java SDK 依赖（如 `alibababcloud-quanmiaolightapp20240801`），提交文件或多段文本后，通过返回的任务 ID 轮询状态直至完成 [2025年1月24日更新](../../raw/_short/pan-enterprise-lead-mining-update-announcement-u-d5fcf8172d632da7.md)。
    *   **MCP Server**：全妙-网络热点信息播报 MCP Server 已上线，可供智能体调用实时新闻数据 [全妙轻应用更新公告](../../raw/_short/light-application-update-announcement-4629117437323bd9.md)。

## 限制与注意事项

*   **视频输入限制**：影视传媒视频理解目前仅支持分辨率小于 1080P、大小小于 150 MB、时长不超过 60 分钟的视频文件 [2025年2月18日更新](../../raw/_short/updated-february-18-2025-video-analysis-eebee05e2f8a7703.md)。
*   **补充素材字数**：在视频理解的文本加工步骤中，辅助理解的补充文字素材输入上限已从 400 字扩增到 600 字 [2025年2月21日更新](../../raw/_short/updated-february-21-2025-video-analysis-8e7b1326772ddc91.md)。
*   **时效性优化**：车机网络热点信息互动问答在返回新闻列表时提高了时效性权重，以确保内容的实时性 [全妙轻应用更新公告](../../raw/_short/light-application-update-announcement-4629117437323bd9.md)。

## 来源文档

- [全妙轻应用更新公告](../../raw/_short/light-application-update-announcement-4629117437323bd9.md) · [官网](https://help.aliyun.com/zh/model-studio/light-application-update-announcement)
- [售卖策略更新](../../raw/_short/light-application-sales-strategy-update-94dedc0fe5d8e887.md) · [官网](https://help.aliyun.com/zh/model-studio/light-application-sales-strategy-update)
- [2025年3月11日更新-视频理解宣传视频新增公告](../../raw/_short/march-11-2025-update-video-analysis-understandin-9058712ca9ba991f.md) · [官网](https://help.aliyun.com/zh/model-studio/march-11-2025-update-video-analysis-understanding-new-announcement)
- [2025年2月18日更新-视频理解调用降价公告](../../raw/_short/update-february-18-2025-video-understanding-call-b07135295b8bbd6c.md) · [官网](https://help.aliyun.com/zh/model-studio/update-february-18-2025-video-understanding-call-price-reduction-announcement)
- [2024年12月20日更新-视频理解商业化预告](../../raw/_short/update-2024-12-20-ai-quanmiao-video-understandin-1927b9ca6755fd07.md) · [官网](https://help.aliyun.com/zh/model-studio/update-2024-12-20-ai-quanmiao-video-understanding)
- [功能更新](../../raw/_short/light-application-function-update-a243a78655af9f76.md) · [官网](https://help.aliyun.com/zh/model-studio/light-application-function-update)
- [电商零售推广文案写作更新公告](../../raw/_short/e-commerce-retail-promotion-copy-writing-update--44023e2204f1d082.md) · [官网](https://help.aliyun.com/zh/model-studio/e-commerce-retail-promotion-copy-writing-update-announcement)
- [传媒/零售文章风格与格式学习更新公告](../../raw/_short/media-retail-article-style-and-format-learning-u-41ee4716344b4303.md) · [官网](https://help.aliyun.com/zh/model-studio/media-retail-article-style-and-format-learning-update-announcement)
- [2025年1月24日更新](../../raw/_short/updated-january-24-2025-79dd9231b655c624.md) · [官网](https://help.aliyun.com/zh/model-studio/updated-january-24-2025)
- [影视互娱剧本创作更新公告](../../raw/_short/announcement-on-update-of-film-and-television-mu-df06aec55b2848ba.md) · [官网](https://help.aliyun.com/zh/model-studio/announcement-on-update-of-film-and-television-mutual-entertainment-script-creation)
- [影视传媒视频理解更新公告](../../raw/_short/film-and-television-media-video-understanding-up-8e53736d71cc6cc6.md) · [官网](https://help.aliyun.com/zh/model-studio/film-and-television-media-video-understanding-update-announcement)
- [2025年2月21日更新](../../raw/_short/updated-february-21-2025-video-analysis-8e7b1326772ddc91.md) · [官网](https://help.aliyun.com/zh/model-studio/updated-february-21-2025-video-analysis)
- [2025年2月18日更新](../../raw/_short/updated-february-18-2025-video-analysis-eebee05e2f8a7703.md) · [官网](https://help.aliyun.com/zh/model-studio/updated-february-18-2025-video-analysis)
- [车机/内容平台新闻热榜互动更新公告](../../raw/_short/car-machine-content-platform-news-hot-list-inter-949ecae077f1d86f.md) · [官网](https://help.aliyun.com/zh/model-studio/car-machine-content-platform-news-hot-list-interactive-update-announcement)
- [泛企业VOC挖掘更新公告](../../raw/_short/pan-enterprise-voc-mining-update-announcement-86eceaaf41130013.md) · [官网](https://help.aliyun.com/zh/model-studio/pan-enterprise-voc-mining-update-announcement)
- [2025年1月24日更新](../../raw/_short/pan-enterprise-lead-mining-update-announcement-u-d5fcf8172d632da7.md) · [官网](https://help.aliyun.com/zh/model-studio/pan-enterprise-lead-mining-update-announcement-updated-january-24-2025)
- [泛企业线索挖掘更新公告](../../raw/_short/pan-enterprise-lead-mining-update-announcement-3d3c12e5da69f4a6.md) · [官网](https://help.aliyun.com/zh/model-studio/pan-enterprise-lead-mining-update-announcement)
- [网络内容安全审核更新公告](../../raw/_short/network-content-security-audit-update-announceme-5ef02312469ac059.md) · [官网](https://help.aliyun.com/zh/model-studio/network-content-security-audit-update-announcement)
- [2025年1月24日更新](../../raw/_short/2025-1-24-function-update-announcement-quanmiao--e6c7f49231e9e0e5.md) · [官网](https://help.aliyun.com/zh/model-studio/2025-1-24-function-update-announcement-quanmiao-light-application)


