# Token 计量与计费

Token 是百炼平台衡量模型输入与输出文本量的基本单位，也是模型调用、模型训练等大多数计费形态的计量基础：平台按输入 Token 与输出 Token 分别统计用量，再乘以对应模型、地域、推理形态的单价结算。理解 Token 的统计口径、单价规则与用量查询方式，是开发者做成本估算、上下文优化和账单对账的前提。

## 计量口径

- **输入与输出分别计价**，输出单价通常高于输入单价；开启思考模式时，**思维链 Token 计入输出**，成本显著高于非思考模式。
- 单位换算：`K = 1,000`，`M = 1,000,000`。价格表有的按「元/百万 Token」报价，有的按「元/千 Token」报价，估算时先统一口径。
- 接口返回的用量结构（如全妙轻应用 `2024-08-01` 的 `ModelUsage`）包含三个字段：

| 字段 | 类型 | 含义 |
| --- | --- | --- |
| `inputTokens` | long | 输入 Token 数 |
| `outputTokens` | long | 输出 Token 数 |
| `totalTokens` | long | 总 Token 数（= 输入 + 输出） |

  用 `long` / `int64` 接收，避免长上下文场景下 32 位整型截断；调用失败或被安全拦截时字段可能缺省，需按 0 兜底。流式调用以**最终事件**中的用量为准，不要累加中间增量。

- **并非所有能力都按 Token 计量**：图像按张数、视频/语音按秒或时长、部分能力按字数或调用次数；Agent 运行时按小时、沙箱按 GiB·小时、知识库按 RCU·小时。Token 费与这些费用**独立结算**。
- 用量数据仅作统计参考，**最终计费以费用中心账单为准**（缓存命中、Batch 折扣等会造成差异）。

## 在不同场景中的使用

### 模型调用（按量后付费）

默认形态，按输入/输出 Token 结算，需注意四条规则：

- **阶梯计费**按**单次请求的输入 Token 总量**决定档位，命中档位后该请求的**全部 Token**按该档单价结算——不是分段累加。
- **Batch 调用**输入/输出单价均为实时推理的 **50%**。
- **上下文缓存**只折扣输入 Token：显式缓存创建约按标准输入 **125%**、命中约 **10%**；隐式缓存在支持的模型上自动生效、无法关闭。**Batch 与缓存折扣不能同时生效**。
- 同一 Model ID 在不同**地域**与**服务部署范围**（全球 / 美国 / 国际 / 弗吉尼亚）单价不同；价格表为原价，活动折扣以控制台与账单为准。
- **Prime 模式**（如 `glm-5.3-prime`）只换 `model` 参数，仍按 Token 计费，单价与标准 API 形态一致但更高。

### 模型训练

按**训练 Token 总量**后付费，最小计费单位 1 token：

- 文本生成：`(训练数据 Token + 混合训练数据 Token) × 循环次数 × 训练单价`。
- 千问图像：`n_epochs × N × (max_pixels / 1024) × GPU系数`，`batch_size` 不参与计费，实际以微调任务查询接口的 `usage` 字段为准。
- 万相图像：`≈ max_steps × L_step`；万相视频：`Σ(视频计费时长) × max_pixels/1024 × n_epochs`。
- 训练产出的模型**必须先部署**才能调用，部署单独计费。

### 容量型计费（吞吐预留 / 独占部署）

从「按用量」切换为「按容量 × 时长」，**预留额度内不再单独收 Token 费**：

- 单位 `1 kTPM = 1,000 Tokens/分钟`，输入输出分别报价、直接相乘。
- 容量扣减不是 1:1：缓存命中部分乘**缓存折算系数**，长输入按**阶梯系数**折算后扣减购买额度，且**只影响输入 kTPM**。例如 `qwen3.7-flash-2026-07-15` 阶梯为 (0,32K] 1x、(32K,256K] 3x、(256K,1M] 6x，缓存系数 0.2。
- **创建成功即计费**，与是否调用无关；按天购买按自然日计算（当天 11:47 买 1 天，次日 00:00 到期）。
- 独占算力 DTU 按 TPM × 时长、MU 按模型单元数 × 时长；Token 按量部署则仍按 Token 用量计费，不使用不计费。

### Agent 与应用

编排框架本身大多不收费，Token 费只是费用构成之一：

- **Managed Agents**：会话运行时（0.5 元/小时）+ 模型 Token 费 + 工具/MCP 调用费 + 沙箱持久化，四项独立结算；赠送的 10 小时额度**仅抵扣运行时费**，不抵扣 Token 费。
- **Flow Agent**：智能体应用按模型 Token + 知识库 + MCP 计费；智能模式选 AUTO 按**统一刊例价**计费，与实际路由到的模型无关；工作流按**实际执行路径上的计费节点**求和。分享链接产生的费用由**应用创建者 UID** 承担。
- **RAG 知识库**：规格费与模型调用费分离，入库向量化按**新增内容 Token** 计费（删除文件不计费），Metadata 抽取按 `qwen3.8-flash` 单价计费。
- **全妙轻应用**：文本类 Agent 按千 tokens 输入/输出分别计价；同名模型跨 Agent 单价可能不同（如 DeepSeek-R1 在文案类为 0.002/0.008，在视频智能拆条为 0.004/0.016），须以对应 Agent 文档为准。

