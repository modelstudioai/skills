# 异步任务模式（提交-轮询）

异步任务模式是百炼平台处理长耗时请求的统一调用范式：客户端先向业务接口提交任务并立即拿到一个任务 ID，随后凭该 ID 反复查询状态，直到任务进入终态并取回结果。它把"发起计算"与"获取产物"解耦为两次独立的 HTTP 交互，避免长连接阻塞与网关超时，是图像生成、视频生成、3D 生成、文档解析、深度写作、播客合成等能力的共同底座。

## 为什么需要这个模式

同步请求-响应适合秒级返回的文本推理；而视频合成通常需要 1–5 分钟，可灵长图需 2–5 分钟，3D 建模与多智能体研究报告更久。这类任务若走同步链路，会同时面临连接保持成本、超时重试语义不清、失败无法定位阶段等问题。提交-轮询把任务生命周期显式化：提交只负责入队与校验，执行在服务端后台推进，客户端按自己的节奏观测进度，中途可以取消、可以断线重连、可以换一台机器继续查。

## 通用调用骨架

无论哪条产品线，流程都可归纳为三步：

```
1. POST  <业务提交端点>        → 返回任务 ID（task_id / biz_id / TaskId）
2. GET/POST <结果查询端点>     → 返回 status + output
3. status ∈ {进行中}           → 退避后回到步骤 2
   status ∈ {成功, 失败, 取消} → 读取产物 URL 或错误码，结束
```

关键约定：

- **任务 ID 是唯一句柄**。提交成功后请立刻持久化，后续查询、取消、后处理链路都依赖它。
- **不要重复提交**。同一份输入重复创建任务会重复计费并占用配额，正确做法是对已有 ID 持续轮询。
- **产物 URL 是限时签名链接**，不是长期存储地址，取回后应立即下载或转存到自有 OSS。

## 各场景中的具体形态

### 视频生成

所有视频合成接口（文生视频、图生视频、参考生视频、数字人、口型替换、动作迁移等）均为异步两步式。提交路径多为 `.../api/v1/services/aigc/video-generation/video-synthesis`，图生动作、视频换人、数字人走 `image2video/video-synthesis`。提交时必须携带请求头 `X-DashScope-Async: enable`，缺失会直接报错。返回的 `task_id` 有效期 24 小时，用 `GET` 查询直至拿到视频 URL。

### 图像生成

千问图像、万相、可灵、Vidu 等系列采用同一套异步协议，可灵通常 1–2 分钟、长图 2–5 分钟。人像风格重绘、虚拟模特、创意海报等垂直创意工具同样只有异步形态。例外是轻量模型 `z-image-turbo`，支持 HTTP 同步调用——选型时若追求低延迟单图，可优先考虑同步路径。

### 3D 生成（Tripo）

全部能力共用一个异步端点，靠请求体的 `model` 字段区分生成、贴图、分割、重拓扑、格式转换、绑骨与动画。这里的任务 ID 还承担**链路串联**职责：后处理接口通过 `original_model_task_id` 引用上游产物，网格补全只接受分割任务的 `task_id`，格式转换只接受 `original_model_task_id`。典型链路"生成 → 可绑骨检查 → 自动绑骨 → 动画重定向"，本质是把上一环的任务 ID 喂给下一环。

### 文档解析与字段抽取（ParseX）

任务 ID 命名为 `biz_id`，端点成对出现：`/parse/submit` ↔ `/parse/result`，`/extract/submit` ↔ `/extract/result`。特殊之处在于**结果分片**：查询时可传 `step_start` / `step_size` 分页拉取，任务成功后 `data.successful_parsing_num` 给出分片总数，只有全部分片取完才返回含 Markdown 文件 URL 的 `output_format_result`。抽取任务还能用 `parsed_file_biz_id` 复用已完成的解析结果，跳过重复解析。

### 深度写作（AiMiaoBi）

除标准的提交（`SubmitDeepWriteTask`）+ 查询（`GetDeepWriteTask`）外，额外提供 `RunDeepWriting` 以 SSE 事件流下发多智能体执行细节，并支持 `Cursor` 游标断点续读。这是"轮询"的一种升级形态：需要粗粒度状态就轮询，需要过程可视化就走事件流。产物通过 `GetDeepWriteTaskResult` 换取下载地址。

### 通用异步任务管理（AiMiaoBi）

