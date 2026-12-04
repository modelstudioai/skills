# token plan playbook overview root

Token Plan 玩法库是百炼平台面向订阅用户提供的一组实测用例集合，覆盖 AI Coding、内容创作、资料与数据处理、生活娱乐、求职职场五大场景。每个玩法给出可复制的提示词、明确的模型调用链和实测产出，开发者可直接套用或改造接入自己的流程。本页汇总各玩法涉及的模型、关键参数与通用注意事项，作为进入具体玩法前的索引。

## 订阅入口与玩法分类

订阅分两种形态（见 [玩法概览](../../raw/token-plan-user-guide/token-plan-playbook-overview-root/token-plan-playbook-overview.md)）：

- **个人版**：按套餐订阅，购买后直接获取 API Key。
- **团队版**：按坐席订阅，管理员分配席位后成员各自获取 API Key。

五大分类及典型任务：

| 分类 | 典型玩法 |
| --- | --- |
| AI Coding / 开发 | 给现有系统加功能、代码安全审计、代码调研、PR 评审、命令预检、commit 拆分、合规闸门 |
| 自媒体 / 内容创作 | 文生视频空镜、图生视频控运动、IP 头像/表情包、小红书封面、短剧分镜脚本、TTS 配音 |
| 资料与数据处理 | 表格清洗分析、网页提数、合同体检、票据 OCR、长文问答、RAG 知识库、视频摘要、产线质检 |
| 生活娱乐 | 多步出游规划 Agent、截图联网查证、老照片修复、用药管家、居家隐患排查 |
| 求职职场 | 简历诊断改写、模拟面试、CAD 建模出 STEP/STL、群日报、互动解题 |

## 支持的模型与能力分工

各玩法按任务类型选择模型，常见分工如下：

| 能力 | 模型 | 代表玩法 |
| --- | --- | --- |
| 文本生成 / 深度推理 | `qwen3.8-max`、`qwen4-max` | 文档驱动开发、合同体检、短剧脚本、合规闸门、产线质检 |
| 编码 / 多轮对话 | `qwen3.7-max` | Qoder 增量开发、自审修复循环、面试教练、OpenClaw 编排 |
| 长上下文 / 视觉理解 / 工具编排 | `qwen3.7-plus` | 论文速读、界面体检、票据 OCR、网页提数、周末规划 |
| 快速判定 / 结构化输出 | `qwen3.8-flash` | 命令预检、commit 拆分、PR 评审、周报汇总、促销图抽字段、视频摘要 |
| 文生图 / 参考图编辑 | `wan2.7-image` | IP 头像、换装组照、老照片修复、封面图 |
| 文生视频（原生音画同步） | `wan3.0-video` | 30 秒 1080P 空镜、虚拟代言人口播（first_frame 模式） |
| 文生/图生视频 | `happyhorse-1.1-t2v` / `happyhorse-1.1-i2v` | 儿童动画、商品展示视频、人物走位控制 |
| 语音合成 | `qwen-audio-3.0-tts-plus`、`cosyvoice-v3-flash` | 睡前故事配音 |

## 关键参数与使用方式

### 接入配置

Token Plan 的 API Key 以 `sk-sp-` 开头，必须与 Token Plan 专用 Base URL 配套使用：

```bash
export BASE_URL="https://token-plan.cn-beijing.maas.aliyuncs.com"
export API_KEY="sk-sp-xxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxx"
```

### 思考模式开关

`qwen3.8-flash` 默认开启思考，是否关闭取决于场景（见 [命令预检 · 执行前先过一道风险检查](../../raw/token-plan-user-guide/token-plan-playbook-overview-root/token-plan-playbook-coding/token-plan-playbook-cmd-guard.md)）：

- **关闭思考**（`enable_thinking: false`）：命令预检、commit 拆分、批量抽字段等要求秒级响应或高频调用的场景。OpenAI 兼容模式下该参数放在请求体顶层。
- **开启思考**：PR 合并前评审、周报汇总等需要推理深度的场景。[代码评审 · PR 合并前先过一遍 diff](../../raw/_short/token-plan-playbook-code-review-6207a5946b902e22.md) 对同一输入跑了两种模式对比：关思考适合提交前秒级预筛，开思考用于合并前终检。

### 视频生成参数

