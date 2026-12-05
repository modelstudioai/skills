# world model api reference happyoyster directing openapi reference

HappyOyster Directing 是百炼平台世界模型（World Model）中的实时导演模式，通过 OpenAPI 创建可交互的实时视频 World，并在体验会话（Travel）中用文本指令或结构化剧本驱动画面生成。本文汇总 Directing OpenAPI 的接口清单、鉴权分层、生命周期状态机与关键参数约束，便于开发者快速完成服务端与客户端的对接。完整接口目录见 [HappyOyster Directing Open API参考](../../raw/model-api-reference/world-model-api-reference/happyoyster/happyoyster-directing-openapi-reference.md)。

## 核心概念

| 概念 | 说明 |
| --- | --- |
| World | 可复用的场景资源，异步构建，`mode` 恒为 `2`（Directing），进房版本固定 `storyV2` |
| Travel | 一次实际体验会话，由客户端凭 `ticket` 进房时创建，承载推流、指令与产物 |
| creationModel | 创建子模式：`simple`（自然语言 Prompt）/ `scriptlist`（结构化剧本），决定 Travel 可用的控制接口 |
| encryptedWorldId / encryptedTravelId | 加密资源 ID（`enc_` / `trvl_` 前缀），后续所有接口的定位标识 |

## 接入地址与鉴权

### Endpoint

```
https://{WorkspaceId}.ap-southeast-1.maas.aliyuncs.com/api/v2/apps/happyoyster-1.0-directing/openapi/v1/...   # 新加坡
https://{WorkspaceId}.us-east-1.maas.aliyuncs.com/api/v2/apps/happyoyster-1.0-directing/openapi/v1/...        # 美国（弗吉尼亚）
```

`{WorkspaceId}` 需替换为真实 Workspace ID。请求头统一使用 `Authorization: Bearer $DASHSCOPE_API_KEY`；POST 接口需带 `Content-Type: application/json`。

### 鉴权分层（重要）

Directing 接口按调用方分为两类权限，混用会直接返回 `403003`：

| 权限 | 接口 | 典型调用方 |
| --- | --- | --- |
| **仅主 API Key**（`sk-`） | 创建 World、获取体验凭证、查询 World 详情/列表、删除 World、查询 Travel 列表、查询 Travel 产物 | 三方服务端 |
| **主 Key 或临时 Key**（`sk-` / `st-`） | 查询 World 构建状态、进入房间、查询 Travel 状态、暂停/恢复/回溯/结束 Travel、发送过程指令、剧本全量更新 | 服务端或客户端 |

> **注意**：不要把「查询 World 构建状态」和「查询 World 详情」当作等价接口。前者不强制主 Key、可由客户端轮询；后者仅主 Key、面向服务端读取创建参数与 ScriptList。详见 [HappyOyster-Directing-查询World构建状态 API参考](../../raw/_short/happyoyster-directing-query-world-build-status-a-48bf75e27c43945d.md) 与 [HappyOyster-Directing-查询World详情 API参考](../../raw/_short/happyoyster-directing-query-world-detail-api-ref-43291135e5d5652f.md)。

## 标准调用流程

```
[服务端] POST /worlds                      → encryptedWorldId（异步构建）
[任意端] GET  /worlds/build-status         → 轮询至 status=ready
[服务端] POST /worlds/get-travel-credential → ticket（30 分钟、一次性）
[客户端] POST /travels/enter-travel        → encryptedTravelId + rtcConfig
[任意端] GET  /travels/status              → 每 2–5 秒轮询 + 上报拉流心跳
         ├─ simple     : POST /travels/instruct
         └─ scriptlist : POST /travels/update-script
         └─ 播放控制    : pause → resume / rewind
[任意端] POST /travels/end                 → completed（进入产物处理）
[服务端] GET  /travels/artifacts           → 原片 + 三路合成视频
```

### 1. 创建 World

