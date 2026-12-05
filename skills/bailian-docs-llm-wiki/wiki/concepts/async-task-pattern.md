# 异步任务模式（提交与轮询）

异步任务模式是百炼平台处理耗时型 AI 任务的统一调用范式：开发者先通过提交接口创建任务并获取任务标识（如 `task_id`），随后以该标识周期性查询任务状态，直到任务进入终态后读取结果。这一模式将请求发起与结果获取解耦，适用于视频生成、3D 建模、文档解析、深度写作等无法在单次 HTTP 请求内完成的场景。

---

## 核心流程

```text
┌─────────────┐       ┌──────────────┐       ┌─────────────┐
│  提交任务    │──────▶│  获得任务 ID  │──────▶│  轮询状态    │
│  POST submit │       │  task_id /   │       │  GET query   │
└─────────────┘       │  biz_id      │       └──────┬──────┘
                      └──────────────┘              │
                                          ┌────────▼────────┐
                                          │ PENDING/RUNNING  │──▶ 继续轮询
                                          │ SUCCEEDED        │──▶ 读取结果
                                          │ FAILED/CANCELED  │──▶ 错误处理
                                          └─────────────────┘
```

**关键原则：**

- **一次提交，多次查询**：提交成功后不要重复创建任务，使用同一任务 ID 反复轮询即可。
- **终态判定**：只有到达终态（成功/失败/取消）才停止轮询；中间态需持续等待。
- **结果时效性**：多数任务完成后数据保留 **24 小时**，产出物下载链接通常为限时签名 URL，应及时消费。

---

## 各场景使用方式

### 1. 模型推理类（视频生成 / 3D 生成 / 图像生成）

通过 DashScope 网关统一接入，所有模型共享相同的两步式协议。

| 要素 | 说明 |
|------|------|
| 提交端点 | `POST https://{WorkspaceId}.cn-beijing.maas.aliyuncs.com/api/v1/services/aigc/...` |
| 必需 Header | `X-DashScope-Async: enable`（缺少则报错，不支持同步调用） |
| 任务标识 | 响应中的 `output.task_id` |
| 查询端点 | `GET /api/v1/tasks/{task_id}` |
| 典型耗时 | 视频生成 1–5 分钟，视频编辑 5–10 分钟 |
| 查询限流 | 20 QPS（账号级） |

**适用模型家族**：万相系列、HappyHorse、爱诗（PixVerse）、可灵（Kling）、Vidu、MiniMax、Tripo 3D 等。不同模型通过请求体中的 `model` 字段区分，端点和调用协议一致。

```bash
# 步骤 1：提交
curl -X POST '...video-synthesis' \
  -H 'X-DashScope-Async: enable' \
  -H 'Authorization: Bearer $DASHSCOPE_API_KEY' \
  -d '{"model":"wan2.7-t2v-plus","input":{"prompt":"..."}}'
# → 返回 task_id

# 步骤 2：轮询
curl -X GET '.../api/v1/tasks/{task_id}' \
  -H 'Authorization: Bearer $DASHSCOPE_API_KEY'
# → 检查 task_status，SUCCEEDED 时取 output.video_url
```

### 2. 文档解析与字段抽取（ParseX）

采用独立的 v2 端点，任务标识为 `biz_id`，状态枚举与模型推理类不同。

| 要素 | 说明 |
|------|------|
| 提交端点 | `POST .../api/v2/apps/parse-x/parse/submit` 或 `/extract/submit` |
| 任务标识 | `data.biz_id`（在线单文件）或 `data.biz_id_list`（离线批量） |
| 查询端点 | `POST .../parse/result` 或 `/extract/result` |
| 状态值 | `init` → `processing` → `success` / `failed` |
| 分片拉取 | 通过 `step_start` / `step_size` 分批获取解析结果 |

**注意**：离线批量任务需对每个子任务的 `biz_id` 独立轮询；提交状态 `success/fail` 仅表示提交是否成功，不等于任务处理完成。

### 3. 官方应用类（AIPodcast / 影视传媒视频理解）

各应用有独立的 API 版本和端点，但均遵循提交→轮询模式。

| 应用 | 提交接口 | 查询接口 | 任务标识 | 状态枚举 |
|------|---------|---------|---------|---------|
| AIPodcast | `PodcastTaskSubmit` | `PodcastTaskResultQuery` | `taskId` | PENDING / RUNNING / SUCCEEDED / FAILED / INVALID / UNKNOWN |
| 影视传媒视频理解 | `SubmitVideoAnalysisTask` | `GetVideoAnalysisTask` | taskId | 同上体系 |

影视传媒还支持并发配置（`UpdateVideoAnalysisConfig`）和批量取消（`UpdateVideoAnalysisTasks`），适合大规模离线处理。

### 4. AiMiaoBi 全妙系列（通用异步任务 / 深度写作 / 妙策 / 视频混剪）

