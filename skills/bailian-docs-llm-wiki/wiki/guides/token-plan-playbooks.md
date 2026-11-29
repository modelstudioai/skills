# token plan playbooks

`token plan playbooks` 是面向开发者的一系列可复用、经实测验证的 AI 应用模式集合，覆盖编码、内容创作、数据处理、生活娱乐、求职职场等场景。每个 playbook 均明确标注所依赖的模型、关键参数、输入输出结构及典型消耗特征，强调“模型只做推理，数据留在本地”和“提示词即契约”的工程实践原则。

## 支持的模型/功能

`token plan playbooks` 依托百炼平台多模态模型能力，按任务类型分层调用：

- **文本生成与推理**：`qwen3.7-plus`（通用强基线）、`qwen3.8-max`（深度思考/复杂逻辑/长上下文）、`qwen3.8-flash`（低延迟/高吞吐/结构化输出）；
- **视觉理解**：`qwen3.7-plus`（图文混合理解）、`qwen3.8-flash`（视频/截图解析）；
- **语音合成**：`qwen-audio-3.0-tts-plus`（需音色 ID）或 `cosyvoice-v3-flash`（系统音色）；
- **图像生成与编辑**：`wan2.7-image`（文生图、参考图编辑、一致性换装）；
- **视频生成**：`wan3.0-video`（首帧+文生视频）、`happyhorse-1.1-t2v`（文生视频）、`happyhorse-1.1-i2v`（图生视频）；
- **专业工具链**：`qwen3.8-max` 可生成 `cadquery` 脚本；`qwen3.7-plus` 可驱动 `web_search` 和 `code_interpreter` 实现多步 Agent 编排。

> **注意**：文档 16 与文档 31 均提及 `wan3.0-video`，但文档 16 明确要求 `--watermark false` 关闭水印，而文档 31 强调“首帧图若带‘AI 生成’水印，会原样带进视频”，二者对水印处理的要求一致，但文档 31 进一步指出图片和视频均需关水印才能确保成片无叠加——该细节在文档 16 中未显式强调，建议统一遵循 [文档 31](../../raw/token-plan-user-guide/token-plan-playbooks/token-plan-playbook-life/token-plan-playbook-brand-spokesperson.md) 的双重关水印实践。

## 关键参数

Playbooks 的效果高度依赖以下参数的显式声明与约束：

- **模型选择**：必须指定具体模型 ID（如 `qwen3.8-max`），不可泛写为“Qwen 系列”。不同模型在思考模式、上下文长度、输出稳定性上差异显著，例如合同体检必须用 `qwen3.8-max` 的深度思考能力，而命令预检则必须关闭思考（`enable_thinking: false`）以保障响应速度 [文档 47](../../raw/token-plan-user-guide/token-plan-playbooks/token-plan-playbook-coding/token-plan-playbook-cmd-guard.md)。
- **输入结构化**：强制要求 JSON 输出格式的 playbook（如提交信息、PR 评审、促销图审计）必须在指令中明确定义字段名、类型及取值范围（如 `severity` 仅限 `blocking/suggestion/nit`），避免模型自由发挥导致下游解析失败。
- **视觉任务分辨率**：截图/图片类任务（如界面体检、票据识别）应使用常规网页尺寸（如 1024×768），超大图显著增加 `image_tokens` 消耗且不提升有效信息量 [文档 6](../../raw/token-plan-user-guide/token-plan-playbooks/token-plan-playbook-coding/token-plan-playbook-ui-review.md)；视频任务需明确 `duration`、`resolution` 和 `ratio`（如 `duration 30 · resolution 1080P · ratio 16:9`）[文档 16](../../raw/token-plan-user-guide/token-plan-playbooks/token-plan-playbook-content/token-plan-playbook-cinematic-broll.md)。
- **安全边界声明**：涉及代码、合同、票据等敏感内容时，必须在提示词中写明脱敏要求（如“真实密钥、内网地址请替换成占位符”）或禁止行为（如“不要编造数据”、“不要根据记忆补齐”）[文档 4](../../raw/token-plan-user-guide/token-plan-playbooks/token-plan-playbook-coding/token-plan-playbook-code-security.md)。

## 使用方式

所有 playbooks 均遵循“指令即契约”的极简交互范式，核心步骤为：

