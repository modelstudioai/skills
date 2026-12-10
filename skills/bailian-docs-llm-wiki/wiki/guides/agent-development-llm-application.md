# agent development llm application

Flow Agent 是阿里云百炼提供的可视化应用开发平台，支持构建、调试和发布**智能体应用**与**工作流应用**两类 LLM 应用。它通过知识库检索增强（RAG）、外部工具调用（插件 / MCP）和记忆等能力，弥补大模型在私有知识、实时信息和固定流程执行上的局限。本文汇总应用类型选型、模型与关键参数、节点编排、调用方式及已知限制。

## 应用类型与选型

| 应用类型 | 配置方式 | 适用场景 |
| --- | --- | --- |
| 智能体应用（Agent 2.0） | 自然语言配置，零代码；知识库、MCP 统一为工具由模型自主规划调用 | 智能客服、知识问答、任务助理 |
| 工作流应用 | 可视化节点编排，低代码；多步骤串联为可复现的执行链路 | 报告生成、订单处理、多步骤审批 |

选型原则：开放式对话或基于私有资料回答问题选智能体；已知处理步骤、需按固定流程产出结果选工作流。详见 [概述](../../raw/application-user-guide/agent-development/llm-application/llm-application-start-using/flow-agent-introduction.md)。

### Agent 1.0 与 2.0 的差异

- **规划调度**：1.0 先检索知识库再决策是否调用其他工具；2.0 将知识库与 MCP 统一为工具，由模型自主决定调用时机与顺序。
- **过程透明度**：1.0 只展示最终结果；2.0 完整展示每轮「规划-执行-反思」链路。
- 控制台点击**创建智能体**默认创建 2.0；旧版需从弹窗底部的**旧版 Agent 创建入口**跳转。

> **注意**：分享渠道存在版本差异。[分享智能体应用](../../raw/application-user-guide/agent-development/llm-application/application-publishing-and-sharing/share-an-application.md) 明确魔笔 UI、钉钉、微信、组件、音视频实时互动均为 **Agent 1.0** 能力，**Agent 2.0 仅支持 API 调用**。若业务依赖这些渠道，不能直接迁移到 2.0。

## 模型选择与关键参数

### 智能模式档位

智能体应用的模型选择器提供「智能模式」与「指定模型」两类。智能模式含四个档位，均需手动选定：

| 档位 | 特点 |
| --- | --- |
| AUTO | 按每轮请求复杂度动态路由到下面三档 |
| 性能 | 快速响应、1M 上下文、工具调用 |
| 均衡 | 推理增强、256K 上下文 |
| 经济 | 标准推理、256K 上下文、高性价比 |

AUTO 路由规则：简单任务 → 经济，中等任务 → 均衡，复杂任务 → 性能；当上下文 Token 超过 **200K** 时至少路由到性能档。计费上，AUTO 按统一刊例价计费（与实际路由模型无关），直选档位按对应档位计费。多步规划场景推荐具备强工具调用能力的模型（如 `千问-Max` 系列）。参见 [新版智能体应用（Agent 2.0）](../../raw/application-user-guide/agent-development/llm-application/new-single-agent-application.md)。

### 工作流大模型节点参数

[大模型节点](../../raw/application-user-guide/agent-development/llm-application/workflow-application/llm-node.md) 的默认参数（意图分类、参数提取、智能体创建、智能体群组节点沿用同一套默认值）：

| 参数 | 默认值 | 说明 |
| --- | --- | --- |
| 最长回复长度 | 1024 | 输出最大 token 数，不含提示词 |
| top_p | 0.80 | 输出多样性 |
| temperature | 0.70 | 输出随机性 |
| enable_thinking | 开启 | 深度思考模式；不支持思考的模型无法配置 |
| thinking_budget | 4000 | 思维链最大输出 tokens |
| result_format | message | 结果返回格式 |
| enable_search | 关闭 | 联网搜索；参数不显示即当前模型不支持 |

运行模式：**单次处理**支持记忆、失败重试、异常处理；**批量处理**按数组逐元素运行，批处理次数上限 1–100（默认 50）、并行运行数量 1–10（默认 5），但**不支持记忆、失败重试和异常处理**。

