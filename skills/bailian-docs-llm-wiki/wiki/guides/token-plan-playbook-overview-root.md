# token plan playbook overview root

Token Plan 是百炼平台提供的一系列实测玩法集合，覆盖 AI Coding、内容创作、资料处理、生活娱乐及求职职场五大核心场景，并包含 HappyWan 视频专项玩法。每个玩法均提供可复制的提示词与实测产出示例，旨在帮助开发者快速上手特定任务场景。用户可通过个人版或团队版订阅入口获取 API Key，根据当前任务需求选择最接近的玩法开始使用。

## 支持的模型与功能分类

Token Plan 整合了多种模态的大模型能力，不同玩法对应不同的底层模型组合。主要功能分类如下：

*   **AI Coding / 开发**：涵盖代码调研、增量开发、安全审计、界面体检等。常用模型包括 `qwen3.7-max`、`qwen3.8-max`（用于复杂逻辑与长上下文）、`qwen3.8-flash`（用于快速预检、命令审查、Commit 拆分）以及 `Qoder` 工具集成 [原文标题](../../raw/token-plan-user-guide/token-plan-playbook-overview-root/token-plan-playbook-coding.md)。
*   **自媒体 / 内容创作**：支持文生视频、图生视频、语音合成及图像生成。涉及模型如 `happywan`（45s 直出/风格编辑）、`wan3.0-video`（电影级空镜）、`wan2.7-image`（头像/表情包/换装）、`happyhorse-1.1-t2v/i2v`（动画/商品视频）及 `qwen-audio-3.0-tts-plus`（配音） [原文标题](../../raw/token-plan-user-guide/token-plan-playbook-overview-root/token-plan-playbook-content.md)。
*   **资料与数据处理**：具备视觉理解、OCR、结构化抽取及 RAG 问答能力。主要使用 `qwen4-max`（合规判定/质检）、`qwen3.7-plus`（脚本生成/识图定价/网页提数）及 `qwen3.8-flash`（表格分析/周报汇总/视频摘要） [原文标题](../../raw/token-plan-user-guide/token-plan-playbook-overview-root/token-plan-playbook-data.md)。
*   **生活娱乐 & 求职职场**：包括出游规划、老照片修复、居家安全排查及简历面试辅助。常结合 `OpenClaw` 智能体工具编排多步任务，或使用 `wan2.7-image` 进行图像编辑 [原文标题](../../raw/token-plan-user-guide/token-plan-playbook-overview-root/token-plan-playbook-life.md)。
*   **HappyWan 专项**：专注于视频生成的高级控制，支持单次调用直出 45 秒带原生配乐的短片，以及保留运镜动作的时段画风编辑 [原文标题](../../raw/token-plan-user-guide/token-plan-playbook-overview-root/token-plan-playbook-happywan.md)。

## 关键参数与配置

在使用 Token Plan 时，需特别注意 Base URL、API Key 格式及特定模型的参数设置：

1.  **接入配置**：
    *   **Base URL**：固定为 `https://token-plan.cn-beijing.maas.aliyuncs.com`。
    *   **API Key**：必须以 `sk-sp-` 开头，且需与上述 Base URL 配套使用。在 CLI 工具（如 `bl`）中建议显式传入 `--base-url` 和 `--api-key`，避免依赖默认 Profile [原文标题](../../raw/_short/token-plan-playbook-happywan-45s-32b00ab79c61c4ca.md)。

