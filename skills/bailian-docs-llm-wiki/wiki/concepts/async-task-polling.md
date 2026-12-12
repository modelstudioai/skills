# 异步任务与轮询调用模式

异步任务与轮询调用模式是百炼平台长耗时能力的统一调用范式：客户端先提交请求拿到任务标识（如 `task_id`、`biz_id`、`ingestionId`、`TaskId`），服务端后台执行，客户端再凭该标识周期性查询任务状态，直到进入终态后取回结果。视频生成、3D 生成、文档解析、知识库导入等耗时从数秒到数分钟的能力，几乎全部采用这一模式。

## 通用流程

```
提交任务 (POST)  ──►  返回任务 ID + 初始状态 (PENDING)
                            │
                            ▼
                  查询任务 (GET/POST) ◄──┐
                            │            │ 非终态：等待后重试
                  PENDING / RUNNING ─────┘
                            │
                  SUCCEEDED / FAILED / CANCELED
                            │
                            ▼
                  取结果 URL / 结构化数据 / 错误码
```

三个要点：

1. **提交响应不含业务结果**，只含任务 ID 与状态，不要按同步接口的写法直接解析 `output`。
2. **终态判定必须显式枚举**，不能靠"响应里没有结果"或"计数为 0"来判断失败。
3. **任务 ID 是后续一切操作的句柄**：查询、取消、串联下游任务、拉取明细分页都依赖它，提交后应立即持久化。

## 各场景中的落地形态

| 场景 | 提交 | 查询 | 任务标识 |
| --- | --- | --- | --- |
| 视频生成（万相 / HappyWan / PixVerse / Kling / Vidu / MiniMax 等） | `POST /api/v1/services/aigc/video-generation/...` | `GET /api/v1/tasks/{task_id}` | `output.task_id` |
| 图像生成（万相、部分千问接口、创意工具） | 各能力独立端点 | 同上 | `output.task_id` |
| 3D 生成（Tripo 全系） | 统一端点 `POST /api/v1/services/aigc/video-generation/3d-generation`，用 `model` 区分能力 | 同上 | `output.task_id` |
| 文档解析 / 字段抽取（ParseX） | `/parse/submit`、`/extract/submit` | `/parse/result`、`/extract/result` | `biz_id` |
| 知识库同步任务（RAG Sync Jobs） | `POST /api/v1/indices/rag/index/job/create` | `GET /api/v1/indices/rag/index_job/status` | `ingestionId`（+ `pipelineId`） |
| AI 妙笔异步任务 | `SubmitAsyncTask` | `QueryAsyncTask` / `ListAsyncTasks` | `Data.TaskId` |
| 百炼轻应用分析任务 | `submitTagMiningAnalysisTask`、`submitEnterpriseVocAnalysisTask` | `getTagMiningAnalysisTask`、`getEnterpriseVocAnalysisTask`、`batchQueryTaskStatus` | `taskId` |

### 视频与图像生成

视频生成除少数检测类接口（如 `wan2.2-s2v-detect`）外**全部为异步**；图像生成则是同步/异步混合，千问部分接口可走 OpenAI 兼容协议同步返回，万相与创意工具多为异步。接入前务必按目标模型文档确认协议，不要按"图像=同步、视频=异步"想当然。

### 3D 生成：任务 ID 串联的流水线

Tripo 把"生成 → 分割 → 补全/重拓扑 → 贴图 → 格式转换"和"RigCheck → AutoRig → AnimationRetarget"拆成多个异步任务，下游任务通过 `original_model_task_id`、`seg_task_id` 引用上游任务。**必须等上游任务 `SUCCEEDED` 后再提交下游**，且部分能力只接受任务 ID（如 `Tripo-ConvertFormat` 仅支持 `original_model_task_id`，`Tripo-MeshCompletion` 仅接受分割任务 ID），不接受外部 URL。

### ParseX：解析结果可复用

抽取任务除 `file_url`、`batch_job_url` 外，还可传 `parsed_file_biz_id` 复用**已完成**的解析任务结果，避免重复解析同一文件。这同样是"上游终态 → 下游输入"的链式用法。

### 知识库导入：双键查询

RAG 同步任务的查询接口要求 `index_id`（提交响应的 `pipelineId`）与 `job_id`（`ingestionId`）**同时传入**，缺一报错。结果通过 `rows[]` 分页返回逐文档状态，需配合 `page_number` / `page_size` 遍历。

## 关键参数与配置

### 请求头

| Header | 说明 |
| --- | --- |
| `Authorization: Bearer $DASHSCOPE_API_KEY` | 必填，API Key 需与模型、Endpoint 同地域 |
| `Content-Type: application/json` | 必填 |
| `X-DashScope-Async: enable` | DashScope 异步接口必填；缺失会报 `current user api does not support synchronous calls` |

### 任务状态枚举对照

| 体系 | 进行中 | 成功终态 | 其他终态 |
| --- | --- | --- | --- |
| DashScope 模型任务 | `PENDING`、`RUNNING` | `SUCCEEDED` | `FAILED`；3D 另有 `CANCELED`、`UNKNOWN` |
| RAG 同步任务 | `PENDING`、`RUNNING` | `COMPLETED` | 逐文档状态见 `rows[].code` |
| AI 妙笔 `TaskStatus` | `0` 待执行、`1` 执行中 | `2` | `3` 暂停、`4` 失败可重试、`5` 失败不可重试、`6` 取消 |

