# world model api reference happyoyster directing openapi reference

HappyOyster Directing（实时导演，`mode=2`）是百炼 World Model 系列中面向"可交互实时视频"的模型，应用标识为 `happyoyster-1.0-directing`。其 OpenAPI 分为两层：服务端用主 API Key 管理 World（创建、查询、删除）并换取一次性体验凭证，客户端凭 ticket 进房创建 Travel，再通过 RTC 拉流并用文本指令或全量剧本实时控制画面。本文汇总 16 个接口的调用地址、鉴权要求、关键参数与状态约束，完整字段定义见 [HappyOyster Directing Open API参考](../../raw/model-api-reference/world-model-api-reference/happyoyster/happyoyster-directing-openapi-reference.md)。

## 模型与能力范围

| 维度 | 取值 |
| --- | --- |
| 应用 ID | `happyoyster-1.0-directing` |
| `mode` | 恒为 `2`（服务端写入，无需传） |
| `creationModel` | `simple`（普通模式，默认）/ `scriptlist`（剧本模式） |
| 进房 `version` | 固定 `storyV2` |
| `aspectRatio` / `maxExperienceTimeSec` | 固定 `null`（Directing 不消费） |
| 分辨率 | 如 `720p`（创建时指定） |
| 地域 | 新加坡 `ap-southeast-1`、美国（弗吉尼亚）`us-east-1` |

两种子模式决定 Travel 可用的控制接口：

- `simple`：使用[发送过程指令](../../raw/_short/happyoyster-directing-instruct-travel-api-refere-2cd5aa6eabceb2c4.md)逐条下发自然语言指令。
- `scriptlist`：使用[剧本全量更新](../../raw/_short/happyoyster-directing-update-script-api-referenc-559783f11176cb54.md)提交完整 45 个 turn，全量替换 `acts`。

## 接口清单与鉴权

统一前缀：`https://{WorkspaceId}.{region}.maas.aliyuncs.com/api/v2/apps/happyoyster-1.0-directing/openapi/v1`，`{WorkspaceId}` 替换为真实 Workspace ID。

| 接口 | 方法 | 路径 | 鉴权 | 调用方 |
| --- | --- | --- | --- | --- |
| 创建 World | POST | `/worlds` | 仅主 Key | 服务端 |
| 查询 World 构建状态 | GET | `/worlds/build-status` | 主/临时 Key | 服务端或客户端 |
| 查询 World 详情 | GET | `/worlds/detail` | 仅主 Key | 服务端 |
| 查询 World 列表 | GET | `/worlds` | 仅主 Key | 服务端 |
| 删除 World | POST | `/worlds/delete` | 仅主 Key | 服务端 |
| 获取体验凭证 | POST | `/worlds/get-travel-credential` | 仅主 Key | 服务端 |
| 客户端进入房间 | POST | `/travels/enter-travel` | 主/临时 Key + ticket | 客户端 |
| 查询 Travel 状态 | GET | `/travels/status` | 主/临时 Key | 服务端或客户端 |
| 暂停 / 恢复 / 回溯 / 结束 | POST | `/travels/pause`、`/resume`、`/rewind`、`/end` | 主/临时 Key | 服务端或客户端 |
| 发送过程指令 | POST | `/travels/instruct` | 主/临时 Key | 服务端或客户端 |
| 剧本全量更新 | POST | `/travels/update-script` | 主/临时 Key | 服务端或客户端 |
| 查询 Travel 列表 | GET | `/travels` | 仅主 Key | 服务端 |
| 查询 Travel 产物 | GET | `/travels/artifacts` | 仅主 Key | 服务端 |

主 API Key 以 `sk-` 开头，临时 API Key 以 `st-` 开头；在"仅主 Key"接口上使用临时 Key 返回 `403003`。所有 POST 请求需带 `Content-Type: application/json`，鉴权头为 `Authorization: Bearer $DASHSCOPE_API_KEY`。

## 典型调用链

1. **创建 World**（服务端，主 Key）：`POST /worlds`，指定 `creationModel`、`prompt` 或 `scriptList`、`resolution` 等，立即返回 `encryptedWorldId`。详见[创建World API参考](../../raw/_short/happyoyster-directing-create-world-api-reference-6f3bdbbb6537960b.md)。
2. **轮询构建状态**：`GET /worlds/build-status?encryptedWorldId=...`，建议每 3–5 秒一次，直到 `status` 为 `ready` 或 `failed`；`ready` 时返回 `firstFrame`、`name`、`mode`。
3. **换取 ticket**（服务端，主 Key）：`POST /worlds/get-travel-credential`，返回 `ticket`（前缀 `tk_`）与 `expiresIn=1800`。此接口不创建 Travel。
4. **进房**（客户端）：`POST /travels/enter-travel`，body 仅传 `ticket`，返回 `encryptedTravelId`、`rtcConfig`（`channelId`/`appId`/`token`/`userId`）、`creationModel`、`version`、`noStreamAutoEndTimeoutSec`。Travel 在此刻创建。
5. **运行期控制**：每 2–5 秒轮询 `/travels/status`（可携带 `clientStreamStatus` 心跳）；按子模式调用 `instruct` 或 `update-script`；需要跳转时先 `pause` 再 `rewind`/`resume`。
6. **结束与取产物**：`POST /travels/end` → `status=completed`；随后 `GET /travels/artifacts` 获取回放视频。

