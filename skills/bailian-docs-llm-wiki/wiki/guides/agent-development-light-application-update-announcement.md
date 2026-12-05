# agent development light application update announcement

全妙轻应用系列是百炼平台提供的一组场景化 AI Agent，涵盖视频理解、文案写作、VOC 挖掘、内容安全审核等多个业务领域。本文汇总各轻应用的功能迭代与售卖策略变更，帮助开发者快速了解最新能力边界和接入方式。

## 核心功能模块概览

### 影视传媒视频理解

该模块整合 ASR、VLM 和 LLM 能力，支持视频描述、结构解析、标签分类、视频问答等 8 大应用场景，内置 24 个子任务模板。详见 [2025年3月11日更新-视频理解宣传视频新增公告](../../raw/_short/march-11-2025-update-video-analysis-understandin-9058712ca9ba991f.md)。

**关键参数与限制：**
- 上传格式：flv、mov、ts、avi、mkv、wmv、mpg、mp4
- 文件大小 ≤ 150 MB，分辨率 < 1080P，时长 ≤ 60 分钟
- 补充文字素材输入上限：600 字（原 400 字）
- 并发上限：最高 30（用户可自主调整）
- 支持语言：12 种（含中、英、阿拉伯语、韩语、马来语、泰语等）
- 自定义 ASR 文件支持 SRT 格式

**模型选择：**
- 视觉模型：Qwen-VL-Post（推理更快、成本更低）
- 文本加工模型：通义千问-Max、Qwen2.5-7B-1M 等

> **注意**：[2025年2月18日更新](../../raw/_short/updated-february-18-2025-video-analysis-eebee05e2f8a7703.md) 中标注视频大小限制为 150 MB / 60 分钟，而主公告中一键成片模块素材总长度已扩大到 20 分钟，两者属于不同功能入口，请勿混淆。

### 泛企业 VOC 挖掘 / 线索挖掘

支持从对话或评论文本中提取结构化标签，输出客户画像、消费行为等信息。截至 2025 年 11 月已覆盖 12 个场景模板（含低客单快消电商反馈、银行保险客服体验、文娱评论、餐饮评论等）。

**使用方式：**
- 控制台效果调试页面选择场景 → 上传素材 → 设置内容标签 → 开始挖掘
- 支持批量添加标签（Tab / `@@@` / 自定义分隔符）
- 输出格式为 `标签名: 值`，可直接复制到 Excel
- 支持标签溯源（输出 VOC 原文及位置）
- 提供批处理 API（Java / Python SDK），通过任务 ID 轮询获取结果

详见 [2025年1月24日更新（泛企业线索挖掘）](../../raw/_short/pan-enterprise-lead-mining-update-announcement-u-d5fcf8172d632da7.md)。

### 网络内容安全审核

支持错别字检测、语病审核、标点错误审核三个维度，新增"文章校对场景"示例。同样提供批处理 API，SDK 依赖为 `alibababcloud-quanmiaolightapp20240801`。

### 其他模块

| 模块 | 最新动态 |
|------|----------|
| 电商零售推广文案写作 | 支持更多模型（含思考模型） |
| 传媒/零售文章风格与格式学习 | 升级学习和写作链路，降低 Token 消耗 |
| 作文批改助手 | 2025年6月上线，支持多种批改输出结构 |
| 视频智能拆条 | 2025年10月发布，输出片段时间轴/标题/摘要 |
| 一键成片 | 爆款模仿、长改短剪辑，素材上限 20 分钟 |
| 车机网络热点信息互动问答 | 时效性排序优化；MCP Server 已上线 |

## 计费要点

影视传媒视频理解已于 2025 年 1 月中旬商业化。文本加工阶段按实际消耗 Token 后付费：

- **Qwen-Max**：输入 0.0024 元/千 token，输出 0.0096 元/千 token（2025-02-18 生效价格）
- Qwen2.5-7B-1M 等其他模型价格参见对应计费文档

第三步"从第3步开始重新生成（快速）"链路已优化 Token 计数，可降低重复生成费用。

## 接入方式

1. **控制台体验**：前往百炼应用广场，选择对应轻应用进入效果调试页面
2. **API 调用**：在应用页面切换至 API 标签页，获取 Java / Python SDK 示例代码
3. **批处理接口**：适用于大批量文本/文件场景，提交任务后通过任务 ID 轮询状态和结果
4. **MCP Server**：网络热点信息播报已提供 MCP Server 接入