### Token Plan（订阅制）

以 **Credits** 作为统一计量单位，而非直接按 Token 结算。模型内置工具（联网搜索、网页抓取、代码解释器等）在 Responses API 中自动触发并**消耗 Credits**；附赠的 Harness 权益使用通用 `sk-` Key，**独立计量、不占用 Credits**，也不参与套餐抵扣顺序。

## 关键参数与配置

### 影响 Token 用量的请求参数

| 参数 | 作用 | 约束 |
| --- | --- | --- |
| `enable_thinking` | 开关思考模式，直接影响输出 Token 量 | 思考模式下输出成本明显更高 |
| `thinking_budget` | 思考长度上限，1–262144 | `auto` 模型不支持；qwen4-max 不能与 `reasoning_effort` 同时设置 |
| `reasoning_effort` | 推理力度（`none`/`low`/`medium`/`high`/`xhigh` 等） | 映射规则随模型而异 |
| `model` | 指定具体模型 ID / Prime ID / 预留专属 code / `auto` | 决定单价与计费形态 |

控成本的第一优先级是**压缩输入**（裁剪历史、精简 Prompt）与**限制思考长度**，其次才是选择更便宜的模型或 Batch。

### 免费额度与抵扣

| 项目 | 取值 |
| --- | --- |
| 地域 | 仅华北2（北京） |
| 有效期 | 90 天（开通/模型发布/申请通过取较晚者起算） |
| 单模型额度 | 通常 100 万 Token，**输入输出共用同一总额度** |
| 共享范围 | 主账号与 RAM 子账号共享；不同模型、不同快照版本独立 |
| 生效延迟 | 通常 2 小时内；控制台余量分钟级更新，需手动刷新 |

- 扣费顺序一般为 **免费额度 > 资源包 > 按量付费**；同类资源包优先抵扣先到期者。
- 各服务的免费额度**只抵扣其指定计费项**，不能跨计费项通用。
- 节省计划按月承诺金额抵扣：A 类（千问、向量、排序等）最高 6.8 折、B 类（图像/语音/视频）最高 5.3 折、C 类（DeepSeek、Kimi、GLM 等阿里直供版本）**可抵扣但无折扣，1:1 消耗**；额度按动态月分配，周期结束清零。

## 用量查询与对账

| 手段 | 适用场景 | 要点 |
| --- | --- | --- |
| 响应中的用量字段（如 `ModelUsage`） | 单次调用成本核算、上下文增长监控 | 不含模型名与金额，需自行按模型维度记录 |
| Managed Agents Usage API（`POST /usage/summary`、`/usage/trend`） | 按 workspace / agent / session 统计 Token、工具调用与运行时长 | 时间为带时区秒级 RFC 3339；`session` 维度仅汇总接口支持，返回生命周期累计值 |
| 账单 API（`GetBillingOverview` / `GetBillingTrend`） | 成本看板、多维分摊 | `groupBy` 必须且只能一个元素；常用维度 `MAAS_TYPE`（`inference`/`training`/`model_units`/`capacity_reserved`）、`BASE_MODEL`、`API_KEY_ID`、`WORKSPACE_ID` |
| 控制台「模型用量 / 免费额度」 | 查看计费用量与余量 | Token 用量与费用约延迟 10 分钟；仅统计按 Token 后付费的调用，不含训练与吞吐单元 |
| 模型监控 / 告警 | Token 突增预警 | **监控数据不作为计费依据**；推荐配置「模型调用总 Token 消耗突增」预置模板 |

## 常见坑点

1. **阶梯不是分段累加**：一次请求输入略微越过档位边界，整次请求全部 Token 都按更高档单价结算。
2. **折扣不可叠加**：Batch 与上下文缓存互斥；免费额度不能跨计费项使用。
3. **容量型计费与调用无关**：吞吐预留创建即计费，且默认开启到期自动续费，闲置需主动释放。
4. **Token 便宜不等于总费用低**：Agent 场景还需叠加运行时、工具调用、沙箱与知识库规格费。
5. **单价随上下文而变**：地域、服务部署范围、Agent 类型、快照版本都会影响单价，估算前先确认对应文档与控制台价格。

## 关联主题页

- [test 1](../guides/test-1.md)
- [agent billing](../guides/agent-billing.md)
- [token plan guide](../guides/token-plan-guide.md)
- [billing api](../api/billing-api.md)
- [managed agents api usage api](../api/managed-agents-api-usage-api.md)
- [model monitoring](../guides/model-monitoring.md)
- [model high speed inference](../guides/model-high-speed-inference.md)
- [agent development light application billing document](../guides/agent-development-light-application-billing-document.md)
- [agent development api quanmiaolightapp 2024 08 01 struct dir](../guides/agent-development-api-quanmiaolightapp-2024-08-01-struct-dir.md)