AiMiaoBi 提供最完整的异步任务生命周期管理，包括提交、查询、取消、列表四个基础操作。

| 能力组 | 提交接口示例 | 查询接口示例 | 特殊机制 |
|--------|------------|------------|---------|
| 通用异步任务 | `SubmitAsyncTask` | `QueryAsyncTask` | 支持定时执行（`TaskExecuteTime`）、分页列表（`ListAsyncTasks`） |
| 深度写作 | `SubmitDeepWriteTask` | `GetDeepWriteTask` + `GetDeepWriteTaskResult` | 多智能体编排；另提供 SSE 事件流（`RunDeepWriting`）替代轮询 |
| 妙策选题分析 | `SubmitDocClusterTask` 等 | `GetDocClusterTask` 等 | ⚠️ 成功状态拼写为 `SUCCESSED`（非标准） |
| 视频混剪 | `AsyncUploadVideo` → `AsyncCreateClipsTimeLine` → `AsyncCreateClipsTask` | `GetAutoClipsTaskInfo` | 同一 TaskId 贯穿多阶段流水线，通过 `TaskStep` 区分当前阶段 |

**公共参数**：所有 AiMiaoBi 接口均需 `AgentKey`（业务空间标识）进行租户隔离。

---

## 任务状态汇总

不同产品线的状态命名存在差异，开发时务必按实际返回值做字符串匹配：

| 产品线 | 排队 | 运行中 | 成功 | 失败 | 取消 | 其他 |
|--------|------|--------|------|------|------|------|
| DashScope 模型推理 | `PENDING` | `RUNNING` | `SUCCEEDED` | `FAILED` | `CANCELED` | `UNKNOWN` |
| ParseX | `init` | `processing` | `success` | `failed` | — | — |
| AIPodcast | `PENDING` | `RUNNING` | `SUCCEEDED` | `FAILED` | — | `INVALID`, `UNKNOWN` |
| AiMiaoBi 通用 | `0` | `1` | `2` | `4`(可重试) / `5`(不可重试) | `6` | `3`(暂停) |
| AiMiaoBi 深度写作 | `queued` | `in_progress` | `completed` | `failed` | `cancelled` | — |
| AiMiaoBi 妙策 | `PENDING` | `RUNNING` | **`SUCCESSED`** | `FAILED` | `CANCELED` | `SUSPENDED` |

> ⚠️ **常见陷阱**：妙策接口的成功状态是 `SUCCESSED` 而非 `SUCCEEDED`，请勿"纠正"拼写。AiMiaoBi 通用任务用数字状态码，与其他产品的字符串枚举完全不同。

---

## 关键参数与配置

### 认证与路由

| 参数 | 适用范围 | 说明 |
|------|---------|------|
| `Authorization: Bearer $DASHSCOPE_API_KEY` | DashScope / ParseX | 百炼 API Key（`sk-` 开头） |
| AccessKey 签名 | AIPodcast / AiMiaoBi / QuanMiaoLightApp | 阿里云 AK/SK，建议使用 RAM 子账号 |
| `X-DashScope-Async: enable` | DashScope 模型推理 | **必填**，缺失会拒绝请求 |
| `{WorkspaceId}` | 大部分接口 | 业务空间 ID，嵌入 URL 路径或作为请求参数 |
| `AgentKey` | AiMiaoBi 全系列 | 业务空间唯一标识，所有接口必传 |

### 轮询策略建议

- **退避间隔**：初始 2–3 秒，逐步递增至 10–15 秒，设置

## 关联主题页

- [video generation api](../api/video-generation-api.md)
- [3d generation](../api/3d-generation.md)
- [parse api overview](../api/parse-api-overview.md)
- [agent development official application aipodcast](../guides/agent-development-official-application-aipodcast.md)
- [agent development api aimiaobi 2023 08 01 dir common interface 535845e1bccdcc5f](../guides/agent-development-api-aimiaobi-2023-08-01-dir-common-interface-535845e1bccdcc5f.md)
- [agent development api aimiaobi 2023 08 01 dir deep writing](../guides/agent-development-api-aimiaobi-2023-08-01-dir-deep-writing.md)
- [agent development api quanmiaolightapp 2024 08 01 dir film and 8c271193d0843031](../guides/agent-development-api-quanmiaolightapp-2024-08-01-dir-film-and-8c271193d0843031.md)
- [agent development api aimiaobi 2023 08 01 dir wonderful pen video mixed cut](../guides/agent-development-api-aimiaobi-2023-08-01-dir-wonderful-pen-video-mixed-cut.md)
- [more about models](../api/more-about-models.md)
- [agent development api aimiaobi 2023 08 01 dir tips openapi](../guides/agent-development-api-aimiaobi-2023-08-01-dir-tips-openapi.md)


