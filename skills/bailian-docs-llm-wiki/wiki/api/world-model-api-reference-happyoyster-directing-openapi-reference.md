# world model api reference happyoyster directing openapi reference

HappyOyster Directing（实时导演）是 World Model 系列中以 `mode=2` 标识的模型，应用标识为 `happyoyster-1.0-directing`。它通过一组 OpenAPI 完成 World（世界）的异步构建、Travel（体验会话）的进房与实时控制，以及结束后回放产物的获取。本文汇总各接口的调用地址、鉴权要求、关键参数与状态机约束，便于服务端与客户端集成。

## 支持的模型与接口能力

Directing 只支持两种创建子模式，二者决定 Travel 运行期可用的控制接口：

| creationModel | 说明 | 运行期控制接口 |
| --- | --- | --- |
| `simple`（默认） | 普通模式，自然语言 `prompt`（可附参考图） | 发送过程指令 `instruct` |
| `scriptlist` | 剧本模式，结构化 `scriptList.acts` | 剧本全量更新 `update-script` |

接口全集见 [HappyOyster Directing Open API参考](../../raw/model-api-reference/world-model-api-reference/happyoyster/happyoyster-directing-openapi-reference.md)，按职责分为四类：

- **World 管理（服务端）**：创建 World、查询 World 构建状态、查询 World 详情、查询 World 列表、删除 World。
- **进房凭证与进房**：获取体验凭证（服务端换 `ticket`）、客户端进入房间（创建 Travel）。
- **Travel 运行控制**：查询 Travel 状态、暂停、恢复、回溯、发送过程指令、剧本全量更新、结束 Travel。
- **会话查询与产物（服务端）**：查询 Travel 列表、查询 Travel 产物。

## 调用地址与鉴权

所有接口共用同一 Base Path，仅 HTTP 方法与末段路径不同：

```
https://{WorkspaceId}.ap-southeast-1.maas.aliyuncs.com/api/v2/apps/happyoyster-1.0-directing/openapi/v1/...   # 新加坡
https://{WorkspaceId}.us-east-1.maas.aliyuncs.com/api/v2/apps/happyoyster-1.0-directing/openapi/v1/...        # 美国（弗吉尼亚）
```

`{WorkspaceId}` 需替换为真实 Workspace ID；请求头统一为 `Authorization: Bearer $DASHSCOPE_API_KEY`，POST 请求需 `Content-Type: application/json`。

鉴权分两档，**不可混用**：

| 鉴权档位 | 接口 |
| --- | --- |
| 仅主 API Key（`sk-`），临时 Key（`st-`）返回 `403003` | 创建 World、查询 World 详情/列表、删除 World、获取体验凭证、查询 Travel 列表、查询 Travel 产物 |
| 主 Key 或临时 Key 均可 | 查询 World 构建状态、进入房间、查询 Travel 状态、暂停/恢复/回溯、发送过程指令、剧本全量更新、结束 Travel |

> **注意**：管理类接口（详情、列表、删除、产物）必须放在服务端用主 API Key 调用；客户端只能持有临时 Key 或 `ticket`。把主 API Key 下发到客户端会直接暴露账号级权限。

## 关键参数

### 创建 World

参见 [HappyOyster-Directing-创建World API参考](../../raw/_short/happyoyster-directing-create-world-api-reference-6f3bdbbb6537960b.md)（`POST /worlds`）：

- `async`（boolean，默认 `true`）：`true` 立即返回 `encryptedWorldId`，由客户端轮询构建状态；`false` 时服务端每 3 秒轮询、最长等待 120 秒，超时降级为异步（仍返回 `generating`）。
- `creationModel`：`simple` / `scriptlist`。
- `prompt`、`inputImages[].url` + `referenceType`、`resolution`（如 `720p`）、`eventStyle`、`layout`、`narrative`：普通模式常用字段。
- `mode` **无需传入**，服务端按 `2` 写入；传入非 `2` 返回 `400000`。
- 进房版本固定 `storyV2`；`aspectRatio`、`maxExperienceTimeSec` 固定为 `null`。

### 凭证与进房

- 获取体验凭证（`POST /worlds/get-travel-credential`）：入参仅 `encryptedWorldId`，返回 `ticket`（`tk_` 前缀）与 `expiresIn=1800`。**不创建 Travel**。详见 [HappyOyster-Directing-获取体验凭证 API参考](../../raw/_short/happyoyster-directing-get-travel-credential-api--3e983dc0416050b9.md)。
- 进入房间（`POST /travels/enter-travel`）：入参仅 `ticket`；返回 `encryptedTravelId`、`encryptedWorldId`、`mode=2`、`creationModel`、`firstFrame`、`rtcConfig`（`channelId`/`appId`/`token`/`userId`）、`version=storyV2`、`noStreamAutoEndTimeoutSec=30`。同一 `ticket` 重复使用返回 `401011`。

