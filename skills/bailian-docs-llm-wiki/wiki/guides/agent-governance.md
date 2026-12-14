# agent governance

百炼平台的 Agent 治理体系由 **Evolution**（全生命周期管理与智能分析）和 **Security**（内生安全防护）两大核心模块组成。Evolution 提供从观测、评测到自进化的闭环能力，帮助开发者量化并优化 Agent 效果；Security 则通过资产盘点、风险拦截与审计留痕，为 Agent 提供开箱即用的原生安全保护。两者协同工作，确保 Agent 在高效迭代的同时保持合规与安全。

## Evolution：Agent 全生命周期管理

Evolution 是一个基于 OpenTelemetry GenAI 标准的平台，支持任意框架接入，主要包含自进化、应用观测、应用评测和应用优化四大功能模块。

### 1. 应用观测 (Observability)
观测功能实现了从输入到输出的全链路可视化，包括 Prompt 解析、模型调用、工具执行及记忆读写等环节。
*   **支持对象**：分为 **Flow Agent**（智能体应用、工作流应用）和 **Managed Agent** 两个页签。注意 Flow Agent 暂不支持通过 Assistant API 创建的智能体 [开始使用](../../raw/application-user-guide/agent-governance/agenteval/agenteval-start-using.md)。
*   **关键指标**：
    *   **Flow Agent**：监控请求数、Tokens、模型/工具调用耗时、QPM 限流次数等。
    *   **Managed Agent**：展示 Agent 总量、会话数、Token 总量、工具调用次数及 RunTime 时长。
*   **前提条件**：首次使用需授权 OpenTelemetry 服务角色、开通服务并初始化 LogStore。数据同步以开启观测为前提，通常分钟级生效 [应用观测](../../raw/application-user-guide/agent-governance/agenteval/agenteval-observability/agenteval-observation.md)。

### 2. 应用评测 (Evaluation)
评测系统通过“评测集 + 评估器 + 评测任务”的组合，对 Agent 输出进行多维自动化打分。
*   **评测集类型**：支持智能体、工作流、轨迹（Trajectory）和多模态四种场景。其中轨迹评测用于评估执行过程可靠性，多模态评测覆盖图文音视频内容。
*   **评估器**：提供预置模板（如问答相关性、轨迹准确性、动作循环检测等）及自定义 LLM/Code 评估器。建议每个任务添加 3-5 个不同维度的评估器 [评估器](../../raw/application-user-guide/agent-governance/agenteval/agenteval-evaluation/agenteval-grader.md)。
*   **标签管理**：支持分类、布尔值、数字、文本四种类型的标签，用于人工标注或辅助自动评分 [标签管理](../../raw/application-user-guide/agent-governance/agenteval/agenteval-tags/agenteval-tag-management.md)。

### 3. 自进化 (Self-Evolution)
自进化功能通过分析调用记录和业务反馈，定位反复出现的问题，自动生成并验证 Prompt 或 Skill 的改进方案。
*   **工作流程**：关联百炼智能体应用 -> 设置进化目标与触发周期（每天/每周）-> 系统分析案例 -> 生成优化策略 -> 验证与回归测试 -> 采纳改动。
*   **优化策略**：支持“提示词优化”和“Skill 优化”，可选择“自动生效”或“人工确认”。
*   **限制**：限时免费期间，每日可分析的进化案例数有上限，具体额度以控制台显示为准 [进化项目](../../raw/application-user-guide/agent-governance/agenteval/agenteval-self-evolution/agenteval-self-evolution-projects.md)。

### 4. 应用优化 (Optimization)
基于调试结果、用户反馈或优质评测数据，对应用 Prompt 进行智能优化。支持多版本对比调试，一键采纳最优配置，但需注意采纳仅更新编辑区 Prompt，不会自动发布应用 [应用优化](../../raw/application-user-guide/agent-governance/agenteval/agenteval-optimization.md)。

## Security：内生安全防护

Security 模块遵循“量（发现）→ 挡（拦截）→ 记（审计）”的安全闭环理念，基础防护默认生效，高级防护按需启用。

### 1. 防护范围与机制
*   **默认防护**：随 Agent 使用对应模块自动生效，无需额外配置。涵盖 Flow Agent 的内容安全、Managed Agent 的运行时行为安全（沙箱隔离、凭证隔离）、RAG 知识库内容安全、Memory 记忆安全及 Store 组件供应链扫描 [概述](../../raw/application-user-guide/agent-governance/security-guide/section-gs/introduction.md)。
*   **高级防护**：需完成服务授权后开通，目前处于限时免费阶段。提供 7 项策略：提示词攻击、敏感数据外泄、工具调用安全、RAG 数据投毒、知识库与记忆窃取、身份与安全凭证、内容安全。注意高级防护当前主要支持策略配置与风险监测，暂不支持自动阻断 [安全策略](../../raw/application-user-guide/agent-governance/security-guide/section-adv/policy.md)。

