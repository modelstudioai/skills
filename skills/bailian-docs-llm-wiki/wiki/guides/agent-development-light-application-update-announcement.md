# agent development light application update announcement

全妙轻应用系列是百炼平台应用广场中的一组场景化 AI Agent，涵盖视频理解、文案写作、VOC 挖掘、内容审核等多个业务领域。本文汇总各轻应用的功能迭代与售卖策略变更，帮助开发者快速了解当前可用能力、关键参数及调用方式。完整的产品动态时间线可参阅 [全妙轻应用更新公告](../../raw/_short/light-application-update-announcement-4629117437323bd9.md)。

---

## 影视传媒视频理解

### 核心能力

影视传媒视频理解整合了视频处理、ASR（自动语音识别）、VLM（视觉语言模型）和 LLM（大语言模型），支持视频描述、结构解析、标签分类、视频问答、内容挖掘、视频检索等 8 大应用场景，内置 24 个子任务模板。用户可通过自定义 [prompt](prompt.md) 适配自身业务。详见 [2025年3月11日更新-视频理解宣传视频新增公告](../../raw/_short/march-11-2025-update-video-analysis-understandin-9058712ca9ba991f.md)。

### 支持的模型

| 阶段 | 可选模型 | 说明 |
|------|---------|------|
| 视觉理解（VL） | Qwen-VL-Post | 2025年10月新增，推理速度更快、成本更低 |
| 文本加工（LLM） | 通义千问-Max（Qwen-Max） | 输入 0.0024 元/千 token，输出 0.0096 元/千 token（2025-02-18 降价后） |
| 文本加工（LLM） | Qwen2.5-7B-1M | 2025年2月21日新增，文本分析效果优 |

> **注意**：Qwen-Max 价格以 [2025年2月18日更新-视频理解调用降价公告](../../raw/_short/update-february-18-2025-video-understanding-call-b07135295b8bbd6c.md) 为准，后续可能随基础模型继续调整，请以控制台实际计费为准。

### 关键参数与限制

- **上传格式**：flv、mov、ts、avi、mkv、wmv、mpg、mp4
- **文件大小**：< 150 MB
- **分辨率**：< 1080P
- **时长上限**：≤ 60 分钟
- **补充文字素材**：最多 600 字（原 400 字，2025-02-21 扩增）
- **并发上限**：最高 30 并发（2025-10-27 起支持用户自主调整）
- **支持语言**：12 种（含中、英、日及阿拉伯语、韩语、马来语、泰语、葡萄牙语、西班牙语、印尼语、越南语）
- **ASR 文件格式**：支持 SRT 格式（2025-07-04 新增）
- **OCR 人物识别**：通过 OCR 自动识别影视剧出场人物（2025-07-31 新增 PaaS 接口）

### 功能迭代摘要

| 日期 | 变更 |
|------|------|
| 2025-10-27 | 并发上限提高至 30；新增 Qwen-VL-Post 视觉模型 |
| 2025-08-22 | 语言从 4 种扩展至 12 种 |
| 2025-08-13 | 新增"二次加工"和"视频内容质检"示例 [prompt](prompt.md) |
| 2025-07-31 | OCR 人物识别 PaaS 接口上线 |
| 2025-07-04 | ASR 自定义文件支持 SRT 格式 |
| 2025-02-21 | 新增 Qwen2.5-7B-1M 模型；优化第 3 步 token 计费；补充素材字数扩至 600 |
| 2025-02-18 | 上传格式扩增；Qwen-Max 降价 |

详细功能变更见 [2025年2月21日更新](../../raw/_short/updated-february-21-2025-video-analysis-8e7b1326772ddc91.md) 和 [2025年2月18日更新](../../raw/_short/updated-february-18-2025-video-analysis-eebee05e2f8a7703.md)。

---

## 视频智能拆条

2025年10月24日正式发布。对新闻、节目等视频按内容进行片段拆分，输出每个片段的**时间轴、标题、摘要**。通过控制台调用 API 使用。

---

## 一键成片

2025年7月31日更新：

