# agent development light application update announcement

全妙轻应用系列是百炼平台提供的一组场景化 AI Agent，涵盖视频理解、文案写作、VOC 挖掘、内容安全审核等多个业务领域。本文汇总了各轻应用的功能迭代、模型支持、关键参数变更及售卖策略调整，帮助开发者快速了解产品演进并做出集成决策。

---

## 功能模块总览与更新动态

根据 [全妙轻应用更新公告](../../raw/_short/light-application-update-announcement-4629117437323bd9.md)，当前主要功能模块及其近期重要更新如下：

### 影视传媒视频理解

该模块整合 ASR、VLM 和 LLM 能力，支持视频描述、结构解析、标签分类、视频问答等 8 大应用场景，内置 24 个子任务模板。核心更新包括：

| 时间 | 变更 |
|------|------|
| 2025-10-27 | 并发上限提高至 **30**；新增视觉模型 **Qwen-VL-Post**（推理更快、成本更低） |
| 2025-10-24 | **视频智能拆条**正式发布，输出片段时间轴、标题、摘要 |
| 2025-08-22 | 支持语言从 4 种扩展至 **12 种**（新增阿拉伯语、韩语、马来语、泰语等） |
| 2025-07-31 | 新增 OCR 人物识别 PaaS 接口 |
| 2025-07-04 | 自定义 ASR 文件增加 **SRT 格式**支持 |
| 2025-02-21 | 文本加工步骤新增 **Qwen2.5-7B-1M** 模型选项；补充文字素材输入上限从 400 字扩至 **600 字** |
| 2025-02-18 | 上传视频格式扩增（flv/mov/ts/avi/mkv/wmv/mpg/mp4） |

详细功能说明参见 [2025年2月21日更新](../../raw/_short/updated-february-21-2025-video-analysis-8e7b1326772ddc91.md) 和 [2025年2月18日更新](../../raw/_short/updated-february-18-2025-video-analysis-eebee05e2f8a7703.md)。

### 泛企业 VOC 挖掘 / 线索挖掘

- **2025-11-28**：新增低客单快消电商反馈、银行/保险客服体验分析、文娱评论分析、餐饮用户评论分析四个场景模板（总计 12 个）。
- **2025-05-30**：支持标签溯源，每个标签可输出 VOC 原文及位置。
- **2025-01-24**：新增消费者行为分析和企业合作信息挖掘场景示例；支持批量添加内容标签（分隔符支持 Tab / `@@@` / 自定义）；输出格式优化为 `标签名: 值`，可直接粘贴到 Excel；新增批处理 API（Java/Python SDK）。

详见 [2025年1月24日更新（泛企业线索挖掘）](../../raw/_short/pan-enterprise-lead-mining-update-announcement-u-d5fcf8172d632da7.md)。

### 其他模块

| 模块 | 关键更新 |
|------|----------|
| **一键成片** | 2025-07-31：爆款视频模仿、长改短视频剪辑（颗粒度细化到 1 秒）、素材总长度扩大到 20 分钟 |
| **作文批改助手** | 2025-06-27 上线；2025-07-04 新增批改模型，支持不同输出结构 |
| **电商零售推广文案写作** | 2025-05-30：支持更多模型（含思考模型） |
| **传媒/零售文章风格与格式学习** | 2025-01-24：升级学习和写作链路，减少 Token 消耗，提升首包响应时间 |
| **网络内容安全审核** | 2025-01-24：新增文章校对场景（错别字/语病/标点检测）；新增批处理 API |
| **车机网络热点信息互动问答** | 2025-09-10：时效性排序优化；2025-06-06：网络热点信息播报 MCP Server 上线 |

---

## 支持的模型

各模块可选模型汇总：

| 模型 | 适用模块 | 说明 |
|------|----------|------|
| **Qwen-Max** | 视频理解（文本加工）、线索挖掘、内容安全审核 | 通用大语言模型，价格随基模同步调整 |
| **Qwen2.5-7B-1M** | 视频理解（文本加工） | 2025-02-21 新增，文本分析效果优，适合长上下文场景 |
| **Qwen-VL-Post** | 视频理解（视觉理解） | 2025-10-27 新增，影视作品描述专用，推理速度更快、成本更低 |
| 思考模型 | 电商零售推广文案写作 | 2025-05-30 起支持 |

---

## 关键参数与限制

### 视频上传约束

根据 [2025年2月18日更新](../../raw/_short/updated-february-18-2025-video-analysis-eebee05e2f8a7703.md)：

- **格式**：flv、mov、ts、avi、mkv、wmv、mpg、mp4
- **大小**：< 150 MB
- **分辨率**：< 1080P
- **时长**：≤ 60 分钟

> **注意**：一键成片模块的素材总长度上限为 20 分钟（2025-07-31 更新），与视频理解模块的 60 分钟上限不同，请根据实际使用的模块确认限制。

### 并发与计费

- 视频理解并发上限：**30**（用户可自主调整，2025-10-27 生效）。
- Qwen-Max 推理价格（2025-02-18 生效）：输入 **0.0024 元/千 token**，输出 **0.0096 元/千 token**。详见 [2025年2月18日更新-视频理解调用降价公告](../../raw/_short/update-february-18-2025-video-understanding-call-b07135295b8bbd6c.md)。
- 视频理解第三步"从第3步开始重新生成（快速）"可减少重复 Token 计费。

### 文本输入限制

- 视频理解补充文字素材：**600 字**（原 400 字，2025-02-21 扩增）。
- 线索挖掘批量标签输入：每行一组，标签名/标签值/含义之间用 2 个空格隔开。

---

## 使用方式

### 控制台体验

所有轻应用均可通过百炼控制台 **应用广场 → 全妙系列** 进入对应产品页面，在"效果调试"面板中配置参数并实时预览结果。

### API 调用

多个模块已支持 **批处理 API**，调用流程：

1. 提交待处理文件或多段文本，后台创建异步任务。
2. 使用返回的 **任务 ID** 轮询任务状态。
3. 任务结束后获取结果。

SDK 支持 Java 和 Python，Maven 依赖为 `alibababcloud-quanmiaolightapp20240801`。在应用页面顶部切换至 **API → 批处理 API** 页签可获取代码示例。

### MCP Server

网络热点信息播报已上线 MCP Server，可在百炼 MCP 市场中直接接入。

---

## 注意事项

> **注意**：视频理解商业化于 2025 年 1 月中旬正式开启（预告发布于 2024-12-20），此后所有调用均按量计费。早期文档中提及的免费体验额度可能已失效，请以控制台实际显示为准。

> **注意**：部分功能更新公告（如电商零售推广文案写作、影视互娱剧本创作、车机/内容平台新闻热榜互动）的原始文档仅包含标题而无具体变更内容，实际功能细节请参考对应产品的控制台说明或联系技术支持。

> **注意**：Qwen-Max 的价格会随基础模型调价同步变动，上述 0.0024/0.0096 元/千 token 为 2025-02-18 生效价格，后续可能进一步调整，建议定期查看 [售卖策略更新](../../raw/_short/light-application-sales-strategy-update-94dedc0fe5d8e887.md) 页面获取最新信息。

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


