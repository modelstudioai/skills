# world model api reference happyoyster directing openapi reference

HappyOyster Directing 是百炼平台上的实时导演型 World Model，通过 OpenAPI 完成「创建 World → 换取体验凭证 → 客户端进房生成 Travel → 过程控制 → 结束并取回放产物」的完整链路。本文汇总该模型全部 16 个接口的调用地址、鉴权要求、关键参数与状态约束，便于开发者快速对接。接口清单见 [HappyOyster Directing Open API参考](../../raw/model-api-reference/world-model-api-reference/happyoyster/happyoyster-directing-openapi-reference.md)。

## 核心概念

| 概念 | 说明 |
| --- | --- |
| World | 可复用的世界定义（画面风格、角色、剧本）。异步构建，状态为 `generating` / `ready` / `failed`。ID 形如 `enc_xxx` |
| Travel | 一次实际体验会话，进房成功时创建。ID 形如 `trvl_xxx` |
| ticket | 服务端换取的一次性进房凭证，前缀 `tk_`，有效期 1800 秒 |
| mode | Directing 恒为 `2`，无需传入；传非 `2` 返回 `400000` |
| creationModel | `simple`（普通模式，自然语言 prompt）或 `scriptlist`（剧本模式，结构化 acts） |
| version | 进房能力版本，Directing 固定 `storyV2` |

`creationModel` 决定 Travel 可用的控制接口：`simple` 用发送过程指令，`scriptlist` 用剧本全量更新，二者不可混用。

## 调用地址与鉴权

所有接口共用同一 Base Path，仅区域域名不同（`{WorkspaceId}` 替换为真实 Workspace ID）：

```
新加坡：      https://{WorkspaceId}.ap-southeast-1.maas.aliyuncs.com/api/v2/apps/happyoyster-1.0-directing/openapi/v1
美国（弗吉尼亚）：https://{WorkspaceId}.us-east-1.maas.aliyuncs.com/api/v2/apps/happyoyster-1.0-directing/openapi/v1
```

请求头统一为 `Authorization: Bearer $DASHSCOPE_API_KEY`，POST 接口需 `Content-Type: application/json`。

鉴权分两类，务必区分：

- **仅主 API Key（`sk-` 开头）**：创建 World、获取体验凭证、查询 World 详情/列表、删除 World、查询 Travel 列表、查询 Travel 产物。使用临时 Key（`st-` 开头）返回 `403003`。这些接口应由**您的服务端**调用。
- **主 Key 或临时 Key 均可**：查询 World 构建状态、进入房间、查询 Travel 状态、暂停/恢复/回溯/结束、发送过程指令、剧本全量更新。可由客户端直接调用。

> **注意**：不要把主 API Key 下发到客户端。正确做法是服务端用主 Key 换 ticket，客户端凭 ticket 进房，后续控制类接口使用临时 Key。

## 接口一览

| 功能 | 方法 | 路径（相对 Base Path） | 鉴权 |
| --- | --- | --- | --- |
| 创建 World | POST | `/worlds` | 主 Key |
| 查询 World 构建状态 | GET | `/worlds/build-status` | 主/临时 |
| 查询 World 详情 | GET | `/worlds/detail` | 主 Key |
| 查询 World 列表 | GET | `/worlds` | 主 Key |
| 删除 World | POST | `/worlds/delete` | 主 Key |
| 获取体验凭证 | POST | `/worlds/get-travel-credential` | 主 Key |
| 客户端进入房间 | POST | `/travels/enter-travel` | 主/临时 + ticket |
| 查询 Travel 状态 | GET | `/travels/status` | 主/临时 |
| 查询 Travel 列表 | GET | `/travels` | 主 Key |
| 暂停 Travel | POST | `/travels/pause` | 主/临时 |
| 恢复 Travel | POST | `/travels/resume` | 主/临时 |
| 回溯 Travel | POST | `/travels/rewind` | 主/临时 |
| 发送过程指令 | POST | `/travels/instruct` | 主/临时 |
| 剧本全量更新 | POST | `/travels/update-script` | 主/临时 |
| 结束 Travel | POST | `/travels/end` | 主/临时 |
| 查询 Travel 产物 | GET | `/travels/artifacts` | 主 Key |

响应统一结构：`code`（`0` 成功）、`message`（成功为 `null`）、`data`（失败为 `null`）。

## 典型调用流程

### 1. 创建 World

参见 [HappyOyster-Directing-创建World API参考](../../raw/_short/happyoyster-directing-create-world-api-reference-6f3bdbbb6537960b.md)。

关键参数：