2.  **模型特定参数**：
    *   **视频生成 (`happywan`, `wan3.0-video`)**：
        *   `duration`：`happywan` 支持最长 45s 单次直出；`wan3.0-video` 常见为 30s。
        *   `resolution`：通常支持 1080P。
        *   `watermark`：建议设置为 `false` 以去除“AI 生成”水印，特别是当图片作为视频首帧时，水印会带入成片 [原文标题](../../raw/_short/token-plan-playbook-cinematic-broll-c43be96de389e198.md)。
        *   `reference_task_type`：`auto`（文生视频）或 `edit`（视频编辑）。
    *   **文本/推理模型 (`qwen3.8-flash`)**：
        *   `enable_thinking`：对于需要低延迟的场景（如命令预检、Commit 拆分），建议设为 `false` 关闭思考模式以提升响应速度；对于复杂逻辑（如代码评审、合同体检），开启思考模式效果更佳 [原文标题](../../raw/token-plan-user-guide/token-plan-playbook-overview-root/token-plan-playbook-coding/token-plan-playbook-cmd-guard.md)。
    *   **智能路由 (`model=auto`)**：
        *   Token Plan 个人版提供 `model=auto` 入口，可根据请求内容自动匹配底层模型，兼顾效果与成本，适用于异构小任务批量处理 [原文标题](../../raw/_short/token-plan-playbook-auto-mixed-tasks-913c741511d3e70d.md)。

## 使用方式与最佳实践

### 1. 提示词工程策略
*   **结构化输出**：在数据提取、代码评审等场景中，明确要求模型返回固定格式的 JSON 或 Markdown 表格，便于程序化解析 [原文标题](../../raw/_short/token-plan-playbook-code-review-6207a5946b902e22.md)。
*   **约束条件前置**：在进行人物一致性换装或视频编辑时，将“身份锁定”、“保持运镜不变”等高优先级约束写在提示词最前面，防止被后续描述冲淡 [原文标题](../../raw/_short/token-plan-playbook-outfit-change-6fe25554acf7440f.md)。
*   **数字量化运动**：在图生视频中控制人物走位时，使用百分比坐标和时间轴分段（如“0-2秒从25%走到45%”）来替代模糊的自然语言描述，以提高运动控制的精准度 [原文标题](../../raw/_short/token-plan-playbook-motion-control-2a1315caacc167b5.md)。

### 2. 工作流编排
*   **Agent 循环**：在 Qoder 等编码工具中，采用“出码 -> 自审修复”的两轮 Agent 循环，能显著提升代码质量，但需注意第二轮因回读全部代码会导致消耗增加 [原文标题](../../raw/token-plan-user-guide/token-plan-playbook-overview-root/token-plan-playbook-coding/token-plan-playbook-qoder-tool.md)。
*   **RAG 三段式**：构建个人知识库时，遵循“查询改写 -> 本地召回 (TF-IDF) -> LLM 精排作答”的流程，能有效解决口语化提问与规范文档之间的语义鸿沟 [原文标题](../../raw/_short/token-plan-playbook-knowledge-rag-62fac534326f04c7.md)。
*   **异步任务处理**：视频生成等耗时较长的任务（约 90 秒至十分钟量级），建议使用 `--async` 提交并手动轮询任务状态，避免客户端超时 [原文标题](../../raw/_short/token-plan-playbook-cinematic-broll-c43be96de389e198.md)。

## 限制与注意事项

> **注意**：
> 1. **Credits 消耗差异**：视频生成、图像编辑（带参考图）及长上下文代码分析的 Credits 消耗远高于纯文本生成。视频生成的消耗随时长、分辨率及是否包含音频显著上升。建议在控制台“用量详情”中确认单次消耗后再大规模使用 [原文标题](../../raw/_short/token-plan-playbook-kids-animal-video-967074b83405e018.md)。
> 2. **数据安全边界**：代码审计、合同体检等玩法会将输入内容发送至服务端。涉及真实密钥、内网地址、客户隐私数据时，务必替换为占位符或脱敏处理后再提交 [原文标题](../../raw/_short/token-plan-playbook-code-security-708e324d98d8a749.md)。
> 3. **模型幻觉与准确性**：AI 生成的内容仅供参考，不构成事实承诺。特别是在医疗用药提醒、法律合同审查、金融合规检查等专业领域，必须经过人工复核。例如，`qwen-audio-3.0-tts-plus` 无内置系统音色，需先克隆或设计音色 ID [原文标题](../../raw/_short/token-plan-playbook-bedtime-story-tts-1cff107f4ff37a83.md)。
> 4. **视频编辑固有行为**：使用 `happywan` 进行时段画风编辑时，成片时长可能比源片短约 0.1–0.2 秒，这是该模式按帧格对齐的固有行为，非 Bug [原文标题](../../raw/_short/token-plan-playbook-happywan-style-edit-c4534c663d5cf385.md)。

