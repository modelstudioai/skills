# token plan playbook overview root

Token Plan 是百炼平台提供的一套基于订阅制的 AI 应用开发解决方案，旨在通过标准化的 API Key 和 Base URL 配置，简化多模态模型（文本、图像、视频、语音）的调用流程。该方案覆盖了从代码生成、内容创作到数据处理的全场景玩法，开发者可通过统一的接口入口获取实测提示词与产出示例，快速构建 AI 应用原型或生产级功能。

## 核心功能与适用场景

Token Plan 将应用场景划分为五大核心类别及一个专项视频玩法组，每个类别下包含多个经过实测验证的具体玩法（Playbook）。

### 1. AI Coding / 开发
针对软件开发全流程，提供从架构调研、增量开发到安全审计的支持。
*   **典型玩法**：包括“合规闸门”（视觉比对找违规）、“AI Coding · 给现有系统加功能”（增量开发不动老逻辑）、“代码调研”（两轮法读懂大型仓库）以及“命令预检”（执行前风险检查）。
*   **参考文档**：[AI Coding / 开发](../../raw/token-plan-user-guide/token-plan-playbook-overview-root/token-plan-playbook-coding.md)

### 2. 自媒体 / 内容创作
覆盖图文、视频、音频的多模态内容生成，强调角色一致性与音画同步。
*   **典型玩法**：如“电影级空镜短片”（一次生成 30s 带配乐素材）、“人物一致性换装组照”（锁脸换衣）、“商品图变展示视频”（静图转动态光影）。
*   **参考文档**：[自媒体 / 内容创作](../../raw/token-plan-user-guide/token-plan-playbook-overview-root/token-plan-playbook-content.md)

### 3. 资料与数据处理
利用长上下文和多模态理解能力，进行非结构化数据的抽取、分析与归档。
*   **典型玩法**：包括“合同体检”（挑出组合型风险条款）、“网页提数”（指定字段抓成表）、“产线质检”（视频逐件判定缺陷）以及“异构任务台账”（单入口处理混合任务）。
*   **参考文档**：[资料与数据处理](../../raw/token-plan-user-guide/token-plan-playbook-overview-root/token-plan-playbook-data.md)

### 4. 生活娱乐 & 求职职场
面向个人用户的高频实用场景，如出游规划、照片修复、简历诊断等。
*   **典型玩法**：“一句话规划周末出游”（多步 Agent 编排）、“简历诊断 · 按 JD 改写”、“父母用药管家”（生成单文件 HTML 应用）。

### 5. HappyWan 视频专项
独立于通用视频生成的专项玩法，主打长时长直出与时段编辑。
*   **典型玩法**：“45s 一次性直出”（四季短片连转场带配乐）、“时段换画风”（保留运镜只改风格）。
*   **参考文档**：[HappyWan 玩法](../../raw/token-plan-user-guide/token-plan-playbook-overview-root/token-plan-playbook-happywan.md)

## 关键参数与使用方式

所有 Token Plan 玩法均遵循统一的接入规范，开发者需正确配置环境变量以区分普通 API 调用。

### 1. 接入配置
必须使用 Token Plan 专属的 Base URL 和以 `sk-sp-` 开头的 API Key。
```bash
export BASE_URL="https://token-plan.cn-beijing.maas.aliyuncs.com"
export API_KEY="sk-sp-xxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxx"
```
> **注意**：部分 CLI 工具（如 `bl`）也支持显式传入 `--base-url` 和 `--api-key`，建议不要依赖默认 Profile，以确保请求路由至 Token Plan 服务。

### 2. 常用模型与参数策略
不同场景推荐使用的模型及关键参数如下：

| 场景 | 推荐模型 | 关键参数/技巧 |
| :--- | :--- | :--- |
| **复杂推理/编码** | `qwen3.8-max`, `qwen4-max` | 开启深度思考；对于代码评审，可对比开/关思考模式的差异。 |
| **快速响应/预检** | `qwen3.8-flash` | **关闭思考模式** (`enable_thinking: false`)，适用于命令预检、提交信息生成等对延迟敏感的任务。 |
| **视觉理解/OCR** | `qwen3.7-plus`, `qwen3.8-flash` | 图片/视频输入会转化为 tokens 计入输入侧消耗；大尺寸图片消耗更高。 |
| **文生视频** | `happywan`, `wan3.0-video` | 使用 `--async` 异步提交并轮询；设置 `watermark false` 去除水印；`duration` 控制时长。 |
| **智能路由** | `model=auto` | Token Plan 个人版特有，自动匹配底层能力，适合处理异构小任务（翻译、验算、看图等）。 |