- `wan3.0-video`：`duration 30`、`resolution 1080P`、`ratio 16:9`，运镜与配乐原生同步生成；口播场景用 `first_frame` 模式传入形象图，台词写进同一条提示词即可保证音色与口型一致。
- 所有图像/视频命令加 `--watermark false` 关闭"AI 生成"水印。**首帧图若带水印会原样带进视频**，图片和视频两步都要关。
- 长片（30 秒 1080P）生成时长在十分钟量级，用 `--async` 先取 task_id 再手动轮询，避免客户端超时；`happyhorse-1.1-t2v` 同为异步接口，5 秒短片约 90 秒出片。

### 工具与 Agent 编排

- **Responses API + 内置工具**：`qwen3.7-plus` 可在一次调用内自主编排 `web_search`、`code_interpreter`、`web_extractor`，如 [一句话规划周末出游 · 多步 Agent](../../raw/_short/token-plan-playbook-weekend-planner-d325843fb938098a.md) 实测轨迹为 web_search×2 → code_interpreter×1 → 出稿。
- **`model=auto`**：一个请求自动完成"图片观察 → 联网查证 → 综合结论"，适合截图查证类任务。
- **外部工具**：Qoder（Agent 编码）、OpenClaw（任务编排）等适配工具可直接使用 Token Plan Key。

### 省 Credits 的通用模式

1. **两轮骨架法**：大型代码库先只喂签名骨架（约原码 10%）让模型出架构地图并点名文件，再补全文出调用链（[代码调研 · 摸清陌生项目架构](../../raw/_short/token-plan-playbook-code-survey-2822382016630c3c.md)）。
2. **让模型写脚本、数据留本地**：表格分析只发表头 + 20 行样本，模型产出清洗分析脚本本地执行，整份数据不上传（[表格分析 · 脏数据出结论](../../raw/_short/token-plan-playbook-sheet-analysis-469d63b26deef69d.md)）。CAD 建模、RAG 本地召回同理——脚本执行与 numpy 计算不耗 Credits。
3. **固定 JSON schema 输出**：命令预检、commit 拆分、PR 评审、促销图审核均锁定字段结构，便于接进自动化流水线。
4. **首次试跑用低配**：视频先 5 秒 / 720P 验证效果，在控制台"用量详情"确认单次消耗后再加时长或提分辨率。

## 限制和注意事项

### 消耗规律

- 图片/视频转成的 tokens 计入**输入侧**，是视觉类任务的主要消耗来源；尺寸越大、时长越长越贵。审 UI 用正常网页截图尺寸即可。
- 存量代码开发消耗与代码库大小正相关；自审修复的第 2 轮要回读全部代码，明显比第 1 轮贵。
- 参考图编辑中参考图输入是消耗大头；换装组照每次都用**同一张原始参考图**，不要拿上一张产出继续改，否则误差逐张累积。
- 语音合成按字符数计量，与文本模型 tokens 口径不同；联网搜索按成功调用次数单独抵扣。

> **注意**：`qwen-audio-3.0-tts-plus` 没有内置系统音色，需先通过音色克隆或音色设计接口创建音色 ID 再传入；若想直接用系统音色（如 `longanyang`），应改用 `cosyvoice-v3-flash`。两者不可混用参数。

### 精度与稳定性边界

- **视频时间戳**：模型给出的分段是整 5 秒刻度，偏差逐段累积（36 秒素材末段差约 1 秒），可用于定位"第几段讲什么"，不适合当精确剪辑点。
- **图生视频控运动**是最不稳的部分，同一提示词多次结果有差异；验收要看人物相对参照物的真实位移，首帧务必放等距参照物。商品视频则相反——主体完全锁定、只让光影动最稳。
- **医疗/日期类计算**交给确定性代码（JS/Python）完成，模型只负责生成程序，不让大模型直接算用药日期。

> **注意**：网页提数场景下，"联网搜索"容易拿摘要片段拼答案、凭记忆补齐缺失字段；应改用 `web_extractor` 抓正文全文，并在提示词中写死"只用页面真实文字、找不到就写'页面未提供'"。两种工具行为差异显著，不可互换。

### 数据安全与合规