`POST /worlds`，推荐异步模式。关键参数：

- `async`（默认 `true`）：立即返回 `encryptedWorldId`；`false` 时服务端每 3 秒内部轮询、最长等待 120 秒，超时降级为异步，客户端继续自行轮询。
- `creationModel`：`simple`（默认）或 `scriptlist`。
- `prompt`：普通模式的自然语言描述；`inputImages[]`（`url` + `referenceType`）可选传参考图。
- `resolution`：如 `720p`；`eventStyle`、`layout`（如 `Stable`）、`narrative`（如 `Calm`）用于风格控制。
- `mode` 无需传入，服务端按 `2` 写入；`aspectRatio`、`maxExperienceTimeSec` 固定为 `null`。

参数与示例见 [HappyOyster-Directing-创建World API参考](../../raw/_short/happyoyster-directing-create-world-api-reference-6f3bdbbb6537960b.md)。

### 2. 轮询构建状态

`GET /worlds/build-status?encryptedWorldId=...`，建议每 3–5 秒轮询。`status` 取值 `generating` / `ready` / `failed`；`firstFrame` 在就绪后返回首帧 URL，`name` 与 `mode` 仅在 `ready` 时返回。只有 `ready` 的 World 才能换取凭证并进房。

### 3. 换取体验凭证

`POST /worlds/get-travel-credential`，请求体仅需 `encryptedWorldId`。响应 `ticket`（`tk_` 前缀）、`expiresIn` 固定 `1800` 秒。该接口只校验归属、状态与规格，**不创建 Travel**。未购买对应规格返回 `403007`，容量配置不可用返回 `403008`。约束见 [HappyOyster-Directing-获取体验凭证 API参考](../../raw/_short/happyoyster-directing-get-travel-credential-api--3e983dc0416050b9.md)。

### 4. 客户端进入房间

`POST /travels/enter-travel`，请求体 `ticket`。成功后创建 Travel 并返回：

- `encryptedTravelId`、`encryptedWorldId`、`mode=2`、`creationModel`、`version=storyV2`
- `rtcConfig`：`channelId` / `appId` / `token` / `userId`，用于 RTC 入会拉流
- `firstFrame`、`noStreamAutoEndTimeoutSec`（示例值 `30`）
- `playUrl`、`aspectRatio`、`maxExperienceTimeSec` 均为 `null`

同一 `ticket` 重复使用返回 `401011`。字段语义见 [HappyOyster-Directing-客户端进入房间 API参考](../../raw/_short/happyoyster-directing-enter-travel-api-reference-094ec4d460aff9ef.md)。

### 5. 运行期控制

| 操作 | 方法与路径 | 前置状态 | 关键参数 |
| --- | --- | --- | --- |
| 查询状态 | `GET /travels/status` | 已进房 | `encryptedTravelId`；可选 `clientStreamStatus` + `clientStreamStatusTimeMs` |
| 发送指令 | `POST /travels/instruct` | `creationModel=simple` | `content`（≤2000 字）、`clientRequestId` |
| 剧本更新 | `POST /travels/update-script` | `creationModel=scriptlist`，`running`/`pending` | `scriptList.acts`（恰好 45 条） |
| 暂停 | `POST /travels/pause` | `running` | `encryptedTravelId` |
| 恢复 | `POST /travels/resume` | 已确认 `paused` | `encryptedTravelId` |
| 回溯 | `POST /travels/rewind` | 已确认 `paused` | `rewindToSec` ≥ 0 |
| 结束 | `POST /travels/end` | 未进入终态 | 可选 `failCode` |

上述控制类接口均支持可选 `userAgent`（非空字符串，优先于 HTTP `User-Agent`）。