> **注意**：`maxExperienceTimeSec` 仅 Adventure 模型生效，Directing 进房**请勿传入**；传入非法档位会在模型分流前返回 `400000`，成功响应中该字段恒为 `null`。

### 运行期控制

| 接口 | 路径 | 关键参数与约束 |
| --- | --- | --- |
| 查询 Travel 状态 | `GET /travels/status` | `encryptedTravelId`；可选 `clientStreamStatus`（`DISCONNECTED`/`CONNECTING`/`CONNECTED`/`PLAYING`/`BUFFERING`/`PAUSED`/`RECONNECTING`，大小写不敏感）+ `clientStreamStatusTimeMs` |
| 暂停 | `POST /travels/pause` | 需当前 `running`；返回 `paused` |
| 恢复 | `POST /travels/resume` | 需已确认 `paused`；返回 `running` |
| 回溯 | `POST /travels/rewind` | 需 `paused`；`rewindToSec ≥ 0`，服务端按 `Math.round(rewindToSec/4)×4` 对齐 4 秒边界，实际落点看 `resumedAtSec`/`actualRewindToSec` |
| 发送过程指令 | `POST /travels/instruct` | 仅 `simple`；`content` 非空且 ≤ 2000 字；可选 `clientRequestId` |
| 剧本全量更新 | `POST /travels/update-script` | 仅 `scriptlist`，状态 `running`/`pending`；`scriptList.acts` 恰好 45 条 |
| 结束 | `POST /travels/end` | 可选 `failCode`，当前仅支持 `TRAVEL_NO_STREAM_AUTO_END` |

上述控制类接口均支持可选 `userAgent`（非空字符串，优先于 HTTP `User-Agent`）；删除 World 接口**不接受** `userAgent`。

剧本更新的详细约束见 [HappyOyster-Directing-剧本全量更新 API参考](../../raw/_short/happyoyster-directing-update-script-api-referenc-559783f11176cb54.md)：

- `turn` 必须覆盖 1–45，连续且不重复；单条 `content` ≤ 2000 字，全部 `content` 合计 ≤ 100000 字。
- `cameraType` 默认 `Static`；`shotSize` 可选 `Wide`/`Medium`/`Close-up`，默认 `Medium`；`cut` 默认 `long-take`。
- 全量替换语义，不支持增量提交；`scriptList` 中除 `acts` 外的 `subjects`、`synopsis`、`scene`、`style`、`speed`、`language`、`setting`、`soundtrack`、`prologue`、`videoTags` 一律被忽略，沿用创建 World 时的值。

> **注意**：文档中的 `update-script` 示例只给出 turn 1、2 用于展示结构，**不可直接复制提交**，实际请求必须补齐 45 条。

## 使用方式（典型调用链）

1. **服务端创建 World**：`POST /worlds`（`async=true`），拿到 `encryptedWorldId`。
2. **轮询构建状态**：`GET /worlds/build-status?encryptedWorldId=...`，建议每 3–5 秒一次，直到 `status` 为 `ready` 或 `failed`；`ready` 时返回 `firstFrame`、`name`、`mode=2`。见 [HappyOyster-Directing-查询World构建状态 API参考](../../raw/_short/happyoyster-directing-query-world-build-status-a-48bf75e27c43945d.md)。
3. **服务端换凭证**：World `ready` 后 `POST /worlds/get-travel-credential`，把 `ticket` 下发给准备立即进房的客户端。
4. **客户端进房**：`POST /travels/enter-travel`，用返回的 `rtcConfig` 加入 RTC 频道拉流，保存 `encryptedTravelId`。
5. **运行期**：每 2–5 秒 `GET /travels/status`（可携带客户端拉流心跳）；按 `creationModel` 选择 `instruct` 或 `update-script`；需要跳转时先 `pause` → 轮询确认 `paused` → `rewind` 或 `resume`。
6. **结束与产物**：`POST /travels/end` → 状态 `completed` → 服务端 `GET /travels/artifacts?encryptedTravelId=...` 获取回放。

最小示例（创建 + 轮询）：

