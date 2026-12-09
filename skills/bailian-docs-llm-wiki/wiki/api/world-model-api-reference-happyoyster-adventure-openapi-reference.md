# world model api reference happyoyster adventure openapi reference

HappyOyster Adventure 是百炼平台 World Model 系列中的世界探索模型，通过自然语言 Prompt 和首帧图片创建可交互的 3D 世界（World），用户以第一人称或第三人称视角进入世界进行实时探索体验（Travel）。本文档汇总了 Adventure Open API 的全部接口，涵盖 World 生命周期管理、Travel 会话控制和产物查询，供开发者快速集成。

---

## 支持的模型与功能概览

Adventure 模型的固定参数如下：

| 参数 | 固定值 | 说明 |
|------|--------|------|
| `mode` | `1` | Adventure 专属标识 |
| `creationModel` | `simple` | 仅支持 simple 子模式 |
| `uploadMode` | `first_frame` | 仅支持首帧图上传 |
| `version` | `wanderV2` | 进房版本，SDK sendCommand 须按此版本发送控制数据 |

完整接口列表参见 [HappyOyster Adventure Open API参考](../../raw/model-api-reference/world-model-api-reference/happyoyster/happyoyster-adventure-openapi-reference.md)，共包含 11 个接口，分为三大类：

- **World 管理**：创建 World、查询构建状态、查询详情、查询列表、删除 World
- **Travel 会话**：获取体验凭证、客户端进入房间、查询 Travel 状态、结束 Travel、查询 Travel 列表
- **产物查询**：查询 Travel 产物（录制视频及合成变体）

---

## API 端点与区域

所有接口的基础路径格式为：

```
https://{WorkspaceId}.{region}.maas.aliyuncs.com/api/v2/apps/happyoyster-1.0-adventure/openapi/v1/...
```

支持三个区域：

| 区域 | region 值 |
|------|-----------|
| 华北2（北京） | `cn-beijing` |
| 新加坡 | `ap-southeast-1` |
| 美国（弗吉尼亚） | `us-east-1` |

调用时将 `{WorkspaceId}` 替换为真实的 Workspace ID。

---

## 鉴权要求

不同接口对 API Key 类型的要求不同，这是集成时最容易出错的地方：

| 接口 | 主 API Key (`sk-`) | 临时 API Key (`st-`) |
|------|:---:|:---:|
| 创建 World | ✅ 必须 | ❌ 返回 `403003` |
| 查询 World 构建状态 | ✅ | ✅ |
| 获取体验凭证 | ✅ 必须 | ❌ 返回 `403003` |
| 客户端进入房间 | ✅ | ✅（使用 ticket 校验） |
| 查询 Travel 状态 | ✅ | ✅ |
| 结束 Travel | ✅ | ✅ |
| 查询 World 详情 | ✅ 必须 | ❌ 返回 `403003` |
| 查询 World 列表 | ✅ 必须 | ❌ 返回 `403003` |
| 删除 World | ✅ 必须 | ❌ 返回 `403003` |
| 查询 Travel 列表 | ✅ 必须 | ❌ 返回 `403003` |
| 查询 Travel 产物 | ✅ 必须 | ❌ 返回 `403003` |

> **注意**：创建 World 和获取体验凭证等写入/敏感操作仅限主 API Key；而查询构建状态、进入房间、查询 Travel 状态和结束 Travel 允许临时 API Key 调用，适合下发给客户端使用。详见 [HappyOyster-Adventure-创建World API参考](../../raw/_short/happyoyster-adventure-create-world-api-reference-b764ec539142394b.md) 和 [HappyOyster-Adventure-获取体验凭证 API参考](../../raw/_short/happyoyster-adventure-get-travel-credential-api--d269f4908c7288f2.md)。

---

## 核心流程与关键参数

### 1. 创建 World

**接口**：`POST .../worlds`

通过 Prompt + 首帧图异步创建世界。关键请求参数：

