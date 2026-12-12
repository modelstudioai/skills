# world model api reference happyoyster acting openapi reference

HappyOyster Acting（角色演绎）OpenAPI 用于以「自然语言 Prompt + 首帧图」创建一个可实时交互的 World，并通过一次性凭证让客户端进房、以 RTC 拉流观看角色表演，期间可发送文本指令、暂停/恢复/结束会话，最终获取录制与合成产物。本文汇总 Acting 专属入口的接口清单、鉴权差异、关键参数与状态机约束，便于服务端与客户端联调。完整接口目录见 [HappyOyster Acting Open API参考](../../raw/model-api-reference/world-model-api-reference/happyoyster/happyoyster-acting-openapi-reference.md)。

## 模型与固定能力

Acting 是模型专属入口，多个通用参数被服务端固定，客户端无需（也不应）自行传值：

| 字段 | 固定值 | 说明 |
| --- | --- | --- |
| `mode` | `3` | 创建接口无需传；传入非 `3` 返回 `400000` |
| `creationModel` | `simple` | 不支持 ScriptList 等子模式 |
| `uploadMode` | `first_frame` | 仅支持首帧图创建 |
| `version` | `actingV2` | 进房响应返回，暂停/恢复要求该值 |
| `perspective` / `layout` / `narrative` / `scriptList` | `null` | Acting 不接受这些创建参数 |
| `playUrl` | `null` | 暂不可用，播放必须走 `rtcConfig` |

支持地域：新加坡（`ap-southeast-1`）、美国弗吉尼亚（`us-east-1`）。

## 接口清单与鉴权

统一前缀：

```
https://{WorkspaceId}.{region}.maas.aliyuncs.com/api/v2/apps/happyoyster-1.0-acting/openapi/v1
```

`{WorkspaceId}` 需替换为真实 Workspace ID。所有请求带 `Authorization: Bearer $DASHSCOPE_API_KEY`；POST 请求需 `Content-Type: application/json`。

| 接口 | 方法与路径 | 鉴权 | 典型调用方 |
| --- | --- | --- | --- |
| 创建 World | `POST /worlds` | 仅主 Key | 服务端 |
| 查询 World 构建状态 | `GET /worlds/build-status` | 主/临时 Key | 服务端或客户端 |
| 查询 World 详情 | `GET /worlds/detail` | 仅主 Key | 服务端 |
| 查询 World 列表 | `GET /worlds` | 仅主 Key | 服务端 |
| 删除 World | `POST /worlds/delete` | 仅主 Key | 服务端 |
| 获取体验凭证 | `POST /worlds/get-travel-credential` | 仅主 Key | 服务端 |
| 客户端进入房间 | `POST /travels/enter-travel` | 主/临时 Key（以 ticket 校验） | 客户端 |
| 查询 Travel 状态 | `GET /travels/status` | 主/临时 Key | 服务端或客户端 |
| 暂停 / 恢复 / 结束 | `POST /travels/pause`、`/resume`、`/end` | 主/临时 Key | 服务端或客户端 |
| 发送文本过程指令 | `POST /travels/instruct` | 主/临时 Key | 服务端或客户端 |
| 查询 Travel 列表 | `GET /travels` | 仅主 Key | 服务端 |
| 查询 Travel 产物 | `GET /travels/artifacts` | 仅主 Key | 服务端 |

主 API Key 以 `sk-` 开头，临时 API Key 以 `st-` 开头；在仅支持主 Key 的接口上使用临时 Key 返回 `403003`。

> **注意**：World 侧的「构建状态」与「详情」鉴权要求不同——[HappyOyster-Acting-查询World构建状态 API参考](../../raw/_short/happyoyster-acting-query-world-build-status-api--5436f98af63bbe85.md) 允许临时 Key，而 [HappyOyster-Acting-查询World详情 API参考](../../raw/_short/happyoyster-acting-query-world-detail-api-refere-e3d3323e9887a0c6.md) 仅限主 Key。客户端轮询构建进度请用 `build-status`，不要用 `detail`。

## 关键参数

### 创建 World

详见 [HappyOyster-Acting-创建World API参考](../../raw/_short/happyoyster-acting-create-world-api-reference-47f1f4ec26522c7d.md)。

- `prompt`（必选）：角色、场景与演绎目标描述，非空，最长 2000 字符；缺失/空白/超限返回 `400000`。
- `firstFrameImage`（必选）：`url` 或 `base64` 二选一，`base64` 必须是完整 data URI（`data:image/jpeg;base64,...`）；可带 `referenceType`（如 `default`）。
- `async`（可选，默认 `true`）：`true` 立即返回 `encryptedWorldId`，由客户端轮询构建状态；`false` 时服务端每 3 秒轮询、最长等待 120 秒。
- `resolution`（可选，默认 `480p`）：`480p` / `720p`。
- `aspectRatio`（可选，默认 `9:16`）：`9:16` 竖屏 / `16:9` 横屏，同时决定首帧图方向，建议与首帧图方向一致；需要横屏必须显式传 `16:9`。