**查询 Travel 状态**返回生命周期 `status`、服务端推流 `rtcStatus`（如 `PUSHING`）、`userInstructions[]`（含 `relativeStartTimeMs` / `relativeEndTimeMs` / `status=executed`）与 `chapters[]`（`chapterId`、`title`、`actRange`、`chapterImage`）。`clientStreamStatus` 大小写不敏感，可取 `DISCONNECTED`、`CONNECTING`、`CONNECTED`、`PLAYING`、`BUFFERING`、`PAUSED`、`RECONNECTING`，无法识别的值被忽略。

**发送过程指令**：`content` 为空或超 2000 字返回 `400000`；`clientRequestId` 推荐 `[A-Za-z0-9_-]{1,32}`，缺省或格式非法时服务端回退网关 `request_id`，仍不可用则用随机幂等键。响应 `accepted=true` 表示已进入处理流程。详见 [HappyOyster-Directing-发送过程指令 API参考](../../raw/_short/happyoyster-directing-instruct-travel-api-refere-2cd5aa6eabceb2c4.md)。

**剧本全量更新**：`scriptList` 中仅 `acts` 生效，`subjects`、`synopsis`、`scene`、`style`、`speed`、`language`、`setting`、`soundtrack`、`prologue`、`videoTags` 会被忽略，沿用创建 World 时的值。`acts` 必须恰好 45 条，`turn` 覆盖 1–45 且连续不重复；单条 `content` ≤2000 字，合计 ≤100000 字；`cameraType` 默认 `Static`、`shotSize` 默认 `Medium`（可选 `Wide`/`Medium`/`Close-up`）、`cut` 默认 `long-take`。本接口为全量替换，不支持增量提交，参见 [HappyOyster-Directing-剧本全量更新 API参考](../../raw/_short/happyoyster-directing-update-script-api-referenc-559783f11176cb54.md)。

**回溯落点对齐**：服务端按 `Math.round(rewindToSec / 4) × 4` 对齐到 4 秒边界，实际落点以响应 `resumedAtSec` / `actualRewindToSec` 为准，回溯成功后状态回到 `running`。规则见 [HappyOyster-Directing-回溯Travel API参考](../../raw/_short/happyoyster-directing-rewind-travel-api-referenc-869fcb622ca2907a.md)。

### 6. 结束与产物

`POST /travels/end` 省略 `failCode` 时按正常结束处理，状态变为 `completed` 并返回 `endedAt`、`durationSec`，随后进入产物处理。当前 `failCode` 仅支持 `TRAVEL_NO_STREAM_AUTO_END`（进房后超过 `noStreamAutoEndTimeoutSec` 仍无推流），此路径状态为 `failed` 且**不生成回放产物**；传入其他值返回 `400000`。

`GET /travels/artifacts?encryptedTravelId=...` 要求 Travel 为 `completed` 且原片可用。返回 `composeStatus` 与四路视频：

| 字段 | 含义 |
| --- | --- |
| `original` | 录制原片，返回产物响应的前提 |
| `withWatermark` | 加水印版本 |
| `withInstruction` | 叠加指令字幕版本 |
| `withInstructionAndWatermark` | 水印 + 指令，**对外交付推荐** |

每路含 `url`、`status`、`resolution`、`durationSec`；合成版本可能仍在处理中（此时 `resolution` 为 `null`）。详见 [HappyOyster-Directing-查询Travel产物 API参考](../../raw/_short/happyoyster-directing-query-travel-artifacts-api-2da27b6ffc227186.md)。

## 资源管理接口

- `GET /worlds`：分页查询 World，`page` 默认 1、`pageSize` 默认 20（上限 100），可按 `status` 筛选；结果自动限定 Directing，`items[].mode` 恒为 `2`。
- `GET /worlds/detail`：读取单个 World 的创建参数与 `scriptList`（含 `subjects`、`acts` 等）。
- `POST /worlds/delete`：幂等删除。同账号下资源已不存在时返回 `code=0` 且 `deleted=false`；跨账号、workspace 不匹配或非 Directing 资源返回 `403001`。该接口**不接受** `userAgent` 字段。
- `GET /travels`：分页查询 Travel，可按 `status`（`init`/`pending`/`running`/`failed`/`completed`）与 `encryptedWorldId` 筛选，不支持 `mode` 参数。

