# 异步任务模式（提交与轮询）

异步任务模式是百炼平台处理耗时操作的统一调用范式：客户端先提交请求获得一个任务标识（如 `task_id`），随后通过轮询或事件通知获取任务状态与结果，而非在单次 HTTP 连接中等待完成。该模式广泛应用于视频生成、图像生成、3D 建模、文档解析、知识库导入及智能体编排等场景。

---

## 核心流程

```
┌──────────┐       ┌──────────────┐       ┌──────────────┐
│  提交任务  │──────▶│ 获得任务 ID   │──────▶│ 轮询/回调获取 │
│  POST     │       │ task_id /    │       │ 状态与结果    │
└──────────┘       │ biz_id / ... │       └──────────────┘
                   └──────────────┘              │
                                                 ▼
                                    PENDING → RUNNING → SUCCEEDED / FAILED
```

1. **提交**：向服务端发送包含模型、输入和参数的请求，服务端立即返回任务标识。
2. **等待**：客户端按退避策略定期查询任务状态，或通过 EventBridge 接收完成通知。
3. **获取结果**：任务到达终态后，从响应中提取产出物（URL、结构化数据等）。

> **关键原则**：提交成功后不要重复创建任务；用已有任务 ID 持续查询即可。

---

## 各场景使用方式

### 视频生成

所有视频生成模型（万相、HappyWan、HappyHorse、可灵、Vidu、MiniMax、爱诗等）均采用异步调用。

- **提交端点**：`POST https://{WorkspaceId}.{region}.maas.aliyuncs.com/api/v1/services/aigc/video-generation/...`
- **必选请求头**：`X-DashScope-Async: enable`（缺少会报错 `current user api does not support synchronous calls`）
- **任务 ID 字段**：响应中的 `output.task_id`
- **查询接口**：`GET /api/v1/tasks/{task_id}`
- **典型耗时**：数十秒到数分钟不等，取决于模型和视频时长

### 图像生成

大部分图像生成模型采用异步模式，包括万相全系列、可灵、Vidu 及创意工具类 API。千问图像系列部分模型同时支持同步调用。

- **提交方式**：与视频生成共用 DashScope 异步协议，请求头需带 `X-DashScope-Async: enable`
- **任务 ID 字段**：`output.task_id`
- **查询接口**：`GET /api/v1/tasks/{task_id}`
- **典型耗时**：可灵模型通常 1–5 分钟；轻量模型（如 z-image-turbo）可能支持同步

### 3D 生成（Tripo）

全部 Tripo 接口仅支持异步调用，共用同一端点，通过 `model` 字段区分能力。

- **提交端点**：`POST https://{WorkspaceId}.cn-beijing.maas.aliyuncs.com/api/v1/services/aigc/video-generation/3d-generation`
- **必选请求头**：`X-DashScope-Async: enable`
- **任务 ID 字段**：`output.task_id`（有效期 24 小时）
- **链式依赖**：后续任务（贴图、分割、绑骨等）的输入为前序任务的 `task_id`，形成流水线

### 文档解析（ParseX）

ParseX 的文档解析和字段抽取均为异步服务。

- **提交端点**：`POST /api/v2/apps/parse-x/parse/submit` 或 `/extract/submit`
- **任务 ID 字段**：`biz_id`（非 `task_id`）
- **查询端点**：对应的 `/parse/result` 或 `/extract/result`
- **分片拉取**：解析结果支持通过 `step_start` / `step_size` 分页获取
- **离线批量**：单次最多 200 条子任务，每个子任务有独立 `biz_id`，需分别轮询

### 知识库导入（RAG 同步任务）

向知识库追加文档时采用异步导入。

- **提交端点**：`POST /api/v1/indices/rag/index/job/create`
- **任务 ID 字段**：`ingestionId`
- **查询端点**：`GET /api/v1/indices/rag/index_job/status?index_id=...&job_id=...`
- **终态判断**：`ingestion_status` 为 `COMPLETED`

### 智能体应用（深度写作 / 选题分析 / 视频理解）

AiMiaoBi 和 QuanMiaoLightApp 的多项能力均遵循 Submit → Get 模式。

| 应用 | 提交接口示例 | 任务 ID 字段 | 状态枚举 |
|------|-------------|-------------|---------|
| 深度写作 | `SubmitDeepWriteTask` | `Data.TaskId` | `queued` / `in_progress` / `completed` / `failed` / `cancelled` |
| 内容聚合 | `SubmitDocClusterTask` | `Data.TaskId` | `PENDING` / `RUNNING` / `SUCCESSED` / `FAILED` / `CANCELED` |
| 视频理解 | `SubmitVideoAnalysisTask` | 响应中的任务 ID | 类似上述枚举 |

