# agent development light application guidelines for use

全妙轻应用系列是百炼平台提供的一组开箱即用的 AI 应用，覆盖营销文案生成、视频理解、内容审核、数据挖掘等场景。开发者可通过控制台进行效果调试，确认效果后直接获取 API 示例代码集成到业务系统中，无需自行编排 [prompt](prompt.md) 和模型调用链路。本文汇总各轻应用的核心能力、关键参数与使用限制，帮助开发者快速选型和接入。

## 应用总览

根据 [使用指南](../../raw/_short/light-application-guidelines-for-use-9c20b0e0235f974c.md)，当前全妙轻应用系列包含以下 9 个应用：

| 应用 | 核心能力 | 默认/可选模型 |
|------|---------|-------------|
| 电商文案智能可控生成 | 7 类营销文体 + 可控式标题/摘要生成 | 千问-Max / 千问-Plus；可控式使用全妙可控式 LLM |
| 传媒/零售文章风格与格式学习 | 零代码文风学习，分析样例文章后按风格创作 | 通义千问-Max（不可修改） |
| 影视互娱剧本创作 | 交互式长篇剧本写作，内置 agent 链路保持上下文一致 | 未明确指定，接口对齐 OpenAI 标准 |
| 影视传媒视频理解 | ASR + VLM + LLM 串联的视频理解方案 | VL: 千问VL-Max-Latest 等；LLM: 千问-Max-Latest、DeepSeek-R1、Qwen3-235B-A22B 等 |
| 车机网络热点信息互动问答 | 新闻聚合播报 + 互动问答 | 未明确指定 |
| 泛企业 VOC 挖掘 | 非结构化评论/客服数据的标签化处理 | 千问-Max（默认） |
| 泛企业线索挖掘 | 从对话/通话记录中挖掘用户画像与销售线索 | 千问-Max / Plus / Max-Latest / Plus-Latest / Long |
| 网络内容安全审核 | 涉黄暴恐侵权检测 + 文档校对 | 千问-Max（默认） |
| 作文批改助手 | 作文评分评语生成，支持照片 OCR 输入 | 通义千问3-作业学习强化模型 / 作业学习校对模型V2 |

## 通用使用流程

所有轻应用遵循统一的三步工作流：

