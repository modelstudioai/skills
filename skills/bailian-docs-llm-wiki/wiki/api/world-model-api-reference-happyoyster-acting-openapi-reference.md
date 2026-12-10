# world model api reference happyoyster acting openapi reference

HappyOyster Acting（角色演绎）OpenAPI 用于以「首帧图 + 自然语言 Prompt」创建一个可实时交互的角色演绎 World，并通过一次性凭证让客户端进入 RTC 房间创建 Travel，在会话过程中用文本指令驱动角色表演，结束后获取录制与合成视频产物。本文汇总 Acting 专属入口的接口清单、鉴权差异、关键参数、状态机与调用约束，供服务端与客户端开发者集成参考。完整接口目录见 [HappyOyster Acting Open API参考](../../raw/model-api-reference/world-model-api-reference/happyoyster/happyoyster-acting-openapi-reference.md)。

## 一、模型与固定能力

Acting 是模型专属入口（`happyoyster-1.0-acting`），以下取值恒定，不需要也不应由客户端自行推导：

| 字段 | 固定值 | 说明 |
| --- | --- | --- |
| `mode` | `3` | 服务端写入；创建/列表接口传入非 `3` 返回 `400000` |
| `creationModel` | `simple` | 无 ScriptList 子模式分支 |
| `uploadMode` | `first_frame` | 仅支持首帧图创建 |
| `version` | `actingV2` | 进房返回；暂停/恢复要求该版本 |
| `perspective` / `playUrl` / `previewUrl` | `null` | Acting 不接受视角参数，播放走 RTC |
| `maxExperienceTimeSec` | `null` | Acting 进房不消费该参数，请勿传入 |

支持地域：新加坡（`ap-southeast-1`）、美国弗吉尼亚（`us-east-1`）。统一域名形态：

```
https://{WorkspaceId}.<region>.maas.aliyuncs.com/api/v2/apps/happyoyster-1.0-acting/openapi/v1/...
```

`{WorkspaceId}` 需替换为真实 Workspace ID。所有响应统一为 `code` / `message` / `data` 结构，`code=0` 表示成功。

## 二、接口清单与鉴权要求

鉴权分两类：**仅主 API Key（`sk-`）** 与 **主/临时 API Key（`sk-`/`st-`）均可**。临时 Key 调用前者返回 `403003`。

| 接口 | 方法与路径（省略公共前缀） | 鉴权 | 建议调用方 |
| --- | --- | --- | --- |
| 创建 World | `POST /worlds` | 仅主 Key | 服务端 |
| 查询 World 构建状态 | `GET /worlds/build-status` | 主/临时 | 服务端或客户端 |
| 获取体验凭证 | `POST /worlds/get-travel-credential` | 仅主 Key | 服务端 |
| 客户端进入房间 | `POST /travels/enter-travel` | 主/临时（以 `ticket` 校验） | 客户端 |
| 查询 Travel 状态 | `GET /travels/status` | 主/临时 | 服务端或客户端 |
| 暂停 / 恢复 / 结束 Travel | `POST /travels/pause`、`/resume`、`/end` | 主/临时 | 服务端或客户端 |
| 发送文本过程指令 | `POST /travels/instruct` | 主/临时 | 服务端或客户端 |
| 查询 World 详情 | `GET /worlds/detail` | 仅主 Key | 服务端 |
| 查询 World 列表 | `GET /worlds` | 仅主 Key | 服务端 |
| 删除 World | `POST /worlds/delete` | 仅主 Key | 服务端 |
| 查询 Travel 列表 | `GET /travels` | 仅主 Key | 服务端 |
| 查询 Travel 产物 | `GET /travels/artifacts` | 仅主 Key | 服务端 |

> **注意**：不要把「查询构建状态」和「查询 World 详情」混用。前者不强制主 Key、可由客户端轮询；后者仅主 Key、面向服务端回显创建参数。构建进度轮询必须使用 build-status 接口。

## 三、关键参数

### 3.1 创建 World

详见 [HappyOyster-Acting-创建World API参考](../../raw/_short/happyoyster-acting-create-world-api-reference-47f1f4ec26522c7d.md)。

