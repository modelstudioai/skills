# world model api reference happyoyster directing openapi reference

HappyOyster Directing（实时导演）OpenAPI 提供 World 构建、Travel 会话控制与产物查询的完整接口集，共 16 个端点。Directing 模型固定 `mode=2`、进房版本固定 `storyV2`，支持普通模式（`creationModel=simple`，自然语言 Prompt + 过程指令）和剧本模式（`creationModel=scriptlist`，45 拍结构化剧本全量更新）两种创作子模式。本文汇总各接口的调用方式、关键参数、状态机约束与鉴权差异，便于开发者快速集成。

## 接入地址与通用约定

所有接口路径前缀为 `/api/v2/apps/happyoyster-1.0-directing/openapi/v1`，域名按地域区分：

| 地域 | Endpoint 模板 |
| --- | --- |
| 新加坡 | `https://{WorkspaceId}.ap-southeast-1.maas.aliyuncs.com` |
| 美国（弗吉尼亚） | `https://{WorkspaceId}.us-east-1.maas.aliyuncs.com` |

`{WorkspaceId}` 需替换为真实 Workspace ID。POST 接口必须携带 `Content-Type: application/json`；GET 接口参数走 Query。

统一响应结构：

```json
{ "code": 0, "message": null, "data": { } }
```

- `code=0` 表示成功，非 0 为错误码；失败时 `data` 为 `null`。
- 多数 Travel 控制类 POST 接口支持可选 `userAgent`（SDK/客户端版本标识，优先于 HTTP `User-Agent`）。删除 World 接口明确**不接受** `userAgent`。

## 鉴权分级

这是集成时最容易踩坑的部分：**并非所有接口都能用临时 API Key**。

| 鉴权级别 | 接口 |
| --- | --- |
| 仅主 API Key（`sk-`），临时 Key 返回 `403003` | 创建 World、查询 World 详情、查询 World 列表、删除 World、获取体验凭证、查询 Travel 列表、查询 Travel 产物 |
| 主 Key 或临时 Key（`st-`）均可 | 查询 World 构建状态、进入房间、查询 Travel 状态、暂停/恢复/回溯/结束 Travel、发送过程指令、剧本全量更新 |

设计意图很清晰：涉及账号资产枚举、计费凭证签发、产物下载的接口收敛到服务端主 Key；面向客户端的实时交互接口允许临时 Key。详见 [HappyOyster-Directing-获取体验凭证 API参考](../../raw/_short/happyoyster-directing-get-travel-credential-api--3e983dc0416050b9.md)。

> **注意**：不要把「不强制主 API Key」理解为整个 Directing 接口族都可用临时 Key。创建 World 与获取 ticket 这两步必须由服务端持主 Key 完成，客户端只能拿到 ticket 后再进房。

## 核心调用链路

标准集成顺序如下（World 一次构建可多次体验）：

1. **创建 World** → 返回 `encryptedWorldId`
2. **轮询构建状态** → 直到 `status=ready`
3. **服务端换取 ticket** → 下发给客户端
4. **客户端进入房间** → 返回 `encryptedTravelId` + `rtcConfig`
5. **运行期控制** → 查询状态 / 发指令 / 更新剧本 / 暂停 / 恢复 / 回溯
6. **结束 Travel** → `completed`
7. **查询产物** → 获取回放视频 URL

### 1. 创建 World

`POST /worlds`，参见 [HappyOyster-Directing-创建World API参考](../../raw/_short/happyoyster-directing-create-world-api-reference-6f3bdbbb6537960b.md)。

关键参数：

| 参数 | 类型 | 说明 |
| --- | --- | --- |
| `async` | boolean | 默认 `true`。`false` 时服务端每 3s 内部轮询，最长 120s；超时降级为异步并返回 `generating` |
| `creationModel` | string | `simple`（默认）或 `scriptlist` |
| `prompt` | string | 普通模式的自然语言描述 |
| `inputImages` | array | 参考图，元素含 `url` 与 `referenceType` |
| `resolution` | string | 如 `720p` |
| `eventStyle` / `layout` / `narrative` | string | 如 `normal` / `Stable` / `Calm` |
| `scriptList` | object | 剧本模式使用 |

