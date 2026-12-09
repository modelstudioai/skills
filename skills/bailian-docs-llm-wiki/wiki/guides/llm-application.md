# llm application

百炼平台的 LLM Application（Flow Agent）提供可视化应用开发能力，支持构建智能体应用和工作流应用两种类型。开发者可通过零代码或低代码方式将大模型与知识库、外部工具、MCP 服务等连接，快速构建面向真实业务场景的 AI 应用，并通过 API 或 CLI 进行调用。

## 应用类型

平台提供两种核心应用类型，按任务特征选择：

| 应用类型 | 编排方式 | 适用场景 |
|---------|---------|---------|
| **智能体应用** | 自然语言配置（零代码），模型自主规划工具调用 | 智能客服、知识问答、开放式对话 |
| **工作流应用** | 可视化节点编排（低代码），固定流程串联多步骤 | 报告生成、订单处理、多步骤审批 |

详见 [概述](../../raw/application-user-guide/llm-application/llm-application-start-using/flow-agent-introduction.md)。

### 智能体版本选型

- **Agent 2.0**（推荐）：将知识库、MCP 统一为工具，由智能体自主规划调用顺序，完整展示"规划-执行-反思"链路。支持智能模式（AUTO/性能/均衡/经济四档自动路由）。
- **Agent 1.0**（旧版）：先检索知识库再决策是否调用其他工具，仅展示最终结果。适用于意图单一的简单任务。

> **注意**：Agent 2.0 仅支持 API 调用；Agent 1.0 额外支持魔笔 UI、钉钉、微信等分享渠道。新建应用默认创建 Agent 2.0，如需旧版需通过弹窗底部入口跳转至旧版控制台。参见 [新版智能体应用（Agent 2.0）](../../raw/application-user-guide/llm-application/new-single-agent-application.md) 和 [分享智能体应用](../../raw/application-user-guide/llm-application/application-publishing-and-sharing/share-an-application.md)。

## 支持的模型与关键参数

### 模型选择

智能体和工作流中的大模型节点均支持千问系列模型及第三方模型（如 DeepSeek），实际可选模型以控制台为准。Agent 2.0 推荐使用具备强工具调用能力的 `千问-Max` 系列。

### 通用模型参数

以下参数在大模型节点、意图分类节点、参数提取节点、智能体创建节点中通用：

| 参数 | 默认值 | 说明 |
|------|--------|------|
| 最长回复长度 | 1024 | 模型输出最大 token 数 |
| temperature | 0.70 | 控制随机性，取值 [0, 2) |
| top_p | 0.80 | 控制多样性 |
| enable_thinking | 开启 | 深度思考模式 |
| thinking_budget | 4000 | 思维链最大输出 tokens |
| enable_search | 关闭 | 联网搜索（部分模型不支持） |

详见 [大模型节点](../../raw/application-user-guide/llm-application/workflow-application/llm-node.md)。

### Agent 2.0 智能模式

| 档位 | 定位 | 上下文 |
|------|------|--------|
| AUTO | 按任务复杂度动态路由 | 自适应 |
| 性能 | 速度质量兼顾 | 1M |
| 均衡 | 推理增强 | 256K |
| 经济 | 高性价比 | 256K |

当上下文 Token 超过 200K 时，AUTO 至少路由到性能档。

## 工作流节点体系

工作流由开始节点和结束节点包裹，中间可组合以下节点类型：

### 基础节点
- **大模型节点**：调用 LLM 生成文本，支持单次/批量处理模式，批量并行数 1-10
- **知识库节点**：RAG 检索，支持文档/表格/图片三类知识库，可配置必定调用或智能调用
- **多模态生成节点**：调用图像/视频/音频生成模型

### 逻辑节点
- **条件判断节点**：基于变量比较的分支路由，条件组间为"或"关系
- **意图分类节点**：LLM 驱动的意图识别，最多 60 个意图，支持单选/多选模式
- **循环节点**：串行遍历数组或指定次数（1-1000），支持中间变量跨轮传递
- **批处理节点**：并行处理数组元素，默认并行数 5，上限 30 次

