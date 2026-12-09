# token plan playbook overview root

Token Plan 玩法攻略是百炼平台面向订阅用户提供的一组实测用例集合，覆盖 AI Coding、内容创作、资料与数据处理、生活娱乐、求职职场五大场景。每个玩法给出可直接复制的提示词、调用链和实测产出，开发者可据此快速验证模型能力边界并估算 Credits 消耗。本页作为总览入口，汇总各分类涉及的模型、关键参数与共性的使用约束。

## 玩法分类与入口

订阅分为个人版（按套餐购买后获取 API Key）与团队版（按坐席订阅，管理员分配席位后成员获取 Key），具体入口与分类导航见 [玩法概览](../../raw/token-plan-user-guide/token-plan-playbook-overview-root/token-plan-playbook-overview.md)。五大分类如下：

| 分类 | 典型任务 | 主要模态 |
| --- | --- | --- |
| AI Coding / 开发 | 增量加功能、代码安全审计、PR 评审、命令预检、截图变代码、文档驱动开发 | 文本 + 视觉理解 |
| 自媒体 / 内容创作 | 空镜短片、图生视频、IP 头像/表情包、封面图文案、短剧分镜、TTS 配音 | 文生图 / 文生视频 / 语音 |
| 资料与数据处理 | 表格清洗分析、网页提数、合同体检、票据 OCR、长文问答、RAG、视频摘要 | 文本 + 视觉 + 联网 |
| 生活娱乐 | 出游规划、老照片修复、居家隐患排查、用药管家、影像信 | 多模态串联 |
| 求职职场 | 简历诊断、面试教练、CAD 建模、群日报、交互解题 | 文本 + 本地执行 |

完整子玩法列表分别见 [AI Coding / 开发](../../raw/token-plan-user-guide/token-plan-playbook-overview-root/token-plan-playbook-coding.md)、[资料与数据处理](../../raw/token-plan-user-guide/token-plan-playbook-overview-root/token-plan-playbook-data.md) 等分类页。

## 涉及的模型与能力分工

各玩法按任务复杂度选择不同档位的模型，常见分工如下：

- **`qwen3.8-max`**：深度思考型，用于长文推理、合同组合风险识别、文档驱动开发、CAD 脚本生成、短剧分镜等需要严谨推导的任务。
- **`qwen3.7-max`**：用于 Qoder 内的存量代码增量开发、多轮面试教练、群日报结构化。
- **`qwen3.7-plus`**：视觉理解主力（界面体检、票据 OCR、居家隐患、识图选品），也承担长上下文速读、RAG 查询改写与精排、网页抓取（Responses API + `web_extractor`）。
- **`qwen3.8-flash`**：低延迟判定型，用于命令预检、commit 拆分、PR 评审、视频时间线摘要、看板截图还原。
- **`qwen4-max`**：合规闸门像素比对判定、产线视频逐件质检。
- **`model=auto`**：个人版智能路由，单入口自动匹配底层能力，适合异构小任务与"看图 + 联网查证"一次跑完的场景，详见 [异构任务台账 · 一个入口全收](../../raw/_short/token-plan-playbook-auto-mixed-tasks-913c741511d3e70d.md)。
- **图像 / 视频 / 语音**：`wan2.7-image`（文生图与参考图编辑）、`wan3.0-video`（原生音画同步长片、first_frame 口播）、`happyhorse-1.1-t2v` / `happyhorse-1.1-i2v`（文生/图生视频）、`qwen-audio-3.0-tts-plus`（语音合成）。

> **注意**：`qwen-audio-3.0-tts-plus` 没有内置系统音色，需先通过音色克隆或音色设计接口创建音色 ID 再传入；若想直接用系统音色（如 `longanyang`），应改用 `cosyvoice-v3-flash`。这一点在 [睡前故事配音](../../raw/_short/token-plan-playbook-bedtime-story-tts-1cff107f4ff37a83.md) 中有明确说明，接入前务必确认。

## 关键参数与调用约定

**Base URL 与 Key**：Token Plan 的 Key 以 `sk-sp-` 开头，必须与专用 Base URL 配套使用，不能混用普通 DashScope 端点：

```bash
export BASE_URL="https://token-plan.cn-beijing.maas.aliyuncs.com"
export API_KEY="sk-sp-xxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxx"
```

**思考模式开关**：flash 系列默认开启思考。对延迟敏感、输出结构固定的预检类任务（命令预检、commit 拆分、提交前 PR 预筛）建议关闭：

