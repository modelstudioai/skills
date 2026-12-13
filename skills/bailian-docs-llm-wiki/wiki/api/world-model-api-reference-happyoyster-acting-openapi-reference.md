# world model api reference happyoyster acting openapi reference

HappyOyster Acting 是百炼 World Model 中的「角色演绎」模式（`mode=3`、`creationModel=simple`、`uploadMode=first_frame`），通过自然语言 Prompt + 首帧图创建 World，再由客户端进房建立 Travel，经 RTC 实时拉流观看并用文本指令驱动角色表演。本文汇总 Acting OpenAPI 的接口清单、鉴权分层、关键参数、状态流转与调用约束，完整接口目录见 [HappyOyster Acting Open API参考](../../raw/model-api-reference/world-model-api-reference/happyoyster/happyoyster-acting-openapi-reference.md)。

## 调用地址与鉴权

所有接口共用同一 Base URL，`{WorkspaceId}` 需替换为真实 Workspace ID：

| 地域 | Base URL |
| --- | --- |
| 新加坡 | `https://{WorkspaceId}.ap-southeast-1.maas.aliyuncs.com/api/v2/apps/happyoyster-1.0-acting/openapi/v1` |
| 美国（弗吉尼亚） | `https://{WorkspaceId}.us-east-1.maas.aliyuncs.com/api/v2/apps/happyoyster-1.0-acting/openapi/v1` |

请求头统一为 `Authorization: Bearer $DASHSCOPE_API_KEY`；POST 接口必须带 `Content-Type: application/json`。

鉴权分两层，**这是接入时最容易踩坑的地方**：

- **仅主 API Key（`sk-` 开头）**：创建 World、获取体验凭证、查询 World 详情/列表、删除 World、查询 Travel 列表、查询 Travel 产物。临时 Key（`st-` 开头）调用返回 `403003`。这些接口应由**您的服务端**调用。
- **主 Key 或临时 Key 均可**：查询 World 构建状态、进入房间、查询 Travel 状态、暂停/恢复/结束 Travel、发送文本指令。可由客户端直接调用。

## 接口清单

| 功能 | 方法 | 路径（相对 Base URL） | 鉴权 |
| --- | --- | --- | --- |
| 创建 World | POST | `/worlds` | 主 Key |
| 查询 World 构建状态 | GET | `/worlds/build-status` | 主/临时 |
| 查询 World 详情 | GET | `/worlds/detail` | 主 Key |
| 查询 World 列表 | GET | `/worlds` | 主 Key |
| 删除 World | POST | `/worlds/delete` | 主 Key |
| 获取体验凭证 | POST | `/worlds/get-travel-credential` | 主 Key |
| 客户端进入房间 | POST | `/travels/enter-travel` | 主/临时 |
| 查询 Travel 状态 | GET | `/travels/status` | 主/临时 |
| 发送文本过程指令 | POST | `/travels/instruct` | 主/临时 |
| 暂停 Travel | POST | `/travels/pause` | 主/临时 |
| 恢复 Travel | POST | `/travels/resume` | 主/临时 |
| 结束 Travel | POST | `/travels/end` | 主/临时 |
| 查询 Travel 列表 | GET | `/travels` | 主 Key |
| 查询 Travel 产物 | GET | `/travels/artifacts` | 主 Key |

响应统一为 `{ "code": 0, "message": null, "data": {...} }`，`code=0` 为成功，失败时 `data` 为 `null`。

## 标准调用流程

1. **创建 World**（服务端，主 Key）：提交 `prompt` + `firstFrameImage`，立即拿到 `encryptedWorldId`。
2. **轮询构建状态**：每 3–5 秒查一次 `/worlds/build-status`，直到 `status` 为 `ready` 或 `failed`。
3. **换取 ticket**（服务端，主 Key）：World `ready` 后调用 `/worlds/get-travel-credential`，得到一次性 `ticket`，安全下发给准备立即进房的客户端。
4. **进房**（客户端）：`/travels/enter-travel` 成功即创建 Travel，返回 `encryptedTravelId` 与 `rtcConfig`。
5. **RTC 拉流 + 状态轮询**：每 2–5 秒查 `/travels/status`，可同时上报客户端播放心跳。
6. **过程控制**：`/travels/instruct` 发指令，`/travels/pause`、`/travels/resume` 控制生成。
7. **结束与取产物**：`/travels/end` 结束后进入 `completed`，再查 `/travels/artifacts` 获取回放视频。

