# llm application

百炼平台的 LLM Application（Flow Agent）是可视化应用开发平台，支持构建智能体应用和工作流应用两种类型。智能体应用通过自然语言配置实现零代码开发，适合开放式对话和知识问答；工作流应用通过节点编排实现低代码开发，适合固定流程的多步骤任务。两者均可通过 API 或 CLI 调用已发布的应用。

## 应用类型与选型

| 应用类型 | 开发方式 | 适用场景 |
| --- | --- | --- |
| [智能体应用（Agent 2.0）](../../raw/application-user-guide/llm-application/new-single-agent-application.md) | 零代码，自然语言配置 | 智能客服、知识问答、复杂任务规划 |
| 智能体应用（Agent 1.0） | 零代码，旧版控制台 | 意图单一的简单任务（仅旧版控制台支持） |
| [工作流应用](../../raw/application-user-guide/llm-application/workflow-application/introduction.md) | 低代码，可视化节点编排 | 报告生成、订单处理、多步骤审批 |

> **注意**：Agent 2.0 将知识库、MCP 等统一为工具并由智能体自主规划调用顺序，推荐新应用使用。Agent 1.0 仅在旧版控制台创建，且分享渠道（钉钉、微信、魔笔 UI）仅 Agent 1.0 支持，Agent 2.0 仅支持 API 调用。

## 支持的模型

### 智能体应用模型选择

Agent 2.0 提供**智能模式**和**指定模型**两类选项：

- **智能模式**包含 AUTO、性能、均衡、经济四个档位。AUTO 根据任务复杂度自动路由：简单任务→经济，中等任务→均衡，复杂任务→性能。上下文超过 200K Token 时至少路由到性能档。
- **指定模型**推荐选用具备强工具调用能力的模型（如千问-Max 系列）。

### 工作流大模型节点

支持千问系列及第三方模型（如 DeepSeek），具体以控制台为准。关键参数默认值：

| 参数 | 默认值 | 说明 |
| --- | --- | --- |
| temperature | 0.70 | 控制随机性 |
| top_p | 0.80 | 控制多样性 |
| enable_thinking | 开启 | 深度思考模式 |
| thinking_budget | 4000 | 思维链最大 token 数 |
| 最长回复长度 | 1024 | 输出最大 token 数 |

## 核心能力

### 扩展能力

- **知识库（RAG）**：连接文档、表格、图片三类知识库，支持必定调用、智能调用两种模式
- **MCP 服务**：通过标准 MCP 协议接入外部工具（高德地图、支付宝等）
- **插件**：官方插件和自定义插件，扩展联网搜索、代码执行等能力
- **[文件问答](../../raw/application-user-guide/llm-application/file-q-a.md)**：支持全文引用、切片检索、自定义处理三种模式，仅限北京地域

### 工作流节点体系

工作流提供以下分类节点：

- **基础节点**：大模型、多模态生成（图像/视频/音频）、知识库
- **逻辑节点**：条件判断、意图分类、循环（串行，1-1000次）、批处理（并行，默认上限30/并发5）、脚本（JS/Python）
- **工具节点**：API（HTTP GET/POST/PUT/PATCH/DELETE）、MCP、插件、函数计算、AppFlow、应用组件、数据连接器
- **变量节点**：变量处理（文本/JSON/聚合分组）、变量赋值、参数提取
- **数据解析节点**：文档（≤150MB）、图片（≤20MB）、音频（≤512MB）、视频（≤512MB）
- **智能体节点**：智能体创建（临时）、智能体群组（多Agent协作）、MA同步/异步执行

## 使用方式

### API 调用

应用发布后通过 API 调用，支持同步和异步模式。异步调用返回 Task ID，可在[任务中心](../../raw/application-user-guide/llm-application/flow-agent-task-center.md)查看执行状态。

### CLI 调用

```bash
bl app list                                    # 列出已发布应用
bl app call --app-id <应用ID> --prompt "问题"   # 调用应用
```

### 发布与分享

- **API 调用**：Agent 1.0 和 2.0 均支持
- **UI 设计器**：基于魔笔低代码平台构建网页界面，仅 Agent 1.0 和工作流支持
- **钉钉/微信**：仅 Agent 1.0 支持
- **发布为组件**：智能体或工作流可发布为组件供其他应用复用

## 限制与注意事项

