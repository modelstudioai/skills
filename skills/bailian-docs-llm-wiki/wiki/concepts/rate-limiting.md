# 限流与配额（QPM/TPM）

限流是百炼平台对单位时间内调用量的约束，常用口径为 **QPM/RPM**（每分钟请求数）与 **TPM**（每分钟 token 数）；配额则是账号或业务空间可用的额度上限（速率额度、容量额度，以及文档数等资源上限）。二者共同决定「能不能调、能调多快、能调多少」，作用域通常为**账号级 + [业务空间（Workspace）](workspace.md)级 + 单模型**三层叠加。

## 计量口径

| 口径 | 含义 | 典型出现位置 |
| --- | --- | --- |
| QPM / RPM | 每分钟请求数 | 模型限流、应用限流；独占部署文档中表述为 RPM |
| TPM | 每分钟 token 数，通常区分输入/输出 | 模型限流、吞吐预留、DTU 计量 |
| kTPM | 1 kTPM = 1,000 tokens/分钟 | 吞吐预留容量购买单位 |
| TPS | 每秒输出 token 数（速度指标，非额度） | Prime 模式、高速模式的加速倍率 |

- 账号级限额是总闸门，业务空间级限额用于在多业务/多团队之间切分总额度；两者可通过管控 API 分别查询。
- 单次调用的 token 消耗可从响应 `usage` 中读取（应用调用为 `usage.models[].input_tokens` / `output_tokens`），是自建 TPM 监控与预算核算的数据来源。

## 在不同场景中如何使用

### 1. 标准模型调用

共享公共资源池，按模型的默认 QPM/TPM 受限。接入域名会影响承载能力：业务空间专属域名 `{WorkspaceId}.{region}.maas.aliyuncs.com` 并发承载更高、请求超时 3600 秒；DashScope 域名（`dashscope.aliyuncs.com`）超时仅 600 秒且自 2026 年 9 月 30 日起不再支持新特性，试用域名不提供 SLA。高并发生产流量应优先使用业务空间专属域名。

### 2. 应用调用（智能体 / 工作流）

两类应用共用 `POST /api/v1/apps/{APP_ID}/completion`，但**限流口径不同**：应用调用既受应用侧限流约束，也会因其内部编排的模型节点消耗底层模型的 QPM/TPM。一次应用调用可能触发多个模型请求（见 `usage.models[]`），做容量规划时不能按「1 次应用请求 = 1 次模型请求」估算。具体阈值参见应用调用文档中的「应用限流」子主题。

### 3. 知识检索与问答（RAG）

`POST /api/v1/indices/knowledge/search` 与 `POST /api/v2/apps/knowledge/chat` 同样受限流与缓存策略约束，且以业务空间专属域名为 Base URL。检索/问答策略在服务实例（`agent_id`）侧配置，调用方无法通过请求参数绕过服务端配额；高频检索场景建议结合缓存与批量合并请求。

### 4. 高速推理与容量保障

当公共限流成为瓶颈时，用「买容量」替代「抢公池」：

| 方案 | 与限流的关系 | 计费 |
| --- | --- | --- |
| Prime 模式 | 仅提速（TPS 为标准 API 的 1.5~2 倍），仍走共享池 | 按 token |
| 吞吐预留·标准模式 | 锁定专属 TPM 容量，速度与标准 API 相同 | TPM 额度 × 时长，预留内不再收 token 费 |
| 吞吐预留·高速模式 | 专属 TPM 容量 + TPS 提升 1.5~2 倍 | 同上，单价更高 |
| 独占算力 DTU / MU | 独占 GPU，**不主动设置 RPM/TPM 上限**；DTU 按输入/输出 TPM 计量 | TPM × 时长 / 模型单元数 × 时长 |
| Token 按量部署 | 平台预置吞吐，不可调 | 按 token，不使用不计费 |
| 批量推理 | 异步离线，共享公池 | 实时推理的 50% |

要点：吞吐预留创建后生成**专属模型 code**，调用时把 `model` 换成该 code 即走预留容量；一个预留对应一个 code，追加容量（含叠加容量包）共用同一 code。DTU 规格分 Efficient / Standard / Fast，基准 TPM 差异显著（如 `qwen3.8-27b`：Efficient 输入 268,000 TPM，Fast 输入 1,172,000 TPM）。

### 5. 配额治理（管控 API）

模型管理 API 以业务空间为作用域，支持查询与变更限流，适合自建控制台、多空间配额分配和自动化运维：

| 能力 | 方法与路径 |
| --- | --- |
| 查询模型限额（账号级 + 业务空间级） | `GET /api/v1/models/limits` |
| 更新模型限流（合并覆盖 / 删除指定模型限流） | `POST /api/v1/models/limits` |

> 目录页称「查询模型限流」，接口详情页标题为[查询模型限额](../../raw/model-api-reference/model-management/list-quotas.md)，指同一接口。

### 6. 非速率类配额

