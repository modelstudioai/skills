# token plan playbook overview root

Token Plan 玩法攻略是百炼平台面向开发者与个人用户的实测用例集合，覆盖 AI Coding、内容创作、资料与数据处理、生活娱乐、求职职场五大场景。每个玩法提供可复制的提示词、明确的模型调用链和实测产出，开发者可直接复用或按需改造。本页汇总各玩法涉及的模型能力、关键参数、接入方式与使用限制。

## 订阅入口与玩法分类

Token Plan 分为两种订阅形态：

- **个人版**：按套餐订阅，购买后获取 API Key（以 `sk-sp-` 开头）。
- **团队版**：按坐席订阅，管理员分配席位后成员各自获取 API Key。

完整分类与入口见 [玩法概览](../../raw/token-plan-user-guide/token-plan-playbook-overview-root/token-plan-playbook-overview.md)。五大分类分别为：

| 分类 | 典型任务 |
| --- | --- |
| AI Coding / 开发 | 增量加功能、代码安全审计、PR 评审、commit 拆分、命令预检、截图变代码、文档驱动开发 |
| 自媒体 / 内容创作 | 文生视频、图生视频、文生图、语音合成、封面文案、分镜脚本 |
| 资料与数据处理 | 表格清洗分析、网页提数、合同体检、票据 OCR、长文问答、RAG、周报汇总、视频摘要 |
| 生活娱乐 | 出游规划、照片修复、居家排查、用药管家、影像信、任务管家 |
| 求职职场 | 简历诊断、面试练习、CAD 建模、群日报、互动解题 |

> **注意**：[玩法攻略](../../raw/token-plan-user-guide/token-plan-playbook-overview-root.md) 作为总览页仅指向玩法概览，实际内容分布在五个分类子页及其下属玩法页中；求职职场分类在原始文档集中未展开具体玩法条目，使用前请以控制台最新目录为准。

## 支持的模型与能力矩阵

各玩法按任务类型选用不同模型，主要涉及以下能力：

### 文本生成与推理

- `qwen3.8-max` / `qwen4-max`：深度思考、长上下文，用于合同体检、代码调研、文档驱动开发、合规判定、产线质检等复杂推理任务。
- `qwen3.7-plus`：通用文本 + 视觉理解 + 工具编排，用于表格分析脚本生成、论文速读、RAG、识图定价、多步 Agent 规划。
- `qwen3.7-max`：Qoder / OpenClaw 内的编码与编排主力。
- `qwen3.8-flash`：低延迟场景，用于命令预检、commit 拆分、PR 评审、周报汇总、截图还原、促销图审核、视频摘要。
- `model=auto`：Token Plan 个人版提供的智能路由入口，按请求内容自动匹配底层能力，支持文本、图片、联网混合任务，无需手动选模型。详见 [异构任务台账 · 一个入口全收](../../raw/_short/token-plan-playbook-auto-mixed-tasks-913c741511d3e70d.md)。

### 图像生成与编辑

- `wan2.7-image`：文生图 + 参考图编辑，用于 IP 头像、表情包、换装组照、老照片修复、证件照换底、商品主图、分镜图。参考图编辑时身份锁定须写在提示词最前面。

### 视频生成

- `wan3.0-video`：文生视频 / first_frame 模式，支持最长 30 秒、1080P、原生音画同步（含人声口型），用于电影级空镜与虚拟代言人口播。
- `happyhorse-1.1-t2v`：文生视频，5s / 720P 起步，用于儿童动画等轻量场景。
- `happyhorse-1.1-i2v`：图生视频，用于商品展示、人物走位控制、分镜动态化。

### 语音合成

- `qwen-audio-3.0-tts-plus`：无内置系统音色，需先通过音色克隆或音色设计接口创建音色 ID。
- `cosyvoice-v3-flash`：提供系统音色（如 `longanyang`），可直接使用。

### 工具与扩展

