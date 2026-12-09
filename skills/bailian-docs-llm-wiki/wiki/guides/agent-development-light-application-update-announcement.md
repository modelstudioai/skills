# agent development light application update announcement

全妙轻应用是百炼平台 Agent 开发模块下的一组场景化 AI Agent，覆盖视频理解、文案写作、VOC/线索挖掘、内容安全审核等能力。本页汇总各轻应用的功能迭代与售卖策略变更，便于开发者跟踪模型选项、输入限制、API 能力和计费口径的变化。完整时间线以 [全妙轻应用更新公告](../../raw/_short/light-application-update-announcement-4629117437323bd9.md) 为准。

## 一、支持的模型与功能矩阵

| 轻应用 | 关键能力 | 可选模型 / 新增模型 |
| --- | --- | --- |
| 影视传媒视频理解 | 视频描述、结构解析、标签分类、视频问答、内容挖掘、检索、分析、营销共 8 大应用，内置 24 个子任务模板；一次 VL 视觉理解可复用完成多个下游子任务 | Qwen-Max、Qwen2.5-7B-1M（2025-02-21 新增）、Qwen-VL-Post（2025-10-27 新增，推理更快、成本更低） |
| 视频智能拆条 | 按内容对新闻/节目视频拆分片段，输出时间轴、标题、摘要 | — |
| 一键成片 | 爆款视频模仿（口播文案仿写）、长改短视频剪辑 | TTS 系统语音已扩展 |
| 泛企业 VOC 挖掘 | 标签抽取 + 标签溯源（输出原文与位置），12 个场景模板 | — |
| 泛企业线索挖掘 | 客户画像标签挖掘、批量标签录入、批处理 API | 通义千问-Max |
| 网络内容安全审核 | 错别字检测、语病审核、标点错误审核；文章校对场景 | 通义千问-Max |
| 电商零售推广文案写作 | 推广文案生成 | 2025-05-30 起支持更多模型（含思考模型） |
| 传媒/零售文章风格与格式学习 | 样例文章风格学习 → 新文章写作两段式链路 | — |
| 作文批改助手 | 语法/拼写/诗词典故检查，结构化评分评语与修改建议 | 2025-07-04 新增批改模型，可按偏好选择输出结构 |
| 车机网络热点信息互动问答 | 新闻推荐列表（时效性权重已提高） | — |
| 网络热点信息播报 MCP Server | 以 MCP Server 形式对外提供热点播报能力 | — |

## 二、关键参数与限制

### 影视传媒视频理解

上传约束见 [2025年2月18日更新](../../raw/_short/updated-february-18-2025-video-analysis-eebee05e2f8a7703.md)：

- **格式**：flv、mov、ts、avi、mkv、wmv、mpg、mp4
- **大小**：< 150 MB
- **分辨率**：< 1080P
- **时长**：≤ 60 分钟
- **补充文字素材**（第 2 步可选项，辅助模型理解视频，如影视剧名称）：上限由 400 字扩至 **600 字**
- **ASR 自定义文件**：2025-07-04 起支持 SRT 格式
- **语言**：2025-08-22 由 4 种扩展至 12 种（新增阿拉伯语、韩语、马来语、泰语、葡萄牙语、西班牙语、印尼语、越南语）
- **并发**：2025-10-27 起用户可自主调整至最高 **30 并发**
- **OCR 人物识别**：2025-07-31 新增 PaaS 接口，自动识别影视剧出场人物

> **注意**：视频理解的「时长 ≤ 60 分钟」与一键成片的「素材总长度扩大到 20 分钟」（2025-07-31）属于不同轻应用的独立限制，不要混用。调用前请以对应控制台的实际校验为准。

### 一键成片（2025-07-31）

- 视频理解颗粒度细化到 **1 秒**，镜头 clip 精确到 **毫秒**
- 支持用户自定义口播文案、去脏镜头
- 视频素材转存至 OSS
- 素材总长度上限 **20 分钟**

### 泛企业线索挖掘 / VOC 挖掘

- 批量标签分隔符支持 **制表符 Tab**（Excel 友好）、`@@@` 或自定义；每组标签内用 **2 个空格** 隔开标签名、标签值、标签含义
- 挖掘结果输出为每行一条 `标签名: 值`，可直接粘贴进 Excel
- VOC 挖掘支持标签溯源（返回原文及位置）

## 三、使用方式

