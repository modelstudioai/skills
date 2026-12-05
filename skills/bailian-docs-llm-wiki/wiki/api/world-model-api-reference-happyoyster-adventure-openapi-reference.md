# world model api reference happyoyster adventure openapi reference

HappyOyster Adventure 是百炼 World Model 系列中面向"世界探索"场景的模型（`mode=1`），通过自然语言 Prompt + 首帧图创建可实时操控的 World，客户端经 RTC 拉流体验并生成录制产物。本文汇总 [HappyOyster Adventure Open API参考](../../raw/model-api-reference/world-model-api-reference/happyoyster/happyoyster-adventure-openapi-reference.md) 下全部 11 个接口的调用方式、关键参数与状态机约束，供服务端与客户端开发者集成时查阅。

## 接口总览与鉴权要求

所有接口共用同一 Base URL 前缀：

```
https://{WorkspaceId}.{region}.maas.aliyuncs.com/api/v2/apps/happyoyster-1.0-adventure/openapi/v1
```

支持地域：`cn-beijing`（华北2·北京）、`ap-southeast-1`（新加坡）、`us-east-1`（美国·弗吉尼亚）。`{WorkspaceId}` 需替换为真实 Workspace ID。

| 接口 | 方法 | 路径 | 鉴权 | 典型调用方 |
| --- | --- | --- | --- | --- |
| 创建 World | POST | `/worlds` | 仅主 Key | 服务端 |
| 查询 World 构建状态 | GET | `/worlds/build-status` | 主/临时 Key | 服务端或客户端 |
| 获取体验凭证 | POST | `/worlds/get-travel-credential` | 仅主 Key | 服务端 |
| 客户端进入房间 | POST | `/travels/enter-travel` | 主/临时 Key + ticket | 客户端 |
| 查询 Travel 状态 | GET | `/travels/status` | 主/临时 Key | 服务端或客户端 |
| 结束 Travel | POST | `/travels/end` | 主/临时 Key | 服务端或客户端 |
| 查询 World 详情 | GET | `/worlds/detail` | 仅主 Key | 服务端 |
| 查询 World 列表 | GET | `/worlds` | 仅主 Key | 服务端 |
| 删除 World | POST | `/worlds/delete` | 仅主 Key | 服务端 |
| 查询 Travel 列表 | GET | `/travels` | 仅主 Key | 服务端 |
| 查询 Travel 产物 | GET | `/travels/artifacts` | 仅主 Key | 服务端 |

鉴权统一使用 `Authorization: Bearer $DASHSCOPE_API_KEY`。主 API Key 以 `sk-` 开头，临时 API Key 以 `st-` 开头；在"仅主 Key"接口上使用临时 Key 返回 `403003`。POST 请求必须带 `Content-Type: application/json`。

> **注意**：不要把"管理类接口仅主 Key"的规则套用到全部接口。[HappyOyster-Adventure-查询World构建状态 API参考](../../raw/_short/happyoyster-adventure-query-world-build-status-a-4830e59b84023226.md) 明确说明构建状态、Travel 状态、进房、结束四类运行时接口不强制主 Key，可由客户端直接调用；而创建、换凭证、详情、列表、删除、产物查询必须留在服务端。

## 核心概念与固定值

Adventure 入口按模型隔离，多个字段为常量，传入其它值会报 `400000`：

- `mode` = `1`（无需传，服务端写入）
- `creationModel` = `simple`
- `uploadMode` = `first_frame`
- 进房 `version` = `wanderV2`（须按此版本通过 SDK `sendCommand` 发送控制数据）
- `aspectRatio`、`playUrl`、`previewUrl`、`resolution`、`layout`、`narrative`、`scriptList`、`eventStyle` 在 Adventure 中恒为 `null` 或不适用

两个核心资源 ID 均为服务端加密串，无需自行解密：`encryptedWorldId`（前缀示例 `enc_`）与 `encryptedTravelId`（前缀示例 `trvl_`）。

## 标准调用流程

### 1. 创建 World

参见 [HappyOyster-Adventure-创建World API参考](../../raw/_short/happyoyster-adventure-create-world-api-reference-b764ec539142394b.md)。必填参数：

| 参数 | 类型 | 说明 |
| --- | --- | --- |
| `perspective` | string | `first_person` / `third_person`，缺失返回 `400000` |
| `prompt` | string | 世界主题描述，中英文均可，非空且 ≤ 2000 字符 |
| `firstFrameImage` | object | `url` 与 `base64` 二选一且互斥 |
| `async` | boolean | 默认 `true` |
| `refWorldId` | string | 可选，基于同主账号下已有 Adventure World 衍生创建 |

