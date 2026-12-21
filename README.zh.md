<div align="center">

<img src="https://img.alicdn.com/imgextra/i4/O1CN01VWH9Nq1SfXnTTVTCw_!!6000000002274-2-tps-1915-821.png" alt="Aliyun Model Studio AI Skills"  />

**阿里云百炼 (DashScope) AI 平台官方 Agent 技能集**

[![Agent Skills](https://img.shields.io/badge/Agent%20Skills-compatible-brightgreen.svg)](https://agentskills.io)
[![Node.js](https://img.shields.io/badge/node-%3E%3D18-brightgreen)](https://nodejs.org)
[![License](https://img.shields.io/badge/license-Apache%202.0-blue)](LICENSE)

[阿里云百炼 CLI 官方主页](https://bailian.console.aliyun.com/cli?source_channel=cli_github&) · [English](./README.md) · [API 文档](https://help.aliyun.com/zh/model-studio/) · [获取 API Key](https://bailian.console.aliyun.com/cn-beijing/?source_channel=key_github&tab=app#/api-key)

</div>

本仓库收录按使用场景组织的百炼最佳实践 Skills，以及经百炼团队验证的社区精选 Skills。

---

## 快速开始

### 百炼 CLI（推荐）

[安装百炼 CLI](https://help.aliyun.com/zh/model-studio/cli/installation) · [CLI 说明书 Skills](https://github.com/modelstudioai/cli)

```bash
bl skill add --source oss --name bailian-model-recommend --agent codex --with-mcp false
```

按需替换 Skill 名称和 Agent ID。示例仅安装 Skill 文件。

### 从 GitHub 安装

```bash
npx skills add modelstudioai/skills
```

按提示选择 Skill。适用于公开 Registry 尚未同步的条目。

### 让 Agent 安装

> 请把 `<skill>` 安装到 `<agent>`，优先使用 `bl skill add`。

---

## 百炼最佳实践 Skills

### 模型选型与调用

| Skill | 用途 |
| --- | --- |
| [`bailian-model-recommend`](./skills/bailian-model-recommend/SKILL.md) | 按场景推荐百炼模型，并提供可运行的调用示例。 |
| [`bailian-docs-llm-wiki`](./skills/bailian-docs-llm-wiki/SKILL.md) | 查阅百炼文档，包括模型规格、价格、API 参数和错误码。 |
| [`bailian-model-fit`](./skills/bailian-model-fit/SKILL.md) | 结合调用量、延迟和推理日志，判断在用模型是否适合当前任务。 |
| [`decision`](./skills/decision/SKILL.md) | 用决策模型做候选单选、是非判断或分级评分。 |

### 稳定性诊断与模型运维

| Skill | 用途 |
| --- | --- |
| [`bailian-api-health`](./skills/bailian-api-health/SKILL.md) | 结合指标、失败请求和配额排查调用失败、限流和延迟。 |
| [`bailian-eol-check`](./skills/bailian-eol-check/SKILL.md) | 比对在用模型与官方下线公告，给出预警和替换建议。 |
| [`bailian-bpc-stability-triage`](./skills/bailian-bpc-stability-triage/SKILL.md) | 汇总账号内的模型失败、配额和告警，给出按优先级排列的排查建议。 |

### 用量与费用分析

| Skill | 用途 |
| --- | --- |
| [`bailian-cost-check`](./skills/bailian-cost-check/SKILL.md) | 排查账单变化和费用归属，定位相关模型、API Key 和任务。 |
| [`bailian-bpc-usage-report`](./skills/bailian-bpc-usage-report/SKILL.md) | 对比两期在线模型用量和后付费账单，找出费用增减最多的模型，生成离线交互式 HTML 报告。 |
| [`bailian-bpc-free-tier`](./skills/bailian-bpc-free-tier/SKILL.md) | 检查免费额度余额、到期日和用完即停状态，识别可能产生费用或中断调用的模型。 |
| [`bailian-bpc-cost-allocation`](./skills/bailian-bpc-cost-allocation/SKILL.md) | 按工作空间或 API Key ID 将后付费账单分摊到团队和项目，生成 Excel 对账表。 |

以上三个 `bailian-bpc-*` Skill 需要 Python 3.10 及以上版本，分账还需安装 `openpyxl`。运行前请按各自的说明检查本机 CLI 是否包含所需命令。

### 模型精调与部署

| Skill | 用途 |
| --- | --- |
| [`bailian-ft`](./skills/bailian-ft/SKILL.md) | 用百炼 CLI 准备数据、精调模型、跟踪任务并评测和部署训练产物。 |

### 多模态与内容创作

#### 图像与品牌设计

| Skill | 用途 |
| --- | --- |
| [`bailian-bpc-ecom-scene-images`](./skills/bailian-bpc-ecom-scene-images/SKILL.md) | 用配饰、服装、鞋包参考图制作电商营销图，支持模特参考和逐图审核。 |
| [`bailian-ecommerce-images`](./skills/bailian-ecommerce-images/SKILL.md) | 按商品和品牌要求制作主图、卖点图和详情页套图。 |
| [`bailian-poster-design`](./skills/bailian-poster-design/SKILL.md) | 规划活动海报的主视觉、构图、文字层级和多尺寸版本。 |
| [`bailian-poster-light`](./skills/bailian-poster-light/SKILL.md) | 按活动主题和视觉要求生成一张海报。 |
| [`bailian-brand-design-expert`](./skills/bailian-brand-design-expert/SKILL.md) | 分阶段完成品牌策略、Logo、视觉识别和可编辑品牌手册。 |
| [`bailian-handdraw-style`](./skills/bailian-handdraw-style/SKILL.md) | 匹配手绘风格并生成插画。 |

#### 视频与互动内容

| Skill | 用途 |
| --- | --- |
| [`happyhorse-prompt-studio`](./skills/happyhorse-prompt-studio/SKILL.md) | 按场景生成中、英、日三语 HappyHorse 1.0 视频提示词。 |
| [`spark-video`](./skills/spark-video/SKILL.md) | 从剧本到成片制作短剧和产品广告，包含分镜、生成、审片与剪辑。 |
| [`vox-video-director`](./skills/vox-video-director/SKILL.md) | 把主题、口播或照片做成纸质拼贴风格视频，包含分镜、动效和字幕。 |
| [`novel-game`](./skills/novel-game/SKILL.md) | 把小说改编成可存档的互动网页游戏，生成角色立绘和过场素材。 |
| [`bailian-character-storyboard`](./skills/bailian-character-storyboard/SKILL.md) | 根据故事和角色要求制作人物设定表与连续镜头分镜。 |
| [`bailian-video-highlight`](./skills/bailian-video-highlight/SKILL.md) | 转写长视频，从字幕中定位高光并剪成带字幕的片段。 |
| [`bailian-explainer-video`](./skills/bailian-explainer-video/SKILL.md) | 将产品文档、更新记录或截图制作成带中文配音的功能讲解视频。 |

### RAG / 知识库

| Skill | 用途 |
| --- | --- |
| [`paper-rag-tools`](./skills/paper-rag-tools/SKILL.md) | 检索论文，将全文导入百炼知识库并检索相关内容。 |
| [`bailian-bpc-knowledge-rag`](./skills/bailian-bpc-knowledge-rag/SKILL.md) | 用本地文件夹建问答知识库，验证跨文件问答和拒答效果。 |

### 应用与工作流

| Skill | 用途 |
| --- | --- |
| [`coze-to-bailian`](./skills/coze-to-bailian/SKILL.md) | 将扣子工作流及其依赖的知识库迁到百炼，并验证导入结果。 |

### Managed Agent

| Skill | 用途 |
| --- | --- |
| [`bailian-managed-agent-workflows`](./skills/bailian-managed-agent-workflows/SKILL.md) | 按场景选择托管 Agent 方案、搭建 PoC，并接入业务流程。 |
| [`dingtalk-table-to-managed-agent`](./skills/dingtalk-table-to-managed-agent/SKILL.md) | 从钉钉多维表批量创建托管 Agent，并回填结果。 |
| [`aihot-dingtalk-push`](./skills/aihot-dingtalk-push/SKILL.md) | 用托管 Agent 筛选和去重 AI 资讯，定时推送到钉钉。 |
| [`bailian-bpc-ma-usage`](./skills/bailian-bpc-ma-usage/SKILL.md) | 按工作空间、Agent、版本或会话分析用量，生成离线 HTML 报告。 |
| [`bailian-bpc-ma-session-inspection`](./skills/bailian-bpc-ma-session-inspection/SKILL.md) | 定时巡检托管 Agent 会话，汇总过去 24 小时的异常和当前待处理事项。 |

### 行业应用与通用办公

| Skill | 用途 |
| --- | --- |
| [`financial-expert`](./skills/financial-expert/SKILL.md) | 用百炼金融 MCP 查询证券、基金、宏观数据、研报和财经新闻。 |
| [`financial-full-chain-analysis`](./skills/financial-full-chain-analysis/SKILL.md) | 用百炼金融 MCP 研究个股、基金和产业，并输出 HTML 报告。 |
| [`cross-border-ecommerce-product`](./skills/cross-border-ecommerce-product/SKILL.md) | 用百炼 MCP 分析亚马逊和 TikTok Shop 的商品、竞品和市场。 |
| [`cross-border-ecommerce`](./skills/cross-border-ecommerce/SKILL.md) | 用百炼 MCP 分析 TikTok Shop 的达人、内容和带货表现。 |

---

## 阿里云百炼精选技能

下表为百炼团队验证的**社区精选**项目索引。可直接对 Agent 说示例话术，或用安装命令单独引入。上方列出本仓库随附的技能。

> 详细说明与分组介绍见 [`AWESOME_SKILLS.md`](./AWESOME_SKILLS.md)。

| 分类 | 技能 | 一句话调用示例 | 来源 |
|------|------|----------------|------|
| 🛠️ 技能管理 | [skill-creator](./AWESOME_SKILLS.md#skill-creator) | 帮我写一个分析小红书萌宠类视频热度排行原因的 Claude Code skill | [anthropics/skills](https://github.com/anthropics/skills) |
| 🛠️ 技能管理 | [find-skills](./AWESOME_SKILLS.md#find-skills) | 帮我找一个可以做 ppt 的 skill | [vercel-labs/skills](https://github.com/vercel-labs/skills) |
| 🛠️ 技能管理 | [skills-mcp](./AWESOME_SKILLS.md#skills-mcp) | 帮我查找最新的 AI 技能 | [skills-mcp/skills-mcp](https://github.com/skills-mcp/skills-mcp) |
| 🛠️ 技能管理 | [skill-atlas](./AWESOME_SKILLS.md#skill-atlas) | 帮我做 iPhone 和小米手机的竞品分析 | [GPTtang/skill-atlas](https://github.com/GPTtang/skill-atlas) |
| 🛠️ 技能管理 | [skills_repository](./AWESOME_SKILLS.md#skills_repository) | 帮我查找有没有能做项目规划的 skill | [diao10/skills_repository](https://github.com/diao10/skills_repository) |
| 🛠️ 技能管理 | [ai-toolkit](./AWESOME_SKILLS.md#ai-toolkit) | 帮我创建一篇关于 cocos creator 开发的飞书学习文档 | [mwpgxl/ai-toolkit](https://github.com/mwpgxl/ai-toolkit) |
| 🛠️ 技能管理 | [shaoqi-marketplace](./AWESOME_SKILLS.md#shaoqi-marketplace) | 帮我做人体工学椅相关的市场分析和定价策略 | [ceoniuer/shaoqi-marketplace](https://github.com/ceoniuer/shaoqi-marketplace) |
| 🛠️ 技能管理 | [servasyy_skills](./AWESOME_SKILLS.md#servasyy_skills) | 帮我写一篇关于校庆的公众号文章并排版 | [huangserva/servasyy_skills](https://github.com/huangserva/servasyy_skills) |
| 🛠️ 技能管理 | [AI-Vibe-Writing-Skills](./AWESOME_SKILLS.md#ai-vibe-writing-skills) | 帮我为这段文案消除 AI 味 | [donghuixin/AI-Vibe-Writing-Skills](https://github.com/donghuixin/AI-Vibe-Writing-Skills) |
| 🛠️ 技能管理 | [marketing-writer](./AWESOME_SKILLS.md#marketing-writer) | 帮我给莱芬吹风机写一篇营销文案 | [gushuaialan1/marketing-writer](https://github.com/gushuaialan1/marketing-writer) |
| 🛠️ 技能管理 | [social-media-skills](./AWESOME_SKILLS.md#social-media-skills) | 帮我规划社交媒体内容策略 | [blacktwist/social-media-skills](https://github.com/blacktwist/social-media-skills) |
| 🛠️ 技能管理 | [multi-agent-content](./AWESOME_SKILLS.md#multi-agent-content) | 帮我用多代理协作写一篇关于「思念家乡」的长文 | [gonelake/multi-agent](https://github.com/gonelake/multi-agent) |
| 🛠️ 技能管理 | [finance-skills](./AWESOME_SKILLS.md#finance-skills) | 帮我写一篇近期基金涨幅话题的财经爆款 | [digoal/blog](https://github.com/digoal/blog/tree/master/skills) |
| 🛠️ 技能管理 | [gptzero-mcp](./AWESOME_SKILLS.md#gptzero-mcp) | 帮我检测这段文字是不是 AI 生成的 | [louis030195/gptzero-mcp](https://github.com/louis030195/gptzero-mcp) |
| 💻 代码开发 | [mcp-builder](./AWESOME_SKILLS.md#mcp-builder) | 帮我写一个 MCP Server，让 Claude 能调用天气相关服务 | [anthropics/skills](https://github.com/anthropics/skills) |
| 💻 代码开发 | [goframe-v2](./AWESOME_SKILLS.md#goframe-v2) | 帮我用 GoFrame v2 写一个登录的 API 接口 | [gogf/skills](https://github.com/gogf/skills) |
| 🎨 设计创意 | [shadcn-ui](./AWESOME_SKILLS.md#shadcn-ui) | 帮我用 shadcn-ui 组件库搭建聊天室页面 | [google-labs-code/stitch-skills](https://github.com/google-labs-code/stitch-skills) |
| 🎨 设计创意 | [ui-ux-pro-max](./AWESOME_SKILLS.md#ui-ux-pro-max) | 帮我设计个人博客的网站 UI，要 50 种风格之一 | [davila7/claude-code-templates](https://github.com/davila7/claude-code-templates) |
| 🎨 设计创意 | [canvas-design](./AWESOME_SKILLS.md#canvas-design) | 帮我设计一幅自由与蝴蝶为主题的视觉海报 | [anthropics/skills](https://github.com/anthropics/skills) |
| 🎨 设计创意 | [frontend-design](./AWESOME_SKILLS.md#frontend-design) | 帮我做一个小米手机的宣传页面，要有高设计品质 | [anthropics/skills](https://github.com/anthropics/skills) |
| 📝 文档写作 | [internal-comms](./AWESOME_SKILLS.md#internal-comms) | 帮我写个 2026 年 5 月份第一周的团队周报 | [anthropics/skills](https://github.com/anthropics/skills) |
| 📝 文档写作 | [xlsx/docx/pdf/pptx](./AWESOME_SKILLS.md#office-suite-xlsx--docx--pdf--pptx) | 帮我做个 2025 年一整年国产自研化妆品销量的 PPT | [anthropics/skills](https://github.com/anthropics/skills) |
| 📝 文档写作 | [doc-coauthoring](./AWESOME_SKILLS.md#doc-coauthoring) | 帮我写一份技术方案：结构化文档，经三阶段产出 | [anthropics/skills](https://github.com/anthropics/skills) |
| 🎬 影视创作 | [spark-video](./AWESOME_SKILLS.md#spark-video) | 帮我做一个产品广告视频，产品图在这里，卖点用一句话描述 | [JohnKeating1997/spark-video](https://github.com/JohnKeating1997/spark-video) |
| 🎬 影视创作 | [shanyin-screenwriting-master](./AWESOME_SKILLS.md#shanyin-screenwriting-master) | 帮我做一个真人版的小红帽的故事视频 | [Shanyin-ai/shanyin-screenwriting-master](https://github.com/Shanyin-ai/shanyin-screenwriting-master) |
| 🧪 测试质量 | [e2e-testing](./AWESOME_SKILLS.md#e2e-testing) | 帮我写 e2e 测试，覆盖用户注册→登录→浏览→购物车→下单的完整流程 | [affaan-m/everything-claude-code](https://github.com/affaan-m/everything-claude-code) |

---

## 许可证

本仓库代码以 [Apache-2.0](./LICENSE) 协议发布。

## 📖 完整教程

从注册到实战、Skill 加载、跨 AI Agent 框架使用，完整的中文教程在文档站：

**[modelstudioai.github.io/guide/](https://modelstudioai.github.io/guide/)**

---

> **免责声明** — 本仓库技能会指导 Agent 通过 `bl` 代你调用 DashScope / 百炼 API，费用由你的阿里云账号承担。生成内容可能不准确，使用前请自行核对。请妥善保管 API Key。本项目按「现状」提供，不作任何担保。

*由阿里云百炼团队精心维护。我们尊重每个 Skill 上游作者的版权与授权，所有引用均保留原始 License 与 Attribution。如发现内容侵权或表达不当，请提交 Issue 与我们联系。*
