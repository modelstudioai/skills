# agent development llm application

阿里云百炼的 Flow Agent 平台提供可视化应用开发能力，支持构建智能体（Agent）和工作流（Workflow）两类核心应用。开发者可通过零代码或低代码方式，结合大模型、知识库检索增强（RAG）、MCP 工具调用及多模态处理能力，快速搭建解决复杂业务问题的 AI 应用。

## 1. 应用类型与选型

Flow Agent 主要包含两种应用形态，开发者应根据任务特性进行选择：

*   **智能体应用 (Agent)**：适用于开放式对话、基于私有资料问答或需要自主规划的任务。新版 **Agent 2.0** 将知识库、MCP 等统一为工具，由智能体自主规划调用顺序，具备更高的过程透明度和复杂任务处理能力 [开始使用](../../raw/application-user-guide/agent-development/llm-application/llm-application-start-using.md)。
*   **工作流应用 (Workflow)**：适用于步骤固定、需稳定可控执行链路的场景（如报告生成、订单处理）。通过可视化节点编排，串联大模型、API、逻辑判断等节点，降低编码成本 [工作流应用](../../raw/application-user-guide/agent-development/llm-application/workflow-application.md)。

> **注意**：旧版 Agent 1.0 仅适用于意图单一、流程固定的简单任务，且部分分享渠道（如钉钉、微信）仅支持 Agent 1.0。若无历史依赖，推荐优先使用 Agent 2.0 [新版智能体应用（Agent 2.0）](../../raw/application-user-guide/agent-development/llm-application/new-single-agent-application.md)。

## 2. 关键功能模块

### 2.1 智能体配置 (Agent 2.0)
在创建智能体时，核心配置包括模型选择、Prompt 设计和能力扩展：
*   **模型选择**：支持“智能模式”（AUTO/性能/均衡/经济）自动路由，或直接指定具体模型（如 `千问-Max`）。AUTO 模式会根据任务复杂度动态调整档位，上下文超过 200K Token 时至少路由至性能档 [新版智能体应用（Agent 2.0）](../../raw/application-user-guide/agent-development/llm-application/new-single-agent-application.md)。
*   **知识库集成**：通过 RAG 技术关联文档、表格或图片知识库，解决大模型知识陈旧和幻觉问题。支持“必定调用”、“智能调用”和“旧版调用”三种触发逻辑 [知识库节点](../../raw/application-user-guide/agent-development/llm-application/workflow-application/knowledge-base-node.md)。
*   **文件问答**：支持全文引用、切片检索和自定义处理三种模式，对上传的文档、图片、音视频进行内容理解 [文件问答](../../raw/application-user-guide/agent-development/llm-application/file-q-a.md)。

### 2.2 工作流节点体系
工作流由多种功能节点组合而成，主要分为以下几类：
*   **基础节点**：大模型节点（支持单次/批量处理）、多模态生成节点（图像/视频/音频生成）、知识库节点。
*   **逻辑节点**：条件判断（分支路由）、循环（数组/次数迭代）、批处理（并行执行）、意图分类。
*   **工具节点**：API 节点（HTTP 请求）、MCP 节点（标准化外部服务接入）、插件节点、函数计算节点。
*   **数据节点**：文档解析、图片解析、视频解析、音频解析，用于提取结构化信息 [概述](../../raw/application-user-guide/agent-development/llm-application/workflow-application/introduction.md)。

### 2.3 Prompt 优化与管理
*   **自动优化**：利用大模型重构原始 Prompt，提升结构清晰度和指令稳定性，该功能不计费 [Prompt自动优化](../../raw/application-user-guide/agent-development/llm-application/prompt/optimize-prompt.md)。
*   **样例库迁移**：原 Prompt 样例库功能已下线，建议将高质量问答对迁移至 Knowledge（原 RAG）表格库，以提供更灵活的少样本学习支持 [Prompt 样例库迁移到 Knowledge（原RAG） 表格库](../../raw/_short/migrate-sample-library-prompt-to-rag-table-libra-df8b12048e91db96.md)。