| 参数 | 类型 | 必选 | 说明 |
|------|------|:---:|------|
| `async` | boolean | 否 | 默认 `true`。`false` 时服务端内部轮询最长 120s，超时降级为异步 |
| `perspective` | string | **是** | `first_person` 或 `third_person` |
| `prompt` | string | **是** | 世界主题描述，中英文均可，最长 2000 字符 |
| `firstFrameImage` | object | **是** | 含 `url` 或 `base64`（二选一互斥） |
| `refWorldId` | string | 否 | 基于已有 Adventure World 衍生创建 |

**首帧图约束**：
- 格式：JPG / JPEG / PNG / WebP
- 大小：严格小于 6 MB
- 宽高比：横屏，宽/高 = 1.5–2.0
- 内容安全校验不通过返回 `403004` / `403005`

响应立即返回 `encryptedWorldId`，World 在后台异步构建。

### 2. 轮询构建状态

**接口**：`GET .../worlds/build-status?encryptedWorldId={id}`

建议每 3–5 秒轮询。状态流转：`generating` → `ready` 或 `failed`。

只有 `ready` 状态的 World 才能换取体验凭证并进房。URL 图片在异步转存后校验失败时，World 可能从 `generating` 直接进入 `failed`。

> **注意**：本接口不返回 `aspectRatio`、`perspective` 等创建元数据。需要完整配置信息时，应调用 [HappyOyster-Adventure-查询World详情 API参考](../../raw/_short/happyoyster-adventure-query-world-detail-api-ref-f8cbdb13a8e701d5.md)。

### 3. 获取体验凭证

**接口**：`POST .../worlds/get-travel-credential`

服务端使用主 API Key 换取一次性 `ticket`（前缀 `tk_`），有效期 **1800 秒（30 分钟）**，只能成功使用一次。

- 本接口**不创建 Travel**，仅校验 World 归属、状态与规格
- `ticket` 应只下发给准备立即进房的客户端，不应持久化
- 未购买对应规格返回 `403007`；容量不可用返回 `403008`

### 4. 客户端进入房间

**接口**：`POST .../travels/enter-travel`

客户端使用 `ticket` 创建实际 Travel 并获取 RTC 入会配置。关键参数：

| 参数 | 类型 | 必选 | 说明 |
|------|------|:---:|------|
| `ticket` | string | **是** | 未过期且未使用的一次性凭证 |
| `maxExperienceTimeSec` | integer | 否 | 最大体验时长，默认 `60`，可选 `60` / `90` / `120`（必须为 JSON 整数，不接受字符串） |

响应包含：
- `encryptedTravelId`：后续所有 Travel 操作的标识
- `rtcConfig`：RTC 入会配置（`channelId`、`appId`、`token`、`userId`）
- `noStreamAutoEndTimeoutSec`：无推流自动结束超时，默认 30 秒
- `version`：固定 `wanderV2`

> **注意**：`rtcConfig` 为 `null` 时表示没有可用推流频道，客户端不能据此开始播放。`aspectRatio` 在 Adventure 中固定为 `null`，播放器画幅跟随首帧图比例。同一 `ticket` 再次使用返回 `401011`。

### 5. 查询 Travel 状态

**接口**：`GET .../travels/status?encryptedTravelId={id}`

建议每 2–5 秒轮询。可同时上报客户端拉流状态（`clientStreamStatus` + `clientStreamStatusTimeMs`）。

Travel 生命周期状态：`init` → `pending` → `running` → `completed` / `failed`

响应还包含当前世界的动作池：
- `characterActions`：角色动作（如 `dash`、`jump`、`crouch`、`attack`）
- `environmentActions`：环境动作（如 `ride_motorcycle`、`enter_exit_car`）

> **注意**：Adventure 不支持 `paused` 状态，不要围绕暂停/恢复构建状态机。`userInstructions` 字段通常为 `null` 或 `[]`，Adventure 不支持 HTTP `instruct`，请忽略该字段。

### 6. 结束 Travel

