# token plan playbook overview root

Token Plan 玩法攻略是百炼平台面向订阅用户提供的一组实测用例集合，覆盖 AI Coding、内容创作、资料与数据处理、生活娱乐、求职职场五大场景。每个玩法给出可复制的提示词、明确的模型调用链和实测产出，开发者可直接照抄跑通，再替换成自己的素材。本页汇总各玩法涉及的模型、关键参数、接入方式与消耗规律，作为选择玩法前的索引。

## 玩法分类与入口

[玩法概览](../../raw/token-plan-user-guide/token-plan-playbook-overview-root/token-plan-playbook-overview.md) 给出五大分类与订阅入口：

| 分类 | 典型任务 |
| --- | --- |
| AI Coding / 开发 | 存量系统加功能、代码安全审计、PR 评审、commit 拆分、命令预检、截图变代码 |
| 自媒体 / 内容创作 | 文生视频空镜、图生视频控运动、封面图文案、TTS 配音、IP 头像与换装组照 |
| 资料与数据处理 | 表格清洗分析、网页提数、票据 OCR、合同体检、长文问答、RAG、视频摘要 |
| 生活娱乐 | 出游规划 Agent、用药管家、居家隐患排查、老照片修复、影像信合成 |
| 求职职场 | 简历诊断、面试教练、CAD 建模、群日报、交互式解题 |

订阅分两种形态：**个人版**按套餐订阅，购买后直接获取 API Key；**团队版**按坐席订阅，管理员分配席位后成员各自获取 Key。`model=auto` 智能路由为个人版提供的能力。

## 支持的模型与能力分工

各玩法的调用链固定使用以下模型，按任务类型选择而非统一一个模型：

| 模型 | 定位 | 代表玩法 |
| --- | --- | --- |
| `qwen3.8-max` | 深度思考、长文本推理 | 合同体检、短剧脚本、文档驱动开发、小游戏生成 |
| `qwen3.7-max` | Qoder 内编码主力 | [AI Coding · 给现有系统加功能](../../raw/_short/token-plan-playbook-ai-coding-feature-e154a3b75b51dad5.md)、Qoder 小工具 |
| `qwen3.7-plus` | 视觉理解 + 长上下文 + 工具编排 | 界面体检、票据 OCR、论文速读、周末出游 Agent |
| `qwen3.8-flash` | 高频短任务、结构化 JSON 输出 | 命令预检、commit 拆分、代码评审、周报汇总、长图抽字段 |
| `qwen4-max` | 视觉合规判定 | 合规闸门像素比对、产线质检 |
| `wan2.7-image` | 文生图 / 参考图编辑 | IP 头像、换装组照、老照片修复 |
| `wan3.0-video` | 原生长视频（音画同步） | 30 秒 1080P 空镜、15 秒口播成片 |
| `happyhorse-1.1-t2v` / `-i2v` | 文生视频 / 图生视频 | 儿童动画、商品展示视频、走位控制 |
| `qwen-audio-3.0-tts-plus` | 语音合成 | 睡前故事配音、影像信朗读 |
| `auto` | 按请求自动匹配底层能力 | 异构任务台账、截图查证 |

## 关键参数

**接入配置**：Token Plan 的 Key 以 `sk-sp-` 开头，必须与专用 Base URL 配套使用，不能混用通用 DashScope 端点。

```bash
export BASE_URL="https://token-plan.cn-beijing.maas.aliyuncs.com"
export API_KEY="sk-sp-xxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxx"
```

**思考模式开关**：`enable_thinking` 在 OpenAI 兼容模式下放在请求体顶层。flash 系列默认开启思考，高频短任务建议显式关闭：

```json
{
  "model": "qwen3.8-flash",
  "messages": [{"role": "user", "content": "……"}],
  "enable_thinking": false
}
```

