# llm application

Flow Agent 是阿里云百炼提供的可视化 LLM 应用开发平台，支持以零代码/低代码方式构建、调试和发布**智能体应用**与**工作流应用**，通过知识库检索（RAG）、外部工具调用（插件 / MCP / API）和记忆能力突破大模型原生边界。本页面向开发者，汇总应用类型选型、模型与参数配置、调用与发布方式，以及各类硬性限制。整体入口见 [概述](../../raw/application-user-guide/llm-application/llm-application-start-using/flow-agent-introduction.md)。

## 应用类型与选型

| 应用类型 | 编排方式 | 适用场景 |
| --- | --- | --- |
| 智能体应用（Agent 2.0） | 自然语言配置，零代码；知识库/MCP 统一为工具，由模型自主规划调用顺序 | 智能客服、知识问答、多步任务助理 |
| 智能体应用（Agent 1.0） | 提示词驱动，先检索知识库再决策是否调用其他工具 | 意图单一、流程固定的简单任务；需要分享渠道的存量应用 |
| 工作流应用 | 可视化节点编排，低代码，执行链路稳定可复现 | 报告生成、订单处理、多步骤审批 |

选型原则：需要开放式对话或基于私有资料回答问题 → 智能体；已知处理步骤、需要固定流程 → 工作流。

Agent 2.0 相比 1.0 可完整展示每轮"规划-执行-反思"链路，无旧版依赖时推荐使用新版，详见 [新版智能体应用（Agent 2.0）](../../raw/application-user-guide/llm-application/new-single-agent-application.md)。

> **注意**：Agent 1.0 仅旧版百炼控制台支持创建（新版控制台"创建智能体"弹窗底部的**旧版 Agent 创建入口**可跳转）。同时，魔笔/UI 应用、钉钉、微信、音视频实时互动等分享渠道**仅 Agent 1.0 支持**，Agent 2.0 仅支持 API 调用，参见 [分享智能体应用](../../raw/application-user-guide/llm-application/application-publishing-and-sharing/share-an-application.md)。迁移到 2.0 前需确认业务是否依赖这些渠道。

## 支持的模型与能力

### 模型选择

- **智能模式**（Agent 2.0）：AUTO / 性能 / 均衡 / 经济四档。AUTO 按每轮请求的任务复杂度与上下文长度动态路由；性能档 1M 上下文，均衡与经济档 256K 上下文。上下文 Token 超过 200K 时至少路由到性能档。AUTO 按统一刊例价计费，与实际路由模型无关；直选档位按该档位计费。
- **指定模型**：千问系列（如 `千问-Plus-Latest`、`千问-Max`）、第三方模型（如 DeepSeek）、自定义部署模型。多步规划场景推荐工具调用能力强的 `千问-Max` 系列。
- **多模态**：工作流的多模态生成节点支持图像/视频/音频生成模型；参数提取节点选择 VL 系列（如 `Qwen-VL-Plus-Latest`）后可从图片、视频帧或完整视频提取结构化参数。
- 实际可选模型以控制台为准，模型列表持续更新。

### 扩展能力

| 能力 | 说明 |
| --- | --- |
| 知识库（RAG） | 文档 / 表格 / 图片三类知识库，支持固定选择或按上游变量动态引入 |
| 插件 | 官方插件与自定义插件，代码执行、图像生成、搜索等；一个插件节点只接入一个工具 |
| MCP | 通过 MCP 协议接入官方或自定义服务，一个 MCP 节点只调用一个工具 |
| 文件问答 | 全文引用 / 切片检索 / 自定义处理三种模式 |
| 记忆 | 节点级本节点缓存或全局自定义缓存；记忆库节点可写入与检索长期记忆 |
| 云资源 | API、函数计算（FC）、AppFlow、数据连接器 |
| Managed Agent | MA 同步执行节点、MA 异步任务节点，用于托管会话与长时任务 |

文件问答三种模式的取舍：全文引用受模型上下文长度限制（超长自动截断）；切片检索可处理超长文件但依赖切片与检索策略；自定义处理依赖所配置的插件/MCP 工具。详见 [文件问答](../../raw/application-user-guide/llm-application/file-q-a.md)。

## 关键参数

### 模型参数（大模型 / 意图分类 / 参数提取 / 智能体创建 / 智能体群组节点通用）

