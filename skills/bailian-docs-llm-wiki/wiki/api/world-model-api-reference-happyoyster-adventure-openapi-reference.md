# world model api reference happyoyster adventure openapi reference

HappyOyster Adventure 是百炼 World Model 中的「世界探索」模型（`mode=1`、`creationModel=simple`、`uploadMode=first_frame`、进房版本 `wanderV2`），通过自然语言 Prompt + 必填首帧图异步构建 World，再由客户端凭一次性 `ticket` 进房、经 RTC 拉流实时探索。本页汇总 Adventure OpenAPI 的接口清单、鉴权分级、关键参数与调用流程，便于服务端与客户端分工集成。完整接口目录见 [HappyOyster Adventure Open API参考](../../raw/model-api-reference/world-model-api-reference/happyoyster/happyoyster-adventure-openapi-reference.md)。

## 支持的模型与接口能力

Adventure 专属入口的应用标识固定为 `happyoyster-1.0-adventure`，所有资源按模型隔离：列表接口不会返回 Directing / Acting 的 World 或 Travel。

统一 Base URL（三地域同构，`{WorkspaceId}` 替换为真实 Workspace ID）：

```
https://{WorkspaceId}.cn-beijing.maas.aliyuncs.com/api/v2/apps/happyoyster-1.0-adventure/openapi/v1
https://{WorkspaceId}.ap-southeast-1.maas.aliyuncs.com/api/v2/apps/happyoyster-1.0-adventure/openapi/v1
https://{WorkspaceId}.us-east-1.maas.aliyuncs.com/api/v2/apps/happyoyster-1.0-adventure/openapi/v1
```

| 接口 | 方法与路径 | 鉴权 | 典型调用方 |
| --- | --- | --- | --- |
| 创建 World | `POST /worlds` | 仅主 API Key | 服务端 |
| 查询 World 构建状态 | `GET /worlds/build-status` | 主 / 临时 Key | 服务端或客户端 |
| 获取体验凭证 | `POST /worlds/get-travel-credential` | 仅主 API Key | 服务端 |
| 客户端进入房间 | `POST /travels/enter-travel` | 主 / 临时 Key + `ticket` | 客户端 |
| 查询 Travel 状态 | `GET /travels/status` | 主 / 临时 Key | 服务端或客户端 |
| 结束 Travel | `POST /travels/end` | 主 / 临时 Key | 服务端或客户端 |
| 查询 World 详情 | `GET /worlds/detail` | 仅主 API Key | 服务端 |
| 查询 World 列表 | `GET /worlds` | 仅主 API Key | 服务端 |
| 删除 World | `POST /worlds/delete` | 仅主 API Key | 服务端 |
| 查询 Travel 列表 | `GET /travels` | 仅主 API Key | 服务端 |
| 查询 Travel 产物 | `GET /travels/artifacts` | 仅主 API Key | 服务端 |

主 API Key 以 `sk-` 开头，临时 API Key 以 `st-` 开头；在仅支持主 Key 的接口上使用临时 Key 返回 `403003`。

## 关键参数

### 创建 World

详见 [HappyOyster-Adventure-创建World API参考](../../raw/_short/happyoyster-adventure-create-world-api-reference-b764ec539142394b.md)。

| 参数 | 类型 | 必选 | 说明 |
| --- | --- | --- | --- |
| `perspective` | string | 是 | `first_person` / `third_person`，缺失返回 `400000` |
| `prompt` | string | 是 | 中英文均可，非空且 ≤ 2000 字符 |
| `firstFrameImage` | object | 是 | `url` 与 `base64` 二选一且互斥；`referenceType` 默认 `default` |
| `async` | boolean | 否 | 默认 `true`；`false` 时服务端每 3s 轮询、最长 120s |
| `refWorldId` | string | 否 | 基于同主账号的 Adventure World 衍生，跨账号/跨模型返回 `403001` |
| `creationModel` / `uploadMode` | string | 否 | 仅支持 `simple` / `first_frame` |

首帧图约束：JPG / JPEG / PNG / WebP，单张严格小于 6 MB，必须横屏且宽/高在 1.5–2.0 之间（画面比例跟随该图）。内容安全或版权/IP 校验不通过返回 `403004` / `403005`。

> **注意**：`url` 形式的图片在异步转存后才校验真实格式、大小与宽高比，因此接口可能先返回 `generating`，随后 World 因校验失败进入 `failed`；`base64` 形式在创建入口即同步校验。对确定性要求高的场景优先用 `base64`。