```json
{ "model": "qwen3.8-flash", "enable_thinking": false }
```

OpenAI 兼容模式下 `enable_thinking` 放在请求体顶层。合并前的正式评审可再开思考跑一轮，两种模式的差异在 [代码评审 · PR 合并前先过一遍 diff](../../raw/_short/token-plan-playbook-code-review-6207a5946b902e22.md) 中有对照实测。

**视频生成参数**：`duration`、`resolution`、`ratio` 控制时长/分辨率/画幅；全部视频与出图命令加 `--watermark false` 关闭右下角"AI 生成"水印。首帧图若带水印会原样带进成片，因此图片和视频都要关。30 秒 1080P 长片生成耗时在十分钟量级，用 `--async` 先取 `task_id` 再手动轮询，避免客户端超时。

**结构化输出**：命令预检固定 5 字段 JSON（`cmd/level/action/reason/safer`），PR 评审固定 `verdict/issues/not_issues/missing_tests`，短剧分镜按 `shots[].seconds` 加总卡时长——这类任务把字段和取值枚举写死在提示词里，便于接进自动化流程。

## 使用方式与通用套路

1. **挑最接近的任务起步**：每个玩法都附可复制提示词与实测产出，先跑通示例再替换为自己的素材。
2. **大输入分轮喂**：陌生大仓库先用 `ast` 抽签名骨架（约原码 10%）让模型出架构地图并点名文件，再补全文出调用链，见 [代码调研 · 摸清陌生项目架构](../../raw/_short/token-plan-playbook-code-survey-2822382016630c3c.md)。
3. **数据留本地、只让模型写脚本**：脏表分析只发表头 + 20 行样本让模型写清洗脚本，整份数据本地跑；CAD 建模、群日报渲染、影像信合片同理，本地执行不耗 Credits。
4. **把约束写成可测量的数字**：图生视频控运动用"起点画面 25%、5 秒内位移 ≥35%、穿过 ≥3 个参照物"替代文艺描述；换装组照把"身份锁定"写在提示词第一句，且每次都用同一张参考图而非上一张产出。
5. **多模态串联**：文本 → 语音 → 出图 → 图生视频 → 本地 ffmpeg 合成，一份素材多处复用（如同一段童话既做视频又做配音）。

## 限制与注意事项

- **消耗口径**：图片/视频转成的 tokens 计入输入侧，尺寸越大、时长越长输入越贵；参考图编辑比纯文生图明显更贵；带自审的第二轮编码要回读全部代码，比第一轮贵。语音合成按字符计量，与文本 tokens 口径不同。所有实际消耗以控制台"用量详情"为准。
- **先小后大**：视频类首次试跑用 5 秒 / 720P 确认主体不崩、运动成立后再加时长或提分辨率；异步任务完成后统一结算。
- **数据安全**：代码、合同、票据进上下文即发送到服务端。真实密钥、内网地址、客户数据请替换为占位符再提交，保留结构模型仍能识别问题；发票等敏感字段先脱敏。
- **能力边界**：命令预检、居家隐患排查、合规判定均为辅助预检，不替代人工确认与持证专业检测；医疗日期等关键计算交给确定性 JS，不让大模型直接算；人物一致性交叉比对不是权威人脸识别，重要用途需自行复核。
- **合规**：真人照片换装须获本人同意，不得用于伪造身份或误导性宣传；口播台词避免"必爆/最强/第一"等绝对化表述。

> **注意**：各玩法页面展示的产出均为 AI 生成的演示素材（部分理财页面、产线零件、海报为合成虚构材料），不构成效果承诺；文中模型版本号（如 `qwen3.8-max`、`wan3.0-video`）以控制台实际可用模型列表为准，接入前请核对当前地域支持的模型与接口协议。

## 来源文档

