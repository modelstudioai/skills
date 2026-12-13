# Token 计划个人版与团队版对比

Token Plan（Token 计划）是阿里云百炼以 **Credits** 为统一计量单位的模型订阅服务，通过专属 API Key（`sk-sp-` 开头）在兼容 OpenAI / Anthropic 协议的编程工具与 Agent 客户端中使用。它分为**个人版**（按套餐档位订阅）与**团队版**（按坐席订阅）两条产品线，二者可同时持有、各自独立计费。

由于两版在**模型覆盖、凭证体系、额度结构、管理能力与单位成本**上存在实质差异，选错版本会直接导致 `403 AccessDenied.Unpurchased`、额度浪费或协作管理缺位。本页从开发者视角对两版做逐维度对比，给出选型判据与迁移注意事项。文中价格、额度与模型 ID 均以控制台订阅页与支持列表为最终依据。

---

## 一、核心差异速览

| 维度 | 个人版 | 团队版 |
| --- | --- | --- |
| 订阅单位 | 账号级套餐（Lite / Essential / Standard / Pro） | 坐席（席位），每席位绑定一名成员 |
| 定位 | 个人开发者交互式使用 | 多人团队统一采购与用量管控 |
| 模型广度 | 千问、万相、DeepSeek、智谱、HappyHorse/HappyWan | 在个人版基础上**额外覆盖月之暗面 Kimi、MiniMax** 等 |
| Harness 权益 | Standard / Pro 附赠（独立计量） | **不支持** |
| 成员管理 | 无 | 成员管理、角色权限、SSO / 钉钉接入 |
| 地域 | 文档未明确限制（CLI 示例为 `cn-beijing`），以控制台为准 | **仅华北2（北京）** |
| 单位 Credits 成本 | 较低 | 较高（约为个人版的 3 倍量级） |

---

## 二、关键维度对比表

| 对比维度 | 个人版 | 团队版 |
| --- | --- | --- |
| **输入格式（请求协议）** | OpenAI 兼容 / Anthropic 兼容请求体；模型内置工具经 **Responses API** 触发 | 同左，协议层完全一致 |
| **输出格式** | OpenAI / Anthropic 兼容 JSON 或 SSE 流式响应；Responses API 返回工具调用事件；多模态异步任务完成后统一结算 | 同左 |
| **多模态输入输出** | 图像 / 视频 / 语音走**独立接口**，不能用文本模型 Base URL 直调，需借助工具的 Skill、Slash Command 或 Agent 扩展 | 同左 |
| **API Key 格式** | `sk-sp-xxx`（Token Plan 专属）；Harness 另用百炼通用 `sk-xxx` | `sk-sp-xxx`，**每席位一个 Key，不可多人共享** |
| **API 端点（模型调用）** | Token Plan 专属 Base URL（控制台订阅页获取，**切勿沿用 `dashscope.aliyuncs.com`**） | 同左，管理员随 Key 一并分发 Base URL |
| **API 端点（工具调用）** | Harness MCP：`dashscope.aliyuncs.com`，HTTP Streamable，`Authorization: Bearer ${DASHSCOPE_API_KEY}` | 无 Harness 通道；仅模型内置工具走 Credits |
| **支持模型** | 千问（`auto`、`qwen4-max`、`qwen3.8-max` 等）、万相、DeepSeek、智谱、HappyHorse/HappyWan、`decision-model` | 上述系列 + **月之暗面 `kimi-k3.1-pro` / `kimi-k2.7-code` 等、`MiniMax-M2.5`**，图像另含 `qwen-image-2.0` 系列 |
| **模型内置工具** | `web_search`、`web_search_image`、`image_search`、`web_extractor`、`code_interpreter`（Credits 抵扣） | 完全相同 |
| **Harness 权益** | Standard / Pro：每月免费额度 + 后付费 88 折，独立计量 | 不支持 |
| **计费方式** | 订阅制 Credits，用尽阻断，不转按量 | 同左 |
| **额度补充** | 用量包 ¥100/个，20,000 Credits，最多同时持有 5 个 | 共享用量包 ¥5,000/个，625,000 Credits，**可跨坐席共享** |
| **额度共享** | 单账号自用 | 坐席额度**不跨坐席共享**，仅共享用量包可跨坐席 |
| **并发能力** | 按档位限制并发 Agent：1–2 / 2–3 / 3–4 / 6–8 个 | 按席位横向扩展，单席位并发上限文档未给出，以控制台为准 |
| **账号要求** | 个人阿里云账号 | 主账号或 RAM 账号均可订阅，RAM 需主账号授权 |
| **管理能力** | 无 | 所有者 / 管理员 / 成员三级角色，可设成员共享用量包上限 |
| **身份接入** | 无 | 手动添加成员、SAML 2.0 SSO、钉钉登录 |
| **用量可见性** | 账号自查 | 成员**看不到**坐席额度与共享包余量，需向管理员确认 |
| **典型场景** | 个人 AI 编程、独立 Agent 开发、多模态创作 | 团队统一采购、成本分摊、企业身份治理 |

