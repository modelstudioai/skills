# agent development light application update announcement

全妙轻应用系列持续迭代，近期重点更新了影视传媒视频理解、泛企业VOC挖掘及作文批改助手等核心 Agent 能力。本次更新涵盖了新模型接入（如 Qwen-VL-Post）、并发性能提升、多语言支持扩展以及商业化计费策略调整，旨在为开发者提供更高效、低成本的视频分析与内容创作解决方案。

### 1. 核心功能与模型更新

**影视传媒视频理解**
该模块进行了多项关键升级，显著提升了处理效率与适用范围：
*   **新增视觉模型**：引入 `Qwen-VL-Post` 模型，提供更快的推理速度和更低的成本，专门优化了影视作品的描述能力 [全妙轻应用更新公告](../../raw/_short/light-application-update-announcement-4629117437323bd9.md)。
*   **并发能力提升**：支持用户自主调整并发上限至最高 30 并发，满足高吞吐场景需求。
*   **多语言支持**：可支持的语言从 4 种扩展至 12 种，新增阿拉伯语、韩语、泰语、西班牙语等语种。
*   **格式与素材增强**：上传视频格式扩增支持 flv、mov、ts、avi、mkv、wmv、mpg、mp4；补充文字素材输入上限从 400 字提升至 600 字 [2025年2月18日更新](../../raw/_short/updated-february-18-2025-video-analysis-eebee05e2f8a7703.md)。
*   **OCR 人物识别**：新增通过 OCR 自动识别影视剧出场人物角色的 PaaS 接口能力。

**泛企业 VOC 挖掘**
*   **模板扩充**：新增低客单快消类电商反馈、银行/保险客户服务体验分析、文化娱乐行业评论分析及餐饮用户评论分析四个场景模板。
*   **标签溯源**：支持对每个提取的标签输出对应的 VOC 原文和位置，便于数据验证。

**其他轻应用更新**
*   **作文批改助手**：正式上线，支持基于偏好选择不同的批改输出结构，快速生成结构化评分评语。
*   **一键成片**：支持爆款视频模仿、长改短视频剪辑（视频理解颗粒度细化到 1 秒），素材总长度扩大至 20 分钟。
*   **网络热点信息播报**：上线 MCP Server，车机/内容平台新闻热榜互动优化了时效性排序权重。

### 2. 关键参数与技术限制

在使用上述 Agent 时，需注意以下技术参数约束：

| 功能模块 | 关键参数/限制 | 说明 |
| :--- | :--- | :--- |
| **视频上传** | 大小 < 150 MB<br>分辨率 < 1080P<br>时长 ≤ 60 分钟 | 适用于影视传媒视频理解模块 [2025年2月18日更新](../../raw/_short/updated-february-18-2025-video-analysis-eebee05e2f8a7703.md) |
| **文本素材** | 字数上限 600 字 | 用于辅助大模型理解视频内容的补充文字资料 |
| **并发控制** | 最高 30 并发 | 影视传媒视频理解模块支持用户自主调整 |
| **批量处理** | 支持 Java/Python SDK | 泛企业线索挖掘、网络内容安全审核等模块已增加批处理 API，需轮询任务状态获取结果 [2025年1月24日更新](../../raw/_short/pan-enterprise-lead-mining-update-announcement-u-d5fcf8172d632da7.md) |

### 3. 使用方式与集成建议

*   **控制台体验**：所有更新的功能均可在百炼控制台“应用广场”中直接体验。例如，视频理解入口位于 `quanmiao/video-comprehend`，VOC 挖掘位于 `quanmiao/voc`。
*   **API 调用**：
    *   **同步调用**：适用于实时性要求高的场景，如文章风格学习、即时问答。
    *   **异步批处理**：对于泛企业线索挖掘和网络内容安全审核，建议使用新增的批处理接口。开发者需配置 Maven 依赖 `alibababcloud-quanmiaolightapp20240801`，提交任务后通过 Task ID 轮询状态 [2025年1月24日更新](../../raw/_short/2025-1-24-function-update-announcement-quanmiao--e6c7f49231e9e0e5.md)。
*   **Prompt 工程**：部分应用（如视频理解）支持自定义 Prompt 以聚焦特定特征提取或筛选逻辑，建议在“效果调试”页面先进行小样本测试再投入生产。

### 4. 计费策略与注意事项

> **注意**：关于视频理解的计费策略存在动态调整，请以最新公告为准。
>
> 根据 [2025年2月18日更新-视频理解调用降价公告](../../raw/_short/update-february-18-2025-video-understanding-call-b07135295b8bbd6c.md)，由于底层基模价格下调，Qwen-Max 模型的 token 单价已调整为输入 0.0024元/千token，输出 0.0096元/千token。同时，系统优化了第三步文本加工的重新生成链路，减少了重复计算的 Token 消耗，从而降低整体费用。

