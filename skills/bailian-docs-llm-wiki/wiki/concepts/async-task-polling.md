# 异步任务与轮询

异步任务与轮询是百炼平台处理耗时推理请求的标准调用模式：客户端先提交任务获取唯一标识（`task_id` 或 `biz_id`），随后周期性查询该标识对应的状态，直到任务完成并取回结果。图像生成、视频生成、3D 生成、文档解析以及大部分非实时音视频处理均只支持这一模式，不提供同步返回。

## 为什么需要异步

这类任务的典型耗时从数秒到数分钟不等（视频生成通常 1–5 分钟，可灵长图生成约 2–5 分钟），远超 HTTP 连接的合理等待窗口。平台将"提交"与"取结果"拆成两个独立请求，避免长连接超时，同时让客户端可以并发提交多个任务后统一收敛结果。

部分接口对此有强约束：Tripo 3D 生成若缺失 `X-DashScope-Async: enable` 请求头，会直接报错 `current user api does not support synchronous calls`；万相旧版专用模型（`wanx-v1`、涂鸦作画、局部重绘）也仅支持异步调用。

## 通用调用流程

```
1. POST 提交任务  →  返回 task_id / biz_id + 初始状态
2. GET/POST 查询  →  状态为进行中则继续等待，退避重试
3. 状态终态       →  SUCCEEDED 读取输出 URL；FAILED 按 code/message 处理
```

关键原则：**拿到 ID 后只轮询，不要重复创建任务**。重复提交会重复计费并占用并发配额。

### 各场景的端点与标识

| 场景 | 提交入口 | 标识字段 | 查询方式 |
|------|---------|---------|---------|
| 视频生成 | `/api/v1/services/aigc/video-generation/video-synthesis` | `output.task_id` | `GET /api/v1/tasks/{task_id}` |
| 3D 生成（Tripo） | `/api/v1/services/aigc/video-generation/3d-generation` | `output.task_id` | `GET /api/v1/tasks/{task_id}` |
| 图像生成 | 各模型对应路径 | `output.task_id` | `GET /api/v1/tasks/{task_id}` |
| 文档解析（ParseX） | `/api/v2/apps/parse-x/parse/submit` | `biz_id` / `biz_id_list` | `POST .../parse/result` |
| 字段抽取（ParseX） | `/api/v2/apps/parse-x/extract/submit` | `biz_id` | `POST .../extract/result` |
| 非实时音视频 | 各子模块路径 | Task ID | 对应查询接口 |

模型类任务共用统一的异步任务管理端点：

```http
GET https://{WorkspaceId}.cn-beijing.maas.aliyuncs.com/api/v1/tasks/{task_id}
Authorization: Bearer $DASHSCOPE_API_KEY
```

ParseX 走独立的 v2 应用网关，全部使用 POST，且仅支持 HTTPS。

## 状态机

两套体系的状态枚举不同，注意区分大小写：

**模型类任务（DashScope）**

`PENDING` → `RUNNING` → `SUCCEEDED` / `FAILED`

Tripo 额外定义了 `CANCELED` 和 `UNKNOWN`。失败时响应携带 `code` 与 `message`。

**ParseX 任务**

`data.status` 为 `init` / `processing` 时继续轮询，`success` 时读取结果，`failed` 时按错误码处理。

文档解析还有一层分片拉取：任务成功后需通过 `step_start` / `step_size` 分批取完 `layouts`（文档）或 `segments`（音视频），全部分片取完后响应才返回 `output_format_result`（含 Markdown 下载 URL）。只看 `status=success` 就认为拿全了结果，是常见误用。

## 关键参数与限制

| 项目 | 值 | 说明 |
|------|-----|------|
| `X-DashScope-Async` | `enable` | 模型类异步调用必需请求头 |
| `task_id` 有效期 | 24 小时 | 超时数据自动清理，需及时下载产物 |
| 查询接口限流 | 20 QPS | 账号维度，所有 API Key 共享 |
| ParseX 解析结果保留期 | 7 天 | 期内可通过 `parsed_file_biz_id` 复用给抽取接口 |
| 离线批量子任务上限 | 200 条 | 每个 `biz_id` 需独立轮询 |
| 上传文件临时 URL | 48 小时 | 与指定模型绑定，不可跨模型共享 |

任务查询可覆盖同一主账号下所有 API Key 提交的任务，但地域隔离依然生效——北京地域的 Key 无法查询其他地域的任务。

## 轮询策略建议

- **带退避上限的间隔轮询**。视频、3D 这类分钟级任务，起始间隔可设 3–5 秒，逐步拉长到 10–15 秒，并设置总超时兜底。
- **控制并发查询总量**。20 QPS 是账号级共享额度，大批量任务同时轮询很容易触顶。建议在客户端做统一的查询调度器，而非每个任务起一个独立轮询循环。
- **优先使用 SDK**。DashScope SDK 封装了重试、签名与状态查询逻辑，比手写轮询更稳妥。高并发场景下配合连接复用配置（Java SDK `connectionPoolSize` 默认 32，`maximumAsyncRequests` 需 ≤ 该值）。

## 回调通知：替代轮询的方案

大规模或对实时性敏感的场景，可通过事件总线 EventBridge 配置 HTTP 回调 URL 或 RocketMQ 接收完成通知，收到后只需一次查询即可取回结果。

两种方案的取舍：

| 维度 | 轮询 | 回调 |
|------|------|------|
| 限流 | 受 20 QPS 约束 | 不限流 |
| 接入成本 | 无需额外配置 | 需配置事件总线 |
| 费用 | 无额外费用 | 产生事件总线费用 |
| 适用规模 | 中小批量 | 高并发、大规模 |

## 任务链式依赖

3D 生成的后处理与动画接口支持用前序任务的 `task_id` 作为输入（`original_model_task_id`），系统自动取其输出模型。此时有两个硬性前提：**前序任务必须已成功**，且**账号必须一致**，否则返回 400。

典型链路：生成 → （可选）分割 → 补全/重拓扑 → 格式转换；动画链路：RigCheck → AutoRig → AnimationRetarget。链式调用意味着每一环都要等到上一环终态成功才能提交，整体耗时是各环节之和，编排时需预留足够的时间预算，并注意 24 小时的 `task_id` 有效期。

ParseX 也有类似的复用机制：音视频先经文档解析，再通过 `parsed_file_biz_id` 传给字段抽取接口（抽取本身不支持音视频输入），需在 7 天保留期内完成。

## 常见陷阱

- 拿到 `task_id` 后因超时或异常重新提交任务，导致重复计费。正确做法是持久化 `task_id` 后继续查询。
- 任务成功但未及时下载产物，24 小时后 URL 失效。生成结果应转存到自有存储（如阿里云 OSS）。
- 混淆两套状态枚举，用 `SUCCEEDED` 去判断 ParseX 的 `success`。
- 跨地域调用：模型、Endpoint URL 与 API Key 必须属于同一地域，Tripo、PixVerse、Vidu、MiniMax 等仅限北京地域。
- 忽略并发配额：不同模型的 QPS 与并发任务数独立计算，个别能力限制极严（如 VideoRetalk 同时处理任务数为 1），需在控制台确认账号额度。

## 关联主题页

- [video generation api](../api/video-generation-api.md)
- [3d generation](../api/3d-generation.md)
- [parse api overview](../api/parse-api-overview.md)
- [audio api directory](../api/audio-api-directory.md)
- [more about models](../api/more-about-models.md)
- [image generation](../api/image-generation.md)


