# token plan playbooks

`token plan playbooks` 是一套面向开发者与技术决策者的结构化实践指南，覆盖 AI 编码、内容生成、数据处理、生活娱乐、求职职场等 5 大类共 47 个可复用的端到端工作流。每个 playbook 均基于真实模型能力边界设计，明确标注所用模型、输入输出格式、关键参数及消耗特征，强调“模型做什么、人做什么、边界在哪”，不承诺效果，只提供可验证的执行路径。

## 支持的模型/功能

`token plan playbooks` 覆盖多模态模型能力矩阵，按任务类型严格匹配：

- **文本生成与推理**：`qwen3.7-plus`（通用文案、RAG 改写、合同体检）、`qwen3.8-max`（深度思考、代码安全审计、文档驱动开发）、`qwen3.8-flash`（低延迟预检、PR 评审、提交信息拆分）；
- **视觉理解与图像生成**：`qwen3.7-plus`（UI 体检、票据 OCR、居家隐患识别）、`qwen3.8-flash`（截图变代码、促销图审计、视频摘要）、`wan2.7-image`（头像生成、证件照换装、商品图生成）；
- **视频生成**：`wan3.0-video`（电影级空镜）、`happyhorse-1.1-t2v`（儿童动画）、`happyhorse-1.1-i2v`（图生视频控运动）；
- **语音合成**：`qwen-audio-3.0-tts-plus`（睡前故事配音）；
- **专业领域工具链**：`qwen3.8-max` + `cadquery`（三维 CAD 建模）、`qwen3.7-plus` + `web_extractor`（网页提数）。

> **注意**：文档 12 中提到 `wan3.0-video` 用于文生视频，但文档 34 同样调用 `wan3.0-video` 实现虚拟代言人首帧模式；二者模型能力一致，差异仅在输入模式（纯文本 vs. first_frame），此处无需区分模型版本，统一以 `wan3.0-video` 指代该视频生成能力。[电影级空镜短片 · 一条提示词出 30 秒 1080P 素材](../../raw/token-plan-user-guide/token-plan-playbooks/token-plan-playbook-content/token-plan-playbook-cinematic-broll.md)

## 关键参数

各 playbook 的稳定性与成本高度依赖以下可配置参数，必须显式声明：

- **`enable_thinking: false`**：对命令预检、PR 评审等低延迟场景强制关闭推理，确保响应速度优先于深度分析 [命令预检 · 执行前先过一道风险检查](../../raw/token-plan-user-guide/token-plan-playbooks/token-plan-playbook-coding/token-plan-playbook-cmd-guard.md)；
- **`--watermark false`**：所有图像与视频生成任务必须显式关闭水印，否则首帧图水印将被带入最终视频 [品牌虚拟代言人 · 一张形象图出 15 秒口播成片](../../raw/token-plan-user-guide/token-plan-playbooks/token-plan-playbook-life/token-plan-playbook-brand-spokesperson.md)；
- **分辨率与尺寸约束**：`wan2.7-image` 输出需指定 `--size "1024*1024"` 或 `"768*1024"`；`wan3.0-video` 必须设置 `duration`（如 `15` 或 `30`）与 `resolution`（如 `1080P`）；
- **视觉输入格式**：所有图像/视频任务均需 base64 编码或 URL 传入，且提示词中必须明确写死“主体锁定”“光影流转”“机位固定”等空间约束，否则易出现主体崩坏 [让人人物动起来 · 图生视频精准控运动](../../raw/token-plan-user-guide/token-plan-playbooks/token-plan-playbook-content/token-plan-playbook-motion-control.md)。

## 使用方式

所有 playbook 遵循统一三步法：**准备输入 → 构建指令 → 解析输出**，不依赖特定 UI，可直接集成至 CLI 或自动化流水线：

1. **输入准备**：  
   - 文本类任务（如代码审计、合同体检）需提供结构化上下文（如 `【代码】{...}`、`【合同全文】{...}`）；  
   - 视觉类任务（如截图变代码、UI 体检）需上传原始图像，并在提示词中锚定关键区域（如“顶部黄色安全提示框”、“右侧厨房台面”）；  
   - 多步 Agent（如周末出游规划）需在指令中显式声明工具链（`web_search`、`code_interpreter`）并定义执行顺序。

2. **指令构建**：  
   - 严格使用 JSON Schema 输出（如 PR 评审、提交信息拆分），避免自由文本；  
   - 对需精确控制的任务（如走位、光影），用数字量化（“起点画面宽度约 25%”、“横向位移不少于画面宽度的 35%”）；  
   - 对敏感数据（如密钥、内网地址），要求用户预先脱敏，模型仅识别占位符模式（如“此处硬编码凭据”）。

3. **输出解析**：  
   - 结构化 JSON 可直连下游系统（如将 `commits` 数组注入 Git Hook）；  
   - 单文件 HTML/CSS/JS 输出可直接部署或嵌入 iframe；  
   - 视频/音频文件需通过异步轮询 task_id 获取，不可同步等待。

## 限制和注意事项