## 3. 关键参数说明

在配置大模型节点或智能体时，以下参数直接影响输出效果：

| 参数 | 默认值 | 说明 |
| :--- | :--- | :--- |
| **temperature** | 0.70 | 控制随机性，数值越高多样性越强。 |
| **top_p** | 0.80 | 核采样参数，控制输出多样性。 |
| **enable_thinking** | 开启 | 启用深度思考模式，输出推理过程，有助于提升复杂任务反思效果。 |
| **thinking_budget** | 4000 | 思考模式下思维链的最大输出 Tokens 数量。 |
| **最长回复长度** | 1024 | 模型生成的最大 Token 限制（不含提示词）。 |
| **记忆轮次** | 3 | 若开启本节点缓存，保留的历史对话轮数（1-50）。 |

*注：不同模型支持的参数可能存在差异，请以控制台实际显示为准 [大模型节点](../../raw/application-user-guide/agent-development/llm-application/workflow-application/llm-node.md)。*

## 4. 使用方式与发布

### 4.1 开发与调试
*   **控制台操作**：访问百炼控制台“我的应用”，创建智能体或工作流。在工作流中，可通过“测试应用”检查节点输入输出；若调用超时，需查看 API 调用说明中的超时配置 [概述](../../raw/application-user-guide/agent-development/llm-application/llm-application-start-using/flow-agent-introduction.md)。
*   **CLI 调用**：支持使用阿里云百炼 CLI (`bl app`) 列出和调用已发布的应用，便于自动化脚本集成 [使用 CLI](../../raw/application-user-guide/agent-development/llm-application/llm-application-start-using/flow-agent-cli.md)。

### 4.2 发布与集成
*   **API 调用**：所有应用均支持通过 API 同步或异步调用。异步调用返回 Task ID，可在“任务中心”查询执行状态和结果 [任务中心](../../raw/application-user-guide/agent-development/llm-application/flow-agent-task-center.md)。
*   **组件复用**：可将智能体或工作流发布为“组件”，供其他应用通过“应用组件节点”调用，实现功能模块化复用 [使用智能体或工作流作为组件](../../raw/_short/use-agent-or-workflow-as-component-a59370bbdacc9838.md)。
*   **UI 分享**：Agent 1.0 支持通过魔笔 UI 设计器发布网页应用，或通过钉钉、微信渠道分享。Agent 2.0 目前仅支持 API 调用，不支持上述直接分享渠道 [分享智能体应用](../../raw/application-user-guide/agent-development/llm-application/application-publishing-and-sharing/share-an-application.md)。

## 5. 限制与注意事项

*   **地域限制**：文件问答等功能目前仅适用于中国大陆版（北京地域）[文件问答](../../raw/application-user-guide/agent-development/llm-application/file-q-a.md)。
*   **脚本沙箱限制**：工作流中的脚本节点运行在隔离沙箱中，**无法直接访问公网**。如需调用外部 HTTP 服务，必须使用 API 节点、插件节点或 MCP 节点 [脚本节点](../../raw/application-user-guide/agent-development/llm-application/workflow-application/script-node.md)。
*   **批处理与循环嵌套**：批处理节点内部不支持嵌套另一个批处理节点或循环节点；批处理体内也不支持添加流程输出节点 [批处理节点](../../raw/application-user-guide/agent-development/llm-application/workflow-application/batch-node.md)。
*   **计费说明**：大模型调用产生费用，部分官方插件（如夸克搜索、图片生成）限时免费但需申请开通。Prompt 自动优化功能不计费 [插件概述](../../raw/application-user-guide/agent-development/llm-application/plug-in/plug-in-overview.md)。

## 来源文档

