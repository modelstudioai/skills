# agent development light application update announcement

全妙轻应用是百炼应用广场中的一组场景化 AI Agent（视频理解、VOC 挖掘、线索挖掘、内容安全审核、文案写作等），其变更分为**功能更新**与**售卖策略更新**两条公告线。本页汇总各轻应用公告中涉及模型选型、输入限制、调用方式与计费的关键信息，便于开发者判断某项能力从何时可用、参数上限是多少。完整逐条动态见 [全妙轻应用更新公告](../../raw/_short/light-application-update-announcement-4629117437323bd9.md)。

## 公告结构

| 公告入口 | 内容范围 |
| --- | --- |
| [全妙轻应用更新公告](../../raw/_short/light-application-update-announcement-4629117437323bd9.md) | 按月汇总的全部产品动态（2025 年 5 月至 11 月） |
| [功能更新](../../raw/_short/light-application-function-update-a243a78655af9f76.md) | 按应用分册：视频理解、文章风格与格式学习、线索挖掘、VOC 挖掘、内容安全审核、电商文案写作、剧本创作、车机新闻热榜 |
| [售卖策略更新](../../raw/_short/light-application-sales-strategy-update-94dedc0fe5d8e887.md) | 商业化预告、降价公告、产品能力宣传 |

> **注意**：`电商零售推广文案写作更新公告`、`影视互娱剧本创作更新公告`、`车机/内容平台新闻热榜互动更新公告`、`泛企业VOC挖掘更新公告` 四个分册目前仅有标题占位，无正文条目；这些应用的变更需回到主公告的时间线表中查询。

## 支持的模型与能力

### 影视传媒视频理解

该应用整合视频处理、ASR、VLM、LLM 四类能力，覆盖视频描述、结构解析、标签分类、视频问答、内容挖掘、视频检索、分析场景、营销场景 8 类应用，内置 24 个子任务模板；一次 VL 视觉理解的结果可复用于多个下游子任务（见 [2025年3月11日更新-视频理解宣传视频新增公告](../../raw/_short/march-11-2025-update-video-analysis-understandin-9058712ca9ba991f.md)）。

| 模型 / 能力 | 生效时间 | 说明 |
| --- | --- | --- |
| Qwen-VL-Post（视觉模型） | 2025-10-27 | 面向影视作品描述，推理更快、成本更低 |
| Qwen2.5-7B-1M（第 3 步文本加工） | 2025-02-21 | 长文本分析效果较优，作为可选项加入下拉列表 |
| 通义千问-Max（第 3 步文本加工） | 长期可选 | 价格随基模调整，见下文计费章节 |
| OCR 人物识别 PaaS 接口 | 2025-07-31 | 自动识别影视剧出场人物信息 |
| 自定义 ASR 文件支持 SRT | 2025-07-04 | 在“自动语音识别设置”处上传 |
| 多语言扩展 | 2025-08-22 | 由 4 种扩至 12 种，新增阿拉伯语、韩语、马来语、泰语、葡萄牙语、西班牙语、印尼语、越南语 |
| 示例 prompt | 2025-08-13 | 新增“二次加工”“视频内容质检”场景 |

### 其他应用的模型/能力变更

- **泛企业 VOC 挖掘**：2025-05-30 支持标签溯源（每个标签输出 VOC 原文与位置）；2025-11-28 在原有八大模板基础上新增低客单快消类电商反馈、银行/保险客户服务体验分析、文化娱乐行业评论分析、餐饮用户评论分析四个模板。
- **电商零售推广文案写作**：2025-05-30 起支持更多模型，含思考模型。
- **作文批改助手**：2025-06-27 上线；2025-07-04 新增批改模型，可按偏好选择不同批改输出结构。
- **视频智能拆条**：2025-10-24 正式发布，对新闻/节目视频按内容切分片段，输出时间轴、标题、摘要，通过控制台调用 API。
- **一键成片**：2025-07-31 新增爆款视频模仿（口播文案仿写）、长改短视频剪辑（自定义口播文案、扩展 TTS 音色、素材转存 OSS、去脏镜头）。
- **车机网络热点信息互动问答**：2025-09-10 提高新闻推荐列表的时效性权重。
- **网络热点信息播报 MCP Server**：2025-06-06 上线，可在 MCP 市场接入。

