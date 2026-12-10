# token plan playbook overview root

Token Plan 玩法攻略是百炼 Token Plan 订阅的实测用法集合，按 AI Coding、内容创作、资料与数据处理、生活娱乐、求职职场五类组织，每篇给出可复制的提示词、调用链、实测产出与消耗说明。本页汇总各玩法共用的模型选型、接入参数、编排范式与边界，便于开发者按任务快速定位对应玩法并复用其提示词结构。根页面本身仅作索引，实际分类与订阅入口在子页 [玩法概览](../../raw/token-plan-user-guide/token-plan-playbook-overview-root/token-plan-playbook-overview.md) 中，参见 [玩法攻略](../../raw/token-plan-user-guide/token-plan-playbook-overview-root.md)。

## 订阅与接入

| 版本 | 计费方式 | Key 获取 |
| --- | --- | --- |
| 个人版 | 按套餐订阅 | 购买后直接获取 API Key |
| 团队版 | 按坐席订阅 | 管理员分配席位后成员获取 Key |

Token Plan 使用独立 Base URL，Key 以 `sk-sp-` 开头，必须与该 Base URL 配套使用（见 [电影级空镜短片](../../raw/_short/token-plan-playbook-cinematic-broll-c43be96de389e198.md)）：

```bash
export BASE_URL="https://token-plan.cn-beijing.maas.aliyuncs.com"
export API_KEY="sk-sp-xxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxx"
```

文本类玩法多走 Responses API（工具编排、`model=auto`）或 OpenAI 兼容模式；图像/视频类玩法示例使用 `bl` CLI（`bl text chat` / `bl image generate` / 视频命令）。

## 玩法分类

| 分类 | 覆盖任务 | 代表玩法 |
| --- | --- | --- |
| AI Coding / 开发 | 存量加功能、文档驱动开发、代码调研、安全审计、PR 评审、commit 拆分、命令预检、界面体检、截图还原 | [AI Coding / 开发](../../raw/token-plan-user-guide/token-plan-playbook-overview-root/token-plan-playbook-coding.md) |
| 自媒体 / 内容创作 | 文生视频、图生视频、TTS、IP 形象与表情包、封面图文案、分镜脚本、换装组照 | 小红书封面、短剧脚本、人物一致性换装 |
| 资料与数据处理 | 表格/网页/长文/合同/票据/长图/视频的结构化抽取与判定、RAG、周报汇总 | [资料与数据处理](../../raw/token-plan-user-guide/token-plan-playbook-overview-root/token-plan-playbook-data.md) |
| 生活娱乐 | 出游规划、用药提醒、居家隐患、老照片修复、虚拟代言人、影像信、任务管家 | 父母用药管家、OpenClaw 任务管家 |
| 求职职场 | 简历诊断、面试教练、CAD 建模、群日报、交互解题 | [求职职场](../../raw/token-plan-user-guide/token-plan-playbook-overview-root/token-plan-playbook-career.md) |

> **注意**：分类存在交叉——「品牌虚拟代言人」「时光影像信」归在生活娱乐，但本质是内容创作链路；选型时按任务模态与调用链挑选，不必受分类目录约束。

## 支持的模型与能力

