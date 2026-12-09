# world model api reference happyoyster adventure openapi reference

HappyOyster Adventure 是百炼 World Model 系列中的世界探索模型，通过自然语言 Prompt 和首帧图创建可交互的 3D 世界（World），用户以第一人称或第三人称视角进入世界进行实时探索（Travel）。本文档汇总 Adventure Open API 的全部接口，涵盖 World 生命周期管理、Travel 会话控制和产物查询，供开发者快速集成。

---

## 支持的模型与核心概念

Adventure 模型的应用标识为 `happyoyster-1.0-adventure`，固定参数如下：

| 参数 | 固定值 | 说明 |
|------|--------|------|
| `mode` | `1` | Adventure 专属，传入非 `1` 返回 `400000` |
| `creationModel` | `simple` | 仅支持 simple 子模式 |
| `uploadMode` | `first_frame` | 仅支持首帧图上传 |
| `version` | `wanderV2` | 进房版本，SDK `sendCommand` 须按此版本发送控制数据 |

两个核心资源：
- **World**：由 Prompt + 首帧图异步构建的可探索世界，状态流转为 `generating → ready / failed`。
- **Travel**：基于就绪 World 创建的实时体验会话，状态流转为 `init → pending → running → completed / failed`。Adventure 不支持 `paused` 状态。

---

## API 端点总览

所有接口的 Base URL 格式为：

```
https://{WorkspaceId}.<region>.maas.aliyuncs.com/api/v2/apps/happyoyster-1.0-adventure/openapi/v1
```

支持三个地域：`cn-beijing`（华北2北京）、`ap-southeast-1`（新加坡）、`us-east-1`（美国弗吉尼亚）。调用时将 `{WorkspaceId}` 替换为真实的 Workspace ID。

### World 管理接口

| 接口 | 方法 | 路径 | 鉴权要求 | 调用方 |
|------|------|------|----------|--------|
| [创建World](../../raw/_short/happyoyster-adventure-create-world-api-reference-b764ec539142394b.md) | POST | `/worlds` | 仅主 API Key | 服务端 |
| [查询World构建状态](../../raw/_short/happyoyster-adventure-query-world-build-status-a-4830e59b84023226.md) | GET | `/worlds/build-status` | 主/临时均可 | 服务端或客户端 |
| [查询World详情](../../raw/_short/happyoyster-adventure-query-world-detail-api-ref-f8cbdb13a8e701d5.md) | GET | `/worlds/detail` | 仅主 API Key | 服务端 |
| [查询World列表](../../raw/_short/happyoyster-adventure-query-world-list-api-refer-67fcfc6f24ad12e2.md) | GET | `/worlds` | 仅主 API Key | 服务端 |
| [删除World](../../raw/_short/happyoyster-adventure-delete-world-api-reference-55040f62da8f233e.md) | POST | `/worlds/delete` | 仅主 API Key | 服务端 |

### Travel 会话接口

| 接口 | 方法 | 路径 | 鉴权要求 | 调用方 |
|------|------|------|----------|--------|
| [获取体验凭证](../../raw/_short/happyoyster-adventure-get-travel-credential-api--d269f4908c7288f2.md) | POST | `/worlds/get-travel-credential` | 仅主 API Key | 服务端 |
| [客户端进入房间](../../raw/_short/happyoyster-adventure-enter-travel-api-reference-3eb107188008bbaf.md) | POST | `/travels/enter-travel` | 主/临时均可 | 客户端 |
| [查询Travel状态](../../raw/_short/happyoyster-adventure-query-travel-status-api-re-c8c769da81dc5895.md) | GET | `/travels/status` | 主/临时均可 | 服务端或客户端 |
| [结束Travel](../../raw/_short/happyoyster-adventure-end-travel-api-reference-f46d5ab187c27653.md) | POST | `/travels/end` | 主/临时均可 | 服务端或客户端 |
| [查询Travel列表](../../raw/_short/happyoyster-adventure-query-travel-list-api-refe-5cc62593b2e05dc6.md) | GET | `/travels` | 仅主 API Key | 服务端 |
| [查询Travel产物](../../raw/_short/happyoyster-adventure-query-travel-artifacts-api-ae37da872a0bc999.md) | GET | `/travels/artifacts` | 仅主 API Key | 服务端 |

> **注意**：鉴权分两类——World 创建、详情、列表、删除、获取凭证、Travel 列表和产物查询**仅接受主 API Key**（`sk-` 开头），临时 API Key（`st-` 开头）调用返回 `403003`；而构建状态查询、进入房间、Travel 状态查询和结束 Travel 则主/临时 Key 均可。请勿在客户端暴露主 API Key。

---

## 典型调用流程

