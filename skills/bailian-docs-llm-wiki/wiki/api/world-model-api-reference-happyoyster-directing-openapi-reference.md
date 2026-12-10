# world model api reference happyoyster directing openapi reference

HappyOyster Directing 是百炼平台 World Model 系列中的实时导演模型（`mode=2`），通过 OpenAPI 完成 World 创建、Travel 会话控制与视频产物获取。本文汇总 [HappyOyster Directing Open API参考](../../raw/model-api-reference/world-model-api-reference/happyoyster/happyoyster-directing-openapi-reference.md) 下全部接口的调用方式、鉴权要求、关键参数与状态约束，供服务端与客户端开发者集成时查阅。

## 接口总览

所有接口共享同一 Base URL：

```
https://{WorkspaceId}.{region}.maas.aliyuncs.com/api/v2/apps/happyoyster-1.0-directing/openapi/v1
```

- `{WorkspaceId}` 替换为真实 Workspace ID；`{region}` 支持 `ap-southeast-1`（新加坡）和 `us-east-1`（美国弗吉尼亚）。
- 统一响应结构：`code`（`0` 成功）、`message`（成功为 `null`）、`data`（失败为 `null`）。

| 分类 | 接口 | 方法与路径 | 鉴权 |
| --- | --- | --- | --- |
| World | 创建World | `POST /worlds` | 仅主 Key |
| World | 查询World构建状态 | `GET /worlds/build-status` | 主/临时 Key |
| World | 查询World详情 | `GET /worlds/detail` | 仅主 Key |
| World | 查询World列表 | `GET /worlds` | 仅主 Key |
| World | 删除World | `POST /worlds/delete` | 仅主 Key |
| 凭证 | 获取体验凭证 | `POST /worlds/get-travel-credential` | 仅主 Key |
| Travel | 客户端进入房间 | `POST /travels/enter-travel` | 主/临时 Key + ticket |
| Travel | 查询Travel状态 | `GET /travels/status` | 主/临时 Key |
| Travel | 暂停 / 恢复 / 回溯 / 结束 | `POST /travels/pause` `/resume` `/rewind` `/end` | 主/临时 Key |
| 控制 | 发送过程指令 | `POST /travels/instruct` | 主/临时 Key |
| 控制 | 剧本全量更新 | `POST /travels/update-script` | 主/临时 Key |
| 管理 | 查询Travel列表 | `GET /travels` | 仅主 Key |
| 产物 | 查询Travel产物 | `GET /travels/artifacts` | 仅主 Key |

**鉴权规则**：主 API Key 以 `sk-` 开头，临时 API Key 以 `st-` 开头，均通过 `Authorization: Bearer $DASHSCOPE_API_KEY` 传入。管理类接口（创建/详情/列表/删除 World、换取凭证、Travel 列表、产物查询）用临时 Key 调用返回 `403003`。

## 支持的创建模式

由[创建World](../../raw/_short/happyoyster-directing-create-world-api-reference-6f3bdbbb6537960b.md)的 `creationModel` 决定，进房后不可更改，并决定 Travel 可用的控制接口：

| creationModel | 说明 | 运行中控制接口 |
| --- | --- | --- |
| `simple`（默认） | 普通模式，自然语言 `prompt` 描述场景，可附 `inputImages` 参考图 | 发送过程指令（instruct） |
| `scriptlist` | 剧本模式，提交结构化 ScriptList（subjects + acts） | 剧本全量更新（update-script） |

创建 World 的关键参数：

- `async`：默认 `true`，立即返回 `encryptedWorldId`，后台异步构建；`false` 时服务端每 3 秒内部轮询、最长等待 120 秒，超时降级为异步（仍返回 `generating`），客户端需继续自行轮询。
- `resolution`：如 `720p`；`eventStyle`：如 `normal`；普通模式可选 `layout`（如 `Stable`）、`narrative`（如 `Calm`）。
- `mode` 无需传入，服务端固定写入 `2`；传入非 `2` 返回 `400000`。
- Directing 的 `aspectRatio` 与 `maxExperienceTimeSec` 固定为 `null`，进房版本固定为 `storyV2`。

## 典型调用流程

```
创建World → 轮询构建状态(ready) → 服务端换取ticket → 客户端enter-travel(创建Travel)
→ RTC入会拉流 → 轮询Travel状态 + instruct/update-script控制
→ (可选 pause → rewind/resume) → end → 查询Travel产物
```

### 1. 创建与构建轮询

创建后使用[查询World构建状态](../../raw/_short/happyoyster-directing-query-world-build-status-a-48bf75e27c43945d.md)接口，传 Query 参数 `encryptedWorldId`，建议每 **3–5 秒**轮询直到 `status` 为 `ready` 或 `failed`。`ready` 时额外返回 `firstFrame`（首帧 URL）、`name`、`mode`。只有 `ready` 的 World 才能换取凭证并进房。

### 2. 换取体验凭证（服务端）

