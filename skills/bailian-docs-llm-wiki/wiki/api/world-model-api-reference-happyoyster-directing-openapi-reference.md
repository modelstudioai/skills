# world model api reference happyoyster directing openapi reference

HappyOyster Directing（实时导演）Open API 提供 World 创建、Travel 生命周期控制与产物查询的完整接口集合，共 16 个端点。开发者通过服务端创建 World 并异步构建，客户端凭一次性 ticket 进房后获得 RTC 推流，运行期间可通过文本指令或剧本全量更新驱动画面生成。本文汇总各接口的调用方式、关键参数、状态流转与限制事项，便于快速集成。

## 接口总览

完整接口清单见 [HappyOyster Directing Open API参考](../../raw/model-api-reference/world-model-api-reference/happyoyster/happyoyster-directing-openapi-reference.md)，按职责分为四组：

| 分组 | 接口 | 方法 | 路径后缀（相对 `openapi/v1`） |
|---|---|---|---|
| World 管理 | 创建World | POST | `/worlds` |
| | 查询World构建状态 | GET | `/worlds/build-status` |
| | 查询World详情 | GET | `/worlds/detail` |
| | 查询World列表 | GET | `/worlds` |
| | 删除World | POST | `/worlds/delete` |
| 进房凭证 | 获取体验凭证 | POST | `/worlds/get-travel-credential` |
| | 客户端进入房间 | POST | `/travels/enter-travel` |
| Travel 控制 | 查询Travel状态 | GET | `/travels/status` |
| | 暂停 / 恢复 / 回溯 | POST | `/travels/pause`、`/resume`、`/rewind` |
| | 发送过程指令 | POST | `/travels/instruct` |
| | 剧本全量更新 | POST | `/travels/update-script` |
| | 结束Travel | POST | `/travels/end` |
| 记录与产物 | 查询Travel列表 | GET | `/travels` |
| | 查询Travel产物 | GET | `/travels/artifacts` |

## 接入地址与鉴权

### Endpoint

所有接口共用同一 Base URL，需将 `{WorkspaceId}` 替换为真实 Workspace ID：

```
新加坡：      https://{WorkspaceId}.ap-southeast-1.maas.aliyuncs.com/api/v2/apps/happyoyster-1.0-directing/openapi/v1
美国（弗吉尼亚）：https://{WorkspaceId}.us-east-1.maas.aliyuncs.com/api/v2/apps/happyoyster-1.0-directing/openapi/v1
```

请求头统一使用 `Authorization: Bearer $DASHSCOPE_API_KEY`；POST 接口须带 `Content-Type: application/json`。

### 主 API Key 与临时 API Key

鉴权分两类，混用会返回 `403003`：

- **仅主 API Key（`sk-` 开头）**：创建World、获取体验凭证、查询World详情、查询World列表、删除World、查询Travel列表、查询Travel产物。这些均为服务端接口。
- **主 / 临时 API Key（`st-` 开头）均可**：查询World构建状态、进入房间、查询Travel状态、暂停、恢复、回溯、发送指令、剧本更新、结束Travel。可由客户端直接调用。

> **注意**：不要把「查询World构建状态」和「查询World详情」当作等价接口——前者不强制主 Key、专用于轮询构建进度；后者仅限主 Key、返回创建参数与 ScriptList。详见 [HappyOyster-Directing-查询World构建状态 API参考](../../raw/_short/happyoyster-directing-query-world-build-status-a-48bf75e27c43945d.md) 与 [HappyOyster-Directing-查询World详情 API参考](../../raw/_short/happyoyster-directing-query-world-detail-api-ref-43291135e5d5652f.md)。

## 核心概念与固定值

- **World**：可复用的场景资源，异步构建，状态为 `generating` / `ready` / `failed`。
- **Travel**：一次实际体验会话，在进房成功时创建（换取 ticket 不会创建 Travel）。状态为 `init` / `pending` / `running` / `paused` / `completed` / `failed`。
- **mode**：Directing 恒为 `2`，无需传入；传入非 `2` 返回 `400000`。
- **version**：进房版本固定 `storyV2`。
- **creationModel**：`simple`（普通模式，默认）或 `scriptlist`（剧本模式），决定运行期可用的控制接口。
- **aspectRatio / maxExperienceTimeSec**：Directing 下固定为 `null`。

> **注意**：`maxExperienceTimeSec` 仅 Adventure 模型生效。Directing 进房请勿传入该字段，传入非法档位会在模型分流前返回 `400000`（见 [HappyOyster-Directing-客户端进入房间 API参考](../../raw/_short/happyoyster-directing-enter-travel-api-reference-094ec4d460aff9ef.md)）。