[命令预检 · 执行前先过一道风险检查](../../raw/token-plan-user-guide/token-plan-playbook-overview-root/token-plan-playbook-coding/token-plan-playbook-cmd-guard.md) 与 commit 拆分均关闭思考——预检要在命令执行前的极短窗口完成，响应速度优先于推理深度。代码评审则同一份 diff 跑了关/开两轮：关思考用于提交前秒级预筛，开思考用于合并前复核。

**视频生成参数**：`duration`、`resolution`、`ratio`、`--watermark false`、`--async`。30 秒 1080P 长片生成时长在十分钟量级，必须用 `--async` 先取 `task_id` 再手动轮询，避免客户端超时。首帧图若带水印会原样带进视频，图片和视频两步都要关水印。

**工具启用**：`web_search`、`web_extractor`、`code_interpreter` 通过 Responses API 的 `tools` 声明。网页提数场景应优先用 `web_extractor` 取正文全文，而非仅靠 `web_search`——后者容易拿摘要片段拼答案、把找不到的字段凭记忆补上。

## 使用方式

**单轮直出**：一句话需求 → 完整产出。适用于小游戏、记账本等零依赖单文件应用。

**多轮 Agent 循环**：出码 → 自审修复。第二轮让模型以严格审查者身份自查边界问题（非法输入、解析失败、空数据），第二轮需回读全部代码，消耗明显高于第一轮。

**两轮调研法**：处理大型仓库时不要一次塞全量代码。先用 `ast` 提取签名骨架（约为原码 10%）让模型出架构地图并点名文件，再按点名补全文出调用链。参见 [代码调研 · 摸清陌生项目架构](../../raw/_short/token-plan-playbook-code-survey-2822382016630c3c.md)。

**脚本代跑**：数据分析不要把整表上传。只发表头 + 20 行样本让模型写清洗分析脚本，数据留在本地执行——省钱、不外传、可复用。RAG 同理，本地召回用 numpy 实现 TF-IDF，不耗 Credits。

**跨模态串联**：文本 → 语音 → 分镜图 → 图生视频 → 本地 ffmpeg 合成。合片环节（对齐时长、加字幕、混音）在本地完成，不计费。

## 限制与注意事项

**消耗规律**

- 图片/视频转成的 token 计入**输入侧**，是视觉类任务的主要成本来源，尺寸越大、时长越长越贵。
- 参考图编辑比纯文生图明显更贵，参考图输入是消耗大头。
- 存量代码开发的消耗与代码库大小正相关。
- 语音合成按**字符数**计量，与文本模型的 tokens 口径不同。
- 联网搜索按成功调用次数单独抵扣。
- 视频异步任务完成后统一结算。首次试跑一律用 5 秒 / 720P，在控制台"用量详情"确认单次消耗后再放大。

> **注意**：`qwen-audio-3.0-tts-plus` 没有内置系统音色，必须先通过音色克隆或音色设计接口创建音色 ID 再传入。若想直接使用系统音色，需改用 `cosyvoice-v3-flash`（如音色 `longanyang`）。

**数据安全**：代码、合同、表格进入上下文即意味着发送到服务端。真实密钥、内网地址、客户数据请替换为占位符再提交——保留结构，模型仍能识别"此处硬编码凭据"这类问题。票据示例中的企业名称、税号、发票号码均已脱敏，被遮挡字段应填「已脱敏」而非用可见残片拼凑。

**输出稳定性**

- 图生视频的运动控制是最不稳的部分，同一提示词多跑几次结果有差异。验收要看人物相对场景参照物是否真的位移，首帧务必放等距参照物。
- 商品类视频最怕主体崩坏（瓶身变形、标签闪烁）。实测表明产品完全锁定、只让光影流动反而最稳；带文字/logo 的包装建议后期用真实产品图叠回。
- 换装组照的身份锁定句必须放在提示词**最前面**，且每次都传同一张原始参考图，不要拿上一张产出继续改，否则误差逐张累积。
- 视频摘要给出的时间戳为整 5 秒刻度，非精确帧级定位。

**能力边界**