1. **准备输入素材**：按 playbook 要求准备原始材料（如代码片段、截图 base64、PDF 文本、邮件原文），并完成必要脱敏；
2. **构造结构化指令**：将 playbook 提供的模板指令（含模型 ID、输出格式、硬性约束）与素材拼接，**严禁省略任何“必须”条款**（如“只输出 JSON”、“不要解释”、“不许编造数据”）；
3. **调用模型接口**：通过百炼 SDK 或 CLI 发送请求，关键参数需显式传递（如 `qwen3.8-flash` 必须设 `enable_thinking: false`）；
4. **消费结构化输出**：直接解析 JSON 或提取纯文本，用于自动化流程（如 `git commit`、`ffmpeg` 合成、本地 CAD 内核执行）。

典型链路示例：
- **代码安全审计**：将待审代码粘贴至指令，发给 `qwen3.8-max`，接收逐条漏洞报告与修复代码 [文档 4](../../raw/token-plan-user-guide/token-plan-playbooks/token-plan-playbook-coding/token-plan-playbook-code-security.md)；
- **小红书内容生产**：先用 `qwen3.7-plus` 生成文案，再将标题与描述传给 `wan2.7-image` 生成带文字渲染的封面图 [文档 14](../../raw/token-plan-user-guide/token-plan-playbooks/token-plan-playbook-content/token-plan-playbook-redbook-cover.md)；
- **RAG 知识库构建**：让 `qwen3.7-plus` 一次性产出完整 Python 脚本，包含查询改写、本地 TF-IDF 召回、精排作答三阶段，脚本在本地执行不耗 Credits [文档 27](../../raw/token-plan-user-guide/token-plan-playbooks/token-plan-playbook-data/token-plan-playbook-knowledge-rag.md)。

## 限制和注意事项

- **输入侧消耗主导**：视觉/视频类任务（截图、长图、视频）的 `image_tokens` 占输入消耗绝大部分，图片尺寸越大、视频时长越长，成本越高；文本类任务中，代码全量读入（如增量开发）的成本与代码库大小正相关 [文档 2](../../raw/token-plan-user-guide/token-plan-playbooks/token-plan-playbook-coding/token-plan-playbook-ai-coding-feature.md)。
- **模型能力边界**：`qwen3.8-flash` 不适合需要深度推理的任务（如合同组合风险分析），必须用 `qwen3.8-max`；`qwen-audio-3.0-tts-plus` 无内置音色，需先创建音色 ID，否则应改用 `cosyvoice-v3-flash` [文档 12](../../raw/token-plan-user-guide/token-plan-playbooks/token-plan-playbook-content/token-plan-playbook-bedtime-story-tts.md)。
- **隐私与合规**：真实密钥、客户数据、内网地址等敏感信息**绝不可直接上传**，必须脱敏后提交；人物换装、老照片修复等涉及真人影像的玩法，必须获得本人授权 [文档 19](../../raw/token-plan-user-guide/token-plan-playbooks/token-plan-playbook-content/token-plan-playbook-outfit-change.md)。
- **输出可靠性**：模型输出需人工核验，尤其在医疗、金融、法律等高风险领域。例如用药管家强调“本工具仅做时间提醒，不提供任何用药建议” [文档 36](../../raw/token-plan-user-guide/token-plan-playbooks/token-plan-playbook-life/token-plan-playbook-med-reminder.md)，合同体检要求“不确定的地方明确写‘不确定’” [文档 23](../../raw/token-plan-user-guide/token-plan-playbooks/token-plan-playbook-data/token-plan-playbook-contract-review.md)。
- **工程实践陷阱**：避免“一次塞入过多内容”（如把整个仓库代码喂给模型），应采用分层策略（如代码调研的“骨架→全文”两轮法）[文档 5](../../raw/token-plan-user-guide/token-plan-playbooks/token-plan-playbook-coding/token-plan-playbook-code-survey.md)；图生视频控运动时，“主体锁定”必须写在提示词最前，否则易被后续描述冲淡 [文档 19](../../raw/token-plan-user-guide/token-plan-playbooks/token-plan-playbook-content/token-plan-playbook-outfit-change.md)。

## 来源文档