| 参数 | 类型 | 必填 | 默认 / 约束 |
| --- | --- | --- | --- |
| `prompt` | string | 是 | 非空，≤ 2000 字符；缺失/空白/超限 `400000` |
| `firstFrameImage` | object | 是 | `url` 或 `base64`（完整 data URI），配 `referenceType`（如 `default`） |
| `async` | boolean | 否 | 默认 `true`，立即返回 `encryptedWorldId` |
| `resolution` | string | 否 | 默认 `480p`，可选 `480p` / `720p` |
| `aspectRatio` | string | 否 | 默认 `9:16`，可选 `9:16` / `16:9`；横屏须显式传 `16:9` |
| `creationModel` / `uploadMode` | string | 否 | 仅支持 `simple` / `first_frame` |

- **异步模式（推荐）**：接口立即返回，客户端轮询构建状态。
- **同步模式**（`async=false`）：服务端每 3s 轮询、最长 120s；超时仍返回 `generating`，客户端需转为自行轮询。
- 首帧方向建议与 `aspectRatio` 一致（竖屏推流配竖屏首帧）。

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

### 3.2 构建状态与体验凭证

- 构建状态返回 `status`：`generating` / `ready` / `failed`；`firstFrame` 在未生成或失败时为 `null`；`name`、`mode` 仅在 `ready` 时返回。建议每 3–5 秒轮询，参见 [HappyOyster-Acting-查询World构建状态 API参考](../../raw/_short/happyoyster-acting-query-world-build-status-api--5436f98af63bbe85.md)。
- 体验凭证：请求体仅需 `encryptedWorldId`（须属当前主账号、Acting 模型、状态 `ready`）。返回 `ticket`（`tk_` 前缀）、`expiresIn=1800`（固定 30 分钟）、`encryptedWorldId`。**一次性使用**，重复使用进房返回 `401011`。规格未开通返回 `403007`。

> **注意**：换取凭证**不会创建 Travel**，Travel 只在进房成功时创建；`ticket` 只应下发给准备立即进房的客户端，不要持久化为长期访问凭证。

### 3.3 进入房间

请求体仅 `ticket`。响应关键字段（见 [HappyOyster-Acting-客户端进入房间 API参考](../../raw/_short/happyoyster-acting-enter-travel-api-reference-56ea4df0a872fdb7.md)）：

- `encryptedTravelId`：后续状态查询、暂停、恢复、结束、产物查询的唯一句柄。
- `rtcConfig`：`channelId` / `appId` / `token` / `userId`（固定 `user_1`）；**为 `null` 时不可开始播放**。
- `aspectRatio`：播放器方向的唯一权威来源。
- `noStreamAutoEndTimeoutSec`：示例为 `30`，超时未收到推流需按失败结束处理。
- `firstFrame`、`version=actingV2`、`mode=3`、`creationModel=simple`。

### 3.4 过程指令与控制

| 接口 | 关键参数 | 前置状态 |
| --- | --- | --- |
| `instruct` | `content`（必填，≤2000 字符）、`clientRequestId`（可选幂等键）、`userAgent` | `running` 或 `paused` |
| `pause` | `encryptedTravelId`、`userAgent` | `running` |
| `resume` | `encryptedTravelId`、`userAgent` | 已查询确认为 `paused` |
| `end` | `encryptedTravelId`、`failCode`（可选）、`userAgent` | 未进入终态 |

- `clientRequestId` 推荐 `[A-Za-z0-9_-]{1,32}`，**仅用于计费去重**，不保证指令只执行一次；缺省或格式不符时服务端回退网关 `request_id`，仍不可用则用随机键，不会报参数错误。
- `failCode` 当前仅支持 `TRAVEL_NO_STREAM_AUTO_END`，其他值返回 `400000`；该结束方式进入 `failed` 且**不生成回放产物**。正常结束进入 `completed` 并返回 `endedAt`、`durationSec`。
- `userAgent` 优先于 HTTP `User-Agent`；**删除 World 接口不接受该字段**。

### 3.5 列表与产物

- World 列表 / Travel 列表：`page` 默认 1（≤0 按 1），`pageSize` 默认 20（≤0 按 20，>100 按 100），`status` 未知值不筛选；Travel 列表额外支持 `encryptedWorldId` 过滤，且**不支持 `mode` Query 参数**。响应含 `items` 与 `pagination`（`page`/`pageSize`/`total`/`hasMore`）。
- 产物：Travel 须为 `completed` 且原片 URL 可用。返回 `composeStatus`（`processing` / `ready`）与四路 `video`：`original`、`withWatermark`、`withInstruction`、`withInstructionAndWatermark`，每路含 `url` / `status` / `resolution` / `durationSec`。对外交付推荐 `withInstructionAndWatermark`，参见 [HappyOyster-Acting-查询Travel产物 API参考](../../raw/_short/happyoyster-acting-query-travel-artifacts-api-re-af546d869e863975.md)。