配额不只限于速率，例如**每个业务空间最多上传 10 万个文档**，超出需提交阿里云工单申请扩容。此类资源上限无法通过购买吞吐解决，需走工单流程。

## 关键参数与配置

### 限流查询 / 变更接口

| 项 | 说明 |
| --- | --- |
| Endpoint | `https://{WorkspaceId}.cn-beijing.maas.aliyuncs.com`；写入（POST）接口原文仅列出华北2（北京） |
| 认证 | `Authorization: Bearer $DASHSCOPE_API_KEY`，API Key 需在**目标地域**选择业务空间后获取；POST 另需 `Content-Type: application/json` |
| 分页 | `page_no` 从 1 开始（默认 1），`page_size` 默认 20，用 `output.total` 判断是否读完 |
| 响应 | `success`（Boolean）、`code` / `message`（成功为 `null`）、`output`（两个 POST 接口均为 `null`）、`request_id` |
| 写入语义 | 更新限流为**合并覆盖**，也可删除指定模型的限流；未显式传入的模型不受影响 |

> **注意**：[更新模型限流](../../raw/model-api-reference/model-management/update-model-rate-limits.md)的「请求说明」要求业务空间级 Endpoint，但同页 curl 示例仍写作 `https://dashscope.aliyuncs.com`。以「请求说明」为准，示例域名可能已过时。

### 吞吐预留容量参数

| 参数 | 取值 / 约束 |
| --- | --- |
| 推理模式 | 标准模式 / 高速模式（决定 TPS 与单价） |
| 输入容量 | 单位 kTPM，起步 **200**，步长 **10** |
| 输出容量 | 单位 kTPM，起步 **20** |
| 付费周期 | 按天（两种模式）；按 8 小时时段（仅标准模式，当日 22:00–次日 00:00 可下单）；按小时后付费（仅高速模式，精确到分钟） |
| 调用方式 | 请求中 `model` 替换为预留生成的专属模型 code |

## 开发者实践

1. **先查后调**：上线前用 `GET /api/v1/models/limits` 拉取账号级与空间级限额，作为客户端并发上限与队列长度的依据，而不是靠压测撞限流。
2. **客户端自限速 + 退避重试**：按 QPM 做令牌桶、按 TPM 做 token 预算双维度限速；被限流拒绝时指数退避重试，并保留 `request_id` 便于工单定位。
3. **用 usage 做闭环**：从响应 `usage` 累计实际 token 消耗，校准 TPM 估算（长上下文、深度思考、工具调用都会显著抬高消耗）。
4. **分空间隔离**：把线上、离线、实验流量拆到不同业务空间并分配限额，避免离线批处理挤占线上额度；离线大批量作业改用批量推理（半价、非实时）。
5. **按瓶颈选方案**：只是输出慢 → Prime；高峰期被公共限流 → 吞吐预留；要物理隔离或部署微调模型 → DTU/MU。
6. **域名迁移零改造**：从 DashScope 域名迁到业务空间专属域名只替换 Base URL 域名，`/compatible-mode/v1`、`/api/v1`、`/apps/anthropic` 路径不变。

## 口径差异与注意事项

- 限流文档中出现的模型 ID（如 `qwen3.8-max`）与模型清单推荐位不完全同步，**实际可用模型与限额以控制台为准**。
- 吞吐预留概述的「高速模式·按天」价格表包含未列入支持模型表的条目，可购模型以控制台创建页为准。
- PTU（预置吞吐单元）的创建管理已迁移至「吞吐预留」页面，旧 PTU 入口说明可能过时；DTU 与 MU 并非完全替代关系（新发布模型用 DTU，已有模型沿用 MU）。
- 应用调用与模型调用的限流是两套口径，排障时先确认被限的是应用层还是底层模型层。

## 相关文档

- [模型管理](../../raw/model-api-reference/model-management.md) · [查询模型限额](../../raw/model-api-reference/model-management/list-quotas.md) · [更新模型限流](../../raw/model-api-reference/model-management/update-model-rate-limits.md)
- [吞吐预留概述](../../raw/model-user-guide/model-high-speed-inference/tpm-reservation.md) · [Prime 模式](../../raw/model-user-guide/model-high-speed-inference/prime-mode.md) · [独占吞吐（DTU）](../../raw/model-user-guide/model-high-speed-inference/model-deployment-index/model-deployment-modes/dtu-model-deployment.md)
- [应用调用](../../raw/application-user-guide/bailian-application-calling.md) · [地域和服务部署范围](../../raw/model-user-guide/get-started-with-models/regions.md)

## 关联主题页

- [model management](../api/model-management.md)
- [get started with models](../guides/get-started-with-models.md)
- [get started with models model list text generation](../guides/get-started-with-models-model-list-text-generation.md)
- [bailian application calling](../guides/bailian-application-calling.md)
- [model high speed inference](../guides/model-high-speed-inference.md)
- [rag api knowledge](../api/rag-api-knowledge.md)
- [application support](../guides/application-support.md)