按[获取体验凭证](../../raw/_short/happyoyster-directing-get-travel-credential-api--3e983dc0416050b9.md)，用主 API Key POST `encryptedWorldId`，返回：

- `ticket`：`tk_` 前缀，有效期固定 **1800 秒（30 分钟）**，且**只能成功使用一次**。
- 本接口不创建 Travel；Travel 在进房成功时才创建。
- `ticket` 只应下发给准备立即进房的客户端，不要持久化为长期凭证。
- 未购买对应规格返回 `403007`；容量配置暂不可用返回 `403008`。

### 3. 客户端进入房间

客户端按[客户端进入房间](../../raw/_short/happyoyster-directing-enter-travel-api-reference-094ec4d460aff9ef.md)接口 POST `ticket`，成功后返回：

- `encryptedTravelId`：后续所有 Travel 操作使用的 ID。
- `rtcConfig`：`channelId` / `appId` / `token` / `userId`，用于 RTC 入会拉流。
- `creationModel`、`version`（固定 `storyV2`）、`firstFrame`、`noStreamAutoEndTimeoutSec`（示例值 30 秒）。
- 同一 `ticket` 重复使用返回 `401011`。

> **注意**：Directing 进房**不消费** `maxExperienceTimeSec`，请勿传入——该字段仅 Adventure 生效，传入非法档位会在模型分流前返回 `400000`，成功响应中该字段恒为 `null`。

### 4. 运行中状态查询与控制

[查询Travel状态](../../raw/_short/happyoyster-directing-query-travel-status-api-re-d536083e25c2aee5.md)建议每 **2–5 秒**轮询，返回生命周期 `status`、推流状态 `rtcStatus`（如 `PUSHING`）、已执行指令 `userInstructions`、章节 `chapters` 等。可通过可选参数 `clientStreamStatus`（`DISCONNECTED` / `CONNECTING` / `CONNECTED` / `PLAYING` / `BUFFERING` / `PAUSED` / `RECONNECTING`，大小写不敏感）与 `clientStreamStatusTimeMs` 同时上报客户端心跳。

**普通模式**：[发送过程指令](../../raw/_short/happyoyster-directing-instruct-travel-api-refere-2cd5aa6eabceb2c4.md)

- `content` 必选，非空且最长 **2000 字**，否则 `400000`。
- `clientRequestId` 可选幂等键，推荐 `[A-Za-z0-9_-]{1,32}`；重试复用同值避免重复计费。**仅用于计费去重，不保证指令只执行一次**。缺省或格式不合法不报错，服务端回退网关 `request_id` 或随机键。
- 响应 `accepted=true` 表示指令已进入处理流程。

**剧本模式**：[剧本全量更新](../../raw/_short/happyoyster-directing-update-script-api-referenc-559783f11176cb54.md)

- Travel 状态需为 `running` 或 `pending`。
- `scriptList.acts` 必须**恰好 45 条**，`turn` 覆盖 1–45、连续不重复；单条 `content` 最长 2000 字，合计最长 100000 字。
- 每条 act 可选 `cameraType`（默认 `Static`）、`shotSize`（`Wide`/`Medium`/`Close-up`，默认 `Medium`）、`cut`（默认 `long-take`）。
- **全量替换**，不支持增量提交；`scriptList` 中除 `acts` 外的字段（`subjects`、`synopsis`、`scene` 等）一律忽略，沿用创建 World 时的值。

### 5. 暂停、恢复与回溯

状态机约束（详见[暂停Travel](../../raw/_short/happyoyster-directing-pause-travel-api-reference-21bb582a9c4e8b95.md)与[回溯Travel](../../raw/_short/happyoyster-directing-rewind-travel-api-referenc-869fcb622ca2907a.md)）：

- **pause**：要求当前 `running`；服务端确认是**异步过程**，紧接回溯/恢复前应轮询状态直到 `paused`。
- **resume**：要求已确认 `paused`；已结束或失败的 Travel 不能恢复。
- **rewind**：要求先 `paused`，不能在 `running` 时直接回溯。`rewindToSec ≥ 0`，服务端按 `Math.round(rewindToSec / 4) × 4` 对齐到 4 秒边界，实际落点以响应 `resumedAtSec` / `actualRewindToSec` 为准；回溯成功后自动回到 `running`。
- 以上接口及 instruct/update-script 均支持可选 `userAgent`（优先于 HTTP `User-Agent`）。

### 6. 结束 Travel

[结束Travel](../../raw/_short/happyoyster-directing-end-travel-api-reference-5fe76226682ff253.md)：

- 省略 `failCode`：正常结束，`status=completed`，返回 `endedAt`、`durationSec`，进入产物处理。
- `failCode=TRAVEL_NO_STREAM_AUTO_END`：用于进房后超过 `noStreamAutoEndTimeoutSec` 仍无推流的场景，`status=failed`，**不生成回放产物**。传入其他值返回 `400000`。

### 7. 查询产物