| 参数 | 类型 | 说明 |
| --- | --- | --- |
| `async` | boolean | 默认 `true`，立即返回 `encryptedWorldId`；`false` 时服务端每 3s 轮询、最长等待 120s，超时降级为异步 |
| `creationModel` | string | `simple`（默认）或 `scriptlist` |
| `prompt` | string | 普通模式的自然语言描述 |
| `inputImages` | array | 参考图，元素含 `url`、`referenceType` |
| `resolution` | string | 如 `720p` |
| `eventStyle` | string | 如 `normal` |
| `layout` / `narrative` | string | 普通模式可选，如 `Stable` / `Calm` |

```bash
curl -X POST 'https://{WorkspaceId}.ap-southeast-1.maas.aliyuncs.com/api/v2/apps/happyoyster-1.0-directing/openapi/v1/worlds' \
  -H "Authorization: Bearer $DASHSCOPE_API_KEY" \
  -H 'Content-Type: application/json' \
  -d '{"async": true, "creationModel": "simple", "eventStyle": "normal",
       "prompt": "第一视角互动视频，柔和居家厨房背景……", "resolution": "720p"}'
```

Directing 下 `aspectRatio` 与 `maxExperienceTimeSec` 固定为 `null`，不要传入。

### 2. 轮询构建状态

`GET /worlds/build-status?encryptedWorldId=...`，建议每 3–5 秒轮询至 `ready` 或 `failed`。`ready` 时额外返回 `name`、`mode` 和首帧 `firstFrame`。只有 `ready` 的 World 才能换取凭证。详见 [HappyOyster-Directing-查询World构建状态 API参考](../../raw/_short/happyoyster-directing-query-world-build-status-a-48bf75e27c43945d.md)。

> **注意**：构建进度轮询请用 `build-status`，不要用 `/worlds/detail`——后者面向服务端返回创建参数与 ScriptList，且强制主 Key。

### 3. 换取 ticket 并进房

服务端 `POST /worlds/get-travel-credential`，body 仅 `encryptedWorldId`，返回 `ticket` 与 `expiresIn=1800`。该接口只校验归属、状态与规格，**不创建 Travel**。

客户端 `POST /travels/enter-travel`，body 仅 `ticket`，成功后才真正创建 Travel，返回：

- `encryptedTravelId`：后续所有 Travel 操作的入参
- `rtcConfig`：`channelId` / `appId` / `token` / `userId`，用于 RTC 入会拉流
- `creationModel`、`version=storyV2`、`firstFrame`
- `noStreamAutoEndTimeoutSec`：示例值 `30`，超时未收到推流应按失败结束
- `playUrl`、`aspectRatio`、`maxExperienceTimeSec` 均为 `null`

细节见 [HappyOyster-Directing-获取体验凭证 API参考](../../raw/_short/happyoyster-directing-get-travel-credential-api--3e983dc0416050b9.md) 与 [HappyOyster-Directing-客户端进入房间 API参考](../../raw/_short/happyoyster-directing-enter-travel-api-reference-094ec4d460aff9ef.md)。

### 4. 运行期控制

`GET /travels/status?encryptedTravelId=...` 建议每 2–5 秒轮询，返回 `status`、`rtcStatus`（如 `PUSHING`）、`userInstructions`（含 `relativeStartTimeMs` / `status=executed`）、`chapters` 等。可顺带上报客户端心跳：`clientStreamStatus`（`DISCONNECTED` / `CONNECTING` / `CONNECTED` / `PLAYING` / `BUFFERING` / `PAUSED` / `RECONNECTING`，大小写不敏感，无法识别的值被忽略）与配套的 `clientStreamStatusTimeMs`。

控制接口的前置状态：

| 操作 | 前置状态 | 结果状态 |
| --- | --- | --- |
| pause | `running` | `paused`（异步确认） |
| resume | 已确认 `paused` | `running` |
| rewind | 已确认 `paused` | `running` |
| instruct | `creationModel=simple`，状态可接收指令 | 不变，返回 `accepted` |
| update-script | `creationModel=scriptlist`，`running` 或 `pending` | 全量替换 acts |
| end | 未进入终态 | `completed` 或 `failed` |

> **注意**：pause 的服务端状态确认是异步的。紧接着要 resume 或 rewind 时，必须先轮询 status 直到确认为 `paused`，不能在 `running` 时直接回溯。客户端播放器的 `PAUSED` 不等同于服务端 `paused`。

回溯的时间对齐规则见 [HappyOyster-Directing-回溯Travel API参考](../../raw/_short/happyoyster-directing-rewind-travel-api-referenc-869fcb622ca2907a.md)：`rewindToSec >= 0`，服务端按 `Math.round(rewindToSec / 4) × 4` 对齐到 4 秒边界，实际落点以响应的 `resumedAtSec` / `actualRewindToSec` 为准，建议直接传 4 的倍数。

