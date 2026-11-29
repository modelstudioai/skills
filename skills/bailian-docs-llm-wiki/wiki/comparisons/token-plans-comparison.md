# Token 计划方案对比：个人版、团队版与最佳实践

为帮助开发者快速理解不同 Token 计划方案的核心差异，明确技术选型边界，本文档从**架构定位、能力范围、调用方式、计费逻辑与运维约束**五个维度，系统对比 Token Plan 个人版、团队版及多模态/高阶能力集成的最佳实践。对比基于百炼平台当前（2024年Q3）正式发布能力，所有描述均以控制台实时配置与 API 行为为准，不依赖预览或灰度功能。

---

## 关键维度对比表

| 维度 | 个人版 | 团队版 | 最佳实践（多模态 & 高阶能力） |
|------|--------|--------|------------------------------|
| **定位与目标用户** | 独立开发者、学生、个人项目创作者 | 中小型开发团队、AI 应用初创公司、需统一资源管控的工程组 | 所有需要超越标准文本生成（LLM）能力的开发者，尤其适用于多模态 Agent、决策系统、音视频工作流等场景 |
| **输入格式** | 标准 OpenAI 兼容 `/v1/chat/completions` 请求体（含 `messages`, `model`, `tools` 等）；支持 `auto` 模型路由 | 完全兼容个人版输入格式；额外支持坐席级请求头（如 `X-DashScope-Seat-ID`，用于审计） | **非统一协议**：各能力使用独立接口与专属请求结构（如决策模型用 `systemone` 接口，视频生成用 `video-synthesis` 异步任务接口，TTS/ASR 复用 `multimodal-generation/generation` 但 `input` 结构严格区分） |
| **输出格式** | 标准 OpenAI 兼容响应（`choices[0].message.content`, `usage` 等）；Harness 工具调用返回 MCP 标准响应（JSON-RPC 或 REST） | 同个人版；坐席用量信息可通过 `X-DashScope-Usage` 响应头获取（如 `credits_used=1280`） | **按能力定制**：决策模型返回 `choice`/`probabilities`/`confidence`；视频生成需轮询 `tasks/{id}` 获取 `video_url`；实时语音对话使用 WebSocket 流式帧（`audio_chunk`, `transcript_delta`） |
| **支持模型** | 千问（`qwen4-max`, `qwen3.8-flash`）、万相（`wan2.7-image`, `wan3.0-video`）、DeepSeek（`deepseek-v4.1-flash`）、智谱（`glm-5.3`）、HappyHorse、`decision-model-preview`（免 Credits） | 覆盖个人版全部模型，并额外支持月之暗面（`kimi-k2.7-code`）、MiniMax（`MiniMax-M2.5`）、`wan2.7-image-pro`、`deepseek-v4-pro-0813` 等进阶模型 | **专用模型池**：`decision-model-preview`（判定）、`qwen-audio-3.0-realtime-plus`（实时语音）、`happyhorse-1.1-t2v`（文生视频）、`qwen4-max`（视觉理解）等，**不通过 `/chat/completions` 调用** |
| **API 端点** | - 模型调用：`https://dashscope.aliyuncs.com/api/v1/chat/completions`（`sk-sp-xxx`）<br>- Harness 工具：`https://dashscope.aliyuncs.com/api/v1/mcps/{tool}/mcp`（`sk-xxx`） | - 模型调用：`https://dashscope.aliyuncs.com/api/v1/chat/completions`（每个坐席独立 Base URL，含坐席上下文）<br>- **无 Harness 端点**（团队版不提供 Harness 权益） | **完全独立端点**：<br>- 决策：`https://token-plan.cn-beijing.maas.aliyuncs.com/compatible-mode/v1/systemone`<br>- 图像/ASR/TTS：`.../multimodal-generation/generation`<br>- 视频：`.../video-synthesis` + `.../tasks/{id}`<br>- 实时语音：WebSocket `wss://.../realtime` |
| **计费方式** | - 按月订阅 Credits 额度（如 Standard 套餐 25K/月）<br>- 超额后可购「用量包」（¥100 / 20,000 Credits）<br>- Harness 工具：免费额度 + 88 折付费（**不扣 Credits**） | - 按「坐席」订阅（标准/高级/尊享：25K/100K/250K Credits/坐席/月）<br>- 支持「共享用量包」（¥5,000 / 625,000 Credits，1个月有效期）<br>- **无 Harness 权益**，所有工具调用均消耗坐席 Credits | **按能力单独计费**：<br>- 所有多模态能力（图像、视频、TTS、ASR、决策）均消耗 Credits，费率见控制台「价格中心」<br>- 实时语音按连接时长+音频时长双重计费<br>- **不支持用量包补充**（仅限个人版/团队版的 `/chat/completions` 类调用） |
| **典型场景** | - 快速原型验证（PoC）<br>- 个人 Agent 开发（如自动写周报、网页摘要）<br>- 学习千问/万相等模型 API 使用 | - 多人协作的 AI 应用开发（如客服 Bot、内部知识助手）<br>- 需分成员配额、用量审计与成本分摊的团队<br>- SSO 集成的企业级接入 | - 内容安全审核系统（决策模型 + 图像识别）<br>- AIGC 工作流（文→图→视频→配音）<br>- 实时语音交互应用（会议纪要、远程教育）<br>- 视觉增强 Agent（上传图片提问） |

