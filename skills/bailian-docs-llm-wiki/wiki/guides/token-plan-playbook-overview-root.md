# token plan playbook overview root

Token Plan Playbook 是一套面向开发者的实测提示工程实践集合，覆盖 AI Coding、内容创作、数据处理等五大场景。每个玩法均提供可复用的提示词模板、实测产出与结构化操作步骤，强调“模型能力+工具链+工程约束”的闭环验证，而非单纯效果展示。所有玩法均基于 Token Plan 订阅服务的 API Key 调用，需在百炼控制台完成订阅后使用。

## 支持的模型/功能

Token Plan Playbook 依赖多个专用模型协同工作，不同玩法对模型能力有明确要求：
- **文本理解与生成**：`qwen3.7-plus`（长上下文问答、合同体检、RAG 查询改写）、`qwen3.8-max`（深度推理、文档驱动开发、代码调研）、`qwen3.8-flash`（低延迟预检、PR 评审、周报汇总）；
- **视觉理解**：`qwen3.7-plus`（界面体检、票据 OCR、居家隐患排查）、`qwen4-max`（合规闸门像素比对、产线质检视频分析）；
- **多模态生成**：`wan2.7-image`（头像生成、证件照换装、海报还原）、`wan3.0-video`（空镜短片、虚拟代言人）、`happyhorse-1.1-t2v/i2v`（儿童动画、商品光影视频）；
- **语音与音频**：`qwen-audio-3.0-tts-plus`（睡前故事配音）、`cosyvoice-v3-flash`（系统音色可选）；
- **智能路由**：`model=auto`（异构任务台账、截图查证），自动匹配底层模型与工具，详见 [异构任务台账 · 一个入口全收](../../raw/_short/token-plan-playbook-auto-mixed-tasks-913c741511d3e70d.md)。

> **注意**：文档 16 中提及 `wan3.0-video`，但文档 39 同样使用该模型生成口播成片；而文档 17 使用 `happyhorse-1.1-t2v` 生成儿童动画。三者能力边界未在原始文档中明确定义，实际选型应以控制台最新模型列表及实测效果为准。

## 关键参数

各玩法调用时需关注以下核心参数，直接影响输出质量与成本：
- **`enable_thinking: false`**：必须显式关闭（如命令预检、提交信息等低延迟场景），否则响应延迟显著增加，见 [命令预检 · 执行前先过一道风险检查](../../raw/token-plan-user-guide/token-plan-playbook-overview-root/token-plan-playbook-coding/token-plan-playbook-cmd-guard.md)；
- **分辨率与尺寸**：图像类任务（如 `wan2.7-image`）需指定 `--size`（如 `1024*1024`），视频类（如 `wan3.0-video`）需设 `resolution 1080P` 和 `ratio 16:9`，错误尺寸将导致渲染失败或质量下降；
- **水印控制**：所有 `wan*` 和 `wan3.0-video` 调用必须加 `--watermark false`，否则右下角“AI 生成”水印会污染首帧并带入视频，见 [电影级空镜短片 · 一条提示词出 30 秒 1080P 素材](../../raw/_short/token-plan-playbook-cinematic-broll-c43be96de389e198.md)；
- **输入格式**：视觉任务（截图、长图、视频）需 base64 编码传入，其大小直接决定 `image_tokens` 消耗；文本任务应精简冗余描述，避免无效上下文膨胀。

## 使用方式

Playbook 的使用遵循“问题归类→选型→结构化输入→验证输出”四步流程：
1. **归类**：根据任务性质选择五大场景之一（如代码安全审计属 *AI Coding*，小红书文案属 *自媒体 / 内容创作*）；
2. **选型**：确认所需模型与工具链（如“截图变代码”需 `qwen3.8-flash` + 视觉理解，非 `qwen3.7-plus`）；
3. **结构化输入**：严格按文档示例组织输入——包括指令模板、占位符替换（如 `{粘贴代码}`）、关键约束（如“只输出 JSON”、“不许编数字”）；
4. **验证输出**：对照实测产出中的核对点（如“6/6 缺陷检出”、“零误报”、“体积误差 0.000000%”）进行验收，而非仅凭肉眼判断。

