# token plan playbook overview root

Token Plan 玩法攻略是百炼平台面向订阅用户提供的实测场景集合，覆盖 AI Coding、内容创作、资料与数据处理、生活娱乐、求职职场五大类共 40+ 个可复制的玩法。每个玩法给出完整的提示词模板、调用链（模型 + 工具组合）与实测产出，开发者可直接复用提示词接入自己的流程。本页汇总各玩法涉及的模型、关键参数与通用注意事项，具体操作步骤请进入对应玩法文档。

## 订阅入口与玩法分类

订阅分两种形态，购买后获取 API Key：

| 版本 | 计费方式 | Key 获取 |
| --- | --- | --- |
| 个人版 | 按套餐订阅 | 购买后直接获取 API Key |
| 团队版 | 按坐席订阅 | 管理员分配席位后成员获取 API Key |

五大分类及代表玩法见 [玩法概览](../../raw/token-plan-user-guide/token-plan-playbook-overview-root/token-plan-playbook-overview.md)：

- **AI Coding / 开发**：增量加功能、文档驱动开发、代码调研、安全审计、代码评审、命令预检、commit 拆分、截图变代码、界面体检、合规闸门等 12 篇，详见 [AI Coding / 开发](../../raw/token-plan-user-guide/token-plan-playbook-overview-root/token-plan-playbook-coding.md)。
- **自媒体 / 内容创作**：文生视频空镜、儿童动画、TTS 配音、IP 头像/表情包、小红书封面、短剧脚本、商品展示视频、运动控制、换装组照，共 9 篇。
- **资料与数据处理**：产线质检、`model=auto` 异构任务、表格分析、网页提数、合同体检、票据 OCR、跨境选品、长文问答、RAG 知识库、周报汇总、长图抽字段、视频摘要，共 12 篇。
- **生活娱乐**：截图查证、虚拟代言人、老照片修复、OpenClaw 任务管家、出游规划、用药管家、居家隐患排查、时光影像信，共 8 篇。
- **求职职场**：简历诊断、面试教练、CAD 建模、群日报、交互式解题，共 5 篇。

## 支持的模型与能力矩阵

各玩法使用的模型按模态归类如下（模型 ID 以玩法文档为准）：

| 模态 | 模型 | 典型用途 |
| --- | --- | --- |
| 文本生成（深度推理） | `qwen3.8-max`、`qwen3.7-max` | 文档驱动开发、合同体检、短剧脚本、安全审计、Agent 编排 |
| 文本生成（均衡） | `qwen3.7-plus` | 视觉理解、长文问答、RAG、文案生成、多步 Agent |
| 文本生成（快速） | `qwen3.8-flash` | 命令预检、commit 拆分、代码评审、周报汇总、长图/视频理解 |
| 视觉判定 | `qwen4-max` | 产线质检视频逐件比对、合规闸门像素级审查 |
| 智能路由 | `auto`（个人版） | 按请求内容自动匹配底层能力，支持文本/图片/联网混合任务 |
| 图像生成/编辑 | `wan2.7-image` | 文生图、参考图编辑（换装、修复、表情包） |
| 文生视频 | `wan3.0-video`、`happyhorse-1.1-t2v` | 30s/1080P 长镜头（原生音画同步）、5s/720P 短片 |
| 图生视频 | `happyhorse-1.1-i2v` | 商品展示、人物走位、分镜动画 |
| 语音合成 | `qwen-audio-3.0-tts-plus`、`cosyvoice-v3-flash` | 故事配音、影像信朗读 |

`auto` 入口的实测结果（20 个异构任务全部完成、15 项标准答案程序化复核全对）见 [异构任务台账 · 一个入口全收](../../raw/_short/token-plan-playbook-auto-mixed-tasks-913c741511d3e70d.md)。

## 关键参数与接入配置

### Base URL 与 API Key

Token Plan 使用独立的 Base URL，Key 以 `sk-sp-` 开头，必须配套使用：

```bash
export BASE_URL="https://token-plan.cn-beijing.maas.aliyuncs.com"
export API_KEY="sk-sp-xxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxx"
```

完整示例见 [电影级空镜短片 · 一条提示词出 30 秒 1080P 素材](../../raw/_short/token-plan-playbook-cinematic-broll-c43be96de389e198.md)。

### 思考模式开关

`qwen3.8-flash` 默认开启思考。高频、低延迟场景建议显式关闭：

```json
{
  "model": "qwen3.8-flash",
  "messages": [{"role": "user", "content": "……"}],
  "enable_thinking": false
}
```

- OpenAI 兼容模式下 `enable_thinking` 放在请求体顶层。
- 关思考适合命令预检、commit 拆分、批量字段抽取等秒级预筛；开思考用于合并前评审、周报风险挖掘等需要推理深度的场景。对比实测见 [代码评审 · PR 合并前先过一遍 diff](../../raw/_short/token-plan-playbook-code-review-6207a5946b902e22.md)。