## 典型调用流程

```
创建World(async=true) → 轮询 build-status 至 ready
   → 服务端 get-travel-credential 换取 ticket
   → 下发 ticket → 客户端 enter-travel（创建 Travel，拿 rtcConfig）
   → RTC 入会拉流 + 轮询 travels/status（可上报心跳）
   → 运行期：instruct（simple）或 update-script（scriptlist）
   → 可选：pause → rewind / resume
   → end（completed）→ 轮询 travels/artifacts 取回放
```

### 1. 创建 World

支持两种子模式，接口立即返回 `encryptedWorldId`，后台异步构建。关键参数（详见 [HappyOyster-Directing-创建World API参考](../../raw/_short/happyoyster-directing-create-world-api-reference-6f3bdbbb6537960b.md)）：

| 参数 | 类型 | 说明 |
|---|---|---|
| `async` | boolean | 默认 `true`。`false` 时服务端每 3s 轮询、最长 120s，超时降级为异步 |
| `creationModel` | string | `simple`（默认）/ `scriptlist` |
| `prompt` | string | 普通模式的自然语言描述 |
| `inputImages` | array | 参考图，元素含 `url`、`referenceType` |
| `resolution` | string | 如 `720p` |
| `eventStyle` / `layout` / `narrative` | string | 如 `normal` / `Stable` / `Calm` |

```bash
curl -X POST 'https://{WorkspaceId}.ap-southeast-1.maas.aliyuncs.com/api/v2/apps/happyoyster-1.0-directing/openapi/v1/worlds' \
  -H "Authorization: Bearer $DASHSCOPE_API_KEY" \
  -H 'Content-Type: application/json' \
  -d '{"async": true, "creationModel": "simple", "prompt": "...", "resolution": "720p"}'
```

### 2. 轮询构建状态

`GET /worlds/build-status?encryptedWorldId=...`，建议每 3–5 秒轮询，直到 `status` 为 `ready` 或 `failed`。`ready` 时额外返回 `name`、`mode`、`firstFrame`。只有 `ready` 的 World 才能换取凭证并进房。

### 3. 换取凭证与进房

- **获取体验凭证**（服务端，主 Key）：返回 `ticket`（`tk_` 前缀）、`expiresIn=1800`。ticket 有效期 30 分钟且**只能成功使用一次**，应只下发给准备立即进房的客户端，不要持久化。未购买规格返回 `403007`，容量不可用返回 `403008`。
- **进入房间**（客户端）：提交 `ticket` 创建 Travel，返回 `encryptedTravelId`、`rtcConfig`（`channelId` / `appId` / `token` / `userId`）、`version=storyV2`、`noStreamAutoEndTimeoutSec=30` 等。同一 ticket 复用返回 `401011`。

后续所有 Travel 控制接口均使用进房返回的 `encryptedTravelId`。

### 4. 运行期控制

**发送过程指令**（仅 `simple`）：`content` 非空、最长 2000 字，超限返回 `400000`。可选 `clientRequestId` 作为重试幂等键（推荐 `[A-Za-z0-9_-]{1,32}`）。

> **注意**：`clientRequestId` 只用于**计费去重**，不保证指令本身只执行一次；缺省或格式非法不会报参数错误，服务端回退到网关 `request_id` 或随机键。参见 [HappyOyster-Directing-发送过程指令 API参考](../../raw/_short/happyoyster-directing-instruct-travel-api-refere-2cd5aa6eabceb2c4.md)。

**剧本全量更新**（仅 `scriptlist`，状态 `running` / `pending`）：提交完整 `scriptList.acts`，约束严格：

- 必须恰好 **45 条**，`turn` 覆盖 1–45、连续且不重复；
- 单条 `content` 非空、≤2000 字，全部合计 ≤100000 字；
- `cameraType`（默认 `Static`）、`shotSize`（`Wide`/`Medium`/`Close-up`，默认 `Medium`）、`cut`（默认 `long-take`）均可选；
- **全量替换**，不支持增量提交；`subjects`、`synopsis`、`scene` 等其他字段会被忽略，沿用创建时的值。

> **注意**：文档示例仅展示 turn 1、2 用于说明结构，**不可直接提交**，实际请求必须包含全部 45 条。详见 [HappyOyster-Directing-剧本全量更新 API参考](../../raw/_short/happyoyster-directing-update-script-api-referenc-559783f11176cb54.md)。