### 5. 两种内容驱动方式

**普通模式 — 发送过程指令**（[原文](../../raw/_short/happyoyster-directing-instruct-travel-api-refere-2cd5aa6eabceb2c4.md)）

- `content`：必选，非空且最长 2000 字，超限返回 `400000`
- `clientRequestId`：可选幂等键，推荐 `[A-Za-z0-9_-]{1,32}`；缺省或格式非法不报错，服务端回退网关 `request_id` 或随机键

> **注意**：`clientRequestId` 只用于**计费去重**，不保证指令本身只执行一次。重试逻辑仍需业务侧自行控制。

**剧本模式 — 剧本全量更新**（[原文](../../raw/_short/happyoyster-directing-update-script-api-referenc-559783f11176cb54.md)）

`scriptList.acts` 必须恰好 45 条，`turn` 覆盖 1–45 且连续不重复；单条 `content` 非空、最长 2000 字，全部合计最长 100000 字。可选字段 `cameraType`（默认 `Static`）、`shotSize`（`Wide` / `Medium` / `Close-up`，默认 `Medium`）、`cut`（默认 `long-take`）。

> **注意**：这是**全量替换**，不支持增量提交变化的 turn。`scriptList` 中除 `acts` 外的 `subjects`、`synopsis`、`scene`、`style`、`speed`、`language`、`setting`、`soundtrack`、`prologue`、`videoTags` 一律被忽略，仍沿用创建 World 时的值。文档示例只展示 2 条 act，不可直接提交。

### 6. 结束与产物

`POST /travels/end`：省略 `failCode` 为正常结束，返回 `status=completed`、`endedAt`、`durationSec`，随后进入产物处理。传 `failCode=TRAVEL_NO_STREAM_AUTO_END` 表示无推流超时结束，状态变为 `failed` 且**不生成回放产物**；其他值返回 `400000`。

`GET /travels/artifacts?encryptedTravelId=...`（[原文](../../raw/_short/happyoyster-directing-query-travel-artifacts-api-2da27b6ffc227186.md)）要求 Travel 为 `completed`，且原片可用是返回产物的前提。返回 `composeStatus` 与四路视频：

| 字段 | 含义 |
| --- | --- |
| `original` | 录制原片，含 `resolution` |
| `withWatermark` | 加水印 |
| `withInstruction` | 叠加指令字幕 |
| `withInstructionAndWatermark` | 水印 + 指令，**对外交付推荐** |

合成版本可能仍在处理中（各自 `status` 独立），需按需继续轮询。

## 管理与查询接口

- **World 列表** `GET /worlds`：`page` 默认 1（≤0 按 1），`pageSize` 默认 20（≤0 按 20，>100 按 100），可按 `status` 筛选，未知值不筛选。自动按 Directing 隔离，不返回 Acting / Adventure 数据。
- **Travel 列表** `GET /travels`：分页规则同上，可按 `status`（`init` / `pending` / `running` / `failed` / `completed`）和 `encryptedWorldId` 筛选，不支持 `mode` 参数。
- **World 详情** `GET /worlds/detail`：返回创建参数与剧本模式的 `scriptList`（`synopsis`、`subjects`、`acts` 等）。
- **删除 World** `POST /worlds/delete`：body 仅 `encryptedWorldId`，**不接受 `userAgent`**。同账号下资源已不存在时幂等返回 `code=0, deleted=false`；跨账号、workspace 不匹配或非 Directing World 返回 `403001`。

## 限制与注意事项

- **通用可选字段** `userAgent`：多数 Travel 控制接口支持，非空字符串，优先级高于 HTTP `User-Agent`；删除 World 接口不支持。
- **ticket 一次性**：有效期 30 分钟且只能成功使用一次，重复使用返回 `401011`；过期或已用需重新换取。不应持久化为长期凭证，只下发给准备立即进房的客户端。
- **规格与容量**：未购买对应规格返回 `403007`，容量配置暂不可用返回 `403008`。
- **常见错误码**：`400000` 参数非法、`403001` 资源不可访问、`403003` 临时 Key 调用了主 Key 专属接口、`401011` ticket 复用。完整列表参见 HappyOyster 错误码文档。
- **终态不可逆**：已结束或失败的 Travel 不能恢复；`failed`（无推流超时）不产出回放。
- **字段留空约定**：Directing 下 `aspectRatio`、`maxExperienceTimeSec`、`playUrl`、`perspective`、`uploadMode` 等在响应中为 `null`，属预期行为，勿据此判断异常。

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