```bash
curl -X POST 'https://{WorkspaceId}.ap-southeast-1.maas.aliyuncs.com/api/v2/apps/happyoyster-1.0-directing/openapi/v1/worlds' \
  -H "Authorization: Bearer $DASHSCOPE_API_KEY" -H 'Content-Type: application/json' \
  -d '{"async":true,"creationModel":"simple","eventStyle":"normal","prompt":"...","resolution":"720p"}'

curl 'https://{WorkspaceId}.ap-southeast-1.maas.aliyuncs.com/api/v2/apps/happyoyster-1.0-directing/openapi/v1/worlds/build-status?encryptedWorldId={encryptedWorldId}' \
  -H "Authorization: Bearer $DASHSCOPE_API_KEY"
```

### 产物结构

`GET /travels/artifacts` 返回 `composeStatus` 与四路视频：`original`（录制原片）、`withWatermark`、`withInstruction`、`withInstructionAndWatermark`，每路含 `url`/`status`/`resolution`/`durationSec`。**原片可用是返回产物响应的前提**，合成版本可能仍在处理中；对外交付推荐 `withInstructionAndWatermark`。详见 [HappyOyster-Directing-查询Travel产物 API参考](../../raw/_short/happyoyster-directing-query-travel-artifacts-api-2da27b6ffc227186.md)。

## 限制与注意事项

**状态机**

- World：`generating` → `ready` / `failed`；只有 `ready` 才能换凭证与进房。
- Travel：`init` / `pending` / `running` / `paused` / `completed` / `failed`；已结束或失败的 Travel 不能恢复。
- `pause` 的服务端状态确认是**异步**的，接口返回 `paused` 不代表已生效；紧接 `rewind`/`resume` 前必须轮询状态确认为 `paused`，`running` 状态下不能直接回溯。

> **注意**：[HappyOyster-Directing-查询Travel列表 API参考](../../raw/_short/happyoyster-directing-query-travel-list-api-refe-d243ea07e641f43d.md) 的 `status` 可选值只列出 `init`/`pending`/`running`/`failed`/`completed`，未包含暂停/恢复接口使用的 `paused`。按列表筛选暂停中的 Travel 时请以 `GET /travels/status` 的实际返回为准。

**幂等与计费**

- `instruct` 的 `clientRequestId` 推荐 `[A-Za-z0-9_-]{1,32}`；缺省或格式非法**不会报参数错误**，服务端回退使用网关 `request_id`，仍不可用时使用随机键。该字段**只用于计费去重，不保证指令只执行一次**，重试需自行评估画面重复风险。
- `ticket` 有效期 1800 秒且只能成功使用一次，过期或已用需重新换取，不应持久化为长期凭证。
- 删除 World 幂等：同账号下资源已不存在时返回 `code=0`、`deleted=false`（不是 `403001`）；ID 可解析但跨账号、workspace 不匹配或非 Directing World 时返回 `403001`。

**分页与过滤**

- World/Travel 列表：`page` 默认 1（`≤0` 按 1），`pageSize` 默认 20（`≤0` 按 20，`>100` 按 100）；`status` 传未知值不筛选。
- 列表已按 Directing 模型隔离，不会返回 Acting / Adventure 资源。World 列表的 `mode` 无需传入，传非 `2` 返回 `400000`；Travel 列表**不支持** `mode` Query 参数，可用 `encryptedWorldId` 过滤。

**结束语义**

- 省略 `failCode` 为正常结束：`completed` + `endedAt` + `durationSec`，进入产物处理。
- `failCode=TRAVEL_NO_STREAM_AUTO_END` 用于进房后超过 `noStreamAutoEndTimeoutSec`（30 秒）仍无推流的场景，结果为 `failed` 且**不生成回放产物**；传入其他值返回 `400000`。

**常见错误码**

| 错误码 | 触发场景 |
| --- | --- |
| `400000` | 参数非法：`mode` 非 2、`content` 为空或超 2000 字、非法 `maxExperienceTimeSec`、未支持的 `failCode` 等 |
| `401011` | `ticket` 已被使用 |
| `403001` | 跨账号 / workspace 不匹配 / 资源不属于 Directing |
| `403003` | 用临时 API Key 调用仅支持主 Key 的接口 |
| `403007` / `403008` | 未购买该 World 对应规格 / 容量配置暂不可用 |

完整错误处理参见 HappyOyster 错误码文档。

## 来源文档

