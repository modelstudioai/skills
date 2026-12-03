# Token 计费方案对比

为帮助开发者快速理解百炼平台不同 Token Plan 订阅方案的核心差异，本文档从技术接入、计费逻辑、能力边界和运维管理四个维度，系统对比 **Token Plan 个人版**、**Token Plan 团队版** 及 **多模态/专用能力调用（Best Practice）** 三类方案。对比聚焦实际开发场景中的关键决策点：API 鉴权方式、模型与工具支持范围、额度管理机制、地域与权限约束等，旨在为技术选型提供可落地的参考依据。

> ⚠️ 注意：所有 Token Plan 方案当前**仅支持华北2（北京）地域**，跨地域调用将失败；且均要求使用 `sk-sp-xxx` 格式专属 API Key（除 Harness 工具外），混用通用密钥（`sk-xxx`）将导致鉴权失败或按公有云目录价计费。

## 关键维度对比表

| 维度 | Token Plan 个人版 | Token Plan 团队版 | 多模态/专用能力（Best Practice） |
|------|-------------------|---------------------|----------------------------------|
| **输入格式** | 标准 OpenAI/Anthropic 兼容请求体（如 `/v1/chat/completions`）；支持 `messages` 数组、`model`、`max_tokens` 等通用字段 | 完全兼容 OpenAI/Anthropic 接口规范；支持 `tool_choice`（非 `auto` 模型）、`thinking_budget` 等高级参数 | **非标准协议**：各能力使用独立接口与请求结构（如 `/compatible-mode/v1/systemone`、`/api/v1/tasks`、WebSocket 连接）；需严格遵循 `model` + `input.*` + `parameters.*` 的专用 schema |
| **输出格式** | 标准流式/非流式响应（`choices[0].message.content`）；图像/音频 URL 通过 `content[0].image` 或 `content[0].audio` 字段返回 | 同个人版，完全兼容标准 LLM 响应格式 | 异构响应：决策模型返回 `choice`/`probabilities`；图像生成返回 `output.images[0].url`；视频生成需轮询 `task.status`；TTS/ASR 返回 `output.audio.url` 或 `output.text`；实时语音需处理 WebSocket 事件流 |
| **支持模型** | 千问（`qwen4-max`, `qwen3.8-flash`）、万相（`wan2.7-image-pro`, `wan3.0-video`）、DeepSeek（`deepseek-v4.1-flash-1017`）、智谱（`glm-5.3`）、HappyHorse（`happyhorse-1.1-t2v`）、`decision-model`；`auto` 模型不支持部分高级参数 | 全量公开模型（含月之暗面、MiniMax 等）；`auto` 模型行为同个人版；`deepseek-v4-pro-0813` 等模型享夜间 5 折 Credits | **按能力垂直划分**：<br>• 决策：`decision-model`<br>• 图像：`qwen-image-3.0-pro`, `wan2.7-image-pro`<br>• 视频：`happyhorse-1.1-t2v`, `wan3.0-video`<br>• 语音：`qwen-audio-3.0-tts-plus`, `qwen-audio-3.0-asr-flash`, `qwen-audio-3.0-realtime-plus`<br>• 视觉理解：`qwen4-max`（原生支持）、其他模型需 Skill/Agent 代理 |
| **API 端点** | 统一使用百炼标准端点：<br>`https://dashscope.aliyuncs.com/api/v1/chat/completions` 等 | 同个人版，但 Base URL 由系统分配（如 `https://team-api.cn-beijing.maas.aliyuncs.com`），成员需使用专属 URL | **专用端点**：<br>• 决策：`/compatible-mode/v1/systemone`<br>• 图像/ASR：`/api/v1/services/aigc/multimodal-generation/generation`（通过 `model` 区分）<br>• 视频：`/api/v1/tasks`（提交）+ `/api/v1/tasks/{id}`（轮询）<br>• TTS/实时语音：独立 HTTP/WebSocket 地址（详见控制台） |
| **计费方式** | • 按月订阅固定 Credits 额度（如 Pro 版 100k/月），自然月重置、不结转<br>• 可购用量包（20,000 Credits/100 元/月，最多持 5 个，有效期 1 个月）<br>• Harness 工具权益独立于 Credits，免费额度 + 88 折付费 | • 以“坐席”为单位订阅（Standard/Advanced/Premium），每坐席月度 Credits 独立计量（25k/100k/250k）<br>• 支持购买共享用量包（625,000 Credits/包，1 个月有效期）<br>• 超限自动按组织共享包抵扣（受 `member_share_limit` 约束） | • **非统一 Credits 计费**：<br>– 决策模型：按调用次数计费<br>– 图像生成：按生成图片张数计费<br>– 视频生成：按任务数 + 分辨率/时长阶梯计费<br>– TTS/ASR：按字符数/音频时长计费<br>– 实时语音：按连接时长 + 音频流处理量计费<br>• 所有消耗均计入 Token Plan 订阅账户，但**不占用常规 Credits 额度** |
| **典型场景** | • 独立开发者快速验证模型能力<br>• 小型 PoC 项目、原型开发<br>• 低频、轻量级 Agent 应用（依赖内置工具） | • 中小团队协作开发 LLM 应用<br>• 需要成员分级、用量隔离与集中管控的 SaaS 产品<br>• 高并发、弹性扩容需求（通过增减坐席/用量包实现） | • 构建专业垂直能力模块（如内容审核系统、AIGC 创作平台、智能客服语音通道）<br>• 需要精确控制多模态资源消耗（如按图计费、按秒计费）<br>• 对响应格式、延迟、异步性有强定制要求 |

