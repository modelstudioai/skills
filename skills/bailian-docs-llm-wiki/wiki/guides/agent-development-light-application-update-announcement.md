# agent development light application update announcement

全妙轻应用（Quanmiao Light Application）是百炼应用广场中面向具体业务场景的一组 AI Agent，涵盖影视传媒视频理解、视频智能拆条、一键成片、泛企业 VOC/线索挖掘、电商文案写作、作文批改、网络内容安全审核等。本页汇总各轻应用的功能更新与售卖策略变更，重点整理开发者关心的可选模型、输入限制、调用方式与计费变化，便于评估接入与升级影响。完整时间线以 [全妙轻应用更新公告](../../raw/_short/light-application-update-announcement-4629117437323bd9.md) 为准。

## 公告体系与导航

更新公告分为两条线：

- **功能更新**：按应用拆分，见 [功能更新](../../raw/_short/light-application-function-update-a243a78655af9f76.md)，下含视频理解、文章风格与格式学习、电商零售推广文案写作、影视互娱剧本创作、车机/内容平台新闻热榜互动、泛企业 VOC 挖掘、泛企业线索挖掘、网络内容安全审核等子目录。
- **售卖策略更新**：商业化预告、降价、计费项调整，见 [售卖策略更新](../../raw/_short/light-application-sales-strategy-update-94dedc0fe5d8e887.md)。

## 支持的模型与能力演进

### 影视传媒视频理解

该应用整合视频处理、ASR、VLM、LLM，覆盖视频描述、结构解析、标签分类、视频问答、内容挖掘、视频检索、分析场景、营销场景 8 类应用，内置 24 个子任务模板；一次 VL 视觉理解的结果可复用于多个下游子任务（见 [2025年3月11日更新-视频理解宣传视频新增公告](../../raw/_short/march-11-2025-update-video-analysis-understandin-9058712ca9ba991f.md)）。

| 时间 | 变更 | 开发影响 |
| --- | --- | --- |
| 2025-02-18 | 上传视频格式扩增至 flv、mov、ts、avi、mkv、wmv、mpg、mp4 | 放宽素材来源 |
| 2025-02-21 | 第 3 步「文本加工」新增 **Qwen2.5-7B-1M** 选项 | 长上下文文本分析，实测效果较优 |
| 2025-02-21 | 优化第 3 步重新生成链路，减少 token 计数 | 使用「从第 3 步开始重新生成（快速）」降本 |
| 2025-07-04 | 自定义 ASR 文件支持 **SRT** 格式 | 可跳过内置 ASR，直接注入字幕 |
| 2025-07-31 | 新增 OCR 人物识别 PaaS 接口 | 自动识别影视剧出场人物 |
| 2025-08-13 | 新增「二次加工」「视频内容质检」示例 prompt | 可直接复用模板 |
| 2025-08-22 | 支持语言由 4 种扩展到 12 种（新增阿拉伯语、韩语、马来语、泰语、葡萄牙语、西班牙语、印尼语、越南语） | 多语种出海场景 |
| 2025-10-27 | 新增视觉模型 **Qwen-VL-Post**；并发上限可自主调整至 **30** | 推理更快、成本更低 |

### 其他应用

