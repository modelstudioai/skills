# agent governance

agent governance 是百炼平台面向 AI Agent 全生命周期提供的治理能力集合，涵盖可观测性、可评测性、可优化性与安全性四大支柱。它不依赖特定开发框架，基于 OpenTelemetry GenAI 标准实现链路接入，支持从开发调试、线上运行到持续迭代的闭环管理。核心能力由 Evolution（观测/评测/优化/自进化）和 Security（默认防护+高级策略）两大子系统构成。

## 支持的模型/功能

- **Evolution** 提供四大核心能力：  
  - **应用观测**：支持 Agent 1.0、Agent 2.0 和工作流应用的全链路 Trace 可视化，覆盖 Prompt 解析、模型调用、工具执行、记忆读写等环节；但[暂不支持通过 Assistant API 创建的智能体](../../raw/application-user-guide/agent-governance/agenteval/agenteval-observability/agenteval-observation.md)。  
  - **应用评测**：支持文本、轨迹、多模态三类评测对象，提供预置评估器（如轨迹准确性、图片指令遵循）及自定义 LLM/Code 评估器；评测集需[发布后才能用于评测任务](../../raw/_short/agenteval-evaluation-set-946c810bda606877.md#h-agenteval-set-publish)。  
  - **应用优化**：支持基于调试对话、人工反馈、优质评测数据的 Prompt 多版本对比与智能优化；优化结果需人工确认后才写入编辑区，**不会自动发布应用**。  
  - **自进化**：支持定时或按需触发的自动化 Prompt/Skill 进化，需关联已发布的百炼智能体应用；一个智能体只能关联一个进化项目。  

- **Security** 提供分层防护能力：  
  - **默认防护**：随 Agent 使用模块（如 RAG、Memory）自动生效，覆盖内容安全 I/O、Skill 静态扫描、上传文件预扫描等，无需开通。  
  - **高级防护**：7 项可选策略（如提示词攻击、敏感数据外泄），需服务授权后开通，当前限时免费；配置后对账号下**全部 Agent 全局生效**，不区分业务空间 [原文标题](../../raw/application-user-guide/agent-governance/security-guide/section-adv/policy.md)。

> **注意**：文档 4 与文档 9 均指出应用观测“暂不支持 Assistant API 创建的智能体”，但文档 9 明确列出支持类型为“智能体应用（包含 Agent 1.0 和 Agent 2.0）、工作流应用”，而文档 4 补充说明“暂不支持通过 Assistant API 创建的智能体”。二者一致，无矛盾。  
> **注意**：文档 7（进化项目）提到“限时免费期间，每个客户每日可分析的进化案例数有上限”，而文档 28（安全策略）称高级防护“当前处于限时免费阶段”——两者免费范围不同，需分别关注配额与策略开通状态。

## 关键参数

| 功能 | 参数 | 说明 |
|------|------|------|
| **自进化** | `案例上限` | 单次定时任务最多分析的调用案例数（如填 200，则随机抽取最多 200 条）；影响分析深度与资源消耗 [原文标题](../../raw/application-user-guide/agent-governance/agenteval/agenteval-self-evolution/agenteval-self-evolution-projects.md)。 |
| **应用观测** | `触发周期` | 定时观测的频率（每天/每周），决定数据同步窗口（如设为每天 08:00，则分析前一日 00:00–24:00 的调用）。 |
| **评测任务** | `评估器变量映射` | 必须将评估器所有变量映射到评测集字段或应用输出，且**数据类型必须严格一致**（如轨迹类型变量不可映射到 String 字段）；否则无法保存配置。 |
| **安全策略** | `风险等级` | 风险事件按置信度与危害程度划分为高/中/低三档；仅开通安全策略后，[风险与审计页面](../../raw/application-user-guide/agent-governance/security-guide/section-adv/audit.md)才会有数据。 |

## 使用方式

1. **接入准备**：  
   - 观测：首次使用需在[应用观测配置](../../raw/application-user-guide/agent-governance/agenteval/agenteval-observability/agenteval-observation.md#h-agenteval-obs-prereq)中授权 OpenTelemetry 服务角色、开通服务并初始化 LogStore（主账号操作）。  
   - 安全：默认防护自动生效；高级防护需在 Security 控制台完成服务授权并开通策略。  

2. **核心流程**（以 Evolution 为例）：  
   - **观测**：在应用列表点击“开启观测” → 输入测试问题 → 进入 Trace 列表核对数据 → 可导出 JSONL/EXCEL 或[添加到评测集](../../raw/application-user-guide/agent-governance/agenteval/agenteval-observability/agenteval-observation.md#h-agenteval-obs-to-dataset)。  
   - **评测**：创建并[发布评测集](../../raw/_short/agenteval-evaluation-set-946c810bda606877.md#h-agenteval-set-publish) → 选择评估器并完成变量映射 → 创建评测任务 → 查看数据明细与指标统计。  
   - **优化**：进入“应用优化”页面 → 选择目标应用 → 发起调试对话或选择历史 Trace → 输入人工反馈 → 生成并采纳优化后的 Prompt。  
   - **自进化**：创建进化项目（关联智能体 + 设定目标 + 选择策略）→ 设置定时触发 → 在“进化记录”中审核候选改动并确认生效。  

3. **CLI 与 API**：  
   - Security 模块提供 CLI 命令（如 `bl agents security overview`）查询防护统计与告警；API 接口路径统一为 `/api/v1/agentstudio/security`，共 7 个接口 [原文标题](../../raw/application-user-guide/agent-governance/security-guide/section-ref/api.md)。

## 限制和注意事项

- **功能限制**：  
  - 应用观测无公开 API，仅控制台可用；告警规则配置中“应用选择”最多添加 50 个应用；评测任务最多支持 10 个评估器。  
  - 评测集最多保存 10 个版本，超出后自动覆盖；轨迹数据单条大小不能超过 1 MB；多模态文件单个上传限制：图片 ≤20 MB，音频/视频 ≤100 MB。  
  - 自进化项目中，一个智能体只能关联一个项目；评测任务创建后，应用与评测集配置不可修改。  

- **计费与配额**：  
  - 评测任务调用大模型产生的 Token 费用正常计费；自进化中验证问题案例会调用 Agent API，产生额外模型费用。  
  - 进化案例数、高级防护策略均受限时免费配额约束，具体额度以控制台显示为准。  

- **权限与范围**：  
  - 应用观测配置、安全策略开通等关键操作需主账号执行；子账号需主账号预先配置必要权限。  
  - 安全策略配置全局生效，修改前须评估对账号下所有 Agent 的影响。

## 来源文档

- [Evolution](../../raw/application-user-guide/agent-governance/agenteval.md)
- [开始使用](../../raw/application-user-guide/agent-governance/agenteval/agenteval-start-using.md)
- [概览](../../raw/application-user-guide/agent-governance/agenteval/agenteval-start-using/agenteval-introduction.md)
- [快速开始](../../raw/application-user-guide/agent-governance/agenteval/agenteval-start-using/agenteval-quick-start.md)
- [自进化](../../raw/application-user-guide/agent-governance/agenteval/agenteval-self-evolution.md)
- [场景体验](../../raw/application-user-guide/agent-governance/agenteval/agenteval-self-evolution/agenteval-self-evolution-scenarios.md)
- [进化项目](../../raw/application-user-guide/agent-governance/agenteval/agenteval-self-evolution/agenteval-self-evolution-projects.md)
- [应用观测](../../raw/application-user-guide/agent-governance/agenteval/agenteval-observability.md)
- [应用观测](../../raw/application-user-guide/agent-governance/agenteval/agenteval-observability/agenteval-observation.md)
- [告警管理](../../raw/application-user-guide/agent-governance/agenteval/agenteval-observability/agenteval-alert-management.md)
- [应用评测](../../raw/application-user-guide/agent-governance/agenteval/agenteval-evaluation.md)
- [评测集](../../raw/application-user-guide/agent-governance/agenteval/agenteval-evaluation/agenteval-evaluation-set-index.md)
- [创建与管理](../../raw/_short/agenteval-evaluation-set-946c810bda606877.md)
- [添加轨迹评测数据](../../raw/_short/agenteval-evaluation-set-trajectory-data-7bbfb9904b121823.md)
- [添加多模态评测数据](../../raw/_short/agenteval-evaluation-set-multimodal-data-660c12b477900b3c.md)
- [评测任务](../../raw/application-user-guide/agent-governance/agenteval/agenteval-evaluation/agenteval-evaluation-task.md)
- [应用优化](../../raw/application-user-guide/agent-governance/agenteval/agenteval-optimization.md)
- [评估器](../../raw/application-user-guide/agent-governance/agenteval/agenteval-evaluation/agenteval-grader.md)
- [标签管理](../../raw/application-user-guide/agent-governance/agenteval/agenteval-tags.md)
- [标签管理](../../raw/application-user-guide/agent-governance/agenteval/agenteval-tags/agenteval-tag-management.md)
- [Security](../../raw/application-user-guide/agent-governance/security-guide.md)
- [概述](../../raw/application-user-guide/agent-governance/security-guide/section-gs/introduction.md)
- [开始使用](../../raw/application-user-guide/agent-governance/security-guide/section-gs.md)
- [使用 CLI](../../raw/application-user-guide/agent-governance/security-guide/section-gs/cli.md)
- [防护总览](../../raw/application-user-guide/agent-governance/security-guide/section-assets/overview.md)
- [资产盘点](../../raw/application-user-guide/agent-governance/security-guide/section-assets.md)
- [Agent 资产](../../raw/application-user-guide/agent-governance/security-guide/section-assets/assets.md)
- [安全策略](../../raw/application-user-guide/agent-governance/security-guide/section-adv/policy.md)
- [高级防护](../../raw/application-user-guide/agent-governance/security-guide/section-adv.md)
- [风险与审计](../../raw/application-user-guide/agent-governance/security-guide/section-adv/audit.md)
- [参考](../../raw/application-user-guide/agent-governance/security-guide/section-ref.md)
- [API 参考](../../raw/application-user-guide/agent-governance/security-guide/section-ref/api.md)