### 3. 视频生成特殊说明
*   **HappyWan 45s 直出**：单次调用最长支持 45 秒，需将时间轴直接写入提示词，原生生成配乐与环境音。
*   **HappyWan 时段编辑**：使用 `reference_task_type=edit`，传入参考视频，仅修改指定时间窗的画风，运镜与动作保留。成片可能比源片短约 0.1–0.2 秒（帧格对齐导致）。
*   **Wan3.0/Wan2.7**：支持首帧图（first_frame）驱动，确保画面主体一致性；建议分辨率 1080P，比例 16:9。

## 限制与注意事项

### 1. 成本与计量
*   **Credits 消耗**：实际效果与 Credits 消耗以控制台“用量详情”为准。视频生成、长上下文读取、高分辨率图像处理通常消耗较高。
*   **多轮对话成本**：在 Qoder 等工具中进行“出码 → 自审修复”的两轮循环时，第二轮需回读全部代码，输入 Token 量显著增加，成本高于单轮。
*   **语音合成**：`qwen-audio-3.0-tts-plus` 按字符数计量，与文本模型的 Tokens 口径不同。

### 2. 数据边界与安全
*   **隐私保护**：代码或文档进入上下文意味着发送至服务端。涉及真实密钥、内网地址、客户隐私数据时，务必替换为占位符后再提交。
*   **合规性**：AI 生成的内容仅供参考，不构成法律、医疗或投资建议。例如在“合同体检”中，模型识别的风险需人工复核；在“用药管家”中，日期计算由确定性 JS 完成，而非大模型估算，以确保准确性。

### 3. 技术局限
*   **视频编辑精度**：HappyWan 的视频编辑模式输出时长可能与源片存在微小偏差（如短 0.14 秒），这是该模式的固有行为。
*   **文字渲染**：虽然 `wan2.7-image` 支持将标题渲染进画面，但复杂排版或特定字体仍可能出现乱码或变形，建议后期叠加或使用留白设计。
*   **幻觉风险**：在“网页提数”或“事实查证”场景中，若未启用 `web_extractor` 或未明确要求“找不到则写页面未提供”，模型可能凭记忆补全错误信息。

> **注意**：不同文档中提到的模型版本（如 `qwen3.7-max` vs `qwen3.8-max`）可能存在迭代更新，请以当前控制台支持的模型列表为准。部分旧玩法可能基于早期模型测试，新模型可能在相同提示词下产生更优结果或不同的 Token 消耗结构。

## 来源文档

