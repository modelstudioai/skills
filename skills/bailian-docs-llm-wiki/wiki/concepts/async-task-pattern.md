# 异步任务调用模式

异步任务调用模式是百炼平台针对耗时型生成任务（视频、3D、部分图像与音频处理）采用的统一调用范式：客户端先提交请求创建任务并立即获得 `task_id`，随后通过查询接口轮询或接收回调获取最终结果。该模式将"请求提交"与"结果获取"解耦，避免长连接超时，适用于单次执行耗时数十秒到数分钟的场景。

## 核心流程

所有采用该模式的 API 遵循相同的两步式协议：

1. **创建任务**：向模型对应的 endpoint 发送 POST 请求，响应中返回 `task_id`（不返回生成结果）。
2. **获取结果**：使用 `task_id` 发送 GET 请求查询任务状态，直到状态变为终态后读取输出（如视频 URL、3D 模型文件等）。

任务状态机为：`PENDING → RUNNING → SUCCEEDED / FAILED / UNKNOWN`。

关键约束：

- `task_id` 及任务结果通常保留 **24 小时**，过期后无法查询，请及时下载产物。
- 任务查询接口限流 **20 QPS**（账号维度），高频轮询会触发限流。
- 请勿对同一输入重复创建任务；拿到 `task_id` 后应复用查询而非重新提交。

## 在各场景中的使用

### 视频生成

所有视频生成 API（万相、HappyHorse、爱诗、可灵、Vidu、MiniMax、VideoRetalk 等）**只支持异步调用**，单次任务通常耗时 1–5 分钟。不同模型系列共用两步流程，但 endpoint 路径有差异：多数任务走 `video-generation/video-synthesis`，万相早期首尾帧生视频、图生动作、数字人等走 `image2video/video-synthesis`。部分能力有并发限制（如 VideoRetalk 同时仅允许 1 个任务运行）。详见 [video generation api](../api/video-generation-api.md)。

### 3D 生成（Tripo）

Tripo 全系列（建模、贴图、分割、重拓扑、格式转换、绑骨、动画重定向）共用同一个异步端点，通过 `model` 字段区分能力。**HTTP 调用必须携带请求头 `X-DashScope-Async: enable`**，缺失会报错 `current user api does not support synchronous calls`。后处理任务可直接引用上游任务的 `task_id` 作为输入，形成"生成 → 检查 → 绑骨 → 动画"的链式流水线。仅限华北2（北京）地域。详见 [3d generation](../api/3d-generation.md)。

### 图像生成

图像生成 API 分为同步与异步两类，需按模型选择：轻量快速模型（如 Z-Image、部分文生图 turbo 版）可同步返回；耗时较长的任务（如可灵长图生成，约 2–5 分钟）采用异步模式。调用前请确认目标模型的调用方式，不要假设同系列模型行为一致。详见 [image generation](../api/image-generation.md)。

### 非实时音视频

语音识别（离线转写）、音频打标、音频生成、音视频翻译等非实时接口普遍采用异步模式：提交任务后凭 `task_id` 轮询结果。需要低延迟的实时流式场景应改用实时音视频 API，不适用本模式。详见 [audio api directory](../api/audio-api-directory.md)。

### Batch 与调优等长任务

文件管理 API 上传的训练/批处理文件（`purpose` 为 `fine-tune` / `batch`）用于发起模型调优和 Batch 任务，这类长任务同样基于任务 ID 跟踪进度。详见 [file management api](../api/file-management-api.md)。

## 关键参数与配置

| 项目 | 说明 |
|---|---|
| `X-DashScope-Async: enable` | 请求头，声明异步调用；Tripo 等仅支持异步的接口必填 |
| `task_id` | 创建任务返回的唯一标识，用于查询、取消及作为下游任务输入；有效期 24 小时 |
| `Authorization: Bearer $DASHSCOPE_API_KEY` | 鉴权头，需与目标地域匹配（如 Tripo 仅限北京地域 Key） |
| `model` | 指定具体模型/能力，同一端点下区分任务类型 |
| 查询限流 | 20 QPS（账号维度），建议轮询间隔 ≥ 数秒并做退避 |

## 结果通知：替代轮询

为避免频繁轮询触发限流，平台支持通过 **HTTP 回调 URL** 或 **RocketMQ**（基于事件总线 EventBridge）接收任务完成通知。收到通知后仅需一次查询即可获取结果，适合高并发或批量任务场景。

平台还提供统一的异步任务管理接口，支持：

- 单任务状态查询
- 批量状态查询
- 取消排队中（PENDING）的任务

详见 [more about models](../api/more-about-models.md) 中的异步任务管理与任务完成通知章节。

## 开发者实践建议

- **轮询策略**：采用递增间隔（如 5s → 10s → 30s），设置总超时上限；优先使用回调/MQ 通知。
- **及时持久化产物**：结果 URL 与 `task_id` 仅保留 24 小时，任务成功后立即下载或转存至自有存储（如阿里云 OSS）。
- **幂等与去重**：记录已提交的 `task_id`，失败重试前先查询原任务状态，避免重复计费。
- **错误处理**：区分 `FAILED`（业务失败，检查错误信息）与 `UNKNOWN`（状态未知，可重试查询），并对限流响应做退避重试。
- **地域校验**：调用前确认模型的地域限制与 API Key 归属，跨地域调用会直接失败。

## 关联主题页

- [video generation api](../api/video-generation-api.md)
- [image generation](../api/image-generation.md)
- [3d generation](../api/3d-generation.md)
- [more about models](../api/more-about-models.md)
- [file management api](../api/file-management-api.md)
- [audio api directory](../api/audio-api-directory.md)