### 2. 资产盘点与审计
*   **Agent 资产**：统计业务空间内的 Flow Agent 和 Managed Agent 及其关联的模型、工具、知识库等资源。Flow Agent 统计草稿+发布态（优先发布态），Managed Agent 统计发布+归档态 [Agent 资产](../../raw/application-user-guide/agent-governance/security-guide/section-assets/assets.md)。
*   **风险与审计**：展示账号下全部 Agent 的风险事件（高/中/低等级）和操作日志。只有开通了安全策略防护，该模块才会有数据。支持导出证据，但暂不支持自动处置风险 [风险与审计](../../raw/application-user-guide/agent-governance/security-guide/section-adv/audit.md)。

### 3. CLI 与 API 集成
*   **CLI**：可通过 `bl agents security overview` 查询最近 24 小时防护统计，或使用 `bl agents security alerts --risk-level high` 筛选高风险告警 [使用 CLI](../../raw/application-user-guide/agent-governance/security-guide/section-gs/cli.md)。
*   **API**：提供 `/api/v1/agentstudio/security` 前缀下的接口，用于获取防护总览、资产摘要、策略列表及告警详情。单项数据不可用时返回 `null` 而非报错 [API 参考](../../raw/application-user-guide/agent-governance/security-guide/section-ref/api.md)。

## 关键参数与限制说明

| 功能模块 | 关键参数/限制 | 说明 |
| :--- | :--- | :--- |
| **观测** | 数据保留期 | Trace 列表最长可选查看过去 30 天的数据。 |
| **评测** | 文件上传大小 | 本地上传评测集文件最大 20 MB；单条多模态图片不超过 20 MB，音频/视频不超过 100 MB。 |
| **评测** | 版本数量 | 评测集最多保存 10 个版本，超出后自动覆盖旧版本。 |
| **自进化** | 项目名称长度 | 最多 50 个字符。 |
| **自进化** | 案例上限 | 单次定时任务可设置随机抽取的最大案例数（如 200 条）。 |
| **安全** | 全局生效 | 安全策略配置对账号下全部 Agent 全局生效，不区分业务空间。 |
| **安全** | 刷新频率 | 防护总览页面数据约每 2 分钟刷新一次。 |

> **注意**：
> 1. **费用提醒**：应用评测中的评测任务若调用大模型产生 Token，将正常计费；自进化过程中的验证问题案例和执行回归测试也会产生额外的模型费用。
> 2. **权限要求**：应用观测的首次配置（授权、开通、初始化）建议使用主账号操作；子账号需主账号配置必要权限后方可使用。
> 3. **状态依赖**：草稿状态的评测集不能直接用于应用评测，必须点击“发布”后才能被评测任务引用。

## 来源文档