记忆默认关闭，开启后可选「本节点缓存」（记忆轮次 1–50，默认 3）或「自定义缓存」（引用 `historyList` 等全局上下文变量）。

## 工作流节点体系

开始与结束节点为画布固有节点，不可增删。开始节点预置变量：`query`（String，用户输入）、`historyList`（Array，对话历史）、`imageList`（Array，图片列表）；后两者不在面板显示，需在支持记忆的节点中通过自定义缓存引用。自定义变量支持 String / Number / Boolean / Object / File / Array。

结束节点支持文本输出、JSON 输出两种模式，流式输出开关**仅对文本输出生效**。

节点按分类组织（完整清单见 [工作流应用](../../raw/application-user-guide/agent-development/llm-application/workflow-application.md)）：

- **基础**：大模型、多模态生成（图像/视频/音频）、知识库
- **工具**：API、MCP、数据连接器、插件、应用组件、流程输出、记忆库
- **逻辑**：脚本、条件判断、意图分类、循环、批处理
- **变量**：变量处理、变量赋值、参数提取
- **数据**：文档 / 图片 / 音频 / 视频解析
- **智能体**：智能体创建（运行期临时智能体，不落为独立应用）、智能体群组（决策模型调度已发布子智能体）
- **云资源**：函数计算、AppFlow
- **托管 Agent**：MA 同步执行、MA 异步任务

### 常用节点要点

- **知识库节点**：三种调用方式——必定调用、智能调用（需填写知识库描述）、旧版调用（混合召回，topK 1–50，默认 10）。支持文档 / 表格 / 图片三类知识库，可固定选择或通过 CodeList 动态引入；可开启大模型二次过滤。
- **条件判断节点**：条件组之间为「或」关系，**每个满足条件的分支都会执行**；组内可选「所有 / 任一」。不输出数据变量，仅控制流向，含一个默认 ELSE 兜底分支。多分支后建议接变量处理节点的聚合分组模式，避免下游收到空值。
- **循环 vs 批处理**：循环串行、支持中间变量跨轮传递与终止条件，指定次数范围 1–1000；批处理并行，默认次数上限 30、并行数 5，**批处理体内不能嵌套批处理或循环节点，也不能添加流程输出节点**。
- **脚本节点**：JavaScript（V8，ECMAScript 2022）或 Python，运行在隔离沙箱中，**无法访问公网**；外部请求需改用 API / 插件 / MCP 节点。输出变量名必须与 `return` 对象键名完全一致。
- **MCP / 插件节点**：每个节点只能绑定一个工具，需要多个工具就添加多个节点。MCP 输出为 `result.content`（Array）与 `result.isError`（Boolean），可用条件判断节点做失败分支。
- **函数计算节点**：支持杭州、北京、上海、深圳；超时固定 60 秒且不可修改；FC 服务账号需与百炼登录账号同主账号。

### 文件解析限制

| 节点 | 单文件上限 | 列表解析 | 主要格式 |
| --- | --- | --- | --- |
| 文档解析 | 150 MB / 1.5 万页 | 不支持 | pdf、doc(x)、ppt(x)、md、txt、xls(x/xlsm) |
| 图片解析 | 20 MB | 支持 | png、jpg、jpeg、bmp、gif |
| 音频解析 | 512 MB | 不支持 | mp3、wav、aac、flac、m4a、ogg 等 |
| 视频解析 | 512 MB | 不支持 | mp4、mkv、avi、mov、wmv |

文档、音频、视频解析及图片解析的「大模型文档解析」解析器**暂不计费**；图片解析选用 Qwen VL 解析会产生 Qwen-VL 系列模型调用费用。视频解析同步输出 ASR 文本与关键帧描述，按时间线对齐；关键帧 `fileUrl` 带签名参数，有有效期。

## 使用方式

### 控制台快速开始

