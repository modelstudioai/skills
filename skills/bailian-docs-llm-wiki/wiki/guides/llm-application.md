# llm application

百炼平台的 LLM Application 提供两类核心构建范式：零代码的智能体应用（Agent）和低代码的工作流应用（Workflow），分别面向开放式任务规划与结构化流程编排。开发者可基于大模型，通过集成知识库、插件、MCP、API 等外部能力，突破模型原生限制，构建生产级 AI 应用。

## 支持的模型/功能

百炼支持两类主流应用形态及其对应能力：

- **智能体应用**：分为 Agent 1.0（旧版）和 Agent 2.0（新版）。Agent 1.0 以提示词驱动，按固定顺序调用知识库与插件；Agent 2.0 将知识库、MCP 等统一为工具，由模型自主规划调用时序与逻辑，支持完整“规划-执行-反思”链路回溯 [新版智能体应用（Agent 2.0）](../../raw/application-user-guide/llm-application/new-single-agent-application.md)。  
- **工作流应用**：提供 30+ 可视化节点，覆盖基础（大模型、多模态生成、知识库）、工具（API、MCP、插件、函数计算）、逻辑（条件判断、循环、批处理）、变量（赋值、处理）、数据（文档/图片/音视频/视频解析）及智能体（创建、群组）等全栈能力 [工作流应用](../../raw/application-user-guide/llm-application/workflow-application.md)。其中，智能体创建节点可在工作流内动态生成临时智能体，而智能体群组节点则调度多个已发布智能体协同完成复杂任务 [智能体创建节点](../../raw/application-user-guide/llm-application/workflow-application/agent-create-node.md)。

> **注意**：Agent 1.0 仅在旧版控制台支持，而 Agent 2.0 为当前推荐版本；但所有分享渠道（钉钉、微信、魔笔 UI）仅支持 Agent 1.0，Agent 2.0 仅支持 API 调用 [分享智能体应用](../../raw/application-user-guide/llm-application/application-publishing-and-sharing/share-an-application.md)。

## 关键参数

各节点共性参数保持一致，便于开发者复用经验：

- **模型通用参数**：`temperature`（控制随机性，默认 0.7）、`top_p`（控制多样性，默认 0.8）、`最长回复长度`（默认 1024 token）、`enable_thinking`（开启深度思考模式）、`thinking_budget`（思考过程 token 上限，默认 4000）——这些参数在大模型节点、意图分类节点、参数提取节点、智能体创建节点等中均存在且语义相同 [大模型节点](../../raw/application-user-guide/llm-application/workflow-application/llm-node.md)。  
- **工作流特有参数**：  
  - `批处理次数上限` 与 `并行运行数量`：用于批处理节点（默认 30 / 5）和大模型节点批量模式（默认 50 / 5），直接影响吞吐与资源消耗 [批处理节点](../../raw/application-user-guide/llm-application/workflow-application/batch-node.md)；  
  - `中间变量`：循环节点独有机制，用于跨轮次传递状态（如计数、累积结果），需显式定义初始值并在循环体内通过变量赋值节点更新 [循环节点](../../raw/application-user-guide/llm-application/workflow-application/loop-node.md)；  
  - `终止条件`：仅基于中间变量判断，不支持引用全局变量或数组元素，是循环提前退出的唯一可控方式。

## 使用方式

