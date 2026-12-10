# agent development light application update announcement

本页汇总百炼应用广场「全妙轻应用系列」（Agent Development / Application Gallery）的更新公告，覆盖功能迭代、模型选项扩展、售卖与计费策略调整三类信息。全妙轻应用是一组场景化 AI Agent（视频理解、VOC 挖掘、线索挖掘、文案写作、内容审核等），开发者可通过控制台效果调试或 API/批处理接口集成。以下内容按应用与时间线整理，便于评估版本变更对现有集成的影响。

## 公告体系

公告分为两条主线，入口分别为 [全妙轻应用更新公告](../../raw/_short/light-application-update-announcement-4629117437323bd9.md)（按月汇总的产品动态表）与 [功能更新](../../raw/_short/light-application-function-update-a243a78655af9f76.md)（按应用拆分的子公告目录）；计费与商业化相关公告集中在 [售卖策略更新](../../raw/_short/light-application-sales-strategy-update-94dedc0fe5d8e887.md)。

按应用划分的子公告目录包括：影视传媒视频理解、泛企业 VOC 挖掘、泛企业线索挖掘、传媒/零售文章风格与格式学习、电商零售推广文案写作、影视互娱剧本创作、车机/内容平台新闻热榜互动、网络内容安全审核。其中部分目录页（如电商零售推广文案写作、影视互娱剧本创作、泛企业 VOC 挖掘、车机热榜互动）目前仅为占位说明，具体变更需查阅月度汇总表。

## 功能更新时间线（2025 年）

| 日期 | 应用/模块 | 变更点 |
| --- | --- | --- |
| 11-28 | 泛企业 VOC 挖掘 | 新增 4 个场景模板（低客单快消电商反馈、银行/保险客服体验、文娱评论、餐饮评论），累计 12 个模板 |
| 10-27 | 影视传媒视频理解 | 并发上限支持自助调整至最高 30；新增视觉模型 Qwen-VL-Post |
| 10-24 | 视频智能拆条 | 正式发布，输出片段时间轴、标题、摘要，通过 API 调用 |
| 09-10 | 车机网络热点信息互动问答 | 新闻推荐列表提高时效性权重 |
| 08-22 | 影视传媒视频理解 | 支持语言由 4 种扩展至 12 种（新增阿拉伯语、韩语、马来语、泰语、葡萄牙语、西班牙语、印尼语、越南语） |
| 08-13 | 影视传媒视频理解 | 新增「二次加工」「视频内容质检」示例 [prompt](prompt.md) |
| 07-31 | 一键成片 | 爆款视频模仿、长改短剪辑（理解粒度 1s、clip 精确到毫秒）、自定义口播文案、TTS 语音扩展、素材转存 OSS；素材总长上限 20 分钟 |
| 07-31 | 影视传媒视频理解 | 新增 OCR 自动识别出场人物的 PaaS 接口能力 |
| 07-04 | 作文批改助手 / 视频理解 | 新增作文批改模型（可选批改输出结构）；自定义 ASR 文件支持 SRT |
| 06-27 | 作文批改助手 | 轻应用上线 |
| 06-06 | 网络热点信息播报 MCP Server | 上线 MCP 市场 |
| 05-30 | 泛企业 VOC 挖掘 / 电商零售推广文案写作 | 标签溯源（输出 VOC 原文与位置）；支持更多模型（含思考模型） |
| 02-21 | 影视传媒视频理解 | 文本加工新增 Qwen2.5-7B-1M；优化第 3 步 token 计费；补充素材字数 400→600 |
| 02-18 | 影视传媒视频理解 | 上传视频格式扩增；Qwen-Max 推理降价 |
| 01-24 | 文章风格与格式学习 / 泛企业线索挖掘 / 网络内容安全审核 | 交互与链路升级、批量标签与批处理接口、文章校对场景 |

## 各应用关键变更

### 影视传媒视频理解

该应用整合视频处理、ASR、VLM、LLM，形成「视觉理解 → 文本加工」的两阶段链路：一次 VL 视觉理解结果可复用于多个下游子任务。据 [2025年3月11日更新-视频理解宣传视频新增公告](../../raw/_short/march-11-2025-update-video-analysis-understandin-9058712ca9ba991f.md)，覆盖视频描述、结构解析、标签分类、视频问答、内容挖掘、视频检索、分析场景、营销场景 8 大应用，内置 24 个子任务模板，可基于模板改写 [prompt](prompt.md) 适配业务。