---

## 适用场景建议

### ✅ 选择个人版，当您：
- 是独立开发者、自由职业者或在校学生；
- 项目处于早期验证阶段，月调用量稳定在 10K–50K Credits 区间；
- 需要开箱即用的联网搜索、代码解释等工具（Harness），且能接受 `sk-xxx` 与 `sk-sp-xxx` 双密钥管理；
- 不需要成员权限隔离、用量分账或 SSO 集成；
- 接受华北2（北京）地域限制，且无跨区域部署需求。

### ✅ 选择团队版，当您：
- 团队规模 ≥ 3 人，且需为每位成员分配独立 API Key 与额度；
- 要求管理员统一管控订阅、坐席分配、用量分析与权限（如禁止成员查看他人用量）；
- 存在明显用量峰谷（如测试期激增），需通过「共享用量包」弹性应对超额；
- 已有企业 IdP（如 Okta、阿里云 IDaaS），需通过 SAML 2.0 或钉钉单点登录（SSO）集成；
- 明确拒绝 `sk-xxx`（百炼通用 Key）与 `sk-sp-xxx`（Token Plan Key）混用风险，倾向单一密钥体系。

### ✅ 采用最佳实践方案，当您：
- 核心需求**超出纯文本生成范畴**，例如：需生成高清图像、合成 10 秒视频、实时语音流处理、结构化内容审核；
- 正在构建多模态 Agent（如“上传截图 → 识别图表 → 生成解读报告 → 合成语音播报”）；
- 需要低延迟、高精度的专用能力（如 `decision-model-preview` 的毫秒级判定，而非 LLM 的推理式回答）；
- 愿意为不同能力分别设计请求流程（异步任务轮询、WebSocket 连接管理、多格式音频处理）；
- 已完成基础 LLM 集成，进入能力深化与生产落地阶段。

> ⚠️ **重要提醒**：  
> - `auto` 模型在**个人版与团队版中均不支持** `tool_choice`、`thinking.budget_tokens` 等高级参数，若需精细工具调度，请显式指定模型 ID（如 `qwen4-max`）。  
> - **Harness 权益仅限个人版**，团队版用户如需同等工具能力，必须通过 `/chat/completions` 调用内置工具（消耗 Credits），或自行对接第三方服务。  
> - 所有最佳实践能力**必须使用 `sk-sp-xxx` Key**，且**不可复用个人版/团队版的 `/chat/completions` 接口**——错误混用将导致 `404 Not Found` 或 `400 Bad Request`。

---

## 面向开发者的选型参考指南

| 您的问题 | 推荐方案 | 技术依据 |
|----------|----------|----------|
| “我刚学大模型，想调用 Qwen 画张图试试，怎么最快上手？” | ✅ 个人版 + 最佳实践（图像生成） | 个人版提供 `sk-sp-xxx` Key；图像生成接口简单（POST `multimodal-generation/generation`），无需复杂配置 |
| “我们 5 人小团队要做一个内部文档问答 Bot，要统计每人用了多少 Tokens” | ✅ 团队版（5 坐席） | 坐席机制天然支持成员级隔离与用量监控；管理员后台可导出 CSV 用量报表 |
| “我的 App 需要用户上传语音，实时转文字并总结重点——该用哪个方案？” | ✅ 最佳实践（ASR + `qwen4-max` 总结） | ASR 必须用 `multimodal-generation/generation` 接口；总结部分可用 `/chat/completions`，但需注意 `qwen4-max` 原生支持语音输入解析 |
| “我们已有百炼 `sk-xxx` Key，能否直接调用 Token Plan 的视频生成？” | ❌ 不可以 | 视频生成强制要求 `sk-sp-xxx` Key；`sk-xxx` 会返回 `401 Unauthorized` |
| “如何让我的 Claude Code Agent 自动调用万相画图？” | ✅ 个人版 + 最佳实践（Slash Command） | 在 `.claude/commands/draw.md` 中配置 `endpoint: https://token-plan.cn-beijing.maas.aliyuncs.com/api/v1/services/aigc/multimodal-generation/generation`，并声明 `auth: token_plan_api_key` |
| “客户要求我们提供 API 调用 SLA 和用量审计报告，是否支持？” | ✅ 团队版（高级/尊享档） | 团队版控制台提供「用量明细下载」、「坐席用量趋势图」、「异常调用告警」，满足企业级合规要求 |

**最后建议**：  
- **起步阶段**：优先选用个人版，用最小成本验证核心链路；  
- **规模化前夜**：在团队版上线前，用个人版完成多模态能力联调（如视频+语音流水线），再整体迁移至团队版坐席体系；  
- **永远检查 Key 类型与端点匹配性** —— `sk-sp-xxx` ≠ `sk-xxx`，`/chat/completions` ≠ `/systemone`，这是绝大多数 4xx 错误的根本原因。  

> 📌 文档更新日期：2024年10月  
> 🔍 实时价格、模型列表与地域支持，请始终以 [百炼控制台 > Token Plan 订阅页](https://bailian.console.aliyun.com/cn-beijing/subscription/token-plan) 为准。

## 被对比主题页

- [token plan personal](../guides/token-plan-personal.md)
- [token plan team edition](../guides/token-plan-team-edition.md)
- [token plan best practice](../guides/token-plan-best-practice.md)


