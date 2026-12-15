# agent governance

百炼平台的 Agent 治理体系由 **Evolution**（全生命周期管理与智能分析）和 **Security**（内生安全防护）两大核心模块组成。Evolution 提供从观测、评测到自进化的闭环能力，帮助开发者量化并优化 Agent 效果；Security 则通过资产盘点、风险拦截与审计留痕，为 Agent 提供开箱即用的原生安全保护。两者协同工作，确保 Agent 在高效迭代的同时保持合规与安全。

## Evolution：Agent 全生命周期管理

Evolution 是一站式 Agent 全生命周期管理 & 智能分析平台，基于 OpenTelemetry GenAI 开放标准，支持任意框架接入。它主要包含以下四个核心环节：

### 1. 应用观测 (Observability)
实现端到端的链路可视化，完整记录 Prompt 解析、模型调用、工具执行及记忆读写过程。
*   **支持对象**：分为 **Flow Agent**（智能体应用、工作流应用）和 **Managed Agent** 两个页签。
    *   Flow Agent 支持监控统计（请求数、Tokens、延时）、限流统计（QPM）及告警配置。
    *   Managed Agent 展示 Agent 总量、会话数、Token 总量及 RunTime 时长等指标。
*   **前提条件**：首次使用需授权 OpenTelemetry 服务角色并初始化 LogStore。详见 [开始使用](../../raw/application-user-guide/agent-governance/agenteval/agenteval-start-using.md)。
*   **限制**：Flow Agent 页签暂不支持通过 Assistant API 创建的智能体应用。

### 2. 应用评测 (Evaluation)
对 AI Agent 进行多维自动化评测，支持文本、轨迹（Trajectory）和多模态数据。
*   **评测集**：支持创建空评测集或上传本地文件（.xls/.xlsx/.csv）。针对轨迹评测，数据结构需符合 ATIF-v1.8 规范，包含 `steps`、`final_metrics` 等字段。参考 [添加轨迹评测数据](../../raw/_short/agenteval-evaluation-set-trajectory-data-7bbfb9904b121823.md)。
*   **评估器**：提供预置 LLM 和 Code 评估器，覆盖准确性、简洁性、合规性及轨迹可靠性（如动作循环检测、工具调用成功率）。也支持自定义评估器。
*   **多模态支持**：支持图片、音频、视频及其混排内容的理解与生成评测。单条多模态数据中，图片不超过 20MB，音视频不超过 100MB。

### 3. 自进化 (Self-Evolution)
基于调用记录和业务反馈，自动定位问题并生成 Prompt 或 Skill 的改进方案。
*   **工作流程**：关联已发布的智能体应用 -> 设置进化目标与策略（提示词/Skill 优化）-> 设定触发周期（每天/每周）-> 系统分析案例并生成报告 -> 人工确认或自动生效。
*   **关键参数**：
    *   **案例上限**：控制单次定时任务的分析量（如随机抽取 200 条）。
    *   **生效方式**：可选择“自动生效”或“人工确认”。
*   **注意**：验证问题案例和执行回归测试时，系统会按需创建数据集和评测任务，调用 Agent API 会产生额外的模型费用。详见 [进化项目](../../raw/application-user-guide/agent-governance/agenteval/agenteval-self-evolution/agenteval-self-evolution-projects.md)。

### 4. 应用优化 (Optimization)
基于调试结果、评测数据与用户反馈，持续优化应用质量。
*   **功能**：支持多版本 Prompt 对比调试、基于优质评测数据的智能优化、以及一键采纳最优版本。
*   **操作**：在控制台选择应用，发起对比模式，输入测试问题查看不同版本的回复差异，确认后采纳配置。

## Security：内生安全防护

Security 模块为 Agent 提供“量（发现）→ 挡（拦截）→ 记（审计）”的安全闭环，基础防护默认生效，高级防护可按需启用。

### 1. 防护范围与资产盘点
*   **覆盖模块**：
    *   **Flow Agent**：输入输出内容安全检测。
    *   **Managed Agent**：运行时行为安全（沙箱隔离、工具调用拦截、凭证隔离）。
    *   **RAG/Memory/Store**：知识库内容安全、记忆读写检测、MCP/Skill 组件供应链扫描。
*   **资产识别**：自动盘点当前业务空间内的 Agent 及其关联的模型、工具、知识库等资源。仅统计百炼纳管的 Flow Agent 和 Managed Agent，外部 Agent 不会被自动识别。

