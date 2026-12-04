# Agent 自主开发与 Agent Store 使用对比

## 背景与目的

百炼平台为开发者提供了两条构建智能体应用的核心路径：**Agent 自主开发**（通过 Managed Agent、Flow Agent、Harness Agent 三种范式从零构建）和 **Agent Store 使用**（从平台资源目录中获取 MCP 协议组件与 Skill 技能扩展，快速集成到已有 Agent 中）。两者并非互斥关系，而是面向不同开发阶段和业务诉求的互补方案。

本文旨在帮助开发者厘清两种路径在能力边界、接入方式、适用场景上的差异，为技术选型提供结构化参考。

---

## 关键维度对比

| 对比维度 | Agent 自主开发 | Agent Store 使用 |
|---|---|---|
| **定位** | 完整的 Agent 构建与运行框架 | 可复用能力组件的资源目录 |
| **核心产物** | 独立运行的智能体应用（Managed / Flow / Harness） | MCP 协议适配器、Skill 技能插件 |
| **输入格式** | 依 Agent 类型而异：Managed Agent 接受自然语言指令；Flow Agent 接受结构化流程定义 + LLM 输入；Harness Agent 接受沙箱执行请求 | MCP：标准化工具调用协议（Model Context Protocol）；Skill：按技能接口规范传入参数 |
| **输出格式** | Agent 级别的完整响应（文本、工具调用结果、多步编排输出等） | 组件级别的返回结果，需由宿主 Agent 组装最终输出 |
| **支持模型** | 各 Agent 类型独立配置，具体模型列表见子文档（managed-agents.md / llm-application.md / sandbox.md） | 组件本身不绑定特定模型，由集成它的宿主 Agent 决定模型选择 |
| **API 端点** | 各类型拥有独立的 API 参数与 SDK 用法，分布在对应子文档中 | MCP 与 Skill 各有独立接入流程，详见 model-context-protocol.md 与 skill.md |
| **计费方式** | 按 Agent 类型的运行环境、资源配额独立计费，各类型可能存在差异 | 组件调用的计费取决于具体 MCP/Skill 的规格说明，叠加宿主 Agent 的运行费用 |
| **开发自由度** | 高——完全自定义 Agent 逻辑、生命周期、执行环境 | 中——在已有组件能力范围内组合，扩展需自行开发新组件 |
| **上手成本** | 较高，需理解对应 Agent 范式的架构与配置 | 较低，浏览目录 → 选择组件 → 集成即可 |
| **典型场景** | 定制化业务流程、复杂多步推理、隔离沙箱执行 | 快速接入外部工具/数据源、为现有 Agent 补充标准化能力 |
| **生产就绪度** | 可直接部署，但需自行完成安全审查与适配 | 模板/组件仅供参考与快速验证，生产环境同样需要适配与安全审查 |

---

## 适用场景建议

### 优先选择 Agent 自主开发的场景

1. **业务逻辑高度定制**：需要精确控制 Agent 的推理链路、工具调用顺序或异常处理策略时，应选择 Flow Agent 进行多步骤编排，或使用 Managed Agent 托管完整生命周期。
2. **安全隔离要求严格**：涉及代码执行、文件操作等高风险任务时，Harness Agent 提供的沙箱环境是必选项。
3. **端到端产品交付**：构建面向终端用户的独立智能体产品，需要完整的输入输出控制和运行状态管理。
4. **模型与参数深度调优**：需要对特定模型的调用参数、上下文窗口、温度等进行精细配置的场景。

### 优先选择 Agent Store 使用的场景

1. **快速原型验证**：在项目早期需要快速验证某个外部工具集成或技能扩展是否可行，直接从 Store 获取现成组件可大幅缩短验证周期。
2. **标准化外部对接**：需要通过 MCP 协议统一对接多个外部数据源或工具服务时，Store 中的 MCP 组件提供了标准化的交互方式，避免重复造轮子。
3. **增量能力补充**：已有一个运行中的 Agent，需要为其增加某项特定技能（如搜索、计算、格式转换等），通过 Skill 组件即插即用。
4. **团队能力复用**：组织内多个 Agent 项目需要共享同一套工具集成逻辑，将通用能力沉淀为 Store 组件可降低维护成本。

### 组合使用的推荐模式

> 实际项目中，最常见的做法是 **以自主开发为主体框架，以 Store 组件为能力填充**。例如：用 Flow Agent 编排一个客服工作流，其中"查询订单"步骤集成 Store 中的 MCP 数据源组件，"生成摘要"步骤挂载 Store 中的 Skill 技能。这样既保留了流程控制的灵活性，又避免了基础能力的重复开发。

---

## 技术选型决策参考

```
你的需求是什么？
│
├─ 需要构建一个完整的、可独立运行的智能体应用
│   ├─ 需要多步骤流程编排 → Flow Agent
│   ├─ 需要平台托管生命周期 → Managed Agent
│   └─ 需要沙箱隔离执行 → Harness Agent
│
├─ 需要为已有 Agent 接入外部工具或数据源
│   └─ 进入 Agent Store → MCP 分类
│
├─ 需要为已有 Agent 添加某项可插拔技能
│   └─ 进入 Agent Store → Skill 分类
│
└─ 不确定从哪里开始
    └─ 先浏览应用广场（Application Gallery）查找相似模板
       → 再决定是基于模板改造还是从零开发
```

### 选型前的检查清单

| 检查项 | 说明 |
|---|---|
| 阅读对应子文档 | 无论选择哪条路径，务必完整阅读目标模块的详细文档，获取最新的接口规范与约束条件 |
| 确认资源配额 | 不同 Agent 类型和 Store 组件的调用配额可能不同，提前确认是否满足业务量级 |
| 评估计费影响 | 自主开发的运行费用 + Store 组件的调用费用可能叠加，需在架构设计阶段纳入成本估算 |
| 安全审查 | 应用广场模板和 Store 组件均标注"仅供参考和快速验证"，生产部署前必须完成安全审查 |
| 关注平台迭代 | Agent Store 当前仅包含 MCP 与 Skill 两个分类，后续可能扩展；保持对平台更新的关注以获取新能力 |

---

## 相关文档导航

- Agent 开发运行总览：guides/agent-development.md
- Managed Agent 详细配置：agent-development/managed-agents.md
- Flow Agent（LLM 应用）详细配置：agent-development/llm-application.md
- Harness Agent（沙箱）详细配置：agent-development/sandbox.md
- Agent Store 总览：guides/agent-store.md
- MCP 协议组件详情：agent-store/model-context-protocol.md
- Skill 技能组件详情：agent-store/skill.md

## 被对比主题页

- [agent development](../guides/agent-development.md)
- [agent store](../guides/agent-store.md)