**接口**：`POST .../travels/end`

| 参数 | 类型 | 必选 | 说明 |
|------|------|:---:|------|
| `encryptedTravelId` | string | **是** | 要结束的 Travel ID |
| `failCode` | string | 否 | 省略按正常结束；仅支持 `TRAVEL_NO_STREAM_AUTO_END` |
| `userAgent` | string | 否 | SDK/客户端版本标识 |

- 正常结束 → `status=completed`，生成回放产物
- 无推流超时结束（传 `failCode=TRAVEL_NO_STREAM_AUTO_END`）→ `status=failed`，**不生成回放产物**
- 达到 `maxExperienceTimeSec` 时服务端也会自动结束

### 7. 查询 Travel 产物

**接口**：`GET .../travels/artifacts?encryptedTravelId={id}`

前置条件：Travel 状态为 `completed`。返回四路视频产物：

| 产物 | 说明 |
|------|------|
| `original` | 录制原片 |
| `withWatermark` | 带水印版 |
| `withInstruction` | 探索交互贴图版（**不是**文本指令字幕版） |
| `withInstructionAndWatermark` | 交互贴图 + 水印版（**推荐对外交付使用**） |

每路产物有独立的 `status`（`ready` / `processing`），合成未完成时 `composeStatus=processing`，需轮询等待。

---

## World 管理接口

### 查询 World 列表

**接口**：`GET .../worlds?page=1&pageSize=20&status=ready`

分页查询当前主账号下的 Adventure World。`pageSize` 上限 100，超过按 100 处理。列表项为轻量快照，不含 Prompt、图片等完整创建参数。

### 查询 World 详情

**接口**：`GET .../worlds/detail?encryptedWorldId={id}`

返回完整元数据，包括 `prompt`、`perspective`、`firstFrameImage`、`refWorldId` 等。Adventure 中 `eventStyle`、`resolution`、`aspectRatio`、`layout`、`narrative`、`scriptList` 等字段固定为 `null`。

### 删除 World

**接口**：`POST .../worlds/delete`

幂等操作：同账号下 World 已不存在时返回 `code=0, deleted=false`。跨账号或资源类型不匹配返回 `403001`。删除后继续调用详情、构建状态或换凭证会按资源不存在处理。

### 查询 Travel 列表

**接口**：`GET .../travels?page=1&pageSize=20&status=completed&encryptedWorldId={id}`

可按 `status` 和 `encryptedWorldId` 筛选。`status=failed` 的条目额外携带 `errorCode` 和 `errorMessage`。

---

## 典型集成流程

```
服务端                          客户端
  │                               │
  ├─ POST /worlds (创建World) ──→ 返回 encryptedWorldId
  │                               │
  ├─ GET /worlds/build-status ──→ 轮询至 ready
  │                               │
  ├─ POST /worlds/get-travel-credential ──→ 获取 ticket
  │                               │
  ├──── 下发 ticket ────────────→ │
  │                               ├─ POST /travels/enter-travel (进房)
  │                               ├─ 获取 rtcConfig，加入 RTC 频道
  │                               ├─ GET /travels/status (轮询 + 心跳)
  │                               ├─ SDK sendCommand 实时操控
  │                               ├─ POST /travels/end (结束)
  │                               │
  ├─ GET /travels/artifacts ────→ 获取回放视频
```

---

## 限制与注意事项

1. **首帧图必须横屏**：宽高比 1.5–2.0，竖屏或正方形图片会被拒绝。
2. **体验时长仅三档**：`maxExperienceTimeSec` 只接受 `60`、`90`、`120`，传入其他值（包括字符串 `"60"`）返回 `400000`。
3. **ticket 一次性**：30 分钟有效期，成功使用后失效，过期或已使用须重新换取。
4. **无推流超时**：进房后 `noStreamAutoEndTimeoutSec`（默认 30s）内未收到推流，应主动调用结束接口并传 `failCode=TRAVEL_NO_STREAM_AUTO_END`，此场景不生成产物。
5. **不支持暂停**：Adventure 没有 `paused` 状态，不要实现暂停/恢复逻辑。
6. **产物合成异步**：Travel 结束后产物可能仍在合成中（`composeStatus=processing`），需轮询直到各路 `status=ready`。
7. **分页参数容错**：`page ≤ 0` 按 1 处理，`pageSize > 100` 按 100 处理，翻页应使用响应中的 `pagination` 而非假设请求值原样采用。
8. **错误码统一参考**：所有接口的错误码详见 HappyOyster 错误码文档。