```bash
# 步骤 3：服务端换取一次性 ticket
curl --location 'https://{WorkspaceId}.ap-southeast-1.maas.aliyuncs.com/api/v2/apps/happyoyster-1.0-directing/openapi/v1/worlds/get-travel-credential' \
  -H "Authorization: Bearer $DASHSCOPE_API_KEY" \
  -H 'Content-Type: application/json' \
  -d '{"encryptedWorldId": "enc_a1b2****"}'
```

## 关键参数

### 创建 World

- `async`（默认 `true`）：`true` 立即返回并自行轮询；`false` 时服务端每 3 秒轮询、最长等待 120 秒。
- `creationModel`：`simple`（默认）或 `scriptlist`。
- `prompt`：普通模式的自然语言描述；`inputImages[].url` / `referenceType` 可附参考图。
- `resolution`、`eventStyle`、`layout`、`narrative`：画面与叙事风格控制。
- 不要传 `mode`；传入非 `2` 返回 `400000`。

> **注意**：`async=false` 并不保证同步拿到 `ready`。超过 120 秒会降级为异步，响应仍为 `generating`，客户端必须继续轮询构建状态，不能把同步模式当作"阻塞直到完成"使用。

### 体验凭证与进房

- `ticket`：有效期 1800 秒（30 分钟），**只能成功使用一次**，重复使用返回 `401011`；只应下发给准备立即进房的客户端，不要持久化。
- 未购买对应规格返回 `403007`，容量配置暂不可用返回 `403008`。
- 进房响应中的 `noStreamAutoEndTimeoutSec`（示例为 30）是无推流自动结束的判定窗口。

> **注意**：`maxExperienceTimeSec` 仅 Adventure 生效，Directing 进房不消费该字段，请勿传入；传入非法档位会在模型分流前返回 `400000`，成功响应中该字段恒为 `null`。

### Travel 状态查询

- `encryptedTravelId`（必选）。
- `clientStreamStatus`（可选，大小写不敏感）：`DISCONNECTED` / `CONNECTING` / `CONNECTED` / `PLAYING` / `BUFFERING` / `PAUSED` / `RECONNECTING`，无法识别的值被忽略。
- `clientStreamStatusTimeMs`（可选）：与上者配套的毫秒时间戳。
- 响应含 `status`、`rtcStatus`、`userInstructions`（含 `relativeStartTimeMs`、`status=executed` 等）、`chapters`（`actRange`、`startTime`/`endTime`、`chapterImage`）。

Travel 状态取值：`init`、`pending`、`running`、`paused`、`failed`、`completed`。

### 暂停 / 恢复 / 回溯

- `pause` 要求当前为 `running`，返回 `status=paused`；`resume` 要求已确认 `paused`，返回 `running`；已结束或失败的 Travel 不能恢复。
- `rewind` 要求先 `paused`，`rewindToSec >= 0`，服务端按 `Math.round(rewindToSec / 4) × 4` 对齐到 4 秒边界，实际落点以响应的 `resumedAtSec` / `actualRewindToSec` 为准，回溯后状态直接为 `running`。
- 三者均要求进房 `version=storyV2`，可选 `userAgent`（非空字符串，优先于 HTTP `User-Agent`）。

> **注意**：`pause` 的服务端状态确认是**异步**的，接口返回 `paused` 不代表已完全落定。紧接着调用 `rewind` 或 `resume` 前，应轮询 `/travels/status` 直到状态确为 `paused`，否则可能因前置状态不满足而失败。

### 过程指令（simple）

- `content`：非空，最长 2000 字，超限或为空返回 `400000`。
- `clientRequestId`：可选幂等键，推荐 `[A-Za-z0-9_-]{1,32}`；缺省或格式非法不报错，服务端回退网关 `request_id`，再不可用则用随机键。
- 响应 `accepted=true` 表示已接受并进入处理流程。

> **注意**：`clientRequestId` **只用于计费去重，不保证指令本身只执行一次**。重试逻辑不能依赖它实现"恰好一次"的画面效果，需结合 `/travels/status` 中的 `userInstructions` 判断实际执行情况。

### 剧本全量更新（scriptlist）