- **爆款视频模仿**：基于口播文案仿写进行产品营销剪辑
- **长改短视频剪辑**：视频理解颗粒度细化到 1 秒；镜头 clip 精确到毫秒；支持自定义口播文案；拓展 TTS 系统语音；素材转存至 OSS
- **素材总长度**：扩大到 20 分钟

---

## 泛企业 VOC 挖掘 / 线索挖掘

### VOC 挖掘

- 2025-11-28：新增低客单快消类电商反馈、银行/保险客户服务体验分析、文化娱乐行业评论分析、餐饮用户评论分析四个场景模板（总计 12 个模板）
- 2025-05-30：支持标签溯源，对每个标签输出 VOC 原文和位置

### 线索挖掘

2025年1月24日更新（详见 [2025年1月24日更新](../../raw/_short/pan-enterprise-lead-mining-update-announcement-u-d5fcf8172d632da7.md)）：

1. **新增场景示例**：消费者行为分析、企业合作信息挖掘
2. **批量添加内容标签**：支持 Tab / `@@@` / 自定义分隔符批量粘贴标签名、值和含义
3. **输出格式优化**：每行 `标签名: 值`，可直接复制到 Excel
4. **批处理接口**：提交文件或多段文本 → 后台创建任务 → 轮询任务 ID 获取结果；提供 Java / Python SDK 示例

---

## 传媒/零售文章风格与格式学习

2025年1月24日更新（详见 [2025年1月24日更新](../../raw/_short/updated-january-24-2025-79dd9231b655c624.md)）：

- 交互拆分为"学习样例文章"和"写作新文章"两步
- 升级学习和写作链路，提升首包响应时间，减少 Token 消耗
- 支持编辑学习结果、使用最近分析结果、重新分析
- 可选开启互联网搜索自动添加素材

---

## 电商零售推广文案写作

2025年5月30日起支持更多模型（包含思考模型）。

---

## 网络内容安全审核

2025年1月24日更新（详见 [2025年1月24日更新](../../raw/_short/2025-1-24-function-update-announcement-quanmiao--e6c7f49231e9e0e5.md)）：

- **新增文章校对场景**：检测错别字、语病、标点错误，输出修改建议
- **批处理接口**：异步任务模式，Java SDK 依赖 `alibababcloud-quanmiaolightapp20240801`

---

## 作文批改助手

2025年6月27日上线。自动分析学生作文，检查语法、拼写错误及诗词典故，生成结构化评分评语及修改建议。2025年7月4日新增批改模型选项，支持用户按偏好选择不同输出结构。

---

## 车机网络热点信息互动问答

- 2025-09-10：时效性排序优化，提高新闻实时性权重
- 2025-06-06：网络热点信息播报 MCP Server 上线

---

## 使用方式

所有轻应用均可通过百炼控制台 **应用广场 → 全妙系列** 进入对应产品页面：

1. **在线调试**：在"效果调试"页面配置参数、上传素材、选择模型后运行
2. **API 调用**：切换到"API"页签获取调用代码（Java / Python SDK）
3. **批处理 API**：适用于大批量文本/文件处理场景，异步任务 + 轮询模式

> **注意**：影视传媒视频理解于 2025 年 1 月中旬正式商业化（参见 [2024年12月20日更新-视频理解商业化预告](../../raw/_short/update-2024-12-20-ai-quanmiao-video-understandin-1927b9ca6755fd07.md)），调用将产生费用，请关注各应用的计费文档。

## 来源文档