### 2. 安全策略 (Advanced Protection)
面向更高安全要求的客户，提供 7 项高级防护策略（当前限时免费）：
*   **策略列表**：提示词攻击、敏感数据外泄、工具调用安全、RAG 数据投毒、知识库与记忆窃取、身份与安全凭证、内容安全。
*   **开通机制**：完成服务授权后，默认开通前 6 项策略；**内容安全**需在开通后手动开启。
*   **作用域**：安全策略配置对账号下全部 Agent **全局生效**，不区分业务空间。修改前请评估影响范围。详见 [安全策略](../../raw/application-user-guide/agent-governance/security-guide/section-adv/policy.md)。

### 3. 风险与审计
*   **风险监测**：展示高、中、低三档风险事件，支持按节点类型（Agent、模型、工具等）筛选。
*   **审计日志**：记录 Agent 的操作日志（输入、输出、工具调用参数及结果），支持导出证据用于回溯。
*   **CLI 支持**：可通过阿里云百炼 CLI 查询防护总览和高风险告警，命令示例：`bl agents security overview` 和 `bl agents security alerts --risk-level high`。

## 关键限制与注意事项

> **注意**：
> 1. **权限要求**：应用观测和安全策略的高级功能通常建议使用主账号操作。子账号需由主账号配置必要权限后方可使用。
> 2. **数据同步延迟**：应用观测的数据同步频率为分钟级，高峰期可能有延迟。防护总览页面数据约每 2 分钟刷新一次。
> 3. **计费说明**：
>    - Evolution 中的评测任务和自进化验证会调用大模型，产生正常的 Token 费用。
>    - Security 的高级防护目前处于限时免费阶段，但未来可能调整计费规则，请以控制台最新公告为准。
> 4. **API 可用性**：应用观测目前暂无公开 API，主要通过控制台界面操作。Security 模块提供了 7 个 RESTful API 接口（路径前缀 `/api/v1/agentstudio/security`），用于查询防护状态、资产分布及风险告警。
> 5. **自进化额度**：在限时免费期间，每个客户每日可分析的进化案例数有上限，全部项目和业务空间共享额度，达到上限后新的进化分析将受限。

## 来源文档