- [AI Coding / 开发](../../raw/token-plan-user-guide/token-plan-playbooks/token-plan-playbook-coding.md)
- [AI Coding · 给现有系统加功能](../../raw/token-plan-user-guide/token-plan-playbooks/token-plan-playbook-coding/token-plan-playbook-ai-coding-feature.md)
- [Qoder 搭个人小工具](../../raw/token-plan-user-guide/token-plan-playbooks/token-plan-playbook-coding/token-plan-playbook-qoder-tool.md)
- [AI 代码安全审计 · 定位到修复](../../raw/token-plan-user-guide/token-plan-playbooks/token-plan-playbook-coding/token-plan-playbook-code-security.md)
- [代码调研 · 摸清陌生项目架构](../../raw/token-plan-user-guide/token-plan-playbooks/token-plan-playbook-coding/token-plan-playbook-code-survey.md)
- [界面体检 · 截图挑毛病与定位报错](../../raw/token-plan-user-guide/token-plan-playbooks/token-plan-playbook-coding/token-plan-playbook-ui-review.md)
- [截图变代码 · 数据看板照结构还原](../../raw/token-plan-user-guide/token-plan-playbooks/token-plan-playbook-coding/token-plan-playbook-screenshot-to-code.md)
- [一句话生成可玩小游戏](../../raw/token-plan-user-guide/token-plan-playbooks/token-plan-playbook-coding/token-plan-playbook-mini-game.md)
- [提交信息 · 一上午的改动自动拆 commit](../../raw/token-plan-user-guide/token-plan-playbooks/token-plan-playbook-coding/token-plan-playbook-commit-writer.md)
- [代码评审 · PR 合并前先过一遍 diff](../../raw/token-plan-user-guide/token-plan-playbooks/token-plan-playbook-coding/token-plan-playbook-code-review.md)
- [自媒体 / 内容创作](../../raw/token-plan-user-guide/token-plan-playbooks/token-plan-playbook-content.md)
- [睡前故事配音](../../raw/token-plan-user-guide/token-plan-playbooks/token-plan-playbook-content/token-plan-playbook-bedtime-story-tts.md)
- [个人 IP 头像 / 表情包](../../raw/token-plan-user-guide/token-plan-playbooks/token-plan-playbook-content/token-plan-playbook-ip-avatar-sticker.md)
- [小红书封面图 / 文案一次出](../../raw/token-plan-user-guide/token-plan-playbooks/token-plan-playbook-content/token-plan-playbook-redbook-cover.md)
- [短剧脚本 · 把干货稿改成能拍的分镜](../../raw/token-plan-user-guide/token-plan-playbooks/token-plan-playbook-content/token-plan-playbook-drama-script.md)
- [电影级空镜短片 · 一条提示词出 30 秒 1080P 素材](../../raw/token-plan-user-guide/token-plan-playbooks/token-plan-playbook-content/token-plan-playbook-cinematic-broll.md)
- [商品图变展示视频 · 静图秒变主图短视频](../../raw/token-plan-user-guide/token-plan-playbooks/token-plan-playbook-content/token-plan-playbook-product-video.md)
- [让人物动起来 · 图生视频精准控运动](../../raw/token-plan-user-guide/token-plan-playbooks/token-plan-playbook-content/token-plan-playbook-motion-control.md)
- [人物一致性换装组照 · 锁住这张脸，只换衣服和场景](../../raw/token-plan-user-guide/token-plan-playbooks/token-plan-playbook-content/token-plan-playbook-outfit-change.md)
- [资料与数据处理](../../raw/token-plan-user-guide/token-plan-playbooks/token-plan-playbook-data.md)
- [表格分析 · 脏数据出结论](../../raw/token-plan-user-guide/token-plan-playbooks/token-plan-playbook-data/token-plan-playbook-sheet-analysis.md)
- [儿童趣味动物视频生成](../../raw/token-plan-user-guide/token-plan-playbooks/token-plan-playbook-content/token-plan-playbook-kids-animal-video.md)
- [合同体检 · 挑出对我不利的条款](../../raw/token-plan-user-guide/token-plan-playbooks/token-plan-playbook-data/token-plan-playbook-contract-review.md)
- [网页提数 · 指定字段抓成表](../../raw/token-plan-user-guide/token-plan-playbooks/token-plan-playbook-data/token-plan-playbook-web-extract.md)
- [跨境选品 · 识图定价](../../raw/token-plan-user-guide/token-plan-playbooks/token-plan-playbook-data/token-plan-playbook-cross-border.md)
- [票据 / 文档识别归档](../../raw/token-plan-user-guide/token-plan-playbooks/token-plan-playbook-data/token-plan-playbook-invoice-ocr.md)
- [个人知识库问答 · RAG 三段式](../../raw/token-plan-user-guide/token-plan-playbooks/token-plan-playbook-data/token-plan-playbook-knowledge-rag.md)
- [周报汇总 · 五封邮件汇成四列进度表](../../raw/token-plan-user-guide/token-plan-playbooks/token-plan-playbook-data/token-plan-playbook-weekly-report.md)
- [长文 / 论文 / 合同秒读问答](../../raw/token-plan-user-guide/token-plan-playbooks/token-plan-playbook-data/token-plan-playbook-doc-qa.md)
- [视频摘要 · 按时间线拆片段](../../raw/token-plan-user-guide/token-plan-playbooks/token-plan-playbook-data/token-plan-playbook-video-digest.md)
- [品牌虚拟代言人 · 一张形象图出 15 秒口播成片](../../raw/token-plan-user-guide/token-plan-playbooks/token-plan-playbook-life/token-plan-playbook-brand-spokesperson.md)
- [生活娱乐](../../raw/token-plan-user-guide/token-plan-playbooks/token-plan-playbook-life.md)
- [长图变数据 · 促销图抽字段 + 文案风险初筛](../../raw/token-plan-user-guide/token-plan-playbooks/token-plan-playbook-data/token-plan-playbook-poster-audit.md)
- [老照片修复上色 / 证件照换装](../../raw/token-plan-user-guide/token-plan-playbooks/token-plan-playbook-life/token-plan-playbook-old-photo.md)
- [OpenClaw 个人任务管家](../../raw/token-plan-user-guide/token-plan-playbooks/token-plan-playbook-life/token-plan-playbook-openclaw-agent.md)
- [父母用药管家 · 服药 / 开药双提醒](../../raw/token-plan-user-guide/token-plan-playbooks/token-plan-playbook-life/token-plan-playbook-med-reminder.md)
- [居家安全 · 拍张照排查隐患](../../raw/token-plan-user-guide/token-plan-playbooks/token-plan-playbook-life/token-plan-playbook-home-hazard.md)
- [时光影像信 · 把想说的话做成会动、能听的一封信](../../raw/token-plan-user-guide/token-plan-playbooks/token-plan-playbook-life/token-plan-playbook-photo-letter.md)
- [求职职场](../../raw/token-plan-user-guide/token-plan-playbooks/token-plan-playbook-career.md)
- [简历诊断 · 按 JD 改写](../../raw/token-plan-user-guide/token-plan-playbooks/token-plan-playbook-career/token-plan-playbook-resume-doctor.md)
- [AI 面试教练 · 出题追问打分](../../raw/token-plan-user-guide/token-plan-playbooks/token-plan-playbook-career/token-plan-playbook-interview-coach.md)
- [三维 CAD 建模 · 出 STEP/STL 文件](../../raw/token-plan-user-guide/token-plan-playbooks/token-plan-playbook-career/token-plan-playbook-cad-3d.md)
- [教育社群故事化群日报](../../raw/token-plan-user-guide/token-plan-playbooks/token-plan-playbook-career/token-plan-playbook-group-daily-report.md)
- [交互式教育解题 · 一题变讲解网页](../../raw/token-plan-user-guide/token-plan-playbooks/token-plan-playbook-career/token-plan-playbook-edu-solver.md)
- [一句话规划周末出游 · 多步 Agent](../../raw/token-plan-user-guide/token-plan-playbooks/token-plan-playbook-life/token-plan-playbook-weekend-planner.md)
- [文档驱动开发 · 一份文档换一个系统](../../raw/token-plan-user-guide/token-plan-playbooks/token-plan-playbook-coding/token-plan-playbook-doc-driven-dev.md)
- [命令预检 · 执行前先过一道风险检查](../../raw/token-plan-user-guide/token-plan-playbooks/token-plan-playbook-coding/token-plan-playbook-cmd-guard.md)