```
服务端                          客户端
  │                               │
  ├─ POST /worlds (创建World) ───►│
  │  ← encryptedWorldId           │
  │                               │
  ├─ GET /worlds/build-status ───►│  (轮询 3-5s)
  │  ← status: generating→ready   │
  │                               │
  ├─ POST /worlds/get-travel-credential
  │  ← ticket (有效期30min,一次性) │
  │                               │
  │──── 下发 ticket ─────────────►│
  │                               ├─ POST /travels/enter-travel
  │                               │  ← encryptedTravelId + rtcConfig
  │                               │
  │                               ├─ RTC SDK 入会 + sendCommand(wanderV2)
  │                               ├─ GET /travels/status (轮询 2-5s)
  │                               │
  │                               ├─ POST /travels/end
  │                               │  ← status: completed
  │                               │
  ├─ GET /travels/artifacts ─────►│
  │  ← 四路视频产物               │
```

---

## 关键参数详解

### 创建 World

根据[HappyOyster-Adventure-创建World API参考](../../raw/_short/happyoyster-adventure-create-world-api-reference-b764ec539142394b.md)，核心请求体参数：

| 参数 | 类型 | 必选 | 说明 |
|------|------|------|------|
| `prompt` | string | ✅ | 世界主题描述，中英文均可，最长 2000 字符 |
| `perspective` | string | ✅ | `first_person` 或 `third_person` |
| `firstFrameImage` | object | ✅ | 含 `url` 或 `base64`（二选一互斥） |
| `async` | boolean | ❌ | 默认 `true`；`false` 时服务端内部轮询最长 120s，超时降级为异步 |
| `refWorldId` | string | ❌ | 基于已有 Adventure World 衍生创建，须同主账号 |

**首帧图约束**：
- 格式：JPG / JPEG / PNG / WebP
- 大小：严格小于 6 MB
- 宽高比：必须横屏，宽/高 = 1.5–2.0（画面比例跟随该图）
- 内容安全校验不通过返回 `403004` / `403005`

> **注意**：使用 URL 方式上传时，异步请求可能先返回 `generating`，随后因图片转存后校验失败进入 `failed`。base64 方式在创建入口同步校验，可更早发现图片问题。

### 进入房间

根据[HappyOyster-Adventure-客户端进入房间 API参考](../../raw/_short/happyoyster-adventure-enter-travel-api-reference-3eb107188008bbaf.md)：

| 参数 | 类型 | 必选 | 说明 |
|------|------|------|------|
| `ticket` | string | ✅ | 一次性凭证，过期或已使用返回 `401011` |
| `maxExperienceTimeSec` | integer | ❌ | 仅接受 `60`/`90`/`120`（JSON 整数），默认 `60`。达到时长后服务端自动结束 |

响应中关键字段：
- `rtcConfig`：包含 `channelId`、`appId`、`token`、`userId`（固定 `user_1`），用于 RTC SDK 入会。为 `null` 时不能开始播放。
- `noStreamAutoEndTimeoutSec`：默认 30 秒，进房后若在此时间内未收到推流，应调用结束接口并传 `failCode=TRAVEL_NO_STREAM_AUTO_END`。
- `aspectRatio`：Adventure 固定为 `null`，播放器画幅跟随首帧图比例。

### 查询 Travel 状态

响应包含服务端推流状态 `rtcStatus` 和当前世界的动作池：
- `characterActions`：角色动作列表（如 `dash`、`jump`、`crouch`、`attack`）
- `environmentActions`：环境交互列表（如 `ride_motorcycle`、`enter_exit_car`）

可通过 Query 参数 `clientStreamStatus` 上报客户端拉流状态（`DISCONNECTED`/`CONNECTING`/`CONNECTED`/`PLAYING`/`BUFFERING`/`PAUSED`/`RECONNECTING`），配合 `clientStreamStatusTimeMs` 毫秒时间戳使用。

> **注意**：`clientStreamStatus` 中的 `PAUSED` 仅表示客户端暂停播放，Adventure 产品能力本身不支持服务端暂停/恢复，不要围绕暂停构建状态机。`userInstructions` 字段在 Adventure 中通常为 `null` 或 `[]`，探索动作不回显到该字段。

### Travel 产物

根据[HappyOyster-Adventure-查询Travel产物 API参考](../../raw/_short/happyoyster-adventure-query-travel-artifacts-api-ae37da872a0bc999.md)，Travel 进入 `completed` 后可查询四路视频：

| 产物 | 说明 |
|------|------|
| `original` | 录制原片 |
| `withWatermark` | 带水印版 |
| `withInstruction` | 探索交互贴图版（Adventure 中不是文本指令字幕版） |
| `withInstructionAndWatermark` | 交互贴图 + 水印版，**推荐对外交付使用** |

每路产物有独立的 `status`（`ready`/`processing`），合成未完成时 `composeStatus` 为 `processing`，对应产物的 `url` 为 `null`。原片通常最早就绪。

---

## 分页与列表查询

World 列表和 Travel 列表均支持分页：

| 参数 | 默认值 | 边界处理 |
|------|--------|----------|
| `page` | `1` | ≤0 按 1 处理 |
| `pageSize` | `20` | ≤0 按 20，>100 按 100 |
| `status` | 不筛选 | 未知值不报错，按不筛选处理 |

翻页时应使用响应中 `pagination.pageSize` 和 `hasMore`，不要假设请求值原样采用。列表项为轻量快照，完整创建参数需调用详情接口。