> **注意**：不要传 `mode`。服务端按 `1` 写入，传入非 `1` 返回 `400000`；`async=false` 超时后会降级为异步（仍返回 `generating`），客户端必须保留自行轮询的分支。

### 进房与体验时长

`POST /travels/enter-travel` 请求体：

- `ticket`（必选）：一次性凭证，重复使用返回 `401011`。
- `maxExperienceTimeSec`（可选）：JSON 整数，默认 `60`，仅接受 `60` / `90` / `120`；字符串 `"60"` 或其他档位返回 `400000`。达到该时长服务端自动结束 Travel。

响应关键字段：`encryptedTravelId`、`rtcConfig`（`channelId` / `appId` / `token` / `userId`，`userId` 固定 `user_1`）、`version=wanderV2`、`firstFrame`、`noStreamAutoEndTimeoutSec`（默认 30）、`maxExperienceTimeSec`。参数语义与示例见 [HappyOyster-Adventure-客户端进入房间 API参考](../../raw/_short/happyoyster-adventure-enter-travel-api-reference-3eb107188008bbaf.md)。

> **注意**：`playUrl` 与 `aspectRatio` 在 Adventure 中固定为 `null`，不要据此渲染播放器；画幅跟随首帧图比例。`rtcConfig` 为 `null` 表示暂无可用推流频道，客户端不得开始播放。

### 状态与轮询

- World 构建状态：`generating` / `ready` / `failed`，建议每 3–5 秒轮询 `GET /worlds/build-status?encryptedWorldId=...`，仅 `ready` 可换凭证与进房，详见 [HappyOyster-Adventure-查询World构建状态 API参考](../../raw/_short/happyoyster-adventure-query-world-build-status-a-4830e59b84023226.md)。
- Travel 生命周期：`init` / `pending` / `running` / `failed` / `completed`，建议每 2–5 秒轮询 `GET /travels/status`；`running` 时可通过 SDK `sendCommand` 实时操控。
- 查询 Travel 状态可顺带上报心跳：`clientStreamStatus`（`DISCONNECTED` / `CONNECTING` / `CONNECTED` / `PLAYING` / `BUFFERING` / `PAUSED` / `RECONNECTING`，大小写不敏感，无法识别的值被忽略）与配套的 `clientStreamStatusTimeMs`（毫秒时间戳）。响应中的 `rtcStatus` 是**服务端推流状态**，与客户端上报值含义不同。
- 响应还包含当前世界动作池 `characterActions`（如 `dash` / `jump` / `crouch` / `attack`）与 `environmentActions`（如 `ride_motorcycle` / `enter_exit_car`）。

> **注意**：Adventure 没有 `paused` 状态，`clientStreamStatus=PAUSED` 仅表示客户端暂停播放，不要围绕暂停/恢复构建状态机。Adventure 不支持 HTTP `instruct`，`userInstructions` 通常为 `null` 或 `[]`，应忽略；`chapters` 等字段同理。参见 [HappyOyster-Adventure-查询Travel状态 API参考](../../raw/_short/happyoyster-adventure-query-travel-status-api-re-c8c769da81dc5895.md)。

### 分页与筛选

`GET /worlds` 与 `GET /travels` 共用分页规则：`page` 默认 1（≤0 按 1），`pageSize` 默认 20（≤0 按 20，>100 按 100）；`status` 传未知值不报错、按不筛选处理。Travel 列表额外支持 `encryptedWorldId` 过滤，且**不支持** `mode` Query 参数；World 列表若传 `mode` 且非 `1` 返回 `400000`。翻页请以响应中的 `pagination.pageSize` 与 `hasMore`（`page × pageSize < total`）为准，不要假设请求值被原样采用。

## 使用方式

推荐的端到端流程（服务端持有主 Key，客户端只拿短时效凭证）：

