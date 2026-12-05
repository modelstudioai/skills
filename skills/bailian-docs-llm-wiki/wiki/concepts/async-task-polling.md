# 异步任务与轮询模式

异步任务与轮询模式是百炼平台处理耗时生成类请求的标准调用范式：客户端先提交任务并立即获得一个任务标识（`task_id` 或 `biz_id`），随后周期性地查询该标识对应的状态，直到任务完成再读取结果。它把"发起计算"与"获取产物"解耦，避免长连接在数分钟级推理过程中被网关超时中断。

## 为什么需要异步

视频生成通常需要 1–5 分钟（视频编辑约 5–10 分钟），3D 建模、长音频转写、批量文档解析同样属于分钟级任务。这类接口无法在一次 HTTP 请求内返回结果，因此平台统一采用两步式调用：

```text
① 创建任务  POST /.../xxx-synthesis   → 返回 task_id，status = PENDING
② 轮询结果  GET  /api/v1/tasks/{id}   → PENDING / RUNNING → SUCCEEDED / FAILED
```

关键约束：**创建成功后不要重复提交**。同一 `task_id` 可反复查询，重复创建会产生额外计费与排队占用。

## 各场景中的使用方式

### 视频生成

所有视频模型家族（万相、HappyHorse、爱诗 PixVerse、可灵 Kling、Vidu、MiniMax、声动人像 VideoRetalk 等）共享同一套异步流程，仅 endpoint 路径与 `model` 取值不同。创建请求必须携带 `X-DashScope-Async: enable`，返回的 `task_id` 有效期 24 小时。部分专项模型（图生动作、视频换人、数字人、VideoRetalk）有独立的并发限制，例如 VideoRetalk 同时处理中任务数为 1。

### 3D 生成（Tripo）

全部 Tripo 能力共用一个异步端点 `/api/v1/services/aigc/video-generation/3d-generation`，通过 `model` 字段区分建模、贴图、分割、补全、重拓扑、格式转换、绑骨动画等能力。此接口**只支持异步**，缺少 `X-DashScope-Async` 头会直接报错 `current user api does not support synchronous calls`。

3D 场景的一个特色是**任务链**：后处理接口可用 `original_model_task_id` 引用前序任务的输出模型，无需自行下载再上传。注意格式转换、网格补全、动画重定向只接受 `original_model_task_id`，且对前序任务类型有约束（补全需网格分割任务，重定向需自动绑骨任务）。

### 图像生成

图像生成是同步与异步并存的场景，需按模型版本选择：

| 模型 | 调用模式 |
|---|---|
| `wan2.6-t2i`、`z-image-turbo` | 支持 HTTP 同步 |
| `wan2.5` 及更早文生图模型 | **仅支持异步** |
| 可灵（Kling）、Vidu 系列 | 异步，通常 1–5 分钟 |

迁移旧代码时尤其要确认这一点——把仅支持异步的模型当同步调用会直接失败。

### 文档解析与字段抽取（ParseX）

ParseX 使用 `biz_id` 而非 `task_id`，状态命名也不同：`init` / `processing` / `success` / `failed`。两个易踩的坑：

- **离线批量任务**返回 `data.biz_id_list`，需对每个子任务的 `biz_id` 独立轮询；子任务的提交状态 `success` / `fail` 仅表示提交是否成功，与处理状态 `failed` 含义不同。
- **分片拉取**：`data.successful_parsing_num` 在处理中只反映进度，不能当作总数。必须等 `status = success` 后再读取该值作为分片总条数，然后用 `step_start` / `step_size` 分批取完，全部分片取完后响应才会返回 `output_format_result`。

抽取任务可通过 `parsed_file_biz_id` 复用已有解析结果，跳过重复解析。

### 非实时音视频

语音识别、音频打标、音频生成、音视频翻译等离线接口中，长音频处理走异步模式，通过任务 ID 轮询。这类接口对网络抖动敏感，务必实现重试与超时兜底，避免任务状态丢失。注意与实时音视频 API（流式 ASR、实时 TTS、AOQ SDK）区分，后者不使用轮询模式。