| 模型 | 定位 | 典型玩法 |
| --- | --- | --- |
| `qwen3.8-max` | 深度思考、长文本推理、一次性出完整单文件系统 | 安全审计、文档驱动开发、合同体检、短剧脚本、用药管家 |
| `qwen3.7-max` | 工具内 Agent 编码与编排 | Qoder 加功能/小工具、OpenClaw 任务管家 |
| `qwen3.7-plus` | 视觉理解 + 长上下文 + 工具编排（`web_search` / `web_extractor` / `code_interpreter`） | 界面体检、票据 OCR、长文问答、RAG、网页提数、周末规划 |
| `qwen3.8-flash` | 低延迟结构化判定，支持图片/视频输入 | 命令预检、代码评审、commit 拆分、周报汇总、长图抽字段、视频摘要 |
| `qwen4-max` | 多区域/多帧对照判定（配参照图与清单） | 合规闸门、产线质检 |
| `auto` | 个人版智能路由，按请求内容自动匹配底层能力 | 异构任务台账、截图查证 |
| `wan2.7-image` | 文生图 + 参考图编辑（角色/身份一致性） | IP 头像、换装组照、老照片修复、分镜首帧 |
| `wan3.0-video` | 文生视频 / `first_frame`，原生音画同步、口型同步 | 30 秒 1080P 空镜、15 秒口播成片 |
| `happyhorse-1.1-t2v` / `-i2v` | 短视频生成（5s / 720P 起） | 儿童动画、商品展示视频、精准控运动 |
| `qwen-audio-3.0-tts-plus` | 语音合成 | 睡前故事配音、影像信朗读 |

> **注意**：各玩法文档写作时间不同，文本模型代号跨代混用（`qwen3.7-*` / `qwen3.8-*` / `qwen4-max`），且 [网页提数](../../raw/token-plan-user-guide/token-plan-playbook-overview-root/token-plan-playbook-data/token-plan-playbook-web-extract.md) 中的模型对照表是抓取当时的快照（其中地域与接口协议由 URL 推断、页面未直接写明）。实际可用模型 ID、地域与协议请以控制台「模型大全」为准，不要照抄文档中的列表。

## 关键参数

- `model`：显式指定模型 ID（大小写、点号、连字符需完全一致），或用 `model=auto` 交给路由。
- `enable_thinking`：`qwen3.8-flash` **默认开启思考**。预检、批量抽字段、commit 生成等延迟敏感场景显式关闭；合并前评审、周报风险挖掘等需要推理深度的场景保留开启。OpenAI 兼容模式下该参数放在请求体顶层（见 [命令预检](../../raw/token-plan-user-guide/token-plan-playbook-overview-root/token-plan-playbook-coding/token-plan-playbook-cmd-guard.md)）：

```json
{ "model": "qwen3.8-flash", "messages": [{"role": "user", "content": "……"}], "enable_thinking": false }
```

- `tools`：`web_search`（联网检索，按成功调用次数单独抵扣）、`web_extractor`（抓正文全文）、`code_interpreter`（确定性计算）。抽固定字段用 `web_extractor` 而非 `web_search`，可显著减少凭记忆补齐。
- 多模态输入：`image_url` / `video_url` 支持 URL 与 base64；图片、视频均转成 token 计入**输入侧**。
- 图像：`--size`（如 `1024*1024`、`768*1024` 竖版 3:4、`1536*2688`）、参考图编辑传入原图。
- 视频：`duration`、`resolution`（720P / 1080P）、`ratio`（16:9）、`first_frame`（图生视频/口播）、`--watermark false`、`--async`（先取 `task_id` 再手动轮询）。
- 语音：`qwen-audio-3.0-tts-plus` 需传音色 ID。

> **注意**：[睡前故事配音](../../raw/_short/token-plan-playbook-bedtime-story-tts-1cff107f4ff37a83.md) 的步骤示例只给了自然语言指令，但同一文档的「说明」指出该模型**没有内置系统音色**，必须先用音色克隆或音色设计接口创建音色 ID；若想直接用系统音色需改用 `cosyvoice-v3-flash`（如 `longanyang`）。按步骤直接复制指令会缺参数。

## 使用方式（可复用编排范式）