1. **服务端创建 World**：`POST /worlds`，`async=true`，拿到 `encryptedWorldId`。
2. **轮询构建**：`GET /worlds/build-status` 直到 `ready`（或 `failed` 终止）。
3. **服务端换凭证**：`POST /worlds/get-travel-credential`，得到 `ticket`（前缀 `tk_`，`expiresIn=1800`）。该接口只校验归属/状态/规格，**不创建 Travel**。
4. **客户端进房**：`POST /travels/enter-travel` 携带 `ticket` 与 `maxExperienceTimeSec`，Travel 在此刻创建，返回 `encryptedTravelId` 与 `rtcConfig`。
5. **拉流与操控**：按 `rtcConfig` 入会，按 `version=wanderV2` 通过 SDK `sendCommand` 发送控制数据；同时轮询 `GET /travels/status` 并上报 `clientStreamStatus`。
6. **结束**：`POST /travels/end`（可选 `userAgent`，优先于 HTTP `User-Agent`）。正常结束进入 `completed` 并返回 `durationSec`。
7. **取产物**：`GET /travels/artifacts?encryptedTravelId=...`，返回 `original`、`withWatermark`、`withInstruction`、`withInstructionAndWatermark` 四路视频及 `composeStatus`（`processing` / `ready`）。对外交付推荐 `withInstructionAndWatermark`。

最小示例（创建 + 轮询）：

```bash
curl --location 'https://{WorkspaceId}.cn-beijing.maas.aliyuncs.com/api/v2/apps/happyoyster-1.0-adventure/openapi/v1/worlds' \
  -H "Authorization: Bearer $DASHSCOPE_API_KEY" \
  -H 'Content-Type: application/json' \
  -d '{
    "async": true,
    "perspective": "third_person",
    "prompt": "第三人称跟拍：骑手驾驶雪地摩托驶向雪山与针叶林",
    "firstFrameImage": { "url": "https://example.com/first-frame.png" }
  }'

curl --location 'https://{WorkspaceId}.cn-beijing.maas.aliyuncs.com/api/v2/apps/happyoyster-1.0-adventure/openapi/v1/worlds/build-status?encryptedWorldId={encryptedWorldId}' \
  -H "Authorization: Bearer $DASHSCOPE_API_KEY"
```

无推流兜底：进房后若在 `noStreamAutoEndTimeoutSec` 内 `rtcStatus` 仍未进入推流态，调用结束接口并传 `failCode=TRAVEL_NO_STREAM_AUTO_END`（当前唯一受支持值，其他值返回 `400000`），此时 Travel 进入 `failed`。

```bash
curl --location '.../openapi/v1/travels/end' \
  -H "Authorization: Bearer $DASHSCOPE_API_KEY" \
  -H 'Content-Type: application/json' \
  -d '{"encryptedTravelId":"{encryptedTravelId}","failCode":"TRAVEL_NO_STREAM_AUTO_END","userAgent":"HappyOyster-Web/0.1.0"}'
```

## 限制和注意事项

- **凭证时效**：`ticket` 有效期 30 分钟且只能成功使用一次，过期或已用需重新换取；只下发给准备立即进房的客户端，不要持久化为长期访问凭证。详见 [HappyOyster-Adventure-获取体验凭证 API参考](../../raw/_short/happyoyster-adventure-get-travel-credential-api--d269f4908c7288f2.md)。
- **规格与容量**：未购买该 World 对应规格返回 `403007`，容量配置暂不可用返回 `403008`。
- **产物可用性**：产物查询要求 Travel 为 `completed` 且原片 URL 可用；合成变体可能仍为 `processing`（`url=null`），需按 `status` 逐路判断。

> **注意**：`withInstruction` 在 Adventure 中是**探索交互贴图版**，不是文本指令字幕版；沿用其他模型的“指令字幕”理解会导致交付错误。无推流超时结束（`failed`）不生成回放产物。参见 [HappyOyster-Adventure-查询Travel产物 API参考](../../raw/_short/happyoyster-adventure-query-travel-artifacts-api-ae37da872a0bc999.md) 与 [HappyOyster-Adventure-结束Travel API参考](../../raw/_short/happyoyster-adventure-end-travel-api-reference-f46d5ab187c27653.md)。