> **注意**：部分早期公告中的控制台链接路径可能与当前版本不一致，建议统一从 [百炼应用广场](https://bailian.console.aliyun.com/#/app-market) 入口进入。

## 来源文档

- [全妙轻应用更新公告](../../raw/_short/light-application-update-announcement-4629117437323bd9.md) · [官网](https://help.aliyun.com/zh/model-studio/light-application-update-announcement)
- [售卖策略更新](../../raw/_short/light-application-sales-strategy-update-94dedc0fe5d8e887.md) · [官网](https://help.aliyun.com/zh/model-studio/light-application-sales-strategy-update)
- [2025年3月11日更新-视频理解宣传视频新增公告](../../raw/_short/march-11-2025-update-video-analysis-understandin-9058712ca9ba991f.md) · [官网](https://help.aliyun.com/zh/model-studio/march-11-2025-update-video-analysis-understanding-new-announcement)
- [2025年2月18日更新-视频理解调用降价公告](../../raw/_short/update-february-18-2025-video-understanding-call-b07135295b8bbd6c.md) · [官网](https://help.aliyun.com/zh/model-studio/update-february-18-2025-video-understanding-call-price-reduction-announcement)
- [2024年12月20日更新-视频理解商业化预告](../../raw/_short/update-2024-12-20-ai-quanmiao-video-understandin-1927b9ca6755fd07.md) · [官网](https://help.aliyun.com/zh/model-studio/update-2024-12-20-ai-quanmiao-video-understanding)
- [功能更新](../../raw/_short/light-application-function-update-a243a78655af9f76.md) · [官网](https://help.aliyun.com/zh/model-studio/light-application-function-update)
- [电商零售推广文案写作更新公告](../../raw/_short/e-commerce-retail-promotion-copy-writing-update--44023e2204f1d082.md) · [官网](https://help.aliyun.com/zh/model-studio/e-commerce-retail-promotion-copy-writing-update-announcement)
- [2025年1月24日更新](../../raw/_short/updated-january-24-2025-79dd9231b655c624.md) · [官网](https://help.aliyun.com/zh/model-studio/updated-january-24-2025)
- [传媒/零售文章风格与格式学习更新公告](../../raw/_short/media-retail-article-style-and-format-learning-u-41ee4716344b4303.md) · [官网](https://help.aliyun.com/zh/model-studio/media-retail-article-style-and-format-learning-update-announcement)
- [影视传媒视频理解更新公告](../../raw/_short/film-and-television-media-video-understanding-up-8e53736d71cc6cc6.md) · [官网](https://help.aliyun.com/zh/model-studio/film-and-television-media-video-understanding-update-announcement)
- [影视互娱剧本创作更新公告](../../raw/_short/announcement-on-update-of-film-and-television-mu-df06aec55b2848ba.md) · [官网](https://help.aliyun.com/zh/model-studio/announcement-on-update-of-film-and-television-mutual-entertainment-script-creation)
- [2025年2月21日更新](../../raw/_short/updated-february-21-2025-video-analysis-8e7b1326772ddc91.md) · [官网](https://help.aliyun.com/zh/model-studio/updated-february-21-2025-video-analysis)
- [2025年2月18日更新](../../raw/_short/updated-february-18-2025-video-analysis-eebee05e2f8a7703.md) · [官网](https://help.aliyun.com/zh/model-studio/updated-february-18-2025-video-analysis)
- [车机/内容平台新闻热榜互动更新公告](../../raw/_short/car-machine-content-platform-news-hot-list-inter-949ecae077f1d86f.md) · [官网](https://help.aliyun.com/zh/model-studio/car-machine-content-platform-news-hot-list-interactive-update-announcement)
- [泛企业VOC挖掘更新公告](../../raw/_short/pan-enterprise-voc-mining-update-announcement-86eceaaf41130013.md) · [官网](https://help.aliyun.com/zh/model-studio/pan-enterprise-voc-mining-update-announcement)
- [泛企业线索挖掘更新公告](../../raw/_short/pan-enterprise-lead-mining-update-announcement-3d3c12e5da69f4a6.md) · [官网](https://help.aliyun.com/zh/model-studio/pan-enterprise-lead-mining-update-announcement)
- [2025年1月24日更新](../../raw/_short/pan-enterprise-lead-mining-update-announcement-u-d5fcf8172d632da7.md) · [官网](https://help.aliyun.com/zh/model-studio/pan-enterprise-lead-mining-update-announcement-updated-january-24-2025)
- [网络内容安全审核更新公告](../../raw/_short/network-content-security-audit-update-announceme-5ef02312469ac059.md) · [官网](https://help.aliyun.com/zh/model-studio/network-content-security-audit-update-announcement)
- [2025年1月24日更新](../../raw/_short/2025-1-24-function-update-announcement-quanmiao--e6c7f49231e9e0e5.md) · [官网](https://help.aliyun.com/zh/model-studio/2025-1-24-function-update-announcement-quanmiao-light-application)


