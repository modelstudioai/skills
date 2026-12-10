# token plan playbook overview root

Token Plan 玩法攻略是百炼平台面向订阅用户的实测用例集合，覆盖 AI Coding、内容创作、资料与数据处理、生活娱乐、求职职场五大场景。每个玩法提供可复制的提示词、明确的模型调用链和实测产出，开发者可直接复用或按需改造。本页汇总各分类的核心能力、涉及模型与关键参数，帮助快速定位适合的玩法入口。

## 订阅入口与玩法分类

Token Plan 分为**个人版**（按套餐订阅，购买后获取 API Key）和**团队版**（按坐席订阅，管理员分配席位）。订阅后即可使用下列五大分类的全部玩法，详见 [玩法概览](../../raw/token-plan-user-guide/token-plan-playbook-overview-root/token-plan-playbook-overview.md)。

| 分类 | 典型场景 | 代表玩法数 |
|------|----------|-----------|
| AI Coding / 开发 | 增量加功能、代码审计、PR 评审、截图还原、命令预检 | 12 |
| 自媒体 / 内容创作 | 文生视频、图生视频、封面图、配音、换装组照 | 9 |
| 资料与数据处理 | 表格分析、合同体检、网页提数、票据 OCR、视频摘要 | 12 |
| 生活娱乐 | 出游规划、用药管家、老照片修复、任务编排 | 8 |
| 求职职场 | 简历诊断、面试练习、CAD 建模 | 5+ |

## 支持的模型与能力矩阵

玩法攻略涉及的模型按模态可分为四类：

### 文本生成 / 推理

- **qwen3.8-max** — 深度思考，适用于安全审计、合同体检、文档驱动开发、短剧脚本等需要长链推理的场景。
- **qwen3.7-plus** — 通用文本 + 视觉理解 + 工具调用（`web_search`、`code_interpreter`、`web_extractor`），覆盖论文速读、识图定价、RAG 知识库、多步 Agent 编排。
- **qwen3.8-flash** — 轻量快速，适用于命令预检、commit 拆分、代码评审、周报汇总、促销图审核等高频低延迟场景。支持 `enable_thinking` 开关。
- **qwen4-max** — 视觉理解 + 合规判定，用于产线质检视频逐件比对、合规闸门像素级审查。
- **model=auto** — Token Plan 个人版智能路由，按请求内容自动匹配底层能力，一个入口处理翻译、验算、看图、联网等异构任务，详见 [异构任务台账 · 一个入口全收](../../raw/_short/token-plan-playbook-auto-mixed-tasks-913c741511d3e70d.md)。

### 图像生成 / 编辑

- **wan2.7-image** — 文生图 + 参考图编辑，用于 IP 头像、表情包、小红书封面、商品主图、老照片修复、换装组照。参考图编辑时输入图是消耗大头。

### 视频生成

- **wan3.0-video** — 文生视频 / 首帧图生视频，支持最长 30 秒 / 1080P / 16:9，原生音画同步（配乐 + 环境音 / 人声口型同步）。异步接口，长片生成时长在十分钟量级。
- **happyhorse-1.1-t2v** — 文生视频，5 秒 / 720P，约 90 秒出片。
- **happyhorse-1.1-i2v** — 图生视频，5 秒 / 720P，适用于商品展示、人物走位等需要精准控制运动的场景。

### 语音合成

- **qwen-audio-3.0-tts-plus** — 需先通过音色克隆或音色设计接口创建音色 ID；按字符数计量。若需直接使用系统音色可改用 `cosyvoice-v3-flash`。

## 关键参数与使用方式

### API 接入

Token Plan 的 API Key 以 `sk-sp-` 开头，必须搭配专用 Base URL：

```bash
export BASE_URL="https://token-plan.cn-beijing.maas.aliyuncs.com"
export API_KEY="sk-sp-xxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxx"
```

支持 OpenAI 兼容协议和 DashScope 协议。Responses API 下可启用 `web_search`、`code_interpreter`、`web_extractor` 等内置工具。

### 思考模式控制

`qwen3.8-flash` 默认开启思考模式。对于命令预检、commit 拆分等要求秒级响应的场景，建议显式关闭：

```json
{
  "model": "qwen3.8-flash",
  "enable_thinking": false
}
```

