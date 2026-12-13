# 异步任务提交与轮询

异步任务提交与轮询是百炼平台长耗时能力的统一调用范式：客户端先提交请求换取一个任务标识（`task_id` / `biz_id` / `TaskId`），服务端后台执行，客户端再按标识查询任务状态，直到进入终态后读取结果。凡是单次推理耗时超过 HTTP 连接合理等待时间的能力（视频生成、3D 生成、录音文件转写、文档解析、批量分析等），都采用这一模式而非同步返回。

## 通用调用模式

```
提交任务 ──► 拿到任务 ID（立即返回，不含结果）
        ──► 按 ID 查询状态
              ├─ 未完成（排队/执行中）→ 退避后继续查询
              ├─ 成功 → 读取结果字段或结果文件 URL
              └─ 失败/取消 → 按 code / message 处理
```

以 DashScope 模型接口为例（视频生成）：

```bash
# 1. 提交
curl --location 'https://{WorkspaceId}.cn-beijing.maas.aliyuncs.com/api/v1/services/aigc/video-generation/video-synthesis' \
  -H 'X-DashScope-Async: enable' \
  -H "Authorization: Bearer $DASHSCOPE_API_KEY" \
  -H 'Content-Type: application/json' \
  -d '{"model":"<模型名>","input":{"prompt":"..."},"parameters":{}}'
# → output.task_id / output.task_status = PENDING

# 2. 轮询
curl 'https://{WorkspaceId}.cn-beijing.maas.aliyuncs.com/api/v1/tasks/{task_id}' \
  -H "Authorization: Bearer $DASHSCOPE_API_KEY"
```

三个要点：**提交与查询是两个接口**；`X-DashScope-Async: enable` 请求头在纯异步接口上必填（缺失会报 `current user api does not support synchronous calls`）；模型、Endpoint、API Key 必须同地域，任务也只能在同一主账号下查询。

## 在不同场景中的用法

| 场景 | 提交入口 | 任务标识 | 结果获取方式 |
| --- | --- | --- | --- |
| 视频生成/编辑、数字人 | `/api/v1/services/aigc/video-generation/video-synthesis` 等 | `output.task_id` | 查询接口返回视频 URL |
| 图像生成（传统异步接口） | 文生图/图生图 V2 等异步路径 | `task_id` | 查询接口返回图片 URL；部分新模型走同步 `messages` 接口 |
| 3D 生成（Tripo） | `/api/v1/services/aigc/video-generation/3d-generation` | `output.task_id` | 模型文件 URL；后处理任务用 `input.original_model_task_id` 串联 |
| 录音文件转写（Filetrans / Fun-ASR / Paraformer） | `/api/v1/services/audio/asr/transcription` | `task_id` | 查询返回 `transcription_url`，需再下载 JSON |
| 文档解析 / 字段抽取（ParseX） | `/parse/submit`、`/extract/submit` | `data.biz_id`（离线为 `biz_id_list`） | POST `/parse/result`、`/extract/result` 读取 `data` |
| 全妙 AiMiaoBi 预定义任务 | `SubmitAsyncTask` | `Data.TaskId` | `QueryAsyncTask` / `ListAsyncTasks` |
| 轻应用标签挖掘 / 企业 VOC | `submitTagMiningAnalysisTask`、`submitEnterpriseVocAnalysisTask` | 任务 ID | `getXxxAnalysisTask` 查状态，再 `listDetail` / `export` 拉明细 |

场景差异需要注意：

- **视频/图像/3D**：同一套 HTTP 协议下用 `model` 区分模型，异步语义完全一致；3D 与视频编辑类任务耗时可达数分钟到十几分钟，轮询间隔应显著拉长。
- **3D 流水线**：后处理与动画接口通过 `input.original_model_task_id` 引用前序任务，因此上游 `task_id` 必须在有效期内（24 小时）使用，或改用 `input.model_url` 传公网文件。
- **ParseX**：不是 DashScope 任务体系，查询是 **POST + JSON**，状态字段是 `data.status`；抽取任务可用 `parsed_file_biz_id` 复用已完成的解析结果，避免重复解析。离线批量提交返回 ID 列表，需逐个轮询。
- **语音转写**：结果是「二级下载」——查询成功只拿到 `transcription_url`，还要再发一次 HTTP 下载。
- **应用类异步任务**：AiMiaoBi 用 `AgentKey` 做租户隔离、`TaskCode` 指定任务定义、`TaskParam` 传 JSON 字符串，还支持 `TaskExecuteTime` 定时执行；轻应用提供 `batchQueryTaskStatus`、`batchCancelTasks` 做批量管理，并可用 `batchTask=true` 走 Batch API（费用减半、时效 24 小时内）。