- 命令预检、代码评审、合规判定仅作预检参考，不替代人工确认。
- 居家隐患排查不替代专业安全检测，燃气、电路、承重问题需持证人员上门。
- 用药管家只做时间提醒，日期与库存全部由确定性 JS 计算，不让大模型直接算医疗相关日期。
- 视觉模型的人脸一致性交叉比对不是权威人脸识别，重要用途需自行复核。
- 用真人照片做换装务必获得本人同意，不得用于伪造身份或误导性宣传。

> **注意**：所有玩法页面的展示内容均为 AI 模型生成，不构成效果承诺；部分演示素材（理财产品页面、产线零件、活动海报）为合成虚构材料，其中的机构名称、登记编号、费率与缺陷均为演示目的植入。实际产出效果与 Credits 消耗一律以控制台"用量详情"为准。

## 来源文档

- [玩法攻略](../../raw/token-plan-user-guide/token-plan-playbook-overview-root.md) · [官网](https://help.aliyun.com/zh/model-studio/token-plan-playbook-overview-root)
- [玩法概览](../../raw/token-plan-user-guide/token-plan-playbook-overview-root/token-plan-playbook-overview.md) · [官网](https://help.aliyun.com/zh/model-studio/token-plan-playbook-overview)
- [AI Coding / 开发](../../raw/token-plan-user-guide/token-plan-playbook-overview-root/token-plan-playbook-coding.md) · [官网](https://help.aliyun.com/zh/model-studio/token-plan-playbook-coding)
- [AI Coding · 给现有系统加功能](../../raw/_short/token-plan-playbook-ai-coding-feature-e154a3b75b51dad5.md) · [官网](https://help.aliyun.com/zh/model-studio/token-plan-playbook-ai-coding-feature)
- [合规闸门 · 改前改后各截一张图](../../raw/_short/token-plan-playbook-compliance-gate-8536197a9114aeab.md) · [官网](https://help.aliyun.com/zh/model-studio/token-plan-playbook-compliance-gate)
- [Qoder 搭个人小工具](../../raw/token-plan-user-guide/token-plan-playbook-overview-root/token-plan-playbook-coding/token-plan-playbook-qoder-tool.md) · [官网](https://help.aliyun.com/zh/model-studio/token-plan-playbook-qoder-tool)
- [一句话生成可玩小游戏](../../raw/token-plan-user-guide/token-plan-playbook-overview-root/token-plan-playbook-coding/token-plan-playbook-mini-game.md) · [官网](https://help.aliyun.com/zh/model-studio/token-plan-playbook-mini-game)
- [AI 代码安全审计 · 定位到修复](../../raw/_short/token-plan-playbook-code-security-708e324d98d8a749.md) · [官网](https://help.aliyun.com/zh/model-studio/token-plan-playbook-code-security)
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
- [小红书封面图 / 文案一次出](../../raw/_short/token-plan-playbook-redbook-cover-ccd936ef7e545cbb.md) · [官网](https://help.aliyun.com/zh/model-studio/token-plan-playbook-redbook-cover)
- [睡前故事配音](../../raw/_short/token-plan-playbook-bedtime-story-tts-1cff107f4ff37a83.md) · [官网](https://help.aliyun.com/zh/model-studio/token-plan-playbook-bedtime-story-tts)
- [个人 IP 头像 / 表情包](../../raw/_short/token-plan-playbook-ip-avatar-sticker-bbdec5f462619dd0.md) · [官网](https://help.aliyun.com/zh/model-studio/token-plan-playbook-ip-avatar-sticker)
- [短剧脚本 · 把干货稿改成能拍的分镜](../../raw/_short/token-plan-playbook-drama-script-32b767e255cc1c6a.md) · [官网](https://help.aliyun.com/zh/model-studio/token-plan-playbook-drama-script)
- [让人物动起来 · 图生视频精准控运动](../../raw/_short/token-plan-playbook-motion-control-2a1315caacc167b5.md) · [官网](https://help.aliyun.com/zh/model-studio/token-plan-playbook-motion-control)
- [商品图变展示视频 · 静图秒变主图短视频](../../raw/_short/token-plan-playbook-product-video-c4f20a17c5e5038f.md) · [官网](https://help.aliyun.com/zh/model-studio/token-plan-playbook-product-video)
- [人物一致性换装组照 · 锁住这张脸，只换衣服和场景](../../raw/_short/token-plan-playbook-outfit-change-6fe25554acf7440f.md) · [官网](https://help.aliyun.com/zh/model-studio/token-plan-playbook-outfit-change)
- [资料与数据处理](../../raw/token-plan-user-guide/token-plan-playbook-overview-root/token-plan-playbook-data.md) · [官网](https://help.aliyun.com/zh/model-studio/token-plan-playbook-data)
- [产线质检 · 视频看一遍逐件判定](../../raw/_short/token-plan-playbook-production-line-qc-a20f438fb3424ba4.md) · [官网](https://help.aliyun.com/zh/model-studio/token-plan-playbook-production-line-qc)
- [异构任务台账 · 一个入口全收](../../raw/_short/token-plan-playbook-auto-mixed-tasks-913c741511d3e70d.md) · [官网](https://help.aliyun.com/zh/model-studio/token-plan-playbook-auto-mixed-tasks)
- [表格分析 · 脏数据出结论](../../raw/_short/token-plan-playbook-sheet-analysis-469d63b26deef69d.md) · [官网](https://help.aliyun.com/zh/model-studio/token-plan-playbook-sheet-analysis)
- [网页提数 · 指定字段抓成表](../../raw/token-plan-user-guide/token-plan-playbook-overview-root/token-plan-playbook-data/token-plan-playbook-web-extract.md) · [官网](https://help.aliyun.com/zh/model-studio/token-plan-playbook-web-extract)
- [票据 / 文档识别归档](../../raw/token-plan-user-guide/token-plan-playbook-overview-root/token-plan-playbook-data/token-plan-playbook-invoice-ocr.md) · [官网](https://help.aliyun.com/zh/model-studio/token-plan-playbook-invoice-ocr)
- [合同体检 · 挑出对我不利的条款](../../raw/_short/token-plan-playbook-contract-review-f857f12da37cd85e.md) · [官网](https://help.aliyun.com/zh/model-studio/token-plan-playbook-contract-review)
- [跨境选品 · 识图定价](../../raw/token-plan-user-guide/token-plan-playbook-overview-root/token-plan-playbook-data/token-plan-playbook-cross-border.md) · [官网](https://help.aliyun.com/zh/model-studio/token-plan-playbook-cross-border)
- [长文 / 论文 / 合同秒读问答](../../raw/token-plan-user-guide/token-plan-playbook-overview-root/token-plan-playbook-data/token-plan-playbook-doc-qa.md) · [官网](https://help.aliyun.com/zh/model-studio/token-plan-playbook-doc-qa)
- [个人知识库问答 · RAG 三段式](../../raw/_short/token-plan-playbook-knowledge-rag-62fac534326f04c7.md) · [官网](https://help.aliyun.com/zh/model-studio/token-plan-playbook-knowledge-rag)
- [周报汇总 · 五封邮件汇成四列进度表](../../raw/_short/token-plan-playbook-weekly-report-26be3479e515e599.md) · [官网](https://help.aliyun.com/zh/model-studio/token-plan-playbook-weekly-report)
- [长图变数据 · 促销图抽字段 + 文案风险初筛](../../raw/token-plan-user-guide/token-plan-playbook-overview-root/token-plan-playbook-data/token-plan-playbook-poster-audit.md) · [官网](https://help.aliyun.com/zh/model-studio/token-plan-playbook-poster-audit)
- [视频摘要 · 按时间线拆片段](../../raw/token-plan-user-guide/token-plan-playbook-overview-root/token-plan-playbook-data/token-plan-playbook-video-digest.md) · [官网](https://help.aliyun.com/zh/model-studio/token-plan-playbook-video-digest)
- [截图查证 · 看图联网下结论一次跑完](../../raw/_short/token-plan-playbook-auto-screenshot-verify-d026802c12615d37.md) · [官网](https://help.aliyun.com/zh/model-studio/token-plan-playbook-auto-screenshot-verify)
- [生活娱乐](../../raw/token-plan-user-guide/token-plan-playbook-overview-root/token-plan-playbook-life.md) · [官网](https://help.aliyun.com/zh/model-studio/token-plan-playbook-life)
- [品牌虚拟代言人 · 一张形象图出 15 秒口播成片](../../raw/_short/token-plan-playbook-brand-spokesperson-5e3affba92899eba.md) · [官网](https://help.aliyun.com/zh/model-studio/token-plan-playbook-brand-spokesperson)
- [老照片修复上色 / 证件照换装](../../raw/token-plan-user-guide/token-plan-playbook-overview-root/token-plan-playbook-life/token-plan-playbook-old-photo.md) · [官网](https://help.aliyun.com/zh/model-studio/token-plan-playbook-old-photo)
- [OpenClaw 个人任务管家](../../raw/_short/token-plan-playbook-openclaw-agent-9d910d09586aa9a6.md) · [官网](https://help.aliyun.com/zh/model-studio/token-plan-playbook-openclaw-agent)
- [一句话规划周末出游 · 多步 Agent](../../raw/_short/token-plan-playbook-weekend-planner-d325843fb938098a.md) · [官网](https://help.aliyun.com/zh/model-studio/token-plan-playbook-weekend-planner)
- [父母用药管家 · 服药 / 开药双提醒](../../raw/token-plan-user-guide/token-plan-playbook-overview-root/token-plan-playbook-life/token-plan-playbook-med-reminder.md) · [官网](https://help.aliyun.com/zh/model-studio/token-plan-playbook-med-reminder)
- [居家安全 · 拍张照排查隐患](../../raw/token-plan-user-guide/token-plan-playbook-overview-root/token-plan-playbook-life/token-plan-playbook-home-hazard.md) · [官网](https://help.aliyun.com/zh/model-studio/token-plan-playbook-home-hazard)
- [求职职场](../../raw/token-plan-user-guide/token-plan-playbook-overview-root/token-plan-playbook-career.md) · [官网](https://help.aliyun.com/zh/model-studio/token-plan-playbook-career)
- [时光影像信 · 把想说的话做成会动、能听的一封信](../../raw/token-plan-user-guide/token-plan-playbook-overview-root/token-plan-playbook-life/token-plan-playbook-photo-letter.md) · [官网](https://help.aliyun.com/zh/model-studio/token-plan-playbook-photo-letter)
- [简历诊断 · 按 JD 改写](../../raw/_short/token-plan-playbook-resume-doctor-b470a9b687423f13.md) · [官网](https://help.aliyun.com/zh/model-studio/token-plan-playbook-resume-doctor)
- [AI 面试教练 · 出题追问打分](../../raw/_short/token-plan-playbook-interview-coach-55ec312f60d5cb25.md) · [官网](https://help.aliyun.com/zh/model-studio/token-plan-playbook-interview-coach)
- [三维 CAD 建模 · 出 STEP/STL 文件](../../raw/token-plan-user-guide/token-plan-playbook-overview-root/token-plan-playbook-career/token-plan-playbook-cad-3d.md) · [官网](https://help.aliyun.com/zh/model-studio/token-plan-playbook-cad-3d)
- [教育社群故事化群日报](../../raw/_short/token-plan-playbook-group-daily-report-2a0de664d878af72.md) · [官网](https://help.aliyun.com/zh/model-studio/token-plan-playbook-group-daily-report)
- [交互式教育解题 · 一题变讲解网页](../../raw/token-plan-user-guide/token-plan-playbook-overview-root/token-plan-playbook-career/token-plan-playbook-edu-solver.md) · [官网](https://help.aliyun.com/zh/model-studio/token-plan-playbook-edu-solver)



