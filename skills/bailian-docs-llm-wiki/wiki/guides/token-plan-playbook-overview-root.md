# token plan playbook [overview](../api/overview.md) root

Token Plan 玩法手册提供覆盖五大场景的实测玩法集合，每个玩法包含可复制的提示词、调用链说明与实测产出。开发者可通过个人版或团队版订阅获取 API Key，按场景选择最接近当前任务的玩法直接上手。本页汇总所有玩法的分类索引、涉及模型、关键参数与通用注意事项。

## 订阅入口与接入方式

Token Plan 提供两种订阅形态：

| 版本 | 订阅方式 | API Key 获取 |
|------|----------|-------------|
| **个人版** | 按套餐订阅 | 购买后直接获取 |
| **团队版** | 按坐席订阅 | 管理员分配席位后成员获取 |

API Key 以 `sk-sp-` 开头，需与 Token Plan 专用 Base URL 配套使用：

```bash
export BASE_URL="https://token-plan.cn-beijing.maas.aliyuncs.com"
export API_KEY="sk-sp-xxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxx"
```

> **注意**：Token Plan 的 Key（`sk-sp-` 前缀）不能与百炼标准 Base URL 混用，必须搭配上述 Token Plan 专用地址。详见 [电影级空镜短片 · 一条提示词出 30 秒 1080P 素材](../../raw/_short/token-plan-playbook-cinematic-broll-c43be96de389e198.md) 中的环境变量设置说明。

## 五大玩法分类

根据 [玩法概览](../../raw/token-plan-user-guide/token-plan-playbook-overview-root/token-plan-playbook-overview.md)，玩法按场景分为五类：

### AI Coding / 开发

覆盖从架构调研到系统交付的全链路，共 12 个玩法：

| 玩法 | 核心模型 | 简述 |
|------|---------|------|
| 合规闸门 | qwen4-max | 像素比对 + 合规清单逐区判定 |
| 给现有系统加功能 | qwen3.7-max | Qoder 内增量开发不动老逻辑 |
| Qoder 搭个人小工具 | qwen3.7-max | 两轮 Agent 循环（出码→自审修复） |
| 一句话生成小游戏 | qwen3.8-max | 单文件 HTML，浏览器打开即玩 |
| 代码安全审计 | qwen3.8-max | 逐条漏洞定位 + 修复代码 |
| 文档驱动开发 | qwen3.8-max | 写技术文档换可运行系统 |
| 代码调研 | qwen3.8-max | 两轮法：骨架→点名文件→调用链 |
| 界面体检 | qwen3.7-plus | 视觉理解四维度评分 |
| 截图变代码 | qwen3.8-flash | 看板截图还原为单文件 HTML |
| 命令预检 | qwen3.8-flash | 固定 5 字段 JSON 风险判定 |
| 提交信息 | qwen3.8-flash | diff 自动拆 commit |
| 代码评审 | qwen3.8-flash | blocking/suggestion/nit 三级意见 |

### 自媒体 / 内容创作

覆盖图文到动态内容，共 9 个玩法：

| 玩法 | 核心模型 | 简述 |
|------|---------|------|
| 电影级空镜短片 | wan3.0-video | 30 秒 1080P，原生音画同步 |
| 儿童趣味动物视频 | happyhorse-1.1-t2v | 文本→故事→5 秒动画 |
| 睡前故事配音 | qwen-audio-3.0-tts-plus | 语音合成，需先创建音色 ID |
| 个人 IP 头像/表情包 | wan2.7-image | 文生图 + 参考图编辑保持一致性 |
| 小红书封面图/文案 | qwen3.7-plus + wan2.7-image | 标题渲染进画面 |
| 短剧脚本 | — | 干货稿改分镜 |
| 商品图变展示视频 | happyhorse-1.1-i2v | 主体锁定，仅光影流转 |
| 图生视频精准控运动 | happyhorse-1.1-i2v | 用数字约束位移百分比 |
| 人物一致性换装组照 | wan2.7-image | 身份锁定写在第一句 |

### 资料与数据处理

抽取、分析、归档一次完成，共 12 个玩法：