典型链路示例：  
- **合规闸门**：Playwright 截图 → Pillow 像素比对 → `qwen4-max` 对照清单逐区判定 → 汇总放行报告；  
- **文档驱动开发**：撰写《技术文档》（含功能、验收标准、界面要求）→ 输入 `qwen3.8-max` → 一次性输出可运行单文件 HTML；  
- **异构任务台账**：20 类任务（翻译、验算、看图、联网）统一通过 `model=auto` 单一入口提交，由平台自动路由至最优模型。

## 限制和注意事项

- **数据安全边界**：所有含敏感信息（密钥、内网地址、客户数据）的代码必须脱敏后再提交，模型仍能识别“硬编码凭据”等问题，见 [AI 代码安全审计 · 定位到修复](../../raw/_short/token-plan-playbook-code-security-708e324d98d8a749.md)；
- **输入长度限制**：长文本（如论文、合同）需确保在模型上下文窗口内（`qwen3.7-plus` 支持约 128K tokens），超长需分段或启用流式处理；
- **视觉任务成本**：截图/长图/视频的 `image_tokens` 消耗远高于文本，建议使用标准网页尺寸（非超大图）和 5 秒/720P 视频先行验证；
- **一致性保障**：人物换装、IP 头像等需角色一致的任务，必须将参考图作为首帧输入，并在提示词首句写死“严格保持五官、脸型、发型完全不变”，见 [人物一致性换装组照 · 锁住这张脸，只换衣服和场景](../../raw/_short/token-plan-playbook-outfit-change-6fe25554acf7440f.md)；
- **法律与合规免责**：合同体检、医疗提醒等高风险场景，产出仅作参考，不得替代专业意见；所有演示素材均为虚构，真实应用需自行验证法律效力与安全性。

## 来源文档