## 适用场景建议

### ✅ 推荐选择 **Token Plan 个人版** 当：
- 你是独立开发者或自由职业者，仅需一个稳定、低成本的模型调用入口；
- 项目处于早期验证阶段（MVP/PoC），流量低且无需团队协作；
- 依赖 `web_search`、`code_interpreter` 等内置工具完成自动化任务，且能接受 `auto` 模型的参数限制；
- 需要快速启用 Harness 工具（如联网搜索增强、图像生成）并享受独立免费额度。

### ✅ 推荐选择 **Token Plan 团队版** 当：
- 你代表 3 人以上的开发团队，需要为成员分配独立 API Key 并实施权限隔离；
- 业务已进入生产环境，对用量监控、预算控制、合规审计（SSO/钉钉集成）有明确要求；
- 存在明显峰谷流量特征，需通过“坐席基础额度 + 共享用量包”实现成本弹性；
- 需要调用 `thinking_budget` 等高级推理控制参数，或依赖月之暗面、MiniMax 等个人版未覆盖的模型。

### ✅ 推荐选择 **多模态/专用能力（Best Practice）** 当：
- 你的应用核心价值依赖特定非文本能力（如：工单自动分类 → 决策模型；短视频批量生成 → 视频模型；客服语音交互 → 实时语音）；
- 你需要规避标准 LLM 接口的抽象层，直接控制底层参数（如 `parameters.resolution`、`input.voice`、`turn_detection`）；
- 你已具备成熟的异步任务调度、URL 下载、WebSocket 连接管理等工程能力，能承担额外的客户端适配成本；
- 你追求最细粒度的计费控制（例如：仅对生成的每张图付费，而非按 Tokens 估算）。

## 技术选型决策指南（面向开发者）

| 选型问题 | 个人版 | 团队版 | Best Practice |
|----------|--------|--------|----------------|
| **是否需要多人共用同一订阅？** | ❌ 不支持（单 Key，无成员管理） | ✅ 支持（坐席制，RAM 权限隔离） | ⚠️ 无原生支持，需自行实现 Key 分发与用量分摊 |
| **能否使用 `thinking_budget` 控制推理深度？** | ❌ `auto` 模型不支持；指定具体模型（如 `qwen4-max`）可支持 | ✅ 所有非 `auto` 模型均支持 | ⚠️ 不适用（专用接口不提供该语义） |
| **如何调用图像生成？** | ✅ 通过标准 `/v1/chat/completions` + `qwen-image-3.0-pro` 模型 | ✅ 同个人版 | ✅ 必须使用 `/api/v1/services/.../generation` + 显式 `model` 字段 |
| **超限后能否自动扩容？** | ⚠️ 需手动购买用量包（20k/包），无法自动触发 | ✅ 共享用量包自动抵扣（按配置上限） | ⚠️ 无自动机制，需监听用量告警并人工干预 |
| **是否支持 SSO 登录与审计日志？** | ❌ 仅支持密码登录 | ✅ 支持 SAML 2.0 / 钉钉集成，完整操作日志 | ❌ 无集成能力，需自行对接 IAM 系统 |
| **Harness 工具（如 EnhancedSearch）如何调用？** | ✅ 使用 `sk-xxx` 通用 Key + MCP 协议，**不扣 Credits** | ❌ 团队版**不提供 Harness 权益** | ❌ 不适用（Harness 是个人版专属） |
| **能否在海外服务器调用？** | ⚠️ 仅限华北2（北京）地域，海外调用需自建代理并确保合规 | ⚠️ 同个人版 | ⚠️ 同个人版 |

> 💡 **最佳实践提示**：  
> - **混合使用是常态**：多数成熟应用会组合采用——例如用团队版管理核心 LLM 调用（`qwen4-max`），同时用 Best Practice 方式接入 `decision-model` 做前置过滤，再通过个人版 Harness 的 `EnhancedSearch` 补充知识检索。  
> - **密钥必须严格隔离**：`sk-sp-xxx`（Token Plan）与 `sk-xxx`（百炼通用）不可混用，否则引发 401 错误或意外计费；建议在代码中通过环境变量前缀区分（如 `TOKEN_PLAN_API_KEY` vs `DASHSCOPE_API_KEY`）。  
> - **务必校验模型生命周期**：`qwen4-max-preview`、`decision-model-preview` 等预览模型已下线或即将终止，生产环境请强制指定稳定版 ID（如 `qwen4-max`, `decision-model`）。  
> - **异步能力需健壮轮询**：视频生成、长任务 ASR 等必须实现带重试、超时、幂等性的轮询逻辑，避免因网络抖动导致任务状态丢失。  

如需进一步了解某方案的接入示例、错误码解析或用量诊断方法，请查阅对应文档的「快速开始」与「排障指南」章节。

## 被对比主题页

- [token plan personal](../guides/token-plan-personal.md)
- [token plan team edition](../guides/token-plan-team-edition.md)
- [token plan best practice](../guides/token-plan-best-practice.md)


