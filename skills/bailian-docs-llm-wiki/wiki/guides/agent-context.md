# agent context

Agent 上下文是百炼（Model Studio）应用侧为智能体提供外部信息与运行状态的能力集合，包含 Knowledge（原 RAG）、Memory、Connector、ParseX 四个模块。它的作用是补齐大模型自身的三个短板：知识有截止时间、会话之间无状态、无法直接访问外部系统。本页依据 [Agent 上下文](../../raw/application-user-guide/agent-context.md) 的目录结构，梳理各模块的职责划分、文档入口与集成顺序。

## 模块组成与功能

原始文档 [Agent 上下文](../../raw/application-user-guide/agent-context.md) 本身是一个能力目录页，仅给出四个子模块的入口，未展开具体接口定义。四个模块及其子文档如下：

| 模块 | 定位 | 子文档路径（raw 目录内） |
| --- | --- | --- |
| Knowledge（原 RAG） | 知识库与检索增强，为智能体提供私域知识 | `agent-context/knowledge-base.md` |
| Memory | 记忆库，为智能体提供跨轮次/跨会话的状态与用户信息 | `agent-context/memory-library-overview.md` |
| Connector | 连接器，打通外部数据源与服务 | `agent-context/overview.md` |
| ParseX | 文档解析，将非结构化文件转为可入库/可推理的内容 | `agent-context/getting-started-overview.md` |

> **注意**：Knowledge 模块在文档中已标注为「原 RAG」，即该能力已更名。若在旧版控制台、旧示例代码或第三方教程中看到 “RAG” 相关命名，应视为同一能力的历史名称，以 [Agent 上下文](../../raw/application-user-guide/agent-context.md) 中的当前命名为准。

## 支持的模型与功能范围

- 上下文能力属于**应用编排层**，而非某个模型的推理参数。原始文档未按模型维度列出兼容清单，因此不应假设它与特定模型系列绑定。
- 具体某个模块是否依赖特定模型（例如解析模型、向量化模型、记忆抽取模型），需进入对应子文档确认；目录页不提供该信息。
- 四个模块可独立启用，也可组合使用；组合方式与依赖关系同样以子文档为准。

## 关键参数

[Agent 上下文](../../raw/application-user-guide/agent-context.md) 为目录页，**未定义任何请求参数、字段或默认值**。开发时应按下表到对应子文档中核对配置项，避免凭猜测填参：

| 模块 | 需在子文档中确认的配置类别 |
| --- | --- |
| Knowledge | 知识库创建与文档导入方式、切片策略、检索召回条数与过滤条件 |
| Memory | 记忆的写入/读取接口、记忆粒度（用户级/会话级）、生命周期与清理策略 |
| Connector | 支持的数据源类型、鉴权凭证配置、调用与刷新方式 |
| ParseX | 支持的文件格式、解析任务提交与结果获取方式、输出结构 |

> **注意**：本页不给出具体参数名与取值范围。任何在其他页面看到的参数示例，都应回到上述子文档校验版本，目录页不构成参数契约。

## 使用方式

推荐的集成顺序（按数据流方向）：

1. **ParseX**：先把原始文件（文档、扫描件等）解析为结构化/纯文本内容。
2. **Knowledge**：将解析结果导入知识库，完成切片与索引，供智能体检索。
3. **Memory**：为智能体开启记忆，使其在多轮或多会话中保留用户偏好与历史结论。
4. **Connector**：接入外部系统，让智能体获取实时数据或触发外部动作。

各步骤的开通入口、API/SDK 调用示例均在子文档中，起点见 [Agent 上下文](../../raw/application-user-guide/agent-context.md) 的四个链接。

## 限制与注意事项

- **文档层级**：该页是导航页，不含配额、计费、SLA、地域可用性等约束信息；上线前必须在子文档中确认这些限制。
- **命名一致性**：代码与配置中若混用 “RAG” 与 “Knowledge”，注意区分文档命名与实际 API 字段名，二者不一定同步更名。
- **模块边界**：Knowledge 负责“静态私域知识”，Memory 负责“动态会话状态”，两者不可互相替代；把长期用户画像塞进知识库或把知识文档写入记忆库，都会导致召回质量下降。
- **数据链路依赖**：Knowledge 的检索效果直接受 ParseX 解析质量影响，排查召回问题时先验证解析产物，再调检索参数。

## 来源文档

- [Agent 上下文](../../raw/application-user-guide/agent-context.md) · [官网](https://help.aliyun.com/zh/model-studio/agent-context)