## 关键参数与配置

### 提交侧

| 参数 | 位置 | 说明 |
| --- | --- | --- |
| `X-DashScope-Async: enable` | Header | DashScope 异步开关，纯异步接口必填 |
| `Authorization: Bearer $DASHSCOPE_API_KEY` | Header | 与 Endpoint 同地域的 API Key |
| `model` | Body | 模型 ID，第三方模型带前缀（如 `Tripo/`、`kling/`） |
| `input` / `parameters` | Body | 素材与规格；异步与否不改变这两个结构 |
| `AgentKey` / `TaskCode` / `TaskParam` / `TaskExecuteTime` | Body | AiMiaoBi 异步任务专用 |
| `batchTask` | Body | 轻应用分析任务走 Batch API，降本但延迟至 24 小时内 |

### 查询侧与状态枚举

| 体系 | 查询方式 | 未完成 | 成功 | 失败/其他 |
| --- | --- | --- | --- | --- |
| DashScope 任务 | `GET /api/v1/tasks/{task_id}` | `PENDING`、`RUNNING` | `SUCCEEDED` | `FAILED`、`CANCELED`、`UNKNOWN` |
| ParseX | `POST /parse/result`（传 `biz_id`） | `init`、`processing` | `success` | `failed` |
| AiMiaoBi | `QueryAsyncTask`（`AgentKey`+`TaskId`） | 0 待执行、1 执行中、3 暂停 | 2 | 4 可重试失败、5 不可重试失败、6 取消 |

其他约束：

- **有效期**：DashScope 任务与 `task_id` 通常保留 **24 小时**（以具体模型文档为准），超时清理，结果 URL 同样有时效，成功后应及时转存。
- **查询限流**：`/api/v1/tasks/{task_id}` 为 **20 QPS**，按阿里云主账号计（含子账号）。可查同主账号下任意 Key 提交的任务，不能跨主账号。
- **取消**：仅对**排队中尚未开始处理**的任务有效；AiMiaoBi 的 `CancelAsyncTask` 返回 boolean，轻应用另有批量取消。
- **部分成功**：多子任务任务中只要有一个子任务成功，整体即标记成功，失败子任务的错误在 `output` 中体现——不要只看总状态。
- **排查字段**：失败响应含 `code`、`message`、`request_id`；AiMiaoBi 另有 `TaskErrorMessage`、`TaskRetryCount`、`TaskProgressMessage`、`TaskIntermediateResult`（状态 3 暂停时可据此续跑）。

## 工程实践建议

1. **持久化任务 ID**：提交成功后立即落库，进程重启也能恢复轮询；不要因为超时或异常就重复提交，重复创建会重复计费。
2. **按任务类型设定轮询间隔**：文本向量等快任务可短间隔；图像生成建议秒级起步并指数退避；视频生成、3D、视频编辑（5–10 分钟）建议 10 秒以上并设最大等待时长。带上限的退避能避免撞上 20 QPS 限流。
3. **把"未知中间态"当未完成**：ParseX 的 `init`、DashScope 的 `UNKNOWN`、AiMiaoBi 的 0/1/3 都不应直接判失败；只对明确的终态退出循环。
4. **高并发优先用完成通知而非轮询**：百炼异步任务已接入 EventBridge，可路由到 HTTP 回调 URL 或 RocketMQ，收到事件后解析 `task_id` 只查一次结果——不限流、实时性高、不占业务资源，代价是接入更复杂且 EventBridge 单独计费。
5. **低并发直接用 SDK**：文生图、文生视频等 DashScope SDK 已内置轮询逻辑，无需自行实现状态机。
6. **批量场景用批量接口**：轻应用的 `batchQueryTaskStatus`、DashScope 的批量查询接口，比 N 次单查更省配额。
7. **结果落地**：成功返回的多为带时效的 URL（视频、图片、模型文件、`transcription_url`），应在拿到后立即下载转存到自有存储。

## 关联主题页

- [video generation api](../api/video-generation-api.md)
- [image generation](../api/image-generation.md)
- [3d generation](../api/3d-generation.md)
- [parse api overview](../api/parse-api-overview.md)
- [audio api directory speech recognition api reference](../api/audio-api-directory-speech-recognition-api-reference.md)
- [more about models](../api/more-about-models.md)
- [agent development api aimiaobi 2023 08 01 dir common interface 535845e1bccdcc5f](../guides/agent-development-api-aimiaobi-2023-08-01-dir-common-interface-535845e1bccdcc5f.md)
- [agent development api quanmiaolightapp 2024 08 01 dir other](../guides/agent-development-api-quanmiaolightapp-2024-08-01-dir-other.md)