### 1. 创建 World

详见 [HappyOyster-Acting-创建World API参考](../../raw/_short/happyoyster-acting-create-world-api-reference-47f1f4ec26522c7d.md)。

| 参数 | 类型 | 必填 | 说明 |
| --- | --- | --- | --- |
| `async` | boolean | 否 | 默认 `true`，立即返回后台构建；`false` 时服务端每 3s 轮询、最长 120s，超时降级为异步 |
| `prompt` | string | 是 | 角色/场景/演绎目标描述，非空，≤2000 字符 |
| `firstFrameImage` | object | 是 | `url` 或 `base64`（完整 data URI）二选一，配 `referenceType`（如 `default`） |
| `resolution` | string | 否 | `480p`（默认）/ `720p` |
| `aspectRatio` | string | 否 | `9:16`（默认，竖屏）/ `16:9`（横屏），建议与首帧图方向一致 |
| `creationModel` | string | 否 | 恒为 `simple` |
| `uploadMode` | string | 否 | 恒为 `first_frame` |

```bash
curl --location 'https://{WorkspaceId}.ap-southeast-1.maas.aliyuncs.com/api/v2/apps/happyoyster-1.0-acting/openapi/v1/worlds' \
  -H "Authorization: Bearer $DASHSCOPE_API_KEY" \
  -H 'Content-Type: application/json' \
  -d '{
    "async": true,
    "prompt": "客厅沙发上的轻松对谈，角色自然看向镜头",
    "resolution": "480p",
    "aspectRatio": "9:16",
    "firstFrameImage": {
      "url": "https://example.com/first-frame.png",
      "referenceType": "default"
    }
  }'
```

> **注意**：Acting 入口不接受 `mode` 参数（服务端按 `3` 写入），显式传入非 `3` 的值会返回 `400000`；查询 World 列表同理。`perspective`、`scriptList`、`sceneImage`、`roleImage` 等属于其他模式的字段在 Acting 详情中固定回显 `null`，不要主动回传。

### 2. 构建状态与 World 元数据

`/worlds/build-status` 返回 `status`（`generating` / `ready` / `failed`）与 `firstFrame`；`name`、`mode` 仅在 `ready` 时返回。URL 图片异步转存后校验失败，World 可能从 `generating` 直接转 `failed`。

> **注意**：构建状态接口**不返回 `aspectRatio`**，播放器方向必须以进房响应中的 `aspectRatio` 为准；构建进度轮询也不要用 `/worlds/detail`（该接口仅主 Key 可用，面向服务端回显完整创建参数）。详情中的 `eventStyle` 只是兼容回显字段（通常映射为 `first_frame`），不是创建参数。

### 3. 体验凭证与进房

[HappyOyster-Acting-获取体验凭证 API参考](../../raw/_short/happyoyster-acting-get-travel-credential-api-ref-dfc7dc5832959ca8.md) 只校验 World 归属、状态与规格，**不创建 Travel**：

- 入参仅 `encryptedWorldId`，World 必须属于当前主账号、属于 Acting 模型且 `status=ready`。
- 返回 `ticket`（`tk_` 前缀）、`expiresIn=1800`（30 分钟）、`encryptedWorldId`。
- `ticket` 一次性，过期或已使用需重新换取；重复使用进房返回 `401011`。规格未开通返回 `403007`。

进房接口 [HappyOyster-Acting-客户端进入房间 API参考](../../raw/_short/happyoyster-acting-enter-travel-api-reference-56ea4df0a872fdb7.md) 入参仅 `ticket`，成功后返回：