- [Agent 治理与进化](../../raw/application-user-guide/agent-governance.md) · [官网](https://help.aliyun.com/zh/model-studio/agent-governance)
- [开始使用](../../raw/application-user-guide/agent-governance/agenteval/agenteval-start-using.md) · [官网](https://help.aliyun.com/zh/model-studio/agenteval-start-using)
- [Evolution](../../raw/application-user-guide/agent-governance/agenteval.md) · [官网](https://help.aliyun.com/zh/model-studio/agenteval)
- [概览](../../raw/application-user-guide/agent-governance/agenteval/agenteval-start-using/agenteval-introduction.md) · [官网](https://help.aliyun.com/zh/model-studio/agenteval-introduction)
- [快速开始](../../raw/application-user-guide/agent-governance/agenteval/agenteval-start-using/agenteval-quick-start.md) · [官网](https://help.aliyun.com/zh/model-studio/agenteval-quick-start)
- [自进化](../../raw/application-user-guide/agent-governance/agenteval/agenteval-self-evolution.md) · [官网](https://help.aliyun.com/zh/model-studio/agenteval-self-evolution)
- [场景体验](../../raw/application-user-guide/agent-governance/agenteval/agenteval-self-evolution/agenteval-self-evolution-scenarios.md) · [官网](https://help.aliyun.com/zh/model-studio/agenteval-self-evolution-scenarios)
- [应用观测](../../raw/application-user-guide/agent-governance/agenteval/agenteval-observability.md) · [官网](https://help.aliyun.com/zh/model-studio/agenteval-observability)
- [进化项目](../../raw/application-user-guide/agent-governance/agenteval/agenteval-self-evolution/agenteval-self-evolution-projects.md) · [官网](https://help.aliyun.com/zh/model-studio/agenteval-self-evolution-projects)
- [告警管理](../../raw/application-user-guide/agent-governance/agenteval/agenteval-observability/agenteval-alert-management.md) · [官网](https://help.aliyun.com/zh/model-studio/agenteval-alert-management)
- [应用观测](../../raw/application-user-guide/agent-governance/agenteval/agenteval-observability/agenteval-observation.md) · [官网](https://help.aliyun.com/zh/model-studio/agenteval-observation)
- [应用评测](../../raw/application-user-guide/agent-governance/agenteval/agenteval-evaluation.md) · [官网](https://help.aliyun.com/zh/model-studio/agenteval-evaluation)
- [评测集](../../raw/application-user-guide/agent-governance/agenteval/agenteval-evaluation/agenteval-evaluation-set-index.md) · [官网](https://help.aliyun.com/zh/model-studio/agenteval-evaluation-set-index)
- [创建与管理](../../raw/_short/agenteval-evaluation-set-946c810bda606877.md) · [官网](https://help.aliyun.com/zh/model-studio/agenteval-evaluation-set)
- [添加轨迹评测数据](../../raw/_short/agenteval-evaluation-set-trajectory-data-7bbfb9904b121823.md) · [官网](https://help.aliyun.com/zh/model-studio/agenteval-evaluation-set-trajectory-data)
- [评估器](../../raw/application-user-guide/agent-governance/agenteval/agenteval-evaluation/agenteval-grader.md) · [官网](https://help.aliyun.com/zh/model-studio/agenteval-grader)
- [添加多模态评测数据](../../raw/_short/agenteval-evaluation-set-multimodal-data-660c12b477900b3c.md) · [官网](https://help.aliyun.com/zh/model-studio/agenteval-evaluation-set-multimodal-data)
- [评测任务](../../raw/application-user-guide/agent-governance/agenteval/agenteval-evaluation/agenteval-evaluation-task.md) · [官网](https://help.aliyun.com/zh/model-studio/agenteval-evaluation-task)
- [应用优化](../../raw/application-user-guide/agent-governance/agenteval/agenteval-optimization.md) · [官网](https://help.aliyun.com/zh/model-studio/agenteval-optimization)
- [标签管理](../../raw/application-user-guide/agent-governance/agenteval/agenteval-tags.md) · [官网](https://help.aliyun.com/zh/model-studio/agenteval-tags)
- [标签管理](../../raw/application-user-guide/agent-governance/agenteval/agenteval-tags/agenteval-tag-management.md) · [官网](https://help.aliyun.com/zh/model-studio/agenteval-tag-management)
- [Security](../../raw/application-user-guide/agent-governance/security-guide.md) · [官网](https://help.aliyun.com/zh/model-studio/security-guide)
- [开始使用](../../raw/application-user-guide/agent-governance/security-guide/section-gs.md) · [官网](https://help.aliyun.com/zh/model-studio/security/section-gs)
- [资产盘点](../../raw/application-user-guide/agent-governance/security-guide/section-assets.md) · [官网](https://help.aliyun.com/zh/model-studio/security/section-assets)
- [概述](../../raw/application-user-guide/agent-governance/security-guide/section-gs/introduction.md) · [官网](https://help.aliyun.com/zh/model-studio/security/introduction)
- [使用 CLI](../../raw/application-user-guide/agent-governance/security-guide/section-gs/cli.md) · [官网](https://help.aliyun.com/zh/model-studio/security/cli)
- [高级防护](../../raw/application-user-guide/agent-governance/security-guide/section-adv.md) · [官网](https://help.aliyun.com/zh/model-studio/security/section-adv)
- [防护总览](../../raw/application-user-guide/agent-governance/security-guide/section-assets/overview.md) · [官网](https://help.aliyun.com/zh/model-studio/security/overview)
- [Agent 资产](../../raw/application-user-guide/agent-governance/security-guide/section-assets/assets.md) · [官网](https://help.aliyun.com/zh/model-studio/security/assets)
- [风险与审计](../../raw/application-user-guide/agent-governance/security-guide/section-adv/audit.md) · [官网](https://help.aliyun.com/zh/model-studio/security/audit)
- [参考](../../raw/application-user-guide/agent-governance/security-guide/section-ref.md) · [官网](https://help.aliyun.com/zh/model-studio/security/section-ref)
- [安全策略](../../raw/application-user-guide/agent-governance/security-guide/section-adv/policy.md) · [官网](https://help.aliyun.com/zh/model-studio/security/policy)
- [API 参考](../../raw/application-user-guide/agent-governance/security-guide/section-ref/api.md) · [官网](https://help.aliyun.com/zh/model-studio/security/api)