- **视频智能拆条**（2025-10-24 发布）：对新闻、节目类视频按内容切分片段，输出每段的时间轴、标题、摘要，通过 API 调用。
- **一键成片**（2025-07-31）：新增爆款视频模仿（口播文案仿写）、长改短视频剪辑；视频理解颗粒度细化到 1 秒，镜头 clip 精确到毫秒，支持自定义口播文案、扩展 TTS 音色、素材转存至 OSS。
- **泛企业 VOC 挖掘**：2025-05-30 支持标签溯源（输出标签对应的 VOC 原文与位置）；2025-11-28 新增低客单快消电商反馈、银行/保险客户服务体验、文娱评论、餐饮评论四个模板，与原有八大模板并存。
- **泛企业线索挖掘**（2025-01-24）：新增「家具购买消费者行为分析」「企业合作信息挖掘」场景示例；支持批量添加内容标签；输出格式优化为可直接粘贴进 Excel 的结构化文本；新增批处理接口。详见 [2025年1月24日更新（泛企业线索挖掘）](../../raw/_short/pan-enterprise-lead-mining-update-announcement-u-d5fcf8172d632da7.md)。
- **网络内容安全审核**（2025-01-24）：新增「文章校对场景」，含错别字检测、语病审核、标点错误审核三个维度；新增批处理接口。
- **传媒/零售文章风格与格式学习**（2025-01-24）：拆分为「分析样例文章」与「写作新文章」两段链路，支持编辑/复用最近分析结果/重新分析，提升首包响应时间并显著降低 token 消耗。
- **作文批改助手**：2025-06-27 上线，2025-07-04 新增批改模型，可按偏好选择不同批改输出结构。
- **车机网络热点信息互动问答**（2025-09-10）：新闻推荐列表提高时效性权重。
- **网络热点信息播报 MCP Server**（2025-06-06）：以 MCP 形式对外提供热点播报能力。
- **电商零售推广文案写作**（2025-05-30）：支持更多模型，含思考模型。

## 关键参数与限制

| 项 | 取值 | 来源 |
| --- | --- | --- |
| 视频上传格式 | flv / mov / ts / avi / mkv / wmv / mpg / mp4 | [2025年2月18日更新（视频理解）](../../raw/_short/updated-february-18-2025-video-analysis-eebee05e2f8a7703.md) |
| 视频大小 / 分辨率 / 时长 | < 150 MB、< 1080P、≤ 60 分钟 | 同上 |
| 补充文字素材字数 | 600 字（原 400 字，2025-02-21 起） | [2025年2月21日更新（视频理解）](../../raw/_short/updated-february-21-2025-video-analysis-8e7b1326772ddc91.md) |
| 视频理解并发 | 最高 30，可自主调整 | 全妙轻应用更新公告（2025-10-27） |
| 一键成片素材总长 | ≤ 20 分钟 | 全妙轻应用更新公告（2025-07-31） |
| 支持语言数 | 12 种 | 全妙轻应用更新公告（2025-08-22） |
| 批处理标签分隔符 | 每组标签内用 2 个空格分隔「标签名 / 标签值 / 标签含义」；组间分隔符支持 Tab、`@@@` 或自定义 | 泛企业线索挖掘 2025-01-24 公告 |

> **注意**：视频理解的 150 MB / 60 分钟限制来自 2025-02-18 公告，而 2025-07-31 一键成片已将素材总长放宽到 20 分钟——两者属于不同应用的不同约束，不要混用。接入前请以对应应用控制台的当前校验规则为准。

## 使用方式

1. **控制台效果调试**：进入应用广场 → 对应全妙轻应用 → 效果调试页，选择场景模板与模型（如通义千问-Max、Qwen2.5-7B-1M），上传素材、配置标签或 prompt，点击「开始挖掘 / 开始审核 / 立即写作」。视频理解为分步链路，第 3 步「文本加工」可单独选择 LLM 并快速重跑。
2. **同步 API**：应用页面顶部切换到 **API** 页签获取调用示例。
3. **批处理 API**：适用于批量文件或长文本。提交后后台创建任务并返回任务 ID，需**轮询任务状态**直至结束再取结果。泛企业线索挖掘、网络内容安全审核均已提供 Java / Python 示例代码（Java 通过 Maven 引入 SDK 依赖）。
4. **MCP 接入**：网络热点信息播报能力可通过百炼 MCP 市场的 MCP Server 集成到自有 Agent。

