# token plan playbooks

token plan playbooks 是一套面向开发者的结构化实践指南，覆盖 AI 编码、内容生成、数据处理、生活娱乐与求职职场五大场景。它不提供抽象能力描述，而是聚焦可复现的“一句话输入 → 明确输出”工作流，强调模型选型、参数控制、输入边界与消耗预判。所有 playbook 均经实测验证，产出可直接运行或嵌入工作流。

## 支持的模型/功能

token plan playbooks 严格绑定特定模型能力，不可跨模型混用：

- **文本生成与推理**：`qwen3.7-plus`（通用中等复杂度）、`qwen3.8-max`（深度思考、长上下文、多步编排）、`qwen3.8-flash`（低延迟、高吞吐、结构化输出）；
- **视觉理解**：`qwen3.7-plus`（图文混合理解，如 UI 体检、票据 OCR）、`qwen3.8-flash`（高速视觉解析，如促销图字段抽取、视频摘要）；
- **文生图**：`wan2.7-image`（IP 头像、封面图、一致性换装）；
- **图生视频 / 文生视频**：`happyhorse-1.1-i2v`（人物走位、光影流转）、`wan3.0-video`（电影级空镜、虚拟代言人）；
- **语音合成**：`qwen-audio-3.0-tts-plus`（睡前故事配音）、`cosyvoice-v3-flash`（系统音色直出）；
- **专业领域模型**：`qwen-audio-3.0-asr-flash-streaming`（流式语音识别）、`qwen3.7-max`（CAD 建模脚本生成）。

> **注意**：文档 [AI 代码安全审计 · 定位到修复](../../raw/token-plan-user-guide/token-plan-playbooks/token-plan-playbook-coding/token-plan-playbook-code-security.md) 与 [命令预检 · 执行前先过一道风险检查](../../raw/token-plan-user-guide/token-plan-playbooks/token-plan-playbook-coding/token-plan-playbook-cmd-guard.md) 均使用 `qwen3.8-flash`，但前者要求开启思考（用于漏洞归因），后者明确要求 `enable_thinking: false`（用于毫秒级预检）。二者模型相同但模式冲突，必须按 playbook 要求显式配置。

## 关键参数

playbooks 的成败高度依赖以下参数的精确控制：

- **`enable_thinking`**：对 `qwen3.8-flash` 必须显式设置。`false` 用于命令预检、提交信息生成等低延迟场景；`true`（默认）用于需深度推理的合同体检、短剧脚本等。未声明时行为不一致，[命令预检 · 执行前先过一道风险检查](../../raw/token-plan-user-guide/token-plan-playbooks/token-plan-playbook-coding/token-plan-playbook-cmd-guard.md) 明确将其列为关键参数。
- **`--watermark false`**：所有图像与视频生成任务（如 [个人 IP 头像 / 表情包](../../raw/token-plan-user-guide/token-plan-playbooks/token-plan-playbook-content/token-plan-playbook-ip-avatar-sticker.md)、[品牌虚拟代言人](../../raw/token-plan-user-guide/token-plan-playbooks/token-plan-playbook-life/token-plan-playbook-brand-spokesperson.md)）必须添加，否则首帧图水印会带入最终视频。
- **分辨率与尺寸**：`wan2.7-image` 输出需指定 `--size`（如 `1024*1024` 头像、`768*1024` 小红书封面）；`wan3.0-video` 需固定 `duration`（如 `30` 秒）与 `resolution`（如 `1080P`）；`happyhorse-1.1-i2v` 控制运动必须写死“起点位置百分比”和“时间轴分段”，见 [让人物动起来](../../raw/token-plan-user-guide/token-plan-playbooks/token-plan-playbook-content/token-plan-playbook-motion-control.md)。
- **输入格式约束**：结构化输出（如 PR 评审、周报汇总）必须强制 JSON Schema；视觉任务（如截图变代码）必须用 `<image_url: base64 ...>` 显式标记；长图/视频输入需注明尺寸与 KB 数，影响 token 计费。

## 使用方式

所有 playbooks 遵循统一四步法：

1. **明确输入源**：区分“纯文本”（如代码 diff、合同全文）、“图像”（如 UI 截图、商品图）、“视频”（如会议录屏）或“混合”（如带图的促销长图）。文本类优先喂骨架/样本而非全量数据（见 [代码调研](../../raw/token-plan-user-guide/token-plan-playbooks/token-plan-playbook-coding/token-plan-playbook-code-survey.md)）；
2. **选择对应模型与参数**：严格按上文“支持的模型/功能”与“关键参数”匹配，禁止模型降级或参数错配；
3. **构造最小必要提示词**：提示词必须包含“角色定义 + 明确动作 + 输出格式 + 边界约束”。例如，合同体检必须写明“站在甲方立场”，界面体检必须列出“配色/字体/层级/背景”四维度；
4. **验证输出结构与内容**：检查 JSON 字段完整性、时间戳精度（视频摘要误差约 ±1 秒）、视觉一致性（换装组照需交叉比对）、数字准确性（CAD 建模体积零误差）。

