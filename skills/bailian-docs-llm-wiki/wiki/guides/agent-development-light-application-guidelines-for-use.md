# agent development light application guidelines for use

全妙轻应用系列是百炼应用广场中面向特定业务场景的预置 Agent 应用，覆盖营销文案、剧本创作、视频理解、企业数据挖掘、内容审核和作文批改等方向。开发者可通过控制台效果调试快速验证效果，再通过 API 集成到自有系统中，无需从零构建 Prompt 工程链路。本文汇总各轻应用的模型支持、关键参数、调用方式及使用限制。

---

## 应用总览

当前全妙轻应用系列包含以下 9 个应用（详见 [使用指南](../../raw/_short/light-application-guidelines-for-use-9c20b0e0235f974c.md)）：

| 应用名称 | 核心能力 | 默认模型 |
|---------|---------|---------|
| 电商文案智能可控生成 | 7 类营销文案 + 可控式商品标题/摘要生成 | 千问-Max / 千问-Plus |
| 传媒/零售文章风格与格式学习 | 零代码文风分析，学习后按目标风格创作 | 通义千问-Max（不可修改） |
| 影视互娱剧本创作 | 交互式长篇剧本写作，内置 Agent 链路保持上下文一致 | — |
| 影视传媒视频理解 | ASR + VLM + LLM 串联的视频多模态理解 | VL: 千问VL-Max-Latest 等；LLM: 千问-Max-Latest 等 |
| 车机网络热点信息互动问答 | 新闻聚合播报、自定义写作风格、互动问答 | — |
| 泛企业VOC挖掘 | 非结构化 VOC 数据的智能标签化处理 | 千问-Max |
| 泛企业线索挖掘 | 从对话/通话记录挖掘用户画像与销售线索 | 千问-Max |
| 网络内容安全审核 | 涉黄/暴恐/侵权检测 + 文档校对 | 千问-Max |
| 作文批改助手 | 结构化评分评语、语法检查、诗词典故识别 | 通义千问3-作业学习强化模型 |

---

## 支持的模型

各应用可选模型范围不同：

- **电商文案**：基础营销文案支持千问-Max 和千问-Plus；可控式文案（商品标题/摘要/翻译）基于全妙可控式 LLM 标准模型或高级模型。参见 [电商文案智能可控生成](../../raw/_short/intelligent-and-controllable-generation-of-e-com-2b318e596c72856a.md)。
- **视频理解**：VL 模型支持千问VL-Max-Latest、千问VL-Max、千问VL-Plus-Latest、千问VL-Plus；文本加工 LLM 支持千问-Max-Latest、千问-Max、千问-Plus-Latest、千问-Plus、DeepSeek-R1、Qwen3-235B-A22B（思考/非思考模式）等。参见 [影视传媒视频理解](../../raw/_short/media-video-understanding-88ff09e6c563b210.md)。
- **线索挖掘**：通义千问-Max、通义千问-Plus、通义千问-Max-Latest、通义千问-Plus-Latest、通义千问-Long。
- **作文批改**：通义千问3-作业学习强化模型、通义千问-作业学习校对模型V2；OCR 提取使用通义千问VL-OCR-Max。

---

## 关键参数与配置

### 电商文案 — 高级配置

- **核心技能**：对输出某部分的具体要求（如"以问句形式作为标题"）。
- **优先原则和限制约束**：整体输出的硬性约束（如"不能出现错别字"）。
- **正面样本**：提供输入/输出示例，引导模型按指定格式和风格输出。
- 高级配置与内置 Prompt 合并输入，冲突时以用户输入为准。

### 文章风格学习 — 输入限制

- 文章样例：最多 10 篇，总字数 ≤ 4000 字。
- 参考素材：最多 10 篇，总字数 ≤ 4000 字。
- 分析结果可手动编辑后仅重新执行学习效果测试，节省 Token。

### 视频理解 — 抽帧与并发

- **抽帧间隔**（`snapshotInterval`）：取值 1~10，间隔越长 Token 消耗越低但理解精细度下降。
- **人脸相似度阈值**：0.1~1，推荐 0.45~0.65，默认 0.5。
- **人物身份识别**：最多 3 人，每人 1 张图片。
- **文本加工任务**：最多添加 3 个并行子任务。

> **注意**：视频理解文档中关于在线任务的视频限制存在不一致——效果调试部分标注"单个视频 < 512MB，时长 ≤ 60 分钟"，而 API 实时模式部分标注"< 200MB，时长 ≤ 30 分钟"，常见问题部分又标注"< 200MB，时长 ≤ 10 分钟"。建议以控制台实际校验和最新 API 文档为准。

### VOC / 线索挖掘 — 标签体系

- 支持两级标签，层级间用 `-` 分隔（如 `品牌名称-产品功能`）。
- 批量输入时每行一组，组内用分隔符隔开标签名称与含义/取值。
- 线索挖掘标签名称限 20 字符，含义和取值限 2000 字符，任务描述限 500 字。
- 输出格式推荐 JSON，可使用"智能生成 JSON 格式"一键生成后人工确认。

### 车机热点问答 — 数据更新

- 官方聚合播报单每 4 小时更新（约 00:30、04:30、08:30、12:30、16:30、20:30）。
- 覆盖科技、娱乐、经济、社会、体育、教育、旅游、文化 8 个频道。
- 互动问答支持两种数据范围：仅播报单内信息 / 允许搜索原始素材和开放域。