OpenAI 兼容模式下 `enable_thinking` 放在请求体顶层。代码评审等需要深度分析的场景则保持开启，详见 [代码评审 · PR 合并前先过一遍 diff](../../raw/_short/token-plan-playbook-code-review-6207a5946b902e22.md)。

### 视频生成参数

| 参数 | 说明 |
|------|------|
| `duration` | 时长（秒），wan3.0-video 最长 30，happyhorse 系列通常 5 |
| `resolution` | 分辨率，如 `1080P`、`720P` |
| `ratio` | 画面比例，如 `16:9` |
| `--watermark false` | 关闭右下角"AI 生成"水印；首帧图也需关闭，否则水印会带入成片 |
| `--async` | 长片建议异步提交，手动轮询 task_id，避免客户端超时 |

### 典型调用模式

1. **单轮直出**：一句话需求 → 模型一次输出完整产物（小游戏、记账本、封面图）。
2. **两轮 Agent 循环**：出码 → 自审修复，第二轮需回读全部代码，消耗明显高于第一轮。
3. **两轮调研法**：先喂签名骨架出架构地图并点名文件 → 按点名文件补全文出调用链，首轮输入仅约原码 10%。
4. **多模态串联**：文本润色 → TTS 配音 → 文生图出分镜 → 图生视频 → 本地 ffmpeg 合成，各环节独立计费。
5. **脚本生成 + 本地执行**：只发表头与样本让模型写清洗/分析脚本，数据留在本地跑，省钱且不外传。

## 限制和注意事项

### 消耗与成本

- **视频 > 图像 > 文本**：视频生成的 Credits 消耗显著高于文本和图像，且随时长与分辨率上升。首次试跑建议使用短时长（5 秒）和低分辨率（720P），在控制台"用量详情"确认单次消耗后再加量。
- **参考图编辑比纯文生图贵**：参考图输入是消耗大头，原图分辨率越高越贵。
- **图片/视频转 tokens 计入输入**：视觉理解场景中，截图和视频本身会转成 image_tokens / video_tokens 计入输入侧，尺寸越大、时长越长消耗越高。
- **语音合成按字符计量**：与文本模型的 tokens 口径不同，Credits 换算以控制台为准。
- **联网搜索按成功调用次数单独抵扣**。

### 数据安全

- 代码、合同、票据等内容进上下文即发送到服务端。**真实密钥、内网地址、客户数据请替换为占位符再提交**——保留代码结构，模型仍能识别问题。
- 表格分析推荐"只发样本让模型写脚本、数据留本地"的模式，避免敏感数据外传。

### 产出稳定性

- 所有玩法页面均标注免责声明：展示内容为 AI 模型生成，仅供参考，不构成效果承诺。
- **图生视频的运动控制是最不稳定的环节**，同一提示词多次运行结果有差异。验收时应检查人物相对场景参照物是否真正位移，而非仅看"有没有动"。
- **人物一致性换装**：身份锁定必须写在提示词最前面；多套造型每次都用同一张参考图，不要拿上一张产出继续改，否则误差逐张累积。
- **商品视频主体锁定**：让商品旋转/移动最容易崩，产品完全锁定、只让光影流动反而最稳。带文字/logo 的包装建议后期用真实产品图叠回。

> **注意**：`qwen-audio-3.0-tts-plus` 没有内置系统音色，必须先创建音色 ID 才能调用。部分早期玩法文档中未强调此前置步骤，实际使用时若直接传入文本会报错。如需开箱即用的系统音色，应改用 `cosyvoice-v3-flash`。

### 合规边界

- 用真人照片做换装须获得本人同意，不得用于伪造身份或误导性宣传。
- 合同体检、合规闸门等玩法的产出仅为辅助参考，不替代专业法律/合规审查。
- 父母用药管家等健康类应用明确标注"仅做时间提醒，不提供用药建议，以医生处方和说明书为准"。

## 来源文档