## 关键参数与限制

| 项目 | 取值 | 来源 |
| --- | --- | --- |
| 视频上传格式 | flv、mov、ts、avi、mkv、wmv、mpg、mp4 | 2025-02-18 视频理解功能更新 |
| 视频文件大小 | < 150 MB | 同上 |
| 视频分辨率 | < 1080P | 同上 |
| 视频时长 | ≤ 60 分钟 | 同上 |
| 补充文字素材字数 | 600 字（原 400 字） | 2025-02-21 视频理解功能更新 |
| 视频理解并发上限 | 用户可自主调整至最高 30 并发 | 2025-10-27 主公告 |
| 一键成片素材总长度 | 20 分钟 | 2025-07-31 主公告 |
| 一键成片理解/剪辑粒度 | 视频理解细化到 1 秒，镜头 clip 精确到毫秒 | 2025-07-31 主公告 |

上传限制原文见 [2025年2月18日更新](../../raw/_short/updated-february-18-2025-video-analysis-eebee05e2f8a7703.md)，字数与模型变更见 [2025年2月21日更新](../../raw/_short/updated-february-21-2025-video-analysis-8e7b1326772ddc91.md)。

> **注意**：150 MB / 1080P / 60 分钟为 2025-02-18 公告口径，此后视频理解经历多轮迭代（并发提升、Qwen-VL-Post 上线）但未同步修订该限制说明；一键成片的 20 分钟素材上限属于另一应用，不要与视频理解的 60 分钟混用。接入前请以控制台上传校验与最新计费/使用文档为准。

## 使用方式

### 控制台效果调试

- **视频理解**：分步执行，第 3 步“文本加工”在“选择大语言模型”下拉框中选择模型；结果页底部提供 **从第3步开始重新生成（快速）** 按钮，走优化链路以减少 token 计数。
- **文章风格与格式学习**（2025-01-24 起）：拆成“学习样例文章”和“写作新文章”两段。左侧面板含“学习到的文章特点”（支持编辑 / 使用最近的分析结果 / 重新分析）、写作主题、参考素材、**允许使用互联网搜索（自动添加素材）** 复选框；右侧输出行文风格、文章结构、写作技巧、高频用语等维度分析，底部显示字数与 token 消耗。详见 [2025年1月24日更新](../../raw/_short/updated-january-24-2025-79dd9231b655c624.md)。
- **内容安全审核**：文章校对场景提供错别字检测、语病审核、标点错误审核三个维度，输出按维度列出错误与修改建议。

### 批量标签输入（线索挖掘）

在“设置内容标签 → 线索标签定义”中点击 **批量输入**：

- 每行一组标签，组内用 **2 个空格** 依次隔开「标签名」「标签值」「标签含义」；
- 分隔符支持 **制表符 Tab**（适配 Excel）、`@@@` 或自定义；
- 粘贴后先点 **识别结果并在左侧预览**，确认无误再点 **确认**。

挖掘结果按每行 `标签名: 值` 输出（如 `客户信息: 女性`），可直接复制粘贴进 Excel。以上细节见泛企业线索挖掘的 [2025年1月24日更新](../../raw/_short/pan-enterprise-lead-mining-update-announcement-u-d5fcf8172d632da7.md)。

### 批处理 API

线索挖掘与网络内容安全审核均在 2025-01-24 增加批处理接口，调用模式一致：

1. 提交待处理文件或多段文本，后台创建任务并返回任务 ID；
2. 用任务 ID 轮询任务状态；
3. 任务结束后拉取结果。