---

## 使用方式

### 控制台调试

所有轻应用均通过 **[应用广场](https://bailian.console.aliyun.com/#/app-market)** 进入，流程统一为：

1. 在应用广场找到目标卡片，点击"查看详情"或"立即体验"。
2. 在"效果调试"页签按步骤填写配置项。
3. 点击"创作"/"开始挖掘"/"开始分析"执行。
4. 右侧查看结果，满意后切换到"API"页签获取调用示例。

### API 调用模式

| 模式 | 适用应用 | 协议 | 说明 |
|------|---------|------|------|
| 单条实时流式 | VOC、线索、审核、作文批改 | SSE | 一次请求实时返回 |
| 批处理异步 | VOC、线索、审核、作文批改 | 轮询任务 ID | 上传文件或多段文本，后台创建任务 |
| 实时在线 | 视频理解 | SSE | 共享资源池，最多 1 并发 |
| 异步离线 | 视频理解 | 轮询 | 默认 2 免费并发，可扩展至 10；单次任务 ≤ 1 万视频 |

API 示例提供 Java 和 Python 两种语言。认证使用阿里云 AccessKey，endpoint 一般为 `quanmiaolightapp.cn-beijing.aliyuncs.com`。

影视互娱剧本创作的接口标准与 OpenAI 规范对齐，输入 prompt 即可调用，内置 Agent 链路自动处理上下文逻辑对齐。参见 [影视互娱剧本创作](../../raw/_short/film-and-television-script-creation-2960efd1c55bbf3d.md)。

---

## 计费概要

- **限时免费应用**：传媒/零售文章风格学习、影视互娱剧本创作、车机热点问答、作文批改（当前模型输入输出均免费）。额度用完后按实际 Token 后付费。
- **按量付费应用**：电商文案（全妙可控式 LLM 标准/高级模型不参与新用户免费）、视频理解（需单独开通）。
- **新用户福利**：除上述排除项外，其他模型参与百炼新用户限时免费额度。

降低视频理解费用的实用手段：选用小尺寸 VL/LLM 模型、增大抽帧间隔、缩小图片像素、关闭 ASR（视频自带字幕时）、将并发控制在 2 以内（免并发费）。

---

## 限制与注意事项

1. **视频格式**：支持 `.flv`、`.ts`、`.avi`、`.wmv`、`.mpg`、`.mkv`、`.mov`、`.mp4`。
2. **VOC 批量文件**：支持 `.xlsx`、`.xls`、`.txt`、`.csv`、`.pdf`、`.docx`、`.md`，单文件 ≤ 20MB。
3. **作文照片**：仅支持 1 张，≤ 10MB。
4. **配置持久化**：VOC 挖掘的"保存输入项"依赖浏览器本地存储，切换账号或清除存储后丢失。
5. **剧本创作**：点击"开启新剧本"会清空当前全部内容，操作前请确认已下载。
6. **个性化推荐**（车机热点）：需联系官方钉钉群（116015001424）以离线形式测试，控制台暂不支持自助配置。
7. **视频理解离线并发扩缩**：通过 `GetVideoAnalysisConfig` / `UpdateVideoAnalysisConfig` 接口操作。

## 来源文档

- [电商文案智能可控生成](../../raw/_short/intelligent-and-controllable-generation-of-e-com-2b318e596c72856a.md) · [官网](https://help.aliyun.com/zh/model-studio/intelligent-and-controllable-generation-of-e-commerce-copywriting)
- [使用指南](../../raw/_short/light-application-guidelines-for-use-9c20b0e0235f974c.md) · [官网](https://help.aliyun.com/zh/model-studio/light-application-guidelines-for-use)
- [传媒/零售文章风格与格式学习](../../raw/_short/media-retail-article-style-and-format-learning-8c4530ece55cc26f.md) · [官网](https://help.aliyun.com/zh/model-studio/media-retail-article-style-and-format-learning)
- [影视互娱剧本创作](../../raw/_short/film-and-television-script-creation-2960efd1c55bbf3d.md) · [官网](https://help.aliyun.com/zh/model-studio/film-and-television-script-creation)
- [影视传媒视频理解](../../raw/_short/media-video-understanding-88ff09e6c563b210.md) · [官网](https://help.aliyun.com/zh/model-studio/media-video-understanding)
- [车机网络热点信息互动问答](../../raw/_short/car-machine-content-platform-news-hot-list-inter-5e947327d29f600b.md) · [官网](https://help.aliyun.com/zh/model-studio/car-machine-content-platform-news-hot-list-interaction)
- [泛企业VOC挖掘](../../raw/_short/pan-enterprise-voc-mining-24240a9c49d3d7b5.md) · [官网](https://help.aliyun.com/zh/model-studio/pan-enterprise-voc-mining)
- [泛企业线索挖掘](../../raw/_short/pan-enterprise-clue-mining-ac62dc5c4b8992ae.md) · [官网](https://help.aliyun.com/zh/model-studio/pan-enterprise-clue-mining)
- [作文批改助手](../../raw/_short/composition-correction-assistant-026b16e12789aa24.md) · [官网](https://help.aliyun.com/zh/model-studio/composition-correction-assistant)
- [网络内容安全审核](../../raw/_short/network-content-security-audit-d7f9cf239f3d3564.md) · [官网](https://help.aliyun.com/zh/model-studio/network-content-security-audit)