妙笔的终态是 `2 / 5 / 6`；`4` 表示可重试，配合 `TaskRetryCount` 判断是否放弃；`3`（暂停）可凭 `TaskIntermediateResult` 的分步输出续跑。轻应用接口判断成功应以 `success` / `httpStatusCode` 为准，而非 `code`（成功码写法在不同接口间不一致）。

### 查询限流与结果保留

- 任务查询接口限流 **20 QPS**，按主账号及其子账号合计计算——批量轮询时这是最容易踩到的天花板。
- 可查询当前 API Key 所属**主账号下的全部任务**（含其他 Key 提交的），但不能跨主账号查询。
- 任务结果通常保留 **24 小时**（以具体任务 API 文档为准），到期自动清理。生成物的下载 URL 同样有时效，拿到后应尽快转存到自有存储。

### 多子任务的部分成功

批量出图/出视频场景下，**只要有一个子任务成功，整体状态即为 `SUCCEEDED`**。因此终态为成功不等于全部成功，必须逐项检查子任务的 `code` / `message`，否则会把部分失败当成全量成功。

### 用回调替代轮询

高频任务场景可通过 EventBridge 将任务完成事件推送到 **HTTP 回调 URL 或 RocketMQ**（参见"通过 HTTP 回调 URL 或 MQ 接收异步任务完成通知"），避免大量空轮询占用查询配额。轮询仍建议保留为兜底手段。

### 取消与批量管理

- DashScope 侧提供异步任务查询、批量查询与取消能力。
- 妙笔：`CancelAsyncTask`（仅对未完成任务有效）、`ListAsyncTasks`（按 `TaskStatusList`、`TaskCode`、创建时间区间过滤 + 分页）。
- 轻应用：`cancelAsyncTask`、`batchCancelTasks`、`batchQueryTaskStatus`，另有 `getTaskExecutionStatistics` 查看运行/排队/完成数与 TPM，适合做队列水位监控。

## 轮询实现建议

```python
import time, requests

TERMINAL = {"SUCCEEDED", "FAILED", "CANCELED", "UNKNOWN"}

def wait_task(base_url, task_id, api_key, timeout=1800):
    deadline = time.time() + timeout
    interval = 2
    while time.time() < deadline:
        r = requests.get(f"{base_url}/api/v1/tasks/{task_id}",
                         headers={"Authorization": f"Bearer {api_key}"})
        out = r.json().get("output", {})
        status = out.get("task_status")
        if status in TERMINAL:
            return out                      # 失败时含 code / message
        time.sleep(interval)
        interval = min(interval * 1.5, 15)  # 退避，上限 15s
    raise TimeoutError(task_id)
```

- **间隔与退避**：起步 1–3 秒，指数退避到 10–15 秒封顶；视频/3D 任务可直接用更长间隔。
- **全局超时**：客户端必须自设上限，不要无限轮询。
- **并发控制**：多任务并行时用统一调度器 + 令牌桶把总查询 QPS 压在 20 以下，或改用批量查询接口。
- **可恢复**：任务 ID 落库，进程重启后继续轮询，而不是重新提交（重复提交会重复计费）。
- **排障**：失败时记录 `code`、`message` 与 `request_id`，工单排查以 `request_id` 为准。
- **结果拉取**：明细类结果（轻应用 `listAnalysisTagDetailByTaskId`、RAG `rows[]`）需分页遍历；导出类接口（`exportAnalysisTagDetailByTaskId`）返回的临时下载 URL 也要及时下载。

## 常见坑

- 漏传 `X-DashScope-Async: enable`，被服务端判定为同步调用而报错。
- 把提交响应当最终结果解析，取不到图片/视频 URL。
- 用 `total_count == 0` 判断任务为空——RAG 任务进行中该值可能为 0。
- 上游任务尚未 `SUCCEEDED` 就提交下游（3D 后处理、ParseX 复用 `parsed_file_biz_id`），导致引用无效。
- 跨地域拼接 Endpoint 或使用其他地域的 API Key；第三方模型（PixVerse / Kling / Vidu / MiniMax / Tripo）还需先在控制台开通且多仅支持华北2（北京）。
- 超过 24 小时后才来取结果，任务已被清理。
- 轻应用接口路径大小写不统一（`GenerateBroadcastNews` 为首字母大写，其余为小驼峰），拼 URL 时不要统一转换。

## 关联主题页

- [video generation api](../api/video-generation-api.md)
- [image generation](../api/image-generation.md)
- [3d generation](../api/3d-generation.md)
- [parse api overview](../api/parse-api-overview.md)
- [more about models](../api/more-about-models.md)
- [rag api rag api sync jobs](../api/rag-api-rag-api-sync-jobs.md)
- [agent development api aimiaobi 2023 08 01 dir common interface 535845e1bccdcc5f](../guides/agent-development-api-aimiaobi-2023-08-01-dir-common-interface-535845e1bccdcc5f.md)
- [agent development api quanmiaolightapp 2024 08 01 dir other](../guides/agent-development-api-quanmiaolightapp-2024-08-01-dir-other.md)