> **注意**：产物示例中 `original.resolution` 为 `720p`，而创建 World 的默认分辨率是 `480p`；合成分支的 `resolution` 常为 `null`。请以创建时提交的 `resolution` 与实际返回值为准，不要按示例硬编码。

## 四、典型调用流程

1. **服务端**：`POST /worlds`（主 Key，`async=true`）→ 得到 `encryptedWorldId`。
2. **服务端/客户端**：每 3–5s 轮询 `GET /worlds/build-status`，直到 `ready`（或 `failed` 终止）。
3. **服务端**：`POST /worlds/get-travel-credential`（主 Key）→ 得到一次性 `ticket`，立即下发客户端。
4. **客户端**：`POST /travels/enter-travel` → 得到 `encryptedTravelId` + `rtcConfig` + `aspectRatio`，按 `aspectRatio` 布局播放器并入会拉流。
5. **会话中**：每 2–5s 调用 `GET /travels/status`，可携带 `clientStreamStatus` 与 `clientStreamStatusTimeMs` 上报心跳；按需 `instruct` / `pause` / `resume`。
6. **结束**：`POST /travels/end`（正常结束省略 `failCode`；无推流超时传 `TRAVEL_NO_STREAM_AUTO_END`）。
7. **服务端**：`completed` 后轮询 `GET /travels/artifacts` 直到 `composeStatus=ready`，取所需视频分支。
8. **清理**：按需 `POST /worlds/delete`。

`clientStreamStatus` 可选值（大小写不敏感，无法识别的值被忽略）：`DISCONNECTED`、`CONNECTING`、`CONNECTED`、`PLAYING`、`BUFFERING`、`PAUSED`、`RECONNECTING`。其中 `PAUSED` 表示客户端暂停播放，**不等同于服务端 pause**。

## 五、限制与注意事项

- **状态收敛以查询为准**：暂停是异步确认，通常存在约 3 秒状态屏障。收到 `status=paused` 的成功响应后，若要立即恢复或执行依赖暂停态的操作，必须继续轮询状态接口确认为 `paused`。同理，恢复后应确认回到 `running`。参见 [HappyOyster-Acting-暂停Travel API参考](../../raw/_short/happyoyster-acting-pause-travel-api-reference-65ff563386f561f7.md)。
- **paused 下发指令不会自动恢复**：`instruct` 在 `paused` 状态只接受指令，需另行调用 `resume`。
- **终态不可写**：已结束或失败的 Travel 不能恢复、不能发指令。
- **画幅只在进房时确定**：build-status 不返回 `aspectRatio`；暂停/恢复不改变画幅，客户端保持进房时的方向。
- **构建可能后置失败**：URL 图片异步转存后校验失败时，World 可能由 `generating` 转为 `failed`。
- **删除语义**：同账号下 World 已不存在时返回 `code=0`、`deleted=false`（不返回 `403001`）；ID 可解析但跨账号、workspace 不匹配或非 Acting World 时返回 `403001`。删除后详情/构建状态/换凭证按资源不存在处理，已签发未使用的 `ticket` 在进房时仍会重新校验 World 状态。
- **兼容字段不要回传**：World 详情中的 `eventStyle` 是兼容回显字段（通常映射为 `first_frame`），不是 Acting 创建参数；`perspective`、`layout`、`narrative`、`scriptList` 等在 Acting 下为 `null`。
- **常见错误码**：`400000` 参数非法（含非法 `mode`、非法 `failCode`、非法 `maxExperienceTimeSec` 档位）、`403003` 临时 Key 调用主 Key 专属接口、`403007` 规格未开通、`403004` 指令内容安全拦截、`403001` 资源归属/类型不匹配、`401011` ticket 重复使用。Travel 级失败原因见状态/列表响应的 `errorCode`、`errorMessage`（如 `TRAVEL_SESSION_INIT_FAILED`、`TRAVEL_NO_STREAM_AUTO_END`）。

