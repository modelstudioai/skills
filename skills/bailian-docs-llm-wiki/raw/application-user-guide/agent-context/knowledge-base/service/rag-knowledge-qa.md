---
source_url: https://help.aliyun.com/zh/model-studio/rag-knowledge-qa
---

# 知识问答

绑定一个或多个知识库（含开启 Wiki 的知识库），结合多路检索与大模型生成带引用的流式自然语言回答。

先用 [Playground](playground.md) 确认知识库能召回正确切片，再配置生成回答的模型和引用方式。只需原文和相关性分数时，使用[检索服务](rag-knowledge-retrieval.md)。

<a id="创建问答服务"></a>

<a id="h-ragqa-create"></a>

## 创建问答服务

1.  登录百炼控制台，进入 [**知识服务 → 知识问答**](https://bailian.console.aliyun.com/cn-beijing/rag/qa/list)（创建知识库时系统也会自动生成并发布关联的知识问答服务，可直接打开编辑）。
    
2.  如需新建，点击右上角 **创建**，在弹窗中填写 **服务名称**（必填，最多 40 个字符）和 **描述信息**（可选，最多 200 个字符），点击 **确认**。
    
3.  选择生成回答的 **模型**（默认 qwen3.8-max，可按需更换），点击模型右侧的 **设置** 图标可配置 `temperature` 和 `enable_thinking` 参数；**提示词**（可选，最多 50000 个字符）用于约束回答风格和输出规范。
    
    仅支持多模态模型，当前可选 qwen3.8-max、qwen3.8-flash、qwen4-max、qwen3.7-plus、qwen3.6-plus，以控制台模型下拉列表为准。
    
4.  选择检索策略，见下方[检索模式](#h-ragqa-mode)。
    
5.  点击 **\+ 添加**，绑定同一业务空间下的一个或多个知识库（最多 15 个）。开启 **优先级** 开关后，可为每个知识库设置 **高 / 中 / 低** 检索优先级；点击知识库右侧展开图标可配置单库参数，见下方[知识库独立配置](#h-ragqa-kb-config)。
    
6.  按需开启文件预解析、拒答、防泄漏、引用等能力，见下方[生成控制参数](#h-ragqa-gen)。
    
7.  在右侧调试窗口输入问题，核对生成的回答、引用来源与检索过程（开启文件预解析后支持上传附件）。
    
8.  配置或修改完成后，点击右上角 **发布**。发布后即可通过 API、MCP 或 CLI 调用。
    

> **说明**
>
> 所绑定的知识库需已有解析完成的文档；开启 Wiki 的知识库还需等待文档的 **Wiki 生成状态**变为**已生成**后，Wiki 内容才会参与问答召回。

> **说明**
>
> 关联**企业版（`enterprise-pro`）**知识库并导入已开启 ACL 的数据集后，业务服务端可通过请求头 `X-DashScope-Rag-IdentityTags` 传入用户身份标签。一次问答中的每次知识召回都按同一身份过滤，无权文档不会进入召回结果或大模型上下文。未设置权限标签的文档仍按公开处理。详见[企业版知识库 ACL](../best-practices/rag-acl.md)和[ACL 端到端实践](../best-practices/acl-best-practice.md)。

<a id="结合-wiki-知识库问答"></a>

<a id="h-ragqa-wiki"></a>

## 结合 Wiki 知识库问答

当问答服务绑定了已开启 [Wiki 与本体知识图谱](../best-practices/rag-wiki.md) 的旗舰版或企业版文档知识库时：

-   **双索引协同召回**：知识问答链路会**同时结合普通切片检索与 Wiki 检索**获取上下文，再交由生成模型综合回答，兼顾主题化全局理解（Wiki Page）与原文细节定位（Chunk）。
-   **引用与原文复核**：业务侧不应假设回答仅来自 Wiki Page 或仅来自原文切片。调试和线上核验时，请同时检查回答引用的原文切片、Wiki Page 及对应来源文档；合同、财务、合规等需要精确原文的场景，应结合来源文档复核。

<a id="检索模式"></a>

<a id="h-ragqa-mode"></a>

## 检索模式

| 模式 | 工作方式 | 适用场景 |
| --- | --- | --- |
| 极速 | 单轮检索后直接生成回答，支持 Query 改写开关 | 简单明确的问题、对响应速度敏感的场景 |
| 多轮智能检索 | 基于大模型进行多轮规划搜索（Agentic），自动进行意图识别、Query 改写和知识库路由，可配置 ReAct 最大轮次 | 复杂问题、模糊问题、需要跨库综合回答的场景 |

点击检索模式下拉框右侧的 **设置** 图标可配置检索模式的高级参数。

<a id="知识库独立配置"></a>

<a id="h-ragqa-kb-config"></a>

## 知识库独立配置

点击知识库右侧的展开图标，可配置该知识库的独立检索参数：

| 参数 | 取值范围 | 说明 |
| --- | --- | --- |
| Query 改写 | 开/关 | 对用户输入进行优化改写，提升检索效果。极速模式下通过此开关控制；多轮智能检索模式下由 Agent 自动改写 |
| 初步向量检索 TopK | 0–200 | 向量检索阶段初步召回的切片数量。控制台新建基础文档问答知识库时默认为 50 |
| 初步关键词检索 TopK | 0–200 | 关键词检索阶段初步召回的切片数量。控制台新建基础文档问答知识库时默认为 50 |
| 排序模型 | qwen3.7-text-rerank（默认）/ qwen3-rerank 等 / 不使用模型 | 对该知识库的召回结果独立排序。文档搜索类知识库默认使用 qwen3.7-text-rerank，另可选 qwen3-rerank 系列。多模态知识库可选 qwen3-vl-rerank |
| 排序模型模式 | 问答模式 / 相似模式 | 问答模式按 QA 匹配度排序；相似模式按语义相似度排序。仅在排序模型开启时可用 |
| 相似度阈值 | 0–1 | 过滤排序后分数低于阈值的切片。值越高结果越精确，但可能遗漏相关内容 |
| 最大召回数量 | 控制台 1–20，API 1–200 | 该知识库排序后返回的切片数量，默认为 5 |
| 标签过滤 | — | 根据文档标签过滤检索范围。输入标签后回车确认，或从下拉列表中选择已有标签 |

若知识库支持配置这两项 TopK，两项之和必须大于或等于该知识库的最大召回数量，且不超过 400。例如，最大召回数量为 5、关键词检索 TopK 为 0 时，向量检索 TopK 至少为 5。

> **说明**
>
> 不同知识库类型展示的参数有所不同。文档搜索与音视频搜索类型展示全部参数；图片问答类型不展示 Query 改写和 TopK 参数。

<a id="生成控制参数"></a>

<a id="h-ragqa-gen"></a>

## 生成控制参数

| 参数 | 说明 |
| --- | --- |
| 文件预解析 | 开启后，可在调试窗口通过附件按钮上传文件（包括图片和文档）进行问答。提供两种解析模式：**全文引用**（解析完整内容作为上下文）和**切片检索**（将文件切片后结合知识库检索） |
| 拒答 | 开启后，当检索结果不足以回答问题时，模型拒绝回答并返回自定义的拒答话术 |
| 防泄漏 | 开启后，防止知识库原文在回答中被直接泄漏，检测到可能泄漏时返回自定义的防护回复 |
| 多模态回复 | 开启后，模型回答中会包含知识库中的图片等多模态内容。可选生成模型均为多模态模型，无额外模型限制 |
| 引用 | 开启后，模型回答中展示引用来源，标注回答内容出自哪个文档 |

<a id="api-调用"></a>

<a id="h-ragqa-api"></a>

## API 调用

知识问答通过 [chat 接口](../../../../application-api-reference/rag-api/knowledge/knowledgechat.md) 调用，返回 SSE 流式响应：

<a id="code-block"></a>

```bash
curl -X POST https://{workspace_id}.cn-beijing.maas.aliyuncs.com/api/v2/apps/knowledge/chat \
  -H "Authorization: Bearer $DASHSCOPE_API_KEY" \
  -H "Content-Type: application/json" \
  -H "Accept: text/event-stream" \
  -d '{
    "input": {
      "messages": [
        {"role": "user", "content": "切片策略怎么选？"}
      ]
    },
    "parameters": {
      "agent_options": {
        "agent_id": "${YOUR_AGENT_ID}"
      }
    },
    "stream": true
  }'
```

> **重要**
>
> 如需在单次请求中动态切换模型、关闭深度思考、调整采样温度、提示词或单库检索参数，可通过 `parameters.agent_options` 实现，详见[知识问答 API 在线参数干预](../../../../application-api-reference/rag-api/knowledge/knowledgechat.md#section-online-param-override)。
>
> 也可通过阿里云百炼 CLI 发起知识问答：`bl knowledge chat --message "切片策略怎么选？" --agent-id <问答服务ID>`。详见[使用 CLI](../integration/cli.md)。

<a id="sse-事件类型"></a>

<a id="h-ragqa-sse"></a>

### SSE 事件类型

问答响应按以下顺序返回事件：

| 事件 | 说明 |
| --- | --- |
| `plan_start` → `planning` → `plan_end` | 规划阶段，模型规划检索与回答策略 |
| `tool_calling` → `tool_return` | 工具调用阶段，`tool_calling` 抛出检索请求，`tool_return` 返回命中切片 |
| `generation_start` → `generating` → `generation_end` | 生成阶段，流式输出最终回答，`generation_end` 时 `finish_reason` 为 `stop` |

> **说明**
>
> 多轮智能检索模式下，`plan → tool_calling → tool_return` 整段可重复多次。事件完整说明见 [chat 接口](../../../../application-api-reference/rag-api/knowledge/knowledgechat.md)。

<a id="多轮对话"></a>

<a id="h-ragqa-multiturn"></a>

## 多轮对话

平台不保存对话状态，每次请求需传入完整 `messages` 历史。建议：

-   限制历史长度（最近 10 轮），避免超出模型上下文窗口
-   检索时仅基于最新一条 user message，降低噪声

> **重要**
>
> 创建问答服务后，可以在[服务渠道](../integration/channels.md)中查看接入方式，通过 API / MCP / CLI 等方式集成到应用中。

继续追问时，按[多轮问答示例](multi-turn-chat.md)传回工具历史。若引用错误，用[日志](../reference/rag-knowledge-base-log-monitoring.md)核对命中文档，再[排查生成参数](../reference/rag-optimization.md)。
