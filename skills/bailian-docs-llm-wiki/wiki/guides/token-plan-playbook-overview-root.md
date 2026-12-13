# token plan playbook overview root

Token Plan 玩法攻略是百炼为 Token Plan 订阅用户提供的一组实测用法集合，每个玩法都给出可复制的提示词、调用链和实测产出。本页作为攻略总览的根节点，汇总玩法分类、涉及的模型与关键参数、通用调用方式，以及成本与效果方面的限制。玩法入口与分类清单见 [玩法概览](../../raw/token-plan-user-guide/token-plan-playbook-overview-root/token-plan-playbook-overview.md)。

## 玩法分类

攻略覆盖五大场景，另有 HappyWan 视频玩法单独成组（见 [玩法攻略](../../raw/token-plan-user-guide/token-plan-playbook-overview-root.md)）。

| 分类 | 典型任务 | 目录页 |
| --- | --- | --- |
| AI Coding / 开发 | 存量系统加功能、文档驱动开发、代码调研、代码评审、命令预检、commit 拆分、合规闸门、截图变代码 | [AI Coding / 开发](../../raw/token-plan-user-guide/token-plan-playbook-overview-root/token-plan-playbook-coding.md) |
| 自媒体 / 内容创作 | 空镜短片、图生视频控运动、IP 头像与表情包、小红书封面、短剧分镜、TTS 配音 | [自媒体 / 内容创作](../../raw/token-plan-user-guide/token-plan-playbook-overview-root/token-plan-playbook-content.md) |
| 资料与数据处理 | 表格分析、网页提数、合同体检、票据 OCR、长文问答、RAG、周报汇总、长图抽字段、视频摘要、产线质检 | [资料与数据处理](../../raw/token-plan-user-guide/token-plan-playbook-overview-root/token-plan-playbook-data.md) |
| 生活娱乐 | 截图查证、出游规划 Agent、用药管家、居家隐患拍照排查、老照片修复、影像信 | [生活娱乐](../../raw/token-plan-user-guide/token-plan-playbook-overview-root/token-plan-playbook-life.md) |
| 求职职场 | 简历诊断、面试教练、CAD 建模、群日报、互动解题 | [求职职场](../../raw/token-plan-user-guide/token-plan-playbook-overview-root/token-plan-playbook-career.md) |
| HappyWan 玩法 | 45s 一次性直出、时段换画风 | [HappyWan 玩法](../../raw/token-plan-user-guide/token-plan-playbook-overview-root/token-plan-playbook-happywan.md) |

订阅入口：个人版按套餐订阅，购买后直接获取 API Key；团队版按坐席订阅，管理员分配席位后成员获取 API Key。

## 支持的模型与能力

玩法中实际使用的模型（按模态归类）：

| 模态 | 模型 | 典型用途 |
| --- | --- | --- |
| 文本 / 深度思考 | `qwen3.8-max`、`qwen4-max` | 文档驱动开发、合同体检、短剧分镜、合规判定、产线质检 |
| 文本 / 通用 | `qwen3.7-plus`、`qwen3.7-max` | 长文问答、RAG 脚本、表格分析脚本、存量代码增量开发、多步 Agent |
| 文本 / 高频轻量 | `qwen3.8-flash` | 命令预检、commit 拆分、代码评审、周报汇总 |
| 视觉理解 | `qwen3.7-plus`、`qwen3.8-flash`、`qwen4-max` | 界面体检、票据 OCR、长图抽字段、视频摘要、视频质检 |
| 智能路由 | `auto` | 异构任务统一入口，自动匹配底层能力（含看图 + 联网） |
| 图像生成 / 编辑 | `wan2.7-image` | 文生图、参考图编辑（换装、表情包、首帧图） |
| 视频生成 | `wan3.0-video`、`happywan`、`happyhorse-1.1-t2v`、`happyhorse-1.1-i2v` | 文生视频、首帧口播、图生视频、视频编辑 |
| 语音合成 | `qwen-audio-3.0-tts-plus`、`cosyvoice-v3-flash` | 故事配音、影像信朗读 |

`auto` 为 Token Plan 个人版提供的智能模型，按请求内容自动匹配底层能力，一个入口即可完成翻译、验算、看图、联网查证等异构任务，实测 20/20 请求完成，详见 [异构任务台账 · 一个入口全收](../../raw/_short/token-plan-playbook-auto-mixed-tasks-913c741511d3e70d.md)。

## 关键参数