| 字段 | 说明 |
| --- | --- |
| `encryptedTravelId` | 后续状态查询、暂停/恢复/结束、产物查询的唯一标识 |
| `mode` / `creationModel` / `version` | 恒为 `3` / `simple` / `actingV2` |
| `rtcConfig` | `channelId`、`appId`、`token`、`userId`（固定 `user_1`）；无可用推流频道时为 `null`，此时不能开始播放 |
| `firstFrame` | World 首帧 URL |
| `aspectRatio` | 播放器画幅，暂停/恢复不会改变 |
| `noStreamAutoEndTimeoutSec` | 无推流自动结束超时（示例 `30`） |
| `playUrl` / `maxExperienceTimeSec` | 固定 `null` |

> **注意**：Acting 进房**不消费 `maxExperienceTimeSec`**，请勿传入；传入非法档位会在模型分流前返回 `400000`。`playUrl` 目前固定为 `null`，播放一律走 `rtcConfig`。

### 4. 过程指令与暂停/恢复

发送指令（`/travels/instruct`）：

- `content`：必填、非空白，≤2000 字符，超限返回 `400000`；内容安全不通过返回 `403004`。
- `clientRequestId`：可选，**计费幂等键**，推荐 `[A-Za-z0-9_-]{1,32}`。同一逻辑指令重试复用同值以避免重复计费；缺省或格式不符不会报参数错误，服务端回退用网关 `request_id`，仍不可用则用随机键。该字段**只保证计费去重，不保证指令只执行一次**。
- 响应 `accepted=true` 表示已进入处理流程，实际执行结果通过状态查询的 `userInstructions` 观察。
- 允许状态：`running` 或 `paused`。

> **注意**：在 `paused` 状态发送指令**只会被接受，不会自动恢复** Travel，需要继续生成必须另行调用 `/travels/resume`（见 [HappyOyster-Acting-发送文本过程指令 API参考](../../raw/_short/happyoyster-acting-instruct-travel-api-reference-5c29e8efed3870dd.md)）。

暂停/恢复的前置状态分别为 `running` 和 `paused`，请求体为 `encryptedTravelId` + 可选 `userAgent`（优先于 HTTP `User-Agent`，用于 SDK 版本统计）。

> **注意**：暂停/恢复的响应 `status`（`paused` / `running`）是**目标状态而非确认状态**。暂停确认是异步过程，通常存在约 3 秒状态屏障；若后续要立即恢复或执行依赖暂停态的操作，必须继续轮询 `/travels/status` 直到实际状态收敛（见 [HappyOyster-Acting-暂停Travel API参考](../../raw/_short/happyoyster-acting-pause-travel-api-reference-65ff563386f561f7.md)）。已结束或失败的 Travel 不能恢复。

### 5. 状态查询与心跳上报

`GET /travels/status?encryptedTravelId=...`，建议 2–5 秒一次。可选携带客户端心跳：

- `clientStreamStatus`：大小写不敏感，取值 `DISCONNECTED` / `CONNECTING` / `CONNECTED` / `PLAYING` / `BUFFERING` / `PAUSED` / `RECONNECTING`，无法识别的值被忽略。
- `clientStreamStatusTimeMs`：状态变更毫秒时间戳，与上一字段配套。

响应含 `status`、`rtcStatus`（如 `PUSHING`）、`updateTime`、`userInstructions`（含 `relativeStartTimeMs`/`relativeEndTimeMs`/`status`）、`chapters`（`chapterId`、`title`、`brief`、`actRange`、`startTime`、`endTime`、`chapterImage`）。`status=failed` 时这些字段为 `null`，改看 `errorCode` / `errorMessage`。

> **注意**：客户端 `clientStreamStatus=PAUSED` 表示本地暂停播放，**不等同于**服务端 Travel 的 `paused` 状态，两者需分别维护。

### 6. 结束 Travel 与产物

`POST /travels/end`，请求体 `encryptedTravelId`，可选 `failCode`、`userAgent`：

- 省略 `failCode`：正常结束，`status=completed`，返回 `endedAt`、`durationSec`，随后开始合成产物。
- `failCode=TRAVEL_NO_STREAM_AUTO_END`：进房后超过 `noStreamAutoEndTimeoutSec` 仍无推流的场景，`status=failed`，**不生成回放产物**。传入其他值返回 `400000`。

产物查询 `GET /travels/artifacts?encryptedTravelId=...`（主 Key，Travel 需 `completed`），返回 `composeStatus`（`processing` / `ready`）与四路视频：

