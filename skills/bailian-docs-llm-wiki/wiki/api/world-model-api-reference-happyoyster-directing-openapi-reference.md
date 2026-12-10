# world model api reference happyoyster directing openapi reference

HappyOyster Directing（实时导演）是百炼 World Model 系列中 `mode=2` 的模型，通过 OpenAPI 完成「创建 World → 换取体验凭证 → 客户端进房创建 Travel → 过程控制 → 结束并取产物」的完整链路。它支持普通模式（`creationModel=simple`，自然语言 Prompt + 文本过程指令）和剧本模式（`creationModel=scriptlist`，45 个 turn 的结构化剧本全量更新），进房能力版本固定为 `storyV2`。本页汇总各接口的调用方式、关键参数、状态约束与常见坑位，接口细节以各原始 API 参考为准，总入口见 [HappyOyster Directing Open API参考](../../raw/model-api-reference/world-model-api-reference/happyoyster/happyoyster-directing-openapi-reference.md)。

## 1. 模型与能力范围

| 项 | 取值 |
| --- | --- |
| 应用标识 | `happyoyster-1.0-directing` |
| `mode` | 恒为 `2`（服务端写入，不接受其他值） |
| `creationModel` | `simple`（默认）/ `scriptlist` |
| 进房 `version` | 固定 `storyV2` |
| `aspectRatio` / `maxExperienceTimeSec` | 固定 `null`（Directing 不消费） |
| 过程控制 | `simple` → 发送过程指令；`scriptlist` → 剧本全量更新 |
| 产物 | 录制原片 + 3 个合成变体 |

`creationModel` 在创建 World 时确定，进房响应会回传，并决定该 Travel 可用的控制接口，二者不可混用。

## 2. 调用方式

### 2.1 Endpoint

所有接口共用同一 Base URL，仅地域不同：

```
新加坡：      https://{WorkspaceId}.ap-southeast-1.maas.aliyuncs.com
美国（弗吉尼亚）：https://{WorkspaceId}.us-east-1.maas.aliyuncs.com
公共路径前缀： /api/v2/apps/happyoyster-1.0-directing/openapi/v1
```

`{WorkspaceId}` 需替换为真实 Workspace ID。请求头统一为 `Authorization: Bearer $DASHSCOPE_API_KEY`；POST 接口需 `Content-Type: application/json`。

### 2.2 鉴权分层（重要）

接口分为两类，客户端只应持有临时 API Key：

- **仅主 API Key（`sk-` 开头）**：创建 World、获取体验凭证、查询 World 详情/列表、删除 World、查询 Travel 列表、查询 Travel 产物。临时 Key（`st-` 开头）调用返回 `403003`。
- **主/临时 API Key 均可**：查询 World 构建状态、客户端进入房间、查询 Travel 状态、暂停/恢复/回溯/结束 Travel、发送过程指令、剧本全量更新。

典型分工：服务端用主 Key 创建 World 并换取 `ticket`，把 `ticket` 下发给客户端；客户端凭 `ticket` 进房并做过程控制。参见 [HappyOyster-Directing-获取体验凭证 API参考](../../raw/_short/happyoyster-directing-get-travel-credential-api--3e983dc0416050b9.md)。

### 2.3 接口清单

| 功能 | 方法 | 路径（前缀之后） | 鉴权 |
| --- | --- | --- | --- |
| 创建 World | POST | `/worlds` | 主 Key |
| 查询 World 构建状态 | GET | `/worlds/build-status` | 主/临时 |
| 查询 World 详情 | GET | `/worlds/detail` | 主 Key |
| 查询 World 列表 | GET | `/worlds` | 主 Key |
| 删除 World | POST | `/worlds/delete` | 主 Key |
| 获取体验凭证 | POST | `/worlds/get-travel-credential` | 主 Key |
| 客户端进入房间 | POST | `/travels/enter-travel` | 主/临时（凭 ticket） |
| 查询 Travel 状态 | GET | `/travels/status` | 主/临时 |
| 查询 Travel 列表 | GET | `/travels` | 主 Key |
| 暂停 / 恢复 / 回溯 / 结束 | POST | `/travels/pause`、`/resume`、`/rewind`、`/end` | 主/临时 |
| 发送过程指令 | POST | `/travels/instruct` | 主/临时 |
| 剧本全量更新 | POST | `/travels/update-script` | 主/临时 |
| 查询 Travel 产物 | GET | `/travels/artifacts` | 主 Key |

### 2.4 统一响应结构

```json
{ "code": 0, "message": null, "data": { } }
```

`code=0` 为成功，非 0 为错误码；失败时 `data` 为 `null`，`message` 给出错误信息。