- `web_search`：联网搜索，由模型在 Responses API 内自动触发，按成功调用次数单独计费。
- `web_extractor`：网页正文抓取，比联网搜索更适合按字段精确提取。
- `code_interpreter`：代码解释器，用于预算计算等确定性运算。

## 关键参数与接入配置

### Base URL 与 API Key

Token Plan 使用独立的 Base URL，Key 以 `sk-sp-` 开头，必须配套使用：

```bash
export BASE_URL="https://token-plan.cn-beijing.maas.aliyuncs.com"
export API_KEY="sk-sp-xxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxx"
```

### 思考模式开关

`enable_thinking` 控制是否启用深度推理，OpenAI 兼容模式下放在请求体顶层：

- **关闭**（`false`）：适用于命令预检、commit 拆分、批量字段抽取等要求低延迟的场景。`qwen3.8-flash` 默认开启思考，预检类任务建议显式关闭。
- **开启**（默认）：适用于 PR 合并前终审、合同体检、周报风险挖掘等需要推理深度的场景。

同一份 PR diff 关思考与开思考的产出差异可参考 [代码评审 · PR 合并前先过一遍 diff](../../raw/_short/token-plan-playbook-code-review-6207a5946b902e22.md)。

### 视频生成参数

| 参数 | 说明 |
| --- | --- |
| `duration` | 时长（秒），wan3.0-video 最长 30，happyhorse 系列建议先 5 秒验证 |
| `resolution` | 分辨率，首次试跑建议 720P |
| `ratio` | 画面比例，如 16:9、3:4 |
| `--watermark false` | 关闭右下角"AI 生成"水印；首帧图也需关闭，否则水印会带入成片 |
| `--async` | 长片（30 秒 1080P）生成耗时十分钟量级，建议异步取 task_id 后手动轮询 |

### 结构化输出

多个玩法要求固定 JSON schema 输出（命令预检 5 字段、commit 列表、PR 评审三级意见、促销图字段表、质检判定等），提示词中需明确"只返回 JSON，不输出其他文字"并逐字段定义取值范围。

## 使用方式与典型调用链

### 单轮直出

一句话需求 → 模型一次产出完整结果。适用于小游戏生成、记账本、封面文案等。示例见 [一句话生成可玩小游戏](../../raw/token-plan-user-guide/token-plan-playbook-overview-root/token-plan-playbook-coding/token-plan-playbook-mini-game.md)。

### 多轮 Agent 循环

出码 → 自审修复 → 最终产出。第二轮需回读全部代码，消耗明显高于第一轮。适用于 Qoder 搭工具、截图变代码补交互等。

### 两轮调研法

先喂签名骨架（约原码 10%）出架构地图并点名文件 → 按点名文件补全文出调用链。避免一次性塞入大仓库，详见 [代码调研 · 摸清陌生项目架构](../../raw/_short/token-plan-playbook-code-survey-2822382016630c3c.md)。

### 多模态串联

文本润色 → TTS 配音 → 文生图出分镜 → 图生视频 → 本地 ffmpeg 合成。各环节独立计费，合片不耗 Credits。先用单个分镜跑通再补齐其余。

### 数据留本地

只发表头 + 样本让模型写清洗分析脚本，整份数据不上传。适用于含客户信息的业务表格，详见 [表格分析 · 脏数据出结论](../../raw/_short/token-plan-playbook-sheet-analysis-469d63b26deef69d.md)。

### model=auto 一站式

文本、图片、联网混合任务统一用 `model=auto` + Responses API，无需切换模型或配置参数。看图与检索可在同一响应内完成。

## 限制与注意事项

### 消耗与计量

- 视频生成的 Credits 消耗显著高于文本和图像，且随时长与分辨率上升；异步任务完成后统一结算。
- 图片/视频输入会转成 image_tokens / video_tokens 计入输入侧，尺寸越大、时长越长消耗越高。
- 参考图编辑时参考图输入是消耗大头；多套造型每次都用同一张原始参考图，不要拿上一张产出继续改，否则一致性误差逐张累积。
- 语音合成按字符数计量，与文本模型的 tokens 口径不同。
- 所有实际消耗以控制台"用量详情"为准，首次试跑建议用短时长、低分辨率确认单次成本后再放量。

