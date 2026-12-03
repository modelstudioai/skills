# 模型部署与推理方案对比

为帮助开发者在百炼平台上高效选型，本文档系统对比平台提供的四类核心模型部署与推理方案：**Prime 模式**、**吞吐预留（TPM 预留）**、**独占吞吐（DTU）**、**批量推理**。对比聚焦于实际工程落地的关键技术维度，涵盖协议兼容性、资源隔离性、计费逻辑、模型支持范围及运维复杂度等，旨在支撑 SLO 敏感型服务、成本敏感型批处理、安全合规型生产环境等差异化场景的技术决策。

> ⚠️ 注意：本文档不涵盖模型训练（SFT/DPO/RL/OPD）与模型微调（Fine-tuning）流程，亦不覆盖 `model production` 中的「模型部署（Deployments）」这一独立服务形态（其本质是托管式 API 服务，需显式创建 deployment 实例）。本对比仅针对**已发布模型的在线/离线推理能力接入方式**。

## 方案关键维度对比

| 维度 | Prime 模式 | 吞吐预留（TPM 预留） | 独占吞吐（DTU） | 批量推理 |
|------|------------|------------------------|------------------|-----------|
| **输入格式** | 标准 OpenAI Chat 兼容请求体（JSON），支持流式（`stream: true`）；需传入专用 `model` ID（如 `glm-5.3-prime`） | 同上；但必须使用 OpenAI 或 Anthropic 协议（**Responses 协议不生效**）；`model` 为控制台生成的专属 code（如 `ptu-fast-xxxx`） | 同上；`model` 为 DTU 专属 ID（如 `qwen3.8-flash-dtu`）；支持长上下文（≤1M tokens）与前缀缓存 | JSONL 文件（UTF-8 编码），每行一个对象，含 `custom_id`、`method="POST"`、`url="/v1/chat/completions"`、`body`（标准请求体） |
| **输出格式** | 标准 OpenAI 响应结构；流式响应中 `delta.reasoning_content` 与 `delta.content` 分离返回；含 `service_tier=null`（未命中预留）或 `ptu_fast`（命中高速预留） | 同上；关键响应字段新增 `provisioned_tokens`（消耗预留 token 数）、`cached_tokens`（缓存命中 token 数） | 同上；响应中 `service_tier=dtu`，`provisioned_tokens` 按实际输入/输出 TPM × 秒折算 | 异步生成 ZIP 包，内含 `results.jsonl`（每行对应一个 `custom_id` 的结果）与 `failed_requests.jsonl`；**不返回 `reasoning_content` 字段** |
| **支持模型** | 限定 Prime 专用 model ID：<br>• 文本：`glm-5.2-fast-preview`、`glm-5.3-prime`、`kimi-k3.1-pro-prime`<br>• 视频：`wan3.0-video-prime`<br>• 不支持 `qwen4-max` 等大模型 Prime 变体 | 覆盖广：Qwen、GLM、DeepSeek、Kimi 系列主流模型；但地域限制明显：<br>• 华北2（北京）：`Qwen4-Max` 仅支持标准模式，`GLM-5.3` 无高速模式（但 `glm-5.3-prime` 属 Prime 路径，非预留路径）<br>• 部分模型需开通权限 | 新模型优先支持：`qwen3.8-flash`、`qwen3.7-plus-2026-05-26` 等 Fast 规格；物理 GPU 隔离，模型兼容性由 DTU 实例规格决定 | 主流文本/多模态模型：<br>`qwen4-max`、`qwen3.8-max`、`qwen3.7-plus`、`glm-5.2` 等；**不支持视频生成模型** |
| **API 端点** | 必须使用兼容模式域名：<br>`https://{workspace_id}.{region}.maas.aliyuncs.com/compatible-mode/v1` | 支持 `maas.aliyuncs.com`（推荐）或 `dashscope.aliyuncs.com`；但 Responses 协议调用**不消耗预留容量** | 必须使用 `maas.aliyuncs.com` 域名；不兼容 `dashscope.aliyuncs.com` | 通过 `/v1/batch/jobs` 提交任务；结果下载地址由响应 `output_file_url` 返回；全程异步 |
| **计费方式** | • 文本模型：按 **输出 token 数** 计费（与标准 API 分开核算）<br>• 视频模型：按 **生成视频秒数** 计费<br>• 无预留费用，纯按量 | • 预付费：按购买的 kTPM × 小时计费（创建即扣全款）<br>• 实际消耗按 `provisioned_tokens` 折算（长输入阶梯放大 + 前缀缓存折扣）<br>• 未消耗完不退费 | • 按 **输入 TPM × 输出 TPM × 实际运行秒数** 计费（DTU 物理资源占用）<br>• 支持弹性伸缩，但最小计费粒度为 60 秒 | • 成本约为实时推理的 **50%**<br>• 按实际完成的请求数与 token 消耗计费（不含失败请求）<br>• 无预留成本 |
| **典型场景** | • 对首字延迟（Time to First Token）极度敏感的交互式应用（如智能客服、实时翻译）<br>• 需快速验证 Prime 加速效果的 PoC | • 有明确 SLO 要求的线上服务（如金融风控、电商搜索排序）<br>• 流量存在明显波峰波谷，需保障高峰期稳定吞吐 | • 数据强隔离需求（如政务、医疗、金融核心系统）<br>• 极致性能要求（P99 延迟 < 200ms，TPS > 500）<br>• 新模型灰度上线验证 | • 模型评测（A/B Test、胜率评估）<br>• 大规模数据标注/清洗<br>• 离线报告生成、知识库批量构建 |