---

## 三、套餐与价格对比

### 个人版档位

| 项目 | Lite | Essential | Standard | Pro |
| --- | --- | --- | --- | --- |
| 定价（元/月） | 39（新用户限时 19.5） | 79（新用户限时 39.5） | 139 | 312 |
| 每月 Credits | 20,000 | 45,000 | 80,000 | 200,000 |
| 并发 Agent | 1–2 | 2–3 | 3–4 | 6–8 |
| Harness 权益 | 无 | 文档冲突，见第六节 | 有 | 有 |

### 团队版坐席

| 坐席类型 | 价格（元/坐席/月） | 月度 Credits | 适用强度 |
| --- | --- | --- | --- |
| 标准坐席 | 150 | 25,000 | 轻度 AI 辅助 |
| 高级坐席 | 550 | 100,000 | 日常高频编程/办公 |
| 尊享坐席 | 1,298 | 250,000 | 重度依赖 AI 的核心开发者 |

### 单位成本折算（目录价，仅供量级参考）

| 方案 | 元 / 1,000 Credits |
| --- | --- |
| 个人版 Pro | ≈ 1.56 |
| 个人版 Standard | ≈ 1.74 |
| 个人版 Essential | ≈ 1.76 |
| 个人版 Lite | ≈ 1.95 |
| 个人版用量包 | 5.00 |
| 团队版尊享坐席 | ≈ 5.19 |
| 团队版高级坐席 | 5.50 |
| 团队版标准坐席 | 6.00 |
| 团队版共享用量包 | 8.00 |

> **说明**：该折算仅反映「买 Credits 的单价」，不代表同等任务的实际花费——Credits 消耗由模型单价、上下文长度、思考模式、工具调用次数与缓存命中率共同决定，两版可用模型集合不同，实际成本请以控制台用量明细回测。团队版溢价对应的是席位隔离、成员治理与企业身份接入能力。

---

## 四、额度与计费规则（共性与差异）

### 共性规则

- **抵扣顺序**：当期套餐/坐席额度 → 用量包（团队版为共享用量包，多包时优先抵扣最近到期的）→ **全部用尽即阻断调用，不自动转按量计费**。
- **重置周期**：按**订阅月**而非自然月重置为满额，未用完额度不结转；续费只延长有效期，不增加当期额度。
- **与按量体系隔离**：免费额度、资源包、节省计划、账户余额均不参与 Token Plan 抵扣。
- **升级折算**（不重置周期、已用 Credits 不清零）：

```text
升级后当期总额度 = 升级前实际有效额度 + 当期新增额度
当期新增额度   = 剩余秒数 ÷ 2,592,000 × (新档月额度 − 旧档月额度)   # 向上取整
升级补差金额   = (新档价格 − 旧档价格) × 剩余秒数 ÷ 2,592,000
```

- **Key 生命周期**：Key 仅生成时完整显示一次；重置后旧 Key 立即失效。续费、到期重购、退订坐席后重购**不改变已分配坐席的 Key**。

### 差异点