- Travel 状态需为 `running` 或 `pending`。
- `scriptList.acts` 必须**恰好 45 条**，`turn` 覆盖 1–45、连续且不重复。
- 单条 `content` 非空且 ≤ 2000 字，全部 `content` 合计 ≤ 100000 字。
- `cameraType`（默认 `Static`）、`shotSize`（`Wide`/`Medium`/`Close-up`，默认 `Medium`）、`cut`（默认 `long-take`）。
- 全量替换，不支持增量提交；`scriptList` 中除 `acts` 外的 `subjects`、`synopsis`、`scene`、`style`、`speed`、`language`、`setting`、`soundtrack`、`prologue`、`videoTags` 均被忽略，沿用创建 World 时的值。

### 结束与产物

- `failCode` 可选，当前仅支持 `TRAVEL_NO_STREAM_AUTO_END`（进房后超过 `noStreamAutoEndTimeoutSec` 仍无推流），此路径 `status=failed` 且**不生成回放产物**；传入其他值返回 `400000`。省略则按正常结束，`status=completed`，返回 `endedAt`、`durationSec`。
- 产物查询要求 `status=completed` 且原片可用，返回 `composeStatus` 与四路视频：`original`、`withWatermark`、`withInstruction`、`withInstructionAndWatermark`，每路含 `url`、`status`、`resolution`、`durationSec`。对外交付推荐 `withInstructionAndWatermark`。详见[查询Travel产物 API参考](../../raw/_short/happyoyster-directing-query-travel-artifacts-api-2da27b6ffc227186.md)。

### 列表与删除

- 列表分页：`page` 默认 1（`<=0` 按 1），`pageSize` 默认 20（`<=0` 按 20，`>100` 按 100）；响应含 `pagination.total` / `hasMore`。
- World 列表可按 `status`（`generating`/`ready`/`failed`）筛选；Travel 列表可按 `status` 与 `encryptedWorldId` 筛选。未知 `status` 值不生效（不筛选）。
- 删除 World 幂等：同账号下已不存在时返回 `code=0`、`deleted=false`；跨账号、workspace 不匹配或非 Directing 资源返回 `403001`。删除接口不接受 `userAgent` 字段。

> **注意**：列表接口已按 Directing 模型隔离，`items[].mode` 恒为 `2`。World 列表的 `mode` 无需传入，传入非 `2` 会返回 `400000`；Travel 列表**不支持** `mode` Query 参数。旧示例中显式带 `mode=2` 的写法应移除。

## 限制与注意事项

- **构建进度只用 build-status**：`/worlds/detail` 返回创建参数与 `scriptList` 快照，属于"仅主 Key"的服务端接口；轮询进度必须用 `/worlds/build-status`（可用临时 Key、可由客户端直接调用）。
- **World 必须 ready** 才能换取 ticket 并进房；`generating` / `failed` 状态下换券会失败。
- **模型隔离**：所有接口只作用于 Directing 资源，不会返回或操作 Acting / Adventure 的 World 与 Travel。
- **响应约定**：`code=0` 为成功，非 0 为错误码；成功时 `message=null`，失败时 `data=null`。常见错误码：`400000` 参数非法、`401011` ticket 已使用、`403001` 资源不可访问、`403003` 临时 Key 用于主 Key 接口、`403007` 未购买规格、`403008` 容量不可用。
- **轮询节奏**：World 构建 3–5 秒，Travel 状态 2–5 秒；避免高频轮询。
- **凭证安全**：主 API Key 只留在服务端；客户端仅持有临时 Key 与一次性 ticket，ticket 过期或用过后需重新换取。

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
- [HappyOyster-Directing-查询World列表 API参考](../../raw/_short/happyoyster-directing-query-world-list-api-refer-77a7187e20e73d36.md) · [官网](https://help.aliyun.com/zh/model-studio/happyoyster-directing-query-world-list-api-reference)
- [HappyOyster-Directing-删除World API参考](../../raw/_short/happyoyster-directing-delete-world-api-reference-3e47ecd2da7486dd.md) · [官网](https://help.aliyun.com/zh/model-studio/happyoyster-directing-delete-world-api-reference)
- [HappyOyster-Directing-查询Travel列表 API参考](../../raw/_short/happyoyster-directing-query-travel-list-api-refe-d243ea07e641f43d.md) · [官网](https://help.aliyun.com/zh/model-studio/happyoyster-directing-query-travel-list-api-reference)
- [HappyOyster-Directing-创建World API参考](../../raw/_short/happyoyster-directing-create-world-api-reference-6f3bdbbb6537960b.md) · [官网](https://help.aliyun.com/zh/model-studio/happyoyster-directing-create-world-api-reference)
- [HappyOyster-Directing-查询Travel产物 API参考](../../raw/_short/happyoyster-directing-query-travel-artifacts-api-2da27b6ffc227186.md) · [官网](https://help.aliyun.com/zh/model-studio/happyoyster-directing-query-travel-artifacts-api-reference)
- [HappyOyster-Directing-查询World详情 API参考](../../raw/_short/happyoyster-directing-query-world-detail-api-ref-43291135e5d5652f.md) · [官网](https://help.aliyun.com/zh/model-studio/happyoyster-directing-query-world-detail-api-reference)