### 工具节点
- **API 节点**：HTTP 调用外部服务，支持 GET/POST/PUT/PATCH/DELETE，超时 1-120 秒
- **MCP 节点**：通过 MCP 协议接入官方或自定义服务工具
- **插件节点**：调用官方/自定义插件，每节点一个工具
- **脚本节点**：JavaScript（V8/ES2022）或 Python 沙箱执行，**无法访问公网**
- **函数计算节点**：调用阿里云 FC 服务，超时固定 60 秒
- **AppFlow 节点**：调用阿里云 AppFlow 连接流

### 数据解析节点
- **文档解析**：支持 PDF/DOC/PPT/MD/TXT/Excel，单文件 ≤150MB / ≤1.5 万页
- **图片解析**：支持 PNG/JPG/BMP/GIF，单文件 ≤20MB，支持列表解析
- **音频解析**：ASR 转录 + 时间坐标，单文件 ≤512MB
- **视频解析**：语音转录 + 关键帧提取 + 画面描述，单文件 ≤512MB

### 智能体节点
- **智能体创建节点**：在工作流内动态创建临时智能体，可配知识库（最多 5 个）和插件
- **智能体群组节点**：多个已发布智能体组成群组，决策模型自动调度协作
- **MA 同步/异步节点**：调用托管智能体（Managed Agent），异步模式不阻塞工作流

### 变量节点
- **变量处理节点**：文本模板、JSON 组装、聚合分组（多分支取非空值）
- **变量赋值节点**：写回会话变量/内置变量/循环中间变量
- **参数提取节点**：LLM 从非结构化内容提取结构化参数，VL 模型支持图片/视频

详见 [工作流应用概述](../../raw/application-user-guide/llm-application/workflow-application/introduction.md)。

## 使用方式

### API 调用

应用发布后通过 API 调用，支持同步和异步两种模式。异步调用立即返回 Task ID，可在[任务中心](../../raw/application-user-guide/llm-application/flow-agent-task-center.md)查看执行状态与结果。

### CLI 调用

```bash
bl app list                                    # 列出已发布应用
bl app call --app-id <应用ID> --prompt "问题"   # 调用应用
```

详见 [使用 CLI](../../raw/application-user-guide/llm-application/llm-application-start-using/flow-agent-cli.md)。

### 组件复用

智能体或工作流可发布为组件，供其他应用通过应用组件节点引用，实现功能模块化复用。

### 文件问答

智能体应用支持上传文件后进行问答，提供三种处理模式：
- **全文引用**：整体传入模型，适合总结/翻译，受上下文长度限制
- **切片检索（RAG）**：切片后检索相关片段，适合长文档精确问答
- **自定义处理**：模型自主调用工具处理文件，适合图片转换等复杂操作

> **注意**：文件问答功能仅适用于中国大陆版（北京地域）。处理图片等视觉类文件时需选择千问 VL 系列等多模态模型。

## 限制与注意事项

1. **脚本节点网络隔离**：脚本在沙箱中执行，无法发起 HTTP 请求或 DNS 解析，需通过 API/MCP/插件节点访问外部服务。
2. **批处理嵌套限制**：批处理体内不能再添加批处理或循环节点。
3. **函数计算超时**：FC 节点超时固定 60 秒，不可修改。
4. **流式输出限制**：结束节点的 JSON 输出模式不支持流式输出；AppFlow 节点不支持流式输出。
5. **异步任务限流**：异步任务提交与同步调用共享单应用 QPS 配额。
6. **UI 设计器归属要求**：百炼应用、API Key 和 UI 设计需归属同一业务空间。
7. **记忆轮次**：大模型节点本节点缓存记忆轮次范围 1-50，默认 3 轮。

## 来源文档