### 世界模型（HappyOyster）

Adventure、Directing、Acting 三套接口的任务提交与结果查询字段**各自独立**，不共享参数命名或调用流程。集成前须以各子文档为准，不要跨接口复用请求体。

## 关键参数与配置

### 请求头

| Header | 值 | 说明 |
|---|---|---|
| `Authorization` | `Bearer $DASHSCOPE_API_KEY` | 必填 |
| `Content-Type` | `application/json` | 必填 |
| `X-DashScope-Async` | `enable` | 异步开关，多数生成接口必填 |

### 任务状态枚举

DashScope 标准任务：`PENDING`（排队）→ `RUNNING`（处理中）→ `SUCCEEDED` / `FAILED`，另有 `CANCELED`、`UNKNOWN`（任务不存在或未知）。失败时返回 `code` 与 `message`，`request_id` 可用于问题溯源。

### 任务管理接口

| 操作 | 接口 | 限流 |
|---|---|---|
| 查询单个任务 | `GET /api/v1/tasks/{task_id}` | 20 QPS（账号级） |
| 批量查询 | 对应批量接口 | 同上 |
| 取消排队任务 | 对应取消接口 | — |

任务完成后数据通常保留 **24 小时**，超期需重新提交。请及时把产物 URL 转存到自有存储。

### Endpoint

推荐使用业务空间专属域名 `https://{WorkspaceId}.{region}.maas.aliyuncs.com`，性能与稳定性优于旧域名 `dashscope.aliyuncs.com`。Tripo、可灵、Vidu、MiniMax、PixVerse 等第三方模型目前仅支持华北2（北京），必须使用该地域的 API Key 与 WorkspaceId。

## 轮询策略建议

1. **带上限的退避**：初始间隔 2–5 秒，逐步拉长至 10–30 秒，设置总超时上限（视频类建议 ≥ 15 分钟）。固定高频轮询容易撞上 20 QPS 的账号级限流。
2. **合并查询**：多任务并行时用批量查询接口，而非为每个 `task_id` 起独立轮询循环。
3. **终态判定**：只对 `SUCCEEDED` / `FAILED` / `CANCELED` / `UNKNOWN` 停止轮询，`PENDING` 与 `RUNNING` 继续等待。
4. **失败重试**：区分"任务失败"（按 `code` 处理业务错误）与"查询失败"（网络抖动，重试查询即可，不要重建任务）。

## 高并发场景：用回调替代轮询

当并发任务量大、轮询逼近限流阈值时，改用事件总线 EventBridge 接收完成通知：

- **HTTP 回调 URL**：配置公网或 VPC 可达的 POST 接口。
- **RocketMQ**：适用于消息可靠性要求高的场景。

回调通知不限流，任务完成后立即推送，收到通知后只需一次查询即可取回结果，能显著降低查询 QPS 与端到端延迟。

## 常见错误速查

| 现象 | 原因 |
|---|---|
| `current user api does not support synchronous calls` | 缺少 `X-DashScope-Async: enable` |
| 查询返回 `UNKNOWN` | `task_id` 错误、跨地域查询，或已超过 24 小时保留期 |
| 跨地域调用失败 | 第三方模型仅限华北2（北京），Key 与 WorkspaceId 需匹配 |
| 解析结果缺 Markdown 文件 | 分片未取完，`output_format_result` 尚未返回 |
| 轮询被限流 | 超过 20 QPS，改用退避 + 批量查询或回调 |

## 关联主题页

- [video generation api](../api/video-generation-api.md)
- [3d generation](../api/3d-generation.md)
- [parse api overview](../api/parse-api-overview.md)
- [audio api directory](../api/audio-api-directory.md)
- [more about models](../api/more-about-models.md)
- [image generation](../api/image-generation.md)
- [world model api reference](../api/world-model-api-reference.md)