## 来源文档

- [HappyOyster Adventure Open API参考](../../raw/model-api-reference/world-model-api-reference/happyoyster/happyoyster-adventure-openapi-reference.md) · [官网](https://help.aliyun.com/zh/model-studio/happyoyster-adventure-openapi-reference)
- [HappyOyster-Adventure-创建World API参考](../../raw/_short/happyoyster-adventure-create-world-api-reference-b764ec539142394b.md) · [官网](https://help.aliyun.com/zh/model-studio/happyoyster-adventure-create-world-api-reference)
- [HappyOyster-Adventure-查询World构建状态 API参考](../../raw/_short/happyoyster-adventure-query-world-build-status-a-4830e59b84023226.md) · [官网](https://help.aliyun.com/zh/model-studio/happyoyster-adventure-query-world-build-status-api-reference)
- [HappyOyster-Adventure-获取体验凭证 API参考](../../raw/_short/happyoyster-adventure-get-travel-credential-api--d269f4908c7288f2.md) · [官网](https://help.aliyun.com/zh/model-studio/happyoyster-adventure-get-travel-credential-api-reference)
- [HappyOyster-Adventure-客户端进入房间 API参考](../../raw/_short/happyoyster-adventure-enter-travel-api-reference-3eb107188008bbaf.md) · [官网](https://help.aliyun.com/zh/model-studio/happyoyster-adventure-enter-travel-api-reference)
- [HappyOyster-Adventure-查询Travel状态 API参考](../../raw/_short/happyoyster-adventure-query-travel-status-api-re-c8c769da81dc5895.md) · [官网](https://help.aliyun.com/zh/model-studio/happyoyster-adventure-query-travel-status-api-reference)
- [HappyOyster-Adventure-结束Travel API参考](../../raw/_short/happyoyster-adventure-end-travel-api-reference-f46d5ab187c27653.md) · [官网](https://help.aliyun.com/zh/model-studio/happyoyster-adventure-end-travel-api-reference)
- [HappyOyster-Adventure-查询World列表 API参考](../../raw/_short/happyoyster-adventure-query-world-list-api-refer-67fcfc6f24ad12e2.md) · [官网](https://help.aliyun.com/zh/model-studio/happyoyster-adventure-query-world-list-api-reference)
- [HappyOyster-Adventure-删除World API参考](../../raw/_short/happyoyster-adventure-delete-world-api-reference-55040f62da8f233e.md) · [官网](https://help.aliyun.com/zh/model-studio/happyoyster-adventure-delete-world-api-reference)
- [HappyOyster-Adventure-查询Travel列表 API参考](../../raw/_short/happyoyster-adventure-query-travel-list-api-refe-5cc62593b2e05dc6.md) · [官网](https://help.aliyun.com/zh/model-studio/happyoyster-adventure-query-travel-list-api-reference)
- [HappyOyster-Adventure-查询Travel产物 API参考](../../raw/_short/happyoyster-adventure-query-travel-artifacts-api-ae37da872a0bc999.md) · [官网](https://help.aliyun.com/zh/model-studio/happyoyster-adventure-query-travel-artifacts-api-reference)
- [HappyOyster-Adventure-查询World详情 API参考](../../raw/_short/happyoyster-adventure-query-world-detail-api-ref-f8cbdb13a8e701d5.md) · [官网](https://help.aliyun.com/zh/model-studio/happyoyster-adventure-query-world-detail-api-reference)


