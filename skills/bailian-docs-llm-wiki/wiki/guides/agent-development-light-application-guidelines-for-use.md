# agent development light application guidelines for use

全妙轻应用系列是百炼平台面向特定业务场景预置的 Agent 应用，覆盖营销文案、视频理解、内容审核、数据挖掘等方向。开发者可通过控制台效果调试快速验证效果，再通过 API 集成到自有系统。本文汇总各轻应用的模型支持、关键参数、调用方式及使用限制。

## 应用总览

根据 [使用指南](../../raw/_short/light-application-guidelines-for-use-9c20b0e0235f974c.md)，当前全妙轻应用系列包含以下 9 个应用：

| 应用 | 核心能力 |
|------|----------|
| 电商文案智能可控生成 | 商品标题/摘要/营销文案，精准字数控制 |
| 传媒/零售文章风格与格式学习 | 零代码文风学习，自定义文体创作 |
| 影视互娱剧本创作 | 长篇剧本交互式写作，内置 Agent 链路保持上下文一致 |
| 影视传媒视频理解 | ASR + VLM + LLM 串联，视频标签/摘要/问答 |
| 车机网络热点信息互动问答 | 新闻聚合播报，个性化推荐与互动问答 |
| 泛企业 VOC 挖掘 | 非结构化评论/客服数据智能打标 |
| 泛企业线索挖掘 | 社交媒体/通话记录中提取用户画像与销售线索 |
| 网络内容安全审核 | 涉黄/暴恐/侵权检测，文档校对 |
| 作文批改助手 | 作文评分、语法检查、诗词典故识别 |

## 支持的模型

各应用支持的模型不同，选型时需注意：

- **电商文案**：千问-Max、千问-Plus；可控式写作额外支持全妙可控式 LLM 标准/高级模型（详见 [电商文案智能可控生成](../../raw/_short/intelligent-and-controllable-generation-of-e-com-2b318e596c72856a.md)）
- **文章风格学习**：固定使用通义千问-Max，不可修改
- **视频理解 VL 阶段**：千问VL-Max-Latest、千问VL-Max、千问VL-Plus-Latest、千问VL-Plus
- **视频理解文本加工阶段**：千问-Max-Latest、千问-Max、千问-Plus-Latest、千问-Plus、DeepSeek-R1、Qwen3-235B-A22B（思考/非思考模式）等
- **VOC 挖掘 / 线索挖掘 / 内容审核**：默认千问-Max，线索挖掘还支持 Plus、Max-Latest、Plus-Latest、Qwen-Long
- **作文批改**：通义千问3-作业学习强化模型、通义千问-作业学习校对模型V2；OCR 提取使用千问VL-OCR-Max

## 关键参数与配置

### 电商文案 — 可控式生成

基础配置包括创作类型（7 大类营销文体 + 3 类可控式写作）、创作主题及参考素材、模型选择。高级配置支持：
- **核心技能**：对输出某部分的具体要求（如"以问句作为标题"）
- **优先原则和限制约束**：全局约束（如"不能出现错别字"）
- **正面样本**：提供输入/输出示例引导风格和格式

高级配置与内置 Prompt 合并输入模型，冲突时以用户输入为准。

### 视频理解 — 抽帧与并发

根据 [影视传媒视频理解](../../raw/_short/media-video-understanding-88ff09e6c563b210.md)：

- **抽帧间隔**（`snapshotInterval`）：取值 1~10，间隔越长 Token 消耗越低但理解精细度下降
- **人脸相似度阈值**：0.1~1，推荐 0.45~0.65，默认 0.5
- **人物身份识别**：最多 3 人，每人 1 张图片
- **文本加工任务**：最多添加 3 个并行子任务
- **多语言**：中文、英语、法语、日语、中英文自由说

### VOC / 线索挖掘 — 标签体系

- 支持两级标签，层级间用 `-` 分隔（如 `品牌名称-产品功能`）
- 批量输入时每行一组，标签名与含义用分隔符隔开
- 输出格式推荐 JSON，KEY 需与标签一一对应
- 可开启筛选维度，仅符合条件的数据参与挖掘

### 文章风格学习 — 输入限制

- 文章样例：最多 10 篇，总字数 ≤ 4000 字
- 参考素材：最多 10 篇，总字数 ≤ 4000 字

## API 调用方式

所有轻应用均提供两种 API 模式：

| 模式 | 协议 | 适用场景 |
|------|------|----------|
| 单条实时流式 | SSE (Server-Sent Events) | 单次请求即时返回，适合在线交互 |
| 批处理异步 | 提交任务 → 轮询任务 ID | 大批量数据处理，后台执行 |

API 示例在控制台 **API** 页签查看，提供 Java 和 Python 两种语言。认证使用阿里云 AccessKey，endpoint 为 `quanmiaolightapp.cn-beijing.aliyuncs.com`。

影视剧本创作接口与 OpenAI 标准规范对齐，输入 [prompt](prompt.md) 即可调用。

车机新闻播报单的官方聚合数据每 4 小时更新（约 00:30/04:30/08:30/12:30/16:30/20:30），调用时需按更新时间按需拉取。

## 视频理解的资源限制

> **注意**：原始文档中关于视频大小和时长限制存在多处不一致描述。效果调试部分提到在线任务 512MB/60 分钟，API 说明部分提到实时模式 200MB/30 分钟，常见问题部分又提到 200MB/10 分钟。以下按 API 说明中的正式规格整理，实际以控制台最新提示为准。

**实时模式（在线）**：
- 共享资源池，最多 1 并发
- 单视频 ≤ 200MB，分辨率 < 1080P，时长 ≤ 30 分钟

**异步模式（离线）**：
- 每个主账号默认 2 免费并发，可扩展至 10 并发
- 单次任务 ≤ 10000 个视频，单视频 ≤ 450MB，时长 ≤ 60 分钟
- 任务 24 小时内处理完毕
- 通过 `GetVideoAnalysisConfig` / `UpdateVideoAnalysisConfig` 接口管理并发配额

支持格式：`.flv`、`.ts`、`.avi`、`.wmv`、`.mpg`、`.mkv`、`.mov`、`.mp4`

## 计费要点

- **限时免费应用**：文章风格学习、影视剧本创作、车机新闻互动、作文批改（额度用完后按 Token 后付费）
- **电商文案**：全妙可控式 LLM 标准/高级模型单独计费，其他模型参与新用户免费福利
- **视频理解**：按实际调用模型的输入/输出 Token 计费，需先开通服务；2 并发以内不收并发费用
- **VOC / 线索挖掘 / 内容审核**：按所选模型的 Token 单价计费

降低视频理解费用的策略：选用小尺寸 VL/LLM 模型、增大抽帧间隔并缩小图片像素、有字幕时关闭 ASR、并发控制在 2 以内。

## 注意事项

1. 文章风格学习中，"重新分析特点并学习"会同时消耗分析和学习两部分 Token；若仅重跑学习测试，已有分析结果不重复计费。
2. 作文批改开启"补充其他评阅要点"会额外触发一次模型推理，产生额外 Token 消耗。
3. VOC 挖掘的"保存输入项"依赖浏览器本地存储，切换账号或清除缓存后配置丢失。
4. 视频理解相比直接调用基模（如 Qwen3.6-thinking），处理速度较慢（1 分钟视频约需 3.6 min vs 1.1 min），但 Token 消耗显著更低（83k vs 285k），且支持多语言、角色识别和垂直模板。
5. 所有轻应用入口统一在百炼控制台 [应用广场](https://bailian.console.aliyun.com/#/app-market)，搜索应用名即可定位。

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