### 接入配置

所有玩法统一使用 Token Plan 专用端点，Key 以 `sk-sp-` 开头，必须与 Token Plan Base URL 配套：

```bash
export BASE_URL="https://token-plan.cn-beijing.maas.aliyuncs.com"
export API_KEY="sk-sp-xxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxx"
```

`bl` 命令需显式传 `--base-url` 和 `--api-key`，不要依赖默认 Profile。

### 文本侧

- `enable_thinking`：`qwen3.8-flash` 默认开启思考。命令预检、commit 拆分、批量抽字段等高频低延迟场景显式设为 `false`；代码评审合并前复核、周报汇总等需要推理深度的场景保留默认开启。OpenAI 兼容模式下该字段放在请求体顶层。
- 结构化输出：多数工程类玩法要求「只返回 JSON，不输出其他文字」，并在提示词中固定字段名与枚举取值（如 `level: critical/high/medium/low`、`severity: blocking/suggestion/nit`）。

### 工具与 Agent（Responses API）

- `web_search`：联网检索，响应中含 `web_search_call` 记录，可据此核对实际检索次数。
- `web_extractor`：抓取网页正文全文。按固定字段提数时优先用抓取而非搜索，见 [网页提数 · 指定字段抓成表](../../raw/token-plan-user-guide/token-plan-playbook-overview-root/token-plan-playbook-data/token-plan-playbook-web-extract.md)。
- `code_interpreter`：精确算账。与 `web_search` 组合可在一次调用内完成「联网 → 计算 → 出稿」的多步编排。

### 视频侧

| 参数 | 说明与实测取值 |
| --- | --- |
| `duration` | 秒数；`happywan` 文生视频最长直出 45s，`wan3.0-video` 实测 30s；编辑模式传 `-1` 表示跟随源片 |
| `resolution` | `720P` / `1080P`，试跑建议 720P |
| `ratio` | `16:9`、`3:4` 等；编辑模式用 `adaptive` 跟随源片 |
| `watermark` | 统一 `false`；首帧图也必须关水印，否则会原样带进成片 |
| `reference_task_type` | `auto`（文生视频）/ `edit`（视频编辑） |
| `media` | 编辑模式传 `reference_video`；i2v 支持传本地图 |
| `audio` | 原生配乐与环境音开关 |

两种典型形态见 [45s 一次性直出 · 四季短片连转场带配乐一次出](../../raw/_short/token-plan-playbook-happywan-45s-32b00ab79c61c4ca.md) 与 [时段换画风 · 不重生成，运镜照旧](../../raw/_short/token-plan-playbook-happywan-style-edit-c4534c663d5cf385.md)。

## 使用方式

三条通用调用路径：

1. **CLI（`bl`）**：`bl text chat` / `bl image generate` / `bl video generate`。长视频用 `--async` 先取 `task_id`，再手动轮询，避免客户端轮询超时（30s/1080P 生成时长在十分钟量级）。
2. **curl / SDK**：OpenAI 兼容或 Responses API。多模态输入用 base64 或 URL 传入 `image_url` / `video_url`。
3. **编码工具（Qoder 等）**：把现有代码或需求文档整段贴入对话，跑「出码 → 自审修复」两轮 Agent 循环。

跨模态玩法的通用链路是：文本模型写提示词/脚本 → 图像模型出首帧或参考图 → 视频模型出片段 → 本地 ffmpeg 合成。本地环节（ffmpeg 拼接、Pillow 像素比对、numpy TF-IDF 召回、Python 清洗脚本）不消耗 Credits。

一个反复出现的工程模式：**不把大数据塞给模型**。表格分析只发表头 + 20 行样本让模型写脚本，数据留本地跑；代码调研先喂签名骨架（约原码 10%）让模型点名文件，再补全文，见 [代码调研 · 摸清陌生项目架构](../../raw/_short/token-plan-playbook-code-survey-2822382016630c3c.md)。

## 限制和注意事项

### 成本

- 视频生成消耗显著高于文本和图像，且随时长与分辨率上升；异步任务完成后统一结算。首次试跑用 5s / 720P，在控制台「用量详情」确认单次消耗后再放大。
- 图片、视频输入会转成 tokens 计入**输入侧**，尺寸越大、时长越长消耗越高。多图建议逐张提问，一次塞多张输入成倍上涨。
- 参考图编辑比纯文生图贵（参考图输入是大头）；存量代码开发的消耗与代码库大小正相关；Agent 第二轮自审要回读全部代码，明显比第一轮贵。
- 语音合成按字符数计量，与文本 tokens 口径不同，Credits 换算以「用量详情」为准。