> **注意**：Travel 列表接口的 `status` 枚举文档仅列出 `init` / `pending` / `running` / `failed` / `completed`，未包含暂停接口返回的 `paused`。按 `paused` 过滤前请以实际接口行为验证，或改用 `GET /travels/status` 判断单个 Travel 是否处于暂停态。

## 来源文档

- [HappyOyster Acting Open API参考](../../raw/model-api-reference/world-model-api-reference/happyoyster/happyoyster-acting-openapi-reference.md) · [官网](https://help.aliyun.com/zh/model-studio/happyoyster-acting-openapi-reference)
- [HappyOyster-Acting-创建World API参考](../../raw/_short/happyoyster-acting-create-world-api-reference-47f1f4ec26522c7d.md) · [官网](https://help.aliyun.com/zh/model-studio/happyoyster-acting-create-world-api-reference)
- [HappyOyster-Acting-查询World构建状态 API参考](../../raw/_short/happyoyster-acting-query-world-build-status-api--5436f98af63bbe85.md) · [官网](https://help.aliyun.com/zh/model-studio/happyoyster-acting-query-world-build-status-api-reference)
- [HappyOyster-Acting-获取体验凭证 API参考](../../raw/_short/happyoyster-acting-get-travel-credential-api-ref-dfc7dc5832959ca8.md) · [官网](https://help.aliyun.com/zh/model-studio/happyoyster-acting-get-travel-credential-api-reference)
- [HappyOyster-Acting-客户端进入房间 API参考](../../raw/_short/happyoyster-acting-enter-travel-api-reference-56ea4df0a872fdb7.md) · [官网](https://help.aliyun.com/zh/model-studio/happyoyster-acting-enter-travel-api-reference)
- [HappyOyster-Acting-查询Travel状态 API参考](../../raw/_short/happyoyster-acting-query-travel-status-api-refer-bb36f15c26e6c92c.md) · [官网](https://help.aliyun.com/zh/model-studio/happyoyster-acting-query-travel-status-api-reference)
- [HappyOyster-Acting-暂停Travel API参考](../../raw/_short/happyoyster-acting-pause-travel-api-reference-65ff563386f561f7.md) · [官网](https://help.aliyun.com/zh/model-studio/happyoyster-acting-pause-travel-api-reference)
- [HappyOyster-Acting-恢复Travel API参考](../../raw/_short/happyoyster-acting-resume-travel-api-reference-e2cfa0a73db72db0.md) · [官网](https://help.aliyun.com/zh/model-studio/happyoyster-acting-resume-travel-api-reference)
- [HappyOyster-Acting-结束Travel API参考](../../raw/_short/happyoyster-acting-end-travel-api-reference-07665d664cc3dbc3.md) · [官网](https://help.aliyun.com/zh/model-studio/happyoyster-acting-end-travel-api-reference)
- [HappyOyster-Acting-查询World详情 API参考](../../raw/_short/happyoyster-acting-query-world-detail-api-refere-e3d3323e9887a0c6.md) · [官网](https://help.aliyun.com/zh/model-studio/happyoyster-acting-query-world-detail-api-reference)
- [HappyOyster-Acting-发送文本过程指令 API参考](../../raw/_short/happyoyster-acting-instruct-travel-api-reference-5c29e8efed3870dd.md) · [官网](https://help.aliyun.com/zh/model-studio/happyoyster-acting-instruct-travel-api-reference)
- [HappyOyster-Acting-查询World列表 API参考](../../raw/_short/happyoyster-acting-query-world-list-api-referenc-3550b0de031bc3dc.md) · [官网](https://help.aliyun.com/zh/model-studio/happyoyster-acting-query-world-list-api-reference)
- [HappyOyster-Acting-查询Travel列表 API参考](../../raw/_short/happyoyster-acting-query-travel-list-api-referen-643c3b55678ff459.md) · [官网](https://help.aliyun.com/zh/model-studio/happyoyster-acting-query-travel-list-api-reference)
- [HappyOyster-Acting-删除World API参考](../../raw/_short/happyoyster-acting-delete-world-api-reference-e7a48c5a6f87668c.md) · [官网](https://help.aliyun.com/zh/model-studio/happyoyster-acting-delete-world-api-reference)
- [HappyOyster-Acting-查询Travel产物 API参考](../../raw/_short/happyoyster-acting-query-travel-artifacts-api-re-af546d869e863975.md) · [官网](https://help.aliyun.com/zh/model-studio/happyoyster-acting-query-travel-artifacts-api-reference)


