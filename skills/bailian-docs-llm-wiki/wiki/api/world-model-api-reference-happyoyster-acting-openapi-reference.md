# world model api reference happyoyster acting openapi reference

HappyOyster Acting 是百炼 World Model 下的角色演绎（Acting）能力，通过一组 OpenAPI 完成「创建 World → 轮询构建 → 换取体验凭证 → 客户端进房 → 过程控制 → 结束并取产物」的完整链路。本文汇总 [HappyOyster Acting Open API参考](../../raw/model-api-reference/world-model-api-reference/happyoyster/happyoyster-acting-openapi-reference.md) 下各接口的调用地址、鉴权要求、关键参数与状态约束，供服务端与客户端集成时查阅。所有接口均为模型专属入口（`happyoyster-1.0-acting`），自动按 Acting 模型隔离资源。

## 一、能力范围与固定约定

Acting 只支持一种创建形态，以下字段为服务端固定值，无需（也不应）自行指定：

| 字段 | 固定值 | 说明 |
| --- | --- | --- |
| `mode` | `3` | Acting 模型标识；创建接口传入非 `3` 返回 `400000` |
| `creationModel` | `simple` | 不支持 ScriptList 等子模式 |
| `uploadMode` | `first_frame` | 仅支持首帧图创建 |
| `version` | `actingV2` | 进房响应固定返回，暂停/恢复/指令均要求该版本 |
| `perspective` / `layout` / `narrative` / `scriptList` | `null` | Acting 不接受这些创建参数 |

支持的规格：分辨率 `480p`（默认）/ `720p`；画幅 `9:16`（默认竖屏）/ `16:9`（横屏）。详见 [HappyOyster-Acting-创建World API参考](../../raw/_short/happyoyster-acting-create-world-api-reference-47f1f4ec26522c7d.md)。

## 二、接口清单与鉴权矩阵

Base URL（`{WorkspaceId}` 替换为真实 Workspace ID）：

- 新加坡：`https://{WorkspaceId}.ap-southeast-1.maas.aliyuncs.com/api/v2/apps/happyoyster-1.0-acting/openapi/v1`
- 美国（弗吉尼亚）：`https://{WorkspaceId}.us-east-1.maas.aliyuncs.com/api/v2/apps/happyoyster-1.0-acting/openapi/v1`

| 接口 | 方法 | 路径 | 鉴权 | 典型调用方 |
| --- | --- | --- | --- | --- |
| 创建 World | POST | `/worlds` | 仅主 Key | 服务端 |
| 查询 World 构建状态 | GET | `/worlds/build-status` | 主/临时 Key | 服务端或客户端 |
| 获取体验凭证 | POST | `/worlds/get-travel-credential` | 仅主 Key | 服务端 |
| 客户端进入房间 | POST | `/travels/enter-travel` | 主/临时 Key + ticket | 客户端 |
| 查询 Travel 状态 | GET | `/travels/status` | 主/临时 Key | 服务端或客户端 |
| 暂停 Travel | POST | `/travels/pause` | 主/临时 Key | 服务端或客户端 |
| 恢复 Travel | POST | `/travels/resume` | 主/临时 Key | 服务端或客户端 |
| 结束 Travel | POST | `/travels/end` | 主/临时 Key | 服务端或客户端 |
| 发送文本过程指令 | POST | `/travels/instruct` | 主/临时 Key | 服务端或客户端 |
| 查询 World 详情 | GET | `/worlds/detail` | 仅主 Key | 服务端 |
| 查询 World 列表 | GET | `/worlds` | 仅主 Key | 服务端 |
| 删除 World | POST | `/worlds/delete` | 仅主 Key | 服务端 |
| 查询 Travel 列表 | GET | `/travels` | 仅主 Key | 服务端 |
| 查询 Travel 产物 | GET | `/travels/artifacts` | 仅主 Key | 服务端 |

鉴权头统一为 `Authorization: Bearer $DASHSCOPE_API_KEY`；POST 请求需带 `Content-Type: application/json`。主 API Key 以 `sk-` 开头，临时 API Key 以 `st-` 开头，在「仅主 Key」接口上使用临时 Key 返回 `403003`。

> **注意**：不要把「查询类接口都可用临时 Key」当作通用规则。构建状态、Travel 状态查询允许临时 Key，但 World 详情、World 列表、Travel 列表、Travel 产物查询均**仅支持主 API Key**。客户端侧只应持有临时 Key 或 ticket，账号级管理接口必须留在服务端。