- [玩法概览](../../raw/token-plan-user-guide/token-plan-playbook-overview-root/token-plan-playbook-overview.md)
- [合规闸门 · 改前改后各截一张图](../../raw/_short/token-plan-playbook-compliance-gate-8536197a9114aeab.md)
- [AI Coding · 给现有系统加功能](../../raw/_short/token-plan-playbook-ai-coding-feature-e154a3b75b51dad5.md)
- [Qoder 搭个人小工具](../../raw/token-plan-user-guide/token-plan-playbook-overview-root/token-plan-playbook-coding/token-plan-playbook-qoder-tool.md)
- [一句话生成可玩小游戏](../../raw/token-plan-user-guide/token-plan-playbook-overview-root/token-plan-playbook-coding/token-plan-playbook-mini-game.md)
- [AI 代码安全审计 · 定位到修复](../../raw/_short/token-plan-playbook-code-security-708e324d98d8a749.md)
- [文档驱动开发 · 一份文档换一个系统](../../raw/_short/token-plan-playbook-doc-driven-dev-8f2d9ecd95fc1526.md)
- [代码调研 · 摸清陌生项目架构](../../raw/_short/token-plan-playbook-code-survey-2822382016630c3c.md)
- [界面体检 · 截图挑毛病与定位报错](../../raw/token-plan-user-guide/token-plan-playbook-overview-root/token-plan-playbook-coding/token-plan-playbook-ui-review.md)
- [截图变代码 · 数据看板照结构还原](../../raw/_short/token-plan-playbook-screenshot-to-code-7ba30651d1162fcc.md)
- [命令预检 · 执行前先过一道风险检查](../../raw/token-plan-user-guide/token-plan-playbook-overview-root/token-plan-playbook-coding/token-plan-playbook-cmd-guard.md)
- [提交信息 · 一上午的改动自动拆 commit](../../raw/_short/token-plan-playbook-commit-writer-94e9697f7fd63dec.md)
- [代码评审 · PR 合并前先过一遍 diff](../../raw/_short/token-plan-playbook-code-review-6207a5946b902e22.md)
- [AI Coding / 开发](../../raw/token-plan-user-guide/token-plan-playbook-overview-root/token-plan-playbook-coding.md)
- [自媒体 / 内容创作](../../raw/token-plan-user-guide/token-plan-playbook-overview-root/token-plan-playbook-content.md)
- [电影级空镜短片 · 一条提示词出 30 秒 1080P 素材](../../raw/_short/token-plan-playbook-cinematic-broll-c43be96de389e198.md)
- [儿童趣味动物视频生成](../../raw/_short/token-plan-playbook-kids-animal-video-967074b83405e018.md)
- [睡前故事配音](../../raw/_short/token-plan-playbook-bedtime-story-tts-1cff107f4ff37a83.md)
- [个人 IP 头像 / 表情包](../../raw/_short/token-plan-playbook-ip-avatar-sticker-bbdec5f462619dd0.md)
- [小红书封面图 / 文案一次出](../../raw/_short/token-plan-playbook-redbook-cover-ccd936ef7e545cbb.md)
- [短剧脚本 · 把干货稿改成能拍的分镜](../../raw/_short/token-plan-playbook-drama-script-32b767e255cc1c6a.md)
- [让人物动起来 · 图生视频精准控运动](../../raw/_short/token-plan-playbook-motion-control-2a1315caacc167b5.md)
- [商品图变展示视频 · 静图秒变主图短视频](../../raw/_short/token-plan-playbook-product-video-c4f20a17c5e5038f.md)
- [人物一致性换装组照 · 锁住这张脸，只换衣服和场景](../../raw/_short/token-plan-playbook-outfit-change-6fe25554acf7440f.md)
- [资料与数据处理](../../raw/token-plan-user-guide/token-plan-playbook-overview-root/token-plan-playbook-data.md)
- [产线质检 · 视频看一遍逐件判定](../../raw/_short/token-plan-playbook-production-line-qc-a20f438fb3424ba4.md)
- [表格分析 · 脏数据出结论](../../raw/_short/token-plan-playbook-sheet-analysis-469d63b26deef69d.md)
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
- [异构任务台账 · 一个入口全收](../../raw/_short/token-plan-playbook-auto-mixed-tasks-913c741511d3e70d.md)
- [OpenClaw 个人任务管家](../../raw/_short/token-plan-playbook-openclaw-agent-9d910d09586aa9a6.md)
- [老照片修复上色 / 证件照换装](../../raw/token-plan-user-guide/token-plan-playbook-overview-root/token-plan-playbook-life/token-plan-playbook-old-photo.md)
- [父母用药管家 · 服药 / 开药双提醒](../../raw/token-plan-user-guide/token-plan-playbook-overview-root/token-plan-playbook-life/token-plan-playbook-med-reminder.md)
- [居家安全 · 拍张照排查隐患](../../raw/token-plan-user-guide/token-plan-playbook-overview-root/token-plan-playbook-life/token-plan-playbook-home-hazard.md)
- [求职职场](../../raw/token-plan-user-guide/token-plan-playbook-overview-root/token-plan-playbook-career.md)
- [简历诊断 · 按 JD 改写](../../raw/_short/token-plan-playbook-resume-doctor-b470a9b687423f13.md)
- [AI 面试教练 · 出题追问打分](../../raw/_short/token-plan-playbook-interview-coach-55ec312f60d5cb25.md)
- [三维 CAD 建模 · 出 STEP/STL 文件](../../raw/token-plan-user-guide/token-plan-playbook-overview-root/token-plan-playbook-career/token-plan-playbook-cad-3d.md)
- [教育社群故事化群日报](../../raw/_short/token-plan-playbook-group-daily-report-2a0de664d878af72.md)
- [交互式教育解题 · 一题变讲解网页](../../raw/token-plan-user-guide/token-plan-playbook-overview-root/token-plan-playbook-career/token-plan-playbook-edu-solver.md)
- [一句话规划周末出游 · 多步 Agent](../../raw/_short/token-plan-playbook-weekend-planner-d325843fb938098a.md)
- [时光影像信 · 把想说的话做成会动、能听的一封信](../../raw/token-plan-user-guide/token-plan-playbook-overview-root/token-plan-playbook-life/token-plan-playbook-photo-letter.md)