| 参数 | 默认值 | 说明 |
| --- | --- | --- |
| 最长回复长度 | 1024 | 输出最大 token 数，不含提示词 |
| top_p | 0.80 | 越大结果越多样 |
| temperature | 0.70 | 越大越随机；Agent 1.0 温度系数取值范围 [0, 2) |
| enable_thinking | 开启 | 深度思考模式，不支持的模型不可配置 |
| thinking_budget | 4000 | 思维链最大输出 token 数 |
| result_format | message | 结果返回格式 |
| enable_search | 关闭 | 联网搜索，模型不支持时不显示该项 |

参数需点击模型选择器右侧配置按钮并**勾选启用**后生效，参见 [大模型节点](../../raw/application-user-guide/llm-application/workflow-application/llm-node.md)。

### 记忆与检索

- 记忆轮次：1–50，默认 3（一次输入+输出为一轮）；自定义缓存需选择上下文变量（如内置 `historyList`）。
- 知识库节点调用方式：必定调用 / 智能调用（需填写知识库描述）/ 旧版调用（混合召回，`topK` 范围 1–50，默认 10）。
- 智能体创建节点：最多选择 5 个知识库，检索片段数 1–20，默认 5。
- 意图分类节点：最多 60 个意图，含默认"其他"分支；单选/多选模式；快速模式（不输出 thought）/ 效果模式（输出推理细节）。

### 批处理与循环

| 位置 | 参数 | 范围 / 默认 |
| --- | --- | --- |
| 批处理节点 | 批处理次数上限 | 默认 30 |
| 批处理节点 | 并行运行数量 | 默认 5 |
| 大模型节点（批量模式） | 批处理次数上限 | 1–100，默认 50 |
| 大模型节点（批量模式） | 并行运行数量 | 1–10，默认 5（1 表示串行） |
| 循环节点 | 指定循环次数 | 1–1000 |

数组循环/批处理体内可引用 `item`（当前元素）与 `index`（从 0 开始）。多数组输入时循环次数以最短数组长度为准。循环的**中间变量**配合变量赋值节点可实现跨轮次上下文传递与提前终止，见 [循环节点](../../raw/application-user-guide/llm-application/workflow-application/loop-node.md)。

### 外部调用的超时与重试

| 节点 | 超时 | 重试默认 |
| --- | --- | --- |
| API 节点 | 1–120 秒，默认 5 | 默认开启，最大 5 次（1–10），间隔 300 ms（300–10000） |
| 脚本节点 | — | 默认关闭，最大 3 次，间隔 500 ms |
| 插件节点 | — | 默认关闭，最大 3 次，间隔 1000 ms |
| 函数计算节点 | 固定 60 秒，不可修改 | — |

异常处理（默认关闭）可选"默认值"或"异常分支"，脚本节点的默认返回值必须是合法 JSON。

## 使用方式

### 1. 控制台创建

- 智能体：控制台**我的应用** → **创建智能体**（默认 Agent 2.0）→ 填名称 → 选模型 → 右侧**体验**页签调试。
- 工作流：创建后画布自动包含一个开始节点与一个结束节点（不可增删）。节点可通过上游节点的 **+** 按钮添加（自动连线）或从左侧节点库拖拽（手动连线）。

工作流节点按分类组织：基础（大模型、多模态生成、知识库）、工具（API、MCP、数据连接器、插件、应用组件、流程输出、记忆库）、逻辑（脚本、条件判断、意图分类、循环、批处理）、变量（变量处理、变量赋值、参数提取）、数据（文档/图片/音频/视频解析）、智能体（智能体创建、智能体群组）、云资源（FC、AppFlow）、MA 节点。完整清单见 [工作流应用](../../raw/application-user-guide/llm-application/workflow-application.md)。

### 2. 输入输出与变量

开始节点预置变量：

| 变量 | 类型 | 说明 |
| --- | --- | --- |
| query | String | 用户输入文本，不可编辑/删除/重命名 |
| historyList | Array | 对话历史，需在支持记忆的节点中通过"自定义缓存"引用 |
| imageList | Array | 用户上传图片列表，同样通过自定义缓存引用 |

自定义变量名只能含字母、数字、下划线且不以数字开头；类型支持 String、Number、Boolean、Object、File、Array。

变量引用：在输入框输入 `/` 唤出变量选择器，格式为 `${节点名.变量名}`（如 `${sys.query}`）。结束节点支持文本输出与 JSON 输出，**流式输出仅对文本输出生效**，JSON 模式不支持流式。流程输出节点用于执行过程中输出中间信息（可多个），其内容不产生可供下游引用的变量。详见 [开始和结束节点](../../raw/application-user-guide/llm-application/workflow-application/start-end-node.md)。