### 数据安全

- 代码、合同、票据等内容进上下文即发送到服务端。真实密钥、内网地址、客户数据请替换为占位符后再提交，保留结构即可让模型识别问题。
- 表格分析等场景优先采用"模型写脚本、数据留本地"模式。
- 用真人照片做换装/修复务必获得本人同意，不得用于伪造身份或误导性宣传。

### 产出可靠性

- 所有玩法页面展示内容均为 AI 模型生成，仅供参考，不构成效果承诺。
- 图生视频的运动控制是最不稳定的环节，同一条提示词多次运行结果有差异；验收时看相对参照物的真实位移，而非仅看"有没有动"。
- 商品类视频最怕主体变形，产品完全锁定 + 仅光影流动比旋转/移动更稳；带文字/logo 的包装建议后期叠回真实标签。
- 视觉模型做的人物一致性交叉比对不是权威人脸识别，重要用途需自行复核。
- 居家安全排查只做基于照片的隐患提示，不替代专业安全检测；燃气、电路、承重等问题请找持证人员。
- 用药管家等健康相关应用中，日期与库存必须由确定性 JS 计算，不让大模型直接算医疗相关日期；页面须注明"不提供用药建议，以医生处方为准"。
- 合同体检、合规闸门等法律/合规类产出仅供评审参考，不构成法律意见。

### 模型特定约束

- `qwen-audio-3.0-tts-plus` 无内置系统音色，必须先创建音色 ID；如需开箱即用可改用 `cosyvoice-v3-flash`。
- `qwen3.8-flash` 默认开启思考，低延迟预检场景需显式设置 `enable_thinking: false`。
- 长视频（30 秒 1080P）生成耗时十分钟量级，客户端同步轮询可能超时，建议使用 `--async`。
- 视频时间戳精度有限（实测为整 5 秒刻度），精细剪辑需人工校准。

> **注意**：部分玩法文档中的模型版本号（如 `qwen3.7-max`、`qwen3.8-max`、`qwen4-max`）反映的是撰写时的可用版本，百炼平台模型持续迭代，实际调用时请以控制台"模型大全"页列出的当前可用模型 ID 为准，避免因版本下线导致调用失败。

## 来源文档

