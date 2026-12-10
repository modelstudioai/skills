# 异步任务与轮询

异步任务是百炼平台处理耗时操作的标准调用模式：客户端先提交请求获取任务标识（如 `task_id`），随后通过该标识查询执行状态与结果，而非在一次 HTTP 请求中同步等待完成。图像生成、视频生成、3D 建模、文档解析、播客合成、深度写作等典型耗时从数秒到数十分钟的能力均采用此模式。

---

## 通用调用流程

```
提交任务 ──→ 获得任务 ID ──→ 轮询 / 回调 ──→ 读取结果
                                │
                          状态为终态时停止
```

1. **提交**：向对应能力的 submit / create 接口发送请求，响应中返回任务唯一标识。
2. **跟踪**：以固定或退避间隔查询任务状态，直到进入终态（成功 / 失败 / 取消）。
3. **取结果**：终态为成功时，从查询响应中提取产出物（URL、结构化数据等）；失败时按错误码处理。

> 部分能力同时提供 SSE 事件流或消息回调作为轮询的替代方案，见下文"减少无效轮询"一节。

---

## 各场景的任务标识与状态机

不同能力使用不同的字段名和状态枚举，但生命周期一致：**排队 → 执行中 → 终态**。

| 场景 | 任务 ID 字段 | 状态枚举 | 典型耗时 |
|------|-------------|---------|---------|
| **模型调用（图像/视频/3D）** | `task_id` | `PENDING` → `RUNNING` → `SUCCEEDED` / `FAILED` | 图像数秒~数十秒；视频 1–5 分钟 |
| **ParseX 文档解析与抽取** | `biz_id` | `init` → `processing` → `success` / `failed` | 视文档规模，离线批量承诺 7×24h 内 |
| **AIPodcast 播客生成** | `taskId` | `PENDING` → `RUNNING` → `SUCCEEDED` / `FAILED` / `INVALID` / `UNKNOWN` | 数分钟 |
| **AiMiaoBi 通用异步任务** | `TaskId` | 整型状态码（见接口文档） | 视 TaskCode 定义 |
| **AiMiaoBi 深度写作** | `TaskId` | `queued` → `in_progress` → `completed` / `failed` / `cancelled` | 数分钟~更长 |
| **影视传媒智能拆条** | `taskId` | 提交后查询获取 | 视视频时长 |
| **HappyOyster World 构建** | World ID | 通过 `/worlds/build-status` 查询 | — |

### 关键差异提示

- **模型调用**的视频生成接口必须在请求头中设置 `X-DashScope-Async: enable`，否则报错 `current user api does not support synchronous calls`。
- **ParseX** 的提交与查询均为 POST 方法（非 GET），且查询支持分片窗口参数 `step_start` / `step_size`，需分批拉取完整结果。
- **深度写作**额外提供 `RunDeepWriting` SSE 事件流接口，可通过 `Cursor` 断点续读，实时获取各智能体阶段的中间输出。
- **AiMiaoBi 通用异步任务**支持 `TaskExecuteTime` 定时执行和 `TaskIntermediateResult` 中间结果恢复续跑。

---

## 统一任务查询接口（模型调用）

对于图像、视频、3D 等模型生成的异步任务，百炼提供通用的查询端点：

```http
GET https://{WorkspaceId}.cn-beijing.maas.aliyuncs.com/api/v1/tasks/{task_id}
Authorization: Bearer $DASHSCOPE_API_KEY
```

| 约束 | 值 |
|------|-----|
| 流量限制 | **20 QPS**（主账号维度） |
| 结果保留期 | 任务完成后 **24 小时**，超时自动清理 |
| 查询范围 | 当前 API Key 所属主账号下的所有任务，不可跨主账号 |

此外还支持**批量查询**和**取消排队中的任务**。

---

## 轮询策略建议

### 基本退避

处于非终态时应采用带上限的退避策略，避免高频空转：

```python
import time

interval = 2          # 初始间隔（秒）
max_interval = 30     # 上限
max_attempts = 120    # 最大尝试次数

for _ in range(max_attempts):
    result = query_task(task_id)
    if result.status in ("SUCCEEDED", "FAILED"):
        break
    time.sleep(interval)
    interval = min(interval * 1.5, max_interval)
```

- 图像生成通常数秒完成，初始间隔可设为 1–2 秒。
- 视频生成典型 1–5 分钟，初始间隔可设为 5–10 秒。
- ParseX 离线批量任务可能耗时较长，间隔可进一步放宽。