### 5. 暂停 / 恢复 / 回溯

- **暂停**：要求当前 `running`，返回目标状态 `paused`。
- **恢复**：要求已确认 `paused`，返回 `running`；已结束或失败的 Travel 不能恢复。
- **回溯**：要求先 `paused`，不能在 `running` 时直接回溯。`rewindToSec ≥ 0`，服务端按 `Math.round(rewindToSec / 4) × 4` 对齐到 4 秒边界，实际落点以响应 `resumedAtSec` / `actualRewindToSec` 为准，回溯后自动回到 `running`。

> **注意**：pause 的服务端状态确认是**异步**的。若紧接着要 rewind 或 resume，必须先轮询 `travels/status` 直到状态确为 `paused`，否则可能因前置状态不满足而失败。参见 [HappyOyster-Directing-暂停Travel API参考](../../raw/_short/happyoyster-directing-pause-travel-api-reference-21bb582a9c4e8b95.md) 与 [HappyOyster-Directing-回溯Travel API参考](../../raw/_short/happyoyster-directing-rewind-travel-api-referenc-869fcb622ca2907a.md)。

### 6. 查询状态与心跳

`GET /travels/status` 返回生命周期 `status`、推流 `rtcStatus`、已执行 `userInstructions`、`chapters` 等，建议每 2–5 秒轮询。可同时上报客户端心跳：`clientStreamStatus`（`DISCONNECTED`/`CONNECTING`/`CONNECTED`/`PLAYING`/`BUFFERING`/`PAUSED`/`RECONNECTING`，大小写不敏感）与配套的 `clientStreamStatusTimeMs`。注意客户端 `PAUSED` 不等同于服务端 `pause`。

### 7. 结束与产物

**结束Travel**：省略 `failCode` 按正常结束处理，状态变 `completed` 并进入产物处理；传 `failCode=TRAVEL_NO_STREAM_AUTO_END`（进房后超过 `noStreamAutoEndTimeoutSec` 仍无推流）则状态为 `failed` 且**不生成回放产物**。其他 `failCode` 值返回 `400000`。

**查询Travel产物**（主 Key，Travel 须 `completed`）：原片可用是返回响应的前提，合成版本可仍在处理。返回四路视频：

| 字段 | 含义 |
|---|---|
| `original` | 录制原片 |
| `withWatermark` | 加水印 |
| `withInstruction` | 加指令叠加 |
| `withInstructionAndWatermark` | 指令+水印（**对外交付推荐**） |

各路含 `url`、`status`、`resolution`、`durationSec`，整体进度见 `composeStatus`。详见 [HappyOyster-Directing-查询Travel产物 API参考](../../raw/_short/happyoyster-directing-query-travel-artifacts-api-2da27b6ffc227186.md)。

## 列表与删除

- **查询World列表 / 查询Travel列表**：分页参数 `page`（默认 1）、`pageSize`（默认 20，上限 100，越界自动纠正）；`status` 未知值不筛选。列表自动按 Directing 隔离，不返回 Acting / Adventure 资源。Travel 列表可用 `encryptedWorldId` 过滤，且不支持 Query 参数 `mode`。
- **删除World**：幂等——同账号下 World 已不存在时返回 `code=0`、`deleted=false`（不报 `403001`）；跨账号、workspace 不匹配或非 Directing 资源返回 `403001`。本接口不接受 `userAgent` 字段。

## 通用约定与常见错误码

- 响应统一为 `{ code, message, data }`：`code=0` 成功、`message=null`；失败时 `data=null`。
- 多数控制接口支持可选 `userAgent`（非空字符串，优先于 HTTP `User-Agent`），删除World 除外。

| 错误码 | 触发场景 |
|---|---|
| `400000` | 参数非法：`mode≠2`、指令空/超 2000 字、非法 `failCode`、非法 `maxExperienceTimeSec` 档位等 |
| `403003` | 在仅主 Key 接口上使用了临时 API Key |
| `403001` | 资源跨账号 / workspace 不匹配 / 非 Directing |
| `403007` / `403008` | 未购买对应规格 / 容量配置暂不可用 |
| `401011` | ticket 过期或已被使用 |

完整错误码请参见 HappyOyster 错误码文档。

## 来源文档