- [Agent 治理与进化](../../raw/application-user-guide/agent-governance.md) · [官网](https://help.aliyun.com/zh/model-studio/agent-governance)
- [Evolution](../../raw/application-user-guide/agent-governance/agenteval.md) · [官网](https://help.aliyun.com/zh/model-studio/agenteval)
- [开始使用](../../raw/application-user-guide/agent-governance/agenteval/agenteval-start-using.md) · [官网](https://help.aliyun.com/zh/model-studio/agenteval-start-using)
- [概览](../../raw/application-user-guide/agent-governance/agenteval/agenteval-start-using/agenteval-introduction.md) · [官网](https://help.aliyun.com/zh/model-studio/agenteval-introduction)
- [快速开始](../../raw/application-user-guide/agent-governance/agenteval/agenteval-start-using/agenteval-quick-start.md) · [官网](https://help.aliyun.com/zh/model-studio/agenteval-quick-start)
- [自进化](../../raw/application-user-guide/agent-governance/agenteval/agenteval-self-evolution.md) · [官网](https://help.aliyun.com/zh/model-studio/agenteval-self-evolution)
- [进化项目](../../raw/application-user-guide/agent-governance/agenteval/agenteval-self-evolution/agenteval-self-evolution-projects.md) · [官网](https://help.aliyun.com/zh/model-studio/agenteval-self-evolution-projects)
- [场景体验](../../raw/application-user-guide/agent-governance/agenteval/agenteval-self-evolution/agenteval-self-evolution-scenarios.md) · [官网](https://help.aliyun.com/zh/model-studio/agenteval-self-evolution-scenarios)
- [应用观测](../../raw/application-user-guide/agent-governance/agenteval/agenteval-observability.md) · [官网](https://help.aliyun.com/zh/model-studio/agenteval-observability)
- [应用观测](../../raw/application-user-guide/agent-governance/agenteval/agenteval-observability/agenteval-observation.md) · [官网](https://help.aliyun.com/zh/model-studio/agenteval-observation)
- [应用评测](../../raw/application-user-guide/agent-governance/agenteval/agenteval-evaluation.md) · [官网](https://help.aliyun.com/zh/model-studio/agenteval-evaluation)
- [告警管理](../../raw/application-user-guide/agent-governance/agenteval/agenteval-observability/agenteval-alert-management.md) · [官网](https://help.aliyun.com/zh/model-studio/agenteval-alert-management)
- [评测集](../../raw/application-user-guide/agent-governance/agenteval/agenteval-evaluation/agenteval-evaluation-set-index.md) · [官网](https://help.aliyun.com/zh/model-studio/agenteval-evaluation-set-index)
- [添加轨迹评测数据](../../raw/_short/agenteval-evaluation-set-trajectory-data-7bbfb9904b121823.md) · [官网](https://help.aliyun.com/zh/model-studio/agenteval-evaluation-set-trajectory-data)
- [创建与管理](../../raw/_short/agenteval-evaluation-set-946c810bda606877.md) · [官网](https://help.aliyun.com/zh/model-studio/agenteval-evaluation-set)
- [添加多模态评测数据](../../raw/_short/agenteval-evaluation-set-multimodal-data-660c12b477900b3c.md) · [官网](https://help.aliyun.com/zh/model-studio/agenteval-evaluation-set-multimodal-data)
- [评估器](../../raw/application-user-guide/agent-governance/agenteval/agenteval-evaluation/agenteval-grader.md) · [官网](https://help.aliyun.com/zh/model-studio/agenteval-grader)
- [应用优化](../../raw/application-user-guide/agent-governance/agenteval/agenteval-optimization.md) · [官网](https://help.aliyun.com/zh/model-studio/agenteval-optimization)
- [评测任务](../../raw/application-user-guide/agent-governance/agenteval/agenteval-evaluation/agenteval-evaluation-task.md) · [官网](https://help.aliyun.com/zh/model-studio/agenteval-evaluation-task)
- [标签管理](../../raw/application-user-guide/agent-governance/agenteval/agenteval-tags/agenteval-tag-management.md) · [官网](https://help.aliyun.com/zh/model-studio/agenteval-tag-management)
- [标签管理](../../raw/application-user-guide/agent-governance/agenteval/agenteval-tags.md) · [官网](https://help.aliyun.com/zh/model-studio/agenteval-tags)
- [Security](../../raw/application-user-guide/agent-governance/security-guide.md) · [官网](https://help.aliyun.com/zh/model-studio/security-guide)
- [概述](../../raw/application-user-guide/agent-governance/security-guide/section-gs/introduction.md) · [官网](https://help.aliyun.com/zh/model-studio/security/introduction)
- [开始使用](../../raw/application-user-guide/agent-governance/security-guide/section-gs.md) · [官网](https://help.aliyun.com/zh/model-studio/security/section-gs)
- [使用 CLI](../../raw/application-user-guide/agent-governance/security-guide/section-gs/cli.md) · [官网](https://help.aliyun.com/zh/model-studio/security/cli)
- [资产盘点](../../raw/application-user-guide/agent-governance/security-guide/section-assets.md) · [官网](https://help.aliyun.com/zh/model-studio/security/section-assets)
- [防护总览](../../raw/application-user-guide/agent-governance/security-guide/section-assets/overview.md) · [官网](https://help.aliyun.com/zh/model-studio/security/overview)
- [Agent 资产](../../raw/application-user-guide/agent-governance/security-guide/section-assets/assets.md) · [官网](https://help.aliyun.com/zh/model-studio/security/assets)
- [安全策略](../../raw/application-user-guide/agent-governance/security-guide/section-adv/policy.md) · [官网](https://help.aliyun.com/zh/model-studio/security/policy)
- [高级防护](../../raw/application-user-guide/agent-governance/security-guide/section-adv.md) · [官网](https://help.aliyun.com/zh/model-studio/security/section-adv)
- [风险与审计](../../raw/application-user-guide/agent-governance/security-guide/section-adv/audit.md) · [官网](https://help.aliyun.com/zh/model-studio/security/audit)
- [参考](../../raw/application-user-guide/agent-governance/security-guide/section-ref.md) · [官网](https://help.aliyun.com/zh/model-studio/security/section-ref)
- [API 参考](../../raw/application-user-guide/agent-governance/security-guide/section-ref/api.md) · [官网](https://help.aliyun.com/zh/model-studio/security/api)


