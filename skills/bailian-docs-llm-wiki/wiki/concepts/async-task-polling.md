# 异步任务与轮询

异步任务与轮询是百炼平台长耗时能力的统一调用范式：客户端先提交任务并立即拿到一个任务 ID，随后按一定间隔查询任务状态，直到任务进入终态再取回结果。视频生成、图像生成、3D 生成、录音文件转写、文档解析、知识库导入等能力都遵循「提交 → 拿 ID → 轮询 → 取结果」这一模式，只是任务 ID 的字段名和查询接口路径各有不同。

## 为什么需要异步

这类任务的执行时间从数秒到数分钟不等（例如可灵长图生成约 2–5 分钟，视频生成通常更久），远超 HTTP 长连接的合理超时范围。异步化后：

- 提交接口秒级返回，不占用连接、不受网关超时影响；
- 任务在服务端排队执行，客户端可自由控制查询节奏；
- 任务 ID 可持久化，进程重启后仍能续查，无需重复提交（重复提交会重复计费）。

## 通用调用流程

以 DashScope 模型 API（图像/视频/3D/语音转写）为例：

**1）提交任务**——必须带 `X-DashScope-Async: enable` 请求头。

```bash
curl -X POST 'https://{WorkspaceId}.cn-beijing.maas.aliyuncs.com/api/v1/services/aigc/video-generation/3d-generation' \
  -H 'X-DashScope-Async: enable' \
  -H "Authorization: Bearer $DASHSCOPE_API_KEY" \
  -H 'Content-Type: application/json' \
  -d '{"model":"Tripo/Tripo-H3.1","input":{"prompt":"一只可爱的猫"}}'
```

返回 `output.task_id` 与 `output.task_status`（初始 `PENDING`）。

**2）轮询任务**

```http
GET https://{WorkspaceId}.cn-beijing.maas.aliyuncs.com/api/v1/tasks/{task_id}
Authorization: Bearer sk-xxx
```

**3）取回结果**——`SUCCEEDED` 后从 `output` 中读取结果 URL 或结构化数据，并尽快下载落盘。

```python
import time, requests

TERMINAL = {"SUCCEEDED", "FAILED", "CANCELED", "UNKNOWN"}

def wait(task_id, base_url, key, interval=5, timeout=1800):
    deadline = time.time() + timeout
    while time.time() < deadline:
        r = requests.get(f"{base_url}/api/v1/tasks/{task_id}",
                         headers={"Authorization": f"Bearer {key}"}).json()
        status = r["output"]["task_status"]
        if status in TERMINAL:
            return r
        time.sleep(interval)   # 建议按任务类型调整，可加指数退避
    raise TimeoutError(task_id)
```

## 各场景中的形态对照

| 场景 | 提交接口 | 任务 ID 字段 | 查询方式 | 终态/结果 |
| --- | --- | --- | --- | --- |
| 视频生成（万相 / HappyWan / Kling / Vidu 等） | `POST .../video-generation/video-synthesis` 等 | `output.task_id` | `GET /api/v1/tasks/{task_id}` | `SUCCEEDED` 后取视频 URL |
| 图像生成（万相 / 千问 / Z-Image / 可灵） | 异步 HTTP 或 SDK；部分模型支持同步 | `output.task_id` | 同上 | 图片 URL；长图任务耗时数分钟 |
| 3D 生成（Tripo 全系列） | `POST .../video-generation/3d-generation`，`model` 区分能力 | `output.task_id` | 同上 | 模型/贴图/动画产物 URL |
| 录音文件转写（Filetrans / Fun-ASR / Paraformer） | `POST /api/v1/services/audio/asr/transcription` | `output.task_id` | 同上 | 「提交—轮询—下载」，结果为转写文件 URL |
| ParseX 文档解析 / 字段抽取 | `POST /api/v2/apps/parse-x/parse/submit`、`/extract/submit` | `data.biz_id`；离线批量为 `data.biz_id_list[]` | `POST /parse/result`、`/extract/result` | `data.status` + `layouts` / `segments` / 抽取字段 |
| 知识库同步任务（RAG 导入） | `POST /api/v1/indices/rag/index/job/create` | `data.ingestionId`（配合 `pipelineId`） | `GET /api/v1/indices/rag/index_job/status?index_id=&job_id=` | `ingestion_status=COMPLETED`，`rows` 给出逐文档结果 |
| 通义音频播客 AIPodcast | `PodcastTaskSubmit` | `taskId` | `PodcastTaskResultQuery` | `taskStatus` 终态后取 `resultUrl` |
| 妙策 AiMiaoBi 选题/聚类 | `SubmitDocClusterTask` 等 `Submit*` | `Data.TaskId` | 对应 `Get*` 接口（需带 `AgentKey`） | `Data.Topics[]` / 各视角 `*Result` |
| 异步任务管理 | — | `task_id` | 单个/批量查询、取消排队中任务 | 通用管理能力，与模型解耦 |

> 命名差异是接入时最常见的坑：DashScope 模型 API 用 `task_id`，ParseX 用 `biz_id`，RAG 用 `ingestionId` + `index_id` 双参数，OpenAPI 类应用（AIPodcast、妙策）用首字母大写的 `TaskId`。封装通用轮询器时应把「提交/查询/取 ID/判终态」四个动作抽象成适配器。

## 任务状态机

DashScope 模型 API 的状态枚举：