### 工具与异步任务

- **Responses API 内置工具**：`web_search`（联网搜索）、`web_extractor`（网页正文抓取）、`code_interpreter`（代码执行）。模型可在一次调用内自主编排多步，如 [一句话规划周末出游 · 多步 Agent](../../raw/_short/token-plan-playbook-weekend-planner-d325843fb938098a.md) 中 `web_search`×2 → `code_interpreter`×1 的轨迹。
- **视频生成异步接口**：长时长高分辨率任务（如 30s/1080P）生成时间在十分钟量级，用 `--async` 先取 `task_id` 再手动轮询，避免客户端超时；`--watermark false` 关闭右下角"AI 生成"水印。
- **结构化输出**：多数工程类玩法要求固定字段 JSON（命令预检 5 字段、代码评审 verdict/issues/not_issues、长图抽字段等），便于直接接入自动化流水线。

## 使用方式与提示词模式

从各玩法中可提炼出几种通用模式：

1. **两轮循环**：出码 → 自审修复（Qoder 小工具）；骨架 → 点名文件补全文（代码调研，首轮输入仅为原码 10%）。大仓库不要一次塞全量代码。
2. **数据留本地**：只发表头 + 样本让模型写清洗/分析脚本，整份数据不上传，见 [表格分析 · 脏数据出结论](../../raw/_short/token-plan-playbook-sheet-analysis-469d63b26deef69d.md)。RAG 同理：LLM 只做查询改写与精排，召回用本地 numpy 实现。
3. **约束写死**：身份锁定放提示词第一句（换装一致性）；运动写成位移百分比 + 时间轴（图生视频）；"数字只能来自原稿"（短剧脚本）；"找不到就写页面未提供"（网页提数）。
4. **确定性计算交给代码**：日期、库存、预算等由 JS/Python 精确计算，模型只负责生成程序，不让 LLM 直接算关键数值（用药管家、出游预算）。
5. **抓取优于搜索**：需要精确字段时用 `web_extractor` 取正文全文，`web_search` 容易拿摘要拼答案、凭记忆补字段。

## 限制和注意事项

- **消耗口径**：图片/视频转成 tokens 计入输入侧，尺寸越大、时长越长消耗越高；参考图编辑比纯文生图贵；视频生成消耗显著高于文本，且异步任务完成后统一结算。语音合成按字符数计量，与 tokens 口径不同。首次试跑用短时长低分辨率（5s/720P），在控制台"用量详情"确认单次消耗后再加量。
- **联网搜索计费**：`web_search` 按成功调用次数单独抵扣，实时信息（价格、政策、天气）以实际联网结果为准并需人工核对。
- **数据安全**：代码、合同、票据进上下文即发送到服务端。真实密钥、内网地址、客户数据先替换为占位符再提交；保留结构不影响模型识别问题。
- **音色前置条件**：`qwen-audio-3.0-tts-plus` 无内置系统音色，需先通过音色克隆/设计接口创建音色 ID；想直接用系统音色改用 `cosyvoice-v3-flash`。
- **生成稳定性**：图生视频的运动控制同提示词多次结果有差异，验收看相对参照物的真实位移；商品视频锁定主体只让光影动最稳；带文字/logo 的包装可能被改乱，建议后期贴回真实标签。
- **合规边界**：真人照片换装须获本人同意；居家排查、用药提醒等玩法不替代专业检测与医嘱；所有玩法产出均为 AI 生成，不构成效果承诺。

> **注意**：[玩法攻略](../../raw/token-plan-user-guide/token-plan-playbook-overview-root.md) 根页面本身仅为导航壳，实际分类与订阅入口内容位于其子页"玩法概览"，两者标题相近但层级不同，引用时注意区分路径。

> **注意**：各玩法文档中的模型版本号（如 `qwen3.7-max` 与 `qwen3.8-max`、`qwen3.7-plus` 与 `qwen4-max`）为撰写时的实测版本，不同玩法间并不统一；接入时请以控制台当前可用模型列表为准，勿直接照抄旧版本 ID。

## 来源文档

