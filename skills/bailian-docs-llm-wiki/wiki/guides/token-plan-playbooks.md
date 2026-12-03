# token plan playbooks

`token plan playbooks` 是一套面向开发者、开箱即用的 AI 应用实践模式集合，覆盖编码、内容创作、数据处理、生活服务与职场等场景。每个 playbook 均基于真实模型能力设计，明确指定所用模型、关键参数、输入输出结构及典型消耗特征，强调“可复现、可验证、可嵌入工作流”，而非概念性演示。

## 支持的模型/功能

`token plan playbooks` 依托百炼平台多模态模型能力，按任务类型分层支持：

- **文本生成与推理**：主推 `qwen3.8-max`（深度思考、长上下文、复杂逻辑链）、`qwen3.7-plus`（平衡性能与成本，适用于 RAG、OCR、合同分析等中等复杂度任务）和 `qwen3.8-flash`（低延迟、高吞吐，适用于 commit 拆分、周报汇总、命令预检等需秒级响应的场景）。例如，[AI 代码安全审计 · 定位到修复](../../raw/token-plan-user-guide/token-plan-playbooks/token-plan-playbook-coding/token-plan-playbook-code-security.md) 明确使用 `qwen3.8-max` 进行逐条漏洞定位与修复代码生成；而 [提交信息 · 一上午的改动自动拆 commit](../../raw/token-plan-user-guide/token-plan-playbooks/token-plan-playbook-coding/token-plan-playbook-commit-writer.md) 则要求 `qwen3.8-flash` 并关闭思考以保障速度。

- **视觉理解与图像生成**：`qwen3.7-plus` 和 `qwen3.8-flash` 承担图文理解任务（如界面体检、票据 OCR、促销图抽字段），`wan2.7-image` 负责文生图与参考图编辑（如 IP 头像、证件照换装），`wan3.0-video` 和 `happyhorse-1.1-t2v/i2v` 分别处理长视频生成与图生视频。值得注意的是，[界面体检 · 截图挑毛病与定位报错](../../raw/token-plan-user-guide/token-plan-playbooks/token-plan-playbook-coding/token-plan-playbook-ui-review.md) 明确指出其调用链为 `qwen3.7-plus`（视觉理解），这与部分文档中模糊表述存在差异，应以此为准。

- **语音与视频合成**：`qwen-audio-3.0-tts-plus` 用于高质量语音合成（如睡前故事配音），`wan3.0-video` 用于文生视频（如电影级空镜），`happyhorse-1.1-i2v` 专精于图生视频（如人物走位、商品光影流转）。

> **注意**：文档 14 中提及 `wan3.0-video` 用于“电影级空镜短片”，但文档 33 在“品牌虚拟代言人”中同样指定 `wan3.0-video`，且强调其在 `first_frame` 模式下支持口型同步。两处对同一模型的能力描述侧重点不同，实际使用时需依据具体 playbook 的指令要求（如是否传入首帧、是否要求音画同步）选择参数，而非仅依赖模型名称。

## 关键参数

Playbook 的效果高度依赖精确的参数配置，核心参数包括：

- **`enable_thinking`**：对 `qwen3.8-flash` 等轻量模型至关重要。在 [命令预检 · 执行前先过一道风险检查](../../raw/token-plan-user-guide/token-plan-playbooks/token-plan-playbook-coding/token-plan-playbook-cmd-guard.md) 中，明确要求设置 `"enable_thinking": false` 以关闭思考模式，确保预检在极短窗口内完成；而在 [周报汇总 · 五封邮件汇成四列进度表](../../raw/token-plan-user-guide/token-plan-playbooks/token-plan-playbook-data/token-plan-playbook-weekly-report.md) 中则默认开启思考以支持语义关联分析。

- **分辨率与尺寸**：直接影响输入消耗与产出质量。图像任务中，`wan2.7-image` 的 `--size` 参数（如 `1024*1024`, `1536*2688`）和视频任务中 `wan3.0-video` 的 `resolution`（如 `1080P`）是关键。[截图变代码 · 数据看板照结构还原](../../raw/token-plan-user-guide/token-plan-playbooks/token-plan-playbook-coding/token-plan-playbook-screenshot-to-code.md) 强调“截图越大越清晰、输入消耗越高”，建议使用正常网页截图尺寸而非超大图。