- [HappyOyster Directing Open API参考](../../raw/model-api-reference/world-model-api-reference/happyoyster/happyoyster-directing-openapi-reference.md) · [官网](https://help.aliyun.com/zh/model-studio/happyoyster-directing-openapi-reference)
- [HappyOyster-Directing-创建World API参考](../../raw/_short/happyoyster-directing-create-world-api-reference-6f3bdbbb6537960b.md) · [官网](https://help.aliyun.com/zh/model-studio/happyoyster-directing-create-world-api-reference)
- [HappyOyster-Directing-查询World构建状态 API参考](../../raw/_short/happyoyster-directing-query-world-build-status-a-48bf75e27c43945d.md) · [官网](https://help.aliyun.com/zh/model-studio/happyoyster-directing-query-world-build-status-api-reference)
- [HappyOyster-Directing-获取体验凭证 API参考](../../raw/_short/happyoyster-directing-get-travel-credential-api--3e983dc0416050b9.md) · [官网](https://help.aliyun.com/zh/model-studio/happyoyster-directing-get-travel-credential-api-reference)
- [HappyOyster-Directing-客户端进入房间 API参考](../../raw/_short/happyoyster-directing-enter-travel-api-reference-094ec4d460aff9ef.md) · [官网](https://help.aliyun.com/zh/model-studio/happyoyster-directing-enter-travel-api-reference)
- [HappyOyster-Directing-查询Travel状态 API参考](../../raw/_short/happyoyster-directing-query-travel-status-api-re-d536083e25c2aee5.md) · [官网](https://help.aliyun.com/zh/model-studio/happyoyster-directing-query-travel-status-api-reference)
- [HappyOyster-Directing-回溯Travel API参考](../../raw/_short/happyoyster-directing-rewind-travel-api-referenc-869fcb622ca2907a.md) · [官网](https://help.aliyun.com/zh/model-studio/happyoyster-directing-rewind-travel-api-reference)
- [HappyOyster-Directing-暂停Travel API参考](../../raw/_short/happyoyster-directing-pause-travel-api-reference-21bb582a9c4e8b95.md) · [官网](https://help.aliyun.com/zh/model-studio/happyoyster-directing-pause-travel-api-reference)
- [HappyOyster-Directing-恢复Travel API参考](../../raw/_short/happyoyster-directing-resume-travel-api-referenc-594ac8725680fe8b.md) · [官网](https://help.aliyun.com/zh/model-studio/happyoyster-directing-resume-travel-api-reference)
- [HappyOyster-Directing-发送过程指令 API参考](../../raw/_short/happyoyster-directing-instruct-travel-api-refere-2cd5aa6eabceb2c4.md) · [官网](https://help.aliyun.com/zh/model-studio/happyoyster-directing-instruct-travel-api-reference)
- [HappyOyster-Directing-剧本全量更新 API参考](../../raw/_short/happyoyster-directing-update-script-api-referenc-559783f11176cb54.md) · [官网](https://help.aliyun.com/zh/model-studio/happyoyster-directing-update-script-api-reference)
- [HappyOyster-Directing-查询World详情 API参考](../../raw/_short/happyoyster-directing-query-world-detail-api-ref-43291135e5d5652f.md) · [官网](https://help.aliyun.com/zh/model-studio/happyoyster-directing-query-world-detail-api-reference)
- [HappyOyster-Directing-结束Travel API参考](../../raw/_short/happyoyster-directing-end-travel-api-reference-5fe76226682ff253.md) · [官网](https://help.aliyun.com/zh/model-studio/happyoyster-directing-end-travel-api-reference)
- [HappyOyster-Directing-查询World列表 API参考](../../raw/_short/happyoyster-directing-query-world-list-api-refer-77a7187e20e73d36.md) · [官网](https://help.aliyun.com/zh/model-studio/happyoyster-directing-query-world-list-api-reference)
- [HappyOyster-Directing-查询Travel列表 API参考](../../raw/_short/happyoyster-directing-query-travel-list-api-refe-d243ea07e641f43d.md) · [官网](https://help.aliyun.com/zh/model-studio/happyoyster-directing-query-travel-list-api-reference)
- [HappyOyster-Directing-查询Travel产物 API参考](../../raw/_short/happyoyster-directing-query-travel-artifacts-api-2da27b6ffc227186.md) · [官网](https://help.aliyun.com/zh/model-studio/happyoyster-directing-query-travel-artifacts-api-reference)
- [HappyOyster-Directing-删除World API参考](../../raw/_short/happyoyster-directing-delete-world-api-reference-3e47ecd2da7486dd.md) · [官网](https://help.aliyun.com/zh/model-studio/happyoyster-directing-delete-world-api-reference)