*   **商业化进程**：全妙 AI Agent 视频理解应用已于 2025 年 1 月中旬正式开启商业化 [2024年12月20日更新-视频理解商业化预告](../../raw/_short/update-2024-12-20-ai-quanmiao-video-understandin-1927b9ca6755fd07.md)。
*   **Token 优化**：在“传媒/零售文章风格与格式学习”应用中，通过改进算法大幅减少了创作消耗的 Token，提升了首包响应时间 [2025年1月24日更新](../../raw/_short/updated-january-24-2025-79dd9231b655c624.md)。

## 来源文档

- [全妙轻应用更新公告](../../raw/_short/light-application-update-announcement-4629117437323bd9.md) · [官网](https://help.aliyun.com/zh/model-studio/light-application-update-announcement)
- [售卖策略更新](../../raw/_short/light-application-sales-strategy-update-94dedc0fe5d8e887.md) · [官网](https://help.aliyun.com/zh/model-studio/light-application-sales-strategy-update)
- [2025年3月11日更新-视频理解宣传视频新增公告](../../raw/_short/march-11-2025-update-video-analysis-understandin-9058712ca9ba991f.md) · [官网](https://help.aliyun.com/zh/model-studio/march-11-2025-update-video-analysis-understanding-new-announcement)
- [2024年12月20日更新-视频理解商业化预告](../../raw/_short/update-2024-12-20-ai-quanmiao-video-understandin-1927b9ca6755fd07.md) · [官网](https://help.aliyun.com/zh/model-studio/update-2024-12-20-ai-quanmiao-video-understanding)
- [2025年2月18日更新-视频理解调用降价公告](../../raw/_short/update-february-18-2025-video-understanding-call-b07135295b8bbd6c.md) · [官网](https://help.aliyun.com/zh/model-studio/update-february-18-2025-video-understanding-call-price-reduction-announcement)
- [功能更新](../../raw/_short/light-application-function-update-a243a78655af9f76.md) · [官网](https://help.aliyun.com/zh/model-studio/light-application-function-update)
- [电商零售推广文案写作更新公告](../../raw/_short/e-commerce-retail-promotion-copy-writing-update--44023e2204f1d082.md) · [官网](https://help.aliyun.com/zh/model-studio/e-commerce-retail-promotion-copy-writing-update-announcement)
- [传媒/零售文章风格与格式学习更新公告](../../raw/_short/media-retail-article-style-and-format-learning-u-41ee4716344b4303.md) · [官网](https://help.aliyun.com/zh/model-studio/media-retail-article-style-and-format-learning-update-announcement)
- [2025年1月24日更新](../../raw/_short/updated-january-24-2025-79dd9231b655c624.md) · [官网](https://help.aliyun.com/zh/model-studio/updated-january-24-2025)
- [影视传媒视频理解更新公告](../../raw/_short/film-and-television-media-video-understanding-up-8e53736d71cc6cc6.md) · [官网](https://help.aliyun.com/zh/model-studio/film-and-television-media-video-understanding-update-announcement)
- [影视互娱剧本创作更新公告](../../raw/_short/announcement-on-update-of-film-and-television-mu-df06aec55b2848ba.md) · [官网](https://help.aliyun.com/zh/model-studio/announcement-on-update-of-film-and-television-mutual-entertainment-script-creation)
- [2025年2月21日更新](../../raw/_short/updated-february-21-2025-video-analysis-8e7b1326772ddc91.md) · [官网](https://help.aliyun.com/zh/model-studio/updated-february-21-2025-video-analysis)
- [2025年2月18日更新](../../raw/_short/updated-february-18-2025-video-analysis-eebee05e2f8a7703.md) · [官网](https://help.aliyun.com/zh/model-studio/updated-february-18-2025-video-analysis)
- [车机/内容平台新闻热榜互动更新公告](../../raw/_short/car-machine-content-platform-news-hot-list-inter-949ecae077f1d86f.md) · [官网](https://help.aliyun.com/zh/model-studio/car-machine-content-platform-news-hot-list-interactive-update-announcement)
- [泛企业VOC挖掘更新公告](../../raw/_short/pan-enterprise-voc-mining-update-announcement-86eceaaf41130013.md) · [官网](https://help.aliyun.com/zh/model-studio/pan-enterprise-voc-mining-update-announcement)
- [泛企业线索挖掘更新公告](../../raw/_short/pan-enterprise-lead-mining-update-announcement-3d3c12e5da69f4a6.md) · [官网](https://help.aliyun.com/zh/model-studio/pan-enterprise-lead-mining-update-announcement)
- [2025年1月24日更新](../../raw/_short/pan-enterprise-lead-mining-update-announcement-u-d5fcf8172d632da7.md) · [官网](https://help.aliyun.com/zh/model-studio/pan-enterprise-lead-mining-update-announcement-updated-january-24-2025)
- [2025年1月24日更新](../../raw/_short/2025-1-24-function-update-announcement-quanmiao--e6c7f49231e9e0e5.md) · [官网](https://help.aliyun.com/zh/model-studio/2025-1-24-function-update-announcement-quanmiao-light-application)
- [网络内容安全审核更新公告](../../raw/_short/network-content-security-audit-update-announceme-5ef02312469ac059.md) · [官网](https://help.aliyun.com/zh/model-studio/network-content-security-audit-update-announcement)