面向系统预定义任务（如素材文档上传 `MaterialDocumentUpload`），提供 `SubmitAsyncTask` / `QueryAsyncTask` / `ListAsyncTasks` / `CancelAsyncTask` 四件套。独有能力是**定时执行**：提交时设置 `TaskExecuteTime`（`YYYY-MM-DD HH:mm:ss`），系统只调度到期任务；以及**中间结果**：`TaskIntermediateResult` 保存多步骤任务的阶段性输出，从暂停恢复时可据此续跑。

### 音频播客（AIPodcast）

`PodcastTaskSubmit`（`POST /podcast/task/submit`）提交，`PodcastTaskResultQuery`（`POST /podcast/task`）查询，注意查询也是 POST 而非 GET。成功后返回完整音频、文字稿及分段音频链接，**全部仅一小时有效**。账号限流 5 QPM，批量场景必须自行节流。

## 任务状态与命名差异

各产品线的状态枚举语义一致但字面不同，跨模块封装时需做映射：

| 产品线 | 进行中 | 成功 | 失败 | 其他 |
| --- | --- | --- | --- | --- |
| DashScope 通用任务 | `PENDING` / `RUNNING` | `SUCCEEDED` | `FAILED` | 取消相关状态 |
| ParseX | `init` / `processing` | 成功态 | 失败态 | — |
| 深度写作 | `queued` / `in_progress` | `completed` | `failed` | `cancelled` |
| AiMiaoBi 通用任务 | `0` 待执行 / `1` 执行中 | `2` | `4` 可重试 / `5` 不可重试 | `3` 暂停 / `6` 取消 |
| AIPodcast | `PENDING` / `RUNNING` | `SUCCEEDED` | `FAILED` | `INVALID` / `UNKNOWN` |

判定终态时建议采用白名单（明确列出成功/失败/取消），而非"非运行中即完成"，以免把未知状态误判为结束。AiMiaoBi 的 `4`（可重试失败）值得单独分支处理。

## 关键参数与配置

**提交侧**

| 项 | 说明 |
| --- | --- |
| `Authorization` | `Bearer sk-xxxx`，百炼 API Key；AiMiaoBi/AIPodcast 走 AccessKey 签名 |
| `Content-Type` | `application/json` |
| `X-DashScope-Async` | 视频生成必填 `enable` |
| `AgentKey` / `WorkspaceId` / `workspaceId` | 业务空间标识，应用类 API 必传；建议所有调用显式传入 |
| `TaskExecuteTime` | AiMiaoBi 定时执行时间，不填即立即执行 |

**查询侧**

| 项 | 说明 |
| --- | --- |
| `task_id` / `biz_id` / `TaskId` | 提交返回的任务句柄 |
| `step_start` / `step_size` | ParseX 结果分片游标与条数 |
| `Cursor` | 深度写作 SSE 事件序号，用于断点续读 |
| `Current` / `Size` | `ListAsyncTasks` 分页，默认每页 10 |

**统一查询端点**

```http
GET https://{WorkspaceId}.cn-beijing.maas.aliyuncs.com/api/v1/tasks/{task_id}
Authorization: Bearer sk-xxx
```

该端点可查询同一主账号下任意 API Key 提交的任务，跨主账号不可见。

## 轮询策略与限流

- **查询接口限流 20 QPS**，按主账号及其子账号合计。并发任务多时，务必在客户端做全局令牌桶，而不是每个任务各起一个定时器。
- **间隔按任务类型分档**：文本向量类可短；图像类建议秒级起步；视频、3D、深度写作应从更长间隔开始并逐步退避（如指数退避封顶）。
- **设置总超时上限**，超过预期耗时上限后主动放弃并告警，避免僵尸轮询长期占用配额。
- **优先使用 SDK**：文生图、文生视频等模型的 DashScope SDK 已内置轮询逻辑，无需手写循环。

## 用回调替代轮询

任务完成事件会上报到事件总线 EventBridge，再路由到配置的 HTTP 回调 URL 或 RocketMQ

## 关联主题页

- [video generation api](../api/video-generation-api.md)
- [image generation](../api/image-generation.md)
- [3d generation](../api/3d-generation.md)
- [parse api overview](../api/parse-api-overview.md)
- [more about models](../api/more-about-models.md)
- [agent development api aimiaobi 2023 08 01 dir common interface 535845e1bccdcc5f](../guides/agent-development-api-aimiaobi-2023-08-01-dir-common-interface-535845e1bccdcc5f.md)
- [agent development api aimiaobi 2023 08 01 dir deep writing](../guides/agent-development-api-aimiaobi-2023-08-01-dir-deep-writing.md)
- [agent development official application aipodcast](../guides/agent-development-official-application-aipodcast.md)