| 玩法 | 核心模型 | 简述 |
|------|---------|------|
| 产线质检 | qwen4-max | 参照图 + 视频逐件比对 |
| 异构任务台账 | model=auto | 20 种任务一个入口全收 |
| 表格分析 | qwen3.7-plus | 只发样本让模型写脚本，数据留本地 |
| 网页提数 | qwen3.7-plus | web_extractor 抓正文按字段成表 |
| 合同体检 | qwen3.8-max | 关联条款串联找组合型风险 |
| 票据/文档识别归档 | qwen3.7-plus | 视觉 OCR → JSON + 归档文件名 |
| 跨境选品 | qwen3.7-plus | 识图 + 利润试算 + 合规质检 |
| 长文秒读问答 | qwen3.7-plus | 长上下文摄入→速读→追问 |
| 个人知识库问答 | qwen3.7-plus | RAG 三段式（改写→召回→精排） |
| 周报汇总 | qwen3.8-flash | 邮件→四列进度表 |
| 长图变数据 | qwen3.8-flash | 促销图抽字段 + 文案风险初筛 |
| 视频摘要 | qwen3.8-flash | 按时间线拆片段逐段摘要 |

### 生活娱乐

共 8 个玩法，包括截图查证（model=auto）、虚拟代言人口播（wan3.0-video）、老照片修复（wan2.7-image）、OpenClaw 任务管家、周末出游规划、父母用药管家、居家安全排查、时光影像信等。

### 求职职场

共 5 个玩法：简历诊断、AI 面试教练（qwen3.7-max 多轮对话）、三维 CAD 建模、教育社群群日报、交互式教育解题。

## 涉及模型一览

| 模型 | 模态 | 典型用途 |
|------|------|---------|
| `qwen3.8-max` | 文本（深度思考） | 复杂推理、安全审计、文档驱动开发、合同体检 |
| `qwen3.7-max` | 文本 | Qoder 编码、面试教练、多步编排 |
| `qwen3.7-plus` | 文本 + 视觉理解 | 界面体检、OCR、识图、长文问答、RAG |
| `qwen3.8-flash` | 文本 + 视觉理解 | 命令预检、commit 拆分、代码评审、视频摘要 |
| `qwen4-max` | 视觉理解 | 合规闸门、产线质检（高精度视觉判定） |
| `model=auto` | 智能路由 | 按请求自动匹配底层能力，兼顾效果与成本 |
| `wan2.7-image` | 图像生成/编辑 | 文生图、参考图编辑（换装/修复/表情包） |
| `wan3.0-video` | 视频生成 | 文生视频（30 秒 1080P）、first_frame 口播 |
| `happyhorse-1.1-t2v` | 文生视频 | 5 秒 720P 动画 |
| `happyhorse-1.1-i2v` | 图生视频 | 商品展示、运动控制 |
| `qwen-audio-3.0-tts-plus` | 语音合成 | 配音，需先创建音色 ID |

> **注意**：`qwen-audio-3.0-tts-plus` 没有内置系统音色，必须先用音色克隆或音色设计接口创建音色 ID 再传入。若想直接用系统音色，可改用 `cosyvoice-v3-flash`。详见 [睡前故事配音](../../raw/_short/token-plan-playbook-bedtime-story-tts-1cff107f4ff37a83.md)。

## 关键参数与使用模式

### enable_thinking 开关

`qwen3.8-flash` 默认开启思考模式。对于需要快速响应的场景（命令预检、commit 拆分），建议关闭：

```json
{
  "model": "qwen3.8-flash",
  "enable_thinking": false
}
```

OpenAI 兼容模式下，`enable_thinking` 放在请求体顶层。代码评审玩法实测了开/关两种模式的差异：关思考适合提交前秒级预筛，开思考用于合并前深度审查。参见 [命令预检 · 执行前先过一道风险检查](../../raw/token-plan-user-guide/token-plan-playbook-overview-root/token-plan-playbook-coding/token-plan-playbook-cmd-guard.md) 和 [代码评审 · PR 合并前先过一遍 diff](../../raw/_short/token-plan-playbook-code-review-6207a5946b902e22.md)。

### model=auto 智能路由

个人版提供 `model=auto` 入口，按请求内容自动匹配底层能力（文本、图片理解、联网搜索），无需手动选模型。实测 20 个异构任务全部完成，支持 Responses API。参见 [异构任务台账 · 一个入口全收](../../raw/_short/token-plan-playbook-auto-mixed-tasks-913c741511d3e70d.md)。

### 视频生成参数

| 参数 | 说明 |
|------|------|
| `duration` | 时长（秒），如 5、15、30 |
| `resolution` | 分辨率，如 720P、1080P |
| `ratio` | 画面比例，如 16:9 |
| `--watermark false` | 关闭"AI 生成"水印 |
| `--async` | 异步模式，先取 task_id 再轮询 |

30 秒 1080P 长片生成时长在十分钟量级，务必使用 `--async` 避免客户端超时。首帧图若带水印会原样带入视频，图片和视频都需关水印。

### 工具集成

