# Qwen 基础模型、决策模型与世界模型对比

为帮助开发者在百炼平台上精准选型，本文系统对比三类核心能力模型：**Qwen 基础大语言模型（含多模态与Agent增强）**、**Decision Model（专用结构化决策模型）** 和 **World Model（面向叙事与交互的世界建模API）**。三者定位迥异——Qwen 是通用智能底座，Decision Model 是确定性判别引擎，World Model 是动态状态演化的协同框架。本对比聚焦实际工程落地维度，涵盖协议兼容性、输入输出范式、能力边界与典型适用场景，避免概念混淆，助力技术方案快速对齐业务本质需求。

## 关键维度对比表

| 维度 | Qwen 基础模型（含多模态/Agent） | Decision Model（决策模型） | World Model（世界模型） |
|------|-------------------------------|---------------------------|------------------------|
| **核心定位** | 通用文本/多模态理解与生成，支持对话、推理、工具调用、代码、OCR等泛化任务 | 专用结构化决策引擎：一次前向推理同步输出 `choice`（分类）、`noul`（是非）、`score`（有序评分）三类概率化结果 | 面向游戏化与叙事交互的多模态世界状态建模与行为推演框架（Adventure/Directing/Acting） |
| **输入格式** | 多协议兼容：<br>• OpenAI Chat：`messages` 数组（含 `system`/`user`/`assistant`/`tool` 角色）<br>• Anthropic Messages：`messages` + `system` + 结构化 `content`<br>• DashScope 原生：`input.messages` 或 `input.image`/`input.audio` 等细粒度字段<br>• 支持图像URL/base64、视频抽帧、音频转录等多模态输入 | 严格结构化 JSON：<br>• `state`：业务上下文（JSON对象/字符串/数组）<br>• `questions`：定义问题ID、类型（`choice`/`noul`/`score`）、评判标准（`instructions`）与选项/等级描述（`criteria`）<br>• `images`（仅 `decision-model`）：最多16张图（URL或base64） | RESTful 请求体：<br>• `world_state_id`（必填，状态快照ID）<br>• `context_window`（上下文长度）<br>• 场景描述、角色状态、动作指令等语义化输入（UTF-8文本，≤16KB）<br>• *不接受原始二进制文件，图像需预处理为描述文本* |
| **输出格式** | 自由文本生成为主，支持流式（SSE）与非流式响应；OpenAI Responses 还返回 `tool_calls`、`previous_response_id`、`store` 持久化标识等Agent增强字段 | **纯结构化JSON，无自由文本**：<br>• `.answers[question_id].choice` / `.noul` / `.score`<br>• 各结果附带 `probability`、`confidence`、`distribution`（全量概率分布）<br>• `.usage` 包含 token 数、延迟等计量信息 | JSON 格式世界状态更新：<br>• `next_world_state_id`（用于链式调用）<br>• `output`：剧情分支、调度指令、动作序列等语义化结果<br>• `timing_profile`（Acting）、`causal_chain`（Adventure）等模型特有字段<br>• 支持 `stream`（SSE）模式返回渐进式推演过程 |
| **支持模型** | • 通用LLM：`qwen4-max`、`qwen3.8-plus`、`qwen3.5-flash` 等<br>• 多模态：`qwen3-vl-plus`、`qwen3.8-omni-flash`<br>• 专用：`qwen3-coder-flash`、`qwen3.5-ocr`、`qwen3.8-2.4t-a95b`<br>• 第三方：`deepseek-v4.1-flash`、`kimi-k3.1-pro` 等（需单独开通） | • 正式版：`decision-model`（文本+多图，268K token）<br>• 预览版：`decision-model-preview`（文本-only，65K token） | • Adventure（剧情推演）<br>• Directing（场景调度）<br>• Acting（角色动作生成，邀测中）<br>• 均基于 HappyOyster 系列实现 |
| **API 端点** | • OpenAI Chat：`/compatible-mode/v1/chat/completions`<br>• OpenAI Responses：`/compatible-mode/v1/responses`<br>• Anthropic Messages：`/apps/anthropic/v1/messages`<br>• DashScope 原生：`/api/v1/services/aigc/{text-generation\|multimodal-generation}/generation` | 统一端点：<br>`/compatible-mode/v1/systemone`（TypeSafe System One 协议）<br>• Endpoint 示例：`https://{WorkspaceId}.cn-beijing.maas.aliyuncs.com/compatible-mode/v1/systemone` | RESTful 路径：<br>• 初始化：`POST /v1/world/state/init`<br>• 推演：`POST /v1/world/adventure/step`<br>• 调度：`POST /v1/world/directing/plan`<br>• 动作：`POST /v1/world/acting/perform`（邀测） |
| **计费方式** | • 按 **输入+输出 token 总数** 计费（部分模型如 `qwen4-max` 在 Anthropic 协议下含 `thinking_tokens`）<br>• OpenAI Responses 中 `reasoning.effort` 影响 `reasoning_tokens` 计费<br>• 多模态输入按像素/时长额外计费（如 `detail=high`、`fps=2`） | • 按 **单次请求** 计费（与输入长度、问题数量、是否含图强相关）<br>• 不区分输入/输出 token，无 `thinking` 类附加成本<br>• 图像输入统一计入请求复杂度，不按分辨率细分计费 | • 按 **单次API调用** 计费（与 `world_state_id` 生命周期解耦）<br>• `context_window` 超出默认值（4096）时阶梯加价<br>• Acting 模型因计算密集，单价高于 Adventure/Directing |
| **典型场景** | • 智能客服多轮对话<br>• 文档摘要与改写<br>• 代码生成与解释<br>• 图像/视频内容理解（VL）<br>• Agent 工具调用（搜索、知识库、计算器） | • 工单自动分派（选择最优处理团队）<br>• 内容安全审核（是否违规、严重度1–4级打分）<br>• 智能体任务完成度判定（Yes/No）<br>• A/B测试策略选择（多选项概率分布） | • 游戏NPC剧情分支推演与结局预测<br>• 虚拟直播场景调度（镜头切换、音效触发、角色站位同步）<br>• 互动叙事应用中的角色微表情与肢体动作序列生成<br>• 元宇宙空间中多实体协同状态演化 |