不要传 `mode`：服务端固定写入 `2`，传入非 `2` 直接返回 `400000`。`aspectRatio` 与 `maxExperienceTimeSec` 在 Directing 下固定为 `null`。

推荐异步模式，避免长连接占用。

### 2. 查询 World 构建状态

`GET /worlds/build-status?encryptedWorldId=...`

返回 `status`（`generating` / `ready` / `failed`）与 `firstFrame`。`name`、`mode` 仅在 `ready` 时返回。建议 **3–5 秒**轮询一次，直到终态。只有 `ready` 的 World 才能换取体验凭证。

构建进度轮询请用本接口，而不是 World 详情接口——后者定位是读取创建参数与 ScriptList，且需要主 Key。

### 3. 获取体验凭证（服务端）

`POST /worlds/get-travel-credential`，请求体仅需 `encryptedWorldId`。

响应：

```json
{ "ticket": "tk_a1b2****", "expiresIn": 1800, "encryptedWorldId": "enc_a1b2****" }
```

- ticket 前缀 `tk_`，有效期固定 **1800 秒（30 分钟）**，且**只能成功使用一次**。
- 本接口**不创建 Travel**，只校验归属、状态与规格。
- 未购买对应规格返回 `403007`；容量配置暂不可用返回 `403008`。
- ticket 不应持久化为长期访问凭证，只下发给准备立即进房的客户端。

### 4. 客户端进入房间

`POST /travels/enter-travel`，请求体 `{"ticket": "..."}`。Travel 在此刻真正创建。

响应关键字段：

| 字段 | 说明 |
| --- | --- |
| `encryptedTravelId` | 后续所有 Travel 操作的句柄 |
| `creationModel` | `simple` / `scriptlist`，决定可调用的控制接口 |
| `rtcConfig` | `channelId` / `appId` / `token` / `userId`，用于 RTC 入会 |
| `version` | 固定 `storyV2` |
| `noStreamAutoEndTimeoutSec` | 无推流自动结束阈值，示例值 `30` |
| `firstFrame` | World 首帧 URL |
| `playUrl` / `aspectRatio` / `maxExperienceTimeSec` | Directing 下为 `null` |

同一 ticket 重复使用返回 `401011`。

> **注意**：`maxExperienceTimeSec` 仅 Adventure 模型生效，Directing 进房**请勿传入**该字段；传入非法档位会在模型分流前返回 `400000`。部分早期示例把该字段作为通用进房参数，对 Directing 已不适用。

### 5. 查询 Travel 状态（兼心跳上报）

`GET /travels/status`，详见 [HappyOyster-Directing-查询Travel状态 API参考](../../raw/_short/happyoyster-directing-query-travel-status-api-re-d536083e25c2aee5.md)。建议 **2–5 秒**轮询。

除必选 `encryptedTravelId` 外，可附带客户端拉流心跳：

- `clientStreamStatus`：`DISCONNECTED` / `CONNECTING` / `CONNECTED` / `PLAYING` / `BUFFERING` / `PAUSED` / `RECONNECTING`，大小写不敏感，无法识别的值被忽略。
- `clientStreamStatusTimeMs`：状态变更毫秒时间戳，与上者配套。

响应包含 `status`、`rtcStatus`（如 `PUSHING`）、`updateTime`、`userInstructions`（含 `relativeStartTimeMs` / `relativeEndTimeMs` / `status=executed`）、`chapters`（`chapterId` / `title` / `brief` / `actRange` / `startTime` / `endTime` / `chapterImage`）等。

> **注意**：客户端 `clientStreamStatus=PAUSED` 表示本地播放暂停，**不等同于**服务端 Travel 的 `paused` 状态。判断能否回溯/恢复必须以响应中的 `data.status` 为准。

