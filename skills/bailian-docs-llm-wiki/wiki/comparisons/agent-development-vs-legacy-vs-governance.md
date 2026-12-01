# 智能体开发、遗留方案与治理能力对比

为帮助开发者在百炼平台上高效选型，本文系统对比三类核心智能体能力路径：**新一代 Agent 开发范式（Managed / Flow / Harness）**、**已进入维护期的旧版 Agent（Agent 1.0 / Legacy）** 和 **面向生产环境的 Agent 治理能力（Governance）**。对比聚焦于技术实现差异、运行约束、集成成本与安全边界，旨在支撑从原型验证到规模化落地的全生命周期决策——尤其适用于需兼顾敏捷性、可控性与合规性的企业级智能应用建设。

---

## 关键维度对比

| 维度 | Managed Agent | Flow Agent | Harness Agent | Agent Legacy（旧版） | Agent Governance（治理能力） |
|------|----------------|-------------|----------------|--------------------------|-------------------------------|
| **定位与阶段** | 低代码任务型 Agent（GA） | 可视化编排型 Agent（GA） | 高自由度沙箱型 Agent（GA） | 已冻结演进的存量方案（维护期） | 运行时安全增强机制（非独立方案，需依附于 GA） |
| **输入格式** | 字符串或轻量结构化对象（如 `{"query": "..."}`），最大 1MB | 同 Managed；支持 JSON Schema 校验的强结构化输入 | 同 Managed；沙箱内可解析任意格式（如 Base64 图片、CSV 内容） | 仅支持字符串输入（经 Prompt 模板变量填充后生成完整 Prompt） | 无独立输入；作为策略层注入至 `invoke_agent` 请求上下文 |
| **输出格式** | 结构化响应（含 `output` 字段 + 可选 `tool_calls`） | 同 Managed；支持多节点输出聚合与条件路由 | 原始沙箱执行结果（JSON 序列化对象，含 `stdout`/`stderr`/`return_value`） | 纯文本字符串（模型原始生成内容），无结构化元信息 | 无独立输出；在标准响应中追加 `governance` 字段（含拦截原因、重写摘要、审计 ID） |
| **支持模型** | 全量百炼模型（Qwen3/Qwen2.5/Qwen-VL/Qwen-Audio 等） | 同 Managed | 同 Managed（但沙箱内调用需显式声明 `model_id`） | 仅限旧版控制台模型：`qwen-plus`、`qwen-max`、用户自部署模型（不支持多模态） | **仅限 Qwen3、Qwen2.5（≥14B）、Qwen-VL-Chat**；小模型（Qwen1.5 系列等）不支持 |
| **API 端点** | `POST /v1/agents/{id}/invoke`（统一入口） | 同 Managed | 同 Managed | `POST /v1/prompt_templates/{id}/render` + `POST /v1/models/{model_id}/chat`（两步分离调用） | 无独立端点；通过 `create_agent` 配置启用，`invoke_agent` 自动触发 |
| **计费方式** | 按实际调用的 **模型 [Token](../concepts/token.md)（输入+输出）+ 工具调用次数** 计费 | 同 Managed | 同 Managed；沙箱 CPU/内存资源不额外计费 | 按 **Prompt 渲染后总 [Token](../concepts/token.md)（含知识库检索文本、记忆体内容） + 模型调用** 计费；插件调用按模型计费，第三方 API 费用另计 | 不单独计费；治理本身零成本，但启用后可能增加工具调用重试或合规重写导致的额外 [Token](../concepts/token.md) 消耗 |
| **典型场景** | 客服问答机器人、FAQ 自动应答、标准化知识检索 | 多步骤业务流程（如“查订单→判断异常→触发工单→通知用户”）、带条件分支的 RAG 应用 | 需本地计算（如 Excel 解析/图像预处理）、复杂状态管理（如会话缓存+数据库读写）、第三方服务深度集成 | 存量轻量级 RAG 应用、Prompt 驱动的图文生成、无需工具调用的垂直领域问答 | 金融/政务/医疗等强合规场景、需阻断敏感操作（如文件写入/未授权外呼）、要求响应内容实时合规校验 |
| **调试与可观测性** | 支持 `enable_tracing=true` 返回节点级 trace（输入/输出/耗时/错误） | 同 Managed，trace 包含流程图各节点执行详情 | 同 Managed，trace 额外包含沙箱 `stdout`/`stderr`/`return_value` 及依赖加载日志 | 仅支持单次 Prompt 调试；无链路追踪；历史调用日志不可追溯多轮状态 | 提供独立审计日志端点 `GET /v1/agents/{id}/governance/logs`（7 天保留），含拦截动作、策略匹配详情、重写前后对比 |
| **扩展性与定制力** | ❌ 不支持自定义工具、HTTP 调用、代码逻辑 | ✅ 支持自定义工具函数、HTTP 调用、Prompt 编排 | ✅✅ 支持任意 Python 逻辑、第三方库、本地 I/O、白名单网络请求 | ✅ 支持自定义插件（MCP），但超时硬限 5 秒、不可配置 | ✅ 支持策略即代码（Policy-as-Code）：可通过控制台创建/复用策略（如 `"finance-v2"`），动态覆盖 `max_steps`/`tool_whitelist`/`content_filter` 等 |