- **输入侧 [Token](../concepts/token.md) 消耗主导成本**：视觉理解任务（UI 体检、截图变代码）中图像转为 `image_tokens` 占输入绝大部分，截图/长图分辨率越高，消耗越显著；文本任务中代码库大小、论文长度直接影响输入量 [界面体检 · 截图挑毛病与定位报错](../../raw/token-plan-user-guide/token-plan-playbooks/token-plan-playbook-coding/token-plan-playbook-ui-review.md)；
- **模型不接触原始数据**：表格分析、合同体检等任务严禁上传完整数据集，必须采用“样本+脚本”范式——模型仅生成本地可执行的清洗/分析脚本，数据全程保留在用户环境 [表格分析 · 脏数据出结论](../../raw/token-plan-user-guide/token-plan-playbooks/token-plan-playbook-data/token-plan-playbook-sheet-analysis.md)；
- **一致性需主动锚定**：人物换装、IP 头像等任务中，“身份锁定”必须置于提示词首句，且每次编辑均需重传同一参考图，避免误差累积 [人物一致性换装组照 · 锁住这张脸，只换衣服和场景](../../raw/token-plan-user-guide/token-plan-playbooks/token-plan-playbook-content/token-plan-playbook-outfit-change.md)；
- **合规与隐私红线**：  
  - 使用真人照片进行换装/修复，必须获得本人书面授权；  
  - 生成内容不得伪造身份、误导性宣传；  
  - 医疗、金融等强监管领域输出（如用药管家、合同条款）仅作提醒，不替代专业审核。

## 来源文档

