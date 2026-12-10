# agent development light application guidelines for use

全妙轻应用系列是百炼平台提供的一组开箱即用的垂直场景 AI 应用，覆盖营销文案生成、视频理解、企业数据挖掘、内容审核等典型业务需求。开发者可通过控制台进行效果调试，确认参数后直接获取 API 示例代码集成到业务系统中，无需自行构建 Prompt 工程链路。本文汇总各轻应用的模型支持、关键配置、调用方式及使用限制，供开发集成参考。

## 应用总览

当前全妙轻应用系列包含以下 9 个应用（详见 [使用指南](../../raw/_short/light-application-guidelines-for-use-9c20b0e0235f974c.md)）：

| 应用名称 | 核心能力 | 默认模型 |
|---------|---------|---------|
| 电商文案智能可控生成 | 商品标题/摘要/营销文案，精准字数控制 | 千问-Max / 千问-Plus |
| 传媒/零售文章风格与格式学习 | 零代码文风学习，分析样例文章后仿写 | 通义千问-Max（不可修改） |
| 影视互娱剧本创作 | 长篇剧本交互式创作，内置 Agent 链路 | 未明确指定 |
| 影视传媒视频理解 | ASR + VLM + LLM 串联的视频多任务理解 | VL: 千问VL-Max-Latest；LLM: 千问-Max-Latest 等 |
| 车机网络热点信息互动问答 | 新闻聚合播报 + 互动问答 | 未明确指定 |
| 泛企业VOC挖掘 | 非结构化 VOC 数据标签化提取 | 千问-Max |
| 泛企业线索挖掘 | 从对话/通话记录中挖掘销售线索与用户画像 | 千问-Max |
| 网络内容安全审核 | 涉黄/暴恐/侵权检测 + 文档校对 | 千问-Max |
| 作文批改助手 | 作文评分、评语生成、语法纠错 | 通义千问3-作业学习强化模型 |