[查询Travel产物](../../raw/_short/happyoyster-directing-query-travel-artifacts-api-2da27b6ffc227186.md)要求 Travel 为 `completed` 且原片可用（合成变体可仍在处理，看 `composeStatus`）。返回四路视频：

| 字段 | 内容 |
| --- | --- |
| `original` | 录制原片（含 `resolution`、`durationSec`） |
| `withWatermark` | 加水印版本 |
| `withInstruction` | 叠加指令字幕版本 |
| `withInstructionAndWatermark` | 指令+水印版本，**对外交付推荐** |

## 管理与查询接口

- **查询World详情**（[文档](../../raw/_short/happyoyster-directing-query-world-detail-api-ref-43291135e5d5652f.md)）：返回创建参数与剧本模式的 `scriptList`（synopsis、subjects、acts 等）。构建进度轮询请用 build-status 接口，不要用 detail。
- **查询World列表 / Travel列表**：分页参数 `page`（默认 1，≤0 按 1）、`pageSize`（默认 20，≤0 按 20，>100 按 100）；`status` 筛选未知值不生效。列表自动按 Directing 隔离，`items[].mode` 恒为 `2`。Travel 列表可按 `encryptedWorldId` 过滤，状态枚举：`init` / `pending` / `running` / `failed` / `completed`。
- **删除World**：幂等——同账号下 World 已不存在时返回 `code=0` 且 `deleted=false`（不报 `403001`）；跨账号、workspace 不匹配或非 Directing 资源返回 `403001`。本接口不接受 `userAgent` 字段。

> **注意**：World 列表接口的 `mode` 参数"可选"但语义特殊——无需传入，若传入且非 `2` 会返回 `400000`；而 Travel 列表接口**完全不支持** `mode` Query 参数。两者行为不一致，集成时勿混用。

## 常见错误码速查

| 错误码 | 场景 |
| --- | --- |
| `400000` | 参数非法：`mode≠2`、`content` 空/超 2000 字、非法 `failCode`、Directing 传入非法 `maxExperienceTimeSec` 档位等 |
| `401011` | `ticket` 已使用 |
| `403001` | 资源跨账号 / workspace 不匹配 / 非 Directing 资源 |
| `403003` | 管理类接口使用了临时 API Key |
| `403007` | 未购买 World 对应规格 |
| `403008` | 容量配置暂不可用 |

完整错误码参见 HappyOyster 错误码文档。

## 限制与注意事项汇总

1. **鉴权分层**：主 Key 留在服务端；客户端仅持有临时 Key 与一次性 ticket，切勿把主 Key 下发到端侧。
2. **ticket 单次有效**：30 分钟过期或用过即失效，需重新换取；换取不等于创建 Travel。
3. **状态前置严格**：rewind/resume 必须先确认 `paused`；pause 是异步确认，不要凭 pause 响应立即回溯。
4. **模式互斥**：`simple` 只能 instruct，`scriptlist` 只能 update-script，由进房响应的 `creationModel` 决定。
5. **剧本全量语义**：每次提交完整 45 turn，示例中的 2 条 act 仅演示结构，不可直接提交。
6. **幂等边界**：instruct 的 `clientRequestId` 只做计费去重；删除 World 幂等但区分 `deleted` 布尔值。
7. **无推流兜底**：进房后须在 `noStreamAutoEndTimeoutSec` 内建立推流，否则以 `TRAVEL_NO_STREAM_AUTO_END` 结束且无产物。

## 来源文档

- [HappyOyster Directing Open API参考](../../raw/model-api-reference/world-model-api-reference/happyoyster/happyoyster-directing-openapi-reference.md) · [官网](https://help.aliyun.com/zh/model-studio/happyoyster-directing-openapi-reference)
- [HappyOyster-Directing-查询World构建状态 API参考](../../raw/_short/happyoyster-directing-query-world-build-status-a-48bf75e27c43945d.md) · [官网](https://help.aliyun.com/zh/model-studio/happyoyster-directing-query-world-build-status-api-reference)
- [HappyOyster-Directing-获取体验凭证 API参考](../../raw/_short/happyoyster-directing-get-travel-credential-api--3e983dc0416050b9.md) · [官网](https://help.aliyun.com/zh/model-studio/happyoyster-directing-get-travel-credential-api-reference)
- [HappyOyster-Directing-客户端进入房间 API参考](../../raw/_short/happyoyster-directing-enter-travel-api-reference-094ec4d460aff9ef.md) · [官网](https://help.aliyun.com/zh/model-studio/happyoyster-directing-enter-travel-api-reference)
- [HappyOyster-Directing-查询Travel状态 API参考](../../raw/_short/happyoyster-directing-query-travel-status-api-re-d536083e25c2aee5.md) · [官网](https://help.aliyun.com/zh/model-studio/happyoyster-directing-query-travel-status-api-reference)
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
- [HappyOyster-Directing-创建World API参考](../../raw/_short/happyoyster-directing-create-world-api-reference-6f3bdbbb6537960b.md) · [官网](https://help.aliyun.com/zh/model-studio/happyoyster-directing-create-world-api-reference)