- **水印控制**：所有视频与图像生成任务均需显式控制 `--watermark false`。[电影级空镜短片](../../raw/token-plan-user-guide/token-plan-playbooks/token-plan-playbook-content/token-plan-playbook-cinematic-broll.md) 和 [品牌虚拟代言人](../../raw/token-plan-user-guide/token-plan-playbooks/token-plan-playbook-life/token-plan-playbook-brand-spokesperson.md) 均强调此点，因为图片自带的水印会原样带入视频，导致最终成片叠加。

## 使用方式

Playbook 的使用遵循标准化流程，核心是“精准输入 + 结构化输出”：

- **输入构造**：必须严格遵循 playbook 指令模板。例如，[合同体检 · 挑出对我不利的条款](../../raw/token-plan-user-guide/token-plan-playbooks/token-plan-playbook-data/token-plan-playbook-contract-review.md) 要求将完整合同（含附件）粘贴至指令末尾，并明确写出“对我方不利的条款清单”、“缺失条款”、“评审会先提哪三条”等结构化要求；[网页提数 · 指定字段抓成表](../../raw/token-plan-user-guide/token-plan-playbooks/token-plan-playbook-data/token-plan-playbook-web-extract.md) 则强制要求“只使用页面上真实存在的文字”，并规定找不到的字段必须写“页面未提供”。

- **输出解析**：绝大多数 playbook 要求模型返回固定格式的 JSON 或纯文本，便于程序化解析。[代码评审 · PR 合并前先过一遍 diff](../../raw/token-plan-user-guide/token-plan-playbooks/token-plan-playbook-coding/token-plan-playbook-code-review.md) 要求输出包含 `verdict`, `summary`, `issues` 等字段的 JSON 对象；[长图变数据 · 促销图抽字段 + 文案风险初筛](../../raw/token-plan-user-guide/token-plan-playbooks/token-plan-playbook-data/token-plan-playbook-poster-audit.md) 则定义了包含 `campaign`, `products`, `compliance_risks` 等 7 个字段的完整 JSON Schema。

- **工具链编排**：高级 playbook 依赖多模型协同。[OpenClaw 个人任务管家](../../raw/token-plan-user-guide/token-plan-playbooks/token-plan-playbook-life/token-plan-playbook-openclaw-agent.md) 和 [一句话规划周末出游 · 多步 Agent](../../raw/token-plan-user-guide/token-plan-playbooks/token-plan-playbook-life/token-plan-playbook-weekend-planner.md) 均通过 `qwen3.7-plus` 自主编排 `web_search` 与 `code_interpreter`，实现端到端自动化，无需用户手动拆解步骤。

## 限制和注意事项

- **数据边界与隐私**：所有涉及敏感数据的任务均有明确警示。[AI 代码安全审计](../../raw/token-plan-user-guide/token-plan-playbooks/token-plan-playbook-coding/token-plan-playbook-code-security.md) 要求“真实密钥、内网地址、客户数据请把值替换成占位符再提交”；[居家安全 · 拍张照排查隐患](../../raw/token-plan-user-guide/token-plan-playbooks/token-plan-playbook-life/token-plan-playbook-home-hazard.md) 提醒“照片可能含隐私，自行判断是否上传”。模型本身不存储数据，但输入内容会进入服务端上下文。

- **模型能力边界**：Playbook 设计承认并规避模型短板。[表格分析 · 脏数据出结论](../../raw/token-plan-user-guide/token-plan-playbooks/token-plan-playbook-data/token-plan-playbook-sheet-analysis.md) 明确反对“把整表塞给模型”，而是让模型生成清洗脚本，数据本地运行，既保障隐私又避免 token 限制；[长文 / 论文 / 合同秒读问答](../../raw/token-plan-user-guide/token-plan-playbooks/token-plan-playbook-data/token-plan-playbook-doc-qa.md) 的“细节追问”环节，专门验证模型是否真正理解原文，而非凭记忆作答。

- **成本与消耗**：消耗并非线性，需结合任务类型综合评估。视觉/视频任务中，输入侧（图片/视频转成的 tokens）是主要消耗来源；文本任务中，输出长度（如生成完整 HTML）会导致单次消耗显著升高。[一句话生成可玩小游戏](../../raw/token-plan-user-guide/token-plan-playbooks/token-plan-playbook-coding/token-plan-playbook-mini-game.md) 和 [交互式教育解题](../../raw/token-plan-user-guide/token-plan-playbooks/token-plan-playbook-career/token-plan-playbook-edu-solver.md) 均注明“单次消耗明显偏高属正常现象”。开发者应优先使用小规格（如 5 秒/720P）进行验证，再决定是否升级。