1. **单轮 + 固定 JSON 契约**：命令预检（5 字段数组）、代码评审（`verdict` / `issues` / `not_issues` / `missing_tests`）、commit 拆分、长图抽字段。提示词里写死字段、枚举值与「只返回 JSON，不输出其他文字」，可直接接入自动化流程。
2. **两轮自审循环**：出码 → 让模型以严格审查者身份自查边界并修复（Qoder 小工具）；或还原结构 → 只追加交互并声明「其余一律不许改」（截图变代码）。
3. **骨架 → 点名补全文**：大型仓库调研先用 `ast` 生成签名骨架（约原码 10%）出架构地图并要求 `NEED_FILES:` 点名，再补全文出调用链，见 [代码调研](../../raw/_short/token-plan-playbook-code-survey-2822382016630c3c.md)。
4. **一次调用的多步 Agent**：Responses API 下模型自主编排 `web_search` → `code_interpreter` → 出稿（周末规划）；`model=auto` 可在同一响应内完成看图 + 联网查证 + 结论，见 [异构任务台账](../../raw/_short/token-plan-playbook-auto-mixed-tasks-913c741511d3e70d.md)。
5. **参照物 + 清单判定**：给合格参照图/改前截图 + 白话标准，让模型逐区/逐件比对并定级（P0/P1/none），本地像素比对或 ffmpeg 合成负责确定性部分。
6. **多模态流水线**：文本润色 → TTS → 出分镜图 → 图生视频 → 本地 ffmpeg 合片（不耗 Credits）。
7. **确定性计算交给代码**：日期、库存、预算一律用 JS / `code_interpreter` 计算，模型只负责写程序或编排，不让模型直接算医疗日期与金额（父母用药管家）。

## 消耗与成本控制

- 输入侧是主要成本来源：存量代码全文、长文全文、图片/视频 token 都计入输入；图片分辨率越高、视频越长越贵。
- 第二轮「回读全部产出」的自审/补交互明显比首轮贵；存量开发消耗与代码库大小正相关。
- 参考图编辑比纯文生图贵（参考图输入是大头）；换装组照按 1 + N 次调用计费。
- 视频消耗远高于文本/图像，随时长与分辨率上升，异步任务完成后统一结算；先用 5s / 720P 验证效果再加量。
- 语音合成按字符数计量，与文本 token 口径不同；`web_search` 按成功调用次数单独抵扣；本地 numpy 召回、ffmpeg 合片不耗 Credits。
- 所有实际消耗以控制台「用量详情」为准，首次试跑后先核对单次消耗再放大用量。

## 限制与注意事项

- **数据边界**：代码、合同、票据进上下文即发送到服务端。真实密钥、内网地址、客户数据先替换为占位符（保留结构仍可识别硬编码凭据问题）；票据示例已脱敏，遮挡字段应填「已脱敏」而非用残片拼凑。
- **仅作预检/提示，不替代专业判断**：命令预检不替代人工确认；居家隐患不替代持证人员上门检查；用药管家只做时间提醒，不提供用药建议；合规闸门与产线质检的素材均为合成虚构演示，不构成效果承诺。
- **肖像与品牌合规**：真人换装需本人同意，不得伪造身份或误导性宣传；包装文字/logo 可能被改乱，建议后期贴回真实产品图；口播台词避免绝对化用语与效果承诺。
- **一致性写法**：身份锁定必须写在提示词最前面；多套造型每次都用同一张原始参考图，不要拿上一张产出继续改，否则误差逐张累积。视觉模型交叉比对不等于权威人脸识别。
- **视频稳定性**：控运动是最不稳的部分，需把运动写成可测量数字（起点百分比、时间轴、至少穿过 N 个参照物）并锁定机位；商品类让主体完全静止、只动光影最稳。
- **水印传递**：首帧图自带的「AI 生成」水印会原样带进视频，图片与视频命令都要加 `--watermark false`。
- **长片超时**：30 秒 1080P 生成在十分钟量级，用 `--async` 取 `task_id` 后手动轮询，避免客户端轮询超时。
- **时间戳与展示精度**：视频摘要输出为整 5 秒刻度，且总体摘要中的总时长可能与实际输入略有偏差（输入 36 秒、摘要写「约 35 秒」，见 [视频摘要](../../raw/token-plan-user-guide/token-plan-playbook-overview-root/token-plan-playbook-data/token-plan-playbook-video-digest.md)）；需要精确时间轴时以本地 ffmpeg 切分信息为准。
- **联网结果时效**：价格、天气、政策类输出为运行当时的实时结果，政策以官方最新发布为准。
- **文档节选影响复现**：多篇玩法的 diff / 代码为便于阅读做了节选，按节选输入复跑时条目数与措辞会与页面展示不同。