- [玩法概览](../../raw/token-plan-user-guide/token-plan-playbook-overview-root/token-plan-playbook-overview.md) · [官网](https://help.aliyun.com/zh/model-studio/token-plan-playbook-overview)
- [玩法攻略](../../raw/token-plan-user-guide/token-plan-playbook-overview-root.md) · [官网](https://help.aliyun.com/zh/model-studio/token-plan-playbook-overview-root)
- [AI Coding · 给现有系统加功能](../../raw/_short/token-plan-playbook-ai-coding-feature-e154a3b75b51dad5.md) · [官网](https://help.aliyun.com/zh/model-studio/token-plan-playbook-ai-coding-feature)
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
- [睡前故事配音](../../raw/_short/token-plan-playbook-bedtime-story-tts-1cff107f4ff37a83.md) · [官网](https://help.aliyun.com/zh/model-studio/token-plan-playbook-bedtime-story-tts)
- [个人 IP 头像 / 表情包](../../raw/_short/token-plan-playbook-ip-avatar-sticker-bbdec5f462619dd0.md) · [官网](https://help.aliyun.com/zh/model-studio/token-plan-playbook-ip-avatar-sticker)
- [小红书封面图 / 文案一次出](../../raw/_short/token-plan-playbook-redbook-cover-ccd936ef7e545cbb.md) · [官网](https://help.aliyun.com/zh/model-studio/token-plan-playbook-redbook-cover)
- [短剧脚本 · 把干货稿改成能拍的分镜](../../raw/_short/token-plan-playbook-drama-script-32b767e255cc1c6a.md) · [官网](https://help.aliyun.com/zh/model-studio/token-plan-playbook-drama-script)
- [商品图变展示视频 · 静图秒变主图短视频](../../raw/_short/token-plan-playbook-product-video-c4f20a17c5e5038f.md) · [官网](https://help.aliyun.com/zh/model-studio/token-plan-playbook-product-video)
- [让人物动起来 · 图生视频精准控运动](../../raw/_short/token-plan-playbook-motion-control-2a1315caacc167b5.md) · [官网](https://help.aliyun.com/zh/model-studio/token-plan-playbook-motion-control)
- [人物一致性换装组照 · 锁住这张脸，只换衣服和场景](../../raw/_short/token-plan-playbook-outfit-change-6fe25554acf7440f.md) · [官网](https://help.aliyun.com/zh/model-studio/token-plan-playbook-outfit-change)
- [资料与数据处理](../../raw/token-plan-user-guide/token-plan-playbook-overview-root/token-plan-playbook-data.md) · [官网](https://help.aliyun.com/zh/model-studio/token-plan-playbook-data)
- [产线质检 · 视频看一遍逐件判定](../../raw/_short/token-plan-playbook-production-line-qc-a20f438fb3424ba4.md) · [官网](https://help.aliyun.com/zh/model-studio/token-plan-playbook-production-line-qc)
- [异构任务台账 · 一个入口全收](../../raw/_short/token-plan-playbook-auto-mixed-tasks-913c741511d3e70d.md) · [官网](https://help.aliyun.com/zh/model-studio/token-plan-playbook-auto-mixed-tasks)
- [合规闸门 · 改前改后各截一张图](../../raw/_short/token-plan-playbook-compliance-gate-8536197a9114aeab.md) · [官网](https://help.aliyun.com/zh/model-studio/token-plan-playbook-compliance-gate)
- [表格分析 · 脏数据出结论](../../raw/_short/token-plan-playbook-sheet-analysis-469d63b26deef69d.md) · [官网](https://help.aliyun.com/zh/model-studio/token-plan-playbook-sheet-analysis)
- [AI Coding / 开发](../../raw/token-plan-user-guide/token-plan-playbook-overview-root/token-plan-playbook-coding.md) · [官网](https://help.aliyun.com/zh/model-studio/token-plan-playbook-coding)
- [网页提数 · 指定字段抓成表](../../raw/token-plan-user-guide/token-plan-playbook-overview-root/token-plan-playbook-data/token-plan-playbook-web-extract.md) · [官网](https://help.aliyun.com/zh/model-studio/token-plan-playbook-web-extract)
- [合同体检 · 挑出对我不利的条款](../../raw/_short/token-plan-playbook-contract-review-f857f12da37cd85e.md) · [官网](https://help.aliyun.com/zh/model-studio/token-plan-playbook-contract-review)
- [跨境选品 · 识图定价](../../raw/token-plan-user-guide/token-plan-playbook-overview-root/token-plan-playbook-data/token-plan-playbook-cross-border.md) · [官网](https://help.aliyun.com/zh/model-studio/token-plan-playbook-cross-border)
- [票据 / 文档识别归档](../../raw/token-plan-user-guide/token-plan-playbook-overview-root/token-plan-playbook-data/token-plan-playbook-invoice-ocr.md) · [官网](https://help.aliyun.com/zh/model-studio/token-plan-playbook-invoice-ocr)
- [周报汇总 · 五封邮件汇成四列进度表](../../raw/_short/token-plan-playbook-weekly-report-26be3479e515e599.md) · [官网](https://help.aliyun.com/zh/model-studio/token-plan-playbook-weekly-report)
- [长图变数据 · 促销图抽字段 + 文案风险初筛](../../raw/token-plan-user-guide/token-plan-playbook-overview-root/token-plan-playbook-data/token-plan-playbook-poster-audit.md) · [官网](https://help.aliyun.com/zh/model-studio/token-plan-playbook-poster-audit)
- [视频摘要 · 按时间线拆片段](../../raw/token-plan-user-guide/token-plan-playbook-overview-root/token-plan-playbook-data/token-plan-playbook-video-digest.md) · [官网](https://help.aliyun.com/zh/model-studio/token-plan-playbook-video-digest)
- [生活娱乐](../../raw/token-plan-user-guide/token-plan-playbook-overview-root/token-plan-playbook-life.md) · [官网](https://help.aliyun.com/zh/model-studio/token-plan-playbook-life)
- [截图查证 · 看图联网下结论一次跑完](../../raw/_short/token-plan-playbook-auto-screenshot-verify-d026802c12615d37.md) · [官网](https://help.aliyun.com/zh/model-studio/token-plan-playbook-auto-screenshot-verify)
- [长文 / 论文 / 合同秒读问答](../../raw/token-plan-user-guide/token-plan-playbook-overview-root/token-plan-playbook-data/token-plan-playbook-doc-qa.md) · [官网](https://help.aliyun.com/zh/model-studio/token-plan-playbook-doc-qa)
- [老照片修复上色 / 证件照换装](../../raw/token-plan-user-guide/token-plan-playbook-overview-root/token-plan-playbook-life/token-plan-playbook-old-photo.md) · [官网](https://help.aliyun.com/zh/model-studio/token-plan-playbook-old-photo)
- [个人知识库问答 · RAG 三段式](../../raw/_short/token-plan-playbook-knowledge-rag-62fac534326f04c7.md) · [官网](https://help.aliyun.com/zh/model-studio/token-plan-playbook-knowledge-rag)
- [OpenClaw 个人任务管家](../../raw/_short/token-plan-playbook-openclaw-agent-9d910d09586aa9a6.md) · [官网](https://help.aliyun.com/zh/model-studio/token-plan-playbook-openclaw-agent)
- [父母用药管家 · 服药 / 开药双提醒](../../raw/token-plan-user-guide/token-plan-playbook-overview-root/token-plan-playbook-life/token-plan-playbook-med-reminder.md) · [官网](https://help.aliyun.com/zh/model-studio/token-plan-playbook-med-reminder)
- [一句话规划周末出游 · 多步 Agent](../../raw/_short/token-plan-playbook-weekend-planner-d325843fb938098a.md) · [官网](https://help.aliyun.com/zh/model-studio/token-plan-playbook-weekend-planner)
- [居家安全 · 拍张照排查隐患](../../raw/token-plan-user-guide/token-plan-playbook-overview-root/token-plan-playbook-life/token-plan-playbook-home-hazard.md) · [官网](https://help.aliyun.com/zh/model-studio/token-plan-playbook-home-hazard)
- [时光影像信 · 把想说的话做成会动、能听的一封信](../../raw/token-plan-user-guide/token-plan-playbook-overview-root/token-plan-playbook-life/token-plan-playbook-photo-letter.md) · [官网](https://help.aliyun.com/zh/model-studio/token-plan-playbook-photo-letter)
- [求职职场](../../raw/token-plan-user-guide/token-plan-playbook-overview-root/token-plan-playbook-career.md) · [官网](https://help.aliyun.com/zh/model-studio/token-plan-playbook-career)
- [简历诊断 · 按 JD 改写](../../raw/_short/token-plan-playbook-resume-doctor-b470a9b687423f13.md) · [官网](https://help.aliyun.com/zh/model-studio/token-plan-playbook-resume-doctor)
- [AI 面试教练 · 出题追问打分](../../raw/_short/token-plan-playbook-interview-coach-55ec312f60d5cb25.md) · [官网](https://help.aliyun.com/zh/model-studio/token-plan-playbook-interview-coach)
- [品牌虚拟代言人 · 一张形象图出 15 秒口播成片](../../raw/_short/token-plan-playbook-brand-spokesperson-5e3affba92899eba.md) · [官网](https://help.aliyun.com/zh/model-studio/token-plan-playbook-brand-spokesperson)
- [交互式教育解题 · 一题变讲解网页](../../raw/token-plan-user-guide/token-plan-playbook-overview-root/token-plan-playbook-career/token-plan-playbook-edu-solver.md) · [官网](https://help.aliyun.com/zh/model-studio/token-plan-playbook-edu-solver)
- [教育社群故事化群日报](../../raw/_short/token-plan-playbook-group-daily-report-2a0de664d878af72.md) · [官网](https://help.aliyun.com/zh/model-studio/token-plan-playbook-group-daily-report)
- [三维 CAD 建模 · 出 STEP/STL 文件](../../raw/token-plan-user-guide/token-plan-playbook-overview-root/token-plan-playbook-career/token-plan-playbook-cad-3d.md) · [官网](https://help.aliyun.com/zh/model-studio/token-plan-playbook-cad-3d)



