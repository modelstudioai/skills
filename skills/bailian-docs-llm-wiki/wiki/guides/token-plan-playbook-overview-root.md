# token plan playbook overview root

Token Plan 玩法攻略的总入口，汇总五大场景（AI Coding、内容创作、资料与数据处理、生活娱乐、求职职场）与单独成组的 HappyWan 视频玩法，每篇玩法都给出可复制的提示词、调用链与实测产出。本页面向开发者，梳理各玩法涉及的模型、关键请求参数、调用方式与消耗/合规边界，便于按需选型与复用。玩法分类与订阅入口的权威列表见 [玩法概览](../../raw/token-plan-user-guide/token-plan-playbook-overview-root/token-plan-playbook-overview.md)。

## 玩法分类与入口

| 分类 | 覆盖任务 | 目录页 |
| --- | --- | --- |
| AI Coding / 开发 | 存量系统加功能、文档驱动开发、代码调研/评审/安全审计、截图变代码、命令预检、commit 拆分 | [AI Coding / 开发](../../raw/token-plan-user-guide/token-plan-playbook-overview-root/token-plan-playbook-coding.md) |
| 自媒体 / 内容创作 | 空镜短片、图生视频控运动、商品视频、头像表情包、换装组照、封面图文、短剧脚本、TTS | [自媒体 / 内容创作](../../raw/token-plan-user-guide/token-plan-playbook-overview-root/token-plan-playbook-content.md) |
| 资料与数据处理 | 表格分析、网页提数、合同体检、票据 OCR、长文问答、RAG、周报汇总、长图/视频结构化 | [资料与数据处理](../../raw/token-plan-user-guide/token-plan-playbook-overview-root/token-plan-playbook-data.md) |
| 生活娱乐 | 出游规划、老照片修复、居家排查、任务管家、截图查证、虚拟代言人口播 | [生活娱乐](../../raw/token-plan-user-guide/token-plan-playbook-overview-root/token-plan-playbook-life.md) |
| 求职职场 | 简历诊断、面试练习、CAD 建模、群日报、互动解题 | 见玩法概览分类卡片 |
| HappyWan 视频 | 45s 一次性直出、时段换画风（编辑模式） | [HappyWan 玩法](../../raw/token-plan-user-guide/token-plan-playbook-overview-root/token-plan-playbook-happywan.md) |

订阅入口：个人版按套餐订阅，购买后直接获取 API Key；团队版按坐席订阅，管理员分配席位后成员获取 Key。两者控制台地址分别为 `subscription/token-plan/personal` 与 `subscription/token-plan`。

> **注意**：[玩法概览](../../raw/token-plan-user-guide/token-plan-playbook-overview-root/token-plan-playbook-overview.md) 中「生活娱乐」的描述仅列出出游规划、照片修复、居家排查、任务管家四项，而分类目录页实际还包含截图查证、虚拟代言人口播、父母用药管家、时光影像信等；另外「品牌虚拟代言人」在内容上属于视频创作，却归档在生活娱乐目录下。以目录页的实际条目为准。

## 支持的模型与能力

**文本 / 多模态理解**

- `qwen3.8-max`：深度思考类重任务——文档驱动开发、代码安全审计、代码调研、短剧分镜、合同体检。
- `qwen3.7-max`：Agent 编码工具（Qoder、OpenClaw）内的出码与编排模型。
- `qwen3.7-plus`：视觉理解（界面体检、票据 OCR、居家隐患、识图定价）、长上下文问答、写脚本类任务；配合 Responses API 可编排 `web_search` / `web_extractor` / `code_interpreter`。
- `qwen3.8-flash`：短输入短输出的高频任务——commit 拆分、PR 评审、命令预检、周报汇总、长图/视频结构化。
- `qwen4-max`：对照参照物做逐区/逐件判定（合规闸门像素比对复核、产线视频质检）。
- `auto`：Token Plan 个人版提供的智能模型入口，按请求内容自动匹配底层能力，可在一次请求内完成看图 + 联网 + 结论，详见 [异构任务台账](../../raw/_short/token-plan-playbook-auto-mixed-tasks-913c741511d3e70d.md)。

**图像 / 视频 / 语音**

