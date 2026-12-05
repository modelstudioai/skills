# 限流与并发控制

限流与并发控制是百炼平台对模型调用频率、Token 吞吐量和同时处理任务数施加的配额约束，用于保障服务稳定性并划分资源边界。平台以 QPM/RPM（每分钟请求数）、TPM（每分钟 Token 数）和异步并发数三类指标为核心，在账号级和业务空间级分别生效；开发者可通过 API 查询与调整配额，或通过吞吐预留、独占部署获得不受公共池限流影响的专属容量。

## 核心指标

| 指标 | 含义 | 典型适用场景 |
|------|------|-------------|
| **QPM / RPM** | 每分钟请求数（Queries/Requests Per Minute），两者在不同文档中混用，语义一致 | 所有同步推理接口 |
| **TPM** | 每分钟消耗 Token 数，输入与输出分别计量 | 文本生成、Embedding、Rerank |
| **异步并发数** | 同时处于「处理中」状态的异步任务上限 | 图像生成、视频生成、3D 生成、批量推理 |

配额分为两个层级：**账号级**（同一阿里云账号下所有业务空间共享）与**业务空间级**（单个工作空间独立限额）。任一层级触顶即返回 `429`。

## 各场景中的表现

### 文本生成

文本模型的限流通常最宽松，但差异显著：

- 同一模型家族的不同供给渠道限流不同。阿里云部署版本（如 `deepseek-v4-pro`）比原厂直供版本（如 `siliconflow/deepseek-v3.2`、`vanchin/deepseek-v4-pro`）限流更宽松，且支持联网搜索与上下文缓存。选型时需将限流纳入考量，而非只看单价。
- Flash/Turbo 类轻量模型面向高吞吐设计，配额普遍高于 Max 旗舰模型。
- Prime 模式（如 `glm-5.3-prime`、`kimi-k3.1-pro-prime`）提升的是 TPS（每秒输出 Token 速度，1.5~2 倍），**不改变 QPM/TPM 配额口径**，计费仍按 token。不要将「高速」误解为「更高并发」。

### 图像生成

图像模型的 RPM 跨度极大，是高并发场景最容易踩坑的类目：

| 模型 | RPM |
|------|-----|
| `qwen-image-2.0-pro` | **2** |
| `qwen-image-2.0`（加速版） | 120 |
| 同系列其他模型 | 通常 120–300 |

`qwen-image-2.0-pro` 的 RPM 仅为 2，意味着每分钟最多提交 2 次请求。批量出图或线上高并发业务应优先选择 `qwen-image-2.0` 或更新版本，否则会在客户端排队处形成瓶颈。

### 视频与 3D 生成

这两类均为异步任务，除 RPM 外还受**并发配额**约束：

- 3D 生成（Tripo 系列）统一 RPM 上限为 **300**，但不同模型的并发配额存在差异，**且部分模型之间共享并发额度**。例如同时跑 `Tripo-H3.1` 生成与 `Tripo-Texture` 后处理时，需确认二者是否占用同一并发池。
- 视频生成任务耗时长（数十秒至数分钟），实际吞吐由「并发数 ÷ 单任务耗时」决定，而非 RPM。提高提交速率不会提升产出，只会堆积排队或触发拒绝。

### 向量与重排序

Embedding 类模型的 TPM 配额通常远高于文本生成，适合大规模向量化：

- `tongyi-embedding-vision-plus/flash` 的 `2026-03-06` 快照版本限流显著更高：**RPM 1200、TPM 9,600,000**，优于主版本。对吞吐敏感的离线任务可显式指定快照版本 ID。
- 异步批处理模型 `text-embedding-async-v1/v2` 的 RPM 为 **60**，通过文件提交大批量请求，绕开逐条调用的频率限制，适合离线大规模向量化。

### 应用组件 API

知识库与数据连接类管理接口（`bailian/2023-12-29`）有独立的限流约束，与模型推理配额互不相干。此外还存在非频率类的硬性上限，例如每个业务空间最多 500 个类目、`DeleteFiles` 单次最多 20 个文件。这类约束需在批量脚本中做分批处理。

## 查询与配置配额