所有应用均通过 **[应用广场](https://bailian.console.aliyun.com/#/app-market)** 入口访问，点击对应卡片的"查看详情"或"立即体验"进入控制台。

## 支持的模型

各应用可选模型范围不同，以下为关键差异：

**文本类应用**（电商文案、VOC挖掘、线索挖掘、内容审核）通常支持千问-Max 和千问-Plus 系列。其中 [泛企业线索挖掘](../../raw/_short/pan-enterprise-clue-mining-ac62dc5c4b8992ae.md) 额外支持 Qwen-Long，适合长文本场景。

**视频理解应用**的模型选择分两层：
- **VL 模型**（视觉语言分析）：千问VL-Max-Latest、千问VL-Max、千问VL-Plus-Latest、千问VL-Plus
- **LLM 模型**（文本加工）：千问-Max-Latest、千问-Max、千问-Plus-Latest、千问-Plus、DeepSeek-R1、Qwen2.5-7B-1M、Qwen3-235B-A22B（思考/非思考模式）

**作文批改助手**使用专用模型：通义千问3-作业学习强化模型、通义千问-作业学习校对模型V2。图片 OCR 环节默认使用千问VL-OCR-Max。

> **注意**：[电商文案智能可控生成](../../raw/_short/intelligent-and-controllable-generation-of-e-com-2b318e596c72856a.md) 的基础营销文案写作支持千问-Max/Plus，但可控式营销文案写作（商品标题、摘要、翻译）使用的是全妙可控式 LLM 标准/高级模型，两者计费规则不同。全妙可控式 LLM 不参与新用户限时免费福利。

## 关键参数与配置

### 通用配置模式

大多数文本类轻应用遵循统一的四步配置流程：

1. **上传素材** — 粘贴待处理文本或上传文件
2. **设置标签/维度** — 定义提取目标（标签名称 + 含义 + 取值），支持单个添加、批量粘贴、官方示例预填
3. **设置输出格式** — 推荐 JSON 格式，可点击"智能生成JSON格式"自动生成
4. **开始执行** — 结果在右侧面板展示，支持复制和下载

### 视频理解特有参数

[影视传媒视频理解](../../raw/_short/media-video-understanding-88ff09e6c563b210.md) 的配置较为复杂，关键参数包括：

- **抽帧策略**：快速 / 标准 / 自定义。`snapshotInterval` 取值 1~10，间隔越长 Token 消耗越低，但理解精细度下降。
- **多语言识别**：中文、英语、法语、日语、中英文自由说。
- **人物身份识别**：最多 3 个人物，每人上传 1 张图片。人脸相似度阈值 0.1~1（推荐 0.45~0.65，默认 0.5）。
- **文本加工任务**：最多添加 3 个并行 LLM 任务，内置 10 大应用场景共 29 个 Prompt 模板。
- **附加输出**：视频时间戳+字幕、思维导图、自动标题生成。

### 文风学习参数

[传媒/零售文章风格与格式学习](../../raw/_short/media-retail-article-style-and-format-learning-8c4530ece55cc26f.md) 的限制：
- 文章样例：最多 10 篇，总字数 ≤ 4000 字
- 参考素材：最多 10 篇，总字数 ≤ 4000 字
- 分析结果不满意时可"重新分析特点并学习"，或将已有分析结果粘贴到"已有分析结果"框中仅重跑学习步骤以节省 Token

### 车机新闻播报参数

- 官方播报单每 4 小时更新（约 00:30、04:30、08:30、12:30、16:30、20:30）
- 覆盖科技、娱乐、经济、社会、体育、教育、旅游、文化 8 个频道
- 每频道可配置生成全部或热度前 20 条新闻
- 互动问答支持两种数据范围：仅播报单内信息 / 允许搜索原始素材和开放域

## API 调用方式

所有轻应用在控制台完成效果调试后，均可在 **API** 页签查看生成的调用示例（Java / Python）。调用模式分为两类：

### 实时流式 API（SSE）

适用于单条文本输入场景。请求一次接口即实时流式返回结果，协议为 Server-Sent Events。泛企业VOC挖掘、线索挖掘、内容审核、作文批改均支持此模式。

### 批处理 API（异步）

适用于批量文件或大量文本。提交后创建后台任务，通过任务 ID 轮询状态直到完成。上述四个文本应用及视频理解均支持。

### 视频理解的并发与资源限制

| 模式 | 并发 | 单视频时长上限 | 单视频大小上限 | 分辨率 |
|------|------|-------------|-------------|-------|
| 实时（在线） | 最多 1 并发 | 30 分钟 | 200 MB | < 1080P |
| 异步（离线） | 默认 2 并发，可扩展至 10 | 60 分钟 | 450 MB | < 1080P |

离线模式单次任务不超过 1 万个视频文件，24 小时内处理完毕。并发配额通过 `GetVideoAnalysisConfig` / `UpdateVideoAnalysisConfig` 接口管理。

> **注意**：视频理解文档中关于在线任务的视频限制存在不一致描述——效果调试部分标注"单个视频 < 512MB，时长 ≤ 60 分钟"，而 API 说明部分标注"时长 ≤ 30 分钟，大小 < 200MB"，常见问题部分又标注"大小 < 200MB，时长 ≤ 10 分钟"。建议以 API 页签中的实际接口约束为准，并在集成前通过小规模测试验证边界值。

## 计费概要

| 应用 | 计费方式 |
|------|---------|
| 电商文案（基础营销） | 按模型 Token 计费，参与新用户限时免费 |
| 电商文案（可控式） | 全妙可控式 LLM 独立计费，**不参与**新用户免费 |
| 文风学习 / 剧本创作 / 车机新闻 | 限时免费额度用完后按 Token 后付费 |
| 视频理解 | 按实际调用模型的输入/输出 Token 后付费，需单独开通 |
| VOC挖掘 / 线索挖掘 / 内容审核 | 按所选模型 Token 计费 |
| 作文批改 | 通义千问3-作业学习强化模型当前限时免费 |

降低视频理解 Token 消耗的实用手段：增大抽帧间隔、选用小尺寸 VL/LLM 模型、关闭 ASR（视频自带字幕时）、将并发控制在 2 以内（免并发费用）。

## 限制与注意事项

1. **文件格式**：视频理解支持 `.flv`、`.ts`、`.avi`、`.wmv`、`.mpg`、`.mkv`、`.mov`、`.mp4`；VOC 批量上传支持 `.xlsx`、`.xls`、`.txt`、`.csv`、`.pdf`、`.docx`、`.md`，单文件 ≤ 20MB。
2. **文风学习模型锁定**：传媒/零售文章风格与格式学习固定使用通义千问-Max，不支持切换模型。
3. **标签层级**：VOC 挖掘支持两级标签（用 `-` 分隔，如"品牌名称-产品功能"），线索挖掘的标签名称限 20 字符、含义和取值限 2000 字符。
4. **作文批改 OCR**：照片输入仅支持 1 张，文件 ≤ 10MB。开启"补充其他评阅要点"会额外触发一次模型推理，增加 Token 消耗。
5. **剧本创作上下文管理**：内置 Agent 链路解决长篇剧本的上下文逻辑对齐问题，接口标准与 OpenAI 规范对齐。点击"开启新剧本"会清空原有内容，操作不可逆。
6. **本地存储依赖**：VOC 挖掘的"保存输入项"功能依赖浏览器本地存储，切换账号或清除存储后配置丢失。
7. **个性化推荐**：车机新闻的个性化推荐策略测试需联系官方（钉钉群 116015001424），以离线形式支持。

## 来源文档

- [电商文案智能可控生成](../../raw/_short/intelligent-and-controllable-generation-of-e-com-2b318e596c72856a.md) · [官网](https://help.aliyun.com/zh/model-studio/intelligent-and-controllable-generation-of-e-commerce-copywriting)
- [传媒/零售文章风格与格式学习](../../raw/_short/media-retail-article-style-and-format-learning-8c4530ece55cc26f.md) · [官网](https://help.aliyun.com/zh/model-studio/media-retail-article-style-and-format-learning)
- [使用指南](../../raw/_short/light-application-guidelines-for-use-9c20b0e0235f974c.md) · [官网](https://help.aliyun.com/zh/model-studio/light-application-guidelines-for-use)
- [影视互娱剧本创作](../../raw/_short/film-and-television-script-creation-2960efd1c55bbf3d.md) · [官网](https://help.aliyun.com/zh/model-studio/film-and-television-script-creation)
- [影视传媒视频理解](../../raw/_short/media-video-understanding-88ff09e6c563b210.md) · [官网](https://help.aliyun.com/zh/model-studio/media-video-understanding)
- [车机网络热点信息互动问答](../../raw/_short/car-machine-content-platform-news-hot-list-inter-5e947327d29f600b.md) · [官网](https://help.aliyun.com/zh/model-studio/car-machine-content-platform-news-hot-list-interaction)
- [泛企业线索挖掘](../../raw/_short/pan-enterprise-clue-mining-ac62dc5c4b8992ae.md) · [官网](https://help.aliyun.com/zh/model-studio/pan-enterprise-clue-mining)
- [泛企业VOC挖掘](../../raw/_short/pan-enterprise-voc-mining-24240a9c49d3d7b5.md) · [官网](https://help.aliyun.com/zh/model-studio/pan-enterprise-voc-mining)
- [网络内容安全审核](../../raw/_short/network-content-security-audit-d7f9cf239f3d3564.md) · [官网](https://help.aliyun.com/zh/model-studio/network-content-security-audit)
- [作文批改助手](../../raw/_short/composition-correction-assistant-026b16e12789aa24.md) · [官网](https://help.aliyun.com/zh/model-studio/composition-correction-assistant)