## 各方案适用场景建议

| 场景特征 | 推荐方案 | 关键理由 |
|----------|----------|----------|
| **低延迟交互型应用**（如聊天机器人、代码补全、实时语音转写） | ✅ Prime 模式 | 首字延迟降低 30%~50%，无需预购资源，开箱即用；专用 model ID 切换成本极低，适合快速迭代验证。 |
| **高稳定性生产服务**（如企业级 API 服务、SaaS 平台后端） | ✅ 吞吐预留（TPM 预留） | 提供容量保障 SLA，避免公共池限流抖动；支持标准+高速双模式，可灵活应对流量突增；成本可控（预付费封顶）。 |
| **强合规与极致性能场景**（如涉密业务、高频交易辅助决策） | ✅ 独占吞吐（DTU） | 物理 GPU 隔离，满足等保三级/金融信创要求；TPM 按秒精确计量，无共享资源争抢；新模型首发支持，技术前瞻性最强。 |
| **非实时、大批量、成本敏感任务**（如日志分析、历史数据打标、评测集生成） | ✅ 批量推理 | 单次处理万级请求，成本直降 50%；自动重试与失败隔离机制完善；结果文件结构化，便于下游 ETL 集成。 |
| **需定制化模型行为**（如领域知识注入、指令对齐、幻觉抑制） | ❌ 以上均不直接支持 → 应先走 **模型训练（SFT/DPO/RL）** 或 **模型调优（Fine-tuning）**，再将产出模型接入上述任一推理方案 | 所有高速推理方案均作用于**已发布模型**；定制化能力必须前置在训练/调优阶段完成。 |
| **需要自动扩缩容与灰度发布能力** | ❌ 以上均不直接提供 → 应使用 **[model production](../api/model-production.md) 中的 Deployments 服务** | Deployments 是独立的托管服务形态，提供版本管理、AB 测试、最小副本控制等 PaaS 能力，与高速推理属正交能力栈。 |

## 技术选型参考指南（面向开发者）

作为开发者，在进行技术选型时，请按以下顺序决策：

1. **明确业务 SLA 要求**  
   - 若 P99 延迟 ≤ 300ms 且 TPS ≥ 100 → 优先评估 **Prime 模式** 或 **DTU**；  
   - 若需 99.95% 可用性保障 → 必须选择 **吞吐预留** 或 **DTU**（Prime 为共享资源，无 SLA）；  
   - 若允许分钟级延迟 → **批量推理** 是最优解。

2. **核查模型兼容性**  
   - 查阅 [模型支持列表](../../raw/model-user-guide/model-high-speed-inference/supported-models.md) 确认目标模型是否提供对应变体（如 `*-prime`、`*-dtu`）；  
   - 注意地域限制：`GLM-5.3` 在华北2 无预留高速模式，但 `glm-5.3-prime` 可用；`Qwen4-Max` 批量推理可用，但 Prime 不可用。

3. **评估成本结构**  
   - 短期实验/小流量 → 选 **Prime**（零预付，按量）；  
   - 中长期稳定服务 → 选 **吞吐预留**（预付费更优，尤其月均用量 > 500k TPM）；  
   - 超高并发/强隔离 → 选 **DTU**（虽单价高，但避免排队等待，综合 TCO 更低）；  
   - 批处理量 > 10k 请求/天 → **批量推理** 成本优势显著。

4. **检查协议与集成约束**  
   - 使用 DashScope SDK？→ **Prime** 和 **吞吐预留** 兼容；**DTU** 和 **批量推理** 需确认 SDK 版本（v4.0+）；  
   - 现有系统用 Responses 协议？→ **必须切换至 Chat/Anthropic 协议** 才能使用吞吐预留；  
   - 需要流式响应？→ **Prime**、**吞吐预留**、**DTU** 均支持；**批量推理不支持流式**。

5. **验证运维能力**  
   - 无专职 SRE 团队？→ 避免 DTU（需自行监控 GPU 利用率、OOM 风险）；  
   - 需要细粒度容量诊断？→ 吞吐预留的 `provisioned_tokens` / `cached_tokens` 字段提供精准归因；  
   - 需要异步任务追踪？→ 批量推理提供 job ID 与状态轮询接口，符合 DevOps 自动化习惯。

> 💡 **最佳实践提示**：  
> - 生产环境建议采用 **吞吐预留 + Prime model ID** 组合：既享受容量保障，又获得额外 1.5x TPS 提升；  
> - 新模型上线初期，可用 **DTU** 快速压测极限性能，再根据实测数据降配至吞吐预留；  
> - 所有方案均支持与百炼 **智能路由（auto-model-xxxx）** 集成，实现多模型/多策略的统一入口调度。

## 被对比主题页

- [model high speed inference](../guides/model-high-speed-inference.md)
- [model production](../api/model-production.md)
- [model training](../guides/model-training.md)