以上四个接口均仅支持主 API Key、由服务端调用，参见 [HappyOyster-Directing-查询World列表 API参考](../../raw/_short/happyoyster-directing-query-world-list-api-refer-77a7187e20e73d36.md)、[HappyOyster-Directing-删除World API参考](../../raw/_short/happyoyster-directing-delete-world-api-reference-3e47ecd2da7486dd.md) 与 [HappyOyster-Directing-查询Travel列表 API参考](../../raw/_short/happyoyster-directing-query-travel-list-api-refe-d243ea07e641f43d.md)。

## 限制与注意事项

**状态机约束**

- 暂停、恢复、回溯均为异步确认过程。`pause` 返回 `paused` 后若要紧接 `rewind` / `resume`，应先轮询 `/travels/status` 确认状态确已落到 `paused`，不能在 `running` 时直接回溯。
- 已结束（`completed`）或失败（`failed`）的 Travel 不能恢复。
- 控制类接口要求进房响应 `version=storyV2`（Directing 固定返回该值）。

**参数陷阱**

> **注意**：`maxExperienceTimeSec` 仅 Adventure 模式生效，Directing 创建与进房均固定为 `null`。进房时若仍传入非法档位，会在模型分流前返回 `400000`，请勿传入。同理，创建 World 与查询 World 列表时传入非 `2` 的 `mode` 也会返回 `400000`。

> **注意**：`clientRequestId` 只用于**计费去重**，不保证指令处理本身只执行一次；重试复用同值可避免重复计费，但业务侧仍需自行处理可能的重复执行。

> **注意**：`clientStreamStatus=PAUSED` 表示客户端本地暂停播放，与服务端 `pause` 接口造成的 `paused` 状态不是同一语义，不要据此判断能否回溯。

**凭证与安全**

- `ticket` 有效期 30 分钟且只能成功使用一次，过期或已用需重新换取；应只下发给准备立即进房的客户端，不要持久化为长期访问凭证。
- 主 API Key 不应下发到客户端；客户端场景使用临时 API Key 或 `ticket`。

**常见错误码**

| 错误码 | 触发场景 |
| --- | --- |
| `400000` | 参数非法：`mode` 非 2、`content` 空或超长、`failCode` 不支持、进房传非法 `maxExperienceTimeSec` |
| `401011` | `ticket` 已使用 |
| `403001` | 资源跨账号 / workspace 不匹配 / 非 Directing 资源 |
| `403003` | 使用临时 API Key 调用仅限主 Key 的接口 |
| `403007` | 未购买该 World 对应规格 |
| `403008` | 容量配置暂不可用 |

响应统一结构为 `code`（`0` 成功）、`message`（成功时 `null`）、`data`（失败时 `null`）。完整错误码请查阅 HappyOyster 错误码文档。

## 来源文档