## 来源文档

- [AI Coding / 开发](../../raw/token-plan-user-guide/token-plan-playbooks/token-plan-playbook-coding.md)
- [AI Coding · 给现有系统加功能](../../raw/token-plan-user-guide/token-plan-playbooks/token-plan-playbook-coding/token-plan-playbook-ai-coding-feature.md)
- [Qoder 搭个人小工具](../../raw/token-plan-user-guide/token-plan-playbooks/token-plan-playbook-coding/token-plan-playbook-qoder-tool.md)
- [一句话生成可玩小游戏](../../raw/token-plan-user-guide/token-plan-playbooks/token-plan-playbook-coding/token-plan-playbook-mini-game.md)
- [文档驱动开发 · 一份文档换一个系统](../../raw/token-plan-user-guide/token-plan-playbooks/token-plan-playbook-coding/token-plan-playbook-doc-driven-dev.md)
- [AI 代码安全审计 · 定位到修复](../../raw/token-plan-user-guide/token-plan-playbooks/token-plan-playbook-coding/token-plan-playbook-code-security.md)
- [代码调研 · 摸清陌生项目架构](../../raw/token-plan-user-guide/token-plan-playbooks/token-plan-playbook-coding/token-plan-playbook-code-survey.md)
- [界面体检 · 截图挑毛病与定位报错](../../raw/token-plan-user-guide/token-plan-playbooks/token-plan-playbook-coding/token-plan-playbook-ui-review.md)
- [截图变代码 · 数据看板照结构还原](../../raw/token-plan-user-guide/token-plan-playbooks/token-plan-playbook-coding/token-plan-playbook-screenshot-to-code.md)
- [命令预检 · 执行前先过一道风险检查](../../raw/token-plan-user-guide/token-plan-playbooks/token-plan-playbook-coding/token-plan-playbook-cmd-guard.md)
- [提交信息 · 一上午的改动自动拆 commit](../../raw/token-plan-user-guide/token-plan-playbooks/token-plan-playbook-coding/token-plan-playbook-commit-writer.md)
- [自媒体 / 内容创作](../../raw/token-plan-user-guide/token-plan-playbooks/token-plan-playbook-content.md)
- [代码评审 · PR 合并前先过一遍 diff](../../raw/token-plan-user-guide/token-plan-playbooks/token-plan-playbook-coding/token-plan-playbook-code-review.md)
- [电影级空镜短片 · 一条提示词出 30 秒 1080P 素材](../../raw/token-plan-user-guide/token-plan-playbooks/token-plan-playbook-content/token-plan-playbook-cinematic-broll.md)
- [儿童趣味动物视频生成](../../raw/token-plan-user-guide/token-plan-playbooks/token-plan-playbook-content/token-plan-playbook-kids-animal-video.md)
- [个人 IP 头像 / 表情包](../../raw/token-plan-user-guide/token-plan-playbooks/token-plan-playbook-content/token-plan-playbook-ip-avatar-sticker.md)
- [短剧脚本 · 把干货稿改成能拍的分镜](../../raw/token-plan-user-guide/token-plan-playbooks/token-plan-playbook-content/token-plan-playbook-drama-script.md)
- [小红书封面图 / 文案一次出](../../raw/token-plan-user-guide/token-plan-playbooks/token-plan-playbook-content/token-plan-playbook-redbook-cover.md)
- [让人物动起来 · 图生视频精准控运动](../../raw/token-plan-user-guide/token-plan-playbooks/token-plan-playbook-content/token-plan-playbook-motion-control.md)
- [人物一致性换装组照 · 锁住这张脸，只换衣服和场景](../../raw/token-plan-user-guide/token-plan-playbooks/token-plan-playbook-content/token-plan-playbook-outfit-change.md)
- [睡前故事配音](../../raw/token-plan-user-guide/token-plan-playbooks/token-plan-playbook-content/token-plan-playbook-bedtime-story-tts.md)
- [商品图变展示视频 · 静图秒变主图短视频](../../raw/token-plan-user-guide/token-plan-playbooks/token-plan-playbook-content/token-plan-playbook-product-video.md)
- [网页提数 · 指定字段抓成表](../../raw/token-plan-user-guide/token-plan-playbooks/token-plan-playbook-data/token-plan-playbook-web-extract.md)
- [合同体检 · 挑出对我不利的条款](../../raw/token-plan-user-guide/token-plan-playbooks/token-plan-playbook-data/token-plan-playbook-contract-review.md)
- [票据 / 文档识别归档](../../raw/token-plan-user-guide/token-plan-playbooks/token-plan-playbook-data/token-plan-playbook-invoice-ocr.md)
- [跨境选品 · 识图定价](../../raw/token-plan-user-guide/token-plan-playbooks/token-plan-playbook-data/token-plan-playbook-cross-border.md)
- [长文 / 论文 / 合同秒读问答](../../raw/token-plan-user-guide/token-plan-playbooks/token-plan-playbook-data/token-plan-playbook-doc-qa.md)
- [个人知识库问答 · RAG 三段式](../../raw/token-plan-user-guide/token-plan-playbooks/token-plan-playbook-data/token-plan-playbook-knowledge-rag.md)
- [周报汇总 · 五封邮件汇成四列进度表](../../raw/token-plan-user-guide/token-plan-playbooks/token-plan-playbook-data/token-plan-playbook-weekly-report.md)
- [长图变数据 · 促销图抽字段 + 文案风险初筛](../../raw/token-plan-user-guide/token-plan-playbooks/token-plan-playbook-data/token-plan-playbook-poster-audit.md)
- [视频摘要 · 按时间线拆片段](../../raw/token-plan-user-guide/token-plan-playbooks/token-plan-playbook-data/token-plan-playbook-video-digest.md)
- [表格分析 · 脏数据出结论](../../raw/token-plan-user-guide/token-plan-playbooks/token-plan-playbook-data/token-plan-playbook-sheet-analysis.md)
- [品牌虚拟代言人 · 一张形象图出 15 秒口播成片](../../raw/token-plan-user-guide/token-plan-playbooks/token-plan-playbook-life/token-plan-playbook-brand-spokesperson.md)
- [老照片修复上色 / 证件照换装](../../raw/token-plan-user-guide/token-plan-playbooks/token-plan-playbook-life/token-plan-playbook-old-photo.md)
- [OpenClaw 个人任务管家](../../raw/token-plan-user-guide/token-plan-playbooks/token-plan-playbook-life/token-plan-playbook-openclaw-agent.md)
- [一句话规划周末出游 · 多步 Agent](../../raw/token-plan-user-guide/token-plan-playbooks/token-plan-playbook-life/token-plan-playbook-weekend-planner.md)
- [生活娱乐](../../raw/token-plan-user-guide/token-plan-playbooks/token-plan-playbook-life.md)
- [时光影像信 · 把想说的话做成会动、能听的一封信](../../raw/token-plan-user-guide/token-plan-playbooks/token-plan-playbook-life/token-plan-playbook-photo-letter.md)
- [求职职场](../../raw/token-plan-user-guide/token-plan-playbooks/token-plan-playbook-career.md)
- [简历诊断 · 按 JD 改写](../../raw/token-plan-user-guide/token-plan-playbooks/token-plan-playbook-career/token-plan-playbook-resume-doctor.md)
- [AI 面试教练 · 出题追问打分](../../raw/token-plan-user-guide/token-plan-playbooks/token-plan-playbook-career/token-plan-playbook-interview-coach.md)
- [居家安全 · 拍张照排查隐患](../../raw/token-plan-user-guide/token-plan-playbooks/token-plan-playbook-life/token-plan-playbook-home-hazard.md)
- [三维 CAD 建模 · 出 STEP/STL 文件](../../raw/token-plan-user-guide/token-plan-playbooks/token-plan-playbook-career/token-plan-playbook-cad-3d.md)
- [教育社群故事化群日报](../../raw/token-plan-user-guide/token-plan-playbooks/token-plan-playbook-career/token-plan-playbook-group-daily-report.md)
- [父母用药管家 · 服药 / 开药双提醒](../../raw/token-plan-user-guide/token-plan-playbooks/token-plan-playbook-life/token-plan-playbook-med-reminder.md)
- [交互式教育解题 · 一题变讲解网页](../../raw/token-plan-user-guide/token-plan-playbooks/token-plan-playbook-career/token-plan-playbook-edu-solver.md)
- [资料与数据处理](../../raw/token-plan-user-guide/token-plan-playbooks/token-plan-playbook-data.md)