Travel 状态取值：`init`（初始化资源）、`pending`（排队）、`running`、`paused`、`completed`、`failed`。

### 6. 运行期内容控制

两种子模式互斥，选错接口会被拒绝：

| creationModel | 接口 | 路径 |
| --- | --- | --- |
| `simple` | 发送过程指令 | `POST /travels/instruct` |
| `scriptlist` | 剧本全量更新 | `POST /travels/update-script` |

**发送过程指令**（[原文](../../raw/_short/happyoyster-directing-instruct-travel-api-refere-2cd5aa6eabceb2c4.md)）：

- `content` 必选，非空且 ≤ **2000 字**，超限返回 `400000`。
- `clientRequestId` 可选幂等键，推荐 `[A-Za-z0-9_-]{1,32}`。**仅用于计费去重，不保证指令只执行一次**；缺省或格式非法不会报参数错误，服务端回退网关 `request_id`，再不可用则用随机键。
- 响应 `accepted: true` 表示已进入处理流程，实际生效时间通过状态接口的 `userInstructions` 观察。

**剧本全量更新**（[原文](../../raw/_short/happyoyster-directing-update-script-api-referenc-559783f11176cb54.md)）：

- 前置状态 `running` 或 `pending`。
- `scriptList.acts` 必须**恰好 45 条**，`turn` 覆盖 1–45、连续不重复。
- 单拍 `content` ≤ 2000 字，全部 `content` 合计 ≤ **100000 字**。
- 可选镜头字段：`cameraType`（默认 `Static`）、`shotSize`（`Wide` / `Medium` / `Close-up`，默认 `Medium`）、`cut`（默认 `long-take`）。
- **全量替换**，不支持增量提交变化的 turn。
- `scriptList` 中除 `acts` 外的字段（`subjects`、`synopsis`、`scene`、`style`、`speed`、`language`、`setting`、`soundtrack`、`prologue`、`videoTags`）一律被忽略，沿用创建 World 时的值。

> **注意**：文档示例只展示 turn 1、2 用于说明结构，**不可直接复制提交**，否则因不足 45 条而失败。

### 7. 暂停 / 恢复 / 回溯

三个接口均为 POST，请求体核心为 `encryptedTravelId`：

| 操作 | 路径 | 前置状态 | 成功后状态 |
| --- | --- | --- | --- |
| 暂停 | `/travels/pause` | `running` | `paused` |
| 恢复 | `/travels/resume` | `paused` | `running` |
| 回溯 | `/travels/rewind` | `paused` | `running` |

**pause 的状态确认是异步的**。若紧接着要 resume 或 rewind，必须轮询状态接口直到确认为 `paused`，不能凭 pause 响应的 `status: "paused"` 就立即发起下一步。参见 [HappyOyster-Directing-暂停Travel API参考](../../raw/_short/happyoyster-directing-pause-travel-api-reference-21bb582a9c4e8b95.md)。

回溯参数 `rewindToSec`（number，≥ 0）会被服务端按 `Math.round(rewindToSec / 4) × 4` 对齐到最近的 **4 秒边界**，因此建议直接传 4 的倍数。实际落点以响应的 `resumedAtSec` / `actualRewindToSec` 为准，二者相同。已结束或失败的 Travel 不能恢复。

### 8. 结束 Travel

`POST /travels/end`，Travel 须尚未进入终态。

- 省略 `failCode`：正常结束，`status=completed`，返回 `endedAt`、`durationSec`，进入产物处理。
- `failCode="TRAVEL_NO_STREAM_AUTO_END"`：用于进房后超过 `noStreamAutoEndTimeoutSec` 仍无推流的场景，结果为 `failed`，**不生成回放产物**。
- 传入其他 `failCode` 值返回 `400000`。

### 9. 查询 Travel 产物

`GET /travels/artifacts?encryptedTravelId=...`，仅主 Key，Travel 须为 `completed`。

四路视频产物：

