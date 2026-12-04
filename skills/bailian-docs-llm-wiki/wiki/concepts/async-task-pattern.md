# 异步任务调用模式

异步任务调用模式是百炼平台针对耗时型 AI 服务采用的标准交互范式：客户端先提交请求创建任务并立即获得任务 ID，随后通过轮询或事件通知获取执行结果，而非在一次 HTTP 连接中同步等待。该模式适用于视频生成、3D 生成、图像生成、文档解析等单次推理耗时从数秒到数分钟不等的场景，避免长连接超时和资源阻塞。

---

## 核心流程

所有采用异步模式的 API 共享相同的两步式调用结构：

```
┌──────────────┐         ┌──────────────────┐         ┌──────────────┐
│  1. 创建任务  │ ──────▶ │  2. 获取任务 ID   │ ──────▶ │ 3. 轮询/回调  │
│  POST submit │         │  task_id / biz_id │         │  GET result  │
└──────────────┘         └──────────────────┘         └──────────────┘
                                                            │
                                                   SUCCEEDED → 取结果
                                                   FAILED    → 错误处理
```

**第一步：创建任务。** 向业务端点发送 POST 请求，携带模型标识、输入数据和参数。服务端校验后立即返回任务 ID（`task_id` 或 `biz_id`），状态为 `PENDING` 或 `init`。

**第二步：获取结果。** 使用任务 ID 查询执行状态，直到终态（成功/失败）。也可配置 EventBridge 回调，由平台主动推送完成通知。

---

## 各场景中的使用方式

### 视频生成

覆盖万相（Wan）、HappyHorse、可灵、爱诗、Vidu、MiniMax 等模型家族的文生视频、图生视频、数字人、口型替换等能力。单次任务通常耗时 **1–5 分钟**。

- **端点示例**：`POST https://dashscope.aliyuncs.com/api/v1/services/aigc/video-generation/video-synthesis`
- **必须设置请求头** `X-DashScope-Async: enable`，否则报错 `current user api does not support synchronous calls`。
- 任务 ID 有效期 **24 小时**，创建成功后应持续轮询，不要重复创建。

### 3D 生成

Tripo 系列模型提供文生/图生 3D、贴图、分割、重拓扑、绑骨与动画等全链路能力，共用同一异步端点，通过 `model` 字段区分具体功能。

- **端点**：`POST https://{WorkspaceId}.cn-beijing.maas.aliyuncs.com/api/v1/services/aigc/video-generation/3d-generation`
- 同样要求 `X-DashScope-Async: enable`。
- 后处理任务可通过 `original_model_task_id` 引用前序任务的输出，实现多步工作流串联。
- 仅支持北京地域。

### 图像生成

部分图像生成模型（如万相 WanX 系列、可灵、创意工具类）采用异步调用；千问 Qwen-Image 和 Z-Image 等轻量模型同时支持同步调用。异步图像生成的流程与视频生成一致，需设置 `X-DashScope-Async: enable`。

### 文档与音视频解析（ParseX）

将 PDF、Word、图片及音视频文件解析为 Markdown 或结构化 JSON，以及按 Schema 抽取字段。

- **提交端点**：`POST /api/v2/apps/parse-x/parse/submit`（解析）或 `extract/submit`（抽取）
- **查询端点**：对应的 `result` 接口，传入 `biz_id`。
- 状态流转：`init` → `processing` → `success` / `failed`。
- 支持离线批量模式（`batch_job_url`），单次最多 200 条子任务。
- 解析结果保留 **30 天**；抽取复用解析结果的窗口为 **7 天**。

### 模型微调与部署

微调训练（SFT/DPO/LoRA 等）本身也是异步任务：提交后返回 `job_id`，通过 `GET /api/v1/fine-tunes/{job_id}` 查询训练进度和产出模型。训练时长从数十分钟到数小时不等。

---

## 关键参数与配置

### 请求头

| Header | 值 | 适用场景 |
|--------|---|---------|
| `Authorization` | `Bearer sk-xxxx` | 所有异步接口，使用对应地域的 API Key |
| `Content-Type` | `application/json` | 所有异步接口 |
| `X-DashScope-Async` | `enable` | 视频生成、3D 生成、异步图像生成（**必选**） |
| `X-DashScope-OssResourceResolve` | `enable` | 输入 URL 使用平台临时存储 `oss://` 前缀时 |

> ParseX 接口不需要 `X-DashScope-Async` 头，其端点天然为异步。

### 任务状态枚举

不同服务的状态命名略有差异，但语义一致：

| DashScope 模型服务 | ParseX 解析服务 | 含义 |
|-------------------|----------------|------|
| `PENDING` | `init` | 已创建，排队中 |
| `RUNNING` | `processing` | 执行中 |
| `SUCCEEDED` | `success` | 成功完成 |
| `FAILED` | `failed` | 执行失败 |
| `CANCELED` | — | 已取消（仅排队中可取消） |
| `UNKNOWN` | — | 状态未知 |

### 通用任务管理接口

百炼提供跨模型的统一任务查询与管理能力：

| 操作 | 方法与路径 |
|------|-----------|
| 查询单个任务 | `GET /api/v1/tasks/{task_id}` |
| 批量查询状态 | 见异步任务管理 API 文档 |
| 取消排队任务 | 见异步任务管理 API 文档 |

- **查询限流**：20 QPS（主账号维度，含子账号）。
- **任务保留期**：完成后通常保留 **24 小时**，超时自动清理。

---

## 轮询 vs 事件通知

| 维度 | 主动轮询 | 事件通知（EventBridge） |
|------|---------|----------------------|
| 实现方式 | 定时 GET 查询任务状态 | 配置 HTTP 回调 URL 或 RocketMQ |
| 限流约束 | 受 20 QPS 限制 | 不限流 |
| 实时性 | 取决于轮询间隔 | 任务完成后立即推送 |
| 适用场景 | 低并发、快速验证 | 高并发、生产环境 |

**轮询最佳实践：**
- 采用带上限的指数退避策略（如初始 2 秒，最大 30 秒）。
- 收到 `ResultNotReady`（409）时继续轮询，不要重新创建任务。
- 对 `FAILED` 状态检查错误码，区分可重试（如超时）与不可重试（如文件下载失败）。

**事件通知配置：** 通过 EventBridge 将任务完成事件路由到 HTTP 端点或消息队列，适合日均数千以上任务量的场景，彻底规避轮询限流问题。

---

## 开发者注意事项

1. **不要重复创建任务。** 拿到 `task_id` 后应持续查询，重复提交会浪费配额和算力。
2. **注意地域匹配。** API Key 必须与目标服务所在地域一致（如 Tripo 仅限北京），跨地域调用会鉴权失败。
3. **及时消费结果。** 任务结果通常仅保留 24 小时（ParseX 解析结果 30 天），过期后无法再获取。
4. **生产环境用稳定存储。** 平台临时文件 URL（48 小时有效）仅供开发调试，生产环境应使用阿里云 OSS。
5. **SDK 简化调用。** DashScope Python/Java SDK 封装了创建+轮询的完整流程，可直接调用高层方法获取最终结果，无需手动管理轮询逻辑。

## 关联主题页

- [video generation api](../api/video-generation-api.md)
- [3d generation](../api/3d-generation.md)
- [image generation](../api/image-generation.md)
- [api overview](../api/api-overview.md)
- [more about models](../api/more-about-models.md)
- [file management api](../api/file-management-api.md)
- [model production](../api/model-production.md)