## 三、标准调用流程

### 1. 创建 World（异步优先）

必填 `prompt`（自然语言描述角色/场景/演绎目标，非空，≤2000 字符）与 `firstFrameImage`（`url` 或完整 data URI 形式的 `base64`，配 `referenceType`）。可选 `async`、`resolution`、`aspectRatio`。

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

- `async=true`（默认，推荐）：立即返回 `encryptedWorldId`，后台异步构建。
- `async=false`：服务端每 3 秒内部轮询，最长等待 120 秒；超时仍返回 `generating`，客户端需转为自行轮询。

> **注意**：同步模式并不保证一次调用拿到 `ready`，超时后会降级为异步语义。集成时必须实现轮询分支，不能假设 `async=false` 一定返回就绪 World。

### 2. 轮询构建状态

`GET /worlds/build-status?encryptedWorldId=...`，建议每 3–5 秒轮询至 `ready` 或 `failed`。响应含 `status`、`firstFrame`，`ready` 时额外返回 `name`、`mode`。参见 [HappyOyster-Acting-查询World构建状态 API参考](../../raw/_short/happyoyster-acting-query-world-build-status-api--5436f98af63bbe85.md)。

- URL 图片异步转存后校验失败时，状态可能由 `generating` 变为 `failed`。
- 本接口**不返回** `aspectRatio`，播放器方向以进房响应为准。

### 3. 换取体验凭证（服务端）

`POST /worlds/get-travel-credential`，body 仅需 `encryptedWorldId`。返回 `ticket`（前缀 `tk_`）、`expiresIn=1800`。

- World 必须属于当前主账号、属于 Acting 模型且状态为 `ready`。
- ticket 有效期 30 分钟且**只能成功使用一次**，过期或已用需重新换取。
- 本接口不创建 Travel，只校验归属、状态与规格；规格未开通返回 `403007`。
- ticket 应只下发给准备立即进房的客户端，不得作为长期访问凭证持久化。

### 4. 客户端进房

`POST /travels/enter-travel`，body 仅需 `ticket`。调用成功即创建 Travel，返回 `encryptedTravelId`、`rtcConfig`（`channelId` / `appId` / `token` / `userId=user_1`）、`version=actingV2`、`aspectRatio`、`noStreamAutoEndTimeoutSec`（示例 30 秒）。同一 ticket 复用返回 `401011`。详见 [HappyOyster-Acting-客户端进入房间 API参考](../../raw/_short/happyoyster-acting-enter-travel-api-reference-56ea4df0a872fdb7.md)。

> **注意**：Acting 进房**不消费** `maxExperienceTimeSec`，请勿传入（响应中该字段为 `null`）；传入非法档位会在模型分流前返回 `400000`。另外 `playUrl` 固定为 `null`，播放必须走 RTC；`rtcConfig` 为 `null` 时表示暂无可用推流频道，客户端不能据此开始播放。

### 5. 过程控制

| 操作 | 前置状态 | 返回状态 | 要点 |
| --- | --- | --- | --- |
| 暂停 `/travels/pause` | `running` | `paused` | 异步确认，约 3 秒状态屏障 |
| 恢复 `/travels/resume` | 已查询确认 `paused` | `running` | 终态 Travel 不可恢复 |
| 指令 `/travels/instruct` | `running` 或 `paused` | `accepted=true` | `content` ≤2000 字符 |
| 结束 `/travels/end` | 未进入终态 | `completed` / `failed` | 可带 `failCode` |

- 暂停/恢复/指令/结束均支持可选 `userAgent`（SDK 版本标识，优先于 HTTP `User-Agent`）。
- 暂停成功后若要立即恢复或执行依赖暂停态的操作，应继续轮询状态直到查询结果为 `paused`，实际状态以查询为准（见 [HappyOyster-Acting-暂停Travel API参考](../../raw/_short/happyoyster-acting-pause-travel-api-reference-65ff563386f561f7.md)）。
- 在 `paused` 状态发送指令**只会被接受，不会自动恢复** Travel，需另行调用恢复接口。
- 指令重试请复用 `clientRequestId`（建议 `[A-Za-z0-9_-]{1,32}`）作为计费幂等键；缺省或格式不符不会报参数错误，服务端回退网关 `request_id` 或随机键。该字段**只用于计费去重，不保证指令只执行一次**。内容安全不通过返回 `403004`。
- 暂停与恢复都不改变进房时确定的 `aspectRatio`。