- [智能体应用（Agent 1.0）](../../raw/application-user-guide/llm-application/single-agent-application.md) · [官网](https://help.aliyun.com/zh/model-studio/single-agent-application)
- [工作流应用](../../raw/application-user-guide/llm-application/workflow-application.md) · [官网](https://help.aliyun.com/zh/model-studio/workflow-application)
- [Flow Agent](../../raw/application-user-guide/llm-application.md) · [官网](https://help.aliyun.com/zh/model-studio/llm-application)
- [概述](../../raw/application-user-guide/llm-application/workflow-application/introduction.md) · [官网](https://help.aliyun.com/zh/model-studio/workflow/introduction)
- [开始和结束节点](../../raw/application-user-guide/llm-application/workflow-application/start-end-node.md) · [官网](https://help.aliyun.com/zh/model-studio/workflow/start-end-node)
- [循环节点](../../raw/application-user-guide/llm-application/workflow-application/loop-node.md) · [官网](https://help.aliyun.com/zh/model-studio/workflow/loop-node)
- [条件判断节点](../../raw/application-user-guide/llm-application/workflow-application/conditional-node.md) · [官网](https://help.aliyun.com/zh/model-studio/workflow/conditional-node)
- [批处理节点](../../raw/application-user-guide/llm-application/workflow-application/batch-node.md) · [官网](https://help.aliyun.com/zh/model-studio/workflow/batch-node)
- [流程输出节点](../../raw/application-user-guide/llm-application/workflow-application/process-output-node.md) · [官网](https://help.aliyun.com/zh/model-studio/workflow/process-output-node)
- [大模型节点](../../raw/application-user-guide/llm-application/workflow-application/llm-node.md) · [官网](https://help.aliyun.com/zh/model-studio/workflow/llm-node)
- [意图分类节点](../../raw/application-user-guide/llm-application/workflow-application/intent-node.md) · [官网](https://help.aliyun.com/zh/model-studio/workflow/intent-node)
- [知识库节点](../../raw/application-user-guide/llm-application/workflow-application/knowledge-base-node.md) · [官网](https://help.aliyun.com/zh/model-studio/workflow/knowledge-base-node)
- [参数提取节点](../../raw/application-user-guide/llm-application/workflow-application/parameter-extraction-node.md) · [官网](https://help.aliyun.com/zh/model-studio/workflow/parameter-extraction-node)
- [智能体创建节点](../../raw/application-user-guide/llm-application/workflow-application/agent-create-node.md) · [官网](https://help.aliyun.com/zh/model-studio/workflow/agent-create-node)
- [多模态生成节点](../../raw/application-user-guide/llm-application/workflow-application/multimodal-generation-node.md) · [官网](https://help.aliyun.com/zh/model-studio/workflow/multimodal-generation-node)
- [智能体群组节点](../../raw/application-user-guide/llm-application/workflow-application/agent-group-node.md) · [官网](https://help.aliyun.com/zh/model-studio/workflow/agent-group-node)
- [函数计算节点](../../raw/application-user-guide/llm-application/workflow-application/fc-node.md) · [官网](https://help.aliyun.com/zh/model-studio/workflow/fc-node)
- [API节点](../../raw/application-user-guide/llm-application/workflow-application/api-node.md) · [官网](https://help.aliyun.com/zh/model-studio/workflow/api-node)
- [脚本节点](../../raw/application-user-guide/llm-application/workflow-application/script-node.md) · [官网](https://help.aliyun.com/zh/model-studio/workflow/script-node)
- [插件节点](../../raw/application-user-guide/llm-application/workflow-application/plugin-node.md) · [官网](https://help.aliyun.com/zh/model-studio/workflow/plugin-node)
- [AppFlow节点](../../raw/application-user-guide/llm-application/workflow-application/appflow-node.md) · [官网](https://help.aliyun.com/zh/model-studio/workflow/appflow-node)
- [MCP节点](../../raw/application-user-guide/llm-application/workflow-application/mcp-node.md) · [官网](https://help.aliyun.com/zh/model-studio/workflow/mcp-node)
- [变量处理节点](../../raw/application-user-guide/llm-application/workflow-application/variable-processing-node.md) · [官网](https://help.aliyun.com/zh/model-studio/workflow/variable-processing-node)
- [应用组件节点](../../raw/application-user-guide/llm-application/workflow-application/component-node.md) · [官网](https://help.aliyun.com/zh/model-studio/workflow/component-node)
- [变量赋值节点](../../raw/application-user-guide/llm-application/workflow-application/variable-assignment-node.md) · [官网](https://help.aliyun.com/zh/model-studio/workflow/variable-assignment-node)
- [文档解析节点](../../raw/application-user-guide/llm-application/workflow-application/document-extraction-node.md) · [官网](https://help.aliyun.com/zh/model-studio/workflow/document-extraction-node)
- [图片解析节点](../../raw/application-user-guide/llm-application/workflow-application/image-extraction-node.md) · [官网](https://help.aliyun.com/zh/model-studio/workflow/image-extraction-node)
- [音频解析节点](../../raw/application-user-guide/llm-application/workflow-application/audio-extraction-node.md) · [官网](https://help.aliyun.com/zh/model-studio/workflow/audio-extraction-node)
- [视频解析节点](../../raw/application-user-guide/llm-application/workflow-application/video-extraction-node.md) · [官网](https://help.aliyun.com/zh/model-studio/workflow/video-extraction-node)
- [数据连接器节点](../../raw/application-user-guide/llm-application/workflow-application/data-connector-node.md) · [官网](https://help.aliyun.com/zh/model-studio/workflow/data-connector-node)
- [MA 同步执行节点](../../raw/application-user-guide/llm-application/workflow-application/ma-sync-node.md) · [官网](https://help.aliyun.com/zh/model-studio/workflow/ma-sync-node)
- [记忆库节点](../../raw/application-user-guide/llm-application/workflow-application/memory-node.md) · [官网](https://help.aliyun.com/zh/model-studio/workflow/memory-node)
- [MA 异步任务节点](../../raw/application-user-guide/llm-application/workflow-application/ma-async-node.md) · [官网](https://help.aliyun.com/zh/model-studio/workflow/ma-async-node)
- [应用发布与分享](../../raw/application-user-guide/llm-application/application-publishing-and-sharing.md) · [官网](https://help.aliyun.com/zh/model-studio/application-publishing-and-sharing)
- [使用智能体或工作流作为组件](../../raw/application-user-guide/llm-application/application-publishing-and-sharing/use-agent-or-workflow-as-component.md) · [官网](https://help.aliyun.com/zh/model-studio/use-agent-or-workflow-as-component)
- [开始使用](../../raw/application-user-guide/llm-application/llm-application-start-using.md) · [官网](https://help.aliyun.com/zh/model-studio/llm-application-start-using)
- [概述](../../raw/application-user-guide/llm-application/llm-application-start-using/flow-agent-introduction.md) · [官网](https://help.aliyun.com/zh/model-studio/flow-agent-introduction)
- [使用 CLI](../../raw/application-user-guide/llm-application/llm-application-start-using/flow-agent-cli.md) · [官网](https://help.aliyun.com/zh/model-studio/flow-agent-cli)
- [新版智能体应用（Agent 2.0）](../../raw/application-user-guide/llm-application/new-single-agent-application.md) · [官网](https://help.aliyun.com/zh/model-studio/new-single-agent-application)
- [任务中心](../../raw/application-user-guide/llm-application/flow-agent-task-center.md) · [官网](https://help.aliyun.com/zh/model-studio/flow-agent-task-center)
- [文件问答](../../raw/application-user-guide/llm-application/file-q-a.md) · [官网](https://help.aliyun.com/zh/model-studio/file-q-a)
- [分享智能体应用](../../raw/application-user-guide/llm-application/application-publishing-and-sharing/share-an-application.md) · [官网](https://help.aliyun.com/zh/model-studio/share-an-application)
- [UI设计器](../../raw/application-user-guide/llm-application/application-publishing-and-sharing/ui-designer.md) · [官网](https://help.aliyun.com/zh/model-studio/ui-designer)


