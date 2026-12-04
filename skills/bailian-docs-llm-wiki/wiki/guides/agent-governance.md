# agent governance

Agent 治理与进化是百炼平台为智能体应用提供的运维保障能力，涵盖两大方向：**Evolution（进化评估）** 和 **Security（安全治理）**。通过该模块，开发者可以对 Agent 的运行质量进行持续评估与优化，同时确保其在安全合规的边界内运行。

---

## 核心功能模块

根据 [Agent 治理与进化](../../raw/application-user-guide/agent-governance.md) 的文档结构，治理能力分为以下两个子模块：

### Evolution（进化评估）

Evolution 模块聚焦于 Agent 的效果评估与迭代优化，帮助开发者量化 Agent 表现并驱动持续改进。详细用法参见子文档 `agenteval`。

### Security（安全治理）

Security 模块提供 Agent 运行时的安全防护机制，确保输入输出符合安全策略要求。详细配置参见子文档 `security-guide`。

---

## 使用方式

1. 在百炼控制台中进入目标 Agent 应用的管理页面。
2. 找到「治理与进化」入口，按需启用 Evolution 或 Security 功能。
3. 根据各子模块的指引完成评估任务配置或安全策略设定。

> **注意**：当前原始文档仅提供了模块导航索引，具体的参数配置、支持的模型范围及 API 调用方式需参考各子模块的详细文档。建议开发者直接查阅 [Agent 治理与进化](../../raw/application-user-guide/agent-governance.md) 下链接的 Evolution 和 Security 子页面获取完整信息。

---

## 限制与注意事项

- Evolution 和 Security 为独立子模块，可单独启用，无强制依赖关系。
- 治理能力的具体可用范围（如支持的模型类型、地域限制等）以各子模块文档为准。
- 如需了解评估指标定义、安全规则自定义等高级用法，请深入阅读 [Agent 治理与进化](../../raw/application-user-guide/agent-governance.md) 中对应的子文档。

## 来源文档

- [Agent 治理与进化](../../raw/application-user-guide/agent-governance.md)