> **注意拼写差异**：妙策选题接口的成功状态为 `SUCCESSED`（非标准拼写），代码中做字符串匹配时需严格对齐，否则永远无法命中终态。

---

## 统一任务管理 API

对于使用 DashScope 协议的模型（视频、图像、3D），平台提供统一的任务管理接口：

| 操作 | 方法与路径 | 限流 |
|------|-----------|------|
| 查询单个任务 | `GET /api/v1/tasks/{task_id}` | 20 QPS（账号级） |
| 批量查询任务 | `GET /api/v1/tasks` | 20 QPS |
| 取消排队任务 | `POST /api/v1/tasks/{task_id}/cancel` | — |

任务完成后数据通常保留 **24 小时**，过期后无法再查询。

---

## 关键参数与配置

### 请求头

| Header | 值 | 适用场景 |
|--------|---|---------|
| `X-DashScope-Async` | `enable` | DashScope 协议的视频/图像/3D 生成（必填） |
| `Authorization` | `Bearer sk-xxxx` | 所有场景 |
| `Content-Type` | `application/json` | 所有场景 |

### 任务状态通用枚举

DashScope 协议下的标准状态流转：

```
PENDING → RUNNING → SUCCEEDED
                  → FAILED
                  → CANCELED（主动取消）
                  → UNKNOWN（异常）
```

各应用层接口可能有自己的枚举命名（见上表），但语义一致。

### 轮询策略建议

- **初始间隔**：2–5 秒
- **退避策略**：指数退避或线性递增，上限 30 秒
- **超时兜底**：设置总等待上限（如 30 分钟），超时后放弃并记录
- **并发控制**：单账号查询限流 20 QPS，高并发场景应使用事件通知替代轮询

---

## 事件通知（替代轮询）

高并发或大规模场景下，推荐通过 EventBridge 配置回调，避免无效轮询消耗 QPS 配额：

| 维度 | 主动轮询 | 事件通知 |
|------|----------|----------|
| 限流 | 20 QPS | 不限流 |
| 实时性 | 依赖轮询频率 | 任务完成即推送 |
| 适用场景 | 低并发 / 小规模 | 高并发 / 大规模 |
| 接入方式 | 直接调用查询 API | 配置 HTTP 回调 URL 或 RocketMQ |

---

## 开发者注意事项

1. **不要重复提交**：拿到任务 ID 后只需轮询，重复提交会浪费算力配额。
2. **注意 ID 命名差异**：不同模块的任务标识字段名不同（`task_id` / `biz_id` / `ingestionId` / `TaskId`），集成时需按文档对齐。
3. **结果有效期**：DashScope 任务结果保留 24 小时；ParseX 和智能体应用的产出物 URL 通常带过期时间参数，应及时下载。
4. **地域限制**：3D 生成（Tripo）、部分第三方模型和创意工具仅限华北2（北京）地域，需使用对应地域的 API Key 和端点。
5. **域名差异**：HappyWan 等新模型仅支持业务空间专属域名（`{WorkspaceId}.{region}.maas.aliyuncs.com`），不支持旧版 `dashscope.aliyuncs.com`。
6. **错误处理**：终态为 `FAILED` 时，检查响应中的错误码和错误信息；部分应用将业务错误放在 `Data.ErrorMessage` 而非外层 `Message

## 关联主题页

- [video generation api](../api/video-generation-api.md)
- [image generation](../api/image-generation.md)
- [3d generation](../api/3d-generation.md)
- [parse api overview](../api/parse-api-overview.md)
- [more about models](../api/more-about-models.md)
- [agent development api aimiaobi 2023 08 01 dir deep writing](../guides/agent-development-api-aimiaobi-2023-08-01-dir-deep-writing.md)
- [agent development api aimiaobi 2023 08 01 dir tips openapi](../guides/agent-development-api-aimiaobi-2023-08-01-dir-tips-openapi.md)
- [agent development api quanmiaolightapp 2024 08 01 dir film and 8c271193d0843031](../guides/agent-development-api-quanmiaolightapp-2024-08-01-dir-film-and-8c271193d0843031.md)
- [rag api rag api sync jobs](../api/rag-api-rag-api-sync-jobs.md)


