<div align="center">

<img src="https://img.alicdn.com/imgextra/i4/O1CN01VWH9Nq1SfXnTTVTCw_!!6000000002274-2-tps-1915-821.png" alt="Aliyun Model Studio AI Skills"  />

**The official Agent Skills collection for Aliyun Model Studio (DashScope) AI Platform**

[![Agent Skills](https://img.shields.io/badge/Agent%20Skills-compatible-brightgreen.svg)](https://agentskills.io)
[![Node.js](https://img.shields.io/badge/node-%3E%3D18-brightgreen)](https://nodejs.org)
[![License](https://img.shields.io/badge/license-Apache%202.0-blue)](LICENSE)

[Aliyun Model Studio CLI Site](https://bailian.console.aliyun.com/cli?source_channel=cli_github&) · [中文](./README.zh.md) · [API Documentation](https://help.aliyun.com/zh/model-studio/) · [Get API Key](https://bailian.console.aliyun.com/cn-beijing/?source_channel=key_github&tab=app#/api-key)

</div>

This repository includes Model Studio best practice Skills organized by use case and a curated index of community Skills.

---

## Quick Start

### Bailian CLI (recommended)

[Install Bailian CLI](https://help.aliyun.com/en/model-studio/cli/installation) · [CLI reference Skills](https://github.com/modelstudioai/cli)

```bash
bl skill add --source oss --name bailian-model-recommend --agent codex --with-mcp false
```

Replace the Skill name and Agent ID as needed. This example installs the Skill files only.

### Install from GitHub

```bash
npx skills add modelstudioai/skills
```

Select your Skills when prompted. Use this method while the public registry sync is pending.

### Ask your Agent to install

> Install `<skill>` for `<agent>`. Use `bl skill add` if available.

---

## Model Studio Best Practices

### Model selection and invocation

| Skill | What it does |
| --- | --- |
| [`bailian-model-recommend`](./skills/bailian-model-recommend/SKILL.md) | Recommend a Model Studio model for a task and provide runnable sample code. |
| [`bailian-docs-llm-wiki`](./skills/bailian-docs-llm-wiki/SKILL.md) | Look up Model Studio documentation, including model specs, pricing, API parameters, and error codes. |
| [`bailian-model-fit`](./skills/bailian-model-fit/SKILL.md) | Check whether the models in use fit the workload by reviewing usage, latency, and inference logs. |
| [`decision`](./skills/decision/SKILL.md) | Use a decision model for single-choice selection, yes-or-no judgments, or graded scoring. |

### Reliability and model operations

| Skill | What it does |
| --- | --- |
| [`bailian-api-health`](./skills/bailian-api-health/SKILL.md) | Investigate failed calls, throttling, and latency using metrics, failed requests, and quotas. |
| [`bailian-eol-check`](./skills/bailian-eol-check/SKILL.md) | Compare models in use against official deprecation notices and identify replacements. |
| [`bailian-bpc-stability-triage`](./skills/bailian-bpc-stability-triage/SKILL.md) | Review failures, quotas, and alerts across an account and prioritize follow-up actions. |

### Usage and costs

| Skill | What it does |
| --- | --- |
| [`bailian-cost-check`](./skills/bailian-cost-check/SKILL.md) | Investigate billing changes and trace charges to the models, API keys, and tasks involved. |
| [`bailian-bpc-usage-report`](./skills/bailian-bpc-usage-report/SKILL.md) | Compare online model usage and postpaid charges across two periods and export an interactive offline HTML report. |
| [`bailian-bpc-free-tier`](./skills/bailian-bpc-free-tier/SKILL.md) | Check remaining free quotas, expiration dates, and which models will stop when their quota runs out. |
| [`bailian-bpc-cost-allocation`](./skills/bailian-bpc-cost-allocation/SKILL.md) | Allocate postpaid charges to teams and projects by workspace or API key ID and reconcile the bill in Excel. |

The three `bailian-bpc-*` Skills in this section require Python 3.10+ and a CLI build with the commands listed in each Skill. Cost allocation also requires `openpyxl`.

### Model fine-tuning and deployment

| Skill | What it does |
| --- | --- |
| [`bailian-ft`](./skills/bailian-ft/SKILL.md) | Prepare data, fine-tune models, track jobs, and evaluate and deploy results with the Bailian CLI. |

### Multimodal and content creation

#### Images and brand design

| Skill | What it does |
| --- | --- |
| [`bailian-bpc-ecom-scene-images`](./skills/bailian-bpc-ecom-scene-images/SKILL.md) | Create and review marketing images for accessories, clothing, shoes, and bags with optional model references. |
| [`bailian-ecommerce-images`](./skills/bailian-ecommerce-images/SKILL.md) | Design product listing images, selling-point graphics, and detail-page image sets. |
| [`bailian-poster-design`](./skills/bailian-poster-design/SKILL.md) | Plan a campaign poster's visual direction, layout, text hierarchy, and size variants. |
| [`bailian-poster-light`](./skills/bailian-poster-light/SKILL.md) | Generate one poster from an event brief and visual requirements. |
| [`bailian-brand-design-expert`](./skills/bailian-brand-design-expert/SKILL.md) | Develop brand strategy, logos, a visual identity, and an editable brand guide. |
| [`bailian-handdraw-style`](./skills/bailian-handdraw-style/SKILL.md) | Find a matching hand-drawn style and generate an illustration. |

#### Video and interactive content

| Skill | What it does |
| --- | --- |
| [`happyhorse-prompt-studio`](./skills/happyhorse-prompt-studio/SKILL.md) | Create HappyHorse 1.0 video prompts in Chinese, English, or Japanese. |
| [`spark-video`](./skills/spark-video/SKILL.md) | Produce a short film or product ad from script to final edit. |
| [`vox-video-director`](./skills/vox-video-director/SKILL.md) | Turn a topic, talking-head video, or photo into a paper-collage video with storyboards, motion, and captions. |
| [`novel-game`](./skills/novel-game/SKILL.md) | Turn a novel into a browser game with branching choices, save slots, and generated characters and cutscenes. |
| [`bailian-character-storyboard`](./skills/bailian-character-storyboard/SKILL.md) | Turn a story and character brief into character sheets and a shot-by-shot storyboard. |
| [`bailian-video-highlight`](./skills/bailian-video-highlight/SKILL.md) | Transcribe a long video, select highlights from the transcript, and produce captioned clips. |
| [`bailian-explainer-video`](./skills/bailian-explainer-video/SKILL.md) | Turn product docs, changelogs, or screenshots into a feature walkthrough with Mandarin narration. |

### RAG and knowledge bases

| Skill | What it does |
| --- | --- |
| [`paper-rag-tools`](./skills/paper-rag-tools/SKILL.md) | Find papers, ingest full texts into a Model Studio knowledge base, and retrieve relevant passages. |
| [`bailian-bpc-knowledge-rag`](./skills/bailian-bpc-knowledge-rag/SKILL.md) | Build a knowledge base from a local folder and test cross-file answers and refusals. |

### Applications and workflows

| Skill | What it does |
| --- | --- |
| [`coze-to-bailian`](./skills/coze-to-bailian/SKILL.md) | Move a Coze workflow and its knowledge-base dependencies to Model Studio, then verify the import. |

### Managed Agent

| Skill | What it does |
| --- | --- |
| [`bailian-managed-agent-workflows`](./skills/bailian-managed-agent-workflows/SKILL.md) | Choose a Managed Agent approach for a scenario, build a proof of concept, and integrate it into a workflow. |
| [`dingtalk-table-to-managed-agent`](./skills/dingtalk-table-to-managed-agent/SKILL.md) | Create Managed Agents from DingTalk AI Table records in bulk and write back the results. |
| [`aihot-dingtalk-push`](./skills/aihot-dingtalk-push/SKILL.md) | Use a Managed Agent to curate and deduplicate AI news, then send a scheduled DingTalk digest. |
| [`bailian-bpc-ma-usage`](./skills/bailian-bpc-ma-usage/SKILL.md) | Analyze usage by workspace, agent, version, or session and generate an offline HTML report. |
| [`bailian-bpc-ma-session-inspection`](./skills/bailian-bpc-ma-session-inspection/SKILL.md) | Schedule Managed Agent session checks and report errors from the past 24 hours and unresolved issues. |

### Industry and productivity

| Skill | What it does |
| --- | --- |
| [`financial-expert`](./skills/financial-expert/SKILL.md) | Use Model Studio financial MCP tools to research securities, funds, macro data, broker reports, and financial news. |
| [`financial-full-chain-analysis`](./skills/financial-full-chain-analysis/SKILL.md) | Research stocks, funds, and industries with Model Studio's financial MCP tools and produce an HTML report. |
| [`cross-border-ecommerce-product`](./skills/cross-border-ecommerce-product/SKILL.md) | Research products, competitors, and markets for Amazon and TikTok Shop using Model Studio MCP tools. |
| [`cross-border-ecommerce`](./skills/cross-border-ecommerce/SKILL.md) | Analyze TikTok Shop creators, content, and sales performance using Model Studio MCP tools. |

---

## Aliyun Bailian Curated Skills

The table below is an index of **curated community** projects verified by the Bailian team. Use the example prompts with your Agent, or install individually. The skills listed above ship with this repository.

> See [`AWESOME_SKILLS.md`](./AWESOME_SKILLS.md) for detailed descriptions and category overviews.

| Category | Skill | Example Prompt | Source |
|----------|-------|----------------|--------|
| 🛠️ Skill Management | [skill-creator](./AWESOME_SKILLS.md#skill-creator) | Write me a Claude Code skill that analyzes why pet videos go viral on Xiaohongshu | [anthropics/skills](https://github.com/anthropics/skills) |
| 🛠️ Skill Management | [find-skills](./AWESOME_SKILLS.md#find-skills) | Find me a skill for making PPTs | [vercel-labs/skills](https://github.com/vercel-labs/skills) |
| 🛠️ Skill Management | [skills-mcp](./AWESOME_SKILLS.md#skills-mcp) | Find me the latest AI skills | [skills-mcp/skills-mcp](https://github.com/skills-mcp/skills-mcp) |
| 🛠️ Skill Management | [skill-atlas](./AWESOME_SKILLS.md#skill-atlas) | Run a competitive analysis between iPhone and Xiaomi phones | [GPTtang/skill-atlas](https://github.com/GPTtang/skill-atlas) |
| 🛠️ Skill Management | [skills_repository](./AWESOME_SKILLS.md#skills_repository) | Find me a skill for project planning | [diao10/skills_repository](https://github.com/diao10/skills_repository) |
| 🛠️ Skill Management | [ai-toolkit](./AWESOME_SKILLS.md#ai-toolkit) | Create a Feishu learning doc on Cocos Creator development | [mwpgxl/ai-toolkit](https://github.com/mwpgxl/ai-toolkit) |
| 🛠️ Skill Management | [shaoqi-marketplace](./AWESOME_SKILLS.md#shaoqi-marketplace) | Do market analysis and pricing strategy for ergonomic chairs | [ceoniuer/shaoqi-marketplace](https://github.com/ceoniuer/shaoqi-marketplace) |
| 🛠️ Skill Management | [servasyy_skills](./AWESOME_SKILLS.md#servasyy_skills) | Write and lay out a WeChat article for our school anniversary | [huangserva/servasyy_skills](https://github.com/huangserva/servasyy_skills) |
| 🛠️ Skill Management | [AI-Vibe-Writing-Skills](./AWESOME_SKILLS.md#ai-vibe-writing-skills) | Rewrite this copy to remove the AI feel | [donghuixin/AI-Vibe-Writing-Skills](https://github.com/donghuixin/AI-Vibe-Writing-Skills) |
| 🛠️ Skill Management | [marketing-writer](./AWESOME_SKILLS.md#marketing-writer) | Write marketing copy for the Laifen hair dryer | [gushuaialan1/marketing-writer](https://github.com/gushuaialan1/marketing-writer) |
| 🛠️ Skill Management | [social-media-skills](./AWESOME_SKILLS.md#social-media-skills) | Plan a social media content strategy | [blacktwist/social-media-skills](https://github.com/blacktwist/social-media-skills) |
| 🛠️ Skill Management | [multi-agent-content](./AWESOME_SKILLS.md#multi-agent-content) | Use multi-agent collaboration to write a long essay on "missing home" | [gonelake/multi-agent](https://github.com/gonelake/multi-agent) |
| 🛠️ Skill Management | [finance-skills](./AWESOME_SKILLS.md#finance-skills) | Write a viral finance article on recent fund gains | [digoal/blog](https://github.com/digoal/blog/tree/master/skills) |
| 🛠️ Skill Management | [gptzero-mcp](./AWESOME_SKILLS.md#gptzero-mcp) | Check whether this text is AI-generated | [louis030195/gptzero-mcp](https://github.com/louis030195/gptzero-mcp) |
| 💻 Code Development | [mcp-builder](./AWESOME_SKILLS.md#mcp-builder) | Build me an MCP Server so Claude can call weather-related services | [anthropics/skills](https://github.com/anthropics/skills) |
| 💻 Code Development | [goframe-v2](./AWESOME_SKILLS.md#goframe-v2) | Write a login API in GoFrame v2 | [gogf/skills](https://github.com/gogf/skills) |
| 🎨 Design & Creativity | [shadcn-ui](./AWESOME_SKILLS.md#shadcn-ui) | Build a chat room page with the shadcn-ui component library | [google-labs-code/stitch-skills](https://github.com/google-labs-code/stitch-skills) |
| 🎨 Design & Creativity | [ui-ux-pro-max](./AWESOME_SKILLS.md#ui-ux-pro-max) | Design a personal blog UI in one of 50 styles | [davila7/claude-code-templates](https://github.com/davila7/claude-code-templates) |
| 🎨 Design & Creativity | [canvas-design](./AWESOME_SKILLS.md#canvas-design) | Design a visual poster themed around freedom and butterflies | [anthropics/skills](https://github.com/anthropics/skills) |
| 🎨 Design & Creativity | [frontend-design](./AWESOME_SKILLS.md#frontend-design) | Design a high-quality promotional page for a Xiaomi phone | [anthropics/skills](https://github.com/anthropics/skills) |
| 📝 Documentation | [internal-comms](./AWESOME_SKILLS.md#internal-comms) | Write a team weekly report for the first week of May 2026 | [anthropics/skills](https://github.com/anthropics/skills) |
| 📝 Documentation | [xlsx/docx/pdf/pptx](./AWESOME_SKILLS.md#office-suite-xlsx--docx--pdf--pptx) | Make a PPT on domestic indie cosmetics sales for the full year 2025 | [anthropics/skills](https://github.com/anthropics/skills) |
| 📝 Documentation | [doc-coauthoring](./AWESOME_SKILLS.md#doc-coauthoring) | Write a technical design doc — structured, produced in three stages | [anthropics/skills](https://github.com/anthropics/skills) |
| 🎬 Video Production | [spark-video](./AWESOME_SKILLS.md#spark-video) | Make a product ad video — here's the product image, with the selling point in one sentence | [JohnKeating1997/spark-video](https://github.com/JohnKeating1997/spark-video) |
| 🎬 Video Production | [shanyin-screenwriting-master](./AWESOME_SKILLS.md#shanyin-screenwriting-master) | Make a live-action video of the Little Red Riding Hood story | [Shanyin-ai/shanyin-screenwriting-master](https://github.com/Shanyin-ai/shanyin-screenwriting-master) |
| 🧪 Testing & Quality | [e2e-testing](./AWESOME_SKILLS.md#e2e-testing) | Write e2e tests covering signup → login → browsing → cart → checkout | [affaan-m/everything-claude-code](https://github.com/affaan-m/everything-claude-code) |

---

## License

This repository's code is released under the [Apache-2.0](./LICENSE) license.

## 📖 Full Tutorial

Step-by-step setup, hands-on walkthroughs, and end-to-end examples are on our docs site:

**[modelstudioai.github.io/guide/](https://modelstudioai.github.io/guide/)**

---

> **Disclaimer** — These skills instruct your Agent to call DashScope / Bailian APIs via `bl` on your behalf, billed to your Alibaba Cloud account. Generated content may be inaccurate — review before use. Keep your API key secure. This project is provided as-is, without warranties.

*Maintained by the Aliyun Bailian team. We respect the copyrights and licenses of each Skill's upstream author; all references retain the original License and Attribution. If you find any content infringing or inappropriate, please file an Issue to contact us.*