模型管理 API 提供配额的读写能力，认证方式与其他接口一致（`Authorization: Bearer <API_KEY>`）。

| 操作 | 方法 | 路径 |
|------|------|------|
| 查询模型限额 | GET | `/api/v1/models/limits` |
| 更新模型限流 | POST | `/api/v1/models/limits` |

查询接口返回账号级与业务空间级的 QPM/TPM 及异步任务限制。更新接口支持**合并覆盖**或**删除**指定模型的限流配额——删除自定义配额后回落到平台默认值。

```bash
# 查询当前配额
curl "https://{WorkspaceId}.cn-beijing.maas.aliyuncs.com/api/v1/models/limits" \
  -H "Authorization: Bearer $DASHSCOPE_API_KEY"
```

建议在服务启动时拉取一次配额并缓存，据此设定客户端并发上限，而不是靠 429 试探边界。

## 突破公共限流的方案

当公共池配额无法满足业务需求时，按隔离强度与成本递增选择：

| 方案 | 限流特性 | 计费 |
|------|---------|------|
| **批量推理** | 异步处理，不占实时配额，成本为实时推理 50% | 按 token 半价 |
| **吞吐预留·标准模式** | 锁定专属 TPM，速度与标准 API 相同 | kTPM × 时长 |
| **吞吐预留·高速模式** | 锁定专属 TPM + TPS 提升 1.5~2 倍 | kTPM × 时长 |
| **DTU（独占吞吐）** | 独占 GPU，物理隔离，支持微调模型 | TPM × 时长，按月预付费 |

### 吞吐预留关键参数

| 参数 | 说明 |
|------|------|
| 容量单位 | kTPM（1 kTPM = 1,000 Tokens/分钟）；输入起步 200、步长 10；输出起步 20、步长 1 |
| 溢出策略 | **自动溢出**（默认，超出部分转按量计费）/ **仅使用预留容量**（超出直接返回 429） |
| 付费周期 | 标准模式：预付费按天 / 按 8 小时时段；高速模式：预付费按天 / 后付费按小时 |
| 购买时长 | 按天：1~30、60、90、120、365 天 |

购买后系统生成**专属模型 code**，将请求中的 `model` 参数替换为该 code 即消耗预留容量，其余代码无需改动。

> **溢出策略是最容易被忽略的配置项。** 默认的「自动溢出」在流量超预期时会静默转为按量计费，成本不可预测；若需要严格的成本上限或明确的背压信号，应显式设为「仅使用预留容量」，并在客户端处理 429。

## 开发者实践建议

1. **区分频率与并发**：同步接口看 QPM/TPM，异步接口看并发数。对异步任务用信号量控制在途任务数，比限速器更有效。
2. **429 退避重试**：采用指数退避 + 抖动，避免多实例同步重试造成二次冲击。流式请求中途被限流时注意已消费 token 的计费。
3. **选型阶段核对配额**：同一模型的不同版本、不同供应商前缀、不同快照版本的限流可能相差百倍（参见 `qwen-image-2.0-pro` 与 embedding 快照版本）。价格表之外的 RPM 列同样重要。
4. **地域差异**：配额按地域独立计算，API Key 必须与地域匹配。跨地域部署可作为扩容手段，但需自行处理路由与数据合规。
5. **离线任务走批量通道**：模型评测、数据标注、大规模向量化优先使用批量推理或 async 系列模型，既避开实时配额又降低成本。

## 关联主题页

- [model management](../api/model-management.md)
- [get started with models](../guides/get-started-with-models.md)
- [get started with models model list text generation](../guides/get-started-with-models-model-list-text-generation.md)
- [get started with models model list image generation](../guides/get-started-with-models-model-list-image-generation.md)
- [get started with models model list video generation](../guides/get-started-with-models-model-list-video-generation.md)
- [get started with models model list embedding reranking](../guides/get-started-with-models-model-list-embedding-reranking.md)
- [model high speed inference](../guides/model-high-speed-inference.md)
- [use cases](../guides/use-cases.md)
- [application component api reference](../api/application-component-api-reference.md)
- [get started with models model list 3d generation](../guides/get-started-with-models-model-list-3d-generation.md)