- [AI Coding / 开发](../../raw/token-plan-user-guide/token-plan-playbooks/token-plan-playbook-coding.md)
- [AI Coding · 给现有系统加功能](../../raw/token-plan-user-guide/token-plan-playbooks/token-plan-playbook-coding/token-plan-playbook-ai-coding-feature.md)
- [AI 代码安全审计 · 定位到修复](../../raw/token-plan-user-guide/token-plan-playbooks/token-plan-playbook-coding/token-plan-playbook-code-security.md)
- [Qoder 搭个人小工具](../../raw/token-plan-user-guide/token-plan-playbooks/token-plan-playbook-coding/token-plan-playbook-qoder-tool.md)
- [一句话生成可玩小游戏](../../raw/token-plan-user-guide/token-plan-playbooks/token-plan-playbook-coding/token-plan-playbook-mini-game.md)
- [代码调研 · 摸清陌生项目架构](../../raw/token-plan-user-guide/token-plan-playbooks/token-plan-playbook-coding/token-plan-playbook-code-survey.md)
- [界面体检 · 截图挑毛病与定位报错](../../raw/token-plan-user-guide/token-plan-playbooks/token-plan-playbook-coding/token-plan-playbook-ui-review.md)
- [截图变代码 · 数据看板照结构还原](../../raw/token-plan-user-guide/token-plan-playbooks/token-plan-playbook-coding/token-plan-playbook-screenshot-to-code.md)
- [提交信息 · 一上午的改动自动拆 commit](../../raw/token-plan-user-guide/token-plan-playbooks/token-plan-playbook-coding/token-plan-playbook-commit-writer.md)
- [代码评审 · PR 合并前先过一遍 diff](../../raw/token-plan-user-guide/token-plan-playbooks/token-plan-playbook-coding/token-plan-playbook-code-review.md)
- [命令预检 · 执行前先过一道风险检查](../../raw/token-plan-user-guide/token-plan-playbooks/token-plan-playbook-coding/token-plan-playbook-cmd-guard.md)
- [电影级空镜短片 · 一条提示词出 30 秒 1080P 素材](../../raw/token-plan-user-guide/token-plan-playbooks/token-plan-playbook-content/token-plan-playbook-cinematic-broll.md)
- [儿童趣味动物视频生成](../../raw/token-plan-user-guide/token-plan-playbooks/token-plan-playbook-content/token-plan-playbook-kids-animal-video.md)
- [睡前故事配音](../../raw/token-plan-user-guide/token-plan-playbooks/token-plan-playbook-content/token-plan-playbook-bedtime-story-tts.md)
- [自媒体 / 内容创作](../../raw/token-plan-user-guide/token-plan-playbooks/token-plan-playbook-content.md)
- [个人 IP 头像 / 表情包](../../raw/token-plan-user-guide/token-plan-playbooks/token-plan-playbook-content/token-plan-playbook-ip-avatar-sticker.md)
- [小红书封面图 / 文案一次出](../../raw/token-plan-user-guide/token-plan-playbooks/token-plan-playbook-content/token-plan-playbook-redbook-cover.md)
- [短剧脚本 · 把干货稿改成能拍的分镜](../../raw/token-plan-user-guide/token-plan-playbooks/token-plan-playbook-content/token-plan-playbook-drama-script.md)
- [商品图变展示视频 · 静图秒变主图短视频](../../raw/token-plan-user-guide/token-plan-playbooks/token-plan-playbook-content/token-plan-playbook-product-video.md)
- [让人物动起来 · 图生视频精准控运动](../../raw/token-plan-user-guide/token-plan-playbooks/token-plan-playbook-content/token-plan-playbook-motion-control.md)
- [人物一致性换装组照 · 锁住这张脸，只换衣服和场景](../../raw/token-plan-user-guide/token-plan-playbooks/token-plan-playbook-content/token-plan-playbook-outfit-change.md)
- [资料与数据处理](../../raw/token-plan-user-guide/token-plan-playbooks/token-plan-playbook-data.md)
- [表格分析 · 脏数据出结论](../../raw/token-plan-user-guide/token-plan-playbooks/token-plan-playbook-data/token-plan-playbook-sheet-analysis.md)
- [网页提数 · 指定字段抓成表](../../raw/token-plan-user-guide/token-plan-playbooks/token-plan-playbook-data/token-plan-playbook-web-extract.md)
- [合同体检 · 挑出对我不利的条款](../../raw/token-plan-user-guide/token-plan-playbooks/token-plan-playbook-data/token-plan-playbook-contract-review.md)
- [跨境选品 · 识图定价](../../raw/token-plan-user-guide/token-plan-playbooks/token-plan-playbook-data/token-plan-playbook-cross-border.md)
- [票据 / 文档识别归档](../../raw/token-plan-user-guide/token-plan-playbooks/token-plan-playbook-data/token-plan-playbook-invoice-ocr.md)
- [长文 / 论文 / 合同秒读问答](../../raw/token-plan-user-guide/token-plan-playbooks/token-plan-playbook-data/token-plan-playbook-doc-qa.md)
- [长图变数据 · 促销图抽字段 + 文案风险初筛](../../raw/token-plan-user-guide/token-plan-playbooks/token-plan-playbook-data/token-plan-playbook-poster-audit.md)
- [个人知识库问答 · RAG 三段式](../../raw/token-plan-user-guide/token-plan-playbooks/token-plan-playbook-data/token-plan-playbook-knowledge-rag.md)
- [生活娱乐](../../raw/token-plan-user-guide/token-plan-playbooks/token-plan-playbook-life.md)
- [视频摘要 · 按时间线拆片段](../../raw/token-plan-user-guide/token-plan-playbooks/token-plan-playbook-data/token-plan-playbook-video-digest.md)
- [周报汇总 · 五封邮件汇成四列进度表](../../raw/token-plan-user-guide/token-plan-playbooks/token-plan-playbook-data/token-plan-playbook-weekly-report.md)
- [品牌虚拟代言人 · 一张形象图出 15 秒口播成片](../../raw/token-plan-user-guide/token-plan-playbooks/token-plan-playbook-life/token-plan-playbook-brand-spokesperson.md)
- [OpenClaw 个人任务管家](../../raw/token-plan-user-guide/token-plan-playbooks/token-plan-playbook-life/token-plan-playbook-openclaw-agent.md)
- [老照片修复上色 / 证件照换装](../../raw/token-plan-user-guide/token-plan-playbooks/token-plan-playbook-life/token-plan-playbook-old-photo.md)
- [居家安全 · 拍张照排查隐患](../../raw/token-plan-user-guide/token-plan-playbooks/token-plan-playbook-life/token-plan-playbook-home-hazard.md)
- [一句话规划周末出游 · 多步 Agent](../../raw/token-plan-user-guide/token-plan-playbooks/token-plan-playbook-life/token-plan-playbook-weekend-planner.md)
- [时光影像信 · 把想说的话做成会动、能听的一封信](../../raw/token-plan-user-guide/token-plan-playbooks/token-plan-playbook-life/token-plan-playbook-photo-letter.md)
- [求职职场](../../raw/token-plan-user-guide/token-plan-playbooks/token-plan-playbook-career.md)
- [AI 面试教练 · 出题追问打分](../../raw/token-plan-user-guide/token-plan-playbooks/token-plan-playbook-career/token-plan-playbook-interview-coach.md)
- [三维 CAD 建模 · 出 STEP/STL 文件](../../raw/token-plan-user-guide/token-plan-playbooks/token-plan-playbook-career/token-plan-playbook-cad-3d.md)
- [教育社群故事化群日报](../../raw/token-plan-user-guide/token-plan-playbooks/token-plan-playbook-career/token-plan-playbook-group-daily-report.md)
- [交互式教育解题 · 一题变讲解网页](../../raw/token-plan-user-guide/token-plan-playbooks/token-plan-playbook-career/token-plan-playbook-edu-solver.md)
- [父母用药管家 · 服药 / 开药双提醒](../../raw/token-plan-user-guide/token-plan-playbooks/token-plan-playbook-life/token-plan-playbook-med-reminder.md)
- [简历诊断 · 按 JD 改写](../../raw/token-plan-user-guide/token-plan-playbooks/token-plan-playbook-career/token-plan-playbook-resume-doctor.md)
- [文档驱动开发 · 一份文档换一个系统](../../raw/token-plan-user-guide/token-plan-playbooks/token-plan-playbook-coding/token-plan-playbook-doc-driven-dev.md)