- `wan2.7-image`：文生图与参考图编辑（头像、表情包、换装、老照片修复、首帧图）。
- `wan3.0-video`：文生视频 30s / 1080P 原生音画同步；`first_frame` 模式可出 15s 带人声与口型同步的口播成片。
- `happywan`：文生视频单次最长 45s；视频编辑模式按时间窗改画风，保留运镜与动作。
- `happyhorse-1.1-t2v` / `happyhorse-1.1-i2v`：5s / 720P 级别的文生视频与图生视频（商品展示、控运动）。
- `qwen-audio-3.0-tts-plus`：语音合成，无内置系统音色，需先创建音色 ID；若要直接用系统音色可改用 `cosyvoice-v3-flash`（如 `longanyang`），见 [睡前故事配音](../../raw/_short/token-plan-playbook-bedtime-story-tts-1cff107f4ff37a83.md)。

## 关键参数

**接入配置（所有玩法通用）**

```bash
export BASE_URL="https://token-plan.cn-beijing.maas.aliyuncs.com"
export API_KEY="sk-sp-xxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxx"
```

Token Plan Key 以 `sk-sp-` 开头，必须与上述 Base URL 配套；`bl` 命令也要显式传 `--base-url` / `--api-key`，不要依赖默认 Profile。

**文本侧**

| 参数 | 说明 |
| --- | --- |
| `model` | 指定模型或 `auto` |
| `enable_thinking` | OpenAI 兼容模式下放在请求体**顶层**。flash 默认开启思考；命令预检、commit 拆分、批量抽字段等高频短任务建议置 `false` |
| `tools` | Responses API 下启用 `web_search`、`web_extractor`、`code_interpreter`；网页提数优先用 `web_extractor` 取正文全文，比搜索摘要更不易编造字段 |

**视频侧（`bl video generate` / curl）**

| 参数 | 典型取值 |
| --- | --- |
| `reference_task_type` | `auto`（文生视频）/ `edit`（视频编辑，`media` 传 1 段 `reference_video`） |
| `duration` | `45`（happywan 上限）/ `30`（wan3.0-video 实测）/ `15`（口播）/ `-1`（编辑模式跟随源片） |
| `ratio` | `16:9`；编辑模式用 `adaptive` |
| `resolution` | `1080P` / `720P`（首跑建议 720P） |
| `audio` | `true`，原生配乐与环境音 |
| `watermark` | `false`，关闭右下角「AI 生成」水印 |
| `--async` | 长片生成在十分钟量级，先取 `task_id` 再手动轮询，避免客户端轮询超时 |

图像侧常用 `--size`：头像 `1024*1024`、竖版封面 `768*1024`、口播首帧 `1536*2688`。

> **注意**：首帧图若带水印会原样带进视频，图片与视频两步都要 `--watermark false`；另外视频编辑模式输出按 24 fps 帧格对齐，成片会比源片短约 0.1–0.2 秒（实测 0.14s），属固有行为而非丢帧缺陷。不同模型帧率也不一致：happywan 45s 成片为 24 fps，wan3.0-video 30s 成片为 30 fps。

## 使用方式

1. **直接对话/单轮生成**：把提示词 + 素材（代码、diff、截图、长文）发给对应模型，适合小游戏生成、安全审计、界面体检、票据 OCR 等，参见 [一句话生成可玩小游戏](../../raw/token-plan-user-guide/token-plan-playbook-overview-root/token-plan-playbook-coding/token-plan-playbook-mini-game.md)。
2. **多轮收敛**：出码 → 自审修复（Qoder）、骨架 → 点名文件补全文（代码调研）、还原结构 → 补交互（截图变代码）。第二轮要回读全部产出，成本明显高于第一轮。
3. **CLI 异步任务**：`bl text chat` / `bl image generate` / `bl video generate --async` → 轮询 → 下载 → ffprobe/关键帧验收。
4. **Responses API + 工具编排**：一次调用内自主完成 `web_search` → `code_interpreter` → 汇总（出游规划），或看图 + 联网查证（截图查证）。
5. **让模型写脚本、数据留本地**：只发表头 + 20 行样本让模型产出清洗分析脚本，或一次产出 RAG 三段式脚本（查询改写 → 本地 TF-IDF 召回 → 精排作答），整份数据不上传，见 [表格分析](../../raw/_short/token-plan-playbook-sheet-analysis-469d63b26deef69d.md)。
6. **智能体工具**：Qoder、OpenClaw 等适配工具内一句话交办，由工具编排文本模型 + 图像模型 + 联网搜索。

## 消耗与限制