- [玩法攻略](../../raw/token-plan-user-guide/token-plan-playbook-overview-root.md) · [官网](https://help.aliyun.com/zh/model-studio/token-plan-playbook-overview-root)
- [玩法概览](../../raw/token-plan-user-guide/token-plan-playbook-overview-root/token-plan-playbook-overview.md) · [官网](https://help.aliyun.com/zh/model-studio/token-plan-playbook-overview)
- [AI Coding / 开发](../../raw/token-plan-user-guide/token-plan-playbook-overview-root/token-plan-playbook-coding.md) · [官网](https://help.aliyun.com/zh/model-studio/token-plan-playbook-coding)
- [合规闸门 · 改前改后各截一张图](../../raw/_short/token-plan-playbook-compliance-gate-8536197a9114aeab.md) · [官网](https://help.aliyun.com/zh/model-studio/token-plan-playbook-compliance-gate)
- [AI Coding · 给现有系统加功能](../../raw/_short/token-plan-playbook-ai-coding-feature-e154a3b75b51dad5.md) · [官网](https://help.aliyun.com/zh/model-studio/token-plan-playbook-ai-coding-feature)
- [一句话生成可玩小游戏](../../raw/token-plan-user-guide/token-plan-playbook-overview-root/token-plan-playbook-coding/token-plan-playbook-mini-game.md) · [官网](https://help.aliyun.com/zh/model-studio/token-plan-playbook-mini-game)
- [Qoder 搭个人小工具](../../raw/token-plan-user-guide/token-plan-playbook-overview-root/token-plan-playbook-coding/token-plan-playbook-qoder-tool.md) · [官网](https://help.aliyun.com/zh/model-studio/token-plan-playbook-qoder-tool)
- [AI 代码安全审计 · 定位到修复](../../raw/_short/token-plan-playbook-code-security-708e324d98d8a749.md) · [官网](https://help.aliyun.com/zh/model-studio/token-plan-playbook-code-security)
- [代码调研 · 摸清陌生项目架构](../../raw/_short/token-plan-playbook-code-survey-2822382016630c3c.md) · [官网](https://help.aliyun.com/zh/model-studio/token-plan-playbook-code-survey)
- [文档驱动开发 · 一份文档换一个系统](../../raw/_short/token-plan-playbook-doc-driven-dev-8f2d9ecd95fc1526.md) · [官网](https://help.aliyun.com/zh/model-studio/token-plan-playbook-doc-driven-dev)
- [界面体检 · 截图挑毛病与定位报错](../../raw/token-plan-user-guide/token-plan-playbook-overview-root/token-plan-playbook-coding/token-plan-playbook-ui-review.md) · [官网](https://help.aliyun.com/zh/model-studio/token-plan-playbook-ui-review)
- [截图变代码 · 数据看板照结构还原](../../raw/_short/token-plan-playbook-screenshot-to-code-7ba30651d1162fcc.md) · [官网](https://help.aliyun.com/zh/model-studio/token-plan-playbook-screenshot-to-code)
- [命令预检 · 执行前先过一道风险检查](../../raw/token-plan-user-guide/token-plan-playbook-overview-root/token-plan-playbook-coding/token-plan-playbook-cmd-guard.md) · [官网](https://help.aliyun.com/zh/model-studio/token-plan-playbook-cmd-guard)
- [提交信息 · 一上午的改动自动拆 commit](../../raw/_short/token-plan-playbook-commit-writer-94e9697f7fd63dec.md) · [官网](https://help.aliyun.com/zh/model-studio/token-plan-playbook-commit-writer)
- [自媒体 / 内容创作](../../raw/token-plan-user-guide/token-plan-playbook-overview-root/token-plan-playbook-content.md) · [官网](https://help.aliyun.com/zh/model-studio/token-plan-playbook-content)
- [代码评审 · PR 合并前先过一遍 diff](../../raw/_short/token-plan-playbook-code-review-6207a5946b902e22.md) · [官网](https://help.aliyun.com/zh/model-studio/token-plan-playbook-code-review)
- [电影级空镜短片 · 一条提示词出 30 秒 1080P 素材](../../raw/_short/token-plan-playbook-cinematic-broll-c43be96de389e198.md) · [官网](https://help.aliyun.com/zh/model-studio/token-plan-playbook-cinematic-broll)
- [儿童趣味动物视频生成](../../raw/_short/token-plan-playbook-kids-animal-video-967074b83405e018.md) · [官网](https://help.aliyun.com/zh/model-studio/token-plan-playbook-kids-animal-video)
- [个人 IP 头像 / 表情包](../../raw/_short/token-plan-playbook-ip-avatar-sticker-bbdec5f462619dd0.md) · [官网](https://help.aliyun.com/zh/model-studio/token-plan-playbook-ip-avatar-sticker)
- [睡前故事配音](../../raw/_short/token-plan-playbook-bedtime-story-tts-1cff107f4ff37a83.md) · [官网](https://help.aliyun.com/zh/model-studio/token-plan-playbook-bedtime-story-tts)
- [商品图变展示视频 · 静图秒变主图短视频](../../raw/_short/token-plan-playbook-product-video-c4f20a17c5e5038f.md) · [官网](https://help.aliyun.com/zh/model-studio/token-plan-playbook-product-video)
- [小红书封面图 / 文案一次出](../../raw/_short/token-plan-playbook-redbook-cover-ccd936ef7e545cbb.md) · [官网](https://help.aliyun.com/zh/model-studio/token-plan-playbook-redbook-cover)
- [短剧脚本 · 把干货稿改成能拍的分镜](../../raw/_short/token-plan-playbook-drama-script-32b767e255cc1c6a.md) · [官网](https://help.aliyun.com/zh/model-studio/token-plan-playbook-drama-script)
- [资料与数据处理](../../raw/token-plan-user-guide/token-plan-playbook-overview-root/token-plan-playbook-data.md) · [官网](https://help.aliyun.com/zh/model-studio/token-plan-playbook-data)
- [产线质检 · 视频看一遍逐件判定](../../raw/_short/token-plan-playbook-production-line-qc-a20f438fb3424ba4.md) · [官网](https://help.aliyun.com/zh/model-studio/token-plan-playbook-production-line-qc)
- [让人物动起来 · 图生视频精准控运动](../../raw/_short/token-plan-playbook-motion-control-2a1315caacc167b5.md) · [官网](https://help.aliyun.com/zh/model-studio/token-plan-playbook-motion-control)
- [表格分析 · 脏数据出结论](../../raw/_short/token-plan-playbook-sheet-analysis-469d63b26deef69d.md) · [官网](https://help.aliyun.com/zh/model-studio/token-plan-playbook-sheet-analysis)
- [人物一致性换装组照 · 锁住这张脸，只换衣服和场景](../../raw/_short/token-plan-playbook-outfit-change-6fe25554acf7440f.md) · [官网](https://help.aliyun.com/zh/model-studio/token-plan-playbook-outfit-change)
- [网页提数 · 指定字段抓成表](../../raw/token-plan-user-guide/token-plan-playbook-overview-root/token-plan-playbook-data/token-plan-playbook-web-extract.md) · [官网](https://help.aliyun.com/zh/model-studio/token-plan-playbook-web-extract)
- [异构任务台账 · 一个入口全收](../../raw/_short/token-plan-playbook-auto-mixed-tasks-913c741511d3e70d.md) · [官网](https://help.aliyun.com/zh/model-studio/token-plan-playbook-auto-mixed-tasks)
- [合同体检 · 挑出对我不利的条款](../../raw/_short/token-plan-playbook-contract-review-f857f12da37cd85e.md) · [官网](https://help.aliyun.com/zh/model-studio/token-plan-playbook-contract-review)
- [跨境选品 · 识图定价](../../raw/token-plan-user-guide/token-plan-playbook-overview-root/token-plan-playbook-data/token-plan-playbook-cross-border.md) · [官网](https://help.aliyun.com/zh/model-studio/token-plan-playbook-cross-border)
- [长文 / 论文 / 合同秒读问答](../../raw/token-plan-user-guide/token-plan-playbook-overview-root/token-plan-playbook-data/token-plan-playbook-doc-qa.md) · [官网](https://help.aliyun.com/zh/model-studio/token-plan-playbook-doc-qa)
- [个人知识库问答 · RAG 三段式](../../raw/_short/token-plan-playbook-knowledge-rag-62fac534326f04c7.md) · [官网](https://help.aliyun.com/zh/model-studio/token-plan-playbook-knowledge-rag)
- [票据 / 文档识别归档](../../raw/token-plan-user-guide/token-plan-playbook-overview-root/token-plan-playbook-data/token-plan-playbook-invoice-ocr.md) · [官网](https://help.aliyun.com/zh/model-studio/token-plan-playbook-invoice-ocr)
- [视频摘要 · 按时间线拆片段](../../raw/token-plan-user-guide/token-plan-playbook-overview-root/token-plan-playbook-data/token-plan-playbook-video-digest.md) · [官网](https://help.aliyun.com/zh/model-studio/token-plan-playbook-video-digest)
- [生活娱乐](../../raw/token-plan-user-guide/token-plan-playbook-overview-root/token-plan-playbook-life.md) · [官网](https://help.aliyun.com/zh/model-studio/token-plan-playbook-life)
- [截图查证 · 看图联网下结论一次跑完](../../raw/_short/token-plan-playbook-auto-screenshot-verify-d026802c12615d37.md) · [官网](https://help.aliyun.com/zh/model-studio/token-plan-playbook-auto-screenshot-verify)
- [品牌虚拟代言人 · 一张形象图出 15 秒口播成片](../../raw/_short/token-plan-playbook-brand-spokesperson-5e3affba92899eba.md) · [官网](https://help.aliyun.com/zh/model-studio/token-plan-playbook-brand-spokesperson)
- [老照片修复上色 / 证件照换装](../../raw/token-plan-user-guide/token-plan-playbook-overview-root/token-plan-playbook-life/token-plan-playbook-old-photo.md) · [官网](https://help.aliyun.com/zh/model-studio/token-plan-playbook-old-photo)
- [父母用药管家 · 服药 / 开药双提醒](../../raw/token-plan-user-guide/token-plan-playbook-overview-root/token-plan-playbook-life/token-plan-playbook-med-reminder.md) · [官网](https://help.aliyun.com/zh/model-studio/token-plan-playbook-med-reminder)
- [求职职场](../../raw/token-plan-user-guide/token-plan-playbook-overview-root/token-plan-playbook-career.md) · [官网](https://help.aliyun.com/zh/model-studio/token-plan-playbook-career)
- [简历诊断 · 按 JD 改写](../../raw/_short/token-plan-playbook-resume-doctor-b470a9b687423f13.md) · [官网](https://help.aliyun.com/zh/model-studio/token-plan-playbook-resume-doctor)
- [AI 面试教练 · 出题追问打分](../../raw/_short/token-plan-playbook-interview-coach-55ec312f60d5cb25.md) · [官网](https://help.aliyun.com/zh/model-studio/token-plan-playbook-interview-coach)
- [三维 CAD 建模 · 出 STEP/STL 文件](../../raw/token-plan-user-guide/token-plan-playbook-overview-root/token-plan-playbook-career/token-plan-playbook-cad-3d.md) · [官网](https://help.aliyun.com/zh/model-studio/token-plan-playbook-cad-3d)
- [教育社群故事化群日报](../../raw/_short/token-plan-playbook-group-daily-report-2a0de664d878af72.md) · [官网](https://help.aliyun.com/zh/model-studio/token-plan-playbook-group-daily-report)
- [居家安全 · 拍张照排查隐患](../../raw/token-plan-user-guide/token-plan-playbook-overview-root/token-plan-playbook-life/token-plan-playbook-home-hazard.md) · [官网](https://help.aliyun.com/zh/model-studio/token-plan-playbook-home-hazard)
- [交互式教育解题 · 一题变讲解网页](../../raw/token-plan-user-guide/token-plan-playbook-overview-root/token-plan-playbook-career/token-plan-playbook-edu-solver.md) · [官网](https://help.aliyun.com/zh/model-studio/token-plan-playbook-edu-solver)
- [时光影像信 · 把想说的话做成会动、能听的一封信](../../raw/token-plan-user-guide/token-plan-playbook-overview-root/token-plan-playbook-life/token-plan-playbook-photo-letter.md) · [官网](https://help.aliyun.com/zh/model-studio/token-plan-playbook-photo-letter)
- [周报汇总 · 五封邮件汇成四列进度表](../../raw/_short/token-plan-playbook-weekly-report-26be3479e515e599.md) · [官网](https://help.aliyun.com/zh/model-studio/token-plan-playbook-weekly-report)
- [长图变数据 · 促销图抽字段 + 文案风险初筛](../../raw/token-plan-user-guide/token-plan-playbook-overview-root/token-plan-playbook-data/token-plan-playbook-poster-audit.md) · [官网](https://help.aliyun.com/zh/model-studio/token-plan-playbook-poster-audit)
- [OpenClaw 个人任务管家](../../raw/_short/token-plan-playbook-openclaw-agent-9d910d09586aa9a6.md) · [官网](https://help.aliyun.com/zh/model-studio/token-plan-playbook-openclaw-agent)
- [一句话规划周末出游 · 多步 Agent](../../raw/_short/token-plan-playbook-weekend-planner-d325843fb938098a.md) · [官网](https://help.aliyun.com/zh/model-studio/token-plan-playbook-weekend-planner)