## 来源文档

- [玩法攻略](../../raw/token-plan-user-guide/token-plan-playbook-overview-root.md) · [官网](https://help.aliyun.com/zh/model-studio/token-plan-playbook-overview-root)
- [玩法概览](../../raw/token-plan-user-guide/token-plan-playbook-overview-root/token-plan-playbook-overview.md) · [官网](https://help.aliyun.com/zh/model-studio/token-plan-playbook-overview)
- [HappyWan 玩法](../../raw/token-plan-user-guide/token-plan-playbook-overview-root/token-plan-playbook-happywan.md) · [官网](https://help.aliyun.com/zh/model-studio/token-plan-playbook-happywan)
- [45s 一次性直出 · 四季短片连转场带配乐一次出](../../raw/_short/token-plan-playbook-happywan-45s-32b00ab79c61c4ca.md) · [官网](https://help.aliyun.com/zh/model-studio/token-plan-playbook-happywan-45s)
- [时段换画风 · 不重生成，运镜照旧](../../raw/_short/token-plan-playbook-happywan-style-edit-c4534c663d5cf385.md) · [官网](https://help.aliyun.com/zh/model-studio/token-plan-playbook-happywan-style-edit)
- [AI Coding / 开发](../../raw/token-plan-user-guide/token-plan-playbook-overview-root/token-plan-playbook-coding.md) · [官网](https://help.aliyun.com/zh/model-studio/token-plan-playbook-coding)
- [合规闸门 · 改前改后各截一张图](../../raw/_short/token-plan-playbook-compliance-gate-8536197a9114aeab.md) · [官网](https://help.aliyun.com/zh/model-studio/token-plan-playbook-compliance-gate)
- [AI Coding · 给现有系统加功能](../../raw/_short/token-plan-playbook-ai-coding-feature-e154a3b75b51dad5.md) · [官网](https://help.aliyun.com/zh/model-studio/token-plan-playbook-ai-coding-feature)
- [Qoder 搭个人小工具](../../raw/token-plan-user-guide/token-plan-playbook-overview-root/token-plan-playbook-coding/token-plan-playbook-qoder-tool.md) · [官网](https://help.aliyun.com/zh/model-studio/token-plan-playbook-qoder-tool)
- [一句话生成可玩小游戏](../../raw/token-plan-user-guide/token-plan-playbook-overview-root/token-plan-playbook-coding/token-plan-playbook-mini-game.md) · [官网](https://help.aliyun.com/zh/model-studio/token-plan-playbook-mini-game)
- [AI 代码安全审计 · 定位到修复](../../raw/_short/token-plan-playbook-code-security-708e324d98d8a749.md) · [官网](https://help.aliyun.com/zh/model-studio/token-plan-playbook-code-security)
- [文档驱动开发 · 一份文档换一个系统](../../raw/_short/token-plan-playbook-doc-driven-dev-8f2d9ecd95fc1526.md) · [官网](https://help.aliyun.com/zh/model-studio/token-plan-playbook-doc-driven-dev)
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
- [人物一致性换装组照 · 锁住这张脸，只换衣服和场景](../../raw/_short/token-plan-playbook-outfit-change-6fe25554acf7440f.md) · [官网](https://help.aliyun.com/zh/model-studio/token-plan-playbook-outfit-change)
- [让人物动起来 · 图生视频精准控运动](../../raw/_short/token-plan-playbook-motion-control-2a1315caacc167b5.md) · [官网](https://help.aliyun.com/zh/model-studio/token-plan-playbook-motion-control)
- [资料与数据处理](../../raw/token-plan-user-guide/token-plan-playbook-overview-root/token-plan-playbook-data.md) · [官网](https://help.aliyun.com/zh/model-studio/token-plan-playbook-data)
- [产线质检 · 视频看一遍逐件判定](../../raw/_short/token-plan-playbook-production-line-qc-a20f438fb3424ba4.md) · [官网](https://help.aliyun.com/zh/model-studio/token-plan-playbook-production-line-qc)
- [异构任务台账 · 一个入口全收](../../raw/_short/token-plan-playbook-auto-mixed-tasks-913c741511d3e70d.md) · [官网](https://help.aliyun.com/zh/model-studio/token-plan-playbook-auto-mixed-tasks)
- [表格分析 · 脏数据出结论](../../raw/_short/token-plan-playbook-sheet-analysis-469d63b26deef69d.md) · [官网](https://help.aliyun.com/zh/model-studio/token-plan-playbook-sheet-analysis)
- [合同体检 · 挑出对我不利的条款](../../raw/_short/token-plan-playbook-contract-review-f857f12da37cd85e.md) · [官网](https://help.aliyun.com/zh/model-studio/token-plan-playbook-contract-review)
- [网页提数 · 指定字段抓成表](../../raw/token-plan-user-guide/token-plan-playbook-overview-root/token-plan-playbook-data/token-plan-playbook-web-extract.md) · [官网](https://help.aliyun.com/zh/model-studio/token-plan-playbook-web-extract)
- [票据 / 文档识别归档](../../raw/token-plan-user-guide/token-plan-playbook-overview-root/token-plan-playbook-data/token-plan-playbook-invoice-ocr.md) · [官网](https://help.aliyun.com/zh/model-studio/token-plan-playbook-invoice-ocr)
- [跨境选品 · 识图定价](../../raw/token-plan-user-guide/token-plan-playbook-overview-root/token-plan-playbook-data/token-plan-playbook-cross-border.md) · [官网](https://help.aliyun.com/zh/model-studio/token-plan-playbook-cross-border)
- [个人知识库问答 · RAG 三段式](../../raw/_short/token-plan-playbook-knowledge-rag-62fac534326f04c7.md) · [官网](https://help.aliyun.com/zh/model-studio/token-plan-playbook-knowledge-rag)
- [周报汇总 · 五封邮件汇成四列进度表](../../raw/_short/token-plan-playbook-weekly-report-26be3479e515e599.md) · [官网](https://help.aliyun.com/zh/model-studio/token-plan-playbook-weekly-report)
- [长图变数据 · 促销图抽字段 + 文案风险初筛](../../raw/token-plan-user-guide/token-plan-playbook-overview-root/token-plan-playbook-data/token-plan-playbook-poster-audit.md) · [官网](https://help.aliyun.com/zh/model-studio/token-plan-playbook-poster-audit)
- [视频摘要 · 按时间线拆片段](../../raw/token-plan-user-guide/token-plan-playbook-overview-root/token-plan-playbook-data/token-plan-playbook-video-digest.md) · [官网](https://help.aliyun.com/zh/model-studio/token-plan-playbook-video-digest)
- [生活娱乐](../../raw/token-plan-user-guide/token-plan-playbook-overview-root/token-plan-playbook-life.md) · [官网](https://help.aliyun.com/zh/model-studio/token-plan-playbook-life)
- [截图查证 · 看图联网下结论一次跑完](../../raw/_short/token-plan-playbook-auto-screenshot-verify-d026802c12615d37.md) · [官网](https://help.aliyun.com/zh/model-studio/token-plan-playbook-auto-screenshot-verify)
- [品牌虚拟代言人 · 一张形象图出 15 秒口播成片](../../raw/_short/token-plan-playbook-brand-spokesperson-5e3affba92899eba.md) · [官网](https://help.aliyun.com/zh/model-studio/token-plan-playbook-brand-spokesperson)
- [老照片修复上色 / 证件照换装](../../raw/token-plan-user-guide/token-plan-playbook-overview-root/token-plan-playbook-life/token-plan-playbook-old-photo.md) · [官网](https://help.aliyun.com/zh/model-studio/token-plan-playbook-old-photo)
- [OpenClaw 个人任务管家](../../raw/_short/token-plan-playbook-openclaw-agent-9d910d09586aa9a6.md) · [官网](https://help.aliyun.com/zh/model-studio/token-plan-playbook-openclaw-agent)
- [一句话规划周末出游 · 多步 Agent](../../raw/_short/token-plan-playbook-weekend-planner-d325843fb938098a.md) · [官网](https://help.aliyun.com/zh/model-studio/token-plan-playbook-weekend-planner)
- [父母用药管家 · 服药 / 开药双提醒](../../raw/token-plan-user-guide/token-plan-playbook-overview-root/token-plan-playbook-life/token-plan-playbook-med-reminder.md) · [官网](https://help.aliyun.com/zh/model-studio/token-plan-playbook-med-reminder)
- [居家安全 · 拍张照排查隐患](../../raw/token-plan-user-guide/token-plan-playbook-overview-root/token-plan-playbook-life/token-plan-playbook-home-hazard.md) · [官网](https://help.aliyun.com/zh/model-studio/token-plan-playbook-home-hazard)
- [代码调研 · 摸清陌生项目架构](../../raw/_short/token-plan-playbook-code-survey-2822382016630c3c.md) · [官网](https://help.aliyun.com/zh/model-studio/token-plan-playbook-code-survey)
- [时光影像信 · 把想说的话做成会动、能听的一封信](../../raw/token-plan-user-guide/token-plan-playbook-overview-root/token-plan-playbook-life/token-plan-playbook-photo-letter.md) · [官网](https://help.aliyun.com/zh/model-studio/token-plan-playbook-photo-letter)
- [简历诊断 · 按 JD 改写](../../raw/_short/token-plan-playbook-resume-doctor-b470a9b687423f13.md) · [官网](https://help.aliyun.com/zh/model-studio/token-plan-playbook-resume-doctor)
- [求职职场](../../raw/token-plan-user-guide/token-plan-playbook-overview-root/token-plan-playbook-career.md) · [官网](https://help.aliyun.com/zh/model-studio/token-plan-playbook-career)
- [AI 面试教练 · 出题追问打分](../../raw/_short/token-plan-playbook-interview-coach-55ec312f60d5cb25.md) · [官网](https://help.aliyun.com/zh/model-studio/token-plan-playbook-interview-coach)
- [三维 CAD 建模 · 出 STEP/STL 文件](../../raw/token-plan-user-guide/token-plan-playbook-overview-root/token-plan-playbook-career/token-plan-playbook-cad-3d.md) · [官网](https://help.aliyun.com/zh/model-studio/token-plan-playbook-cad-3d)
- [教育社群故事化群日报](../../raw/_short/token-plan-playbook-group-daily-report-2a0de664d878af72.md) · [官网](https://help.aliyun.com/zh/model-studio/token-plan-playbook-group-daily-report)
- [交互式教育解题 · 一题变讲解网页](../../raw/token-plan-user-guide/token-plan-playbook-overview-root/token-plan-playbook-career/token-plan-playbook-edu-solver.md) · [官网](https://help.aliyun.com/zh/model-studio/token-plan-playbook-edu-solver)
- [长文 / 论文 / 合同秒读问答](../../raw/token-plan-user-guide/token-plan-playbook-overview-root/token-plan-playbook-data/token-plan-playbook-doc-qa.md) · [官网](https://help.aliyun.com/zh/model-studio/token-plan-playbook-doc-qa)