---

## 限制与注意事项

1. **ticket 安全**：有效期 1800 秒（30 分钟），只能成功使用一次。应只下发给准备立即进房的客户端，不应持久化为长期访问凭证。获取凭证接口不创建 Travel，Travel 在进入房间成功时才创建。

2. **删除幂等性**：同账号下 World 已不存在时返回 `code=0` 且 `deleted=false`，不返回错误。跨账号或 workspace 不匹配返回 `403001`。

3. **无推流超时**：进房后超过 `noStreamAutoEndTimeoutSec`（默认 30s）仍未收到推流时，应主动调用结束接口并传 `failCode=TRAVEL_NO_STREAM_AUTO_END`，此时 Travel 进入 `failed` 且不生成回放产物。

4. **构建状态 vs 详情**：轮询构建进度用 `/worlds/build-status`（轻量，主/临时 Key 均可）；需要 `perspective`、`uploadMode` 等完整创建元数据时用 `/worlds/detail`（仅主 Key）。构建状态接口不返回 `aspectRatio`。

5. **常见错误码速查**：

   | 错误码 | 含义 |
   |--------|------|
   | `400000` | 参数校验失败（缺失必填字段、非法值等） |
   | `401011` | ticket 已使用或过期 |
   | `403001` | 资源不属于当前账号/模型/workspace |
   | `403003` | 临时 API Key 调用了仅限主 Key 的接口 |
   | `403004` | 内容安全校验不通过 |
   | `403005` | 版权/IP 校验不通过 |
   | `403007` | 未购买对应规格 |
   | `403008` | 容量配置暂不可用 |

## 来源文档

- [HappyOyster Adventure Open API参考](../../raw/model-api-reference/world-model-api-reference/happyoyster/happyoyster-adventure-openapi-reference.md) · [官网](https://help.aliyun.com/zh/model-studio/happyoyster-adventure-openapi-reference)
- [HappyOyster-Adventure-创建World API参考](../../raw/_short/happyoyster-adventure-create-world-api-reference-b764ec539142394b.md) · [官网](https://help.aliyun.com/zh/model-studio/happyoyster-adventure-create-world-api-reference)
- [HappyOyster-Adventure-查询World构建状态 API参考](../../raw/_short/happyoyster-adventure-query-world-build-status-a-4830e59b84023226.md) · [官网](https://help.aliyun.com/zh/model-studio/happyoyster-adventure-query-world-build-status-api-reference)
- [HappyOyster-Adventure-客户端进入房间 API参考](../../raw/_short/happyoyster-adventure-enter-travel-api-reference-3eb107188008bbaf.md) · [官网](https://help.aliyun.com/zh/model-studio/happyoyster-adventure-enter-travel-api-reference)
- [HappyOyster-Adventure-获取体验凭证 API参考](../../raw/_short/happyoyster-adventure-get-travel-credential-api--d269f4908c7288f2.md) · [官网](https://help.aliyun.com/zh/model-studio/happyoyster-adventure-get-travel-credential-api-reference)
- [HappyOyster-Adventure-查询World详情 API参考](../../raw/_short/happyoyster-adventure-query-world-detail-api-ref-f8cbdb13a8e701d5.md) · [官网](https://help.aliyun.com/zh/model-studio/happyoyster-adventure-query-world-detail-api-reference)
- [HappyOyster-Adventure-查询World列表 API参考](../../raw/_short/happyoyster-adventure-query-world-list-api-refer-67fcfc6f24ad12e2.md) · [官网](https://help.aliyun.com/zh/model-studio/happyoyster-adventure-query-world-list-api-reference)
- [HappyOyster-Adventure-删除World API参考](../../raw/_short/happyoyster-adventure-delete-world-api-reference-55040f62da8f233e.md) · [官网](https://help.aliyun.com/zh/model-studio/happyoyster-adventure-delete-world-api-reference)
- [HappyOyster-Adventure-查询Travel列表 API参考](../../raw/_short/happyoyster-adventure-query-travel-list-api-refe-5cc62593b2e05dc6.md) · [官网](https://help.aliyun.com/zh/model-studio/happyoyster-adventure-query-travel-list-api-reference)
- [HappyOyster-Adventure-查询Travel产物 API参考](../../raw/_short/happyoyster-adventure-query-travel-artifacts-api-ae37da872a0bc999.md) · [官网](https://help.aliyun.com/zh/model-studio/happyoyster-adventure-query-travel-artifacts-api-reference)
- [HappyOyster-Adventure-查询Travel状态 API参考](../../raw/_short/happyoyster-adventure-query-travel-status-api-re-c8c769da81dc5895.md) · [官网](https://help.aliyun.com/zh/model-studio/happyoyster-adventure-query-travel-status-api-reference)
- [HappyOyster-Adventure-结束Travel API参考](../../raw/_short/happyoyster-adventure-end-travel-api-reference-f46d5ab187c27653.md) · [官网](https://help.aliyun.com/zh/model-studio/happyoyster-adventure-end-travel-api-reference)