## 3. 关键参数

### 3.1 创建 World

- `async`（boolean，默认 `true`）：`true` 立即返回 `encryptedWorldId`，由客户端轮询构建状态；`false` 时服务端每 3 秒内部轮询、最长等待 120 秒，超时后仍返回 `generating` 并降级为异步。
- `creationModel`：`simple`（默认）或 `scriptlist`。
- `prompt`：普通模式的自然语言描述；`inputImages[].url` / `referenceType` 可附带参考图。
- `resolution`（如 `720p`）、`eventStyle`（如 `normal`）、`layout`（如 `Stable`）、`narrative`（如 `Calm`）为普通模式常用创作参数。
- 不要传 `mode`；传入非 `2` 返回 `400000`。

完整参数与两种模式示例见 [HappyOyster-Directing-创建World API参考](../../raw/_short/happyoyster-directing-create-world-api-reference-6f3bdbbb6537960b.md)。

### 3.2 构建状态与凭证

- 构建状态：`GET /worlds/build-status?encryptedWorldId=...`，返回 `status`（`generating` / `ready` / `failed`）、`firstFrame`；`ready` 时额外返回 `name`、`mode`。建议每 3–5 秒轮询。
- 体验凭证：`POST /worlds/get-travel-credential`，入参仅 `encryptedWorldId`，返回 `ticket`（`tk_` 前缀）、`expiresIn=1800`。该接口**不创建 Travel**，只校验归属、状态与规格。

### 3.3 进房

`POST /travels/enter-travel`，请求体仅 `ticket`。响应关键字段：

- `encryptedTravelId`：后续所有 Travel 操作与产物查询的凭据。
- `rtcConfig`：`channelId` / `appId` / `token` / `userId`，用于 RTC 入会拉流。
- `creationModel`、`version=storyV2`、`firstFrame`、`noStreamAutoEndTimeoutSec`（示例为 30 秒）。
- `playUrl`、`aspectRatio`、`maxExperienceTimeSec` 均为 `null`。

同一 `ticket` 二次使用返回 `401011`。详见 [HappyOyster-Directing-客户端进入房间 API参考](../../raw/_short/happyoyster-directing-enter-travel-api-reference-094ec4d460aff9ef.md)。

### 3.4 过程控制

- **发送过程指令**（`simple`）：`content` 非空且 ≤ 2000 字，超限返回 `400000`；`clientRequestId` 为计费幂等键，推荐 `[A-Za-z0-9_-]{1,32}`，重试复用同值。响应 `accepted=true` 表示已进入处理流程。
- **剧本全量更新**（`scriptlist`）：`scriptList.acts` 必须恰好 45 条，`turn` 覆盖 1–45 且连续不重复；单条 `content` ≤ 2000 字，合计 ≤ 100000 字；`cameraType`（默认 `Static`）、`shotSize`（`Wide`/`Medium`/`Close-up`，默认 `Medium`）、`cut`（默认 `long-take`）可选。`scriptList` 中除 `acts` 外的字段（`subjects`、`synopsis`、`scene`、`style` 等）一律忽略，沿用创建 World 时的值。Travel 状态需为 `running` 或 `pending`。约束见 [HappyOyster-Directing-剧本全量更新 API参考](../../raw/_short/happyoyster-directing-update-script-api-referenc-559783f11176cb54.md)。
- **回溯**：`rewindToSec ≥ 0`，服务端按 `Math.round(rewindToSec / 4) × 4` 对齐到 4 秒边界，实际落点以响应 `resumedAtSec` / `actualRewindToSec` 为准；Travel 必须已是 `paused`。
- **结束**：可选 `failCode`，当前仅支持 `TRAVEL_NO_STREAM_AUTO_END`（进房后超过 `noStreamAutoEndTimeoutSec` 仍无推流），该方式状态为 `failed` 且**不生成回放产物**；省略则正常结束为 `completed`。传入其他值返回 `400000`。
- 上述控制接口均支持可选 `userAgent`（非空字符串，优先于 HTTP `User-Agent`）；删除 World 接口不接受该字段。

### 3.5 状态查询与列表

- `GET /travels/status`：返回 `status`、`rtcStatus`（如 `PUSHING`）、`updateTime`、`userInstructions[]`（含 `relativeStartTimeMs`、`status=executed` 等）、`chapters[]`。可顺带上报客户端心跳：`clientStreamStatus`（`DISCONNECTED`/`CONNECTING`/`CONNECTED`/`PLAYING`/`BUFFERING`/`PAUSED`/`RECONNECTING`，大小写不敏感，未知值忽略）+ `clientStreamStatusTimeMs`。建议每 2–5 秒轮询，见 [HappyOyster-Directing-查询Travel状态 API参考](../../raw/_short/happyoyster-directing-query-travel-status-api-re-d536083e25c2aee5.md)。
- 列表分页：`page` 默认 1（≤0 按 1），`pageSize` 默认 20（≤0 按 20，>100 按 100）；World 列表可按 `status` 过滤，Travel 列表可按 `status`、`encryptedWorldId` 过滤，未知值不筛选。两接口均自动按 Directing 隔离，不会返回 Acting / Adventure 资源。