| 变体 | 说明 |
| --- | --- |
| `original` | 录制原片，返回 `resolution`、`durationSec` |
| `withWatermark` | 加水印 |
| `withInstruction` | 叠加用户过程指令 |
| `withInstructionAndWatermark` | 指令 + 水印，**对外交付推荐** |

每个变体含 `url`、`status`、`resolution`、`durationSec`；合成未完成时 `url=null`、`status=processing`。原片 URL 可用是返回产物响应的前提，合成变体需继续轮询 `composeStatus`。

> **注意**：产物示例中 `original.resolution` 为 `720p`，而创建 World 默认 `resolution=480p`；实际分辨率以创建时传入值与产物响应为准，不要按示例硬编码。合成变体的 `resolution` 常为 `null`。

### 7. 列表与删除

World 列表 `GET /worlds`、Travel 列表 `GET /travels`（均主 Key，自动按 Acting 隔离，不会返回 Directing / Adventure 资源）：

- `page` 默认 1（`<=0` 按 1）；`pageSize` 默认 20（`<=0` 按 20，`>100` 按 100）。
- World 列表 `status` 可选 `generating` / `ready` / `failed`；Travel 列表 `status` 可选 `init` / `pending` / `running` / `failed` / `completed`，另支持 `encryptedWorldId` 过滤。未知值不筛选。
- Travel 列表**不支持 `mode` Query 参数**。
- 响应 `pagination` 含 `page`、`pageSize`、`total`、`hasMore`。

删除 World `POST /worlds/delete`，请求体仅 `encryptedWorldId`（**不接受 `userAgent`**）：

- 同账号下 World 已不存在：幂等返回 `code=0`、`deleted=false`，不报 `403001`。
- ID 可解析但跨账号、workspace 不匹配或资源非 Acting World：返回 `403001`。
- 删除后详情、构建状态、换凭证均按资源不存在处理。

> **注意**：已签发但未使用的 `ticket` 不构成对 World 的长期有效引用——进房时会重新校验 World 可用状态，删除 World 后旧 ticket 不可用（见 [HappyOyster-Acting-删除World API参考](../../raw/_short/happyoyster-acting-delete-world-api-reference-e7a48c5a6f87668c.md)）。

## 状态机速查

- **World**：`generating` → `ready` → （删除）；异常分支 `generating` → `failed`。仅 `ready` 可换凭证/进房。
- **Travel**：`init` → `pending` → `running` ⇄ `paused` → `completed`；异常分支 → `failed`（含无推流超时结束）。终态（`completed` / `failed`）不可写、不可恢复。

## 常见错误码

| 错误码 | 典型触发场景 |
| --- | --- |
| `400000` | 参数缺失/空白/超限（`prompt`、`content`）、传入非 `3` 的 `mode`、非法 `maxExperienceTimeSec` 档位、不支持的 `failCode` |
| `401011` | `ticket` 已使用或失效 |
| `403001` | 跨账号、workspace 不匹配或资源不属于 Acting |
| `403003` | 在仅支持主 Key 的接口上使用临时 API Key |
| `403004` | 指令未通过内容安全策略 |
| `403007` | World 对应规格未开通（功能闸） |

Travel 级失败原因（如 `TRAVEL_SESSION_INIT_FAILED`、`TRAVEL_NO_STREAM_AUTO_END`）通过状态/列表响应的 `errorCode`、`errorMessage` 返回，完整列表参见 HappyOyster 错误码文档。

## 接入检查清单

- 主 Key 只留在服务端；客户端仅持有临时 Key 或一次性 `ticket`。
- `ticket` 不做持久化缓存，换取后立刻下发进房。
- 所有异步状态（World 构建、暂停/恢复确认、产物合成）都以查询接口结果为准，不信任写接口的即时返回。
- 指令重试务必复用 `clientRequestId`，避免重复计费。
- 播放器方向取自进房响应的 `aspectRatio`；`rtcConfig=null` 时不要启动播放，并留意 `noStreamAutoEndTimeoutSec` 自动失败结束。

## 来源文档