```bash
curl --location 'https://{WorkspaceId}.ap-southeast-1.maas.aliyuncs.com/api/v2/apps/happyoyster-1.0-acting/openapi/v1/worlds' \
  -H "Authorization: Bearer $DASHSCOPE_API_KEY" \
  -H 'Content-Type: application/json' \
  -d '{
    "async": true,
    "prompt": "客厅沙发上的轻松对谈，角色自然看向镜头",
    "resolution": "480p",
    "aspectRatio": "9:16",
    "firstFrameImage": {"url": "https://example.com/first.png", "referenceType": "default"}
  }'
```

> **注意**：`async=false` 并非严格同步。超过 120 秒未完成时仍返回 `generating` 并降级为异步，客户端必须实现轮询兜底，不能假定同步调用一定拿到 `ready`。

### 体验凭证与进房

- 获取凭证：请求体仅 `encryptedWorldId`，要求 World 属于当前主账号、属于 Acting 且状态 `ready`。返回 `ticket`（前缀 `tk_`）、`expiresIn` 固定 `1800`、`encryptedWorldId`。该接口**不创建 Travel**。
- 进房：请求体仅 `ticket`，成功即创建 Travel，返回 `encryptedTravelId`、`rtcConfig`（`channelId` / `appId` / `token` / `userId`，`userId` 固定 `user_1`）、`firstFrame`、`version=actingV2`、`aspectRatio`、`noStreamAutoEndTimeoutSec`（示例 30 秒）。
- 同一 `ticket` 重复使用返回 `401011`；过期或已用需重新换取。
- `rtcConfig` 为 `null` 表示暂无可用推流频道，客户端不得据此开始播放。

参见 [HappyOyster-Acting-获取体验凭证 API参考](../../raw/_short/happyoyster-acting-get-travel-credential-api-ref-dfc7dc5832959ca8.md) 与 [HappyOyster-Acting-客户端进入房间 API参考](../../raw/_short/happyoyster-acting-enter-travel-api-reference-56ea4df0a872fdb7.md)。

> **注意**：Acting 进房不消费 `maxExperienceTimeSec`，请勿传入（响应中该字段为 `null`）；传入非法档位会在模型分流前返回 `400000`。

### 文本过程指令

- `content`（必选）：非空，最长 2000 字符，超限/空白返回 `400000`；内容安全不通过返回 `403004`。
- `clientRequestId`（可选）：**计费幂等键**，推荐 `[A-Za-z0-9_-]{1,32}`。同一条逻辑指令重试须复用同值以避免重复计费；缺省或格式不符不会报参数错误，服务端回退网关 `request_id`，仍不可用则用随机键。该字段不保证指令只执行一次。
- 响应 `accepted=true` 仅表示指令被接受进入处理流程，实际执行结果通过状态查询的 `userInstructions` 观察。

### 状态查询与心跳上报

`GET /travels/status`，Query：

- `encryptedTravelId`（必选）。
- `clientStreamStatus`（可选，大小写不敏感，无法识别的值被忽略）：`DISCONNECTED` / `CONNECTING` / `CONNECTED` / `PLAYING` / `BUFFERING` / `PAUSED` / `RECONNECTING`。
- `clientStreamStatusTimeMs`（可选）：状态变更毫秒时间戳，与上一字段配套。

响应含 `status`、`rtcStatus`（如 `PUSHING`）、`updateTime`、`userInstructions`（含 `relativeStartTimeMs` / `relativeEndTimeMs` / `status`）、`chapters`（`chapterId` / `title` / `brief` / `actRange` / `chapterImage`）等。建议每 2–5 秒轮询。客户端 `PAUSED` 不等同于服务端 `paused`。

### 列表与分页

World 列表与 Travel 列表共用分页规则：`page` 默认 1（`<=0` 按 1），`pageSize` 默认 20（`<=0` 按 20，`>100` 按 100）；`status` 未知值不筛选。响应含 `items` 与 `pagination`（`page` / `pageSize` / `total` / `hasMore`）。

- World 列表：`status` 取 `generating` / `ready` / `failed`；已按 Acting 隔离，不返回 Directing / Adventure World；`mode` 无需传，传非 `3` 返回 `400000`。
- Travel 列表：`status` 取 `init` / `pending` / `running` / `failed` / `completed`；可用 `encryptedWorldId` 过滤；**不支持 `mode` Query 参数**。