在应用页面顶部切换 **API → 批处理API**，可获取 Java / Python SDK 示例代码（含 Maven 依赖）。内容安全审核的示例依赖 `alibababcloud-quanmiaolightapp20240801` 与 `lombok`，使用 `com.aliyun.sdk` 相关包，见 [2025年1月24日更新](../../raw/_short/2025-1-24-function-update-announcement-quanmiao--e6c7f49231e9e0e5.md)。

> **注意**：上述 Maven 坐标 `alibababcloud-quanmiaolightapp20240801` 在原文中即为此拼写，疑为 `alibabacloud-...` 的笔误；直接复制可能导致依赖解析失败，请以控制台代码示例或 SDK 仓库中的实际 artifactId 为准。

> **注意**：线索挖掘公告给出的体验地址指向 `#/app/app-market/quanmiao/voc`，与泛企业 VOC 挖掘控制台路径相同。二者为不同轻应用，跳转后请确认页面标题，避免在错误应用中调试。

## 计费与售卖策略

| 时间 | 变更 | 要点 |
| --- | --- | --- |
| 2024-12-20 | 商业化预告 | 视频理解计划于 2025 年 1 月中旬开启商业化 |
| 2025-02-18 00:00:00（北京时间） | Qwen-Max 降价 | 输入 0.0024 元/千 token，输出 0.0096 元/千 token，对齐基模最新价 |
| 2025-02-21 | 第 3 步计费优化 | 重新生成链路减少 token 计数，使用“从第3步开始重新生成（快速）” |

降价口径与生效时间见 [2025年2月18日更新-视频理解调用降价公告](../../raw/_short/update-february-18-2025-video-understanding-call-b07135295b8bbd6c.md)，商业化背景见 [2024年12月20日更新-视频理解商业化预告](../../raw/_short/update-2024-12-20-ai-quanmiao-video-understandin-1927b9ca6755fd07.md)。

> **注意**：0.0024 / 0.0096 元/千 token 是 2025-02-18 的快照价，公告明确“随基础模型降价而降价”，后续 Qwen-Max 若再调价则该数值即过时；成本估算请以《影视传媒视频理解计费》文档与控制台账单为准。另需注意 Qwen2.5-7B-1M 与 Qwen-VL-Post 的单价不在该公告范围内。

## 注意事项汇总

- 视频理解的“视觉语言分析”和“文本处理”两阶段均可自定义 prompt：前者控制关注/提取的视频特征，后者控制抽取、写作、分析任务；一次视觉理解结果可复用于多个下游子任务，避免重复调用 VL 产生额外费用。
- 补充文字素材（如影视剧名称）为可选项，仅辅助模型理解，超出 600 字会被截断或拒绝。
- 并发上限 30 需用户自主调整，并非默认值；批量任务建议配合批处理 API 的任务轮询模式，而非同步高并发调用。
- 主公告中 2025 年 5 月 23 日及更早的条目在原文中被截断，如需完整历史变更请查阅线上原始公告页面。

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
- [泛企业线索挖掘更新公告](../../raw/_short/pan-enterprise-lead-mining-update-announcement-3d3c12e5da69f4a6.md) · [官网](https://help.aliyun.com/zh/model-studio/pan-enterprise-lead-mining-update-announcement)
- [2025年1月24日更新](../../raw/_short/pan-enterprise-lead-mining-update-announcement-u-d5fcf8172d632da7.md) · [官网](https://help.aliyun.com/zh/model-studio/pan-enterprise-lead-mining-update-announcement-updated-january-24-2025)
- [2025年1月24日更新](../../raw/_short/2025-1-24-function-update-announcement-quanmiao--e6c7f49231e9e0e5.md) · [官网](https://help.aliyun.com/zh/model-studio/2025-1-24-function-update-announcement-quanmiao-light-application)
- [网络内容安全审核更新公告](../../raw/_short/network-content-security-audit-update-announceme-5ef02312469ac059.md) · [官网](https://help.aliyun.com/zh/model-studio/network-content-security-audit-update-announcement)