- **模型选项**：视觉阶段新增 Qwen-VL-Post（描述能力，推理更快、成本更低）；第 3 步「文本加工」的「选择大语言模型」下拉框可选通义千问-Max、Qwen2.5-7B-1M 等，详见 [2025年2月21日更新](../../raw/_short/updated-february-21-2025-video-analysis-8e7b1326772ddc91.md)。
- **成本优化**：文本加工结果页底部提供「从第 3 步开始重新生成（快速）」，复用视觉理解结果、减少 token 计数。
- **输入扩展**：补充文字素材（如影视剧名称）上限 600 字；自定义 ASR 文件支持 SRT；OCR 人物识别以 PaaS 接口形式提供。

### 泛企业线索挖掘 / VOC 挖掘

[2025年1月24日更新](../../raw/_short/pan-enterprise-lead-mining-update-announcement-u-d5fcf8172d632da7.md) 带来四项变更：

1. 新增「家具购买的消费者行为分析」「企业合作信息挖掘」场景示例，可在效果调试页场景 Tab 切换。
2. 批量添加内容标签：在「设置内容标签 → 批量输入」中粘贴标签，每行一组，组内用 **2 个空格** 分隔标签名、标签值、标签含义；分隔符支持 Tab（Excel）、`@@@` 或自定义，先「识别结果并在左侧预览」再确认。
3. 输出格式改为每行 `标签名: 值`，可直接复制到 Excel。
4. 新增批处理 API：提交文件或多段文本后创建任务，用任务 ID 轮询状态直至结束取回结果。

VOC 挖掘侧后续支持标签溯源（每个标签输出原文与位置），并持续扩充行业模板。

### 传媒/零售文章风格与格式学习

[2025年1月24日更新](../../raw/_short/updated-january-24-2025-79dd9231b655c624.md) 将链路拆为「学习样例文章风格/格式」与「写作新文章」两段：左侧「学习到的文章特点」支持编辑、使用最近的分析结果、重新分析；写作侧输入主题与参考素材，可勾选「允许使用互联网搜索（自动添加素材）」。右侧输出行文风格、文章结构、写作技巧、高频用语等维度分析，底部显示字数与 token 消耗。该版本同时优化首包响应时间并显著降低创作 token 消耗。

### 网络内容安全审核

[2025年1月24日更新](../../raw/_short/2025-1-24-function-update-announcement-quanmiao--e6c7f49231e9e0e5.md) 新增「文章校对场景」示例，配合通义千问-Max 使用，可配置错别字检测、语病审核、标点错误审核三个维度，输出按维度列出错误与修改建议；同时新增批处理接口（任务 ID 轮询模式）。

## 关键参数与限制

| 项 | 取值 | 来源/生效时间 |
| --- | --- | --- |
| 视频上传格式 | flv、mov、ts、avi、mkv、wmv、mpg、mp4 | 2025-02-18 |
| 视频文件大小 | < 150 MB | 2025-02-18 |
| 视频分辨率 | < 1080P | 2025-02-18 |
| 视频时长 | ≤ 60 分钟 | 2025-02-18 |
| 补充文字素材 | ≤ 600 字（原 400 字） | 2025-02-21 |
| 视频理解并发 | 最高 30，可自助调整 | 2025-10-27 |
| 视频理解支持语言 | 12 种 | 2025-08-22 |
| 一键成片素材总长 | ≤ 20 分钟 | 2025-07-31 |
| Qwen-Max 推理价格 | 输入 0.0024 元/千 token，输出 0.0096 元/千 token | 2025-02-18 |

上传格式与大小限制见 [2025年2月18日更新](../../raw/_short/updated-february-18-2025-video-analysis-eebee05e2f8a7703.md)。

> **注意**：150 MB / 1080P / 60 分钟为 2025-02-18 公告口径，后续版本（如 7 月长改短、10 月并发提升）未在原始文档中同步更新该组限制；一键成片的「素材总长 20 分钟」是另一应用的独立约束，不要与视频理解的 60 分钟混用。实际接入前请以控制台当前校验提示为准。

## 使用方式