- [HappyOyster Directing Open API参考](../../raw/model-api-reference/world-model-api-reference/happyoyster/happyoyster-directing-openapi-reference.md) · [官网](https://help.aliyun.com/zh/model-studio/happyoyster-directing-openapi-reference)
- [HappyOyster-Directing-创建World API参考](../../raw/_short/happyoyster-directing-create-world-api-reference-6f3bdbbb6537960b.md) · [官网](https://help.aliyun.com/zh/model-studio/happyoyster-directing-create-world-api-reference)
- [HappyOyster-Directing-查询World构建状态 API参考](../../raw/_short/happyoyster-directing-query-world-build-status-a-48bf75e27c43945d.md) · [官网](https://help.aliyun.com/zh/model-studio/happyoyster-directing-query-world-build-status-api-reference)
- [HappyOyster-Directing-客户端进入房间 API参考](../../raw/_short/happyoyster-directing-enter-travel-api-reference-094ec4d460aff9ef.md) · [官网](https://help.aliyun.com/zh/model-studio/happyoyster-directing-enter-travel-api-reference)
- [HappyOyster-Directing-查询Travel状态 API参考](../../raw/_short/happyoyster-directing-query-travel-status-api-re-d536083e25c2aee5.md) · [官网](https://help.aliyun.com/zh/model-studio/happyoyster-directing-query-travel-status-api-reference)
- [HappyOyster-Directing-回溯Travel API参考](../../raw/_short/happyoyster-directing-rewind-travel-api-referenc-869fcb622ca2907a.md) · [官网](https://help.aliyun.com/zh/model-studio/happyoyster-directing-rewind-travel-api-reference)
- [HappyOyster-Directing-暂停Travel API参考](../../raw/_short/happyoyster-directing-pause-travel-api-reference-21bb582a9c4e8b95.md) · [官网](https://help.aliyun.com/zh/model-studio/happyoyster-directing-pause-travel-api-reference)
- [HappyOyster-Directing-恢复Travel API参考](../../raw/_short/happyoyster-directing-resume-travel-api-referenc-594ac8725680fe8b.md) · [官网](https://help.aliyun.com/zh/model-studio/happyoyster-directing-resume-travel-api-reference)
- [HappyOyster-Directing-发送过程指令 API参考](../../raw/_short/happyoyster-directing-instruct-travel-api-refere-2cd5aa6eabceb2c4.md) · [官网](https://help.aliyun.com/zh/model-studio/happyoyster-directing-instruct-travel-api-reference)
- [HappyOyster-Directing-剧本全量更新 API参考](../../raw/_short/happyoyster-directing-update-script-api-referenc-559783f11176cb54.md) · [官网](https://help.aliyun.com/zh/model-studio/happyoyster-directing-update-script-api-reference)
- [HappyOyster-Directing-查询World详情 API参考](../../raw/_short/happyoyster-directing-query-world-detail-api-ref-43291135e5d5652f.md) · [官网](https://help.aliyun.com/zh/model-studio/happyoyster-directing-query-world-detail-api-reference)
- [HappyOyster-Directing-查询World列表 API参考](../../raw/_short/happyoyster-directing-query-world-list-api-refer-77a7187e20e73d36.md) · [官网](https://help.aliyun.com/zh/model-studio/happyoyster-directing-query-world-list-api-reference)
- [HappyOyster-Directing-删除World API参考](../../raw/_short/happyoyster-directing-delete-world-api-reference-3e47ecd2da7486dd.md) · [官网](https://help.aliyun.com/zh/model-studio/happyoyster-directing-delete-world-api-reference)
- [HappyOyster-Directing-查询Travel列表 API参考](../../raw/_short/happyoyster-directing-query-travel-list-api-refe-d243ea07e641f43d.md) · [官网](https://help.aliyun.com/zh/model-studio/happyoyster-directing-query-travel-list-api-reference)
- [HappyOyster-Directing-查询Travel产物 API参考](../../raw/_short/happyoyster-directing-query-travel-artifacts-api-2da27b6ffc227186.md) · [官网](https://help.aliyun.com/zh/model-studio/happyoyster-directing-query-travel-artifacts-api-reference)
- [HappyOyster-Directing-获取体验凭证 API参考](../../raw/_short/happyoyster-directing-get-travel-credential-api--3e983dc0416050b9.md) · [官网](https://help.aliyun.com/zh/model-studio/happyoyster-directing-get-travel-credential-api-reference)
- [HappyOyster-Directing-结束Travel API参考](../../raw/_short/happyoyster-directing-end-travel-api-reference-5fe76226682ff253.md) · [官网](https://help.aliyun.com/zh/model-studio/happyoyster-directing-end-travel-api-reference)