- 代码、合同、票据进上下文即发送到服务端：真实密钥、内网地址、客户数据先替换为占位符（保留代码结构仍可识别硬编码凭据类问题）；含客户信息的大表走"模型写脚本、本地跑数据"模式。
- 真人照片换装须获本人同意，不得用于伪造身份或误导性宣传；品牌包装上的文字/logo 可能被模型改乱，建议后期叠回真实产品图。
- 命令预检、居家隐患排查、合同体检等玩法仅作辅助初筛，不替代人工确认、专业检测或法律意见。
- 所有玩法页产出均为 AI 生成的演示素材，实际效果与 Credits 消耗以控制台"用量详情"为准。

## 来源文档

- [玩法概览](../../raw/token-plan-user-guide/token-plan-playbook-overview-root/token-plan-playbook-overview.md)
- [AI Coding / 开发](../../raw/token-plan-user-guide/token-plan-playbook-overview-root/token-plan-playbook-coding.md)
- [合规闸门 · 改前改后各截一张图](../../raw/_short/token-plan-playbook-compliance-gate-8536197a9114aeab.md)
- [AI Coding · 给现有系统加功能](../../raw/_short/token-plan-playbook-ai-coding-feature-e154a3b75b51dad5.md)
- [Qoder 搭个人小工具](../../raw/token-plan-user-guide/token-plan-playbook-overview-root/token-plan-playbook-coding/token-plan-playbook-qoder-tool.md)
- [AI 代码安全审计 · 定位到修复](../../raw/_short/token-plan-playbook-code-security-708e324d98d8a749.md)
- [一句话生成可玩小游戏](../../raw/token-plan-user-guide/token-plan-playbook-overview-root/token-plan-playbook-coding/token-plan-playbook-mini-game.md)
- [文档驱动开发 · 一份文档换一个系统](../../raw/_short/token-plan-playbook-doc-driven-dev-8f2d9ecd95fc1526.md)
- [代码调研 · 摸清陌生项目架构](../../raw/_short/token-plan-playbook-code-survey-2822382016630c3c.md)
- [界面体检 · 截图挑毛病与定位报错](../../raw/token-plan-user-guide/token-plan-playbook-overview-root/token-plan-playbook-coding/token-plan-playbook-ui-review.md)
- [命令预检 · 执行前先过一道风险检查](../../raw/token-plan-user-guide/token-plan-playbook-overview-root/token-plan-playbook-coding/token-plan-playbook-cmd-guard.md)
- [截图变代码 · 数据看板照结构还原](../../raw/_short/token-plan-playbook-screenshot-to-code-7ba30651d1162fcc.md)
- [提交信息 · 一上午的改动自动拆 commit](../../raw/_short/token-plan-playbook-commit-writer-94e9697f7fd63dec.md)
- [代码评审 · PR 合并前先过一遍 diff](../../raw/_short/token-plan-playbook-code-review-6207a5946b902e22.md)
- [自媒体 / 内容创作](../../raw/token-plan-user-guide/token-plan-playbook-overview-root/token-plan-playbook-content.md)
- [电影级空镜短片 · 一条提示词出 30 秒 1080P 素材](../../raw/_short/token-plan-playbook-cinematic-broll-c43be96de389e198.md)
- [儿童趣味动物视频生成](../../raw/_short/token-plan-playbook-kids-animal-video-967074b83405e018.md)
- [个人 IP 头像 / 表情包](../../raw/_short/token-plan-playbook-ip-avatar-sticker-bbdec5f462619dd0.md)
- [睡前故事配音](../../raw/_short/token-plan-playbook-bedtime-story-tts-1cff107f4ff37a83.md)
- [短剧脚本 · 把干货稿改成能拍的分镜](../../raw/_short/token-plan-playbook-drama-script-32b767e255cc1c6a.md)
- [小红书封面图 / 文案一次出](../../raw/_short/token-plan-playbook-redbook-cover-ccd936ef7e545cbb.md)
- [商品图变展示视频 · 静图秒变主图短视频](../../raw/_short/token-plan-playbook-product-video-c4f20a17c5e5038f.md)
- [让人物动起来 · 图生视频精准控运动](../../raw/_short/token-plan-playbook-motion-control-2a1315caacc167b5.md)
- [人物一致性换装组照 · 锁住这张脸，只换衣服和场景](../../raw/_short/token-plan-playbook-outfit-change-6fe25554acf7440f.md)
- [资料与数据处理](../../raw/token-plan-user-guide/token-plan-playbook-overview-root/token-plan-playbook-data.md)
- [产线质检 · 视频看一遍逐件判定](../../raw/_short/token-plan-playbook-production-line-qc-a20f438fb3424ba4.md)
- [网页提数 · 指定字段抓成表](../../raw/token-plan-user-guide/token-plan-playbook-overview-root/token-plan-playbook-data/token-plan-playbook-web-extract.md)
- [合同体检 · 挑出对我不利的条款](../../raw/_short/token-plan-playbook-contract-review-f857f12da37cd85e.md)
- [票据 / 文档识别归档](../../raw/token-plan-user-guide/token-plan-playbook-overview-root/token-plan-playbook-data/token-plan-playbook-invoice-ocr.md)
- [跨境选品 · 识图定价](../../raw/token-plan-user-guide/token-plan-playbook-overview-root/token-plan-playbook-data/token-plan-playbook-cross-border.md)
- [长文 / 论文 / 合同秒读问答](../../raw/token-plan-user-guide/token-plan-playbook-overview-root/token-plan-playbook-data/token-plan-playbook-doc-qa.md)
- [个人知识库问答 · RAG 三段式](../../raw/_short/token-plan-playbook-knowledge-rag-62fac534326f04c7.md)
- [周报汇总 · 五封邮件汇成四列进度表](../../raw/_short/token-plan-playbook-weekly-report-26be3479e515e599.md)
- [长图变数据 · 促销图抽字段 + 文案风险初筛](../../raw/token-plan-user-guide/token-plan-playbook-overview-root/token-plan-playbook-data/token-plan-playbook-poster-audit.md)
- [视频摘要 · 按时间线拆片段](../../raw/token-plan-user-guide/token-plan-playbook-overview-root/token-plan-playbook-data/token-plan-playbook-video-digest.md)
- [生活娱乐](../../raw/token-plan-user-guide/token-plan-playbook-overview-root/token-plan-playbook-life.md)
- [截图查证 · 看图联网下结论一次跑完](../../raw/_short/token-plan-playbook-auto-screenshot-verify-d026802c12615d37.md)
- [品牌虚拟代言人 · 一张形象图出 15 秒口播成片](../../raw/_short/token-plan-playbook-brand-spokesperson-5e3affba92899eba.md)
- [老照片修复上色 / 证件照换装](../../raw/token-plan-user-guide/token-plan-playbook-overview-root/token-plan-playbook-life/token-plan-playbook-old-photo.md)
- [OpenClaw 个人任务管家](../../raw/_short/token-plan-playbook-openclaw-agent-9d910d09586aa9a6.md)
- [一句话规划周末出游 · 多步 Agent](../../raw/_short/token-plan-playbook-weekend-planner-d325843fb938098a.md)
- [表格分析 · 脏数据出结论](../../raw/_short/token-plan-playbook-sheet-analysis-469d63b26deef69d.md)
- [父母用药管家 · 服药 / 开药双提醒](../../raw/token-plan-user-guide/token-plan-playbook-overview-root/token-plan-playbook-life/token-plan-playbook-med-reminder.md)
- [求职职场](../../raw/token-plan-user-guide/token-plan-playbook-overview-root/token-plan-playbook-career.md)
- [简历诊断 · 按 JD 改写](../../raw/_short/token-plan-playbook-resume-doctor-b470a9b687423f13.md)
- [居家安全 · 拍张照排查隐患](../../raw/token-plan-user-guide/token-plan-playbook-overview-root/token-plan-playbook-life/token-plan-playbook-home-hazard.md)
- [AI 面试教练 · 出题追问打分](../../raw/_short/token-plan-playbook-interview-coach-55ec312f60d5cb25.md)
- [三维 CAD 建模 · 出 STEP/STL 文件](../../raw/token-plan-user-guide/token-plan-playbook-overview-root/token-plan-playbook-career/token-plan-playbook-cad-3d.md)
- [教育社群故事化群日报](../../raw/_short/token-plan-playbook-group-daily-report-2a0de664d878af72.md)
- [交互式教育解题 · 一题变讲解网页](../../raw/token-plan-user-guide/token-plan-playbook-overview-root/token-plan-playbook-career/token-plan-playbook-edu-solver.md)
- [时光影像信 · 把想说的话做成会动、能听的一封信](../../raw/token-plan-user-guide/token-plan-playbook-overview-root/token-plan-playbook-life/token-plan-playbook-photo-letter.md)
- [异构任务台账 · 一个入口全收](../../raw/_short/token-plan-playbook-auto-mixed-tasks-913c741511d3e70d.md)