1. **进入应用**：访问[应用广场](https://bailian.console.aliyun.com/#/app-market)，找到目标应用卡片，点击"查看详情"或"立即体验"进入控制台。
2. **效果调试**：在"效果调试"页签配置输入素材、模型选择、[prompt](prompt.md) 指令等参数，点击执行按钮查看输出结果。反复调整直到满意。
3. **获取 API**：切换到"API"页签，系统自动生成与当前调试配置对应的调用代码（Java / Python），可直接复制集成。

## 各应用关键参数与限制

### 电商文案智能可控生成

详见 [电商文案智能可控生成](../../raw/_short/intelligent-and-controllable-generation-of-e-com-2b318e596c72856a.md)。

- **基础营销文案**：支持小红书笔记、商品测评、朋友圈推广、活动宣传、广告词、旅游推广、其他共 7 类文体。高级配置可设置核心技能要求、优先原则与限制约束、正面样本。
- **可控式文案**：支持生成商品标题、商品摘要、商品标题翻译，可精准控制输出字数范围。
- **计费注意**：全妙可控式 LLM 标准模型和高级模型不参与新用户限时免费，其余模型参与。

### 传媒/零售文章风格与格式学习

- **文章样例**：最多 10 篇，总字数不超过 4000 字。
- **参考素材**：最多 10 篇，总字数不超过 4000 字。
- **Token 消耗规则**：文章特点分析和学习效果测试均消耗 Token；若仅重新执行学习测试（复用已有分析结果），则分析部分不消耗 Token。

### 影视互娱剧本创作

- 支持开放式指令输入和内置引导式提问两种交互方式。
- 内置 agent 链路解决长篇剧本的上下文逻辑对齐和细节遗忘问题。
- 支持"整理剧本"功能，边写边合并到对应模块；支持下载和逐段复制。
- "开启新剧本"会清空当前所有内容，需二次确认。

### 影视传媒视频理解

详见 [影视传媒视频理解](../../raw/_short/media-video-understanding-88ff09e6c563b210.md)。这是参数最复杂的应用，关键限制如下：

**视频输入限制：**

| 模式 | 单视频大小 | 分辨率 | 时长 | 并发 |
|------|-----------|--------|------|------|
| 实时（在线） | < 200MB | < 1080P | ≤ 30 分钟 | 最多 1 并发 |
| 异步（离线） | < 450MB | < 1080P | ≤ 60 分钟（可扩展） | 默认 2 免费并发，最多扩至 10 |

> **注意**：该文档内部存在数据不一致——"效果调试"部分描述在线任务视频大小 < 512MB、时长 ≤ 60 分钟，而"API 示例"部分描述实时模式 < 200MB、≤ 30 分钟；常见问题部分又提到 < 200MB、≤ 10 分钟。建议以 API 页签中的实际接口限制为准，并在接入前通过 `GetVideoAnalysisConfig` 接口确认当前配额。

**处理流程**：视频 ASR 提取 → 切片抽帧 → VL 视觉语言分析（消耗 VL 模型 Token）→ 文本加工（消耗 LLM Token）。

**降低 Token 消耗的方法**：
- 增大抽帧间隔（`snapshotInterval` 取值 1~10），间隔越长消耗越少但理解精细度下降
- 选用小尺寸 VL/LLM 模型
- 视频自带字幕时可关闭 ASR
- 将并发控制在 2 以内（2 并发不收并发费用）

**高级功能**：支持多语言识别（中/英/法/日/中英自由说）、人物身份识别（最多 3 人，每人 1 张照片）、人脸相似度阈值（0.1~1，推荐 0.45~0.65）。

**文本加工任务**：最多添加 3 个并行文本模型任务，内置 10 大应用场景共 29 个 [prompt](prompt.md) 模板。

### 车机网络热点信息互动问答

- 官方聚合新闻播报单每 4 小时更新一次（约 00:30、04:30、08:30、12:30、16:30、20:30），覆盖科技、娱乐、经济等 8 个频道。
- 支持自定义每个频道生成的新闻数量（全量或热度前 20）。
- 互动问答支持两种数据范围：仅播报单内信息 / 允许搜索原始素材和互联网开放域。
- 个性化推荐策略需联系官方钉钉群（116015001424）以离线形式测试。

### 泛企业 VOC 挖掘 & 线索挖掘 & 网络内容安全审核

这三个应用共享相似的交互模式和 API 架构：

- **输入方式**：单条文本直接输入，或批量上传文件（VOC 挖掘支持 .xlsx/.xls/.txt/.csv/.pdf/.docx/.md，最大 20MB）。
- **标签体系**：支持自定义多级标签（VOC 挖掘支持两级，用"-"分隔），支持批量粘贴自动识别。
- **输出格式**：推荐 JSON，可通过"智能生成 JSON 格式"一键生成，KEY 需与标签一一对应。
- **API 调用模式**：均支持单条实时流式 API（SSE 协议）和批处理 API（提交任务 → 轮询任务 ID → 获取结果）。
- **线索挖掘特有参数**：任务描述最多 500 字，标签名称限 20 字符，标签含义和取值限 2000 字符。批量输入支持 Tab / @@@ / 自定义分隔符。

### 作文批改助手

- **年级范围**：初一至高三共 6 个年级。
- **输入方式**：直接输入文字，或上传作文照片由 VL 模型 OCR 提取（默认通义千问VL-OCR-Max，支持 1 张照片，最大 10MB）。
- **评阅要点**：系统预置打分、优点总结、改进建议、评语；开启"补充其他评阅要点"会额外触发一次模型推理，增加 Token 消耗。
- **API endpoint**：`quanmiaolightapp.cn-beijing.aliyuncs.com`，凭据通过环境变量 `System.getenv` 获取。

## 计费概览

| 计费类型 | 涉及应用 |
|---------|---------|
| 限时免费（额度用完后按 Token 后付费） | 文章风格学习、剧本创作、车机热点问答、作文批改 |
| 按 Token 后付费（无免费额度） | 影视传媒视频理解 |
| 混合计费（部分模型免费，部分收费） | 电商文案（全妙可控式 LLM 标准/高级模型收费，其余参与新用户免费） |
| 按 Token 后付费（具体见各应用详情） | VOC 挖掘、线索挖掘、内容安全审核 |

> **注意**：各应用的免费额度和计费规则可能随平台政策调整，接入前请在对应应用的"应用详情"页签确认最新计费说明。

## 开发者接入注意事项

1. **API 凭据管理**：所有应用的 API 示例均使用阿里云 AccessKey 认证，生产环境务必通过环境变量或密钥管理服务注入，不要硬编码。
2. **流式 vs 批处理选型**：单条实时场景用 SSE 流式 API 获取即时反馈；大批量数据处理用批处理 API 提交任务后轮询，避免超时。
3. **视频理解的异步扩展**：超过在线限制的视频必须走异步 API，可通过 `UpdateVideoAnalysisConfig` 接口扩展时长上限和并发配额。
4. **Prompt 冲突优先级**：电商文案应用中，用户高级配置的输入与内置提示词合并后送入模型，如有冲突以用户输入为准。
5. **本地存储依赖**：VOC 挖掘的"保存输入项"功能依赖浏览器本地存储，切换账号或清除存储后配置丢失，生产环境应通过 API 参数显式传递配置。

## 来源文档

- [使用指南](../../raw/_short/light-application-guidelines-for-use-9c20b0e0235f974c.md) · [官网](https://help.aliyun.com/zh/model-studio/light-application-guidelines-for-use)
- [电商文案智能可控生成](../../raw/_short/intelligent-and-controllable-generation-of-e-com-2b318e596c72856a.md) · [官网](https://help.aliyun.com/zh/model-studio/intelligent-and-controllable-generation-of-e-commerce-copywriting)
- [传媒/零售文章风格与格式学习](../../raw/_short/media-retail-article-style-and-format-learning-8c4530ece55cc26f.md) · [官网](https://help.aliyun.com/zh/model-studio/media-retail-article-style-and-format-learning)
- [影视互娱剧本创作](../../raw/_short/film-and-television-script-creation-2960efd1c55bbf3d.md) · [官网](https://help.aliyun.com/zh/model-studio/film-and-television-script-creation)
- [影视传媒视频理解](../../raw/_short/media-video-understanding-88ff09e6c563b210.md) · [官网](https://help.aliyun.com/zh/model-studio/media-video-understanding)
- [车机网络热点信息互动问答](../../raw/_short/car-machine-content-platform-news-hot-list-inter-5e947327d29f600b.md) · [官网](https://help.aliyun.com/zh/model-studio/car-machine-content-platform-news-hot-list-interaction)
- [泛企业VOC挖掘](../../raw/_short/pan-enterprise-voc-mining-24240a9c49d3d7b5.md) · [官网](https://help.aliyun.com/zh/model-studio/pan-enterprise-voc-mining)
- [泛企业线索挖掘](../../raw/_short/pan-enterprise-clue-mining-ac62dc5c4b8992ae.md) · [官网](https://help.aliyun.com/zh/model-studio/pan-enterprise-clue-mining)
- [网络内容安全审核](../../raw/_short/network-content-security-audit-d7f9cf239f3d3564.md) · [官网](https://help.aliyun.com/zh/model-studio/network-content-security-audit)
- [作文批改助手](../../raw/_short/composition-correction-assistant-026b16e12789aa24.md) · [官网](https://help.aliyun.com/zh/model-studio/composition-correction-assistant)