| 状态 | 含义 | 客户端动作 |
| --- | --- | --- |
| `PENDING` | 排队中 | 继续轮询；此阶段可调用取消接口 |
| `RUNNING` | 执行中 | 继续轮询 |
| `SUCCEEDED` | 成功（含部分成功） | 取结果，检查子任务 `code`/`message` |
| `FAILED` | 失败 | 读 `code`、`message`，记录 `request_id` |
| `CANCELED` | 已取消 | 结束 |
| `UNKNOWN` | 任务不存在或已过期 | 结束，不再轮询 |

其他体系的状态词不同：RAG 导入为 `PENDING` / `RUNNING` / `COMPLETED`；ParseX 离线清单中每项的 `status`（`success`/`fail`）表示**提交**是否成功，而非解析结果，需再用 `biz_id` 查询真正的处理状态。

**部分成功语义**：多子任务任务中只要有一个子任务成功，整体即标记为 `SUCCEEDED`，失败子任务的 `code`/`message` 在 `output` 中单独返回。因此不能只看顶层状态就认为全部产出可用，必须遍历子结果。

## 关键参数与配置

### 请求头

| Header | 值 | 说明 |
| --- | --- | --- |
| `Authorization` | `Bearer $DASHSCOPE_API_KEY` | 必选；Key 必须与模型所在地域一致 |
| `Content-Type` | `application/json` | 必选 |
| `X-DashScope-Async` | `enable` | 异步接口必选，缺失报错 `current user api does not support synchronous calls` |

### 查询侧参数

- **限流**：任务查询接口 **20 QPS**（主账号及其子账号合计）。查询次数不影响任务执行进度。
- **归属**：可查询同一主账号下任意 API Key 提交的任务，**不能跨主账号查询**。
- **有效期**：`task_id` 与结果数据通常保留 **24 小时**（以具体任务 API 文档为准），超时自动清理，结果 URL 也随之失效。
- **分页/分片轮询**：
  - ParseX `/parse/result`：`step_start`、`step_size`（默认均为 0）按窗口取 `layouts` / `segments`，大文档分片拉取；`data.processing` 表示进度。
  - RAG 任务状态：`page_number`（默认 1）、`page_size`（默认 10）分页取逐文档结果；任务进行中 `total_count` 可能为 0，属正常现象。

## 轮询策略与工程实践

1. **按任务类型设间隔**：文本向量类可短，图像/视频/3D 类应长（秒级到十几秒），避免撞 20 QPS 限流。建议指数退避 + 上限封顶。
2. **设置总超时**：客户端超时不等于任务失败，超时后应保留 `task_id` 供后续续查，而不是重新提交。
3. **持久化任务 ID**：提交成功即落库，进程重启、Pod 漂移后可恢复轮询。**请勿重复创建任务**。
4. **批量并发控制**：批量提交时用信号量限制在途任务数与查询 QPS，把「提交队列」和「查询队列」分开调度。
5. **及时转存结果**：结果 URL 有时效，`SUCCEEDED` 后立即下载到自有 OSS/存储，不要把平台 URL 当作长期资产地址。
6. **链式任务传递 ID**：3D 后处理（分割 → 补全 → 贴图）、数字人（`s2v-detect` → `s2v`）等链路中，前序任务的 `task_id` 直接作为后续任务的输入，需保证前序已到终态。
7. **可观测性**：失败时记录 `request_id`、`code`、`message`，这是工单排查的唯一凭据。

## 用完成通知替代轮询

高并发场景推荐改用事件通知：百炼异步任务已接入 EventBridge，任务无论成功失败都会上报「任务完成事件」，可配置两类事件目标：

- **HTTP 回调 URL**：需公网或 VPC 可达、支持 POST，通用场景首选；
- **RocketMQ**：对消息可靠性要求高的场景。

收到通知后解析出 `task_id`，只需查询一次结果接口。通知链路**不限流**、实时性高、不占用业务系统的轮询资源，代价是需额外接入 EventBridge（按其计费规则收费）。典型做法是「通知为主 + 低频兜底轮询」，防止回调丢失导致任务悬挂。

## 常见问题速查

| 现象 | 原因与处理 |
| --- | --- |
| `current user api does not support synchronous calls` | 漏传 `X-DashScope-Async: enable` |
| 查询返回 `UNKNOWN` | `task_id` 错误或超过 24 小时有效期 |
| 查询 403 / 找不到任务 | 用了其他主账号的 Key，或 Key 与地域不匹配 |
| 状态 `SUCCEEDED` 但产物缺失 | 多子任务部分失败，需检查 `output` 中各子任务的 `code`/`message` |
| 结果 URL 下载 404 | 结果已过期清理，需重新提交任务 |
| 频繁 429 / 限流 | 轮询间隔过短或并发查询过多，合并查询、加大间隔或改用完成通知 |
| RAG 查询报参数错误 | `index_id` 与 `job_id` 必须同时传入 |

## 关联主题页

- [video generation api](../api/video-generation-api.md)
- [image generation](../api/image-generation.md)
- [3d generation](../api/3d-generation.md)
- [parse api overview](../api/parse-api-overview.md)
- [more about models](../api/more-about-models.md)
- [audio api directory speech recognition api reference](../api/audio-api-directory-speech-recognition-api-reference.md)
- [rag api rag api sync jobs](../api/rag-api-rag-api-sync-jobs.md)
- [agent development official application aipodcast](../guides/agent-development-official-application-aipodcast.md)
- [agent development api aimiaobi 2023 08 01 dir tips openapi](../guides/agent-development-api-aimiaobi-2023-08-01-dir-tips-openapi.md)