### 6. 状态查询与心跳上报

`GET /travels/status?encryptedTravelId=...`，建议每 2–5 秒轮询。返回 `status`、`rtcStatus`（如 `PUSHING`）、`updateTime`、`userInstructions`（含 `relativeStartTimeMs` / `relativeEndTimeMs` / `status`）、`chapters`（`chapterId` / `title` / `brief` / `actRange` / `chapterImage`）等；`failed` 时相关字段为 `null` 并给出 `errorCode`。

可同时上报客户端拉流状态：`clientStreamStatus`（大小写不敏感，取值 `DISCONNECTED` / `CONNECTING` / `CONNECTED` / `PLAYING` / `BUFFERING` / `PAUSED` / `RECONNECTING`，无法识别的值被忽略）与配套的 `clientStreamStatusTimeMs`（毫秒时间戳）。

> **注意**：`clientStreamStatus=PAUSED` 表示客户端本地暂停播放，与服务端 `pause` 语义不同，不要用它推断 Travel 生命周期状态。

### 7. 结束与产物

正常结束返回 `status=completed`、`endedAt`、`durationSec`，随后开始合成产物。若进房后超过 `noStreamAutoEndTimeoutSec` 仍无推流，可传 `failCode=TRAVEL_NO_STREAM_AUTO_END` 结束，此时 `status=failed`、`durationSec=null`，**不生成回放产物**；`failCode` 传入其他值返回 `400000`。

产物查询 `GET /travels/artifacts?encryptedTravelId=...` 要求 Travel 为 `completed` 且原片 URL 可用，返回 `composeStatus`（`processing` / `ready`）与四路视频：

| 变体 | 含义 |
| --- | --- |
| `original` | 录制原片，含 `resolution` |
| `withWatermark` | 加水印 |
| `withInstruction` | 叠加用户过程指令 |
| `withInstructionAndWatermark` | 指令 + 水印，**对外交付推荐** |

每路含 `url` / `status` / `resolution` / `durationSec`；合成未完成时相应变体 `url=null`、`status=processing`，需继续轮询。参见 [HappyOyster-Acting-查询Travel产物 API参考](../../raw/_short/happyoyster-acting-query-travel-artifacts-api-re-af546d869e863975.md)。

## 四、资源管理接口

- **World 详情** `GET /worlds/detail`：返回完整元数据与可回显创建参数（`prompt`、`resolution`、`aspectRatio`、`firstFrameImage`、`createdAt` / `updatedAt` 等）。构建进度轮询请用 build-status，不要用详情接口。`eventStyle` 为兼容回显字段（通常映射为 `first_frame`），**不是创建参数，客户端不应回传**。
- **World 列表** `GET /worlds`：`page` 默认 1（≤0 按 1），`pageSize` 默认 20（≤0 按 20，>100 按 100），可按 `status` 筛选（未知值不筛选）。已按 Acting 隔离，无需传 `mode`，传入非 `3` 返回 `400000`。
- **Travel 列表** `GET /travels`：分页规则同上，可按 `status`（`init` / `pending` / `running` / `failed` / `completed`）与 `encryptedWorldId` 筛选；**不支持 `mode` Query 参数**。
- **删除 World** `POST /worlds/delete`：body 仅 `encryptedWorldId`，**不接受 `userAgent`**。同账号下资源已不存在时幂等返回 `code=0, deleted=false`；ID 可解析但跨账号、workspace 不匹配或非 Acting World 返回 `403001`。删除后详情、构建状态、换凭证均按资源不存在处理；已签发未使用的 ticket 不构成有效引用，进房时会重新校验 World 状态。

## 五、限制与常见错误码

| 错误码 | 触发场景 |
| --- | --- |
| `400000` | 参数缺失/空白/超限（`prompt`、`content` >2000 字符）、`mode` 非 `3`、非法 `failCode`、进房传入非法 `maxExperienceTimeSec` |
| `401011` | ticket 已使用或失效 |
| `403001` | 跨账号、workspace 不匹配或资源类型不符 |
| `403003` | 在仅主 Key 接口上使用临时 API Key |
| `403004` | 指令未通过内容安全策略 |
| `403007` | World 对应规格未开通 |

其他约束速查：

- 只有 `ready` 的 World 能换凭证并进房；只有 `running` 能暂停；只有确认 `paused` 能恢复；终态（`completed` / `failed`）Travel 不可写、不可恢复。
- Acting 功能闸主要在创建与进房时生效，换凭证阶段仍会校验规格。
- 首帧图方向建议与 `aspectRatio` 一致；需要横屏必须显式传 `aspectRatio=16:9`。
- 完整错误码释义参见 HappyOyster 错误码文档（`../happyoyster-error-code.md`）。