| 规则 | 个人版 | 团队版 |
| --- | --- | --- |
| 用量包持有上限 | 最多 5 个，且须先有有效套餐 | 文档未给出上限；管理员可按成员设消费上限 |
| 用量包作用范围 | 仅本账号模型 Credits，**不能抵扣 Harness 费用** | 跨坐席共享，坐席超额后自动抵扣 |
| 夜间折扣 | 22:00–次日 08:00：`qwen3.8-max`、`qwen3.8-flash` 4 折；DeepSeek 指定型号 5 折 | 22:00–次日 08:00：DeepSeek 指定型号 5 折（运营活动，可能调整） |
| Harness 抵扣顺序 | 服务自身免费额度 → Harness 权益额度 → 目录价 88 折按量 | 不适用 |

> **成本建模提示**：夜间折扣属运营活动，**不要在成本模型中硬编码折扣系数**，以控制台或阿里云通知为准。

---

## 五、适用场景建议

### 优先选择个人版

1. **独立开发者 / 自由职业者**：单人使用 Claude Code、Codex、Qwen Code、Qoder、Trae 等工具，追求最低单位 Credits 成本。
2. **需要 AgentStudio 工具链**：依赖联网搜索增强版、网页解析、垂类搜索、图像/视频生成、RAG 知识库、Memory、Managed Agent 等 Harness 能力——**团队版完全不支持**，只能走个人版 Standard / Pro。
3. **多 Agent 并行实验**：Pro 档支持 6–8 个并发 Agent，适合做 Agent 编排与压测。
4. **预算敏感的试用期**：Lite / Essential 新用户限时半价（有效期至 2027-01-01 00:00:00 UTC+8，要求同一用户下全部账号均未购买过个人版）。

### 优先选择团队版

1. **多人协作且需成本归属**：按人分席位，额度天然隔离，避免「一人跑批把全组额度烧光」。
2. **需要企业身份治理**：已有 IdP（SAML 2.0 / 阿里云 IDaaS EIAM）或钉钉组织，要求成员自助登录、自管 Key、离职即回收席位。
3. **依赖 Kimi / MiniMax 模型**：如 `kimi-k2.7-code`、`MiniMax-M2.5` 属于团队版覆盖范围，个人版调用会返回 `403 AccessDenied.Unpurchased`。
4. **用量波动大的团队**：共享用量包（625,000 Credits）可跨坐席兜底，管理员按成员设上限，比给每人升档更经济。
5. **RAM 账号体系下的企业采购**：主账号授权后由 RAM 账号订阅与运维。

### 混合持有

两版可同时持有、独立计费。典型组合：**团队版覆盖成员日常编程 + 个人版 Standard/Pro 承载 Harness 工具链与多模态流水线**。注意两套 Key 与 Base URL 必须严格分离，不可互换。

---

## 六、面向开发者的技术选型参考

### 1. 决策路径

```text
是否需要 Harness / AgentStudio 工具？
  ├─ 是 → 个人版 Standard 或 Pro（团队版无此权益）
  └─ 否 → 是否需要多人席位隔离 / SSO / 用量管控？
            ├─ 是 → 团队版（按强度选标准/高级/尊享坐席）
            └─ 否 → 是否必须调用 Kimi / MiniMax？
                      ├─ 是 → 团队版（哪怕只买 1 个坐席）
                      └─ 否 → 个人版（按并发 Agent 数与月消耗选档）
```

### 2. 接入配置对照

| 配置项 | 个人版 | 团队版 |
| --- | --- | --- |
| 模型 Key | `sk-sp-`（账号自取） | `sk-sp-`（管理员分配席位后系统生成并分发） |
| 模型 Base URL | 控制台订阅页获取 | 管理员随 Key 分发 |
| Harness Key / 域名 | `sk-` + `dashscope.aliyuncs.com` | 无 |
| CLI 快速配置 | 支持 | 支持（成员侧配置方式一致） |

```bash
curl -fsSL https://bailian.aliyun.com/cli/install.sh | bash
export TOKEN_PLAN_API_KEY="sk-sp-xxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxx"
bl config agent --agent claude-code --region cn-beijing --api-key $TOKEN_PLAN_API_KEY --model auto
```