- **字段职责划分**：构建状态接口只返回 `encryptedWorldId` / `status` / `firstFrame`（`ready` 时附带 `name`、`mode`），不返回 `aspectRatio`、`perspective`、`uploadMode`；完整创建元数据请调用 `GET /worlds/detail`。列表项是轻量快照，不含图片、Prompt、`refWorldId`。
- **Adventure 恒定/空字段**：`mode=1`、`creationModel=simple`、`uploadMode=first_frame`、`version=wanderV2`；`aspectRatio`、`scriptList`、`previewUrl`、`inputImages`、`resolution`、`layout`、`narrative`、`eventStyle` 在 Adventure 中通常为 `null`（`eventStyle` 仅 Directing `creationModel=simple` 生效），不要依赖这些字段做分支。详情字段清单见 [HappyOyster-Adventure-查询World详情 API参考](../../raw/_short/happyoyster-adventure-query-world-detail-api-ref-f8cbdb13a8e701d5.md)。
- **删除语义**：同账号下 World 已不存在时幂等返回 `code=0`、`deleted=false`（不是 `403001`）；ID 可解析但跨账号、workspace 不匹配或非 Adventure World 才返回 `403001`。删除后再查详情/构建状态/换凭证按资源不存在处理。删除接口不接受请求体字段 `userAgent`。
- **响应约定**：所有接口返回 `code`（`0` 成功）、`message`（成功为 `null`）、`data`（失败为 `null`）；Travel 失败原因通过 `errorCode` / `errorMessage`（英文）表达，如 `TRAVEL_SESSION_INIT_FAILED`。业务错误码统一参见 HappyOyster 错误码文档。

## 来源文档

- [HappyOyster Adventure Open API参考](../../raw/model-api-reference/world-model-api-reference/happyoyster/happyoyster-adventure-openapi-reference.md) · [官网](https://help.aliyun.com/zh/model-studio/happyoyster-adventure-openapi-reference)
- [HappyOyster-Adventure-查询World构建状态 API参考](../../raw/_short/happyoyster-adventure-query-world-build-status-a-4830e59b84023226.md) · [官网](https://help.aliyun.com/zh/model-studio/happyoyster-adventure-query-world-build-status-api-reference)
- [HappyOyster-Adventure-创建World API参考](../../raw/_short/happyoyster-adventure-create-world-api-reference-b764ec539142394b.md) · [官网](https://help.aliyun.com/zh/model-studio/happyoyster-adventure-create-world-api-reference)
- [HappyOyster-Adventure-获取体验凭证 API参考](../../raw/_short/happyoyster-adventure-get-travel-credential-api--d269f4908c7288f2.md) · [官网](https://help.aliyun.com/zh/model-studio/happyoyster-adventure-get-travel-credential-api-reference)
- [HappyOyster-Adventure-查询Travel状态 API参考](../../raw/_short/happyoyster-adventure-query-travel-status-api-re-c8c769da81dc5895.md) · [官网](https://help.aliyun.com/zh/model-studio/happyoyster-adventure-query-travel-status-api-reference)
- [HappyOyster-Adventure-结束Travel API参考](../../raw/_short/happyoyster-adventure-end-travel-api-reference-f46d5ab187c27653.md) · [官网](https://help.aliyun.com/zh/model-studio/happyoyster-adventure-end-travel-api-reference)
- [HappyOyster-Adventure-查询World详情 API参考](../../raw/_short/happyoyster-adventure-query-world-detail-api-ref-f8cbdb13a8e701d5.md) · [官网](https://help.aliyun.com/zh/model-studio/happyoyster-adventure-query-world-detail-api-reference)
- [HappyOyster-Adventure-删除World API参考](../../raw/_short/happyoyster-adventure-delete-world-api-reference-55040f62da8f233e.md) · [官网](https://help.aliyun.com/zh/model-studio/happyoyster-adventure-delete-world-api-reference)
- [HappyOyster-Adventure-查询World列表 API参考](../../raw/_short/happyoyster-adventure-query-world-list-api-refer-67fcfc6f24ad12e2.md) · [官网](https://help.aliyun.com/zh/model-studio/happyoyster-adventure-query-world-list-api-reference)
- [HappyOyster-Adventure-查询Travel列表 API参考](../../raw/_short/happyoyster-adventure-query-travel-list-api-refe-5cc62593b2e05dc6.md) · [官网](https://help.aliyun.com/zh/model-studio/happyoyster-adventure-query-travel-list-api-reference)
- [HappyOyster-Adventure-查询Travel产物 API参考](../../raw/_short/happyoyster-adventure-query-travel-artifacts-api-ae37da872a0bc999.md) · [官网](https://help.aliyun.com/zh/model-studio/happyoyster-adventure-query-travel-artifacts-api-reference)
- [HappyOyster-Adventure-客户端进入房间 API参考](../../raw/_short/happyoyster-adventure-enter-travel-api-reference-3eb107188008bbaf.md) · [官网](https://help.aliyun.com/zh/model-studio/happyoyster-adventure-enter-travel-api-reference)