部分玩法依赖特定工具或 API 能力：

- **Qoder**：IDE 内对话式编码，支持读入现有代码增量开发
- **OpenClaw**：智能体工具，自动编排文本、图片生成与联网搜索
- **web_search**：联网搜索，由模型在支持的适配工具内自动触发
- **web_extractor**：网页抓取，取正文全文（比联网搜索更准确）
- **code_interpreter**：代码解释器，用于精确计算

## 消耗与成本控制

- **文本模型**：消耗与输入长度正相关。存量代码开发需读入全文，代码库越大单轮输入越高
- **视觉理解**：图片/视频转成 image_tokens 计入输入，尺寸越大消耗越多。多张图建议逐张提问
- **图像生成**：带参考图编辑时，参考图输入是消耗大头，比纯文生图明显更贵
- **视频生成**：消耗显著高于文本和图片，随时长与分辨率上升。异步任务完成后统一结算
- **语音合成**：按字符数计量，与文本模型 tokens 口径不同

**通用建议**：首次试跑用较短时长和较低分辨率（如 5 秒 / 720P），在控制台"用量详情"确认单次消耗后再增加用量。

## 限制与注意事项

1. **数据安全**：代码、合同等敏感内容进上下文意味着发送到服务端。真实密钥、内网地址、客户数据请替换为占位符再提交
2. **表格分析正确用法**：不要把整表塞给模型，只发表头与样本让它写脚本，数据留在本地跑——省钱、不外传、可复用
3. **图生视频稳定性**：运动控制是最不稳的部分，同一提示词多跑几次结果有差异。验收要看相对参照物有没有真实位移，首帧务必放等距参照物
4. **人物一致性**：身份锁定必须写在提示词最前面；多套造型每次都用同一张原始参考图，不要拿上一张产出继续改，否则误差逐张累积
5. **商品视频**：让商品旋转/移动最容易崩，产品完全锁定、只让光影流动反而最稳。带文字/logo 的包装建议后期叠回真实产品图
6. **医疗/法律/安全类玩法**：仅作辅助参考，不替代专业判断。用药管家只做时间提醒不提供用药建议，居家安全排查不替代持证人员检测，合同体检不构成法律意见
7. **合规**：用真人照片做换装务必获得本人同意，不得用于伪造身份或误导性宣传
8. **所有产出均为 AI 生成**：仅供参考，不构成效果承诺；实际产出效果与 Credits 消耗以控制台"用量详情"为准

## 来源文档

