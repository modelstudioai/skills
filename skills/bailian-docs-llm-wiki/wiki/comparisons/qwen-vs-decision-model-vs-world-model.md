# Qwen大模型、决策模型与世界模型能力对比

## 背景与目的  
在百炼平台的AI能力体系中，Qwen大模型、决策模型（Decision Model）与世界模型（World Model）分别面向不同层级的智能需求：Qwen聚焦通用语言理解与生成，决策模型专注高确定性、可解释的结构化判断，世界模型则致力于多模态场景建模与动态推演。本对比旨在帮助开发者清晰识别三类能力的本质差异、技术边界与集成路径，避免因能力错配导致开发返工或线上效果偏差，为真实业务场景下的技术选型提供客观、可落地的参考依据。

---

## 关键维度对比

| 维度 | Qwen大模型 | 决策模型 | 世界模型 |
|------|------------|-----------|------------|
| **核心定位** | 通用大语言模型（LLM），支持开放式文本生成、多轮对话与工具协同 | 专用判别式模型（Classifier），执行单次、确定性、结构化决策 | 多模态世界建模引擎，支持场景状态感知、因果推演与具身动作生成 |
| **输入格式** | `messages` 数组（含 `role`/`content` 字段），支持系统提示、用户查询、历史对话；最大上下文长度依模型而异（如 `qwen-max`: 32768 tokens） | 纯文本字符串 `input`（最大 8192 tokens），可选 `candidate_labels` 数组与 `threshold` 浮点数 | 多阶段结构化输入：<br>• Adventure：初始场景描述（`scene_context`，≤8192 字符）<br>• Directing/Acting：需复用 `scene_id` + 可选 `step_id`/`context_ttl` |
| **输出格式** | 非结构化文本（`output.text`）或流式 `delta.content`；工具调用需自行解析（OpenAI兼容-Responses 接口除外，其自动返回结构化工具结果） | 严格结构化 JSON：<br>• `label`（字符串）<br>• `score`（0–1 置信度）<br>• `binary_decision`（布尔值）<br>• `probabilities`（各候选标签完整分布） | 分阶段结构化响应：<br>• Adventure：`scene_id`, `state_hash`, 初始环境状态<br>• Directing：`next_state`, `events`, `causal_chain`<br>• Acting：`action_sequence`, `physics_validity`, `intent_alignment`（邀测中） |
| **支持模型** | `qwen-max`（高性能）、`qwen-plus`（均衡）、`qwen-turbo`（轻量低延迟）；均支持 Chat Completions / Responses / Anthropic Messages 三类接口 | 仅 `decision-model-stable`（当前唯一稳定版，label space 固定且不可定制） | HappyOyster 系列：<br>• `adventure-v2`（探索建模）<br>• `directing-v1`（因果推演）<br>• `acting-alpha`（邀测中，具身动作） |
| **API 端点** | • DashScope 原生：`https://dashscope.aliyuncs.com/api/v1/services/aigc/text-generation/generation`<br>• OpenAI 兼容：`https://dashscope.aliyuncs.com/v1/chat/completions`（需配置 `base_url`） | `/v1/models/decision-model-stable:predict`（统一 RESTful 端点） | • Adventure：`/v1/world/adventure:initialize`<br>• Directing：`/v1/world/directing:step`<br>• Acting：`/v1/world/acting:act`（邀测白名单） |
| **计费方式** | 按 token 计费（输入 + 输出 tokens），区分模型档位（`qwen-max` > `qwen-plus` > `qwen-turbo`）；免费额度按自然日重置 | 按请求次数（per call）计费；无 token 拆分，单次调用即计 1 次；免费额度独立于 Qwen | 按“场景生命周期”计费：<br>• Adventure 初始化：1 次基础调用费<br>• 每次 Directing 推演步：1 次步费<br>• Acting 动作序列：按生成动作数阶梯计费（邀测期暂免） |
| **典型场景** | 智能客服对话、内容创作、代码生成、RAG问答、Agent 工具编排 | 内容安全审核（涉政/色情/暴恐识别）、金融风控（欺诈判定）、合规策略路由（APPROVE/REJECT/PENDING）、A/B测试分流决策 | 游戏NPC行为仿真、工业数字孪生推演、自动驾驶场景预测、教育虚拟实验、叙事生成与交互式故事演化 |

---

## 适用场景建议

### ✅ 选择 Qwen 大模型，当您需要：
- **开放性生成能力**：撰写文案、润色邮件、生成报告、编写/解释代码；
- **多轮上下文理解**：构建具备记忆的对话机器人（推荐使用 OpenAI 兼容-Responses 接口，其自动维护 history）；
- **工具协同与自主规划**：通过内置联网搜索、代码解释器等完成复杂任务（如“分析附件Excel并生成可视化结论”）；
- **快速原型验证**：利用 Anthropic Messages 接口启用 `thinking` 模式，显式暴露推理链以调试逻辑。