首帧图约束：JPG / JPEG / PNG / WebP，单张严格小于 6 MB，必须横屏且宽/高在 1.5–2.0 之间（画面比例跟随该图）。内容安全或版权/IP 校验不通过分别返回 `403004` / `403005`。

```bash
curl --location 'https://{WorkspaceId}.cn-beijing.maas.aliyuncs.com/api/v2/apps/happyoyster-1.0-adventure/openapi/v1/worlds' \
  -H "Authorization: Bearer $DASHSCOPE_API_KEY" \
  -H 'Content-Type: application/json' \
  -d '{
    "async": true,
    "perspective": "third_person",
    "prompt": "第三人称跟拍：骑手驾驶雪地摩托驶向雪山……",
    "firstFrameImage": { "url": "https://example.com/first-frame.png" }
  }'
```

同步模式（`async=false`）由服务端每 3 秒内部轮询、最长等待 120 秒；超时后仍返回 `generating`，客户端需转为自行轮询，不会报错。

> **注意**：`url` 与 `base64` 的校验时机不同。base64 在创建入口同步校验格式、大小与宽高比；URL 图片在异步转存后才校验，因此异步请求可能先返回 `generating`，随后 World 因图片不合规进入 `failed`。使用 URL 时必须轮询到终态才能判定创建成功。

### 2. 轮询构建状态

`GET /worlds/build-status?encryptedWorldId={id}`，建议每 3–5 秒一次，直到 `status` 为 `ready` 或 `failed`。响应含 `encryptedWorldId`、`status`、`firstFrame`；`name` 与 `mode` 仅在 `ready` 时返回。该接口不返回 `aspectRatio` 及创建元数据，需要 `perspective`、`uploadMode`、`prompt` 等请改调 `/worlds/detail`。

### 3. 换取体验凭证

服务端调用 `POST /worlds/get-travel-credential`，请求体仅需 `encryptedWorldId`，返回：

```json
{ "code": 0, "data": { "ticket": "tk_a1b2****", "expiresIn": 1800, "encryptedWorldId": "enc_a1b2****" } }
```

`ticket` 有效期固定 1800 秒（30 分钟）且只能成功使用一次，过期或已用需重新换取。详见 [HappyOyster-Adventure-获取体验凭证 API参考](../../raw/_short/happyoyster-adventure-get-travel-credential-api--d269f4908c7288f2.md)。本接口只校验归属、状态与规格，**不创建 Travel**；未购买对应规格返回 `403007`，容量配置暂不可用返回 `403008`。

### 4. 客户端进房

`POST /travels/enter-travel`，请求体 `ticket`（必填）+ `maxExperienceTimeSec`（可选）。后者必须是 JSON 整数，仅接受 `60`（默认）/ `90` / `120`，字符串 `"60"` 或其它数值返回 `400000`。同一 ticket 二次使用返回 `401011`。

成功响应关键字段（见 [HappyOyster-Adventure-客户端进入房间 API参考](../../raw/_short/happyoyster-adventure-enter-travel-api-reference-3eb107188008bbaf.md)）：

- `encryptedTravelId`：后续状态查询、结束、产物查询的唯一凭据
- `rtcConfig`：`channelId` / `appId` / `token` / `userId`（固定 `user_1`）；无可用推流频道时为 `null`，此时客户端不得开始播放
- `firstFrame`：World 首帧 URL，播放器画幅跟随首帧图而非 `aspectRatio`
- `noStreamAutoEndTimeoutSec`：默认 30 秒，超时未推流须主动结束
- `version`：`wanderV2`

### 5. 运行期状态与心跳

`GET /travels/status?encryptedTravelId={id}`，建议每 2–5 秒轮询，可同时上报客户端拉流状态：`clientStreamStatus`（`DISCONNECTED` / `CONNECTING` / `CONNECTED` / `PLAYING` / `BUFFERING` / `PAUSED` / `RECONNECTING`，大小写不敏感，无法识别的值被忽略）与配套的 `clientStreamStatusTimeMs`（毫秒时间戳）。

Travel 生命周期：`init` → `pending` → `running` → `completed` / `failed`。响应中的 `rtcStatus` 是**服务端推流状态**，与客户端上报的 `clientStreamStatus` 不是同一含义。`running` 时可用的动作池由 `characterActions`（如 `dash`、`jump`、`crouch`、`attack`）和 `environmentActions`（如 `ride_motorcycle`、`enter_exit_car`）给出。