| 字段 | 含义 |
| --- | --- |
| `original` | 录制原片 |
| `withWatermark` | 加水印 |
| `withInstruction` | 叠加指令字幕 |
| `withInstructionAndWatermark` | 水印 + 指令，**对外交付推荐** |

每路含 `url` / `status` / `resolution` / `durationSec`；顶层 `composeStatus` 表示合成整体进度。**原片可用是返回产物响应的前提**，合成版本可能仍在处理中（此时对应 `status` 非 `ready`、`resolution` 可能为 `null`），需继续轮询。详见 [HappyOyster-Directing-查询Travel产物 API参考](../../raw/_short/happyoyster-directing-query-travel-artifacts-api-2da27b6ffc227186.md)。

## 资产管理接口

均仅限服务端 + 主 API Key。

**查询 World 列表** `GET /worlds`

- `page` 默认 1（≤0 按 1）；`pageSize` 默认 20（≤0 按 20，>100 按 100）。
- `status` 可选筛选：`generating` / `ready` / `failed`，未知值不筛选。
- 已按 Directing 隔离，不会返回 Acting / Adventure World；`items[].mode` 恒为 2。**不要传 `mode`**，传非 2 返回 `400000`。
- 响应含 `pagination`（`page` / `pageSize` / `total` / `hasMore`）。

**查询 World 详情** `GET /worlds/detail?encryptedWorldId=...`
返回创建参数快照（`creationModel`、`prompt`、`eventStyle`、`resolution`、`firstFrameImage`、`inputImages`）及剧本模式下的 `scriptList`（`synopsis`、`videoTitle`、`subjects`、`acts`）。普通模式下 `scriptList` 相关字段为 `null`，反之 `prompt` 为 `null`。

**删除 World** `POST /worlds/delete`

- 幂等语义：同账号下 World 已不存在时返回 `code=0` 且 `deleted=false`，**不返回 `403001`**。
- ID 可解析但跨账号、workspace 不匹配或非 Directing World 时返回 `403001`。
- 不接受 `userAgent` 字段。

**查询 Travel 列表** `GET /travels`

- 分页规则同 World 列表。
- `status` 可选：`init` / `pending` / `running` / `failed` / `completed`。
- `encryptedWorldId` 可选，用于只看某个 World 的会话。
- 本接口自动限定 Directing，**不支持 Query 参数 `mode`**。

> **注意**：World 列表对 `mode` 的处理是「可传但必须为 2，否则 400000」，Travel 列表则是「不支持该参数」。两者行为不一致，跨接口复用查询构造代码时需区分。另外 Travel 列表的 `status` 可选值文档未列出 `paused`，而暂停接口确实会产生该状态，按 `paused` 筛选前建议先实测确认。

## 常见错误码速查

| 错误码 | 典型触发场景 |
| --- | --- |
| `400000` | 参数非法：`mode` 非 2、`content` 空或超 2000 字、acts 不足 45 条、非法 `failCode`、Directing 传入非法 `maxExperienceTimeSec` |
| `403001` | 资源跨账号 / workspace 不匹配 / 非 Directing 资源 |
| `403003` | 用临时 API Key 调用仅限主 Key 的接口 |
| `403007` | 未购买该 World 对应规格 |
| `403008` | 容量配置暂不可用 |
| `401011` |

## 来源文档