## 限制和注意事项

- **输入边界即成本边界**：图像/视频尺寸越大、文本越长，输入 tokens 消耗越高。票据 OCR 的图片、视频摘要的视频文件是主要消耗来源；而模型本地执行的步骤（如 cadquery 导出 STEP、ffmpeg 合成影像信）不消耗 Credits。
- **隐私与合规红线**：真实密钥、内网地址、客户数据必须脱敏后再提交（见 [AI 代码安全审计](../../raw/token-plan-user-guide/token-plan-playbooks/token-plan-playbook-coding/token-plan-playbook-code-security.md)）；真人照片换装需获本人授权（见 [人物一致性换装组照](../../raw/token-plan-user-guide/token-plan-playbooks/token-plan-playbook-content/token-plan-playbook-outfit-change.md)）；合同审查结果不构成法律意见。
- **模型能力天花板**：`qwen3.8-flash` 在视觉任务中时间戳精度有限（视频摘要仅整秒刻度）；`wan2.7-image` 参考图编辑时，文字/logo 易失真（见 [商品图变展示视频](../../raw/token-plan-user-guide/token-plan-playbooks/token-plan-playbook-content/token-plan-playbook-product-video.md)）；所有生成内容均需人工核验，尤其涉及医疗（用药管家）、金融（合同条款）、工程（CAD 模型）等关键领域。
- **链路稳定性**：多步链路（如影像信 = 润色 + TTS + 5×i2v + ffmpeg）中，视频生成是最大不稳定点，建议先用 5 秒/720P 验证单步，再扩展。

## 来源文档