- [售卖策略更新](../../raw/_short/light-application-sales-strategy-update-94dedc0fe5d8e887.md) · [官网](https://help.aliyun.com/zh/model-studio/light-application-sales-strategy-update)
- [全妙轻应用更新公告](../../raw/_short/light-application-update-announcement-4629117437323bd9.md) · [官网](https://help.aliyun.com/zh/model-studio/light-application-update-announcement)
- [2025年2月18日更新-视频理解调用降价公告](../../raw/_short/update-february-18-2025-video-understanding-call-b07135295b8bbd6c.md) · [官网](https://help.aliyun.com/zh/model-studio/update-february-18-2025-video-understanding-call-price-reduction-announcement)
- [2025年3月11日更新-视频理解宣传视频新增公告](../../raw/_short/march-11-2025-update-video-analysis-understandin-9058712ca9ba991f.md) · [官网](https://help.aliyun.com/zh/model-studio/march-11-2025-update-video-analysis-understanding-new-announcement)
- [2024年12月20日更新-视频理解商业化预告](../../raw/_short/update-2024-12-20-ai-quanmiao-video-understandin-1927b9ca6755fd07.md) · [官网](https://help.aliyun.com/zh/model-studio/update-2024-12-20-ai-quanmiao-video-understanding)
- [功能更新](../../raw/_short/light-application-function-update-a243a78655af9f76.md) · [官网](https://help.aliyun.com/zh/model-studio/light-application-function-update)
- [传媒/零售文章风格与格式学习更新公告](../../raw/_short/media-retail-article-style-and-format-learning-u-41ee4716344b4303.md) · [官网](https://help.aliyun.com/zh/model-studio/media-retail-article-style-and-format-learning-update-announcement)
- [电商零售推广文案写作更新公告](../../raw/_short/e-commerce-retail-promotion-copy-writing-update--44023e2204f1d082.md) · [官网](https://help.aliyun.com/zh/model-studio/e-commerce-retail-promotion-copy-writing-update-announcement)
- [2025年1月24日更新](../../raw/_short/updated-january-24-2025-79dd9231b655c624.md) · [官网](https://help.aliyun.com/zh/model-studio/updated-january-24-2025)
- [影视互娱剧本创作更新公告](../../raw/_short/announcement-on-update-of-film-and-television-mu-df06aec55b2848ba.md) · [官网](https://help.aliyun.com/zh/model-studio/announcement-on-update-of-film-and-television-mutual-entertainment-script-creation)
- [影视传媒视频理解更新公告](../../raw/_short/film-and-television-media-video-understanding-up-8e53736d71cc6cc6.md) · [官网](https://help.aliyun.com/zh/model-studio/film-and-television-media-video-understanding-update-announcement)
- [2025年2月21日更新](../../raw/_short/updated-february-21-2025-video-analysis-8e7b1326772ddc91.md) · [官网](https://help.aliyun.com/zh/model-studio/updated-february-21-2025-video-analysis)
- [车机/内容平台新闻热榜互动更新公告](../../raw/_short/car-machine-content-platform-news-hot-list-inter-949ecae077f1d86f.md) · [官网](https://help.aliyun.com/zh/model-studio/car-machine-content-platform-news-hot-list-interactive-update-announcement)
- [2025年2月18日更新](../../raw/_short/updated-february-18-2025-video-analysis-eebee05e2f8a7703.md) · [官网](https://help.aliyun.com/zh/model-studio/updated-february-18-2025-video-analysis)
- [泛企业VOC挖掘更新公告](../../raw/_short/pan-enterprise-voc-mining-update-announcement-86eceaaf41130013.md) · [官网](https://help.aliyun.com/zh/model-studio/pan-enterprise-voc-mining-update-announcement)
- [泛企业线索挖掘更新公告](../../raw/_short/pan-enterprise-lead-mining-update-announcement-3d3c12e5da69f4a6.md) · [官网](https://help.aliyun.com/zh/model-studio/pan-enterprise-lead-mining-update-announcement)
- [2025年1月24日更新](../../raw/_short/pan-enterprise-lead-mining-update-announcement-u-d5fcf8172d632da7.md) · [官网](https://help.aliyun.com/zh/model-studio/pan-enterprise-lead-mining-update-announcement-updated-january-24-2025)
- [网络内容安全审核更新公告](../../raw/_short/network-content-security-audit-update-announceme-5ef02312469ac059.md) · [官网](https://help.aliyun.com/zh/model-studio/network-content-security-audit-update-announcement)
- [2025年1月24日更新](../../raw/_short/2025-1-24-function-update-announcement-quanmiao--e6c7f49231e9e0e5.md) · [官网](https://help.aliyun.com/zh/model-studio/2025-1-24-function-update-announcement-quanmiao-light-application)