零代码构建私有知识问答的最小路径：创建智能体 → 选择模型 → 编写 Prompt → 创建文档类知识库并导入数据 → 关联知识库 → 对话测试 → 发布。原理与完整步骤见 [0代码构建私有知识问答应用](../../raw/_short/build-knowledge-base-qa-assistant-without-coding-117468a8b3869dc4.md)。

### CLI 调用

```bash
bl app list                                              # 浏览已发布的应用
bl app call --app-id <应用ID> --prompt "生成本周运营周报大纲"
```

任意命令追加 `--help` 查看完整参数，详见 [使用 CLI](../../raw/application-user-guide/agent-development/llm-application/llm-application-start-using/flow-agent-cli.md)。

### API 与异步任务

应用发布后通过 API 调用。以异步模式调用时系统立即返回 Task ID，任务在后台执行，可在[任务中心](../../raw/application-user-guide/agent-development/llm-application/flow-agent-task-center.md)按 Task ID 查询状态（进行中 / 成功 / 失败 / 已取消 / 已停止 / 已删除）与输入输出。**异步任务提交与同步调用共享单应用 QPS 配额**。长耗时 Agent 任务也可在工作流中用 MA 异步任务节点提交，不阻塞当前流程。

### 复用与集成

- **发布为组件**：智能体或工作流可发布为组件，被其他应用通过应用组件节点引用，输入输出由组件定义、不可修改。参见 [使用智能体或工作流作为组件](../../raw/_short/use-agent-or-workflow-as-component-a59370bbdacc9838.md)。
- **UI 设计器**：基于魔笔的低代码界面搭建，可集成智能体、大模型、数据库和 HTTP 服务，开发环境免费发布。要求百炼应用、API Key 与 UI 设计归属**同一业务空间**；从已有应用发布的体验链接有效期 24 小时。工作流若含 File 类型自定义参数，需在 UI 中显式指定 `{{{file_name:files[0]}}}` 才能读取上传文件。

## 扩展能力

- **文件问答**：全文引用（整体入上下文，受长度限制）、切片检索（RAG，适合长文档）、自定义处理（把 URL 或内容交给模型自主调工具）。控制台侧通过「预解析文件」开关与知识库关联配置实现。仅适用于中国大陆版（北京地域）；视觉类文件需选千问 VL 等多模态模型。参见 [文件问答](../../raw/application-user-guide/agent-development/llm-application/file-q-a.md)。
- **Prompt 自动优化**：提示词管理页输入原始 Prompt（≤10000 字符）一键重写，可复制保存为模板，**不计费**，提交数据不用于模型训练。
- **插件**：官方插件包括 Python 代码解释器、计算器、生成二维码（免费），图片生成、夸克搜索（限时免费，需申请开通）等；夸克搜索仅检索标题、关键词与摘要，**不支持访问网页详情**。自定义插件按「插件 URL + 工具路径」组织，同域名下不同路径拆分为不同工具，可配置鉴权 Header。首次访问插件页面需授权服务关联角色 `AliyunServiceRoleForSFMAccessCloudAPI`，RAM 子账号需先获得 `ram:CreateServiceLinkedRole` 权限。

> **注意**：Prompt 样例库已停止维护，控制台入口下线，原地址跳转到提示词管理页。[使用Prompt样例库优化模型输出](../../raw/application-user-guide/agent-development/llm-application/prompt/prompt-sample-optimization.md) 中仍保留创建样例库的历史操作步骤，实际已不可执行；[迁移文档](../../raw/_short/migrate-sample-library-prompt-to-rag-table-libra-df8b12048e91db96.md) 的「导出数据」步骤同样无法在控制台完成，需联系阿里云获取数据后再导入 Knowledge（原 RAG）表格库。既有样例数据仍可在反馈优化中通过「从样例库选择」使用。

> **注意**：批处理相关的默认上限在不同文档中不一致——大模型节点的批量处理模式默认次数上限为 50（范围 1–100），而独立的批处理节点默认上限为 30。配置时以实际节点面板为准。

## 其他限制与排查建议