- **控制台效果调试**：应用广场 → 全妙系列对应应用 → 查看详情 → 效果调试。典型入口路径：视频理解 `#/app/app-market/quanmiao/video-comprehend`、视频智能拆条 `.../video-strip`、VOC 与线索挖掘 `.../voc`、文章风格学习 `.../style-copy`、内容安全审核 `.../network-content-audit`、作文批改 `.../homework-correction`。
- **API 页签**：应用页面顶部切换「API」，可选择常规 API 或「批处理 API」，页面提供 Java / Python SDK 示例代码（含 Maven 依赖）并支持一键复制。
- **批处理调用模式**：提交待处理文件或多段文本 → 后台创建任务返回任务 ID → 轮询任务状态 → 任务结束后获取结果。适用于线索挖掘、内容安全审核等长文本批量场景。
- **MCP 集成**：网络热点信息播报已提供 MCP Server（MCP 市场 `quanmiao-hotnews`），可在 Agent 中直接挂载。

> **注意**：内容安全审核公告中给出的 Maven 依赖名为 `alibababcloud-quanmiaolightapp20240801`，与阿里云 SDK 常见命名 `alibabacloud-...` 不一致，疑为文档笔误；请以 API 页签生成的最新代码示例或 SDK 仓库为准。

## 售卖策略与计费变更

- **商业化时间点**：据 [2024年12月20日更新-视频理解商业化预告](../../raw/_short/update-2024-12-20-ai-quanmiao-video-understandin-1927b9ca6755fd07.md)，视频理解应用计划于 2025 年 1 月中旬开启商业化。
- **降价**：[2025年2月18日更新-视频理解调用降价公告](../../raw/_short/update-february-18-2025-video-understanding-call-b07135295b8bbd6c.md) 自北京时间 2025-02-18 00:00:00 生效，「大模型推理 - 按实际消耗 token 量后付费」中的 Qwen-Max 对齐基模价格（输入 0.0024、输出 0.0096 元/千 token）。
- **计费口径优化**：2025-02-21 起，第 3 步「快速重新生成」链路减少 token 计数；新增的 Qwen2.5-7B-1M 单独计费，需查阅《影视传媒视频理解计费》文档。

> **注意**：上述价格为 2025-02-18 公告快照，Qwen-Max 基模价格此后仍可能调整；2025-10 新增的 Qwen-VL-Post 主打更低推理成本，但原始公告未给出具体单价。成本估算请以最新计费文档与控制台账单为准，勿直接沿用本页数值。

## 集成注意事项

1. **模型选项为增量新增**，旧选项（通义千问-Max 等）仍保留；若代码中硬编码模型名，升级支持 Qwen-VL-Post / Qwen2.5-7B-1M 时需同步更新枚举与计费预估。
2. **两阶段链路可复用**：视频理解仅需一次 VL 视觉理解即可驱动多个下游文本任务，批量子任务场景应优先使用「从第 3 步开始重新生成（快速）」而非整链路重跑。
3. **批处理为异步**：必须实现任务 ID 轮询与超时/失败重试，不要按同步接口方式等待返回。
4. **批量标签格式敏感**：线索挖掘批量输入依赖「每行一组 + 组内 2 个空格」或指定分隔符，从 Excel 导出时优先使用 Tab 分隔并先预览识别结果。
5. **部分子公告目录为空壳**：电商零售推广文案写作、影视互娱剧本创作、泛企业 VOC 挖掘、车机热榜互动的独立公告页无正文，变更信息只能从月度汇总表获取。

> **注意**：泛企业线索挖掘 2025-01-24 公告中的「体验地址」指向 `#/app/app-market/quanmiao/voc`，与泛企业 VOC 挖掘控制台路径相同，两者在原始文档中未作区分；定位入口时请以应用广场中的应用名称为准。

## 来源文档