### 减少无效轮询

频繁轮询浪费资源并可能触发限流（模型任务查询限 20 QPS）。百炼提供以下替代方案：

| 方案 | 机制 | 适用场景 |
|------|------|---------|
| **HTTP 回调 URL** | 任务完成后通过 EventBridge 向指定 POST 端点推送通知 | 通用场景，需公网或 VPC 可达端点 |
| **RocketMQ 消息** | 持久化消费，适合高并发 | 对消息可靠性要求高的生产环境 |
| **SSE 事件流** | 服务端持续推送进度事件（深度写作 `RunDeepWriting`） | 需要实时展示中间进度的前端场景 |

收到回调通知后只需一次查询即可获取完整结果。

> **注意**：EventBridge 有独立计费，使用前请确认费用。

---

## 关键参数速查

### 提交阶段

| 参数 / Header | 适用场景 | 说明 |
|---------------|---------|------|
| `X-DashScope-Async: enable` | 视频生成 | 必选，启用异步模式 |
| `X-DashScope-OssResourceResolve: enable` | 使用 `oss://` 临时 URL 时 | 必选，启用 OSS 资源解析 |
| `deduplicationId` | 影视传媒智能拆条（异步） | 业务排重键，相同值 72h 内不可重复提交 |
| `TaskExecuteTime` | AiMiaoBi 通用异步任务 | 计划执行时间，格式 `YYYY-MM-DD HH:mm:ss`；不填立即执行 |

### 查询阶段

| 参数 | 适用场景 | 说明 |
|------|---------|------|
| `task_id` / `biz_id` / `taskId` | 各场景 | 提交时返回的任务唯一标识 |
| `step_start` / `step_size` | ParseX 结果查询 | 分片窗口，用于分批拉取 layouts 或 segments |
| `Cursor` | 深度写作 SSE | 事件序号游标，用于断点续读 |

### 取消任务

多数场景支持取消尚未完成的任务：

- 模型调用：通用任务管理接口取消排队中的任务。
- AiMiaoBi：`CancelAsyncTask` / `CancelDeepWriteTask`。
- 影视传媒拆条：`UpdateVideoDetectShotTask`（当前仅支持取消操作）。

---

## 结果保留与时效

| 场景 | 保留期 | 备注 |
|------|--------|------|
| 模型异步任务结果 | **24 小时** | 超时自动清理 |
| ParseX 解析结果 | **7 天** | 可通过 `parsed_file_biz_id` 复用 |
| 深度写作产出物 | 带签名的 OSS 下载链接 | 链接含 `Expire` 参数，注意及时下载 |
| 上传的临时文件 URL | **48 小时** | 仅限开发调试，生产环境请用阿里云 OSS |

---

## 常见错误与排查

| 现象 | 原因 | 处理 |
|------|------|------|
| `current user api does not support synchronous calls` | 视频生成缺少 `X-DashScope-Async` Header | 添加 `X-DashScope-Async: enable` |
| 查询返回 404 或任务不存在 | 结果已过期被清理，或 task_id 不属于当前主账号 | 确认时效与账号归属 |
| 轮询触发限流（429） | 超过 20 QPS 查询上限 | 增大轮询间隔或改用回调通知 |
| ParseX 结果不完整 | 未拉取全部分片 | 检查 `successful_parsing_num`，确保分片全部取完后再读取 `output_format_result` |

## 关联主题页

- [more about models](../api/more-about-models.md)
- [image generation](../api/image-generation.md)
- [video generation api](../api/video-generation-api.md)
- [3d generation](../api/3d-generation.md)
- [parse api overview](../api/parse-api-overview.md)
- [agent development official application aipodcast](../guides/agent-development-official-application-aipodcast.md)
- [agent development api aimiaobi 2023 08 01 dir common interface 535845e1bccdcc5f](../guides/agent-development-api-aimiaobi-2023-08-01-dir-common-interface-535845e1bccdcc5f.md)
- [agent development api quanmiaolightapp 2024 08 01 dir film and c7910e2529853d4a](../guides/agent-development-api-quanmiaolightapp-2024-08-01-dir-film-and-c7910e2529853d4a.md)
- [world model api reference happyoyster adventure openapi reference](../api/world-model-api-reference-happyoyster-adventure-openapi-reference.md)
- [agent development api aimiaobi 2023 08 01 dir deep writing](../guides/agent-development-api-aimiaobi-2023-08-01-dir-deep-writing.md)