条件判断节点不输出数据变量，只控制分支走向：条件组之间为"或"关系（满足的分支都会执行），组内可选"所有/任一"，另有默认 ELSE 兜底分支。多分支后建议接变量处理节点的**聚合分组**模式，避免下游收到空值报错。

### 3. 调用

- **API**：应用发布后通过应用调用 API 集成；工作流支持异步模式，立即返回 Task ID。
- **CLI**：
  ```bash
  bl app list                                              # 浏览已发布的应用
  bl app call --app-id <应用ID> --prompt "生成本周运营周报大纲"
  ```
  任意命令追加 `--help` 查看完整参数，见 [使用 CLI](../../raw/application-user-guide/llm-application/llm-application-start-using/flow-agent-cli.md)。
- **异步任务查询**：在[任务中心](../../raw/application-user-guide/llm-application/flow-agent-task-center.md)按 Task ID 查看状态（进行中/成功/失败/已取消/已停止/已删除）、输入输出与 token 用量。异步提交与同步调用**共享单应用 QPS 配额**。

### 4. 发布与复用

- **发布为组件**：智能体或工作流可发布为组件，供其他应用通过应用组件节点引用，输入/输出变量由组件定义、不可修改。工作流组件额外输出 `completed`（已执行节点列表，含耗时/ID/名称）与 `executing`。
- **UI 设计器**：基于魔笔的可视化界面搭建，发布为网页 UI；百炼应用、API Key 与 UI 设计必须归属**同一业务空间**。工作流若含 File 类型自定义参数，需在 UI 中指定 `{{{file_name:files[0]}}}`（替换为实际变量名）才能读取上传文件。
- **渠道分享**（仅 Agent 1.0）：钉钉/微信需授权计算巢 AppFlow（SLR 关联 + API-KEY 加密传输）。分享链接产生的费用由应用创建者 UID 承担。

## 限制和注意事项

**执行环境**

- 脚本节点在隔离沙箱中运行，**无法访问公网**（含 HTTP/HTTPS 请求与 DNS 解析）。JavaScript 支持 V8 / ECMAScript 2022，Python 支持标准库。需访问外部服务请改用 API、插件或 MCP 节点。
- 函数计算节点仅支持杭州、北京、上海、深圳四个地域；FC/AppFlow 服务的创建账号需与百炼登录账号一致或隶属同一主账号，且 Region 必须匹配，否则服务下拉框为空。

**批处理与循环**

- 批处理体内**不支持嵌套**批处理或循环节点，不支持添加流程输出节点，节点不能跨批处理体边界拖动。
- 大模型节点的批量处理模式**不支持记忆、失败重试和异常处理**。

**文件解析限制**

| 节点 | 单文件上限 | 列表解析 | 格式 |
| --- | --- | --- | --- |
| 文档解析 | 150 MB，≤1.5 万页 | 不支持 | pdf/doc/docx/ppt/pptx/md/txt；Excel：xlsx/xls/xlsm |
| 图片解析 | 20 MB | 支持 | png/jpg/jpeg/bmp/gif |
| 音频解析 | 512 MB | 不支持 | aac/amr/flac/flv/m4a/mp3/mpeg/ogg/opus/wav/webm/wma |
| 视频解析 | 512 MB | 不支持 | mp4/mkv/avi/mov/wmv |

文档、音频、视频解析及图片解析的"大模型文档解析"解析器暂不计费；图片解析选择 **Qwen VL 解析**会产生 Qwen-VL 模型调用费用。视频解析输出的关键帧 `fileUrl` 带签名参数、有有效期，需及时消费。

**其他**

- 文件问答功能仅适用于中国大陆版（北京地域）；处理图片等视觉文件需选择千问 VL 等多模态模型。
- 插件节点、MCP 节点每个节点只能绑定一个工具；切换插件/工具会重新加载参数，**原有配置可能丢失**。
- 智能体群组节点只能选取**已发布**的智能体，群组名称 ≤20 字符，子智能体描述 ≤200 字符；决策模型不一定调用全部子智能体，描述质量直接影响调度准确性。
- 应用组件节点、UI 设计器均要求源应用已发布。UI 应用体验链接有效期 24 小时。
- AppFlow 节点不支持流式输出，如需流式需将其输出交给大模型节点二次处理。

> **注意**：变量处理节点的**结果返回**开关（仅 API 调用时生效）文档标注"该功能即将下线"，新应用请勿依赖，改用结束节点的输出配置。