## 使用方式（推荐调用链）

1. 服务端 `POST /worlds` 创建 Acting World，拿到 `encryptedWorldId`。
2. 轮询 `GET /worlds/build-status`（建议 3–5 秒）直到 `ready` 或 `failed`；`ready` 时返回 `firstFrame`、`name`、`mode`。
3. 服务端 `POST /worlds/get-travel-credential` 换取 `ticket`，仅下发给准备立即进房的客户端。
4. 客户端 `POST /travels/enter-travel` 创建 Travel，用 `rtcConfig` 入会拉流，按响应 `aspectRatio` 设置播放器方向。
5. 运行期：`GET /travels/status` 轮询并上报拉流心跳；`POST /travels/instruct` 驱动表演；必要时 `pause` / `resume`。
6. `POST /travels/end` 结束（省略 `failCode` 为正常结束 → `completed`）。
7. 服务端 `GET /travels/artifacts` 拉取产物；不再需要的 World 用 `POST /worlds/delete` 清理。

### 产物

Travel 为 `completed` 且原片 URL 可用后可查。返回 `composeStatus`（`processing` / `ready`）与四路视频：

| 变体 | 含义 |
| --- | --- |
| `original` | 录制原片 |
| `withWatermark` | 加水印 |
| `withInstruction` | 叠加用户过程指令 |
| `withInstructionAndWatermark` | 指令 + 水印，**对外交付推荐** |

每路含 `url` / `status` / `resolution` / `durationSec`；合成未完成时 `url` 为 `null`、`status=processing`，需继续轮询。详见 [HappyOyster-Acting-查询Travel产物 API参考](../../raw/_short/happyoyster-acting-query-travel-artifacts-api-re-af546d869e863975.md)。

> **注意**：产物示例中 `original.resolution` 为 `720p`，而创建接口默认 `resolution=480p`，且合成变体的 `resolution` 为 `null`。不要假定产物分辨率与创建参数一致，应以产物响应字段为准。

## 限制与注意事项

**状态机**

- World：`generating` → `ready` / `failed`；只有 `ready` 才能换凭证与进房。URL 图片异步转存后校验失败可能使 World 从 `generating` 转为 `failed`。
- Travel：`init` / `pending` / `running` / `paused` / `completed` / `failed`。暂停要求 `running`，恢复要求已确认 `paused`；已结束或失败的 Travel 不可恢复、不可写指令。
- 指令可在 `running` 或 `paused` 发送。

> **注意**：暂停是异步确认。`POST /travels/pause` 返回 `status=paused` 只代表目标状态，通常存在约 3 秒状态屏障；在恢复或发送依赖暂停态的操作前，必须轮询状态查询确认为 `paused`（参见 [HappyOyster-Acting-暂停Travel API参考](../../raw/_short/happyoyster-acting-pause-travel-api-reference-65ff563386f561f7.md)）。

> **注意**：在 `paused` 状态发送文本指令只会被接受，**不会自动恢复** Travel，需另行调用 `resume`。

**结束与超时**

- `failCode` 当前仅支持 `TRAVEL_NO_STREAM_AUTO_END`，用于进房后超过 `noStreamAutoEndTimeoutSec` 仍无推流的场景；此路径进入 `failed` 且**不生成回放产物**，`durationSec` 为 `null`。传入其他值返回 `400000`。
- 正常结束返回 `completed`、`endedAt`、`durationSec`，随后开始产物处理。

**播放器方向**

- `build-status` 不返回 `aspectRatio`；播放器方向以进房响应为准。暂停与恢复均不改变 `aspectRatio`。

**删除与归属**

- 同账号下 World 已不存在时幂等返回 `code=0`、`deleted=false`，不返回 `403001`；ID 可解析但跨账号、workspace 不匹配或非 Acting World 时返回 `403001`。
- 删除接口不接受请求体字段 `userAgent`（其他 Travel 控制类接口支持该可选字段，优先于 HTTP `User-Agent`）。
- 删除后详情、构建状态、换凭证均按资源不存在处理；已签发未使用的 `ticket` 不是长期有效引用，进房时会重新校验 World 状态。

**安全与规格**

- `ticket` 有效期 1800 秒且只能成功使用一次，不应持久化为长期访问凭证。
- Acting 功能闸主要在创建与进房时生效；换凭证仍校验规格，未开通返回 `403007`。
- `eventStyle` 是兼容回显字段（通常映射为 `first_frame`），不是创建参数，客户端不应主动回传。

**常见错误码**