### 3. 参数与兼容性注意事项（两版通用）

- `auto` 为智能路由模型，**不支持** `tool_choice`、`thinking_budget`（OpenAI 兼容）、`thinking.budget_tokens`（Anthropic 兼容）。需要显式控制工具选择或思考预算时，必须固定到具体模型 ID。
- `qwen4-max` **不能同时设置** `reasoning_effort` 与 `thinking_budget`；`thinking_budget` 取值 1–262144。
- `reasoning_effort` 映射示例（`qwen4-max`）：`minimal`/`low` → `low`，`medium`/`high` → `high`，`xhigh`/`max` → `xhigh`，`none` 关闭思考。
- `qwen4-max-preview` 已下线：原 ID 仍可调用但自动路由至 `qwen4-max`，**预览期折扣失效**，按 `qwen4-max` 计价。两版都应在配置中直接改为 `qwen4-max`。
- 个人版 `decision-model-preview` 标注「限时免费」但已列入即将下线公告，新项目直接使用 `decision-model`（消耗 Credits）。
- **模型内置工具 ≠ Harness 工具**：`web_search`（Credits）与 Harness「联网搜索增强版」（独立权益额度）是两套计量体系，名称相近但不可混淆。

### 4. 迁移与工程化建议

| 事项 | 建议 |
| --- | --- |
| 个人版 → 团队版 | 模型 ID 需重新校验（Harness 相关调用无法平移）；Key 全部替换；Base URL 由管理员统一分发 |
| 团队版 → 个人版 | 先排查是否使用 Kimi / MiniMax，否则会 403；单人成本可显著下降但失去治理能力 |
| Key 管理 | Key 仅显示一次，纳入密钥管理系统；重置需同步更新所有设备与 CI 环境 |
| 额度告警 | 团队版成员侧看不到余量，建议由管理员定期导出用量并在团队内同步，避免突发阻断 |
| 阻断兜底 | 额度用尽不会自动转按量，生产链路需实现失败重试与降级提示，不要假设「超了会自动扣费」 |
| 多模态调用 | 图像/视频/语音走独立接口，异步任务完成后统一结算，需按任务 ID 轮询而非同步等待 |

### 5. 已知文档冲突与待确认项

| 项目 | 说明 |
| --- | --- |
| Essential 是否含 Harness | 个人版档位表将「赠送 Harness 权益」列在 Essential，而 Harness 权益文档明确「Lite 与 Essential 不包含」。**以 Harness 权益文档及控制台订阅页为准，购买前务必确认** |
| Token Plan Base URL | 原始文档未给出具体域名，必须从控制台订阅页或工具接入指南获取 |
| 个人版地域限制 | 团队版明确仅华北2（北京），个人版未明确，以控制台为准 |
| 模型 ID 版本号 | 原始文档存在 `qwen3.6-plus` / `qwen3.8-max` / `qwen4-max` 等混用，示例仅说明计费与参数逻辑，实际以控制台支持列表为准 |
| 额度与价格调整 | 2026-11-09 20:00:00（UTC+8）起个人版四档额度上调，Pro 目录价与折扣价下调；存量订阅当期按新额度补齐、已用额度不变，Pro 新价格下一周期生效 |
| 团队版单席位并发 | 文档未给出上限，需向控制台或商务确认 |

---

## 七、一句话结论

- **一个人用、要 Harness、要最低单价** → 个人版（Standard / Pro 优先）。
- **多人用、要席位隔离与企业身份、要 Kimi/MiniMax** → 团队版（按强度选坐席 + 共享用量包兜底）。
- **两类需求同时存在** → 两版并行持有，严格区分 Key 与 Base URL，各自独立核算。

相关文档：Token 计划个人版、Token 计划团队版、Token Plan 概览与常见问题、个人版订阅与权益、Harness 权益、团队版订阅与权益、用量与额度。

## 被对比主题页

- [token plan personal](../guides/token-plan-personal.md)
- [token plan team edition](../guides/token-plan-team-edition.md)
- [token plan guide](../guides/token-plan-guide.md)