> **注意**：[变量处理节点](../../raw/application-user-guide/llm-application/workflow-application/variable-processing-node.md)中"返回每个分组中最后一个非空的值"示例存在自相矛盾（var1="值1"、var2 为空、var3="值3"，文中却写输出"值2"）。按语义应输出 var3 的"值3"，实际行为请以控制台调试为准。

> **注意**：[API节点](../../raw/application-user-guide/llm-application/workflow-application/api-node.md)开篇描述为"通过 POST 或 GET 方式调用"，但配置表实际支持 GET、POST、PUT、PATCH、DELETE（默认 GET），以配置表为准。

> **注意**：知识库召回数量在不同入口默认值不一致——知识库节点旧版调用 `topK` 默认 10（1–50），智能体创建节点检索片段数默认 5（1–20）。两者都会增加 Token 消耗，需按场景分别调优；旧版调用为三类知识库混合召回，**不支持分类调试**，需要精细调试请使用必定调用或智能调用模式。

## 来源文档

- [智能体应用（Agent 1.0）](../../raw/application-user-guide/llm-application/single-agent-application.md) · [官网](https://help.aliyun.com/zh/model-studio/single-agent-application)
- [Flow Agent](../../raw/application-user-guide/llm-application.md) · [官网](https://help.aliyun.com/zh/model-studio/llm-application)
- [工作流应用](../../raw/application-user-guide/llm-application/workflow-application.md) · [官网](https://help.aliyun.com/zh/model-studio/workflow-application)
- [条件判断节点](../../raw/application-user-guide/llm-application/workflow-application/conditional-node.md) · [官网](https://help.aliyun.com/zh/model-studio/workflow/conditional-node)
- [开始和结束节点](../../raw/application-user-guide/llm-application/workflow-application/start-end-node.md) · [官网](https://help.aliyun.com/zh/model-studio/workflow/start-end-node)
- [概述](../../raw/application-user-guide/llm-application/workflow-application/introduction.md) · [官网](https://help.aliyun.com/zh/model-studio/workflow/introduction)
- [循环节点](../../raw/application-user-guide/llm-application/workflow-application/loop-node.md) · [官网](https://help.aliyun.com/zh/model-studio/workflow/loop-node)
- [流程输出节点](../../raw/application-user-guide/llm-application/workflow-application/process-output-node.md) · [官网](https://help.aliyun.com/zh/model-studio/workflow/process-output-node)
- [批处理节点](../../raw/application-user-guide/llm-application/workflow-application/batch-node.md) · [官网](https://help.aliyun.com/zh/model-studio/workflow/batch-node)
- [意图分类节点](../../raw/application-user-guide/llm-application/workflow-application/intent-node.md) · [官网](https://help.aliyun.com/zh/model-studio/workflow/intent-node)
- [大模型节点](../../raw/application-user-guide/llm-application/workflow-application/llm-node.md) · [官网](https://help.aliyun.com/zh/model-studio/workflow/llm-node)
- [知识库节点](../../raw/application-user-guide/llm-application/workflow-application/knowledge-base-node.md) · [官网](https://help.aliyun.com/zh/model-studio/workflow/knowledge-base-node)
- [智能体创建节点](../../raw/application-user-guide/llm-application/workflow-application/agent-create-node.md) · [官网](https://help.aliyun.com/zh/model-studio/workflow/agent-create-node)
- [参数提取节点](../../raw/application-user-guide/llm-application/workflow-application/parameter-extraction-node.md) · [官网](https://help.aliyun.com/zh/model-studio/workflow/parameter-extraction-node)
- [多模态生成节点](../../raw/application-user-guide/llm-application/workflow-application/multimodal-generation-node.md) · [官网](https://help.aliyun.com/zh/model-studio/workflow/multimodal-generation-node)
- [API节点](../../raw/application-user-guide/llm-application/workflow-application/api-node.md) · [官网](https://help.aliyun.com/zh/model-studio/workflow/api-node)
- [智能体群组节点](../../raw/application-user-guide/llm-application/workflow-application/agent-group-node.md) · [官网](https://help.aliyun.com/zh/model-studio/workflow/agent-group-node)
- [函数计算节点](../../raw/application-user-guide/llm-application/workflow-application/fc-node.md) · [官网](https://help.aliyun.com/zh/model-studio/workflow/fc-node)
- [脚本节点](../../raw/application-user-guide/llm-application/workflow-application/script-node.md) · [官网](https://help.aliyun.com/zh/model-studio/workflow/script-node)
- [MCP节点](../../raw/application-user-guide/llm-application/workflow-application/mcp-node.md) · [官网](https://help.aliyun.com/zh/model-studio/workflow/mcp-node)
- [插件节点](../../raw/application-user-guide/llm-application/workflow-application/plugin-node.md) · [官网](https://help.aliyun.com/zh/model-studio/workflow/plugin-node)
- [AppFlow节点](../../raw/application-user-guide/llm-application/workflow-application/appflow-node.md) · [官网](https://help.aliyun.com/zh/model-studio/workflow/appflow-node)
- [应用组件节点](../../raw/application-user-guide/llm-application/workflow-application/component-node.md) · [官网](https://help.aliyun.com/zh/model-studio/workflow/component-node)
- [变量赋值节点](../../raw/application-user-guide/llm-application/workflow-application/variable-assignment-node.md) · [官网](https://help.aliyun.com/zh/model-studio/workflow/variable-assignment-node)
- [变量处理节点](../../raw/application-user-guide/llm-application/workflow-application/variable-processing-node.md) · [官网](https://help.aliyun.com/zh/model-studio/workflow/variable-processing-node)
- [文档解析节点](../../raw/application-user-guide/llm-application/workflow-application/document-extraction-node.md) · [官网](https://help.aliyun.com/zh/model-studio/workflow/document-extraction-node)
- [音频解析节点](../../raw/application-user-guide/llm-application/workflow-application/audio-extraction-node.md) · [官网](https://help.aliyun.com/zh/model-studio/workflow/audio-extraction-node)
- [视频解析节点](../../raw/application-user-guide/llm-application/workflow-application/video-extraction-node.md) · [官网](https://help.aliyun.com/zh/model-studio/workflow/video-extraction-node)
- [图片解析节点](../../raw/application-user-guide/llm-application/workflow-application/image-extraction-node.md) · [官网](https://help.aliyun.com/zh/model-studio/workflow/image-extraction-node)
- [MA 同步执行节点](../../raw/application-user-guide/llm-application/workflow-application/ma-sync-node.md) · [官网](https://help.aliyun.com/zh/model-studio/workflow/ma-sync-node)
- [数据连接器节点](../../raw/application-user-guide/llm-application/workflow-application/data-connector-node.md) · [官网](https://help.aliyun.com/zh/model-studio/workflow/data-connector-node)
- [记忆库节点](../../raw/application-user-guide/llm-application/workflow-application/memory-node.md) · [官网](https://help.aliyun.com/zh/model-studio/workflow/memory-node)
- [MA 异步任务节点](../../raw/application-user-guide/llm-application/workflow-application/ma-async-node.md) · [官网](https://help.aliyun.com/zh/model-studio/workflow/ma-async-node)
- [新版智能体应用（Agent 2.0）](../../raw/application-user-guide/llm-application/new-single-agent-application.md) · [官网](https://help.aliyun.com/zh/model-studio/new-single-agent-application)
- [使用 CLI](../../raw/application-user-guide/llm-application/llm-application-start-using/flow-agent-cli.md) · [官网](https://help.aliyun.com/zh/model-studio/flow-agent-cli)
- [应用发布与分享](../../raw/application-user-guide/llm-application/application-publishing-and-sharing.md) · [官网](https://help.aliyun.com/zh/model-studio/application-publishing-and-sharing)
- [分享智能体应用](../../raw/application-user-guide/llm-application/application-publishing-and-sharing/share-an-application.md) · [官网](https://help.aliyun.com/zh/model-studio/share-an-application)
- [使用智能体或工作流作为组件](../../raw/application-user-guide/llm-application/application-publishing-and-sharing/use-agent-or-workflow-as-component.md) · [官网](https://help.aliyun.com/zh/model-studio/use-agent-or-workflow-as-component)
- [UI设计器](../../raw/application-user-guide/llm-application/application-publishing-and-sharing/ui-designer.md) · [官网](https://help.aliyun.com/zh/model-studio/ui-designer)
- [任务中心](../../raw/application-user-guide/llm-application/flow-agent-task-center.md) · [官网](https://help.aliyun.com/zh/model-studio/flow-agent-task-center)
- [文件问答](../../raw/application-user-guide/llm-application/file-q-a.md) · [官网](https://help.aliyun.com/zh/model-studio/file-q-a)
- [开始使用](../../raw/application-user-guide/llm-application/llm-application-start-using.md) · [官网](https://help.aliyun.com/zh/model-studio/llm-application-start-using)
- [概述](../../raw/application-user-guide/llm-application/llm-application-start-using/flow-agent-introduction.md) · [官网](https://help.aliyun.com/zh/model-studio/flow-agent-introduction)