- [玩法概览](../../raw/token-plan-user-guide/token-plan-playbook-overview-root/token-plan-playbook-overview.md) · [官网](https://help.aliyun.com/zh/model-studio/token-plan-playbook-overview)
- [AI Coding / 开发](../../raw/token-plan-user-guide/token-plan-playbook-overview-root/token-plan-playbook-coding.md) · [官网](https://help.aliyun.com/zh/model-studio/token-plan-playbook-coding)
- [玩法攻略](../../raw/token-plan-user-guide/token-plan-playbook-overview-root.md) · [官网](https://help.aliyun.com/zh/model-studio/token-plan-playbook-overview-root)
- [合规闸门 · 改前改后各截一张图](../../raw/_short/token-plan-playbook-compliance-gate-8536197a9114aeab.md) · [官网](https://help.aliyun.com/zh/model-studio/token-plan-playbook-compliance-gate)
- [AI Coding · 给现有系统加功能](../../raw/_short/token-plan-playbook-ai-coding-feature-e154a3b75b51dad5.md) · [官网](https://help.aliyun.com/zh/model-studio/token-plan-playbook-ai-coding-feature)
- [Qoder 搭个人小工具](../../raw/token-plan-user-guide/token-plan-playbook-overview-root/token-plan-playbook-coding/token-plan-playbook-qoder-tool.md) · [官网](https://help.aliyun.com/zh/model-studio/token-plan-playbook-qoder-tool)
- [一句话生成可玩小游戏](../../raw/token-plan-user-guide/token-plan-playbook-overview-root/token-plan-playbook-coding/token-plan-playbook-mini-game.md) · [官网](https://help.aliyun.com/zh/model-studio/token-plan-playbook-mini-game)
- [文档驱动开发 · 一份文档换一个系统](../../raw/_short/token-plan-playbook-doc-driven-dev-8f2d9ecd95fc1526.md) · [官网](https://help.aliyun.com/zh/model-studio/token-plan-playbook-doc-driven-dev)
- [AI 代码安全审计 · 定位到修复](../../raw/_short/token-plan-playbook-code-security-708e324d98d8a749.md) · [官网](https://help.aliyun.com/zh/model-studio/token-plan-playbook-code-security)
- [界面体检 · 截图挑毛病与定位报错](../../raw/token-plan-user-guide/token-plan-playbook-overview-root/token-plan-playbook-coding/token-plan-playbook-ui-review.md) · [官网](https://help.aliyun.com/zh/model-studio/token-plan-playbook-ui-review)
- [命令预检 · 执行前先过一道风险检查](../../raw/token-plan-user-guide/token-plan-playbook-overview-root/token-plan-playbook-coding/token-plan-playbook-cmd-guard.md) · [官网](https://help.aliyun.com/zh/model-studio/token-plan-playbook-cmd-guard)
- [提交信息 · 一上午的改动自动拆 commit](../../raw/_short/token-plan-playbook-commit-writer-94e9697f7fd63dec.md) · [官网](https://help.aliyun.com/zh/model-studio/token-plan-playbook-commit-writer)
- [代码评审 · PR 合并前先过一遍 diff](../../raw/_short/token-plan-playbook-code-review-6207a5946b902e22.md) · [官网](https://help.aliyun.com/zh/model-studio/token-plan-playbook-code-review)
- [自媒体 / 内容创作](../../raw/token-plan-user-guide/token-plan-playbook-overview-root/token-plan-playbook-content.md) · [官网](https://help.aliyun.com/zh/model-studio/token-plan-playbook-content)
- [电影级空镜短片 · 一条提示词出 30 秒 1080P 素材](../../raw/_short/token-plan-playbook-cinematic-broll-c43be96de389e198.md) · [官网](https://help.aliyun.com/zh/model-studio/token-plan-playbook-cinematic-broll)
- [儿童趣味动物视频生成](../../raw/_short/token-plan-playbook-kids-animal-video-967074b83405e018.md) · [官网](https://help.aliyun.com/zh/model-studio/token-plan-playbook-kids-animal-video)
- [睡前故事配音](../../raw/_short/token-plan-playbook-bedtime-story-tts-1cff107f4ff37a83.md) · [官网](https://help.aliyun.com/zh/model-studio/token-plan-playbook-bedtime-story-tts)
- [个人 IP 头像 / 表情包](../../raw/_short/token-plan-playbook-ip-avatar-sticker-bbdec5f462619dd0.md) · [官网](https://help.aliyun.com/zh/model-studio/token-plan-playbook-ip-avatar-sticker)
- [小红书封面图 / 文案一次出](../../raw/_short/token-plan-playbook-redbook-cover-ccd936ef7e545cbb.md) · [官网](https://help.aliyun.com/zh/model-studio/token-plan-playbook-redbook-cover)
- [代码调研 · 摸清陌生项目架构](../../raw/_short/token-plan-playbook-code-survey-2822382016630c3c.md) · [官网](https://help.aliyun.com/zh/model-studio/token-plan-playbook-code-survey)
- [截图变代码 · 数据看板照结构还原](../../raw/_short/token-plan-playbook-screenshot-to-code-7ba30651d1162fcc.md) · [官网](https://help.aliyun.com/zh/model-studio/token-plan-playbook-screenshot-to-code)
- [让人物动起来 · 图生视频精准控运动](../../raw/_short/token-plan-playbook-motion-control-2a1315caacc167b5.md) · [官网](https://help.aliyun.com/zh/model-studio/token-plan-playbook-motion-control)
- [人物一致性换装组照 · 锁住这张脸，只换衣服和场景](../../raw/_short/token-plan-playbook-outfit-change-6fe25554acf7440f.md) · [官网](https://help.aliyun.com/zh/model-studio/token-plan-playbook-outfit-change)
- [资料与数据处理](../../raw/token-plan-user-guide/token-plan-playbook-overview-root/token-plan-playbook-data.md) · [官网](https://help.aliyun.com/zh/model-studio/token-plan-playbook-data)
- [产线质检 · 视频看一遍逐件判定](../../raw/_short/token-plan-playbook-production-line-qc-a20f438fb3424ba4.md) · [官网](https://help.aliyun.com/zh/model-studio/token-plan-playbook-production-line-qc)
- [异构任务台账 · 一个入口全收](../../raw/_short/token-plan-playbook-auto-mixed-tasks-913c741511d3e70d.md) · [官网](https://help.aliyun.com/zh/model-studio/token-plan-playbook-auto-mixed-tasks)
- [表格分析 · 脏数据出结论](../../raw/_short/token-plan-playbook-sheet-analysis-469d63b26deef69d.md) · [官网](https://help.aliyun.com/zh/model-studio/token-plan-playbook-sheet-analysis)
- [网页提数 · 指定字段抓成表](../../raw/token-plan-user-guide/token-plan-playbook-overview-root/token-plan-playbook-data/token-plan-playbook-web-extract.md) · [官网](https://help.aliyun.com/zh/model-studio/token-plan-playbook-web-extract)
- [合同体检 · 挑出对我不利的条款](../../raw/_short/token-plan-playbook-contract-review-f857f12da37cd85e.md) · [官网](https://help.aliyun.com/zh/model-studio/token-plan-playbook-contract-review)
- [票据 / 文档识别归档](../../raw/token-plan-user-guide/token-plan-playbook-overview-root/token-plan-playbook-data/token-plan-playbook-invoice-ocr.md) · [官网](https://help.aliyun.com/zh/model-studio/token-plan-playbook-invoice-ocr)
- [短剧脚本 · 把干货稿改成能拍的分镜](../../raw/_short/token-plan-playbook-drama-script-32b767e255cc1c6a.md) · [官网](https://help.aliyun.com/zh/model-studio/token-plan-playbook-drama-script)
- [跨境选品 · 识图定价](../../raw/token-plan-user-guide/token-plan-playbook-overview-root/token-plan-playbook-data/token-plan-playbook-cross-border.md) · [官网](https://help.aliyun.com/zh/model-studio/token-plan-playbook-cross-border)
- [长文 / 论文 / 合同秒读问答](../../raw/token-plan-user-guide/token-plan-playbook-overview-root/token-plan-playbook-data/token-plan-playbook-doc-qa.md) · [官网](https://help.aliyun.com/zh/model-studio/token-plan-playbook-doc-qa)
- [个人知识库问答 · RAG 三段式](../../raw/_short/token-plan-playbook-knowledge-rag-62fac534326f04c7.md) · [官网](https://help.aliyun.com/zh/model-studio/token-plan-playbook-knowledge-rag)
- [周报汇总 · 五封邮件汇成四列进度表](../../raw/_short/token-plan-playbook-weekly-report-26be3479e515e599.md) · [官网](https://help.aliyun.com/zh/model-studio/token-plan-playbook-weekly-report)
- [长图变数据 · 促销图抽字段 + 文案风险初筛](../../raw/token-plan-user-guide/token-plan-playbook-overview-root/token-plan-playbook-data/token-plan-playbook-poster-audit.md) · [官网](https://help.aliyun.com/zh/model-studio/token-plan-playbook-poster-audit)
- [视频摘要 · 按时间线拆片段](../../raw/token-plan-user-guide/token-plan-playbook-overview-root/token-plan-playbook-data/token-plan-playbook-video-digest.md) · [官网](https://help.aliyun.com/zh/model-studio/token-plan-playbook-video-digest)
- [生活娱乐](../../raw/token-plan-user-guide/token-plan-playbook-overview-root/token-plan-playbook-life.md) · [官网](https://help.aliyun.com/zh/model-studio/token-plan-playbook-life)
- [截图查证 · 看图联网下结论一次跑完](../../raw/_short/token-plan-playbook-auto-screenshot-verify-d026802c12615d37.md) · [官网](https://help.aliyun.com/zh/model-studio/token-plan-playbook-auto-screenshot-verify)
- [品牌虚拟代言人 · 一张形象图出 15 秒口播成片](../../raw/_short/token-plan-playbook-brand-spokesperson-5e3affba92899eba.md) · [官网](https://help.aliyun.com/zh/model-studio/token-plan-playbook-brand-spokesperson)
- [OpenClaw 个人任务管家](../../raw/_short/token-plan-playbook-openclaw-agent-9d910d09586aa9a6.md) · [官网](https://help.aliyun.com/zh/model-studio/token-plan-playbook-openclaw-agent)
- [老照片修复上色 / 证件照换装](../../raw/token-plan-user-guide/token-plan-playbook-overview-root/token-plan-playbook-life/token-plan-playbook-old-photo.md) · [官网](https://help.aliyun.com/zh/model-studio/token-plan-playbook-old-photo)
- [一句话规划周末出游 · 多步 Agent](../../raw/_short/token-plan-playbook-weekend-planner-d325843fb938098a.md) · [官网](https://help.aliyun.com/zh/model-studio/token-plan-playbook-weekend-planner)
- [商品图变展示视频 · 静图秒变主图短视频](../../raw/_short/token-plan-playbook-product-video-c4f20a17c5e5038f.md) · [官网](https://help.aliyun.com/zh/model-studio/token-plan-playbook-product-video)
- [时光影像信 · 把想说的话做成会动、能听的一封信](../../raw/token-plan-user-guide/token-plan-playbook-overview-root/token-plan-playbook-life/token-plan-playbook-photo-letter.md) · [官网](https://help.aliyun.com/zh/model-studio/token-plan-playbook-photo-letter)
- [居家安全 · 拍张照排查隐患](../../raw/token-plan-user-guide/token-plan-playbook-overview-root/token-plan-playbook-life/token-plan-playbook-home-hazard.md) · [官网](https://help.aliyun.com/zh/model-studio/token-plan-playbook-home-hazard)
- [父母用药管家 · 服药 / 开药双提醒](../../raw/token-plan-user-guide/token-plan-playbook-overview-root/token-plan-playbook-life/token-plan-playbook-med-reminder.md) · [官网](https://help.aliyun.com/zh/model-studio/token-plan-playbook-med-reminder)
- [简历诊断 · 按 JD 改写](../../raw/_short/token-plan-playbook-resume-doctor-b470a9b687423f13.md) · [官网](https://help.aliyun.com/zh/model-studio/token-plan-playbook-resume-doctor)
- [求职职场](../../raw/token-plan-user-guide/token-plan-playbook-overview-root/token-plan-playbook-career.md) · [官网](https://help.aliyun.com/zh/model-studio/token-plan-playbook-career)
- [教育社群故事化群日报](../../raw/_short/token-plan-playbook-group-daily-report-2a0de664d878af72.md) · [官网](https://help.aliyun.com/zh/model-studio/token-plan-playbook-group-daily-report)
- [交互式教育解题 · 一题变讲解网页](../../raw/token-plan-user-guide/token-plan-playbook-overview-root/token-plan-playbook-career/token-plan-playbook-edu-solver.md) · [官网](https://help.aliyun.com/zh/model-studio/token-plan-playbook-edu-solver)
- [AI 面试教练 · 出题追问打分](../../raw/_short/token-plan-playbook-interview-coach-55ec312f60d5cb25.md) · [官网](https://help.aliyun.com/zh/model-studio/token-plan-playbook-interview-coach)
- [三维 CAD 建模 · 出 STEP/STL 文件](../../raw/token-plan-user-guide/token-plan-playbook-overview-root/token-plan-playbook-career/token-plan-playbook-cad-3d.md) · [官网](https://help.aliyun.com/zh/model-studio/token-plan-playbook-cad-3d)