### 效果与稳定性

- 视频编辑输出按 24 fps 帧格对齐，成片会比源片短约 0.1–0.2 秒（实测 0.14s），属该模式固有行为，不是失败。
- 图生视频控运动是最不稳的部分，同一提示词多跑结果有差异。把运动写成可测量数字（起点百分比、时间轴、至少穿过 N 个参照物），首帧放等距参照物当标尺，验收看相对位移而非「有没有动」。
- 商品类视频让主体旋转/移动最容易崩，锁定主体、只让光影流动反而最稳；带文字/logo 的包装建议后期用真实产品图叠回。
- 人物一致性：身份锁定必须写在提示词**第一句**，且每套造型都用同一张原始参考图，不要拿上一张产出继续改，否则误差逐张累积。
- 视频摘要的时间戳为整 5 秒刻度，不能当精确剪辑点用，见 [视频摘要 · 按时间线拆片段](../../raw/token-plan-user-guide/token-plan-playbook-overview-root/token-plan-playbook-data/token-plan-playbook-video-digest.md)。

### 使用边界

- 命令预检、代码评审、合规闸门、产线质检均为**辅助判定**，不替代人工确认与专业检测；居家隐患、用药提醒同理，燃气电路承重找持证人员，用药以医生处方为准。
- 医疗日期、库存、预算等确定性计算交给 JS/Python，不让大模型直接算。
- 真人照片换装须获本人同意，不得用于伪造身份或误导性宣传；票据类素材先脱敏，被遮挡字段填「已脱敏」，不要用残片拼凑。
- 所有玩法页面产出均为 AI 生成，不构成效果承诺。

> **注意**：`qwen-audio-3.0-tts-plus` 的音色要求在不同页面表述不一致。[睡前故事配音](../../raw/_short/token-plan-playbook-bedtime-story-tts-1cff107f4ff37a83.md) 明确说明该模型**没有内置系统音色**，需先用音色克隆或音色设计接口创建音色 ID 再传入，若想直接用系统音色应改用 `cosyvoice-v3-flash`（如 `longanyang`）；而 [时光影像信](../../raw/token-plan-user-guide/token-plan-playbook-overview-root/token-plan-playbook-life/token-plan-playbook-photo-letter.md) 的调用链只写了模型名、未提音色 ID 步骤。实际接入时以「需先创建音色 ID」为准，不要假设可以省略该参数。

> **注意**：[网页提数](../../raw/token-plan-user-guide/token-plan-playbook-overview-root/token-plan-playbook-data/token-plan-playbook-web-extract.md) 中抓取的模型清单（如 `wan2.7-image-pro`、`qwen-image-3.0-pro`）是运行当时页面的实时快照，且该页自述「地域和接口协议是从 URL 推断的、页面没直接写」。不要把它当作权威模型列表或地域支持矩阵，模型 ID 与可用地域请以官方「模型大全」页为准。

> **注意**：`auto` 在文档中被描述为「Token Plan **个人版**提供的智能模型」，团队版是否同样支持 `model=auto` 未在原始文档中说明；团队版接入前请先在控制台确认可用模型范围。

## 来源文档