> **注意**：[2025年1月24日更新（网络内容安全审核）](../../raw/_short/2025-1-24-function-update-announcement-quanmiao--e6c7f49231e9e0e5.md) 中给出的 Maven 依赖名写作 `alibababcloud-quanmiaolightapp20240801`，与常见 `alibabacloud-*` 命名不一致，疑为文档笔误；请以控制台 API 页签生成的实际依赖坐标为准。

## 计费与售卖策略变更

- **2024-12-20 商业化预告**：视频理解应用计划于 2025 年 1 月中旬开启商业化，见 [2024年12月20日更新-视频理解商业化预告](../../raw/_short/update-2024-12-20-ai-quanmiao-video-understandin-1927b9ca6755fd07.md)。
- **2025-02-18 降价**（生效时间 2025-02-18 00:00:00 北京时间）：「大模型推理 - 按实际消耗 token 量后付费」计费项中，Qwen-Max 对齐基模最新价格，**输入 0.0024 元/千 token，输出 0.0096 元/千 token**，见 [2025年2月18日更新-视频理解调用降价公告](../../raw/_short/update-february-18-2025-video-understanding-call-b07135295b8bbd6c.md)。
- **2025-02-21 计费优化**：第 3 步「从第 3 步开始重新生成（快速）」减少 token 计数，直接降低重跑成本。
- **2025-10-27 成本优化**：Qwen-VL-Post 相比原视觉模型推理成本更低，可作为默认视觉模型的替代评估项。

> **注意**：上述价格为 2025-02-18 公告时点的快照，Qwen-Max 等基模价格会持续调整；实际结算请以《影视传媒视频理解计费》文档与控制台账单为准，不要在代码或成本模型中硬编码该单价。

## 开发者注意事项

- **模型选择会改变输出结构与成本**：视频理解第 3 步在 Qwen-Max 与 Qwen2.5-7B-1M 之间切换、作文批改选择不同批改模型，都会影响输出结构与 token 消耗，升级前建议做 A/B 回归。
- **输出格式已结构化**：泛企业线索挖掘输出为每行 `标签名: 值`，可直接落 Excel；若已有解析逻辑，需适配 2025-01-24 之后的格式。
- **标签溯源需额外字段**：VOC 挖掘自 2025-05-30 起每个标签附带原文与位置，下游存储 schema 需预留字段。
- **并发需显式配置**：视频理解 30 并发为「可自主调整的上限」，并非默认值，压测前先在控制台确认配额。
- **公告索引页多为目录**：电商零售推广文案写作、影视互娱剧本创作、车机/内容平台新闻热榜互动、泛企业 VOC 挖掘等更新公告页目前仅有标题或子页链接，具体变更请回到主公告的时间线表格查阅。

> **注意**：[全妙轻应用更新公告](../../raw/_short/light-application-update-announcement-4629117437323bd9.md) 中 2025 年 5 月及更早的表格内容在原始抓取中被截断，2025 年 5 月 23 日之前的变更未完整收录；另外泛企业线索挖掘 2025-01-24 公告给出的体验地址指向 `quanmiao/voc`（VOC 挖掘控制台），与线索挖掘应用入口可能不一致，建议从应用广场按名称检索进入。

## 来源文档

