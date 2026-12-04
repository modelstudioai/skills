# 限流与配额（QPM/TPM）

限流与配额是百炼平台对模型调用施加的**速率约束**：QPM（每分钟请求数，部分文档写作 RPM/QPS）限制调用频次，TPM（每分钟 Token 数）限制吞吐量，异步任务类模型另有并发任务数限制。超出阈值时请求返回 **429**，需在客户端做退避重试，或通过吞吐预留、独占部署等方式扩容。

## 计量口径

| 维度 | 含义 | 说明 |
| --- | --- | --- |
| QPM / RPM | 每分钟请求数 | 频次维度，与请求大小无关 |
| TPM | 每分钟 Token 数 | 吞吐维度，输入 + 输出 Token 计入 |
| kTPM | 1,000 tokens/分钟 | 吞吐预留的售卖单位 |
| 异步任务并发 | 同时进行的任务数 | 图片/视频等异步生成类模型的约束维度 |
| TPS | 单次请求的输出 Token 速度 | **性能指标，不是限流维度**，Prime/高速模式提升的是 TPS |

> **注意**：原始文档中 QPM、RPM、QPS 三种写法混用（模型管理 API 用 QPM，监控指标用 RPM，开始使用文档用 QPS）。对接时以控制台限额页与「限流」子文档的实际字段为准，不要按字面推断统计窗口。

## 在百炼各场景中的使用

### 1. 接入前：容量规划

「开始使用」文档集将**限流**列为独立子文档（`rate-limit.md`），推荐路径为「了解服务 → 选择模型 → 确认地域与限流 → 调用与排错」。压测和批量任务上线前必须核对目标模型的 QPM/TPM，据此设计并发数与重试策略。配额与模型、地域绑定，切换地域需重新确认。

### 2. 通过 API 查询与调整

模型管理 API 提供限额的读写接口，认证方式为 `Authorization: Bearer <API Key>`：

| 功能 | 方法 | 路径 |
| --- | --- | --- |
| 查询模型限额 | GET | `/api/v1/models/limits` |
| 更新模型限流 | POST | `/api/v1/models/limits` |

查询类接口使用业务空间专属域名 `https://{WorkspaceId}.cn-beijing.maas.aliyuncs.com/api/v1/...`（美国弗吉尼亚为 `dashscope-us.aliyuncs.com`，无 WorkspaceId 前缀）。返回内容包含 QPM/TPM 与异步任务并发。

> **注意**：「更新模型限流」的请求说明仅列出华北2（北京），但示例 curl 使用旧域名 `dashscope.aliyuncs.com`，建议以请求说明中的 `{WorkspaceId}.cn-beijing.maas.aliyuncs.com` 为准。

### 3. 扩容与容量保障

当共享按量配额不足时，可通过「模型高速推理」系列方案改变限流行为，接入方式统一为**替换 `model` 参数**：

| 方案 | 对限流的影响 |
| --- | --- |
| Prime 模式 | 仍受公共限流，TPS 提升 1.5~2 倍 |
| 吞吐预留（标准/高速） | 生成专属模型 code，消耗预留容量，**不受公共限流影响** |
| 独占算力 DTU / MU | 物理隔离，按 TPM × 时长或单元数计费，性能可自定义 |
| Token 按量部署 | 平台预置吞吐，不可调 |
| 批量推理 | 异步批处理，绕开实时链路，价格为实时推理的 50% |

吞吐预留的**溢出策略**直接决定 429 行为：`自动溢出`（默认）超出部分转按量计费；`仅使用预留容量` 超出直接返回 429。

### 4. 观测与告警

模型监控详情页提供**限流错误次数**（429 触发次数，支持告警）以及 RPM / TPM / TPS 速率图表（不支持告警）。系统预置告警模板中包含 429 专项模板，默认阈值窗口为「1 分钟内」。排查失败突增时，优先看失败次数、限流错误次数与失败率三条曲线。监控数据仅供参考，不作为计费依据。

### 5. 域名与计费方案的隐含配额

Base URL 的选择会影响可用配额：**试用域名**（`trial.{region}.maas.aliyuncs.com`）限流值明显较小，仅适合临时测试；Token Plan / Coding Plan 域名仅限 Claude Code、Codex 等工具交互式使用，不能承载后端服务流量。生产建议使用业务空间专属域名。

### 6. 应用层的 Token 放大

Agent 1.0 与 RAG 应用中，**携带的上下文轮数**、知识库检索切片都会占用上下文并计入输入 Token，等价于放大 TPM 消耗。同样的 QPM 下，多轮长上下文与 RAG 场景更容易先撞到 TPM 上限，需通过裁剪历史轮数、调整切片长度控制。

## 关键参数与配置

| 参数 | 取值与约束 | 所属场景 |
| --- | --- | --- |
| 输入容量 | 起步 200 kTPM，步长 10 kTPM | 吞吐预留 |
| 输出容量 | 起步 20 kTPM，步长 1 kTPM | 吞吐预留 |
| 推理模式 | 标准 / 高速（高速 TPS ×1.5~2） | 吞吐预留 |
| 溢出策略 | 自动溢出 / 仅使用预留容量（429） | 吞吐预留 |
| 付费周期 | 按天；按 8 小时时段（仅标准）；按小时后付费（仅高速） |

## 关联主题页

- [model management](../api/model-management.md)
- [get started with models](../guides/get-started-with-models.md)
- [model high speed inference](../guides/model-high-speed-inference.md)
- [model monitoring](../guides/model-monitoring.md)
- [use cases](../guides/use-cases.md)
- [preparations](../api/preparations.md)
- [agent legacy](../guides/agent-legacy.md)