### 控制台调试

统一入口为百炼控制台 **应用广场 → 全妙系列 → 查看详情**，在「效果调试」页配置模型、场景模板与输入素材后触发执行。视频理解为分步链路：视觉理解 → 补充素材 → 文本加工；在第 3 步结果页底部可点击 **从第 3 步开始重新生成（快速）**，该链路已优化 token 计数以降低费用（详见 [2025年2月21日更新](../../raw/_short/updated-february-21-2025-video-analysis-8e7b1326772ddc91.md)）。

### API 调用

- **同步 API**：应用页面顶部切换到 **API** 页签获取调用示例。
- **批处理 API**：泛企业线索挖掘、网络内容安全审核均已提供。输入待处理文件或多段文本后，后台创建任务并返回任务 ID，调用方轮询任务状态直至结束后取回结果。SDK 依赖为 `alibababcloud-quanmiaolightapp20240801`（配合 `lombok`），控制台提供 Java / Python 代码示例，具体接入方式参见 [2025年1月24日更新](../../raw/_short/2025-1-24-function-update-announcement-quanmiao--e6c7f49231e9e0e5.md)。
- **视频智能拆条**：2025-10-24 正式发布，通过控制台调用 API 体验。
- **MCP**：网络热点信息播报已上线 MCP Server，可在 MCP 市场直接接入。

## 四、计费与售卖策略

- **商业化时间**：视频理解于 2025 年 1 月中旬正式开启商业化（预告发布于 2024-12-20）。
- **降价（生效时间 2025-02-18 00:00:00 北京时间）**：随基础模型调价，视频理解「大模型推理 - 按实际消耗 token 量后付费」中的 Qwen-Max 对齐基模价格：**输入 0.0024 元/千 token，输出 0.0096 元/千 token**。在第 3 步「文本加工」的「选择大语言模型」下拉中选择「通义千问-Max」即适用该价格。
- **计费口径优化**：第 3 步「快速重新生成」链路减少 token 计数；文章风格与格式学习升级链路后大幅降低创作阶段的大模型 token 消耗，并提升首包响应时间。
- 历史公告索引见 [售卖策略更新](../../raw/_short/light-application-sales-strategy-update-94dedc0fe5d8e887.md)。

> **注意**：上述 Qwen-Max 单价为 2025-02-18 公告快照，基础模型价格会持续调整。集成前请以《影视传媒视频理解计费》文档和控制台实时报价为准，不要在代码中硬编码单价。

## 五、注意事项

1. **模板优先**：视频理解内置 24 个子任务模板，建议先基于模板改写 [prompt](prompt.md) 适配业务，再考虑完全自定义，可显著降低调试成本。
2. **两阶段 [prompt](prompt.md) 解耦**：视觉语言分析阶段的 [prompt](prompt.md) 决定「提取什么」，文本处理阶段的 prompt 决定「产出什么」。修改文本阶段 prompt 后可走第 3 步快速重生成，无需重复消耗视觉理解费用。
3. **补充素材是辅助项**：600 字上限的补充文字素材仅用于帮助模型理解视频，不替代视频本身内容。
4. **批处理为异步模型**：必须实现任务 ID 轮询与超时/失败重试逻辑，不能按同步接口方式等待返回。
5. **场景模板持续扩充**：VOC 挖掘于 2025-11-28 新增低客单快消类电商反馈、银行/保险客户服务体验分析、文化娱乐行业评论分析、餐饮用户评论分析四个模板，合计 12 个；升级前请确认所用模板 ID 是否仍为推荐版本。
6. **公告分散**：部分子应用（电商零售推广文案写作、影视互娱剧本创作、车机/内容平台新闻热榜互动、泛企业 VOC 挖掘）的独立更新公告页目前仅为占位目录，实际变更点记录在 [全妙轻应用更新公告](../../raw/_short/light-application-update-announcement-4629117437323bd9.md) 的月度表格中，排查问题时请优先查阅该总表。

## 来源文档