- [Flow Agent](../../raw/application-user-guide/agent-development/llm-application.md) · [官网](https://help.aliyun.com/zh/model-studio/llm-application)
- [开始使用](../../raw/application-user-guide/agent-development/llm-application/llm-application-start-using.md) · [官网](https://help.aliyun.com/zh/model-studio/llm-application-start-using)
- [概述](../../raw/application-user-guide/agent-development/llm-application/llm-application-start-using/flow-agent-introduction.md) · [官网](https://help.aliyun.com/zh/model-studio/flow-agent-introduction)
- [使用 CLI](../../raw/application-user-guide/agent-development/llm-application/llm-application-start-using/flow-agent-cli.md) · [官网](https://help.aliyun.com/zh/model-studio/flow-agent-cli)
- [新版智能体应用（Agent 2.0）](../../raw/application-user-guide/agent-development/llm-application/new-single-agent-application.md) · [官网](https://help.aliyun.com/zh/model-studio/new-single-agent-application)
- [0代码构建私有知识问答应用](../../raw/_short/build-knowledge-base-qa-assistant-without-coding-117468a8b3869dc4.md) · [官网](https://help.aliyun.com/zh/model-studio/build-knowledge-base-qa-assistant-without-coding)
- [工作流应用](../../raw/application-user-guide/agent-development/llm-application/workflow-application.md) · [官网](https://help.aliyun.com/zh/model-studio/workflow-application)
- [概述](../../raw/application-user-guide/agent-development/llm-application/workflow-application/introduction.md) · [官网](https://help.aliyun.com/zh/model-studio/workflow/introduction)
- [开始和结束节点](../../raw/application-user-guide/agent-development/llm-application/workflow-application/start-end-node.md) · [官网](https://help.aliyun.com/zh/model-studio/workflow/start-end-node)
- [条件判断节点](../../raw/application-user-guide/agent-development/llm-application/workflow-application/conditional-node.md) · [官网](https://help.aliyun.com/zh/model-studio/workflow/conditional-node)
- [循环节点](../../raw/application-user-guide/agent-development/llm-application/workflow-application/loop-node.md) · [官网](https://help.aliyun.com/zh/model-studio/workflow/loop-node)
- [批处理节点](../../raw/application-user-guide/agent-development/llm-application/workflow-application/batch-node.md) · [官网](https://help.aliyun.com/zh/model-studio/workflow/batch-node)
- [大模型节点](../../raw/application-user-guide/agent-development/llm-application/workflow-application/llm-node.md) · [官网](https://help.aliyun.com/zh/model-studio/workflow/llm-node)
- [知识库节点](../../raw/application-user-guide/agent-development/llm-application/workflow-application/knowledge-base-node.md) · [官网](https://help.aliyun.com/zh/model-studio/workflow/knowledge-base-node)
- [参数提取节点](../../raw/application-user-guide/agent-development/llm-application/workflow-application/parameter-extraction-node.md) · [官网](https://help.aliyun.com/zh/model-studio/workflow/parameter-extraction-node)
- [意图分类节点](../../raw/application-user-guide/agent-development/llm-application/workflow-application/intent-node.md) · [官网](https://help.aliyun.com/zh/model-studio/workflow/intent-node)
- [智能体创建节点](../../raw/application-user-guide/agent-development/llm-application/workflow-application/agent-create-node.md) · [官网](https://help.aliyun.com/zh/model-studio/workflow/agent-create-node)
- [多模态生成节点](../../raw/application-user-guide/agent-development/llm-application/workflow-application/multimodal-generation-node.md) · [官网](https://help.aliyun.com/zh/model-studio/workflow/multimodal-generation-node)
- [智能体群组节点](../../raw/application-user-guide/agent-development/llm-application/workflow-application/agent-group-node.md) · [官网](https://help.aliyun.com/zh/model-studio/workflow/agent-group-node)
- [API节点](../../raw/application-user-guide/agent-development/llm-application/workflow-application/api-node.md) · [官网](https://help.aliyun.com/zh/model-studio/workflow/api-node)
- [函数计算节点](../../raw/application-user-guide/agent-development/llm-application/workflow-application/fc-node.md) · [官网](https://help.aliyun.com/zh/model-studio/workflow/fc-node)
- [脚本节点](../../raw/application-user-guide/agent-development/llm-application/workflow-application/script-node.md) · [官网](https://help.aliyun.com/zh/model-studio/workflow/script-node)
- [插件节点](../../raw/application-user-guide/agent-development/llm-application/workflow-application/plugin-node.md) · [官网](https://help.aliyun.com/zh/model-studio/workflow/plugin-node)
- [MCP节点](../../raw/application-user-guide/agent-development/llm-application/workflow-application/mcp-node.md) · [官网](https://help.aliyun.com/zh/model-studio/workflow/mcp-node)
- [AppFlow节点](../../raw/application-user-guide/agent-development/llm-application/workflow-application/appflow-node.md) · [官网](https://help.aliyun.com/zh/model-studio/workflow/appflow-node)
- [应用组件节点](../../raw/application-user-guide/agent-development/llm-application/workflow-application/component-node.md) · [官网](https://help.aliyun.com/zh/model-studio/workflow/component-node)
- [变量处理节点](../../raw/application-user-guide/agent-development/llm-application/workflow-application/variable-processing-node.md) · [官网](https://help.aliyun.com/zh/model-studio/workflow/variable-processing-node)
- [变量赋值节点](../../raw/application-user-guide/agent-development/llm-application/workflow-application/variable-assignment-node.md) · [官网](https://help.aliyun.com/zh/model-studio/workflow/variable-assignment-node)
- [文档解析节点](../../raw/application-user-guide/agent-development/llm-application/workflow-application/document-extraction-node.md) · [官网](https://help.aliyun.com/zh/model-studio/workflow/document-extraction-node)
- [图片解析节点](../../raw/application-user-guide/agent-development/llm-application/workflow-application/image-extraction-node.md) · [官网](https://help.aliyun.com/zh/model-studio/workflow/image-extraction-node)
- [视频解析节点](../../raw/application-user-guide/agent-development/llm-application/workflow-application/video-extraction-node.md) · [官网](https://help.aliyun.com/zh/model-studio/workflow/video-extraction-node)
- [音频解析节点](../../raw/application-user-guide/agent-development/llm-application/workflow-application/audio-extraction-node.md) · [官网](https://help.aliyun.com/zh/model-studio/workflow/audio-extraction-node)
- [记忆库节点](../../raw/application-user-guide/agent-development/llm-application/workflow-application/memory-node.md) · [官网](https://help.aliyun.com/zh/model-studio/workflow/memory-node)
- [数据连接器节点](../../raw/application-user-guide/agent-development/llm-application/workflow-application/data-connector-node.md) · [官网](https://help.aliyun.com/zh/model-studio/workflow/data-connector-node)
- [MA 同步执行节点](../../raw/application-user-guide/agent-development/llm-application/workflow-application/ma-sync-node.md) · [官网](https://help.aliyun.com/zh/model-studio/workflow/ma-sync-node)
- [MA 异步任务节点](../../raw/application-user-guide/agent-development/llm-application/workflow-application/ma-async-node.md) · [官网](https://help.aliyun.com/zh/model-studio/workflow/ma-async-node)
- [任务中心](../../raw/application-user-guide/agent-development/llm-application/flow-agent-task-center.md) · [官网](https://help.aliyun.com/zh/model-studio/flow-agent-task-center)
- [Prompt](../../raw/application-user-guide/agent-development/llm-application/prompt.md) · [官网](https://help.aliyun.com/zh/model-studio/prompt)
- [文件问答](../../raw/application-user-guide/agent-development/llm-application/file-q-a.md) · [官网](https://help.aliyun.com/zh/model-studio/file-q-a)
- [Prompt 样例库迁移到 Knowledge（原RAG） 表格库](../../raw/_short/migrate-sample-library-prompt-to-rag-table-libra-df8b12048e91db96.md) · [官网](https://help.aliyun.com/zh/model-studio/migrate-sample-library-prompt-to-rag-table-library)
- [使用Prompt样例库优化模型输出](../../raw/application-user-guide/agent-development/llm-application/prompt/prompt-sample-optimization.md) · [官网](https://help.aliyun.com/zh/model-studio/prompt-sample-optimization)
- [Prompt自动优化](../../raw/application-user-guide/agent-development/llm-application/prompt/optimize-prompt.md) · [官网](https://help.aliyun.com/zh/model-studio/optimize-prompt)
- [插件](../../raw/application-user-guide/agent-development/llm-application/plug-in.md) · [官网](https://help.aliyun.com/zh/model-studio/plug-in)
- [插件概述](../../raw/application-user-guide/agent-development/llm-application/plug-in/plug-in-overview.md) · [官网](https://help.aliyun.com/zh/model-studio/plug-in-overview)
- [官方和第三方插件](../../raw/application-user-guide/agent-development/llm-application/plug-in/plugins.md) · [官网](https://help.aliyun.com/zh/model-studio/plugins)
- [自定义插件](../../raw/application-user-guide/agent-development/llm-application/plug-in/custom-plug-ins.md) · [官网](https://help.aliyun.com/zh/model-studio/custom-plug-ins)
- [应用发布与分享](../../raw/application-user-guide/agent-development/llm-application/application-publishing-and-sharing.md) · [官网](https://help.aliyun.com/zh/model-studio/application-publishing-and-sharing)
- [分享智能体应用](../../raw/application-user-guide/agent-development/llm-application/application-publishing-and-sharing/share-an-application.md) · [官网](https://help.aliyun.com/zh/model-studio/share-an-application)
- [UI设计器](../../raw/application-user-guide/agent-development/llm-application/application-publishing-and-sharing/ui-designer.md) · [官网](https://help.aliyun.com/zh/model-studio/ui-designer)
- [使用智能体或工作流作为组件](../../raw/_short/use-agent-or-workflow-as-component-a59370bbdacc9838.md) · [官网](https://help.aliyun.com/zh/model-studio/use-agent-or-workflow-as-component)
- [应用调用](../../raw/application-user-guide/agent-development/llm-application/bailian-application-calling.md) · [官网](https://help.aliyun.com/zh/model-studio/bailian-application-calling)
- [调用智能体应用](../../raw/_short/call-single-agent-application-7bb88312c0915edf.md) · [官网](https://help.aliyun.com/zh/model-studio/call-single-agent-application)
- [调用工作流应用](../../raw/application-user-guide/agent-development/llm-application/bailian-application-calling/invoke-workflow-application.md) · [官网](https://help.aliyun.com/zh/model-studio/invoke-workflow-application)
- [应用的自定义参数传递](../../raw/_short/pass-through-of-application-parameters-1967bbe8cc08ce9f.md) · [官网](https://help.aliyun.com/zh/model-studio/pass-through-of-application-parameters)
- [权限管理](../../raw/application-user-guide/agent-development/llm-application/application-permission-management.md) · [官网](https://help.aliyun.com/zh/model-studio/application-permission-management)
- [应用限流](../../raw/application-user-guide/agent-development/llm-application/bailian-application-calling/flow-agent-rate-limiting.md) · [官网](https://help.aliyun.com/zh/model-studio/flow-agent-rate-limiting)
- [权限管理](../../raw/_short/application-permission-management-overview-120c7de0a1f705a5.md) · [官网](https://help.aliyun.com/zh/model-studio/application-permission-management-overview)
- [流程输出节点](../../raw/application-user-guide/agent-development/llm-application/workflow-application/process-output-node.md) · [官网](https://help.aliyun.com/zh/model-studio/workflow/process-output-node)