- [全妙轻应用更新公告](../../raw/_short/light-application-update-announcement-4629117437323bd9.md) · [官网](https://help.aliyun.com/zh/model-studio/light-application-update-announcement)
- [售卖策略更新](../../raw/_short/light-application-sales-strategy-update-94dedc0fe5d8e887.md) · [官网](https://help.aliyun.com/zh/model-studio/light-application-sales-strategy-update)
- [2025年3月11日更新-视频理解宣传视频新增公告](../../raw/_short/march-11-2025-update-video-analysis-understandin-9058712ca9ba991f.md) · [官网](https://help.aliyun.com/zh/model-studio/march-11-2025-update-video-analysis-understanding-new-announcement)
- [2025年2月18日更新-视频理解调用降价公告](../../raw/_short/update-february-18-2025-video-understanding-call-b07135295b8bbd6c.md) · [官网](https://help.aliyun.com/zh/model-studio/update-february-18-2025-video-understanding-call-price-reduction-announcement)
- [2024年12月20日更新-视频理解商业化预告](../../raw/_short/update-2024-12-20-ai-quanmiao-video-understandin-1927b9ca6755fd07.md) · [官网](https://help.aliyun.com/zh/model-studio/update-2024-12-20-ai-quanmiao-video-understanding)
- [功能更新](../../raw/_short/light-application-function-update-a243a78655af9f76.md) · [官网](https://help.aliyun.com/zh/model-studio/light-application-function-update)
- [传媒/零售文章风格与格式学习更新公告](../../raw/_short/media-retail-article-style-and-format-learning-u-41ee4716344b4303.md) · [官网](https://help.aliyun.com/zh/model-studio/media-retail-article-style-and-format-learning-update-announcement)
- [2025年1月24日更新](../../raw/_short/updated-january-24-2025-79dd9231b655c624.md) · [官网](https://help.aliyun.com/zh/model-studio/updated-january-24-2025)
- [电商零售推广文案写作更新公告](../../raw/_short/e-commerce-retail-promotion-copy-writing-update--44023e2204f1d082.md) · [官网](https://help.aliyun.com/zh/model-studio/e-commerce-retail-promotion-copy-writing-update-announcement)
- [影视互娱剧本创作更新公告](../../raw/_short/announcement-on-update-of-film-and-television-mu-df06aec55b2848ba.md) · [官网](https://help.aliyun.com/zh/model-studio/announcement-on-update-of-film-and-television-mutual-entertainment-script-creation)
- [影视传媒视频理解更新公告](../../raw/_short/film-and-television-media-video-understanding-up-8e53736d71cc6cc6.md) · [官网](https://help.aliyun.com/zh/model-studio/film-and-television-media-video-understanding-update-announcement)
- [2025年2月21日更新](../../raw/_short/updated-february-21-2025-video-analysis-8e7b1326772ddc91.md) · [官网](https://help.aliyun.com/zh/model-studio/updated-february-21-2025-video-analysis)
- [2025年2月18日更新](../../raw/_short/updated-february-18-2025-video-analysis-eebee05e2f8a7703.md) · [官网](https://help.aliyun.com/zh/model-studio/updated-february-18-2025-video-analysis)
- [车机/内容平台新闻热榜互动更新公告](../../raw/_short/car-machine-content-platform-news-hot-list-inter-949ecae077f1d86f.md) · [官网](https://help.aliyun.com/zh/model-studio/car-machine-content-platform-news-hot-list-interactive-update-announcement)
- [泛企业VOC挖掘更新公告](../../raw/_short/pan-enterprise-voc-mining-update-announcement-86eceaaf41130013.md) · [官网](https://help.aliyun.com/zh/model-studio/pan-enterprise-voc-mining-update-announcement)
- [泛企业线索挖掘更新公告](../../raw/_short/pan-enterprise-lead-mining-update-announcement-3d3c12e5da69f4a6.md) · [官网](https://help.aliyun.com/zh/model-studio/pan-enterprise-lead-mining-update-announcement)
- [2025年1月24日更新](../../raw/_short/pan-enterprise-lead-mining-update-announcement-u-d5fcf8172d632da7.md) · [官网](https://help.aliyun.com/zh/model-studio/pan-enterprise-lead-mining-update-announcement-updated-january-24-2025)
- [网络内容安全审核更新公告](../../raw/_short/network-content-security-audit-update-announceme-5ef02312469ac059.md) · [官网](https://help.aliyun.com/zh/model-studio/network-content-security-audit-update-announcement)
- [2025年1月24日更新](../../raw/_short/2025-1-24-function-update-announcement-quanmiao--e6c7f49231e9e0e5.md) · [官网](https://help.aliyun.com/zh/model-studio/2025-1-24-function-update-announcement-quanmiao-light-application)