- **脚本节点沙箱隔离**：无法访问公网，需通过 API/MCP/插件节点调用外部服务
- **批处理节点**：不支持嵌套（内部不能再添加批处理或循环节点）
- **函数计算节点**：超时固定 60 秒不可修改，仅支持杭州/北京/上海/深圳地域
- **API 节点超时**：默认 5 秒，范围 1-120 秒
- **文件问答地域限制**：仅适用于中国大陆版（北京地域）
- **循环与批处理区别**：循环串行执行支持中间变量跨轮传递；批处理并行执行但不支持跨元素状态共享
- **[流式输出](../concepts/streaming-output.md)**：结束节点的 JSON 输出模式不支持流式；AppFlow 节点不支持[流式输出](../concepts/streaming-output.md)

> **注意**：变量处理节点的"结果返回"功能即将下线，建议迁移至结束节点统一输出。

## 来源文档

- [开始使用](../../raw/application-user-guide/llm-application/llm-application-start-using.md) · [官网](https://help.aliyun.com/zh/model-studio/llm-application-start-using)
- [概述](../../raw/application-user-guide/llm-application/llm-application-start-using/flow-agent-introduction.md) · [官网](https://help.aliyun.com/zh/model-studio/flow-agent-introduction)
- [使用 CLI](../../raw/application-user-guide/llm-application/llm-application-start-using/flow-agent-cli.md) · [官网](https://help.aliyun.com/zh/model-studio/flow-agent-cli)
- [新版智能体应用（Agent 2.0）](../../raw/application-user-guide/llm-application/new-single-agent-application.md) · [官网](https://help.aliyun.com/zh/model-studio/new-single-agent-application)
- [工作流应用](../../raw/application-user-guide/llm-application/workflow-application.md) · [官网](https://help.aliyun.com/zh/model-studio/workflow-application)
- [概述](../../raw/application-user-guide/llm-application/workflow-application/introduction.md) · [官网](https://help.aliyun.com/zh/model-studio/workflow/introduction)
- [开始和结束节点](../../raw/application-user-guide/llm-application/workflow-application/start-end-node.md) · [官网](https://help.aliyun.com/zh/model-studio/workflow/start-end-node)
- [条件判断节点](../../raw/application-user-guide/llm-application/workflow-application/conditional-node.md) · [官网](https://help.aliyun.com/zh/model-studio/workflow/conditional-node)
- [循环节点](../../raw/application-user-guide/llm-application/workflow-application/loop-node.md) · [官网](https://help.aliyun.com/zh/model-studio/workflow/loop-node)
- [批处理节点](../../raw/application-user-guide/llm-application/workflow-application/batch-node.md) · [官网](https://help.aliyun.com/zh/model-studio/workflow/batch-node)
- [流程输出节点](../../raw/application-user-guide/llm-application/workflow-application/process-output-node.md) · [官网](https://help.aliyun.com/zh/model-studio/workflow/process-output-node)
- [Flow Agent](../../raw/application-user-guide/llm-application.md) · [官网](https://help.aliyun.com/zh/model-studio/llm-application)
- [知识库节点](../../raw/application-user-guide/llm-application/workflow-application/knowledge-base-node.md) · [官网](https://help.aliyun.com/zh/model-studio/workflow/knowledge-base-node)
- [意图分类节点](../../raw/application-user-guide/llm-application/workflow-application/intent-node.md) · [官网](https://help.aliyun.com/zh/model-studio/workflow/intent-node)
- [大模型节点](../../raw/application-user-guide/llm-application/workflow-application/llm-node.md) · [官网](https://help.aliyun.com/zh/model-studio/workflow/llm-node)
- [多模态生成节点](../../raw/application-user-guide/llm-application/workflow-application/multimodal-generation-node.md) · [官网](https://help.aliyun.com/zh/model-studio/workflow/multimodal-generation-node)
- [智能体创建节点](../../raw/application-user-guide/llm-application/workflow-application/agent-create-node.md) · [官网](https://help.aliyun.com/zh/model-studio/workflow/agent-create-node)
- [函数计算节点](../../raw/application-user-guide/llm-application/workflow-application/fc-node.md) · [官网](https://help.aliyun.com/zh/model-studio/workflow/fc-node)
- [API节点](../../raw/application-user-guide/llm-application/workflow-application/api-node.md) · [官网](https://help.aliyun.com/zh/model-studio/workflow/api-node)
- [插件节点](../../raw/application-user-guide/llm-application/workflow-application/plugin-node.md) · [官网](https://help.aliyun.com/zh/model-studio/workflow/plugin-node)
- [MCP节点](../../raw/application-user-guide/llm-application/workflow-application/mcp-node.md) · [官网](https://help.aliyun.com/zh/model-studio/workflow/mcp-node)
- [AppFlow节点](../../raw/application-user-guide/llm-application/workflow-application/appflow-node.md) · [官网](https://help.aliyun.com/zh/model-studio/workflow/appflow-node)
- [应用组件节点](../../raw/application-user-guide/llm-application/workflow-application/component-node.md) · [官网](https://help.aliyun.com/zh/model-studio/workflow/component-node)
- [变量处理节点](../../raw/application-user-guide/llm-application/workflow-application/variable-processing-node.md) · [官网](https://help.aliyun.com/zh/model-studio/workflow/variable-processing-node)
- [变量赋值节点](../../raw/application-user-guide/llm-application/workflow-application/variable-assignment-node.md) · [官网](https://help.aliyun.com/zh/model-studio/workflow/variable-assignment-node)
- [文档解析节点](../../raw/application-user-guide/llm-application/workflow-application/document-extraction-node.md) · [官网](https://help.aliyun.com/zh/model-studio/workflow/document-extraction-node)
- [图片解析节点](../../raw/application-user-guide/llm-application/workflow-application/image-extraction-node.md) · [官网](https://help.aliyun.com/zh/model-studio/workflow/image-extraction-node)
- [音频解析节点](../../raw/application-user-guide/llm-application/workflow-application/audio-extraction-node.md) · [官网](https://help.aliyun.com/zh/model-studio/workflow/audio-extraction-node)
- [视频解析节点](../../raw/application-user-guide/llm-application/workflow-application/video-extraction-node.md) · [官网](https://help.aliyun.com/zh/model-studio/workflow/video-extraction-node)
- [数据连接器节点](../../raw/application-user-guide/llm-application/workflow-application/data-connector-node.md) · [官网](https://help.aliyun.com/zh/model-studio/workflow/data-connector-node)
- [记忆库节点](../../raw/application-user-guide/llm-application/workflow-application/memory-node.md) · [官网](https://help.aliyun.com/zh/model-studio/workflow/memory-node)
- [MA 同步执行节点](../../raw/application-user-guide/llm-application/workflow-application/ma-sync-node.md) · [官网](https://help.aliyun.com/zh/model-studio/workflow/ma-sync-node)
- [脚本节点](../../raw/application-user-guide/llm-application/workflow-application/script-node.md) · [官网](https://help.aliyun.com/zh/model-studio/workflow/script-node)
- [MA 异步任务节点](../../raw/application-user-guide/llm-application/workflow-application/ma-async-node.md) · [官网](https://help.aliyun.com/zh/model-studio/workflow/ma-async-node)
- [任务中心](../../raw/application-user-guide/llm-application/flow-agent-task-center.md) · [官网](https://help.aliyun.com/zh/model-studio/flow-agent-task-center)
- [文件问答](../../raw/application-user-guide/llm-application/file-q-a.md) · [官网](https://help.aliyun.com/zh/model-studio/file-q-a)
- [智能体群组节点](../../raw/application-user-guide/llm-application/workflow-application/agent-group-node.md) · [官网](https://help.aliyun.com/zh/model-studio/workflow/agent-group-node)
- [应用发布与分享](../../raw/application-user-guide/llm-application/application-publishing-and-sharing.md) · [官网](https://help.aliyun.com/zh/model-studio/application-publishing-and-sharing)
- [分享智能体应用](../../raw/application-user-guide/llm-application/application-publishing-and-sharing/share-an-application.md) · [官网](https://help.aliyun.com/zh/model-studio/share-an-application)
- [使用智能体或工作流作为组件](../../raw/application-user-guide/llm-application/application-publishing-and-sharing/use-agent-or-workflow-as-component.md) · [官网](https://help.aliyun.com/zh/model-studio/use-agent-or-workflow-as-component)
- [UI设计器](../../raw/application-user-guide/llm-application/application-publishing-and-sharing/ui-designer.md) · [官网](https://help.aliyun.com/zh/model-studio/ui-designer)
- [智能体应用（Agent 1.0）](../../raw/application-user-guide/llm-application/single-agent-application.md) · [官网](https://help.aliyun.com/zh/model-studio/single-agent-application)
- [参数提取节点](../../raw/application-user-guide/llm-application/workflow-application/parameter-extraction-node.md) · [官网](https://help.aliyun.com/zh/model-studio/workflow/parameter-extraction-node)


