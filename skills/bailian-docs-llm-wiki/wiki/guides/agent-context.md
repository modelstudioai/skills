# agent context

Agent 上下文是百炼平台为智能体应用提供的一组上下文供给能力的统称，用于解决"模型本身不知道什么"的问题。根据 [Agent 上下文](../../raw/application-user-guide/agent-context.md)，该能力集合由四个相互独立的组件构成：Knowledge（原 RAG）、Memory、Connector 和 ParseX，分别覆盖知识检索、长期记忆、外部系统连接与文档解析。开发者可按需组合，而非必须全部启用。

## 组件构成

[Agent 上下文](../../raw/application-user-guide/agent-context.md) 中列出的四个组件及其文档入口如下：

| 组件 | 定位 | 原文档相对路径 |
| --- | --- | --- |
| Knowledge（原 RAG） | 知识库 / 检索增强 | `knowledge-base.md` |
| Memory | 记忆库，跨会话上下文留存 | `agent-context/memory-library-overview.md` |
| Connector | 连接器，对接外部数据与服务 | `agent-context/overview.md` |
| ParseX | 文档解析，为非结构化内容入库做前置处理 | `agent-context/getting-started-overview.md` |

> **注意**：Knowledge 组件在旧版文档与部分控制界面中仍以 "RAG" 命名，[Agent 上下文](../../raw/application-user-guide/agent-context.md) 已明确标注为"Knowledge（原 RAG）"。检索旧资料或对接旧接口时，遇到 RAG 相关命名应视为同一能力，以 Knowledge 为准。

## 使用方式

原文是一个能力目录页，本身不包含调用示例。实际接入路径为：

1. 确认所需的上下文类型——静态领域知识选 Knowledge，用户/会话级状态选 Memory，外部系统实时数据选 Connector。
2. 若知识来源是 PDF、扫描件、表格等非结构化文件，先经 ParseX 处理，再写入 Knowledge。
3. 进入对应组件的子文档获取创建、配置与 API 细节（路径见上表）。
4. 在智能体应用配置中挂载已创建的上下文资源，由运行时在推理前注入。

各组件的具体开通条件、SDK 方法与请求体字段，需以对应子文档为准，本页不做推断。

## 关键参数

[Agent 上下文](../../raw/application-user-guide/agent-context.md) 未列出任何参数字段、模型清单或配额数值。因此：

- **支持的模型**：原文未给出兼容模型列表，不能假定所有百炼模型都支持全部四类上下文注入，需在应用配置页或各组件文档中确认。
- **参数与配额**：切片策略、召回条数、记忆保留周期、Connector 鉴权方式等参数均不在本页覆盖范围内。
- **计费**：原文未涉及，请以各组件文档及计费说明为准。

开发时建议直接以子文档中的接口定义为唯一事实来源，避免依据本目录页做容量或兼容性假设。

## 限制与注意事项

- **目录页不等于规格说明**：本页仅描述组件划分与相互关系，任何参数级结论都应回到子文档验证。
- **组件相互独立**：四个组件是并列能力，不存在"启用 Knowledge 即自动获得 Memory"的隐含依赖；ParseX 与 Knowledge 之间是典型的前后处理关系，但仍需显式配置。
- **命名迁移风险**：RAG → Knowledge 的更名可能导致旧链接、旧字段名失效，集成前请核对当前接口版本。
- **文档层级较深**：Memory、Connector、ParseX 的文档位于 `agent-context/` 子目录下，而 Knowledge 位于上一级，检索时注意路径差异。

## 延伸阅读

组件细节参见 [Agent 上下文](../../raw/application-user-guide/agent-context.md) 中列出的四个子文档入口。

## 来源文档

- [Agent 上下文](../../raw/application-user-guide/agent-context.md) · [官网](https://help.aliyun.com/zh/model-studio/agent-context)