> **注意**：部分页面内嵌预览与生成参数不一致（如空镜短片页面为 540p 压缩预览，实际生成 1080P），评估画质时以下载的原始成片为准，不要以页面预览判断模型能力。

## 来源文档

- [玩法概览](../../raw/token-plan-user-guide/token-plan-playbook-overview-root/token-plan-playbook-overview.md) · [官网](https://help.aliyun.com/zh/model-studio/token-plan-playbook-overview)
- [玩法攻略](../../raw/token-plan-user-guide/token-plan-playbook-overview-root.md) · [官网](https://help.aliyun.com/zh/model-studio/token-plan-playbook-overview-root)
- [AI Coding / 开发](../../raw/token-plan-user-guide/token-plan-playbook-overview-root/token-plan-playbook-coding.md) · [官网](https://help.aliyun.com/zh/model-studio/token-plan-playbook-coding)
- [合规闸门 · 改前改后各截一张图](../../raw/_short/token-plan-playbook-compliance-gate-8536197a9114aeab.md) · [官网](https://help.aliyun.com/zh/model-studio/token-plan-playbook-compliance-gate)
- [AI Coding · 给现有系统加功能](../../raw/_short/token-plan-playbook-ai-coding-feature-e154a3b75b51dad5.md) · [官网](https://help.aliyun.com/zh/model-studio/token-plan-playbook-ai-coding-feature)
- [Qoder 搭个人小工具](../../raw/token-plan-user-guide/token-plan-playbook-overview-root/token-plan-playbook-coding/token-plan-playbook-qoder-tool.md) · [官网](https://help.aliyun.com/zh/model-studio/token-plan-playbook-qoder-tool)
- [一句话生成可玩小游戏](../../raw/token-plan-user-guide/token-plan-playbook-overview-root/token-plan-playbook-coding/token-plan-playbook-mini-game.md) · [官网](https://help.aliyun.com/zh/model-studio/token-plan-playbook-mini-game)
- [文档驱动开发 · 一份文档换一个系统](../../raw/_short/token-plan-playbook-doc-driven-dev-8f2d9ecd95fc1526.md) · [官网](https://help.aliyun.com/zh/model-studio/token-plan-playbook-doc-driven-dev)
- [AI 代码安全审计 · 定位到修复](../../raw/_short/token-plan-playbook-code-security-708e324d98d8a749.md) · [官网](https://help.aliyun.com/zh/model-studio/token-plan-playbook-code-security)
- [代码调研 · 摸清陌生项目架构](../../raw/_short/token-plan-playbook-code-survey-2822382016630c3c.md) · [官网](https://help.aliyun.com/zh/model-studio/token-plan-playbook-code-survey)
- [界面体检 · 截图挑毛病与定位报错](../../raw/token-plan-user-guide/token-plan-playbook-overview-root/token-plan-playbook-coding/token-plan-playbook-ui-review.md) · [官网](https://help.aliyun.com/zh/model-studio/token-plan-playbook-ui-review)
- [截图变代码 · 数据看板照结构还原](../../raw/_short/token-plan-playbook-screenshot-to-code-7ba30651d1162fcc.md) · [官网](https://help.aliyun.com/zh/model-studio/token-plan-playbook-screenshot-to-code)
- [提交信息 · 一上午的改动自动拆 commit](../../raw/_short/token-plan-playbook-commit-writer-94e9697f7fd63dec.md) · [官网](https://help.aliyun.com/zh/model-studio/token-plan-playbook-commit-writer)
- [命令预检 · 执行前先过一道风险检查](../../raw/token-plan-user-guide/token-plan-playbook-overview-root/token-plan-playbook-coding/token-plan-playbook-cmd-guard.md) · [官网](https://help.aliyun.com/zh/model-studio/token-plan-playbook-cmd-guard)
- [代码评审 · PR 合并前先过一遍 diff](../../raw/_short/token-plan-playbook-code-review-6207a5946b902e22.md) · [官网](https://help.aliyun.com/zh/model-studio/token-plan-playbook-code-review)
- [电影级空镜短片 · 一条提示词出 30 秒 1080P 素材](../../raw/_short/token-plan-playbook-cinematic-broll-c43be96de389e198.md) · [官网](https://help.aliyun.com/zh/model-studio/token-plan-playbook-cinematic-broll)
- [自媒体 / 内容创作](../../raw/token-plan-user-guide/token-plan-playbook-overview-root/token-plan-playbook-content.md) · [官网](https://help.aliyun.com/zh/model-studio/token-plan-playbook-content)
- [睡前故事配音](../../raw/_short/token-plan-playbook-bedtime-story-tts-1cff107f4ff37a83.md) · [官网](https://help.aliyun.com/zh/model-studio/token-plan-playbook-bedtime-story-tts)
- [儿童趣味动物视频生成](../../raw/_short/token-plan-playbook-kids-animal-video-967074b83405e018.md) · [官网](https://help.aliyun.com/zh/model-studio/token-plan-playbook-kids-animal-video)
- [个人 IP 头像 / 表情包](../../raw/_short/token-plan-playbook-ip-avatar-sticker-bbdec5f462619dd0.md) · [官网](https://help.aliyun.com/zh/model-studio/token-plan-playbook-ip-avatar-sticker)
- [小红书封面图 / 文案一次出](../../raw/_short/token-plan-playbook-redbook-cover-ccd936ef7e545cbb.md) · [官网](https://help.aliyun.com/zh/model-studio/token-plan-playbook-redbook-cover)
- [短剧脚本 · 把干货稿改成能拍的分镜](../../raw/_short/token-plan-playbook-drama-script-32b767e255cc1c6a.md) · [官网](https://help.aliyun.com/zh/model-studio/token-plan-playbook-drama-script)
- [让人物动起来 · 图生视频精准控运动](../../raw/_short/token-plan-playbook-motion-control-2a1315caacc167b5.md) · [官网](https://help.aliyun.com/zh/model-studio/token-plan-playbook-motion-control)
- [商品图变展示视频 · 静图秒变主图短视频](../../raw/_short/token-plan-playbook-product-video-c4f20a17c5e5038f.md) · [官网](https://help.aliyun.com/zh/model-studio/token-plan-playbook-product-video)
- [产线质检 · 视频看一遍逐件判定](../../raw/_short/token-plan-playbook-production-line-qc-a20f438fb3424ba4.md) · [官网](https://help.aliyun.com/zh/model-studio/token-plan-playbook-production-line-qc)
- [异构任务台账 · 一个入口全收](../../raw/_short/token-plan-playbook-auto-mixed-tasks-913c741511d3e70d.md) · [官网](https://help.aliyun.com/zh/model-studio/token-plan-playbook-auto-mixed-tasks)
- [资料与数据处理](../../raw/token-plan-user-guide/token-plan-playbook-overview-root/token-plan-playbook-data.md) · [官网](https://help.aliyun.com/zh/model-studio/token-plan-playbook-data)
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
- [截图查证 · 看图联网下结论一次跑完](../../raw/_short/token-plan-playbook-auto-screenshot-verify-d026802c12615d37.md) · [官网](https://help.aliyun.com/zh/model-studio/token-plan-playbook-auto-screenshot-verify)
- [人物一致性换装组照 · 锁住这张脸，只换衣服和场景](../../raw/_short/token-plan-playbook-outfit-change-6fe25554acf7440f.md) · [官网](https://help.aliyun.com/zh/model-studio/token-plan-playbook-outfit-change)
- [老照片修复上色 / 证件照换装](../../raw/token-plan-user-guide/token-plan-playbook-overview-root/token-plan-playbook-life/token-plan-playbook-old-photo.md) · [官网](https://help.aliyun.com/zh/model-studio/token-plan-playbook-old-photo)
- [品牌虚拟代言人 · 一张形象图出 15 秒口播成片](../../raw/_short/token-plan-playbook-brand-spokesperson-5e3affba92899eba.md) · [官网](https://help.aliyun.com/zh/model-studio/token-plan-playbook-brand-spokesperson)
- [OpenClaw 个人任务管家](../../raw/_short/token-plan-playbook-openclaw-agent-9d910d09586aa9a6.md) · [官网](https://help.aliyun.com/zh/model-studio/token-plan-playbook-openclaw-agent)
- [一句话规划周末出游 · 多步 Agent](../../raw/_short/token-plan-playbook-weekend-planner-d325843fb938098a.md) · [官网](https://help.aliyun.com/zh/model-studio/token-plan-playbook-weekend-planner)
- [父母用药管家 · 服药 / 开药双提醒](../../raw/token-plan-user-guide/token-plan-playbook-overview-root/token-plan-playbook-life/token-plan-playbook-med-reminder.md) · [官网](https://help.aliyun.com/zh/model-studio/token-plan-playbook-med-reminder)
- [居家安全 · 拍张照排查隐患](../../raw/token-plan-user-guide/token-plan-playbook-overview-root/token-plan-playbook-life/token-plan-playbook-home-hazard.md) · [官网](https://help.aliyun.com/zh/model-studio/token-plan-playbook-home-hazard)
- [求职职场](../../raw/token-plan-user-guide/token-plan-playbook-overview-root/token-plan-playbook-career.md) · [官网](https://help.aliyun.com/zh/model-studio/token-plan-playbook-career)
- [时光影像信 · 把想说的话做成会动、能听的一封信](../../raw/token-plan-user-guide/token-plan-playbook-overview-root/token-plan-playbook-life/token-plan-playbook-photo-letter.md) · [官网](https://help.aliyun.com/zh/model-studio/token-plan-playbook-photo-letter)
- [简历诊断 · 按 JD 改写](../../raw/_short/token-plan-playbook-resume-doctor-b470a9b687423f13.md) · [官网](https://help.aliyun.com/zh/model-studio/token-plan-playbook-resume-doctor)
- [AI 面试教练 · 出题追问打分](../../raw/_short/token-plan-playbook-interview-coach-55ec312f60d5cb25.md) · [官网](https://help.aliyun.com/zh/model-studio/token-plan-playbook-interview-coach)
- [三维 CAD 建模 · 出 STEP/STL 文件](../../raw/token-plan-user-guide/token-plan-playbook-overview-root/token-plan-playbook-career/token-plan-playbook-cad-3d.md) · [官网](https://help.aliyun.com/zh/model-studio/token-plan-playbook-cad-3d)
- [交互式教育解题 · 一题变讲解网页](../../raw/token-plan-user-guide/token-plan-playbook-overview-root/token-plan-playbook-career/token-plan-playbook-edu-solver.md) · [官网](https://help.aliyun.com/zh/model-studio/token-plan-playbook-edu-solver)
- [教育社群故事化群日报](../../raw/_short/token-plan-playbook-group-daily-report-2a0de664d878af72.md) · [官网](https://help.aliyun.com/zh/model-studio/token-plan-playbook-group-daily-report)
- [表格分析 · 脏数据出结论](../../raw/_short/token-plan-playbook-sheet-analysis-469d63b26deef69d.md) · [官网](https://help.aliyun.com/zh/model-studio/token-plan-playbook-sheet-analysis)


