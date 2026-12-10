# agent development

百炼平台的 Agent 开发运行能力由若干相对独立的组件构成，分别覆盖托管式 Agent 运行、流程编排式 Agent、沙箱执行环境与应用模板分发。本文基于 [Agent 开发运行](../../raw/application-user-guide/agent-development.md) 的目录结构，梳理各组件的定位、入口与选型思路，供开发者在接入前快速定位所需文档。

## 组件构成

[Agent 开发运行](../../raw/application-user-guide/agent-development.md) 顶层列出四个入口，对应四类不同的开发形态：

| 组件 | 文档路径（相对原文） | 定位 |
| --- | --- | --- |
| Managed Agent | `agent-development/managed-agents.md` | 由平台托管的 Agent 运行形态，开发者关注 Agent 定义与调用，运行过程由平台管理 |
| Flow Agent | `llm-application.md` | 以流程/编排方式组织的大模型应用，对应 LLM 应用文档体系 |
| Harness Sandbox | `agent-development/sandbox.md` | Agent 执行环境（沙箱），用于隔离运行 Agent 产生的代码或工具调用 |
| 应用广场 | `agent-development/application-gallery.md` | 应用模板与示例的浏览、复用入口 |

> **注意**：Flow Agent 的链接指向 `llm-application.md`，与其他三项位于 `agent-development/` 子目录下的文档不在同一层级。检索或做本地文档镜像时，按目录名批量抓取会遗漏 Flow Agent 的正文，需单独处理该路径。

## 使用方式

原文为导航型页面，实际接入步骤需进入对应子文档。建议按以下顺序确定路径：

1. **确定 Agent 形态**：需要平台托管运行时的，从 Managed Agent 入手；需要显式控制多步骤流程、分支与节点编排的，从 Flow Agent 入手。
2. **确定执行环境**：若 Agent 需要执行代码、调用外部工具或处理不可信输入，先阅读 Harness Sandbox，明确隔离边界与可用能力。
3. **复用现成模板**：在应用广场中查找相近场景的应用，作为初始配置再改造，减少从零搭建的成本。

各组件的具体 API、SDK 与配置项，均以 [Agent 开发运行](../../raw/application-user-guide/agent-development.md) 所指向的子文档为准。

## 关键参数

> **注意**：[Agent 开发运行](../../raw/application-user-guide/agent-development.md) 仅包含目录链接，未给出任何模型清单、请求参数、鉴权方式或配额说明。请勿以本页作为参数依据；模型支持范围、必填字段、超时与并发限制等，需在 Managed Agent、Flow Agent、Harness Sandbox 各自的正文中确认。

## 限制和注意事项

- **信息粒度**：本页是索引级说明，不承诺任何组件的功能细节；组件能力可能随版本迭代变化，以子文档最新内容为准。
- **组件边界**：Managed Agent 与 Flow Agent 属于两种不同的开发范式，混用前先确认二者的会话状态、工具调用与计费口径是否一致。
- **沙箱依赖**：涉及代码执行或工具调用的 Agent，应在设计阶段就纳入 Harness Sandbox 的约束（可用运行时、网络与文件系统权限），避免上线后返工。
- **文档时效**：若子文档与本索引的链接结构出现不一致（如 Flow Agent 路径迁移），以实际可访问的正文页面为准，并同步更新内部引用。

## 来源文档

- [Agent 开发运行](../../raw/application-user-guide/agent-development.md) · [官网](https://help.aliyun.com/zh/model-studio/agent-development)