| 错误码 | 触发场景 |
| --- | --- |
| `400000` | 参数缺失/空白/超限、非法 `mode`、非法 `failCode`、非法体验时长档位 |
| `401011` | `ticket` 已使用 |
| `403001` | 跨账号 / workspace 不匹配 / 非 Acting 资源 |
| `403003` | 在仅支持主 Key 的接口使用临时 Key |
| `403004` | 指令未通过内容安全策略 |
| `403007` | 规格未开通 |

Travel 级失败原因见状态/列表响应中的 `errorCode`、`errorMessage`（如 `TRAVEL_SESSION_INIT_FAILED`、`TRAVEL_NO_STREAM_AUTO_END`）。完整列表参见 HappyOyster 错误码文档。

## 来源文档

- [HappyOyster Acting Open API参考](../../raw/model-api-reference/world-model-api-reference/happyoyster/happyoyster-acting-openapi-reference.md) · [官网](https://help.aliyun.com/zh/model-studio/happyoyster-acting-openapi-reference)
- [HappyOyster-Acting-创建World API参考](../../raw/_short/happyoyster-acting-create-world-api-reference-47f1f4ec26522c7d.md) · [官网](https://help.aliyun.com/zh/model-studio/happyoyster-acting-create-world-api-reference)
- [HappyOyster-Acting-获取体验凭证 API参考](../../raw/_short/happyoyster-acting-get-travel-credential-api-ref-dfc7dc5832959ca8.md) · [官网](https://help.aliyun.com/zh/model-studio/happyoyster-acting-get-travel-credential-api-reference)
- [HappyOyster-Acting-客户端进入房间 API参考](../../raw/_short/happyoyster-acting-enter-travel-api-reference-56ea4df0a872fdb7.md) · [官网](https://help.aliyun.com/zh/model-studio/happyoyster-acting-enter-travel-api-reference)
- [HappyOyster-Acting-查询Travel状态 API参考](../../raw/_short/happyoyster-acting-query-travel-status-api-refer-bb36f15c26e6c92c.md) · [官网](https://help.aliyun.com/zh/model-studio/happyoyster-acting-query-travel-status-api-reference)
- [HappyOyster-Acting-暂停Travel API参考](../../raw/_short/happyoyster-acting-pause-travel-api-reference-65ff563386f561f7.md) · [官网](https://help.aliyun.com/zh/model-studio/happyoyster-acting-pause-travel-api-reference)
- [HappyOyster-Acting-恢复Travel API参考](../../raw/_short/happyoyster-acting-resume-travel-api-reference-e2cfa0a73db72db0.md) · [官网](https://help.aliyun.com/zh/model-studio/happyoyster-acting-resume-travel-api-reference)
- [HappyOyster-Acting-结束Travel API参考](../../raw/_short/happyoyster-acting-end-travel-api-reference-07665d664cc3dbc3.md) · [官网](https://help.aliyun.com/zh/model-studio/happyoyster-acting-end-travel-api-reference)
- [HappyOyster-Acting-发送文本过程指令 API参考](../../raw/_short/happyoyster-acting-instruct-travel-api-reference-5c29e8efed3870dd.md) · [官网](https://help.aliyun.com/zh/model-studio/happyoyster-acting-instruct-travel-api-reference)
- [HappyOyster-Acting-查询World详情 API参考](../../raw/_short/happyoyster-acting-query-world-detail-api-refere-e3d3323e9887a0c6.md) · [官网](https://help.aliyun.com/zh/model-studio/happyoyster-acting-query-world-detail-api-reference)
- [HappyOyster-Acting-查询World列表 API参考](../../raw/_short/happyoyster-acting-query-world-list-api-referenc-3550b0de031bc3dc.md) · [官网](https://help.aliyun.com/zh/model-studio/happyoyster-acting-query-world-list-api-reference)
- [HappyOyster-Acting-删除World API参考](../../raw/_short/happyoyster-acting-delete-world-api-reference-e7a48c5a6f87668c.md) · [官网](https://help.aliyun.com/zh/model-studio/happyoyster-acting-delete-world-api-reference)
- [HappyOyster-Acting-查询Travel列表 API参考](../../raw/_short/happyoyster-acting-query-travel-list-api-referen-643c3b55678ff459.md) · [官网](https://help.aliyun.com/zh/model-studio/happyoyster-acting-query-travel-list-api-reference)
- [HappyOyster-Acting-查询Travel产物 API参考](../../raw/_short/happyoyster-acting-query-travel-artifacts-api-re-af546d869e863975.md) · [官网](https://help.aliyun.com/zh/model-studio/happyoyster-acting-query-travel-artifacts-api-reference)
- [HappyOyster-Acting-查询World构建状态 API参考](../../raw/_short/happyoyster-acting-query-world-build-status-api--5436f98af63bbe85.md) · [官网](https://help.aliyun.com/zh/model-studio/happyoyster-acting-query-world-build-status-api-reference)


