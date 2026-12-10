# agent context

Agent 上下文（Agent Context）是百炼平台为智能体应用提供的外部能力接入层，用于在模型推理之外补充知识、记忆、外部数据与文档解析能力。它由 Knowledge、Memory、Connector、ParseX 四个子模块组成，各模块可独立配置并按需挂载到 Agent 上。本页汇总模块划分与接入入口，具体参数以各子模块文档为准。

## 支持的模块与功能

根据 [Agent 上下文](../../raw/application-user-guide/agent-context.md) 的目录结构，当前包含以下四类能力：

| 模块 | 定位 | 典型用途 |
| --- | --- | --- |
| Knowledge（原 RAG） | 知识库检索 | 将私有文档切片入库，在对话时召回相关片段作为上下文 |
| Memory | 记忆库 | 跨会话保存用户偏好、事实性信息，实现长期记忆 |
| Connector | 外部连接 | 对接外部数据源 / 服务，扩展 Agent 可调用的数据边界 |
| ParseX | 文档解析 | 将非结构化文件转换为可供检索或推理使用的结构化内容 |

> **注意**：Knowledge 模块在文档中已标注为「原 RAG」。若你在旧版控制台、SDK 示例或历史工单中看到 `RAG` 相关命名，应理解为同一能力的旧称，新代码与配置请以 Knowledge 为准。

## 关键概念与配置项

[Agent 上下文](../../raw/application-user-guide/agent-context.md) 本身是一个索引页，未列出统一的参数字段。实际开发中需要关注的配置分布在各子模块内，建议按以下顺序确认：

1. **资源标识**：知识库 / 记忆库 / 连接器的实例 ID，是 Agent 引用上下文资源的唯一凭据。
2. **绑定关系**：一个 Agent 可挂载哪些上下文模块、是否支持多实例并存。
3. **召回与写入策略**：Knowledge 的检索条数与相似度阈值、Memory 的写入触发条件与过期策略。
4. **解析范围**：ParseX 支持的文件格式与大小上限。

上述字段的具体名称、取值范围和默认值请查阅对应子模块文档，不要直接沿用其他模块的参数名。

## 使用方式

典型的接入流程如下：

```text
1. 创建上下文资源（知识库 / 记忆库 / 连接器 / 解析任务）
2. 导入或同步数据，等待索引 / 解析完成
3. 在 Agent 配置中绑定该资源
4. 发起对话，验证上下文是否被正确召回
5. 通过日志或调试面板检查召回片段与命中情况
```

各模块的快速入门与详细操作步骤，见 [Agent 上下文](../../raw/application-user-guide/agent-context.md) 中列出的子页面：

- Knowledge（原 RAG）：`agent-context/knowledge-base.md`
- Memory：`agent-context/memory-library-overview.md`
- Connector：`agent-context/overview.md`
- ParseX：`agent-context/getting-started-overview.md`

## 限制和注意事项

- **上下文不等于模型能力**：挂载知识库或记忆库不会改变底层模型的上下文窗口上限，召回内容仍会占用 token，需自行控制召回条数与片段长度。
- **数据就绪存在延迟**：文档导入、切片、向量化及 ParseX 解析均为异步过程，创建后立即调用可能召回为空，应在状态就绪后再联调。
- **模块间职责不重叠**：Knowledge 面向静态知识，Memory 面向会话产生的动态信息；把用户长期偏好写入知识库通常不是合适做法。
- **权限与隔离**：上下文资源属于工作空间级资产，跨工作空间引用需确认授权，避免在多租户场景下发生数据串用。

> **注意**：本页依据的原始文档为目录型页面，仅给出模块划分，未包含参数表、配额与计费说明。涉及具体限额（如单库文档数、文件大小、记忆条目上限）时，请以子模块文档和控制台实际提示为准，勿据此页做容量规划。

## 来源文档

- [Agent 上下文](../../raw/application-user-guide/agent-context.md) · [官网](https://help.aliyun.com/zh/model-studio/agent-context)