### 3.6 产物

`GET /travels/artifacts?encryptedTravelId=...` 要求 Travel 为 `completed`，且**原片可用**是返回产物响应的前提。返回 `composeStatus` 与 `video` 下四路：`original`、`withWatermark`、`withInstruction`、`withInstructionAndWatermark`，各含 `url`、`status`、`resolution`、`durationSec`。合成版本可能仍在处理中；对外交付推荐 `withInstructionAndWatermark`。参见 [HappyOyster-Directing-查询Travel产物 API参考](../../raw/_short/happyoyster-directing-query-travel-artifacts-api-2da27b6ffc227186.md)。

## 4. 标准调用流程

1. 服务端 `POST /worlds`（`async=true`）→ 得到 `encryptedWorldId`。
2. 轮询 `GET /worlds/build-status` 至 `ready`（或 `failed` 终止）。
3. 服务端 `POST /worlds/get-travel-credential` → `ticket`，立即下发给准备进房的客户端。
4. 客户端 `POST /travels/enter-travel` → `encryptedTravelId` + `rtcConfig`，加入 RTC 频道拉流。
5. 运行中按 `creationModel` 调用 `instruct` 或 `update-script`；需要跳转时先 `pause`，确认 `paused` 后再 `rewind` 或 `resume`。
6. `POST /travels/end` 正常结束 → `completed`。
7. 服务端轮询 `GET /travels/artifacts` 直到所需变体 `status=ready`。
8. 不再需要的 World 用 `POST /worlds/delete` 清理。

## 5. 限制与注意事项

- **状态前置**：`pause` 要求 `running`；`resume` / `rewind` 要求 `paused`；已结束或失败的 Travel 不能恢复；`update-script` 要求 `running` 或 `pending`。
- **pause 是异步确认**：接口返回 `paused` 不代表服务端已完成状态收敛，紧接 `rewind` / `resume` 前必须轮询 `travels/status` 确认为 `paused`。
- **ticket 一次性**：有效期 1800 秒且只能成功使用一次，不要持久化为长期凭证；重复使用 `401011`。
- **幂等语义有限**：`clientRequestId` 只用于计费去重，不保证指令只执行一次；缺省或格式非法不会报参数错误，服务端回退网关 `request_id` 或随机键。
- **剧本更新是全量替换**：不支持只提交变化的 turn；文档示例中的 2 条 act 仅示意结构，不可直接提交。
- **删除幂等**：同账号下 World 已不存在时返回 `code=0`、`deleted=false`（不是 `403001`）；跨账号、workspace 不匹配或非 Directing 资源才返回 `403001`。
- **规格与容量**：未购买对应规格返回 `403007`，容量配置暂不可用返回 `403008`。
- **常见错误码**：`400000` 参数非法、`403003` 临时 Key 调用主 Key 接口、`403001` 资源归属/类型不匹配、`401011` ticket 已使用。完整列表参见 HappyOyster 错误码文档。

> **注意**：`POST /travels/pause` 会返回 `paused` 状态，但 [HappyOyster-Directing-查询Travel列表 API参考](../../raw/_short/happyoyster-directing-query-travel-list-api-refe-d243ea07e641f43d.md) 的 `status` 筛选枚举只列出 `init` / `pending` / `running` / `failed` / `completed`，未包含 `paused`。按 `paused` 过滤列表可能不生效（未知值不筛选），判断暂停态请以 `travels/status` 为准。

> **注意**：创建 World 的同步模式（`async=false`）并非「一定同步返回 ready」——超过 120 秒会降级为异步并返回 `generating`。客户端必须实现轮询兜底，不能假设同步调用返回即可进房。

> **注意**：构建进度轮询请使用 `worlds/build-status`（主/临时 Key 均可），`worlds/detail` 仅用于查看创建参数与 ScriptList 且仅支持主 Key，不适合客户端高频轮询。

> **注意**：Directing 进房不消费 `maxExperienceTimeSec`（该字段仅 Adventure 生效），请勿传入；传入非法档位会在模型分流前返回 `400000`。同理，创建 World 与查询 World 列表都不要传 `mode`。

## 来源文档