> **注意**：Adventure 没有 `paused` 状态，也不支持 HTTP `instruct`；`userInstructions` 通常为 `null` 或 `[]`，探索动作不会回显到该字段。请勿围绕"暂停/恢复"或文本指令设计状态机，实时操控一律走 SDK `sendCommand`（`wanderV2`）。客户端上报 `PAUSED` 仅表示本地暂停播放。

### 6. 结束 Travel

`POST /travels/end`，请求体 `encryptedTravelId`（必填）、`failCode`（可选）、`userAgent`（可选，优先于 HTTP `User-Agent`）。

- 省略 `failCode`：正常结束，`status=completed`，返回 `endedAt` 与 `durationSec`
- `failCode=TRAVEL_NO_STREAM_AUTO_END`：进房后超过 `noStreamAutoEndTimeoutSec` 仍无推流时使用，`status=failed`，**不生成回放产物**，`durationSec` 为 `null`
- 传入其它 `failCode` 值返回 `400000`

达到 `maxExperienceTimeSec` 时服务端也会自动结束，客户端无需重复调用。参见 [HappyOyster-Adventure-结束Travel API参考](../../raw/_short/happyoyster-adventure-end-travel-api-reference-f46d5ab187c27653.md)。

### 7. 查询产物

`GET /travels/artifacts?encryptedTravelId={id}`，前置条件是 Travel 为 `completed` 且原片 URL 可用。返回 `composeStatus`（`processing` / `ready`）与四路视频：

| 变体 | 含义 |
| --- | --- |
| `original` | 录制原片，含 `resolution`（如 `720p`） |
| `withWatermark` | 加水印版 |
| `withInstruction` | Adventure 中为**探索交互贴图版** |
| `withInstructionAndWatermark` | 贴图 + 水印，推荐对外交付 |

每路含 `url`、`status`、`resolution`、`durationSec`；合成未完成时 `url` 为 `null`、`status=processing`，需继续轮询。

> **注意**：`withInstruction` 的字面含义容易误解。在 Adventure 中它表示探索交互贴图，而非文本指令字幕版（后者属于其它模型的语义），集成时不要按"字幕"逻辑处理。详见 [HappyOyster-Adventure-查询Travel产物 API参考](../../raw/_short/happyoyster-adventure-query-travel-artifacts-api-ae37da872a0bc999.md)。

## 管理与查询接口

- **World 列表** `GET /worlds`：`page`（默认 1，≤0 按 1）、`pageSize`（默认 20，≤0 按 20，>100 按 100）、`status`（`generating` / `ready` / `failed`，未知值不筛选）。列表项为轻量快照，不含图片、Prompt、`refWorldId`。翻页应读取响应中的 `pagination.pageSize` 与 `hasMore`，不要假设请求值原样生效。
- **World 详情** `GET /worlds/detail`：返回完整创建元数据（`prompt`、`perspective`、`firstFrameImage.url`、`refWorldId`、`createdAt` / `updatedAt` 等）。构建进度轮询请用 build-status，不要用本接口。
- **删除 World** `POST /worlds/delete`：幂等语义——同账号下 World 已不存在时返回 `code=0` 且 `deleted=false`，而非 `403001`；跨账号、workspace 不匹配或非 Adventure 资源才返回 `403001`。本接口不接受请求体字段 `userAgent`。删除后再查详情/构建状态/换凭证均按资源不存在处理。
- **Travel 列表** `GET /travels`：分页参数同 World 列表，可按 `status`（`init` / `pending` / `running` / `failed` / `completed`）与 `encryptedWorldId` 筛选。仅 `status=failed` 的条目携带 `errorCode` 与 `errorMessage`。本接口不支持 `mode` Query 参数。

## 常见错误码速查

| 错误码 | 触发场景 |
| --- | --- |
| `400000` | 必填缺失、`prompt` 空白或超 2000 字符、非法 `mode` / `maxExperienceTimeSec` 档位、不支持的 `failCode` |
| `401011` | ticket 已使用 |
| `403001` | 跨主账号、workspace 不匹配或资源不属于 Adventure |
| `403003` | 在仅主 Key 接口上使用临时 API Key |
| `403004` / `403005` | 首帧图内容安全 / 版权 IP 校验失败 |
| `403007` / `403008` | 未购买对应规格 / 容量配置暂不可用 |
| `TRAVEL_SESSION_INIT_FAILED` | Travel 初始化失败（如推理资源分配失败），出现在 `errorCode` 字段 |
| `TRAVEL_NO_STREAM_AUTO_END` | 无推流超时结束，无回放产物 |