- 变量处理节点的「结果返回」开关仅 API 调用生效，且**该功能即将下线**，新应用不要依赖。
- AppFlow 节点不支持流式输出，如需流式可将结果转交大模型节点二次处理。
- 流程输出节点内容仅在对话中展示，不作为变量供下游引用；可插入多个，结束节点只能有一个。
- 工作流无结果或变量不符预期时，先在测试应用中逐节点检查输入输出；调用超时查看 API 调用说明；返回错误码时对照错误码文档。
- 需要托管会话、独立沙箱和长时任务运行，使用 Managed Agent 而非普通智能体应用。

## 来源文档

- [Flow Agent](../../raw/application-user-guide/agent-development/llm-application.md) · [官网](https://help.aliyun.com/zh/model-studio/llm-application)
- [开始使用](../../raw/application-user-guide/agent-development/llm-application/llm-application-start-using.md) · [官网](https://help.aliyun.com/zh/model-studio/llm-application-start-using)
- [概述](../../raw/application-user-guide/agent-development/llm-application/llm-application-start-using/flow-agent-introduction.md) · [官网](https://help.aliyun.com/zh/model-studio/flow-agent-introduction)
- [新版智能体应用（Agent 2.0）](../../raw/application-user-guide/agent-development/llm-application/new-single-agent-application.md) · [官网](https://help.aliyun.com/zh/model-studio/new-single-agent-application)
- [使用 CLI](../../raw/application-user-guide/agent-development/llm-application/llm-application-start-using/flow-agent-cli.md) · [官网](https://help.aliyun.com/zh/model-studio/flow-agent-cli)
- [工作流应用](../../raw/application-user-guide/agent-development/llm-application/workflow-application.md) · [官网](https://help.aliyun.com/zh/model-studio/workflow-application)
- [概述](../../raw/application-user-guide/agent-development/llm-application/workflow-application/introduction.md) · [官网](https://help.aliyun.com/zh/model-studio/workflow/introduction)
- [开始和结束节点](../../raw/application-user-guide/agent-development/llm-application/workflow-application/start-end-node.md) · [官网](https://help.aliyun.com/zh/model-studio/workflow/start-end-node)
- [条件判断节点](../../raw/application-user-guide/agent-development/llm-application/workflow-application/conditional-node.md) · [官网](https://help.aliyun.com/zh/model-studio/workflow/conditional-node)
- [循环节点](../../raw/application-user-guide/agent-development/llm-application/workflow-application/loop-node.md) · [官网](https://help.aliyun.com/zh/model-studio/workflow/loop-node)
- [流程输出节点](../../raw/application-user-guide/agent-development/llm-application/workflow-application/process-output-node.md) · [官网](https://help.aliyun.com/zh/model-studio/workflow/process-output-node)
- [大模型节点](../../raw/application-user-guide/agent-development/llm-application/workflow-application/llm-node.md) · [官网](https://help.aliyun.com/zh/model-studio/workflow/llm-node)
- [知识库节点](../../raw/application-user-guide/agent-development/llm-application/workflow-application/knowledge-base-node.md) · [官网](https://help.aliyun.com/zh/model-studio/workflow/knowledge-base-node)
- [意图分类节点](../../raw/application-user-guide/agent-development/llm-application/workflow-application/intent-node.md) · [官网](https://help.aliyun.com/zh/model-studio/workflow/intent-node)
- [参数提取节点](../../raw/application-user-guide/agent-development/llm-application/workflow-application/parameter-extraction-node.md) · [官网](https://help.aliyun.com/zh/model-studio/workflow/parameter-extraction-node)
- [多模态生成节点](../../raw/application-user-guide/agent-development/llm-application/workflow-application/multimodal-generation-node.md) · [官网](https://help.aliyun.com/zh/model-studio/workflow/multimodal-generation-node)
- [智能体创建节点](../../raw/application-user-guide/agent-development/llm-application/workflow-application/agent-create-node.md) · [官网](https://help.aliyun.com/zh/model-studio/workflow/agent-create-node)
- [智能体群组节点](../../raw/application-user-guide/agent-development/llm-application/workflow-application/agent-group-node.md) · [官网](https://help.aliyun.com/zh/model-studio/workflow/agent-group-node)
- [0代码构建私有知识问答应用](../../raw/_short/build-knowledge-base-qa-assistant-without-coding-117468a8b3869dc4.md) · [官网](https://help.aliyun.com/zh/model-studio/build-knowledge-base-qa-assistant-without-coding)
- [函数计算节点](../../raw/application-user-guide/agent-development/llm-application/workflow-application/fc-node.md) · [官网](https://help.aliyun.com/zh/model-studio/workflow/fc-node)
- [脚本节点](../../raw/application-user-guide/agent-development/llm-application/workflow-application/script-node.md) · [官网](https://help.aliyun.com/zh/model-studio/workflow/script-node)
- [插件节点](../../raw/application-user-guide/agent-development/llm-application/workflow-application/plugin-node.md) · [官网](https://help.aliyun.com/zh/model-studio/workflow/plugin-node)
- [MCP节点](../../raw/application-user-guide/agent-development/llm-application/workflow-application/mcp-node.md) · [官网](https://help.aliyun.com/zh/model-studio/workflow/mcp-node)
- [批处理节点](../../raw/application-user-guide/agent-development/llm-application/workflow-application/batch-node.md) · [官网](https://help.aliyun.com/zh/model-studio/workflow/batch-node)
- [AppFlow节点](../../raw/application-user-guide/agent-development/llm-application/workflow-application/appflow-node.md) · [官网](https://help.aliyun.com/zh/model-studio/workflow/appflow-node)
- [变量处理节点](../../raw/application-user-guide/agent-development/llm-application/workflow-application/variable-processing-node.md) · [官网](https://help.aliyun.com/zh/model-studio/workflow/variable-processing-node)
- [变量赋值节点](../../raw/application-user-guide/agent-development/llm-application/workflow-application/variable-assignment-node.md) · [官网](https://help.aliyun.com/zh/model-studio/workflow/variable-assignment-node)
- [文档解析节点](../../raw/application-user-guide/agent-development/llm-application/workflow-application/document-extraction-node.md) · [官网](https://help.aliyun.com/zh/model-studio/workflow/document-extraction-node)
- [图片解析节点](../../raw/application-user-guide/agent-development/llm-application/workflow-application/image-extraction-node.md) · [官网](https://help.aliyun.com/zh/model-studio/workflow/image-extraction-node)
- [音频解析节点](../../raw/application-user-guide/agent-development/llm-application/workflow-application/audio-extraction-node.md) · [官网](https://help.aliyun.com/zh/model-studio/workflow/audio-extraction-node)
- [视频解析节点](../../raw/application-user-guide/agent-development/llm-application/workflow-application/video-extraction-node.md) · [官网](https://help.aliyun.com/zh/model-studio/workflow/video-extraction-node)
- [数据连接器节点](../../raw/application-user-guide/agent-development/llm-application/workflow-application/data-connector-node.md) · [官网](https://help.aliyun.com/zh/model-studio/workflow/data-connector-node)
- [记忆库节点](../../raw/application-user-guide/agent-development/llm-application/workflow-application/memory-node.md) · [官网](https://help.aliyun.com/zh/model-studio/workflow/memory-node)
- [应用组件节点](../../raw/application-user-guide/agent-development/llm-application/workflow-application/component-node.md) · [官网](https://help.aliyun.com/zh/model-studio/workflow/component-node)
- [MA 异步任务节点](../../raw/application-user-guide/agent-development/llm-application/workflow-application/ma-async-node.md) · [官网](https://help.aliyun.com/zh/model-studio/workflow/ma-async-node)
- [任务中心](../../raw/application-user-guide/agent-development/llm-application/flow-agent-task-center.md) · [官网](https://help.aliyun.com/zh/model-studio/flow-agent-task-center)
- [文件问答](../../raw/application-user-guide/agent-development/llm-application/file-q-a.md) · [官网](https://help.aliyun.com/zh/model-studio/file-q-a)
- [Prompt](../../raw/application-user-guide/agent-development/llm-application/prompt.md) · [官网](https://help.aliyun.com/zh/model-studio/prompt)
- [使用Prompt样例库优化模型输出](../../raw/application-user-guide/agent-development/llm-application/prompt/prompt-sample-optimization.md) · [官网](https://help.aliyun.com/zh/model-studio/prompt-sample-optimization)
- [Prompt 样例库迁移到 Knowledge（原RAG） 表格库](../../raw/_short/migrate-sample-library-prompt-to-rag-table-libra-df8b12048e91db96.md) · [官网](https://help.aliyun.com/zh/model-studio/migrate-sample-library-prompt-to-rag-table-library)
- [Prompt自动优化](../../raw/application-user-guide/agent-development/llm-application/prompt/optimize-prompt.md) · [官网](https://help.aliyun.com/zh/model-studio/optimize-prompt)
- [插件](../../raw/application-user-guide/agent-development/llm-application/plug-in.md) · [官网](https://help.aliyun.com/zh/model-studio/plug-in)
- [MA 同步执行节点](../../raw/application-user-guide/agent-development/llm-application/workflow-application/ma-sync-node.md) · [官网](https://help.aliyun.com/zh/model-studio/workflow/ma-sync-node)
- [插件概述](../../raw/application-user-guide/agent-development/llm-application/plug-in/plug-in-overview.md) · [官网](https://help.aliyun.com/zh/model-studio/plug-in-overview)
- [自定义插件](../../raw/application-user-guide/agent-development/llm-application/plug-in/custom-plug-ins.md) · [官网](https://help.aliyun.com/zh/model-studio/custom-plug-ins)
- [官方和第三方插件](../../raw/application-user-guide/agent-development/llm-application/plug-in/plugins.md) · [官网](https://help.aliyun.com/zh/model-studio/plugins)
- [分享智能体应用](../../raw/application-user-guide/agent-development/llm-application/application-publishing-and-sharing/share-an-application.md) · [官网](https://help.aliyun.com/zh/model-studio/share-an-application)
- [使用智能体或工作流作为组件](../../raw/_short/use-agent-or-workflow-as-component-a59370bbdacc9838.md) · [官网](https://help.aliyun.com/zh/model-studio/use-agent-or-workflow-as-component)
- [UI设计器](../../raw/application-user-guide/agent-development/llm-application/application-publishing-and-sharing/ui-designer.md) · [官网](https://help.aliyun.com/zh/model-studio/ui-designer)
- [应用调用](../../raw/application-user-guide/agent-development/llm-application/bailian-application-calling.md) · [官网](https://help.aliyun.com/zh/model-studio/bailian-application-calling)
- [调用智能体应用](../../raw/_short/call-single-agent-application-7bb88312c0915edf.md) · [官网](https://help.aliyun.com/zh/model-studio/call-single-agent-application)
- [调用工作流应用](../../raw/application-user-guide/agent-development/llm-application/bailian-application-calling/invoke-workflow-application.md) · [官网](https://help.aliyun.com/zh/model-studio/invoke-workflow-application)
- [应用发布与分享](../../raw/application-user-guide/agent-development/llm-application/application-publishing-and-sharing.md) · [官网](https://help.aliyun.com/zh/model-studio/application-publishing-and-sharing)
- [应用限流](../../raw/application-user-guide/agent-development/llm-application/bailian-application-calling/flow-agent-rate-limiting.md) · [官网](https://help.aliyun.com/zh/model-studio/flow-agent-rate-limiting)
- [权限管理](../../raw/application-user-guide/agent-development/llm-application/application-permission-management.md) · [官网](https://help.aliyun.com/zh/model-studio/application-permission-management)
- [权限管理](../../raw/_short/application-permission-management-overview-120c7de0a1f705a5.md) · [官网](https://help.aliyun.com/zh/model-studio/application-permission-management-overview)
- [应用的自定义参数传递](../../raw/_short/pass-through-of-application-parameters-1967bbe8cc08ce9f.md) · [官网](https://help.aliyun.com/zh/model-studio/pass-through-of-application-parameters)
- [API节点](../../raw/application-user-guide/agent-development/llm-application/workflow-application/api-node.md) · [官网](https://help.aliyun.com/zh/model-studio/workflow/api-node)