- [玩法概览](../../raw/token-plan-user-guide/token-plan-playbook-overview-root/token-plan-playbook-overview.md) · [官网](https://help.aliyun.com/zh/model-studio/token-plan-playbook-overview)
- [AI Coding / 开发](../../raw/token-plan-user-guide/token-plan-playbook-overview-root/token-plan-playbook-coding.md) · [官网](https://help.aliyun.com/zh/model-studio/token-plan-playbook-coding)
- [合规闸门 · 改前改后各截一张图](../../raw/_short/token-plan-playbook-compliance-gate-8536197a9114aeab.md) · [官网](https://help.aliyun.com/zh/model-studio/token-plan-playbook-compliance-gate)
- [AI Coding · 给现有系统加功能](../../raw/_short/token-plan-playbook-ai-coding-feature-e154a3b75b51dad5.md) · [官网](https://help.aliyun.com/zh/model-studio/token-plan-playbook-ai-coding-feature)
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
- [商品图变展示视频 · 静图秒变主图短视频](../../raw/_short/token-plan-playbook-product-video-c4f20a17c5e5038f.md) · [官网](https://help.aliyun.com/zh/model-studio/token-plan-playbook-product-video)
- [让人物动起来 · 图生视频精准控运动](../../raw/_short/token-plan-playbook-motion-control-2a1315caacc167b5.md) · [官网](https://help.aliyun.com/zh/model-studio/token-plan-playbook-motion-control)
- [人物一致性换装组照 · 锁住这张脸，只换衣服和场景](../../raw/_short/token-plan-playbook-outfit-change-6fe25554acf7440f.md) · [官网](https://help.aliyun.com/zh/model-studio/token-plan-playbook-outfit-change)
- [资料与数据处理](../../raw/token-plan-user-guide/token-plan-playbook-overview-root/token-plan-playbook-data.md) · [官网](https://help.aliyun.com/zh/model-studio/token-plan-playbook-data)
- [Qoder 搭个人小工具](../../raw/token-plan-user-guide/token-plan-playbook-overview-root/token-plan-playbook-coding/token-plan-playbook-qoder-tool.md) · [官网](https://help.aliyun.com/zh/model-studio/token-plan-playbook-qoder-tool)
- [异构任务台账 · 一个入口全收](../../raw/_short/token-plan-playbook-auto-mixed-tasks-913c741511d3e70d.md) · [官网](https://help.aliyun.com/zh/model-studio/token-plan-playbook-auto-mixed-tasks)
- [表格分析 · 脏数据出结论](../../raw/_short/token-plan-playbook-sheet-analysis-469d63b26deef69d.md) · [官网](https://help.aliyun.com/zh/model-studio/token-plan-playbook-sheet-analysis)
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
- [品牌虚拟代言人 · 一张形象图出 15 秒口播成片](../../raw/_short/token-plan-playbook-brand-spokesperson-5e3affba92899eba.md) · [官网](https://help.aliyun.com/zh/model-studio/token-plan-playbook-brand-spokesperson)
- [老照片修复上色 / 证件照换装](../../raw/token-plan-user-guide/token-plan-playbook-overview-root/token-plan-playbook-life/token-plan-playbook-old-photo.md) · [官网](https://help.aliyun.com/zh/model-studio/token-plan-playbook-old-photo)
- [OpenClaw 个人任务管家](../../raw/_short/token-plan-playbook-openclaw-agent-9d910d09586aa9a6.md) · [官网](https://help.aliyun.com/zh/model-studio/token-plan-playbook-openclaw-agent)
- [一句话规划周末出游 · 多步 Agent](../../raw/_short/token-plan-playbook-weekend-planner-d325843fb938098a.md) · [官网](https://help.aliyun.com/zh/model-studio/token-plan-playbook-weekend-planner)
- [父母用药管家 · 服药 / 开药双提醒](../../raw/token-plan-user-guide/token-plan-playbook-overview-root/token-plan-playbook-life/token-plan-playbook-med-reminder.md) · [官网](https://help.aliyun.com/zh/model-studio/token-plan-playbook-med-reminder)
- [居家安全 · 拍张照排查隐患](../../raw/token-plan-user-guide/token-plan-playbook-overview-root/token-plan-playbook-life/token-plan-playbook-home-hazard.md) · [官网](https://help.aliyun.com/zh/model-studio/token-plan-playbook-home-hazard)
- [时光影像信 · 把想说的话做成会动、能听的一封信](../../raw/token-plan-user-guide/token-plan-playbook-overview-root/token-plan-playbook-life/token-plan-playbook-photo-letter.md) · [官网](https://help.aliyun.com/zh/model-studio/token-plan-playbook-photo-letter)
- [求职职场](../../raw/token-plan-user-guide/token-plan-playbook-overview-root/token-plan-playbook-career.md) · [官网](https://help.aliyun.com/zh/model-studio/token-plan-playbook-career)
- [产线质检 · 视频看一遍逐件判定](../../raw/_short/token-plan-playbook-production-line-qc-a20f438fb3424ba4.md) · [官网](https://help.aliyun.com/zh/model-studio/token-plan-playbook-production-line-qc)
- [AI 面试教练 · 出题追问打分](../../raw/_short/token-plan-playbook-interview-coach-55ec312f60d5cb25.md) · [官网](https://help.aliyun.com/zh/model-studio/token-plan-playbook-interview-coach)
- [教育社群故事化群日报](../../raw/_short/token-plan-playbook-group-daily-report-2a0de664d878af72.md) · [官网](https://help.aliyun.com/zh/model-studio/token-plan-playbook-group-daily-report)
- [交互式教育解题 · 一题变讲解网页](../../raw/token-plan-user-guide/token-plan-playbook-overview-root/token-plan-playbook-career/token-plan-playbook-edu-solver.md) · [官网](https://help.aliyun.com/zh/model-studio/token-plan-playbook-edu-solver)
- [短剧脚本 · 把干货稿改成能拍的分镜](../../raw/_short/token-plan-playbook-drama-script-32b767e255cc1c6a.md) · [官网](https://help.aliyun.com/zh/model-studio/token-plan-playbook-drama-script)
- [简历诊断 · 按 JD 改写](../../raw/_short/token-plan-playbook-resume-doctor-b470a9b687423f13.md) · [官网](https://help.aliyun.com/zh/model-studio/token-plan-playbook-resume-doctor)
- [三维 CAD 建模 · 出 STEP/STL 文件](../../raw/token-plan-user-guide/token-plan-playbook-overview-root/token-plan-playbook-career/token-plan-playbook-cad-3d.md) · [官网](https://help.aliyun.com/zh/model-studio/token-plan-playbook-cad-3d)