- [HappyOyster Acting Open API参考](../../raw/model-api-reference/world-model-api-reference/happyoyster/happyoyster-acting-openapi-reference.md) · [官网](https://help.aliyun.com/zh/model-studio/happyoyster-acting-openapi-reference)
- [HappyOyster-Acting-创建World API参考](../../raw/_short/happyoyster-acting-create-world-api-reference-47f1f4ec26522c7d.md) · [官网](https://help.aliyun.com/zh/model-studio/happyoyster-acting-create-world-api-reference)
- [HappyOyster-Acting-获取体验凭证 API参考](../../raw/_short/happyoyster-acting-get-travel-credential-api-ref-dfc7dc5832959ca8.md) · [官网](https://help.aliyun.com/zh/model-studio/happyoyster-acting-get-travel-credential-api-reference)
- [HappyOyster-Acting-客户端进入房间 API参考](../../raw/_short/happyoyster-acting-enter-travel-api-reference-56ea4df0a872fdb7.md) · [官网](https://help.aliyun.com/zh/model-studio/happyoyster-acting-enter-travel-api-reference)
- [HappyOyster-Acting-查询Travel状态 API参考](../../raw/_short/happyoyster-acting-query-travel-status-api-refer-bb36f15c26e6c92c.md) · [官网](https://help.aliyun.com/zh/model-studio/happyoyster-acting-query-travel-status-api-reference)
- [HappyOyster-Acting-暂停Travel API参考](../../raw/_short/happyoyster-acting-pause-travel-api-reference-65ff563386f561f7.md) · [官网](https://help.aliyun.com/zh/model-studio/happyoyster-acting-pause-travel-api-reference)
- [HappyOyster-Acting-查询World构建状态 API参考](../../raw/_short/happyoyster-acting-query-world-build-status-api--5436f98af63bbe85.md) · [官网](https://help.aliyun.com/zh/model-studio/happyoyster-acting-query-world-build-status-api-reference)
- [HappyOyster-Acting-恢复Travel API参考](../../raw/_short/happyoyster-acting-resume-travel-api-reference-e2cfa0a73db72db0.md) · [官网](https://help.aliyun.com/zh/model-studio/happyoyster-acting-resume-travel-api-reference)
- [HappyOyster-Acting-发送文本过程指令 API参考](../../raw/_short/happyoyster-acting-instruct-travel-api-reference-5c29e8efed3870dd.md) · [官网](https://help.aliyun.com/zh/model-studio/happyoyster-acting-instruct-travel-api-reference)
- [HappyOyster-Acting-查询World详情 API参考](../../raw/_short/happyoyster-acting-query-world-detail-api-refere-e3d3323e9887a0c6.md) · [官网](https://help.aliyun.com/zh/model-studio/happyoyster-acting-query-world-detail-api-reference)
- [HappyOyster-Acting-查询World列表 API参考](../../raw/_short/happyoyster-acting-query-world-list-api-referenc-3550b0de031bc3dc.md) · [官网](https://help.aliyun.com/zh/model-studio/happyoyster-acting-query-world-list-api-reference)
- [HappyOyster-Acting-删除World API参考](../../raw/_short/happyoyster-acting-delete-world-api-reference-e7a48c5a6f87668c.md) · [官网](https://help.aliyun.com/zh/model-studio/happyoyster-acting-delete-world-api-reference)
- [HappyOyster-Acting-查询Travel列表 API参考](../../raw/_short/happyoyster-acting-query-travel-list-api-referen-643c3b55678ff459.md) · [官网](https://help.aliyun.com/zh/model-studio/happyoyster-acting-query-travel-list-api-reference)
- [HappyOyster-Acting-查询Travel产物 API参考](../../raw/_short/happyoyster-acting-query-travel-artifacts-api-re-af546d869e863975.md) · [官网](https://help.aliyun.com/zh/model-studio/happyoyster-acting-query-travel-artifacts-api-reference)
- [HappyOyster-Acting-结束Travel API参考](../../raw/_short/happyoyster-acting-end-travel-api-reference-07665d664cc3dbc3.md) · [官网](https://help.aliyun.com/zh/model-studio/happyoyster-acting-end-travel-api-reference)