- [HappyOyster Directing Open API参考](../../raw/model-api-reference/world-model-api-reference/happyoyster/happyoyster-directing-openapi-reference.md) · [官网](https://help.aliyun.com/zh/model-studio/happyoyster-directing-openapi-reference)
- [HappyOyster-Directing-创建World API参考](../../raw/_short/happyoyster-directing-create-world-api-reference-6f3bdbbb6537960b.md) · [官网](https://help.aliyun.com/zh/model-studio/happyoyster-directing-create-world-api-reference)
- [HappyOyster-Directing-查询World构建状态 API参考](../../raw/_short/happyoyster-directing-query-world-build-status-a-48bf75e27c43945d.md) · [官网](https://help.aliyun.com/zh/model-studio/happyoyster-directing-query-world-build-status-api-reference)
- [HappyOyster-Directing-获取体验凭证 API参考](../../raw/_short/happyoyster-directing-get-travel-credential-api--3e983dc0416050b9.md) · [官网](https://help.aliyun.com/zh/model-studio/happyoyster-directing-get-travel-credential-api-reference)
- [HappyOyster-Directing-查询Travel状态 API参考](../../raw/_short/happyoyster-directing-query-travel-status-api-re-d536083e25c2aee5.md) · [官网](https://help.aliyun.com/zh/model-studio/happyoyster-directing-query-travel-status-api-reference)
- [HappyOyster-Directing-客户端进入房间 API参考](../../raw/_short/happyoyster-directing-enter-travel-api-reference-094ec4d460aff9ef.md) · [官网](https://help.aliyun.com/zh/model-studio/happyoyster-directing-enter-travel-api-reference)
- [HappyOyster-Directing-回溯Travel API参考](../../raw/_short/happyoyster-directing-rewind-travel-api-referenc-869fcb622ca2907a.md) · [官网](https://help.aliyun.com/zh/model-studio/happyoyster-directing-rewind-travel-api-reference)
- [HappyOyster-Directing-暂停Travel API参考](../../raw/_short/happyoyster-directing-pause-travel-api-reference-21bb582a9c4e8b95.md) · [官网](https://help.aliyun.com/zh/model-studio/happyoyster-directing-pause-travel-api-reference)
- [HappyOyster-Directing-恢复Travel API参考](../../raw/_short/happyoyster-directing-resume-travel-api-referenc-594ac8725680fe8b.md) · [官网](https://help.aliyun.com/zh/model-studio/happyoyster-directing-resume-travel-api-reference)
- [HappyOyster-Directing-结束Travel API参考](../../raw/_short/happyoyster-directing-end-travel-api-reference-5fe76226682ff253.md) · [官网](https://help.aliyun.com/zh/model-studio/happyoyster-directing-end-travel-api-reference)
- [HappyOyster-Directing-发送过程指令 API参考](../../raw/_short/happyoyster-directing-instruct-travel-api-refere-2cd5aa6eabceb2c4.md) · [官网](https://help.aliyun.com/zh/model-studio/happyoyster-directing-instruct-travel-api-reference)
- [HappyOyster-Directing-剧本全量更新 API参考](../../raw/_short/happyoyster-directing-update-script-api-referenc-559783f11176cb54.md) · [官网](https://help.aliyun.com/zh/model-studio/happyoyster-directing-update-script-api-reference)
- [HappyOyster-Directing-查询World详情 API参考](../../raw/_short/happyoyster-directing-query-world-detail-api-ref-43291135e5d5652f.md) · [官网](https://help.aliyun.com/zh/model-studio/happyoyster-directing-query-world-detail-api-reference)
- [HappyOyster-Directing-查询World列表 API参考](../../raw/_short/happyoyster-directing-query-world-list-api-refer-77a7187e20e73d36.md) · [官网](https://help.aliyun.com/zh/model-studio/happyoyster-directing-query-world-list-api-reference)
- [HappyOyster-Directing-查询Travel列表 API参考](../../raw/_short/happyoyster-directing-query-travel-list-api-refe-d243ea07e641f43d.md) · [官网](https://help.aliyun.com/zh/model-studio/happyoyster-directing-query-travel-list-api-reference)
- [HappyOyster-Directing-删除World API参考](../../raw/_short/happyoyster-directing-delete-world-api-reference-3e47ecd2da7486dd.md) · [官网](https://help.aliyun.com/zh/model-studio/happyoyster-directing-delete-world-api-reference)
- [HappyOyster-Directing-查询Travel产物 API参考](../../raw/_short/happyoyster-directing-query-travel-artifacts-api-2da27b6ffc227186.md) · [官网](https://help.aliyun.com/zh/model-studio/happyoyster-directing-query-travel-artifacts-api-reference)