- **输入侧是主要成本**：图片转 `image_tokens`、视频按时长转 token 计入输入；参考图编辑中参考图本身是消耗大头，原图分辨率越高越贵。多张图建议逐张提问。
- **存量开发消耗与代码库大小正相关**：现有代码要进上下文；两轮循环的第二轮需回读全部代码。
- **视频 > 图像 > 文本**：视频 Credits 明显高于文本，随时长与分辨率上升；异步任务完成后统一结算。首跑用 5s / 720P 验证效果，再决定是否加长提分辨率。
- **计量口径不同**：语音合成按字符数计量，与文本 tokens 口径不同；`web_search` 按成功调用次数单独抵扣。所有实际消耗以控制台「用量详情」为准。
- **效果不保证一次到位**：图生视频控运动是最不稳定的部分，同一提示词多次结果有差异，验收要看相对参照物是否真的位移；商品类视频锁定主体、只让光影动最稳。
- **模型判定非权威结论**：视频摘要的时间戳为整秒刻度；一致性交叉比对不是权威人脸识别；命令预检只作预检，不替代人工确认。

## 注意事项

- **数据边界**：代码、合同、票据进上下文即发送到服务端。真实密钥、内网地址、客户数据先替换为占位符（保留结构，模型仍能识别硬编码凭据类问题）；含个人信息的大表优先走「模型写脚本、本地跑数据」路线。
- **提示词硬约束**：身份锁定/主体锁定写在第一句；数字与事实「只能来自原稿」；找不到的字段写「页面未提供」；输出固定 JSON schema 并显式要求 `not_issues` 误报自查，可显著降低编造与凑数。
- **合规**：真人照片换装须获本人同意，不得用于伪造身份或误导性宣传；口播文案避免绝对化用语与效果承诺；居家安全排查不替代专业检测，燃气/电路/承重需持证人员上门。
- **示例素材声明**：各玩法页面的产出均为 AI 生成的演示素材（部分为虚构品牌、机构、产线与政策场景），不构成效果承诺；联网查证结果为运行当时的实时信息，政策类以官方最新发布为准。

## 来源文档