- [玩法攻略](../../raw/token-plan-user-guide/token-plan-playbook-overview-root.md) · [官网](https://help.aliyun.com/zh/model-studio/token-plan-playbook-overview-root)
- [玩法概览](../../raw/token-plan-user-guide/token-plan-playbook-overview-root/token-plan-playbook-overview.md) · [官网](https://help.aliyun.com/zh/model-studio/token-plan-playbook-overview)
- [AI Coding / 开发](../../raw/token-plan-user-guide/token-plan-playbook-overview-root/token-plan-playbook-coding.md) · [官网](https://help.aliyun.com/zh/model-studio/token-plan-playbook-coding)
- [合规闸门 · 改前改后各截一张图](../../raw/_short/token-plan-playbook-compliance-gate-8536197a9114aeab.md) · [官网](https://help.aliyun.com/zh/model-studio/token-plan-playbook-compliance-gate)
- [AI Coding · 给现有系统加功能](../../raw/_short/token-plan-playbook-ai-coding-feature-e154a3b75b51dad5.md) · [官网](https://help.aliyun.com/zh/model-studio/token-plan-playbook-ai-coding-feature)
- [Qoder 搭个人小工具](../../raw/token-plan-user-guide/token-plan-playbook-overview-root/token-plan-playbook-coding/token-plan-playbook-qoder-tool.md) · [官网](https://help.aliyun.com/zh/model-studio/token-plan-playbook-qoder-tool)
- [AI 代码安全审计 · 定位到修复](../../raw/_short/token-plan-playbook-code-security-708e324d98d8a749.md) · [官网](https://help.aliyun.com/zh/model-studio/token-plan-playbook-code-security)
- [一句话生成可玩小游戏](../../raw/token-plan-user-guide/token-plan-playbook-overview-root/token-plan-playbook-coding/token-plan-playbook-mini-game.md) · [官网](https://help.aliyun.com/zh/model-studio/token-plan-playbook-mini-game)
- [代码调研 · 摸清陌生项目架构](../../raw/_short/token-plan-playbook-code-survey-2822382016630c3c.md) · [官网](https://help.aliyun.com/zh/model-studio/token-plan-playbook-code-survey)
- [文档驱动开发 · 一份文档换一个系统](../../raw/_short/token-plan-playbook-doc-driven-dev-8f2d9ecd95fc1526.md) · [官网](https://help.aliyun.com/zh/model-studio/token-plan-playbook-doc-driven-dev)
- [截图变代码 · 数据看板照结构还原](../../raw/_short/token-plan-playbook-screenshot-to-code-7ba30651d1162fcc.md) · [官网](https://help.aliyun.com/zh/model-studio/token-plan-playbook-screenshot-to-code)
- [界面体检 · 截图挑毛病与定位报错](../../raw/token-plan-user-guide/token-plan-playbook-overview-root/token-plan-playbook-coding/token-plan-playbook-ui-review.md) · [官网](https://help.aliyun.com/zh/model-studio/token-plan-playbook-ui-review)
- [命令预检 · 执行前先过一道风险检查](../../raw/token-plan-user-guide/token-plan-playbook-overview-root/token-plan-playbook-coding/token-plan-playbook-cmd-guard.md) · [官网](https://help.aliyun.com/zh/model-studio/token-plan-playbook-cmd-guard)
- [提交信息 · 一上午的改动自动拆 commit](../../raw/_short/token-plan-playbook-commit-writer-94e9697f7fd63dec.md) · [官网](https://help.aliyun.com/zh/model-studio/token-plan-playbook-commit-writer)
- [自媒体 / 内容创作](../../raw/token-plan-user-guide/token-plan-playbook-overview-root/token-plan-playbook-content.md) · [官网](https://help.aliyun.com/zh/model-studio/token-plan-playbook-content)
- [电影级空镜短片 · 一条提示词出 30 秒 1080P 素材](../../raw/_short/token-plan-playbook-cinematic-broll-c43be96de389e198.md) · [官网](https://help.aliyun.com/zh/model-studio/token-plan-playbook-cinematic-broll)
- [代码评审 · PR 合并前先过一遍 diff](../../raw/_short/token-plan-playbook-code-review-6207a5946b902e22.md) · [官网](https://help.aliyun.com/zh/model-studio/token-plan-playbook-code-review)
- [个人 IP 头像 / 表情包](../../raw/_short/token-plan-playbook-ip-avatar-sticker-bbdec5f462619dd0.md) · [官网](https://help.aliyun.com/zh/model-studio/token-plan-playbook-ip-avatar-sticker)
- [儿童趣味动物视频生成](../../raw/_short/token-plan-playbook-kids-animal-video-967074b83405e018.md) · [官网](https://help.aliyun.com/zh/model-studio/token-plan-playbook-kids-animal-video)
- [小红书封面图 / 文案一次出](../../raw/_short/token-plan-playbook-redbook-cover-ccd936ef7e545cbb.md) · [官网](https://help.aliyun.com/zh/model-studio/token-plan-playbook-redbook-cover)
- [商品图变展示视频 · 静图秒变主图短视频](../../raw/_short/token-plan-playbook-product-video-c4f20a17c5e5038f.md) · [官网](https://help.aliyun.com/zh/model-studio/token-plan-playbook-product-video)
- [短剧脚本 · 把干货稿改成能拍的分镜](../../raw/_short/token-plan-playbook-drama-script-32b767e255cc1c6a.md) · [官网](https://help.aliyun.com/zh/model-studio/token-plan-playbook-drama-script)
- [睡前故事配音](../../raw/_short/token-plan-playbook-bedtime-story-tts-1cff107f4ff37a83.md) · [官网](https://help.aliyun.com/zh/model-studio/token-plan-playbook-bedtime-story-tts)
- [资料与数据处理](../../raw/token-plan-user-guide/token-plan-playbook-overview-root/token-plan-playbook-data.md) · [官网](https://help.aliyun.com/zh/model-studio/token-plan-playbook-data)
- [产线质检 · 视频看一遍逐件判定](../../raw/_short/token-plan-playbook-production-line-qc-a20f438fb3424ba4.md) · [官网](https://help.aliyun.com/zh/model-studio/token-plan-playbook-production-line-qc)
- [人物一致性换装组照 · 锁住这张脸，只换衣服和场景](../../raw/_short/token-plan-playbook-outfit-change-6fe25554acf7440f.md) · [官网](https://help.aliyun.com/zh/model-studio/token-plan-playbook-outfit-change)
- [异构任务台账 · 一个入口全收](../../raw/_short/token-plan-playbook-auto-mixed-tasks-913c741511d3e70d.md) · [官网](https://help.aliyun.com/zh/model-studio/token-plan-playbook-auto-mixed-tasks)
- [网页提数 · 指定字段抓成表](../../raw/token-plan-user-guide/token-plan-playbook-overview-root/token-plan-playbook-data/token-plan-playbook-web-extract.md) · [官网](https://help.aliyun.com/zh/model-studio/token-plan-playbook-web-extract)
- [合同体检 · 挑出对我不利的条款](../../raw/_short/token-plan-playbook-contract-review-f857f12da37cd85e.md) · [官网](https://help.aliyun.com/zh/model-studio/token-plan-playbook-contract-review)
- [票据 / 文档识别归档](../../raw/token-plan-user-guide/token-plan-playbook-overview-root/token-plan-playbook-data/token-plan-playbook-invoice-ocr.md) · [官网](https://help.aliyun.com/zh/model-studio/token-plan-playbook-invoice-ocr)
- [跨境选品 · 识图定价](../../raw/token-plan-user-guide/token-plan-playbook-overview-root/token-plan-playbook-data/token-plan-playbook-cross-border.md) · [官网](https://help.aliyun.com/zh/model-studio/token-plan-playbook-cross-border)
- [长文 / 论文 / 合同秒读问答](../../raw/token-plan-user-guide/token-plan-playbook-overview-root/token-plan-playbook-data/token-plan-playbook-doc-qa.md) · [官网](https://help.aliyun.com/zh/model-studio/token-plan-playbook-doc-qa)
- [个人知识库问答 · RAG 三段式](../../raw/_short/token-plan-playbook-knowledge-rag-62fac534326f04c7.md) · [官网](https://help.aliyun.com/zh/model-studio/token-plan-playbook-knowledge-rag)
- [周报汇总 · 五封邮件汇成四列进度表](../../raw/_short/token-plan-playbook-weekly-report-26be3479e515e599.md) · [官网](https://help.aliyun.com/zh/model-studio/token-plan-playbook-weekly-report)
- [长图变数据 · 促销图抽字段 + 文案风险初筛](../../raw/token-plan-user-guide/token-plan-playbook-overview-root/token-plan-playbook-data/token-plan-playbook-poster-audit.md) · [官网](https://help.aliyun.com/zh/model-studio/token-plan-playbook-poster-audit)
- [视频摘要 · 按时间线拆片段](../../raw/token-plan-user-guide/token-plan-playbook-overview-root/token-plan-playbook-data/token-plan-playbook-video-digest.md) · [官网](https://help.aliyun.com/zh/model-studio/token-plan-playbook-video-digest)
- [生活娱乐](../../raw/token-plan-user-guide/token-plan-playbook-overview-root/token-plan-playbook-life.md) · [官网](https://help.aliyun.com/zh/model-studio/token-plan-playbook-life)
- [截图查证 · 看图联网下结论一次跑完](../../raw/_short/token-plan-playbook-auto-screenshot-verify-d026802c12615d37.md) · [官网](https://help.aliyun.com/zh/model-studio/token-plan-playbook-auto-screenshot-verify)
- [品牌虚拟代言人 · 一张形象图出 15 秒口播成片](../../raw/_short/token-plan-playbook-brand-spokesperson-5e3affba92899eba.md) · [官网](https://help.aliyun.com/zh/model-studio/token-plan-playbook-brand-spokesperson)
- [老照片修复上色 / 证件照换装](../../raw/token-plan-user-guide/token-plan-playbook-overview-root/token-plan-playbook-life/token-plan-playbook-old-photo.md) · [官网](https://help.aliyun.com/zh/model-studio/token-plan-playbook-old-photo)
- [表格分析 · 脏数据出结论](../../raw/_short/token-plan-playbook-sheet-analysis-469d63b26deef69d.md) · [官网](https://help.aliyun.com/zh/model-studio/token-plan-playbook-sheet-analysis)
- [OpenClaw 个人任务管家](../../raw/_short/token-plan-playbook-openclaw-agent-9d910d09586aa9a6.md) · [官网](https://help.aliyun.com/zh/model-studio/token-plan-playbook-openclaw-agent)
- [父母用药管家 · 服药 / 开药双提醒](../../raw/token-plan-user-guide/token-plan-playbook-overview-root/token-plan-playbook-life/token-plan-playbook-med-reminder.md) · [官网](https://help.aliyun.com/zh/model-studio/token-plan-playbook-med-reminder)
- [让人物动起来 · 图生视频精准控运动](../../raw/_short/token-plan-playbook-motion-control-2a1315caacc167b5.md) · [官网](https://help.aliyun.com/zh/model-studio/token-plan-playbook-motion-control)
- [时光影像信 · 把想说的话做成会动、能听的一封信](../../raw/token-plan-user-guide/token-plan-playbook-overview-root/token-plan-playbook-life/token-plan-playbook-photo-letter.md) · [官网](https://help.aliyun.com/zh/model-studio/token-plan-playbook-photo-letter)
- [一句话规划周末出游 · 多步 Agent](../../raw/_short/token-plan-playbook-weekend-planner-d325843fb938098a.md) · [官网](https://help.aliyun.com/zh/model-studio/token-plan-playbook-weekend-planner)
- [简历诊断 · 按 JD 改写](../../raw/_short/token-plan-playbook-resume-doctor-b470a9b687423f13.md) · [官网](https://help.aliyun.com/zh/model-studio/token-plan-playbook-resume-doctor)
- [AI 面试教练 · 出题追问打分](../../raw/_short/token-plan-playbook-interview-coach-55ec312f60d5cb25.md) · [官网](https://help.aliyun.com/zh/model-studio/token-plan-playbook-interview-coach)
- [三维 CAD 建模 · 出 STEP/STL 文件](../../raw/token-plan-user-guide/token-plan-playbook-overview-root/token-plan-playbook-career/token-plan-playbook-cad-3d.md) · [官网](https://help.aliyun.com/zh/model-studio/token-plan-playbook-cad-3d)
- [居家安全 · 拍张照排查隐患](../../raw/token-plan-user-guide/token-plan-playbook-overview-root/token-plan-playbook-life/token-plan-playbook-home-hazard.md) · [官网](https://help.aliyun.com/zh/model-studio/token-plan-playbook-home-hazard)
- [交互式教育解题 · 一题变讲解网页](../../raw/token-plan-user-guide/token-plan-playbook-overview-root/token-plan-playbook-career/token-plan-playbook-edu-solver.md) · [官网](https://help.aliyun.com/zh/model-studio/token-plan-playbook-edu-solver)
- [教育社群故事化群日报](../../raw/_short/token-plan-playbook-group-daily-report-2a0de664d878af72.md) · [官网](https://help.aliyun.com/zh/model-studio/token-plan-playbook-group-daily-report)
- [求职职场](../../raw/token-plan-user-guide/token-plan-playbook-overview-root/token-plan-playbook-career.md) · [官网](https://help.aliyun.com/zh/model-studio/token-plan-playbook-career)