- [HappyOyster Directing Open API参考](../../raw/model-api-reference/world-model-api-reference/happyoyster/happyoyster-directing-openapi-reference.md) · [官网](https://help.aliyun.com/zh/model-studio/happyoyster-directing-openapi-reference)
- [HappyOyster-Directing-创建World API参考](../../raw/_short/happyoyster-directing-create-world-api-reference-6f3bdbbb6537960b.md) · [官网](https://help.aliyun.com/zh/model-studio/happyoyster-directing-create-world-api-reference)
- [HappyOyster-Directing-查询World构建状态 API参考](../../raw/_short/happyoyster-directing-query-world-build-status-a-48bf75e27c43945d.md) · [官网](https://help.aliyun.com/zh/model-studio/happyoyster-directing-query-world-build-status-api-reference)
- [HappyOyster-Directing-获取体验凭证 API参考](../../raw/_short/happyoyster-directing-get-travel-credential-api--3e983dc0416050b9.md) · [官网](https://help.aliyun.com/zh/model-studio/happyoyster-directing-get-travel-credential-api-reference)
- [HappyOyster-Directing-查询Travel状态 API参考](../../raw/_short/happyoyster-directing-query-travel-status-api-re-d536083e25c2aee5.md) · [官网](https://help.aliyun.com/zh/model-studio/happyoyster-directing-query-travel-status-api-reference)
- [HappyOyster-Directing-客户端进入房间 API参考](../../raw/_short/happyoyster-directing-enter-travel-api-reference-094ec4d460aff9ef.md) · [官网](https://help.aliyun.com/zh/model-studio/happyoyster-directing-enter-travel-api-reference)
- [HappyOyster-Directing-回溯Travel API参考](../../raw/_short/happyoyster-directing-rewind-travel-api-referenc-869fcb622ca2907a.md) · [官网](https://help.aliyun.com/zh/model-studio/happyoyster-directing-rewind-travel-api-reference)
- [HappyOyster-Directing-恢复Travel API参考](../../raw/_short/happyoyster-directing-resume-travel-api-referenc-594ac8725680fe8b.md) · [官网](https://help.aliyun.com/zh/model-studio/happyoyster-directing-resume-travel-api-reference)
- [HappyOyster-Directing-暂停Travel API参考](../../raw/_short/happyoyster-directing-pause-travel-api-reference-21bb582a9c4e8b95.md) · [官网](https://help.aliyun.com/zh/model-studio/happyoyster-directing-pause-travel-api-reference)
- [HappyOyster-Directing-结束Travel API参考](../../raw/_short/happyoyster-directing-end-travel-api-reference-5fe76226682ff253.md) · [官网](https://help.aliyun.com/zh/model-studio/happyoyster-directing-end-travel-api-reference)
- [HappyOyster-Directing-发送过程指令 API参考](../../raw/_short/happyoyster-directing-instruct-travel-api-refere-2cd5aa6eabceb2c4.md) · [官网](https://help.aliyun.com/zh/model-studio/happyoyster-directing-instruct-travel-api-reference)
- [HappyOyster-Directing-剧本全量更新 API参考](../../raw/_short/happyoyster-directing-update-script-api-referenc-559783f11176cb54.md) · [官网](https://help.aliyun.com/zh/model-studio/happyoyster-directing-update-script-api-reference)
- [HappyOyster-Directing-查询World详情 API参考](../../raw/_short/happyoyster-directing-query-world-detail-api-ref-43291135e5d5652f.md) · [官网](https://help.aliyun.com/zh/model-studio/happyoyster-directing-query-world-detail-api-reference)
- [HappyOyster-Directing-查询World列表 API参考](../../raw/_short/happyoyster-directing-query-world-list-api-refer-77a7187e20e73d36.md) · [官网](https://help.aliyun.com/zh/model-studio/happyoyster-directing-query-world-list-api-reference)
- [HappyOyster-Directing-删除World API参考](../../raw/_short/happyoyster-directing-delete-world-api-reference-3e47ecd2da7486dd.md) · [官网](https://help.aliyun.com/zh/model-studio/happyoyster-directing-delete-world-api-reference)
- [HappyOyster-Directing-查询Travel产物 API参考](../../raw/_short/happyoyster-directing-query-travel-artifacts-api-2da27b6ffc227186.md) · [官网](https://help.aliyun.com/zh/model-studio/happyoyster-directing-query-travel-artifacts-api-reference)
- [HappyOyster-Directing-查询Travel列表 API参考](../../raw/_short/happyoyster-directing-query-travel-list-api-refe-d243ea07e641f43d.md) · [官网](https://help.aliyun.com/zh/model-studio/happyoyster-directing-query-travel-list-api-reference)


