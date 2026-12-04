# 异步任务模式（提交-轮询）

异步任务模式是百炼平台处理耗时推理请求的统一调用范式：客户端先提交任务并立即获得一个任务标识，随后凭该标识反复查询状态，直到任务完成再取回结果。它把"发起计算"与"获取产物"解耦，避免长连接在数分钟级生成过程中超时或被中断。

## 为什么需要这个模式

视频生成典型耗时 1–5 分钟，3D 建模、长图生成、音视频转写同样属于分钟级操作。这类请求无法在一次 HTTP 往返内返回，因此平台统一采用两步式协议：**创建任务 → 轮询获取结果**。同步调用在这些接口上会直接被拒绝（例如 Tripo 缺失异步头时返回 `current user api does not support synchronous calls`）。

## 通用流程

```
① POST 提交任务  ──►  返回 task_id / biz_id / event_id + 初始状态
② GET/POST 查询  ──►  PENDING / RUNNING  → 继续轮询
                      SUCCEEDED          → 读取输出 URL 或结构化结果
                      FAILED / CANCELED  → 按 code / message 处理
```

核心纪律只有一条：**任务已创建就不要重复创建**，后续只做查询。重复提交会重复计费并占用并发配额。

## 各场景中的具体形态

| 场景 | 提交入口 | 任务标识 | 查询方式 |
|------|----------|----------|----------|
| 视频生成（万相 / HappyHorse / PixVerse / 可灵 / Vidu / MiniMax） | `POST /api/v1/services/aigc/video-generation/video-synthesis` | `task_id` | `GET /api/v1/tasks/{task_id}` |
| 3D 生成（Tripo 全系列） | `POST /api/v1/services/aigc/video-generation/3d-generation` | `output.task_id` | 同上 |
| 图像生成（万相 V2、千问早期模型、可灵长图等） | 各模型专属端点 | `task_id` | 同上 |
| 文档解析 / 字段抽取（ParseX） | `POST .../parse-x/parse/submit`、`/extract/submit` | `biz_id`（离线为 `biz_id_list`） | `POST /parse/result`、`/extract/result` |
| 长期记忆异步写入 | `POST .../memory/add-async` | `event_id` | `GET /events/{event_id}` |
| 音视频非实时处理（识别 / 打标 / 生成 / 翻译） | 各子模块端点 | Task ID | 任务查询接口 |

### 三点差异需要注意

**1. 状态枚举不统一。** DashScope 模型类接口使用大写枚举 `PENDING / RUNNING / SUCCEEDED / FAILED / CANCELED / UNKNOWN`；ParseX 使用小写 `init / processing / success / failed`；长期记忆额外有 `UNRECORDED`（未记录）。编写状态机时不要跨模块复用常量。

**2. ParseX 多一步分片拉取。** 文档解析任务 `success` 后，还需通过 `step_start` / `step_size` 分批拉完全部 `layouts`（文档）或 `segments`（音视频），响应才会返回 `output_format_result`（含 Markdown 下载 URL）。仅判断状态成功就认为拿到结果是常见错误。

**3. 任务链式引用。** Tripo 的后处理与动画接口用 `original_model_task_id` 引用前序任务的输出模型，要求前序任务已成功且账号一致，否则返回 400。ParseX 的字段抽取可用 `parsed_file_biz_id` 复用已有解析结果（7 天保留期内）。此时任务标识不只是查询凭证，也是数据传递句柄。

## 关键参数与配置

### 请求头

| Header | 值 | 说明 |
|--------|-----|------|
| `Content-Type` | `application/json` | 固定 |
| `Authorization` | `Bearer sk-xxx` | 必须使用**目标地域**的 API Key，跨地域不通用 |
| `X-DashScope-Async` | `enable` | 模型类异步接口的开关；Tripo 等仅支持异步的接口缺失即报错 |

### 提交示例

```bash
curl -X POST 'https://{WorkspaceId}.cn-beijing.maas.aliyuncs.com/api/v1/services/aigc/video-generation/video-synthesis' \
  -H 'Content-Type: application/json' \
  -H 'Authorization: Bearer $DASHSCOPE_API_KEY' \
  -H 'X-DashScope-Async: enable' \
  -d '{
    "model": "<模型名称>",
    "input": { ... },
    "parameters": { ... }
  }'
```

### 查询示例

```http
GET https://{WorkspaceId}.cn-beijing.maas.aliyuncs.com/api/v1/tasks/{task_id}
```

### 时限与限流

| 项目 | 约束 |
|------|------|
| 任务查询限流 | **20 QPS**（账号维度） |
| `task_id` / 结果保留期 | 约 **24 小时**，超时自动清理 |
| ParseX 解析结果复用期 | **7 天** |
| 上传文件临时 URL | 48 小时（作为任务输入时需在有效期内提交） |
| 查询可见范围 | 同一主账号下所有 API Key 提交的任务均可查 |
| 并发任务数 | 按模型独立计算，如 VideoRetalk 同时处理任务数为 1 |

## 轮询策略建议

- **带退避上限的间隔轮询**：起步 2–5 秒，逐步拉长到 10–15 秒封顶。视频/3D 任务分钟级完成，高频轮询只会消耗 20 QPS 配额。
- **设置总超时**：按业务预期设定（如视频 10 分钟），超时后停止轮询并落库标记，不要无限循环。
- **及时持久化产物**：结果 URL 与任务数据仅保留约 24 小时，成功后应立即下载转存至自有 OSS。
- **批量场景分摊配额**：离线批量清单（ParseX ≤200 条子任务）需对每个 `biz_id` 独立轮询，注意汇总后的 QPS 不要超过账号上限。
- **优先用 SDK**：DashScope SDK 已封装重试、签名与状态查询逻辑，可减少手写轮询的边界问题。

## 替代方案：回调通知

高并发或对实时性敏感的场景，可用事件总线 EventBridge 配置 HTTP 回调 URL 或 RocketMQ 订阅。任务完成后平台主动推送，收到通知后只需查询一次即可取回结果。

| 方案 | 限流 | 成本 | 适用 |
|------|------|------|------|
| 轮询 | 受 20 QPS 约束 | 无额外费用 | 中小规模、快速接入 |
| 回调 | 不限流 | 产生事件总线费用，需额外配置 | 大规模、高并发、低延迟 |

## 常见坑位

- 忘记加 `X-DashScope-Async: enable`，导致同步调用被拒。
- 用了其他地域的 API Key，或在子业务空间场景下未使用该空间的 Key。
- 轮询超时后重新提交任务，造成重复计费——正确做法是继续用原 `task_id` 查询。
- 超过 24 小时才去取结果，任务已被清理。
- 把 ParseX 的小写状态与模型接口的大写状态混用，导致状态判断永远不命中。

## 关联主题页

- [video generation api](../api/video-generation-api.md)
- [image generation](../api/image-generation.md)
- [3d generation](../api/3d-generation.md)
- [parse api overview](../api/parse-api-overview.md)
- [audio api directory](../api/audio-api-directory.md)
- [more about models](../api/more-about-models.md)
- [long term memory new](../api/long-term-memory-new.md)
- [voice customization api directory](../api/voice-customization-api-directory.md)