- [全妙轻应用更新公告](../../raw/_short/light-application-update-announcement-4629117437323bd9.md) · [官网](https://help.aliyun.com/zh/model-studio/light-application-update-announcement)
- [售卖策略更新](../../raw/_short/light-application-sales-strategy-update-94dedc0fe5d8e887.md) · [官网](https://help.aliyun.com/zh/model-studio/light-application-sales-strategy-update)
- [2025年3月11日更新-视频理解宣传视频新增公告](../../raw/_short/march-11-2025-update-video-analysis-understandin-9058712ca9ba991f.md) · [官网](https://help.aliyun.com/zh/model-studio/march-11-2025-update-video-analysis-understanding-new-announcement)
- [2025年2月18日更新-视频理解调用降价公告](../../raw/_short/update-february-18-2025-video-understanding-call-b07135295b8bbd6c.md) · [官网](https://help.aliyun.com/zh/model-studio/update-february-18-2025-video-understanding-call-price-reduction-announcement)
- [2024年12月20日更新-视频理解商业化预告](../../raw/_short/update-2024-12-20-ai-quanmiao-video-understandin-1927b9ca6755fd07.md) · [官网](https://help.aliyun.com/zh/model-studio/update-2024-12-20-ai-quanmiao-video-understanding)
- [功能更新](../../raw/_short/light-application-function-update-a243a78655af9f76.md) · [官网](https://help.aliyun.com/zh/model-studio/light-application-function-update)
- [电商零售推广文案写作更新公告](../../raw/_short/e-commerce-retail-promotion-copy-writing-update--44023e2204f1d082.md) · [官网](https://help.aliyun.com/zh/model-studio/e-commerce-retail-promotion-copy-writing-update-announcement)
- [传媒/零售文章风格与格式学习更新公告](../../raw/_short/media-retail-article-style-and-format-learning-u-41ee4716344b4303.md) · [官网](https://help.aliyun.com/zh/model-studio/media-retail-article-style-and-format-learning-update-announcement)
- [影视传媒视频理解更新公告](../../raw/_short/film-and-television-media-video-understanding-up-8e53736d71cc6cc6.md) · [官网](https://help.aliyun.com/zh/model-studio/film-and-television-media-video-understanding-update-announcement)
- [2025年1月24日更新](../../raw/_short/updated-january-24-2025-79dd9231b655c624.md) · [官网](https://help.aliyun.com/zh/model-studio/updated-january-24-2025)
- [影视互娱剧本创作更新公告](../../raw/_short/announcement-on-update-of-film-and-television-mu-df06aec55b2848ba.md) · [官网](https://help.aliyun.com/zh/model-studio/announcement-on-update-of-film-and-television-mutual-entertainment-script-creation)
- [车机/内容平台新闻热榜互动更新公告](../../raw/_short/car-machine-content-platform-news-hot-list-inter-949ecae077f1d86f.md) · [官网](https://help.aliyun.com/zh/model-studio/car-machine-content-platform-news-hot-list-interactive-update-announcement)
- [2025年2月21日更新](../../raw/_short/updated-february-21-2025-video-analysis-8e7b1326772ddc91.md) · [官网](https://help.aliyun.com/zh/model-studio/updated-february-21-2025-video-analysis)
- [2025年2月18日更新](../../raw/_short/updated-february-18-2025-video-analysis-eebee05e2f8a7703.md) · [官网](https://help.aliyun.com/zh/model-studio/updated-february-18-2025-video-analysis)
- [2025年1月24日更新](../../raw/_short/pan-enterprise-lead-mining-update-announcement-u-d5fcf8172d632da7.md) · [官网](https://help.aliyun.com/zh/model-studio/pan-enterprise-lead-mining-update-announcement-updated-january-24-2025)
- [泛企业VOC挖掘更新公告](../../raw/_short/pan-enterprise-voc-mining-update-announcement-86eceaaf41130013.md) · [官网](https://help.aliyun.com/zh/model-studio/pan-enterprise-voc-mining-update-announcement)
- [2025年1月24日更新](../../raw/_short/2025-1-24-function-update-announcement-quanmiao--e6c7f49231e9e0e5.md) · [官网](https://help.aliyun.com/zh/model-studio/2025-1-24-function-update-announcement-quanmiao-light-application)
- [泛企业线索挖掘更新公告](../../raw/_short/pan-enterprise-lead-mining-update-announcement-3d3c12e5da69f4a6.md) · [官网](https://help.aliyun.com/zh/model-studio/pan-enterprise-lead-mining-update-announcement)
- [网络内容安全审核更新公告](../../raw/_short/network-content-security-audit-update-announceme-5ef02312469ac059.md) · [官网](https://help.aliyun.com/zh/model-studio/network-content-security-audit-update-announcement)