---

## 适用场景建议

| 场景特征 | 推荐方案 | 理由说明 |
|----------|-----------|-----------|
| **快速上线标准化问答服务（如内部 IT 支持）** | ✅ Managed Agent | 零代码配置知识库+意图识别，15 秒固定超时保障响应确定性，运维成本最低 |
| **构建带业务规则的多跳流程（如保险理赔自动初审）** | ✅ Flow Agent | 可视化编排“OCR 识别→字段提取→规则引擎校验→生成报告→邮件通知”，支持异常分支与人工兜底 |
| **需深度集成私有系统（如调用 SAP BAPI、解析本地 PDF 表格）** | ✅ Harness Agent | 沙箱内直接编写 Python 脚本，调用企业内网 SDK 或 `pandas` 处理结构化数据，状态持久化可控 |
| **维护华北2 地域存量 RAG 应用，暂无迁移计划** | ⚠️ Agent Legacy | 兼容旧版控制台与现有模板资产，但无法升级多模态能力，新功能（如 Governance）不可用 |
| **金融类对话需满足“禁止生成投资建议”“拦截身份证号明文返回”等强合规要求** | ✅ Agent Governance（叠加于 Flow/Harness） | 实时内容重写 + 敏感操作阻断 + 策略版本化管理，满足等保三级与行业监管审计要求 |
| **需要跨多个 Agent 协同完成复杂任务（如“销售 Agent → 法务 Agent → 合同生成 Agent”）** | ✅ Flow Agent + Governance（分阶段启用） | 利用 Flow 的跨 Agent 调用能力编排协作流，每阶段独立启用对应治理策略，避免全局策略冲突 |

> **重要提示**：  
> - **Agent Legacy 已停止功能迭代**，新项目严禁选用；存量应用建议在 6 个月内完成向新版 Agent 迁移（平台提供 [迁移指南](../../raw/application-user-guide/agent-migration.md)）。  
> - **Governance 不是独立 Agent 类型**，必须与 Managed/Flow/Harness 中任一类型组合使用；未启用时，所有 Agent 均按默认安全基线运行（基础沙箱隔离 + 输入长度限制）。  
> - **Harness Agent 的沙箱网络访问严格受限**：仅允许 `api.bailian.aliyuncs.com`、`oss-cn-beijing.aliyuncs.com` 等平台白名单域名，自定义域名需提交工单申请。

---

## 技术选型参考（面向开发者）

选择路径前，请依次回答以下问题：

1. **是否需要编写代码？**  
   → 否 → 选 **Managed Agent**  
   → 是，但只需逻辑编排 → 选 **Flow Agent**  
   → 是，且需 Python 全能力（如 `requests`/`numpy`/本地文件）→ 选 **Harness Agent**

2. **是否涉及敏感操作或强合规要求？**  
   → 是 → 必须启用 **Agent Governance**（搭配 Flow 或 Harness 使用）  
   → 否 → Governance 可选，但建议至少启用 `governance.enabled: true` 获取基础审计能力

3. **是否已在华北2 地域使用旧版 Agent？**  
   → 是，且无迁移资源 → 暂用 **Agent Legacy**（注意：仅限维护，不新增功能）  
   → 是，且计划升级 → 立即启动迁移，优先采用 **Flow Agent + Governance** 替代旧版 RAG+插件模式

4. **是否需多模态能力（图文理解/语音转写）？**  
   → 是 → **仅新版 Agent（Managed/Flow/Harness）支持**，Agent Legacy 不可用

5. **是否需长期记忆或复杂状态管理？**  
   → 是 → **Harness Agent**（可自主管理 Redis/SQLite）或 **Flow Agent + 外部状态服务**  
   → 否 → Managed/Flow 均可满足基础会话保持（`max_history_rounds` 参数控制）

**最终建议组合**：  
- **大多数新项目**：`Flow Agent + Governance.enabled = true`（平衡开发效率与生产安全）  
- **高安全关键系统**：`Harness Agent + Governance`（完全掌控逻辑 + 强制合规拦截）  
- **超敏捷 PoC 验证**：`Managed Agent`（<10 分钟上线，快速验证业务价值）  

> 所有方案均通过统一 SDK（`bailian-sdk` v3.0+）和 OpenAPI v1 接入，平滑切换无需重构客户端。详细参数规范与错误码请查阅 [Agent API 参考文档](../../raw/api-reference/agent-api.md)。

## 被对比主题页

- [agent development](../guides/agent-development.md)
- [agent legacy](../guides/agent-legacy.md)
- [agent governance](../guides/agent-governance.md)