- [AI Coding / 开发](../../raw/token-plan-user-guide/token-plan-playbooks/token-plan-playbook-coding.md)
- [AI Coding · 给现有系统加功能](../../raw/token-plan-user-guide/token-plan-playbooks/token-plan-playbook-coding/token-plan-playbook-ai-coding-feature.md)
- [Qoder 搭个人小工具](../../raw/token-plan-user-guide/token-plan-playbooks/token-plan-playbook-coding/token-plan-playbook-qoder-tool.md)
- [一句话生成可玩小游戏](../../raw/token-plan-user-guide/token-plan-playbooks/token-plan-playbook-coding/token-plan-playbook-mini-game.md)
- [AI 代码安全审计 · 定位到修复](../../raw/token-plan-user-guide/token-plan-playbooks/token-plan-playbook-coding/token-plan-playbook-code-security.md)
- [文档驱动开发 · 一份文档换一个系统](../../raw/token-plan-user-guide/token-plan-playbooks/token-plan-playbook-coding/token-plan-playbook-doc-driven-dev.md)
- [代码调研 · 摸清陌生项目架构](../../raw/token-plan-user-guide/token-plan-playbooks/token-plan-playbook-coding/token-plan-playbook-code-survey.md)
- [界面体检 · 截图挑毛病与定位报错](../../raw/token-plan-user-guide/token-plan-playbooks/token-plan-playbook-coding/token-plan-playbook-ui-review.md)
- [截图变代码 · 数据看板照结构还原](../../raw/token-plan-user-guide/token-plan-playbooks/token-plan-playbook-coding/token-plan-playbook-screenshot-to-code.md)
- [命令预检 · 执行前先过一道风险检查](../../raw/token-plan-user-guide/token-plan-playbooks/token-plan-playbook-coding/token-plan-playbook-cmd-guard.md)
- [提交信息 · 一上午的改动自动拆 commit](../../raw/token-plan-user-guide/token-plan-playbooks/token-plan-playbook-coding/token-plan-playbook-commit-writer.md)
- [代码评审 · PR 合并前先过一遍 diff](../../raw/token-plan-user-guide/token-plan-playbooks/token-plan-playbook-coding/token-plan-playbook-code-review.md)
- [电影级空镜短片 · 一条提示词出 30 秒 1080P 素材](../../raw/token-plan-user-guide/token-plan-playbooks/token-plan-playbook-content/token-plan-playbook-cinematic-broll.md)
- [儿童趣味动物视频生成](../../raw/token-plan-user-guide/token-plan-playbooks/token-plan-playbook-content/token-plan-playbook-kids-animal-video.md)
- [睡前故事配音](../../raw/token-plan-user-guide/token-plan-playbooks/token-plan-playbook-content/token-plan-playbook-bedtime-story-tts.md)
- [个人 IP 头像 / 表情包](../../raw/token-plan-user-guide/token-plan-playbooks/token-plan-playbook-content/token-plan-playbook-ip-avatar-sticker.md)
- [短剧脚本 · 把干货稿改成能拍的分镜](../../raw/token-plan-user-guide/token-plan-playbooks/token-plan-playbook-content/token-plan-playbook-drama-script.md)
- [商品图变展示视频 · 静图秒变主图短视频](../../raw/token-plan-user-guide/token-plan-playbooks/token-plan-playbook-content/token-plan-playbook-product-video.md)
- [让人物动起来 · 图生视频精准控运动](../../raw/token-plan-user-guide/token-plan-playbooks/token-plan-playbook-content/token-plan-playbook-motion-control.md)
- [人物一致性换装组照 · 锁住这张脸，只换衣服和场景](../../raw/token-plan-user-guide/token-plan-playbooks/token-plan-playbook-content/token-plan-playbook-outfit-change.md)
- [资料与数据处理](../../raw/token-plan-user-guide/token-plan-playbooks/token-plan-playbook-data.md)
- [表格分析 · 脏数据出结论](../../raw/token-plan-user-guide/token-plan-playbooks/token-plan-playbook-data/token-plan-playbook-sheet-analysis.md)
- [网页提数 · 指定字段抓成表](../../raw/token-plan-user-guide/token-plan-playbooks/token-plan-playbook-data/token-plan-playbook-web-extract.md)
- [合同体检 · 挑出对我不利的条款](../../raw/token-plan-user-guide/token-plan-playbooks/token-plan-playbook-data/token-plan-playbook-contract-review.md)
- [票据 / 文档识别归档](../../raw/token-plan-user-guide/token-plan-playbooks/token-plan-playbook-data/token-plan-playbook-invoice-ocr.md)
- [跨境选品 · 识图定价](../../raw/token-plan-user-guide/token-plan-playbooks/token-plan-playbook-data/token-plan-playbook-cross-border.md)
- [自媒体 / 内容创作](../../raw/token-plan-user-guide/token-plan-playbooks/token-plan-playbook-content.md)
- [小红书封面图 / 文案一次出](../../raw/token-plan-user-guide/token-plan-playbooks/token-plan-playbook-content/token-plan-playbook-redbook-cover.md)
- [周报汇总 · 五封邮件汇成四列进度表](../../raw/token-plan-user-guide/token-plan-playbooks/token-plan-playbook-data/token-plan-playbook-weekly-report.md)
- [个人知识库问答 · RAG 三段式](../../raw/token-plan-user-guide/token-plan-playbooks/token-plan-playbook-data/token-plan-playbook-knowledge-rag.md)
- [长图变数据 · 促销图抽字段 + 文案风险初筛](../../raw/token-plan-user-guide/token-plan-playbooks/token-plan-playbook-data/token-plan-playbook-poster-audit.md)
- [视频摘要 · 按时间线拆片段](../../raw/token-plan-user-guide/token-plan-playbooks/token-plan-playbook-data/token-plan-playbook-video-digest.md)
- [生活娱乐](../../raw/token-plan-user-guide/token-plan-playbooks/token-plan-playbook-life.md)
- [品牌虚拟代言人 · 一张形象图出 15 秒口播成片](../../raw/token-plan-user-guide/token-plan-playbooks/token-plan-playbook-life/token-plan-playbook-brand-spokesperson.md)
- [老照片修复上色 / 证件照换装](../../raw/token-plan-user-guide/token-plan-playbooks/token-plan-playbook-life/token-plan-playbook-old-photo.md)
- [OpenClaw 个人任务管家](../../raw/token-plan-user-guide/token-plan-playbooks/token-plan-playbook-life/token-plan-playbook-openclaw-agent.md)
- [一句话规划周末出游 · 多步 Agent](../../raw/token-plan-user-guide/token-plan-playbooks/token-plan-playbook-life/token-plan-playbook-weekend-planner.md)
- [父母用药管家 · 服药 / 开药双提醒](../../raw/token-plan-user-guide/token-plan-playbooks/token-plan-playbook-life/token-plan-playbook-med-reminder.md)
- [时光影像信 · 把想说的话做成会动、能听的一封信](../../raw/token-plan-user-guide/token-plan-playbooks/token-plan-playbook-life/token-plan-playbook-photo-letter.md)
- [居家安全 · 拍张照排查隐患](../../raw/token-plan-user-guide/token-plan-playbooks/token-plan-playbook-life/token-plan-playbook-home-hazard.md)
- [求职职场](../../raw/token-plan-user-guide/token-plan-playbooks/token-plan-playbook-career.md)
- [简历诊断 · 按 JD 改写](../../raw/token-plan-user-guide/token-plan-playbooks/token-plan-playbook-career/token-plan-playbook-resume-doctor.md)
- [AI 面试教练 · 出题追问打分](../../raw/token-plan-user-guide/token-plan-playbooks/token-plan-playbook-career/token-plan-playbook-interview-coach.md)
- [三维 CAD 建模 · 出 STEP/STL 文件](../../raw/token-plan-user-guide/token-plan-playbooks/token-plan-playbook-career/token-plan-playbook-cad-3d.md)
- [教育社群故事化群日报](../../raw/token-plan-user-guide/token-plan-playbooks/token-plan-playbook-career/token-plan-playbook-group-daily-report.md)
- [长文 / 论文 / 合同秒读问答](../../raw/token-plan-user-guide/token-plan-playbooks/token-plan-playbook-data/token-plan-playbook-doc-qa.md)
- [交互式教育解题 · 一题变讲解网页](../../raw/token-plan-user-guide/token-plan-playbooks/token-plan-playbook-career/token-plan-playbook-edu-solver.md)