- [玩法攻略](../../raw/token-plan-user-guide/token-plan-playbook-overview-root.md) · [官网](https://help.aliyun.com/zh/model-studio/token-plan-playbook-overview-root)
- [玩法概览](../../raw/token-plan-user-guide/token-plan-playbook-overview-root/token-plan-playbook-overview.md) · [官网](https://help.aliyun.com/zh/model-studio/token-plan-playbook-overview)
- [HappyWan 玩法](../../raw/token-plan-user-guide/token-plan-playbook-overview-root/token-plan-playbook-happywan.md) · [官网](https://help.aliyun.com/zh/model-studio/token-plan-playbook-happywan)
- [45s 一次性直出 · 四季短片连转场带配乐一次出](../../raw/_short/token-plan-playbook-happywan-45s-32b00ab79c61c4ca.md) · [官网](https://help.aliyun.com/zh/model-studio/token-plan-playbook-happywan-45s)
- [时段换画风 · 不重生成，运镜照旧](../../raw/_short/token-plan-playbook-happywan-style-edit-c4534c663d5cf385.md) · [官网](https://help.aliyun.com/zh/model-studio/token-plan-playbook-happywan-style-edit)
- [AI Coding / 开发](../../raw/token-plan-user-guide/token-plan-playbook-overview-root/token-plan-playbook-coding.md) · [官网](https://help.aliyun.com/zh/model-studio/token-plan-playbook-coding)
- [Qoder 搭个人小工具](../../raw/token-plan-user-guide/token-plan-playbook-overview-root/token-plan-playbook-coding/token-plan-playbook-qoder-tool.md) · [官网](https://help.aliyun.com/zh/model-studio/token-plan-playbook-qoder-tool)
- [一句话生成可玩小游戏](../../raw/token-plan-user-guide/token-plan-playbook-overview-root/token-plan-playbook-coding/token-plan-playbook-mini-game.md) · [官网](https://help.aliyun.com/zh/model-studio/token-plan-playbook-mini-game)
- [合规闸门 · 改前改后各截一张图](../../raw/_short/token-plan-playbook-compliance-gate-8536197a9114aeab.md) · [官网](https://help.aliyun.com/zh/model-studio/token-plan-playbook-compliance-gate)
- [文档驱动开发 · 一份文档换一个系统](../../raw/_short/token-plan-playbook-doc-driven-dev-8f2d9ecd95fc1526.md) · [官网](https://help.aliyun.com/zh/model-studio/token-plan-playbook-doc-driven-dev)
- [代码调研 · 摸清陌生项目架构](../../raw/_short/token-plan-playbook-code-survey-2822382016630c3c.md) · [官网](https://help.aliyun.com/zh/model-studio/token-plan-playbook-code-survey)
- [界面体检 · 截图挑毛病与定位报错](../../raw/token-plan-user-guide/token-plan-playbook-overview-root/token-plan-playbook-coding/token-plan-playbook-ui-review.md) · [官网](https://help.aliyun.com/zh/model-studio/token-plan-playbook-ui-review)
- [截图变代码 · 数据看板照结构还原](../../raw/_short/token-plan-playbook-screenshot-to-code-7ba30651d1162fcc.md) · [官网](https://help.aliyun.com/zh/model-studio/token-plan-playbook-screenshot-to-code)
- [命令预检 · 执行前先过一道风险检查](../../raw/token-plan-user-guide/token-plan-playbook-overview-root/token-plan-playbook-coding/token-plan-playbook-cmd-guard.md) · [官网](https://help.aliyun.com/zh/model-studio/token-plan-playbook-cmd-guard)
- [提交信息 · 一上午的改动自动拆 commit](../../raw/_short/token-plan-playbook-commit-writer-94e9697f7fd63dec.md) · [官网](https://help.aliyun.com/zh/model-studio/token-plan-playbook-commit-writer)
- [代码评审 · PR 合并前先过一遍 diff](../../raw/_short/token-plan-playbook-code-review-6207a5946b902e22.md) · [官网](https://help.aliyun.com/zh/model-studio/token-plan-playbook-code-review)
- [自媒体 / 内容创作](../../raw/token-plan-user-guide/token-plan-playbook-overview-root/token-plan-playbook-content.md) · [官网](https://help.aliyun.com/zh/model-studio/token-plan-playbook-content)
- [电影级空镜短片 · 一条提示词出 30 秒 1080P 素材](../../raw/_short/token-plan-playbook-cinematic-broll-c43be96de389e198.md) · [官网](https://help.aliyun.com/zh/model-studio/token-plan-playbook-cinematic-broll)
- [儿童趣味动物视频生成](../../raw/_short/token-plan-playbook-kids-animal-video-967074b83405e018.md) · [官网](https://help.aliyun.com/zh/model-studio/token-plan-playbook-kids-animal-video)
- [睡前故事配音](../../raw/_short/token-plan-playbook-bedtime-story-tts-1cff107f4ff37a83.md) · [官网](https://help.aliyun.com/zh/model-studio/token-plan-playbook-bedtime-story-tts)
- [个人 IP 头像 / 表情包](../../raw/_short/token-plan-playbook-ip-avatar-sticker-bbdec5f462619dd0.md) · [官网](https://help.aliyun.com/zh/model-studio/token-plan-playbook-ip-avatar-sticker)
- [小红书封面图 / 文案一次出](../../raw/_short/token-plan-playbook-redbook-cover-ccd936ef7e545cbb.md) · [官网](https://help.aliyun.com/zh/model-studio/token-plan-playbook-redbook-cover)
- [短剧脚本 · 把干货稿改成能拍的分镜](../../raw/_short/token-plan-playbook-drama-script-32b767e255cc1c6a.md) · [官网](https://help.aliyun.com/zh/model-studio/token-plan-playbook-drama-script)
- [商品图变展示视频 · 静图秒变主图短视频](../../raw/_short/token-plan-playbook-product-video-c4f20a17c5e5038f.md) · [官网](https://help.aliyun.com/zh/model-studio/token-plan-playbook-product-video)
- [让人物动起来 · 图生视频精准控运动](../../raw/_short/token-plan-playbook-motion-control-2a1315caacc167b5.md) · [官网](https://help.aliyun.com/zh/model-studio/token-plan-playbook-motion-control)
- [人物一致性换装组照 · 锁住这张脸，只换衣服和场景](../../raw/_short/token-plan-playbook-outfit-change-6fe25554acf7440f.md) · [官网](https://help.aliyun.com/zh/model-studio/token-plan-playbook-outfit-change)
- [资料与数据处理](../../raw/token-plan-user-guide/token-plan-playbook-overview-root/token-plan-playbook-data.md) · [官网](https://help.aliyun.com/zh/model-studio/token-plan-playbook-data)
- [产线质检 · 视频看一遍逐件判定](../../raw/_short/token-plan-playbook-production-line-qc-a20f438fb3424ba4.md) · [官网](https://help.aliyun.com/zh/model-studio/token-plan-playbook-production-line-qc)
- [异构任务台账 · 一个入口全收](../../raw/_short/token-plan-playbook-auto-mixed-tasks-913c741511d3e70d.md) · [官网](https://help.aliyun.com/zh/model-studio/token-plan-playbook-auto-mixed-tasks)
- [表格分析 · 脏数据出结论](../../raw/_short/token-plan-playbook-sheet-analysis-469d63b26deef69d.md) · [官网](https://help.aliyun.com/zh/model-studio/token-plan-playbook-sheet-analysis)
- [网页提数 · 指定字段抓成表](../../raw/token-plan-user-guide/token-plan-playbook-overview-root/token-plan-playbook-data/token-plan-playbook-web-extract.md) · [官网](https://help.aliyun.com/zh/model-studio/token-plan-playbook-web-extract)
- [合同体检 · 挑出对我不利的条款](../../raw/_short/token-plan-playbook-contract-review-f857f12da37cd85e.md) · [官网](https://help.aliyun.com/zh/model-studio/token-plan-playbook-contract-review)
- [AI Coding · 给现有系统加功能](../../raw/_short/token-plan-playbook-ai-coding-feature-e154a3b75b51dad5.md) · [官网](https://help.aliyun.com/zh/model-studio/token-plan-playbook-ai-coding-feature)
- [跨境选品 · 识图定价](../../raw/token-plan-user-guide/token-plan-playbook-overview-root/token-plan-playbook-data/token-plan-playbook-cross-border.md) · [官网](https://help.aliyun.com/zh/model-studio/token-plan-playbook-cross-border)
- [长文 / 论文 / 合同秒读问答](../../raw/token-plan-user-guide/token-plan-playbook-overview-root/token-plan-playbook-data/token-plan-playbook-doc-qa.md) · [官网](https://help.aliyun.com/zh/model-studio/token-plan-playbook-doc-qa)
- [个人知识库问答 · RAG 三段式](../../raw/_short/token-plan-playbook-knowledge-rag-62fac534326f04c7.md) · [官网](https://help.aliyun.com/zh/model-studio/token-plan-playbook-knowledge-rag)
- [周报汇总 · 五封邮件汇成四列进度表](../../raw/_short/token-plan-playbook-weekly-report-26be3479e515e599.md) · [官网](https://help.aliyun.com/zh/model-studio/token-plan-playbook-weekly-report)
- [长图变数据 · 促销图抽字段 + 文案风险初筛](../../raw/token-plan-user-guide/token-plan-playbook-overview-root/token-plan-playbook-data/token-plan-playbook-poster-audit.md) · [官网](https://help.aliyun.com/zh/model-studio/token-plan-playbook-poster-audit)
- [视频摘要 · 按时间线拆片段](../../raw/token-plan-user-guide/token-plan-playbook-overview-root/token-plan-playbook-data/token-plan-playbook-video-digest.md) · [官网](https://help.aliyun.com/zh/model-studio/token-plan-playbook-video-digest)
- [生活娱乐](../../raw/token-plan-user-guide/token-plan-playbook-overview-root/token-plan-playbook-life.md) · [官网](https://help.aliyun.com/zh/model-studio/token-plan-playbook-life)
- [截图查证 · 看图联网下结论一次跑完](../../raw/_short/token-plan-playbook-auto-screenshot-verify-d026802c12615d37.md) · [官网](https://help.aliyun.com/zh/model-studio/token-plan-playbook-auto-screenshot-verify)
- [品牌虚拟代言人 · 一张形象图出 15 秒口播成片](../../raw/_short/token-plan-playbook-brand-spokesperson-5e3affba92899eba.md) · [官网](https://help.aliyun.com/zh/model-studio/token-plan-playbook-brand-spokesperson)
- [票据 / 文档识别归档](../../raw/token-plan-user-guide/token-plan-playbook-overview-root/token-plan-playbook-data/token-plan-playbook-invoice-ocr.md) · [官网](https://help.aliyun.com/zh/model-studio/token-plan-playbook-invoice-ocr)
- [一句话规划周末出游 · 多步 Agent](../../raw/_short/token-plan-playbook-weekend-planner-d325843fb938098a.md) · [官网](https://help.aliyun.com/zh/model-studio/token-plan-playbook-weekend-planner)
- [父母用药管家 · 服药 / 开药双提醒](../../raw/token-plan-user-guide/token-plan-playbook-overview-root/token-plan-playbook-life/token-plan-playbook-med-reminder.md) · [官网](https://help.aliyun.com/zh/model-studio/token-plan-playbook-med-reminder)
- [居家安全 · 拍张照排查隐患](../../raw/token-plan-user-guide/token-plan-playbook-overview-root/token-plan-playbook-life/token-plan-playbook-home-hazard.md) · [官网](https://help.aliyun.com/zh/model-studio/token-plan-playbook-home-hazard)
- [时光影像信 · 把想说的话做成会动、能听的一封信](../../raw/token-plan-user-guide/token-plan-playbook-overview-root/token-plan-playbook-life/token-plan-playbook-photo-letter.md) · [官网](https://help.aliyun.com/zh/model-studio/token-plan-playbook-photo-letter)
- [求职职场](../../raw/token-plan-user-guide/token-plan-playbook-overview-root/token-plan-playbook-career.md) · [官网](https://help.aliyun.com/zh/model-studio/token-plan-playbook-career)
- [简历诊断 · 按 JD 改写](../../raw/_short/token-plan-playbook-resume-doctor-b470a9b687423f13.md) · [官网](https://help.aliyun.com/zh/model-studio/token-plan-playbook-resume-doctor)
- [AI 面试教练 · 出题追问打分](../../raw/_short/token-plan-playbook-interview-coach-55ec312f60d5cb25.md) · [官网](https://help.aliyun.com/zh/model-studio/token-plan-playbook-interview-coach)
- [三维 CAD 建模 · 出 STEP/STL 文件](../../raw/token-plan-user-guide/token-plan-playbook-overview-root/token-plan-playbook-career/token-plan-playbook-cad-3d.md) · [官网](https://help.aliyun.com/zh/model-studio/token-plan-playbook-cad-3d)
- [教育社群故事化群日报](../../raw/_short/token-plan-playbook-group-daily-report-2a0de664d878af72.md) · [官网](https://help.aliyun.com/zh/model-studio/token-plan-playbook-group-daily-report)
- [交互式教育解题 · 一题变讲解网页](../../raw/token-plan-user-guide/token-plan-playbook-overview-root/token-plan-playbook-career/token-plan-playbook-edu-solver.md) · [官网](https://help.aliyun.com/zh/model-studio/token-plan-playbook-edu-solver)
- [老照片修复上色 / 证件照换装](../../raw/token-plan-user-guide/token-plan-playbook-overview-root/token-plan-playbook-life/token-plan-playbook-old-photo.md) · [官网](https://help.aliyun.com/zh/model-studio/token-plan-playbook-old-photo)
- [OpenClaw 个人任务管家](../../raw/_short/token-plan-playbook-openclaw-agent-9d910d09586aa9a6.md) · [官网](https://help.aliyun.com/zh/model-studio/token-plan-playbook-openclaw-agent)
- [AI 代码安全审计 · 定位到修复](../../raw/_short/token-plan-playbook-code-security-708e324d98d8a749.md) · [官网](https://help.aliyun.com/zh/model-studio/token-plan-playbook-code-security)


