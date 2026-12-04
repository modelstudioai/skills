# agent context

Agent 上下文是百炼平台为智能体应用提供的上下文增强能力集合，用于在模型推理之外补充外部知识、历史记忆和第三方数据。它由 Knowledge（原 RAG）、Memory、Connector、ParseX 四个模块组成，开发者可按需组合接入自己的 Agent。

## 支持的模块与功能

根据 [Agent 上下文](../../raw/application-user-guide/agent-context.md) 的目录结构，当前包含以下四个子能力：

| 模块 | 定位 |
| --- | --- |
| Knowledge（原 RAG） | 知识库检索增强，为 Agent 提供领域文档问答依据 |
| Memory | 记忆库，维护跨会话的用户与会话状态 |
| Connector | 连接器，对接外部服务与数据源 |
| ParseX | 文档解析入口，为知识库等场景提供结构化内容 |

> **注意**：Knowledge 模块在文档中已标注为「原 RAG」，说明命名发生过变更。若你的代码或旧文档中仍使用 RAG 相关称谓，请以 [Agent 上下文](../../raw/application-user-guide/agent-context.md) 中的新命名为准。

## 关键参数

原始索引页仅列出模块入口，未给出具体参数字段。各模块的鉴权方式、库 ID、检索配置等参数需分别查阅对应子文档：

- `agent-context/knowledge-base.md` — Knowledge 知识库配置
- `agent-context/memory-library-overview.md` — Memory 记忆库概览
- `agent-context/overview.md` — Connector 概览
- `agent-context/getting-started-overview.md` — ParseX 快速入门

## 使用方式

1. 先确认 Agent 需要哪类上下文：静态领域知识选 Knowledge，跨轮次状态选 Memory，外部系统调用选 Connector。
2. 按上表进入对应子文档完成资源创建（如建库、导入文档、配置连接）。
3. 在 Agent 应用中引用已创建的上下文资源，由平台在推理时自动注入。
4. 文档类数据建议先经 ParseX 处理，再进入 Knowledge 检索链路。

## 限制和注意事项

- 本页为能力索引，不包含配额、计费与 SLA 信息，落地前请核对各子模块文档。
- 四个模块彼此独立，不存在统一的全局开关；启用其中一个不会自动启用其他模块。
- 由于 [Agent 上下文](../../raw/application-user-guide/agent-context.md) 未列出模型兼容矩阵，具体哪些模型支持上下文注入需在应用配置页实际验证。

## 来源文档

- [Agent 上下文](../../raw/application-user-guide/agent-context.md) · [官网](https://help.aliyun.com/zh/model-studio/agent-context)