业务响应统一为 `{ code, message, data }`：`code=0` 表示成功，`message` 为 `null`；失败时 `data` 为 `null`。注意区分 HTTP 层错误码（如 `403003`）与 Travel 级 `errorCode`（字符串枚举）。

## 集成注意事项

1. **凭证分层**：主 API Key 只留在服务端；下发给客户端的应是短时效一次性 `ticket`，不要持久化为长期访问凭证，也不要将主 Key 打包进客户端。
2. **状态前置**：只有 `ready` 的 World 能换凭证并进房；只有未进入终态的 Travel 能被结束；只有 `completed` 的 Travel 能查产物。
3. **轮询节奏**：World 构建 3–5 秒，Travel 状态 2–5 秒；产物合成需独立轮询 `composeStatus`。
4. **画幅来源**：Adventure 的 `aspectRatio` 恒为 `null`，播放器比例跟随首帧图（宽/高 1.5–2.0）。
5. **失败兜底**：进房后在 `noStreamAutoEndTimeoutSec` 内未进入推流态，应主动调用结束接口并带 `failCode=TRAVEL_NO_STREAM_AUTO_END`，避免资源悬挂。

## 来源文档

- [HappyOyster Adventure Open API参考](../../raw/model-api-reference/world-model-api-reference/happyoyster/happyoyster-adventure-openapi-reference.md) · [官网](https://help.aliyun.com/zh/model-studio/happyoyster-adventure-openapi-reference)
- [HappyOyster-Adventure-创建World API参考](../../raw/_short/happyoyster-adventure-create-world-api-reference-b764ec539142394b.md) · [官网](https://help.aliyun.com/zh/model-studio/happyoyster-adventure-create-world-api-reference)
- [HappyOyster-Adventure-查询World构建状态 API参考](../../raw/_short/happyoyster-adventure-query-world-build-status-a-4830e59b84023226.md) · [官网](https://help.aliyun.com/zh/model-studio/happyoyster-adventure-query-world-build-status-api-reference)
- [HappyOyster-Adventure-获取体验凭证 API参考](../../raw/_short/happyoyster-adventure-get-travel-credential-api--d269f4908c7288f2.md) · [官网](https://help.aliyun.com/zh/model-studio/happyoyster-adventure-get-travel-credential-api-reference)
- [HappyOyster-Adventure-客户端进入房间 API参考](../../raw/_short/happyoyster-adventure-enter-travel-api-reference-3eb107188008bbaf.md) · [官网](https://help.aliyun.com/zh/model-studio/happyoyster-adventure-enter-travel-api-reference)
- [HappyOyster-Adventure-查询Travel状态 API参考](../../raw/_short/happyoyster-adventure-query-travel-status-api-re-c8c769da81dc5895.md) · [官网](https://help.aliyun.com/zh/model-studio/happyoyster-adventure-query-travel-status-api-reference)
- [HappyOyster-Adventure-结束Travel API参考](../../raw/_short/happyoyster-adventure-end-travel-api-reference-f46d5ab187c27653.md) · [官网](https://help.aliyun.com/zh/model-studio/happyoyster-adventure-end-travel-api-reference)
- [HappyOyster-Adventure-查询World列表 API参考](../../raw/_short/happyoyster-adventure-query-world-list-api-refer-67fcfc6f24ad12e2.md) · [官网](https://help.aliyun.com/zh/model-studio/happyoyster-adventure-query-world-list-api-reference)
- [HappyOyster-Adventure-查询World详情 API参考](../../raw/_short/happyoyster-adventure-query-world-detail-api-ref-f8cbdb13a8e701d5.md) · [官网](https://help.aliyun.com/zh/model-studio/happyoyster-adventure-query-world-detail-api-reference)
- [HappyOyster-Adventure-删除World API参考](../../raw/_short/happyoyster-adventure-delete-world-api-reference-55040f62da8f233e.md) · [官网](https://help.aliyun.com/zh/model-studio/happyoyster-adventure-delete-world-api-reference)
- [HappyOyster-Adventure-查询Travel列表 API参考](../../raw/_short/happyoyster-adventure-query-travel-list-api-refe-5cc62593b2e05dc6.md) · [官网](https://help.aliyun.com/zh/model-studio/happyoyster-adventure-query-travel-list-api-reference)
- [HappyOyster-Adventure-查询Travel产物 API参考](../../raw/_short/happyoyster-adventure-query-travel-artifacts-api-ae37da872a0bc999.md) · [官网](https://help.aliyun.com/zh/model-studio/happyoyster-adventure-query-travel-artifacts-api-reference)