## 来源文档

- [HappyOyster Acting Open API参考](../../raw/model-api-reference/world-model-api-reference/happyoyster/happyoyster-acting-openapi-reference.md) · [官网](https://help.aliyun.com/zh/model-studio/happyoyster-acting-openapi-reference)
- [HappyOyster-Acting-创建World API参考](../../raw/_short/happyoyster-acting-create-world-api-reference-47f1f4ec26522c7d.md) · [官网](https://help.aliyun.com/zh/model-studio/happyoyster-acting-create-world-api-reference)
- [HappyOyster-Acting-查询World构建状态 API参考](../../raw/_short/happyoyster-acting-query-world-build-status-api--5436f98af63bbe85.md) · [官网](https://help.aliyun.com/zh/model-studio/happyoyster-acting-query-world-build-status-api-reference)
- [HappyOyster-Acting-获取体验凭证 API参考](../../raw/_short/happyoyster-acting-get-travel-credential-api-ref-dfc7dc5832959ca8.md) · [官网](https://help.aliyun.com/zh/model-studio/happyoyster-acting-get-travel-credential-api-reference)
- [HappyOyster-Acting-客户端进入房间 API参考](../../raw/_short/happyoyster-acting-enter-travel-api-reference-56ea4df0a872fdb7.md) · [官网](https://help.aliyun.com/zh/model-studio/happyoyster-acting-enter-travel-api-reference)
- [HappyOyster-Acting-暂停Travel API参考](../../raw/_short/happyoyster-acting-pause-travel-api-reference-65ff563386f561f7.md) · [官网](https://help.aliyun.com/zh/model-studio/happyoyster-acting-pause-travel-api-reference)
- [HappyOyster-Acting-查询Travel状态 API参考](../../raw/_short/happyoyster-acting-query-travel-status-api-refer-bb36f15c26e6c92c.md) · [官网](https://help.aliyun.com/zh/model-studio/happyoyster-acting-query-travel-status-api-reference)
- [HappyOyster-Acting-恢复Travel API参考](../../raw/_short/happyoyster-acting-resume-travel-api-reference-e2cfa0a73db72db0.md) · [官网](https://help.aliyun.com/zh/model-studio/happyoyster-acting-resume-travel-api-reference)
- [HappyOyster-Acting-结束Travel API参考](../../raw/_short/happyoyster-acting-end-travel-api-reference-07665d664cc3dbc3.md) · [官网](https://help.aliyun.com/zh/model-studio/happyoyster-acting-end-travel-api-reference)
- [HappyOyster-Acting-发送文本过程指令 API参考](../../raw/_short/happyoyster-acting-instruct-travel-api-reference-5c29e8efed3870dd.md) · [官网](https://help.aliyun.com/zh/model-studio/happyoyster-acting-instruct-travel-api-reference)
- [HappyOyster-Acting-查询World详情 API参考](../../raw/_short/happyoyster-acting-query-world-detail-api-refere-e3d3323e9887a0c6.md) · [官网](https://help.aliyun.com/zh/model-studio/happyoyster-acting-query-world-detail-api-reference)
- [HappyOyster-Acting-查询World列表 API参考](../../raw/_short/happyoyster-acting-query-world-list-api-referenc-3550b0de031bc3dc.md) · [官网](https://help.aliyun.com/zh/model-studio/happyoyster-acting-query-world-list-api-reference)
- [HappyOyster-Acting-删除World API参考](../../raw/_short/happyoyster-acting-delete-world-api-reference-e7a48c5a6f87668c.md) · [官网](https://help.aliyun.com/zh/model-studio/happyoyster-acting-delete-world-api-reference)
- [HappyOyster-Acting-查询Travel列表 API参考](../../raw/_short/happyoyster-acting-query-travel-list-api-referen-643c3b55678ff459.md) · [官网](https://help.aliyun.com/zh/model-studio/happyoyster-acting-query-travel-list-api-reference)
- [HappyOyster-Acting-查询Travel产物 API参考](../../raw/_short/happyoyster-acting-query-travel-artifacts-api-re-af546d869e863975.md) · [官网](https://help.aliyun.com/zh/model-studio/happyoyster-acting-query-travel-artifacts-api-reference)