## 各方案适用场景建议

### ✅ 选择 Qwen 基础模型，当您的需求是：
- **需要生成自然语言、代码、公式或结构化文本**（如报告、邮件、SQL、JSON Schema）；
- **任务具有开放性、创造性或需多步推理**（如“分析用户投诉原因并起草3条解决方案”）；
- **需集成外部工具或实时数据**（通过 OpenAI Responses 的 `tool_calls` 实现联网搜索、数据库查询）；
- **输入含丰富多模态信息**（如带图表的PDF、监控截图、会议录音），且需跨模态理解；
- **构建通用Agent或RAG应用**，依赖长上下文与灵活消息编排。

> ⚠️ 注意：若仅需简单分类/打分，用 Qwen + [prompt](../guides/prompt.md) 工程易受随机性影响，稳定性与可解释性远低于 Decision Model。

### ✅ 选择 Decision Model，当您的需求是：
- **决策结果必须确定、可审计、可量化**（如金融风控审批、医疗初筛、工单SLA达标判定）；
- **需同时获取多个正交判断结果**（例如：一个客服对话，同步输出“是否需升级”+“归属部门”+“情绪严重度”）；
- **输入含图像证据**（如商品瑕疵照片+文字描述联合判责），且需高精度结构化输出；
- **延迟敏感、吞吐量高**（如每秒万级工单分流），需规避LLM生成开销；
- **业务规则明确但逻辑复杂**（如20+条审核细则），通过 `instructions` + `criteria` 可精准对齐。

> ⚠️ 注意：不适用于需生成解释性文本、摘要、翻译等任何自由文本任务；图像输入暂需HTTP直调（Python SDK 2.0.1不支持 `images` 参数）。

### ✅ 选择 World Model，当您的需求是：
- **构建强状态依赖的交互式体验**（如剧情游戏、虚拟陪伴、教育模拟沙盒）；
- **需维持跨多轮、多角色、多模态的全局一致性世界状态**（时间线、因果链、角色关系网）；
- **动作/调度需符合物理规律或叙事逻辑**（如“角色A靠近B后触发对话，同时环境灯光变暗”）；
- **要求细粒度行为时序控制**（如语音停顿、眨眼频率、手势节奏），且接受邀测准入；
- **已有成熟状态管理框架**，只需注入智能推演能力，而非从零构建LLM Agent。

> ⚠️ 注意：不适用于通用问答、文档处理等静态任务；禁止输入PII及真实地理坐标；世界状态快照24小时过期，需主动维护生命周期。

## 技术选型参考（面向开发者）

| 选型考量点 | Qwen 基础模型 | Decision Model | World Model |
|------------|--------------|----------------|-------------|
| **开发门槛** | 低（OpenAI SDK 开箱即用，[prompt](../guides/prompt.md) 调试友好） | 中（需精确定义 `questions` 结构，`criteria` 描述需业务专家参与） | 高（需设计世界状态Schema、理解因果推演范式、处理状态ID链式传递） |
| **调试效率** | 高（Playground实时试错，日志详尽） | 高（Playground提供预设场景验证，结果分布可视化） | 中（需配合 `/state/init` 与状态快照调试，流式响应需特殊处理） |
| **扩展性** | 极高（支持插件、工具、自定义函数、RAG） | 低（能力固化，仅扩展问题集与评判标准） | 中（可通过组合 Adventure/Directing/Acting 构建复杂流程，但模型能力边界固定） |
| **合规与安全** | 需关注输出内容安全（启用内置内容安全策略） | 天然合规（无文本生成，输出仅为概率数值，规避幻觉与越狱风险） | 高约束（自动拦截PII与地理坐标，强制状态隔离） |
| **推荐首发验证路径** | 使用 `qwen3.5-flash` + OpenAI Chat API 快速验证基础能力 | 使用 `decision-model-preview` + Playground 验证问题定义与分布合理性 | 使用 `/v1/world/adventure/step` + 简单文本场景启动首次推演 |

**最终建议**：  
- **先明确任务本质**：是“生成内容”？→ Qwen；是“做出判断”？→ Decision Model；是“演化状态”？→ World Model。  
- **拒绝过度工程化**：简单分类勿用 Qwen，复杂叙事勿硬套 Decision Model。  
- **混合架构更常见**：例如用 Decision Model 判定用户意图（`choice: "query"` vs `"complain"`），再路由至 Qwen 生成回复；或用 World Model 推演出NPC动作，再交由 Qwen 生成对应台词。  

百炼平台支持三类模型在同一业务空间内共存调用，开发者可根据子任务特性分层选型，构建稳健、高效、可演进的AI应用架构。

## 被对比主题页

- [qwen api reference](../api/qwen-api-reference.md)
- [decision model](../api/decision-model.md)
- [world model api reference](../api/world-model-api-reference.md)