- [玩法攻略](../../raw/token-plan-user-guide/token-plan-playbook-overview-root.md) · [官网](https://help.aliyun.com/zh/model-studio/token-plan-playbook-overview-root)
- [玩法概览](../../raw/token-plan-user-guide/token-plan-playbook-overview-root/token-plan-playbook-overview.md) · [官网](https://help.aliyun.com/zh/model-studio/token-plan-playbook-overview)
- [HappyWan 玩法](../../raw/token-plan-user-guide/token-plan-playbook-overview-root/token-plan-playbook-happywan.md) · [官网](https://help.aliyun.com/zh/model-studio/token-plan-playbook-happywan)
- [AI Coding / 开发](../../raw/token-plan-user-guide/token-plan-playbook-overview-root/token-plan-playbook-coding.md) · [官网](https://help.aliyun.com/zh/model-studio/token-plan-playbook-coding)
- [合规闸门 · 改前改后各截一张图](../../raw/_short/token-plan-playbook-compliance-gate-8536197a9114aeab.md) · [官网](https://help.aliyun.com/zh/model-studio/token-plan-playbook-compliance-gate)
- [AI Coding · 给现有系统加功能](../../raw/_short/token-plan-playbook-ai-coding-feature-e154a3b75b51dad5.md) · [官网](https://help.aliyun.com/zh/model-studio/token-plan-playbook-ai-coding-feature)
- [时段换画风 · 不重生成，运镜照旧](../../raw/_short/token-plan-playbook-happywan-style-edit-c4534c663d5cf385.md) · [官网](https://help.aliyun.com/zh/model-studio/token-plan-playbook-happywan-style-edit)
- [45s 一次性直出 · 四季短片连转场带配乐一次出](../../raw/_short/token-plan-playbook-happywan-45s-32b00ab79c61c4ca.md) · [官网](https://help.aliyun.com/zh/model-studio/token-plan-playbook-happywan-45s)
- [一句话生成可玩小游戏](../../raw/token-plan-user-guide/token-plan-playbook-overview-root/token-plan-playbook-coding/token-plan-playbook-mini-game.md) · [官网](https://help.aliyun.com/zh/model-studio/token-plan-playbook-mini-game)
- [文档驱动开发 · 一份文档换一个系统](../../raw/_short/token-plan-playbook-doc-driven-dev-8f2d9ecd95fc1526.md) · [官网](https://help.aliyun.com/zh/model-studio/token-plan-playbook-doc-driven-dev)
- [AI 代码安全审计 · 定位到修复](../../raw/_short/token-plan-playbook-code-security-708e324d98d8a749.md) · [官网](https://help.aliyun.com/zh/model-studio/token-plan-playbook-code-security)
- [界面体检 · 截图挑毛病与定位报错](../../raw/token-plan-user-guide/token-plan-playbook-overview-root/token-plan-playbook-coding/token-plan-playbook-ui-review.md) · [官网](https://help.aliyun.com/zh/model-studio/token-plan-playbook-ui-review)
- [代码调研 · 摸清陌生项目架构](../../raw/_short/token-plan-playbook-code-survey-2822382016630c3c.md) · [官网](https://help.aliyun.com/zh/model-studio/token-plan-playbook-code-survey)
- [截图变代码 · 数据看板照结构还原](../../raw/_short/token-plan-playbook-screenshot-to-code-7ba30651d1162fcc.md) · [官网](https://help.aliyun.com/zh/model-studio/token-plan-playbook-screenshot-to-code)
- [提交信息 · 一上午的改动自动拆 commit](../../raw/_short/token-plan-playbook-commit-writer-94e9697f7fd63dec.md) · [官网](https://help.aliyun.com/zh/model-studio/token-plan-playbook-commit-writer)
- [代码评审 · PR 合并前先过一遍 diff](../../raw/_short/token-plan-playbook-code-review-6207a5946b902e22.md) · [官网](https://help.aliyun.com/zh/model-studio/token-plan-playbook-code-review)
- [Qoder 搭个人小工具](../../raw/token-plan-user-guide/token-plan-playbook-overview-root/token-plan-playbook-coding/token-plan-playbook-qoder-tool.md) · [官网](https://help.aliyun.com/zh/model-studio/token-plan-playbook-qoder-tool)
- [自媒体 / 内容创作](../../raw/token-plan-user-guide/token-plan-playbook-overview-root/token-plan-playbook-content.md) · [官网](https://help.aliyun.com/zh/model-studio/token-plan-playbook-content)
- [儿童趣味动物视频生成](../../raw/_short/token-plan-playbook-kids-animal-video-967074b83405e018.md) · [官网](https://help.aliyun.com/zh/model-studio/token-plan-playbook-kids-animal-video)
- [电影级空镜短片 · 一条提示词出 30 秒 1080P 素材](../../raw/_short/token-plan-playbook-cinematic-broll-c43be96de389e198.md) · [官网](https://help.aliyun.com/zh/model-studio/token-plan-playbook-cinematic-broll)
- [睡前故事配音](../../raw/_short/token-plan-playbook-bedtime-story-tts-1cff107f4ff37a83.md) · [官网](https://help.aliyun.com/zh/model-studio/token-plan-playbook-bedtime-story-tts)
- [个人 IP 头像 / 表情包](../../raw/_short/token-plan-playbook-ip-avatar-sticker-bbdec5f462619dd0.md) · [官网](https://help.aliyun.com/zh/model-studio/token-plan-playbook-ip-avatar-sticker)
- [小红书封面图 / 文案一次出](../../raw/_short/token-plan-playbook-redbook-cover-ccd936ef7e545cbb.md) · [官网](https://help.aliyun.com/zh/model-studio/token-plan-playbook-redbook-cover)
- [短剧脚本 · 把干货稿改成能拍的分镜](../../raw/_short/token-plan-playbook-drama-script-32b767e255cc1c6a.md) · [官网](https://help.aliyun.com/zh/model-studio/token-plan-playbook-drama-script)
- [商品图变展示视频 · 静图秒变主图短视频](../../raw/_short/token-plan-playbook-product-video-c4f20a17c5e5038f.md) · [官网](https://help.aliyun.com/zh/model-studio/token-plan-playbook-product-video)
- [让人物动起来 · 图生视频精准控运动](../../raw/_short/token-plan-playbook-motion-control-2a1315caacc167b5.md) · [官网](https://help.aliyun.com/zh/model-studio/token-plan-playbook-motion-control)
- [人物一致性换装组照 · 锁住这张脸，只换衣服和场景](../../raw/_short/token-plan-playbook-outfit-change-6fe25554acf7440f.md) · [官网](https://help.aliyun.com/zh/model-studio/token-plan-playbook-outfit-change)
- [资料与数据处理](../../raw/token-plan-user-guide/token-plan-playbook-overview-root/token-plan-playbook-data.md) · [官网](https://help.aliyun.com/zh/model-studio/token-plan-playbook-data)
- [产线质检 · 视频看一遍逐件判定](../../raw/_short/token-plan-playbook-production-line-qc-a20f438fb3424ba4.md) · [官网](https://help.aliyun.com/zh/model-studio/token-plan-playbook-production-line-qc)
- [表格分析 · 脏数据出结论](../../raw/_short/token-plan-playbook-sheet-analysis-469d63b26deef69d.md) · [官网](https://help.aliyun.com/zh/model-studio/token-plan-playbook-sheet-analysis)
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
- [命令预检 · 执行前先过一道风险检查](../../raw/token-plan-user-guide/token-plan-playbook-overview-root/token-plan-playbook-coding/token-plan-playbook-cmd-guard.md) · [官网](https://help.aliyun.com/zh/model-studio/token-plan-playbook-cmd-guard)
- [品牌虚拟代言人 · 一张形象图出 15 秒口播成片](../../raw/_short/token-plan-playbook-brand-spokesperson-5e3affba92899eba.md) · [官网](https://help.aliyun.com/zh/model-studio/token-plan-playbook-brand-spokesperson)
- [截图查证 · 看图联网下结论一次跑完](../../raw/_short/token-plan-playbook-auto-screenshot-verify-d026802c12615d37.md) · [官网](https://help.aliyun.com/zh/model-studio/token-plan-playbook-auto-screenshot-verify)
- [生活娱乐](../../raw/token-plan-user-guide/token-plan-playbook-overview-root/token-plan-playbook-life.md) · [官网](https://help.aliyun.com/zh/model-studio/token-plan-playbook-life)
- [老照片修复上色 / 证件照换装](../../raw/token-plan-user-guide/token-plan-playbook-overview-root/token-plan-playbook-life/token-plan-playbook-old-photo.md) · [官网](https://help.aliyun.com/zh/model-studio/token-plan-playbook-old-photo)
- [一句话规划周末出游 · 多步 Agent](../../raw/_short/token-plan-playbook-weekend-planner-d325843fb938098a.md) · [官网](https://help.aliyun.com/zh/model-studio/token-plan-playbook-weekend-planner)
- [OpenClaw 个人任务管家](../../raw/_short/token-plan-playbook-openclaw-agent-9d910d09586aa9a6.md) · [官网](https://help.aliyun.com/zh/model-studio/token-plan-playbook-openclaw-agent)
- [居家安全 · 拍张照排查隐患](../../raw/token-plan-user-guide/token-plan-playbook-overview-root/token-plan-playbook-life/token-plan-playbook-home-hazard.md) · [官网](https://help.aliyun.com/zh/model-studio/token-plan-playbook-home-hazard)
- [父母用药管家 · 服药 / 开药双提醒](../../raw/token-plan-user-guide/token-plan-playbook-overview-root/token-plan-playbook-life/token-plan-playbook-med-reminder.md) · [官网](https://help.aliyun.com/zh/model-studio/token-plan-playbook-med-reminder)
- [时光影像信 · 把想说的话做成会动、能听的一封信](../../raw/token-plan-user-guide/token-plan-playbook-overview-root/token-plan-playbook-life/token-plan-playbook-photo-letter.md) · [官网](https://help.aliyun.com/zh/model-studio/token-plan-playbook-photo-letter)
- [求职职场](../../raw/token-plan-user-guide/token-plan-playbook-overview-root/token-plan-playbook-career.md) · [官网](https://help.aliyun.com/zh/model-studio/token-plan-playbook-career)
- [AI 面试教练 · 出题追问打分](../../raw/_short/token-plan-playbook-interview-coach-55ec312f60d5cb25.md) · [官网](https://help.aliyun.com/zh/model-studio/token-plan-playbook-interview-coach)
- [教育社群故事化群日报](../../raw/_short/token-plan-playbook-group-daily-report-2a0de664d878af72.md) · [官网](https://help.aliyun.com/zh/model-studio/token-plan-playbook-group-daily-report)
- [简历诊断 · 按 JD 改写](../../raw/_short/token-plan-playbook-resume-doctor-b470a9b687423f13.md) · [官网](https://help.aliyun.com/zh/model-studio/token-plan-playbook-resume-doctor)
- [三维 CAD 建模 · 出 STEP/STL 文件](../../raw/token-plan-user-guide/token-plan-playbook-overview-root/token-plan-playbook-career/token-plan-playbook-cad-3d.md) · [官网](https://help.aliyun.com/zh/model-studio/token-plan-playbook-cad-3d)
- [交互式教育解题 · 一题变讲解网页](../../raw/token-plan-user-guide/token-plan-playbook-overview-root/token-plan-playbook-career/token-plan-playbook-edu-solver.md) · [官网](https://help.aliyun.com/zh/model-studio/token-plan-playbook-edu-solver)