- [售卖策略更新](../../raw/_short/light-application-sales-strategy-update-94dedc0fe5d8e887.md) · [官网](https://help.aliyun.com/zh/model-studio/light-application-sales-strategy-update)
- [全妙轻应用更新公告](../../raw/_short/light-application-update-announcement-4629117437323bd9.md) · [官网](https://help.aliyun.com/zh/model-studio/light-application-update-announcement)
- [2025年2月18日更新-视频理解调用降价公告](../../raw/_short/update-february-18-2025-video-understanding-call-b07135295b8bbd6c.md) · [官网](https://help.aliyun.com/zh/model-studio/update-february-18-2025-video-understanding-call-price-reduction-announcement)
- [2024年12月20日更新-视频理解商业化预告](../../raw/_short/update-2024-12-20-ai-quanmiao-video-understandin-1927b9ca6755fd07.md) · [官网](https://help.aliyun.com/zh/model-studio/update-2024-12-20-ai-quanmiao-video-understanding)
- [电商零售推广文案写作更新公告](../../raw/_short/e-commerce-retail-promotion-copy-writing-update--44023e2204f1d082.md) · [官网](https://help.aliyun.com/zh/model-studio/e-commerce-retail-promotion-copy-writing-update-announcement)
- [功能更新](../../raw/_short/light-application-function-update-a243a78655af9f76.md) · [官网](https://help.aliyun.com/zh/model-studio/light-application-function-update)
- [2025年3月11日更新-视频理解宣传视频新增公告](../../raw/_short/march-11-2025-update-video-analysis-understandin-9058712ca9ba991f.md) · [官网](https://help.aliyun.com/zh/model-studio/march-11-2025-update-video-analysis-understanding-new-announcement)
- [2025年1月24日更新](../../raw/_short/updated-january-24-2025-79dd9231b655c624.md) · [官网](https://help.aliyun.com/zh/model-studio/updated-january-24-2025)
- [传媒/零售文章风格与格式学习更新公告](../../raw/_short/media-retail-article-style-and-format-learning-u-41ee4716344b4303.md) · [官网](https://help.aliyun.com/zh/model-studio/media-retail-article-style-and-format-learning-update-announcement)
- [影视互娱剧本创作更新公告](../../raw/_short/announcement-on-update-of-film-and-television-mu-df06aec55b2848ba.md) · [官网](https://help.aliyun.com/zh/model-studio/announcement-on-update-of-film-and-television-mutual-entertainment-script-creation)
- [影视传媒视频理解更新公告](../../raw/_short/film-and-television-media-video-understanding-up-8e53736d71cc6cc6.md) · [官网](https://help.aliyun.com/zh/model-studio/film-and-television-media-video-understanding-update-announcement)
- [2025年2月21日更新](../../raw/_short/updated-february-21-2025-video-analysis-8e7b1326772ddc91.md) · [官网](https://help.aliyun.com/zh/model-studio/updated-february-21-2025-video-analysis)
- [2025年2月18日更新](../../raw/_short/updated-february-18-2025-video-analysis-eebee05e2f8a7703.md) · [官网](https://help.aliyun.com/zh/model-studio/updated-february-18-2025-video-analysis)
- [泛企业VOC挖掘更新公告](../../raw/_short/pan-enterprise-voc-mining-update-announcement-86eceaaf41130013.md) · [官网](https://help.aliyun.com/zh/model-studio/pan-enterprise-voc-mining-update-announcement)
- [车机/内容平台新闻热榜互动更新公告](../../raw/_short/car-machine-content-platform-news-hot-list-inter-949ecae077f1d86f.md) · [官网](https://help.aliyun.com/zh/model-studio/car-machine-content-platform-news-hot-list-interactive-update-announcement)
- [2025年1月24日更新](../../raw/_short/pan-enterprise-lead-mining-update-announcement-u-d5fcf8172d632da7.md) · [官网](https://help.aliyun.com/zh/model-studio/pan-enterprise-lead-mining-update-announcement-updated-january-24-2025)
- [泛企业线索挖掘更新公告](../../raw/_short/pan-enterprise-lead-mining-update-announcement-3d3c12e5da69f4a6.md) · [官网](https://help.aliyun.com/zh/model-studio/pan-enterprise-lead-mining-update-announcement)
- [网络内容安全审核更新公告](../../raw/_short/network-content-security-audit-update-announceme-5ef02312469ac059.md) · [官网](https://help.aliyun.com/zh/model-studio/network-content-security-audit-update-announcement)
- [2025年1月24日更新](../../raw/_short/2025-1-24-function-update-announcement-quanmiao--e6c7f49231e9e0e5.md) · [官网](https://help.aliyun.com/zh/model-studio/2025-1-24-function-update-announcement-quanmiao-light-application)