- [玩法攻略](../../raw/token-plan-user-guide/token-plan-playbook-overview-root.md) · [官网](https://help.aliyun.com/zh/model-studio/token-plan-playbook-overview-root)
- [玩法概览](../../raw/token-plan-user-guide/token-plan-playbook-overview-root/token-plan-playbook-overview.md) · [官网](https://help.aliyun.com/zh/model-studio/token-plan-playbook-overview)
- [HappyWan 玩法](../../raw/token-plan-user-guide/token-plan-playbook-overview-root/token-plan-playbook-happywan.md) · [官网](https://help.aliyun.com/zh/model-studio/token-plan-playbook-happywan)
- [45s 一次性直出 · 四季短片连转场带配乐一次出](../../raw/_short/token-plan-playbook-happywan-45s-32b00ab79c61c4ca.md) · [官网](https://help.aliyun.com/zh/model-studio/token-plan-playbook-happywan-45s)
- [时段换画风 · 不重生成，运镜照旧](../../raw/_short/token-plan-playbook-happywan-style-edit-c4534c663d5cf385.md) · [官网](https://help.aliyun.com/zh/model-studio/token-plan-playbook-happywan-style-edit)
- [合规闸门 · 改前改后各截一张图](../../raw/_short/token-plan-playbook-compliance-gate-8536197a9114aeab.md) · [官网](https://help.aliyun.com/zh/model-studio/token-plan-playbook-compliance-gate)
- [AI Coding / 开发](../../raw/token-plan-user-guide/token-plan-playbook-overview-root/token-plan-playbook-coding.md) · [官网](https://help.aliyun.com/zh/model-studio/token-plan-playbook-coding)
- [Qoder 搭个人小工具](../../raw/token-plan-user-guide/token-plan-playbook-overview-root/token-plan-playbook-coding/token-plan-playbook-qoder-tool.md) · [官网](https://help.aliyun.com/zh/model-studio/token-plan-playbook-qoder-tool)
- [AI Coding · 给现有系统加功能](../../raw/_short/token-plan-playbook-ai-coding-feature-e154a3b75b51dad5.md) · [官网](https://help.aliyun.com/zh/model-studio/token-plan-playbook-ai-coding-feature)
- [一句话生成可玩小游戏](../../raw/token-plan-user-guide/token-plan-playbook-overview-root/token-plan-playbook-coding/token-plan-playbook-mini-game.md) · [官网](https://help.aliyun.com/zh/model-studio/token-plan-playbook-mini-game)
- [文档驱动开发 · 一份文档换一个系统](../../raw/_short/token-plan-playbook-doc-driven-dev-8f2d9ecd95fc1526.md) · [官网](https://help.aliyun.com/zh/model-studio/token-plan-playbook-doc-driven-dev)
- [代码调研 · 摸清陌生项目架构](../../raw/_short/token-plan-playbook-code-survey-2822382016630c3c.md) · [官网](https://help.aliyun.com/zh/model-studio/token-plan-playbook-code-survey)
- [界面体检 · 截图挑毛病与定位报错](../../raw/token-plan-user-guide/token-plan-playbook-overview-root/token-plan-playbook-coding/token-plan-playbook-ui-review.md) · [官网](https://help.aliyun.com/zh/model-studio/token-plan-playbook-ui-review)
- [截图变代码 · 数据看板照结构还原](../../raw/_short/token-plan-playbook-screenshot-to-code-7ba30651d1162fcc.md) · [官网](https://help.aliyun.com/zh/model-studio/token-plan-playbook-screenshot-to-code)
- [提交信息 · 一上午的改动自动拆 commit](../../raw/_short/token-plan-playbook-commit-writer-94e9697f7fd63dec.md) · [官网](https://help.aliyun.com/zh/model-studio/token-plan-playbook-commit-writer)
- [代码评审 · PR 合并前先过一遍 diff](../../raw/_short/token-plan-playbook-code-review-6207a5946b902e22.md) · [官网](https://help.aliyun.com/zh/model-studio/token-plan-playbook-code-review)
- [自媒体 / 内容创作](../../raw/token-plan-user-guide/token-plan-playbook-overview-root/token-plan-playbook-content.md) · [官网](https://help.aliyun.com/zh/model-studio/token-plan-playbook-content)
- [电影级空镜短片 · 一条提示词出 30 秒 1080P 素材](../../raw/_short/token-plan-playbook-cinematic-broll-c43be96de389e198.md) · [官网](https://help.aliyun.com/zh/model-studio/token-plan-playbook-cinematic-broll)
- [儿童趣味动物视频生成](../../raw/_short/token-plan-playbook-kids-animal-video-967074b83405e018.md) · [官网](https://help.aliyun.com/zh/model-studio/token-plan-playbook-kids-animal-video)
- [睡前故事配音](../../raw/_short/token-plan-playbook-bedtime-story-tts-1cff107f4ff37a83.md) · [官网](https://help.aliyun.com/zh/model-studio/token-plan-playbook-bedtime-story-tts)
- [个人 IP 头像 / 表情包](../../raw/_short/token-plan-playbook-ip-avatar-sticker-bbdec5f462619dd0.md) · [官网](https://help.aliyun.com/zh/model-studio/token-plan-playbook-ip-avatar-sticker)
- [AI 代码安全审计 · 定位到修复](../../raw/_short/token-plan-playbook-code-security-708e324d98d8a749.md) · [官网](https://help.aliyun.com/zh/model-studio/token-plan-playbook-code-security)
- [小红书封面图 / 文案一次出](../../raw/_short/token-plan-playbook-redbook-cover-ccd936ef7e545cbb.md) · [官网](https://help.aliyun.com/zh/model-studio/token-plan-playbook-redbook-cover)
- [短剧脚本 · 把干货稿改成能拍的分镜](../../raw/_short/token-plan-playbook-drama-script-32b767e255cc1c6a.md) · [官网](https://help.aliyun.com/zh/model-studio/token-plan-playbook-drama-script)
- [商品图变展示视频 · 静图秒变主图短视频](../../raw/_short/token-plan-playbook-product-video-c4f20a17c5e5038f.md) · [官网](https://help.aliyun.com/zh/model-studio/token-plan-playbook-product-video)
- [让人物动起来 · 图生视频精准控运动](../../raw/_short/token-plan-playbook-motion-control-2a1315caacc167b5.md) · [官网](https://help.aliyun.com/zh/model-studio/token-plan-playbook-motion-control)
- [人物一致性换装组照 · 锁住这张脸，只换衣服和场景](../../raw/_short/token-plan-playbook-outfit-change-6fe25554acf7440f.md) · [官网](https://help.aliyun.com/zh/model-studio/token-plan-playbook-outfit-change)
- [资料与数据处理](../../raw/token-plan-user-guide/token-plan-playbook-overview-root/token-plan-playbook-data.md) · [官网](https://help.aliyun.com/zh/model-studio/token-plan-playbook-data)
- [产线质检 · 视频看一遍逐件判定](../../raw/_short/token-plan-playbook-production-line-qc-a20f438fb3424ba4.md) · [官网](https://help.aliyun.com/zh/model-studio/token-plan-playbook-production-line-qc)
- [命令预检 · 执行前先过一道风险检查](../../raw/token-plan-user-guide/token-plan-playbook-overview-root/token-plan-playbook-coding/token-plan-playbook-cmd-guard.md) · [官网](https://help.aliyun.com/zh/model-studio/token-plan-playbook-cmd-guard)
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
- [异构任务台账 · 一个入口全收](../../raw/_short/token-plan-playbook-auto-mixed-tasks-913c741511d3e70d.md) · [官网](https://help.aliyun.com/zh/model-studio/token-plan-playbook-auto-mixed-tasks)
- [截图查证 · 看图联网下结论一次跑完](../../raw/_short/token-plan-playbook-auto-screenshot-verify-d026802c12615d37.md) · [官网](https://help.aliyun.com/zh/model-studio/token-plan-playbook-auto-screenshot-verify)
- [品牌虚拟代言人 · 一张形象图出 15 秒口播成片](../../raw/_short/token-plan-playbook-brand-spokesperson-5e3affba92899eba.md) · [官网](https://help.aliyun.com/zh/model-studio/token-plan-playbook-brand-spokesperson)
- [一句话规划周末出游 · 多步 Agent](../../raw/_short/token-plan-playbook-weekend-planner-d325843fb938098a.md) · [官网](https://help.aliyun.com/zh/model-studio/token-plan-playbook-weekend-planner)
- [父母用药管家 · 服药 / 开药双提醒](../../raw/token-plan-user-guide/token-plan-playbook-overview-root/token-plan-playbook-life/token-plan-playbook-med-reminder.md) · [官网](https://help.aliyun.com/zh/model-studio/token-plan-playbook-med-reminder)
- [求职职场](../../raw/token-plan-user-guide/token-plan-playbook-overview-root/token-plan-playbook-career.md) · [官网](https://help.aliyun.com/zh/model-studio/token-plan-playbook-career)
- [简历诊断 · 按 JD 改写](../../raw/_short/token-plan-playbook-resume-doctor-b470a9b687423f13.md) · [官网](https://help.aliyun.com/zh/model-studio/token-plan-playbook-resume-doctor)
- [AI 面试教练 · 出题追问打分](../../raw/_short/token-plan-playbook-interview-coach-55ec312f60d5cb25.md) · [官网](https://help.aliyun.com/zh/model-studio/token-plan-playbook-interview-coach)
- [三维 CAD 建模 · 出 STEP/STL 文件](../../raw/token-plan-user-guide/token-plan-playbook-overview-root/token-plan-playbook-career/token-plan-playbook-cad-3d.md) · [官网](https://help.aliyun.com/zh/model-studio/token-plan-playbook-cad-3d)
- [教育社群故事化群日报](../../raw/_short/token-plan-playbook-group-daily-report-2a0de664d878af72.md) · [官网](https://help.aliyun.com/zh/model-studio/token-plan-playbook-group-daily-report)
- [交互式教育解题 · 一题变讲解网页](../../raw/token-plan-user-guide/token-plan-playbook-overview-root/token-plan-playbook-career/token-plan-playbook-edu-solver.md) · [官网](https://help.aliyun.com/zh/model-studio/token-plan-playbook-edu-solver)
- [时光影像信 · 把想说的话做成会动、能听的一封信](../../raw/token-plan-user-guide/token-plan-playbook-overview-root/token-plan-playbook-life/token-plan-playbook-photo-letter.md) · [官网](https://help.aliyun.com/zh/model-studio/token-plan-playbook-photo-letter)
- [居家安全 · 拍张照排查隐患](../../raw/token-plan-user-guide/token-plan-playbook-overview-root/token-plan-playbook-life/token-plan-playbook-home-hazard.md) · [官网](https://help.aliyun.com/zh/model-studio/token-plan-playbook-home-hazard)
- [表格分析 · 脏数据出结论](../../raw/_short/token-plan-playbook-sheet-analysis-469d63b26deef69d.md) · [官网](https://help.aliyun.com/zh/model-studio/token-plan-playbook-sheet-analysis)
- [老照片修复上色 / 证件照换装](../../raw/token-plan-user-guide/token-plan-playbook-overview-root/token-plan-playbook-life/token-plan-playbook-old-photo.md) · [官网](https://help.aliyun.com/zh/model-studio/token-plan-playbook-old-photo)
- [OpenClaw 个人任务管家](../../raw/_short/token-plan-playbook-openclaw-agent-9d910d09586aa9a6.md) · [官网](https://help.aliyun.com/zh/model-studio/token-plan-playbook-openclaw-agent)