- **快速启动**：  
  - 智能体：访问 [应用管理](https://bailian.console.aliyun.com/flow-agent/app-center)，点击**创建智能体**（默认 Agent 2.0）；若需 Agent 1.0，点击弹窗底部**旧版 Agent 创建入口**跳转至旧版控制台 [新版智能体应用（Agent 2.0）](../../raw/application-user-guide/llm-application/new-single-agent-application.md)。  
  - 工作流：在控制台选择**创建工作流**，从节点库拖拽或使用 `+` 按钮添加节点，通过连线构建执行图；开始/结束节点自动存在且不可删除 [开始和结束节点](../../raw/application-user-guide/llm-application/workflow-application/start-end-node.md)。  

- **调试与调用**：  
  - 控制台内直接对话测试（智能体）或点击**测试工作流**（工作流）；  
  - CLI 方式：`bl app list` 查看应用列表，`bl app call --app-id <ID> --prompt "输入"` 发起调用 [使用 CLI](../../raw/application-user-guide/llm-application/llm-application-start-using/flow-agent-cli.md)；  
  - 异步任务：通过 `MA 异步任务节点` 或 API 异步提交后，前往 [任务中心](../../raw/application-user-guide/llm-application/flow-agent-task-center.md) 查询执行状态与结果。

## 限制和注意事项

- **文件处理限制**：文档解析单文件 ≤150 MB / ≤1.5 万页；图片 ≤20 MB；音频/视频 ≤512 MB；所有解析节点均**仅支持单文件**（非列表），且不支持公网不可达的私有 URL [文档解析节点](../../raw/application-user-guide/llm-application/workflow-application/document-extraction-node.md)。  
- **节点嵌套限制**：批处理体/循环体内**禁止嵌套批处理、循环、流程输出节点**，且无法拖入外部节点 [批处理节点](../../raw/application-user-guide/llm-application/workflow-application/batch-node.md)。  
- **沙箱隔离**：脚本节点运行于隔离沙箱，**禁止任何公网访问**（HTTP/HTTPS/DNS），需调用外部服务时必须使用 API/MCP/插件节点 [脚本节点](../../raw/application-user-guide/llm-application/workflow-application/script-node.md)。  
- **Agent 版本兼容性**：Agent 2.0 不支持 UI 分享、钉钉/微信机器人等前端渠道，仅开放 API 接口；Agent 1.0 的分享功能依赖旧版控制台，新版控制台中已移除相关入口 [分享智能体应用](../../raw/application-user-guide/llm-application/application-publishing-and-sharing/share-an-application.md)。

## 来源文档

- [智能体应用（Agent 1.0）](../../raw/application-user-guide/llm-application/single-agent-application.md)
- [工作流应用](../../raw/application-user-guide/llm-application/workflow-application.md)
- [概述](../../raw/application-user-guide/llm-application/workflow-application/introduction.md)
- [开始和结束节点](../../raw/application-user-guide/llm-application/workflow-application/start-end-node.md)
- [条件判断节点](../../raw/application-user-guide/llm-application/workflow-application/conditional-node.md)
- [循环节点](../../raw/application-user-guide/llm-application/workflow-application/loop-node.md)
- [批处理节点](../../raw/application-user-guide/llm-application/workflow-application/batch-node.md)
- [流程输出节点](../../raw/application-user-guide/llm-application/workflow-application/process-output-node.md)
- [大模型节点](../../raw/application-user-guide/llm-application/workflow-application/llm-node.md)
- [意图分类节点](../../raw/application-user-guide/llm-application/workflow-application/intent-node.md)
- [知识库节点](../../raw/application-user-guide/llm-application/workflow-application/knowledge-base-node.md)
- [参数提取节点](../../raw/application-user-guide/llm-application/workflow-application/parameter-extraction-node.md)
- [多模态生成节点](../../raw/application-user-guide/llm-application/workflow-application/multimodal-generation-node.md)
- [智能体创建节点](../../raw/application-user-guide/llm-application/workflow-application/agent-create-node.md)
- [智能体群组节点](../../raw/application-user-guide/llm-application/workflow-application/agent-group-node.md)
- [API节点](../../raw/application-user-guide/llm-application/workflow-application/api-node.md)
- [函数计算节点](../../raw/application-user-guide/llm-application/workflow-application/fc-node.md)
- [插件节点](../../raw/application-user-guide/llm-application/workflow-application/plugin-node.md)
- [MCP节点](../../raw/application-user-guide/llm-application/workflow-application/mcp-node.md)
- [脚本节点](../../raw/application-user-guide/llm-application/workflow-application/script-node.md)
- [应用组件节点](../../raw/application-user-guide/llm-application/workflow-application/component-node.md)
- [变量处理节点](../../raw/application-user-guide/llm-application/workflow-application/variable-processing-node.md)
- [AppFlow节点](../../raw/application-user-guide/llm-application/workflow-application/appflow-node.md)
- [变量赋值节点](../../raw/application-user-guide/llm-application/workflow-application/variable-assignment-node.md)
- [文档解析节点](../../raw/application-user-guide/llm-application/workflow-application/document-extraction-node.md)
- [图片解析节点](../../raw/application-user-guide/llm-application/workflow-application/image-extraction-node.md)
- [音频解析节点](../../raw/application-user-guide/llm-application/workflow-application/audio-extraction-node.md)
- [记忆库节点](../../raw/application-user-guide/llm-application/workflow-application/memory-node.md)
- [视频解析节点](../../raw/application-user-guide/llm-application/workflow-application/video-extraction-node.md)
- [MA 同步执行节点](../../raw/application-user-guide/llm-application/workflow-application/ma-sync-node.md)
- [数据连接器节点](../../raw/application-user-guide/llm-application/workflow-application/data-connector-node.md)
- [MA 异步任务节点](../../raw/application-user-guide/llm-application/workflow-application/ma-async-node.md)
- [新版智能体应用（Agent 2.0）](../../raw/application-user-guide/llm-application/new-single-agent-application.md)
- [开始使用](../../raw/application-user-guide/llm-application/llm-application-start-using.md)
- [概述](../../raw/application-user-guide/llm-application/llm-application-start-using/flow-agent-introduction.md)
- [使用 CLI](../../raw/application-user-guide/llm-application/llm-application-start-using/flow-agent-cli.md)
- [应用发布与分享](../../raw/application-user-guide/llm-application/application-publishing-and-sharing.md)
- [分享智能体应用](../../raw/application-user-guide/llm-application/application-publishing-and-sharing/share-an-application.md)
- [UI设计器](../../raw/application-user-guide/llm-application/application-publishing-and-sharing/ui-designer.md)
- [使用智能体或工作流作为组件](../../raw/application-user-guide/llm-application/application-publishing-and-sharing/use-agent-or-workflow-as-component.md)
- [任务中心](../../raw/application-user-guide/llm-application/flow-agent-task-center.md)
- [文件问答](../../raw/application-user-guide/llm-application/file-q-a.md)