> ⚠️ 注意：若业务要求输出**强一致性、零歧义、可审计**（如“该贷款申请是否通过？”），请勿直接用 Qwen 生成 `"通过"` 或 `"拒绝"` 文本——应改用决策模型获取带置信度的 `binary_decision`。

### ✅ 选择 决策模型，当您需要：
- **毫秒级确定性判决**：对单条输入（如一条评论、一笔交易、一个用户行为）给出明确、可解释、带概率分布的分类结果；
- **策略即代码（Policy-as-Code）**：将业务规则固化为 `candidate_labels` + `threshold` 参数组合，无需微调模型；
- **与风控/合规系统深度集成**：直接消费 `label` 和 `score` 字段驱动下游审批流，或用 `probabilities` 支持灰度放行策略；
- **规避生成幻觉风险**：杜绝任何自由文本输出，确保所有响应字段语义明确、Schema 固定。

> ⚠️ 注意：不支持多轮、不支持长上下文关联、不支持生成新内容——它不是“小号Qwen”，而是“专用判决芯片”。

### ✅ 选择 世界模型，当您需要：
- **建模动态系统状态**：如游戏世界中角色位置/物品状态/天气变化的实时同步与演化；
- **执行多步因果推理**：回答“如果关闭阀门A，3小时后管道压力会如何变化？是否触发报警？”；
- **生成物理合理动作**：在仿真环境中控制机械臂抓取、机器人避障行走（需邀测权限）；
- **构建可推演的数字孪生体**：将现实系统抽象为 `scene_id`，通过 API 步进模拟不同干预策略效果。

> ⚠️ 注意：世界模型是**有状态服务**，必须严格管理 `scene_id` 生命周期；不适用于单次静态判断或纯文本处理任务。

---

## 开发者技术选型参考

| 选型问题 | 推荐方案 | 关键依据 |
|----------|-----------|-----------|
| **我的应用要实现“用户提问→联网查最新股价→用Python计算PE→生成投资建议”** | ✅ Qwen（OpenAI 兼容-Responses 接口） | 内置工具链自动调度，无需手动解析搜索结果或调用代码解释器；流式响应提升用户体验。 |
| **我要拦截论坛发帖，实时判定是否含违法信息，并记录置信度供人工复审** | ✅ 决策模型 | 输出含 `label`（如 `"ILLEGAL"`）、`score`（0.92）、`probabilities`（全分布），满足合规审计要求；延迟稳定 < 300ms。 |
| **我正在开发一款开放世界RPG，需让NPC根据玩家行为、天气、时间动态决定下一步行动（对话/战斗/逃跑）** | ✅ 世界模型（Adventure + Directing） | 支持 `scene_id` 下长期状态维护与多步推演；Directing 可建模“玩家靠近+NPC血量<30%→触发逃跑逻辑”的因果链。 |
| **我想用大模型做客服，但部分敏感问题（如“能否提前还款？”）必须返回标准答案，不能自由发挥** | ⚖️ 混合架构：Qwen 主流程 + 决策模型兜底 | 对常规问题走 Qwen；对预定义敏感意图（通过意图识别路由），强制调用决策模型返回 `label`=`"REPAYMENT_POLICY"` + 标准话术模板。 |
| **我需要分析一段10万字小说，提取人物关系图谱并预测结局分支** | ❌ 三者均不直接适用 → ✅ Qwen + RAG + 后处理 | Qwen（`qwen-max`）处理长文本摘要与关系抽取；世界模型不支持纯文本长文档建模；决策模型无法处理超长输入（8192 token 限制）。 |

> 💡 **最佳实践提示**：  
> - **状态管理权责分离**：Qwen 不维护会话状态（除 Responses 接口），决策模型完全无状态，世界模型状态由 `scene_id` 显式承载——请勿尝试用 Qwen 的 `messages` 模拟世界状态；  
> - **错误处理差异化**：Qwen 可能返回 `content = null`（流式中断）或 `finish_reason = "length"`（截断）；决策模型只返回 `4xx/5xx` 或完整结构化结果；世界模型需校验 `state_hash` 防止状态漂移；  
> - **性能压测重点不同**：Qwen 关注 token 吞吐与流式稳定性；决策模型关注 P99 延迟与 QPS 突增容错；世界模型需验证 `scene_id` 并发安全性与长周期（>1h）状态持久性。  

---  
*本文档基于百炼平台 2024年Q3 版本能力编写，具体参数与行为请以各模块最新 API 文档为准。*

## 被对比主题页

- [qwen api reference](../api/qwen-api-reference.md)
- [decision model](../api/decision-model.md)
- [world model api reference](../api/world-model-api-reference.md)