- [HappyOyster-Directing-查询World构建状态 API参考](../../raw/_short/happyoyster-directing-query-world-build-status-a-48bf75e27c43945d.md) · [官网](https://help.aliyun.com/zh/model-studio/happyoyster-directing-query-world-build-status-api-reference)
- [HappyOyster-Directing-客户端进入房间 API参考](../../raw/_short/happyoyster-directing-enter-travel-api-reference-094ec4d460aff9ef.md) · [官网](https://help.aliyun.com/zh/model-studio/happyoyster-directing-enter-travel-api-reference)
- [HappyOyster-Directing-查询Travel状态 API参考](../../raw/_short/happyoyster-directing-query-travel-status-api-re-d536083e25c2aee5.md) · [官网](https://help.aliyun.com/zh/model-studio/happyoyster-directing-query-travel-status-api-reference)
- [HappyOyster-Directing-回溯Travel API参考](../../raw/_short/happyoyster-directing-rewind-travel-api-referenc-869fcb622ca2907a.md) · [官网](https://help.aliyun.com/zh/model-studio/happyoyster-directing-rewind-travel-api-reference)
- [HappyOyster-Directing-暂停Travel API参考](../../raw/_short/happyoyster-directing-pause-travel-api-reference-21bb582a9c4e8b95.md) · [官网](https://help.aliyun.com/zh/model-studio/happyoyster-directing-pause-travel-api-reference)
- [HappyOyster-Directing-恢复Travel API参考](../../raw/_short/happyoyster-directing-resume-travel-api-referenc-594ac8725680fe8b.md) · [官网](https://help.aliyun.com/zh/model-studio/happyoyster-directing-resume-travel-api-reference)
- [HappyOyster-Directing-获取体验凭证 API参考](../../raw/_short/happyoyster-directing-get-travel-credential-api--3e983dc0416050b9.md) · [官网](https://help.aliyun.com/zh/model-studio/happyoyster-directing-get-travel-credential-api-reference)
- [HappyOyster-Directing-结束Travel API参考](../../raw/_short/happyoyster-directing-end-travel-api-reference-5fe76226682ff253.md) · [官网](https://help.aliyun.com/zh/model-studio/happyoyster-directing-end-travel-api-reference)
- [HappyOyster-Directing-发送过程指令 API参考](../../raw/_short/happyoyster-directing-instruct-travel-api-refere-2cd5aa6eabceb2c4.md) · [官网](https://help.aliyun.com/zh/model-studio/happyoyster-directing-instruct-travel-api-reference)
- [HappyOyster-Directing-剧本全量更新 API参考](../../raw/_short/happyoyster-directing-update-script-api-referenc-559783f11176cb54.md) · [官网](https://help.aliyun.com/zh/model-studio/happyoyster-directing-update-script-api-reference)
- [HappyOyster-Directing-查询World详情 API参考](../../raw/_short/happyoyster-directing-query-world-detail-api-ref-43291135e5d5652f.md) · [官网](https://help.aliyun.com/zh/model-studio/happyoyster-directing-query-world-detail-api-reference)
- [HappyOyster-Directing-查询World列表 API参考](../../raw/_short/happyoyster-directing-query-world-list-api-refer-77a7187e20e73d36.md) · [官网](https://help.aliyun.com/zh/model-studio/happyoyster-directing-query-world-list-api-reference)
- [HappyOyster-Directing-删除World API参考](../../raw/_short/happyoyster-directing-delete-world-api-reference-3e47ecd2da7486dd.md) · [官网](https://help.aliyun.com/zh/model-studio/happyoyster-directing-delete-world-api-reference)
- [HappyOyster-Directing-查询Travel列表 API参考](../../raw/_short/happyoyster-directing-query-travel-list-api-refe-d243ea07e641f43d.md) · [官网](https://help.aliyun.com/zh/model-studio/happyoyster-directing-query-travel-list-api-reference)
- [HappyOyster-Directing-查询Travel产物 API参考](../../raw/_short/happyoyster-directing-query-travel-artifacts-api-2da27b6ffc227186.md) · [官网](https://help.aliyun.com/zh/model-studio/happyoyster-directing-query-travel-artifacts-api-reference)
- [HappyOyster-Directing-创建World API参考](../../raw/_short/happyoyster-directing-create-world-api-reference-6f3bdbbb6537960b.md) · [官网](https://help.aliyun.com/zh/model-studio/happyoyster-directing-create-world-api-reference)
- [HappyOyster Directing Open API参考](../../raw/model-api-reference/world-model-api-reference/happyoyster/happyoyster-directing-openapi-reference.md) · [官网](https://help.aliyun.com/zh/model-studio/happyoyster-directing-openapi-reference)


