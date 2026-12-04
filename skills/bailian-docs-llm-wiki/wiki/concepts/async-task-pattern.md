# 异步任务调用模式

异步任务调用模式是百炼平台针对耗时较长的生成类模型（如视频生成、3D 建模、图像生成等）提供的标准调用机制。开发者通过"创建任务 → 获取 task_id → 轮询或接收通知获取结果"的两步流程完成调用，避免长时间阻塞 HTTP 连接。

---

## 核心流程

```
┌──────────────┐       ┌──────────────┐       ┌──────────────────────┐
│  POST 创建任务 │──────▶│ 返回 task_id  │──────▶│ GET 轮询 / 事件通知回调 │
└──────────────┘       └──────────────┘       └──────────────────────┘
                                                       │
                                              ┌────────▼────────┐
                                              │ SUCCEEDED/FAILED │
                                              └─────────────────┘
```

1. **提交任务**：向对应模型的 API 端点发送 POST 请求，请求头必须包含 `X-DashScope-Async: enable`。服务端立即返回 `task_id`，不等待生成完成。
2. **获取结果**：通过通用任务查询接口 `GET /api/v1/tasks/{task_id}` 轮询状态，或配置事件通知被动接收完成消息。

---

## 适用场景

| 场景 | 典型模型 | 说明 |
|------|----------|------|
| **视频生成** | 万相 3.0/2.7、可灵 v3/v4、HappyHorse、PixVerse、Vidu、MiniMax | 所有视频生成接口**仅支持异步**，缺少异步头会报错 |
| **3D 生成** | Tripo-H3.1、Tripo-P1.0、ImageToSplat 及后处理链路 | 统一异步端点，通过 `model` 字段区分能力 |
| **图像生成** | 万相文生图 V2、可灵长图、部分千问模型 | 同时支持同步与异步；长图生成（2~5 分钟）推荐异步 |
| **音频处理** | 语音识别（离线）、音视频翻译、音频生成 | 非实时目录下的接口适用于异步批处理 |
| **模型生产** | 微调训练、模型导入、模型压缩 | 训练/导入/压缩任务均为异步，通过 job_id 轮询状态 |

> **判断依据**：若模型推理耗时超过数秒（通常视频 > 30s、3D > 60s、长图 > 2min），应使用异步模式。文本生成等低延迟模型通常使用同步或流式调用。

---

## 关键参数与配置

### 必需请求头

| Header | 值 | 说明 |
|--------|-----|------|
| `Content-Type` | `application/json` | 必选 |
| `Authorization` | `Bearer <API_KEY>` | 百炼 API Key，需匹配目标地域 |
| `X-DashScope-Async` | `enable` | **强制要求**。缺失将返回错误：`current user api does not support synchronous calls` |

### 任务状态流转

```
PENDING → RUNNING → SUCCEEDED
                  → FAILED
                  → UNKNOWN
```

| 状态 | 含义 |
|------|------|
| `PENDING` | 排队中，尚未开始执行 |
| `RUNNING` | 正在生成 |
| `SUCCEEDED` | 生成完成，结果可读取 |
| `FAILED` | 生成失败，查看错误信息 |
| `UNKNOWN` | 状态未知（极少出现） |

### 任务查询接口

```
GET https://dashscope.aliyuncs.com/api/v1/tasks/{task_id}
Authorization: Bearer <API_KEY>
```

- **限流**：20 QPS（按主账号维度）
- **数据保留**：任务完成后结果通常保留 **24 小时**，超时自动清理
- **取消任务**：仅 `PENDING` 状态的任务可取消

### 创建任务的通用请求体

```json
{
  "model": "wan3.0-t2v",
  "input": {
    "prompt": "一只猫在草地上奔跑"
  },
  "parameters": {
    "duration": 5,
    "resolution": "1080p"
  }
}
```

不同模型的 `input` 和 `parameters` 结构各异，但外层 `model` + `input` + `parameters` 的三段式结构保持一致。

---

## 结果获取策略

### 方式一：主动轮询

适合低并发、小规模场景。建议轮询间隔 3~10 秒，避免触发 20 QPS 限流。

```python
import time, requests

task_id = create_task(...)  # 提交任务获得 task_id

while True:
    resp = requests.get(
        f"https://dashscope.aliyuncs.com/api/v1/tasks/{task_id}",
        headers={"Authorization": f"Bearer {api_key}"}
    )
    status = resp.json()["output"]["task_status"]
    if status in ("SUCCEEDED", "FAILED"):
        break
    time.sleep(5)
```

### 方式二：事件通知（推荐高并发场景）

通过 EventBridge 配置 HTTP 回调 URL 或 RocketMQ 接收任务完成推送，无需轮询。

| 对比维度 | 主动轮询 | 事件通知 |
|----------|----------|----------|
| 限流风险 | 20 QPS 上限 | 无轮询限流 |
| 实时性 | 取决于轮询频率 | 任务完成后立即推送 |
| 实现复杂度 | 低 | 需配置 EventBridge |
| 适用规模 | 少量任务 | 大批量并发任务 |

---

## 开发注意事项

1. **地域匹配**：视频生成、3D 生成等接口多数仅限华北2（北京）地域，务必使用该地域签发的 API Key。
2. **结果时效**：生成的视频/图片 URL 和任务结果仅保留 24 小时，需在有效期内下载或转存至 OSS。
3. **并发控制**：部分模型有同时处理任务数限制（如 VideoRetalk 限制为 1），超出会排队或拒绝。
4. **SDK 封装**：DashScope Python/Java SDK 已内置异步任务的提交与轮询逻辑，可直接使用高层方法而无需手动管理 task_id。
5. **连接复用**：高并发轮询场景下，配置 SDK 连接池（Java `connectionPoolSize` 默认 32）或使用自定义 HTTP 客户端（Python）减少连接开销。

## 关联主题页

- [video generation api](../api/video-generation-api.md)
- [3d generation](../api/3d-generation.md)
- [image generation](../api/image-generation.md)
- [more about models](../api/more-about-models.md)
- [audio api directory](../api/audio-api-directory.md)
- [model production](../api/model-production.md)


