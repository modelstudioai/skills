# world model api reference happyoyster adventure openapi reference

HappyOyster Adventure 是百炼 World Model 系列中的世界探索模型（`mode=1`），通过自然语言 Prompt + 首帧图异步构建可交互的 World，客户端凭一次性 ticket 进房后经 RTC 拉流实时体验。本页汇总 Adventure Open API 的接口清单、鉴权分层、关键参数与状态机约束，便于服务端与客户端分工集成。完整接口目录见 [HappyOyster Adventure Open API参考](../../raw/model-api-reference/world-model-api-reference/happyoyster/happyoyster-adventure-openapi-reference.md)。

## 模型固定规格

Adventure 入口已按模型隔离，以下字段无需传入或不可更改：

| 字段 | 固定值 | 说明 |
| --- | --- | --- |
| `mode` | `1` | 传入非 `1` 返回 `400000` |
| `creationModel` | `simple` | 仅支持该子模式 |
| `uploadMode` | `first_frame` | 仅支持首帧图上传 |
| `version` | `wanderV2` | 进房版本，SDK `sendCommand` 须按此版本发送控制数据 |
| `aspectRatio` / `playUrl` / `previewUrl` | `null` | 画幅跟随首帧图比例，不从字段读取 |

`eventStyle`、`resolution`、`layout`、`narrative`、`scriptList`、`inputImages` 等属于其他模型的创建参数，在 Adventure 详情中恒为 `null`，详见 [HappyOyster-Adventure-查询World详情 API参考](../../raw/_short/happyoyster-adventure-query-world-detail-api-ref-f8cbdb13a8e701d5.md)。

## 接入地址

所有接口共用同一前缀，`{WorkspaceId}` 替换为真实 Workspace ID：

```
https://{WorkspaceId}.<region-domain>/api/v2/apps/happyoyster-1.0-adventure/openapi/v1/...
```

支持地域域名：`cn-beijing.maas.aliyuncs.com`（华北2·北京）、`ap-southeast-1.maas.aliyuncs.com`（新加坡）、`us-east-1.maas.aliyuncs.com`（美国·弗吉尼亚）。

## 接口清单与鉴权分层

鉴权分两类：**主 API Key**（`sk-` 开头）与**主/临时 API Key 均可**（临时 Key 为 `st-` 开头）。管理类接口一律要求主 Key，误用临时 Key 返回 `403003`。

| 接口 | 方法与路径（相对前缀） | 鉴权 | 典型调用方 |
| --- | --- | --- | --- |
| 创建 World | `POST /worlds` | 主 Key | 服务端 |
| 查询 World 构建状态 | `GET /worlds/build-status` | 主/临时 | 服务端或客户端 |
| 获取体验凭证 | `POST /worlds/get-travel-credential` | 主 Key | 服务端 |
| 客户端进入房间 | `POST /travels/enter-travel` | 主/临时（ticket 校验） | 客户端 |
| 查询 Travel 状态 | `GET /travels/status` | 主/临时 | 服务端或客户端 |
| 结束 Travel | `POST /travels/end` | 主/临时 | 服务端或客户端 |
| 查询 World 详情 | `GET /worlds/detail` | 主 Key | 服务端 |
| 查询 World 列表 | `GET /worlds` | 主 Key | 服务端 |
| 删除 World | `POST /worlds/delete` | 主 Key | 服务端 |
| 查询 Travel 列表 | `GET /travels` | 主 Key | 服务端 |
| 查询 Travel 产物 | `GET /travels/artifacts` | 主 Key | 服务端 |

> **注意**：不要把「查询构建状态 / 查询 Travel 状态 / 结束 Travel 可用临时 Key」推广到全部接口。创建、换凭证、详情、列表、删除、产物查询均只接受主 API Key，客户端不应持有主 Key。

## 标准调用链

1. **创建 World**（服务端，主 Key）→ 拿到 `encryptedWorldId`。
2. **轮询构建状态**，建议每 3–5 秒一次，直到 `ready` 或 `failed`。
3. **换取 ticket**（服务端，主 Key）→ 立即下发给准备进房的客户端。
4. **进入房间**（客户端）→ 创建 Travel，拿到 `encryptedTravelId` 与 `rtcConfig`。
5. **轮询 Travel 状态**，建议每 2–5 秒一次；`running` 后通过 SDK `sendCommand` 操控。
6. **结束 Travel**（主动或达到时长上限自动结束）。
7. **查询产物**（服务端，主 Key），Travel 需为 `completed`。

### 1. 创建 World

关键请求体参数（参见 [HappyOyster-Adventure-创建World API参考](../../raw/_short/happyoyster-adventure-create-world-api-reference-b764ec539142394b.md)）：

- `perspective`（必选）：`first_person` / `third_person`，缺失返回 `400000`。
- `prompt`（必选）：中英文均可，非空且 ≤ 2000 字符。
- `firstFrameImage`（必选）：`url` 与 `base64` **二选一且互斥**。
  - 格式 JPG / JPEG / PNG / WebP；单张严格小于 6 MB。
  - 必须横屏，宽/高在 **1.5–2.0** 之间，画面比例跟随该图。
  - `base64` 推荐完整 data URI，在创建入口同步校验；`url` 需服务端可访问，真实格式/大小/比例在转存后校验。
- `async`（可选，默认 `true`）：`false` 时服务端每 3 秒内部轮询、最长 120 秒，超时降级为异步并返回 `generating`。
- `refWorldId`（可选）：基于同主账号下已有 Adventure World 衍生创建，跨账号或跨模型返回 `403001`。

```bash
curl --location 'https://{WorkspaceId}.cn-beijing.maas.aliyuncs.com/api/v2/apps/happyoyster-1.0-adventure/openapi/v1/worlds' \
  -H "Authorization: Bearer $DASHSCOPE_API_KEY" \
  -H 'Content-Type: application/json' \
  -d '{
    "async": true,
    "perspective": "third_person",
    "prompt": "第三人称跟拍：骑手驾驶雪地摩托驶向雪山……",
    "firstFrameImage": { "url": "https://example.com/first-frame.png" }
  }'
```

> **注意**：使用 `url` 时接口可能先返回 `generating`，随后因图片校验失败转入 `failed`；不能把「创建成功」等同于「World 可用」，必须以构建状态为准。内容安全 / 版权 IP 校验失败分别返回 `403004` / `403005`。

### 2. 查询构建状态

`GET /worlds/build-status?encryptedWorldId=...`，返回 `status`（`generating` / `ready` / `failed`）与 `firstFrame`；`name`、`mode` 仅在 `ready` 时返回。本接口**不返回** `aspectRatio`、`perspective`、`uploadMode` 等创建元数据，需要时改调详情接口。轮询策略与后续动作见 [HappyOyster-Adventure-查询World构建状态 API参考](../../raw/_short/happyoyster-adventure-query-world-build-status-a-4830e59b84023226.md)。

### 3. 获取体验凭证

`POST /worlds/get-travel-credential`，请求体仅需 `encryptedWorldId`（须属当前主账号、Adventure 模型且 `ready`）。响应：

- `ticket`：`tk_` 前缀，**有效期 1800 秒（30 分钟）且只能成功使用一次**。
- `expiresIn`：固定 `1800`。

本接口**不创建 Travel**，Travel 在进房成功时才创建。未购买对应规格返回 `403007`，容量配置暂不可用返回 `403008`。ticket 不应持久化为长期凭证，细节见 [HappyOyster-Adventure-获取体验凭证 API参考](../../raw/_short/happyoyster-adventure-get-travel-credential-api--d269f4908c7288f2.md)。

### 4. 进入房间

`POST /travels/enter-travel`，请求体：

- `ticket`（必选）：未过期未使用；重复使用返回 `401011`。
- `maxExperienceTimeSec`（可选，默认 `60`）：**只接受 JSON 整数 `60` / `90` / `120`**，字符串 `"60"` 或其他档位返回 `400000`。达到该时长服务端自动结束 Travel。

响应关键字段：`encryptedTravelId`、`rtcConfig`（`channelId` / `appId` / `token` / `userId`，`userId` 固定 `user_1`）、`version=wanderV2`、`noStreamAutoEndTimeoutSec`（默认 30，以实际响应为准）。

> **注意**：`rtcConfig` 为 `null` 表示暂无可用推流频道，客户端不得据此开始播放；`aspectRatio` 与 `playUrl` 在 Adventure 中固定为 `null`，播放器画幅请跟随首帧图。完整字段见 [HappyOyster-Adventure-客户端进入房间 API参考](../../raw/_short/happyoyster-adventure-enter-travel-api-reference-3eb107188008bbaf.md)。

### 5. 查询 Travel 状态与心跳上报

`GET /travels/status?encryptedTravelId=...`，可附带 `clientStreamStatus`（`DISCONNECTED` / `CONNECTING` / `CONNECTED` / `PLAYING` / `BUFFERING` / `PAUSED` / `RECONNECTING`，大小写不敏感，无法识别的值被忽略）与配套的 `clientStreamStatusTimeMs`（毫秒时间戳）上报播放心跳。

Travel 生命周期：`init` → `pending` → `running` → `completed` / `failed`。响应还包含服务端 `rtcStatus`（如 `PUSHING`，与客户端上报状态语义不同）、`characterActions`（如 `dash`、`jump`、`crouch`、`attack`）与 `environmentActions`（如 `ride_motorcycle`、`enter_exit_car`）动作池。

> **注意**：Adventure **没有 `paused` 状态**，不要围绕暂停/恢复构建状态机；客户端上报 `PAUSED` 不代表服务端支持暂停。同时 Adventure 不支持 HTTP `instruct`，`userInstructions` 通常为 `null` 或 `[]`，应忽略。参见 [HappyOyster-Adventure-查询Travel状态 API参考](../../raw/_short/happyoyster-adventure-query-travel-status-api-re-c8c769da81dc5895.md)。

### 6. 结束 Travel

`POST /travels/end`，请求体 `encryptedTravelId`（必选）、`failCode`（可选）、`userAgent`（可选，优先于 HTTP `User-Agent`）。

- 省略 `failCode`：正常结束，`status=completed`，返回 `endedAt`、`durationSec`。
- `failCode=TRAVEL_NO_STREAM_AUTO_END`：用于进房后超过 `noStreamAutoEndTimeoutSec` 仍无推流的场景，`status=failed`，**不生成回放产物**，`durationSec` 为 `null`。
- 传入其他 `failCode` 值返回 `400000`。

详见 [HappyOyster-Adventure-结束Travel API参考](../../raw/_short/happyoyster-adventure-end-travel-api-reference-f46d5ab187c27653.md)。

### 7. 查询 Travel 产物

`GET /travels/artifacts?encryptedTravelId=...`，要求 Travel 为 `completed` 且原片 URL 可用。返回 `composeStatus`（`processing` / `ready`）与四路视频：

| 变体 | 含义 |
| --- | --- |
| `original` | 录制原片，含 `resolution`（如 `720p`） |
| `withWatermark` | 加水印版 |
| `withInstruction` | **探索交互贴图版** |
| `withInstructionAndWatermark` | 贴图 + 水印，**对外交付推荐** |

每路含 `url`、`status`、`resolution`、`durationSec`；合成未完成时 `url` 为 `null`、`status=processing`。

> **注意**：`withInstruction` 在 Adventure 语义为「探索交互贴图」，**不是文本指令字幕版**，与其他模型的同名字段含义不同，勿直接复用既有解析逻辑。参见 [HappyOyster-Adventure-查询Travel产物 API参考](../../raw/_short/happyoyster-adventure-query-travel-artifacts-api-ae37da872a0bc999.md)。

## 管理与查询接口

- **World 列表** `GET /worlds`：`page` 默认 1（≤0 按 1），`pageSize` 默认 20（≤0 按 20，>100 按 100），`status` 可按 `generating` / `ready` / `failed` 筛选，未知值不报错也不筛选。列表项为轻量快照，不含图片、Prompt、`refWorldId`。翻页请以响应中的 `pagination.pageSize` 与 `hasMore` 为准，不要假设请求值原样生效。见 [HappyOyster-Adventure-查询World列表 API参考](../../raw/_short/happyoyster-adventure-query-world-list-api-refer-67fcfc6f24ad12e2.md)。
- **World 详情** `GET /worlds/detail`：返回完整创建元数据（`prompt`、`perspective`、`firstFrameImage.url`、`refWorldId`、时间戳等）。构建进度轮询请用 build-status，不要用详情接口。
- **删除 World** `POST /worlds/delete`：幂等语义——同账号下 World 已不存在时返回 `code=0` 且 `deleted=false`（不是 `403001`）；ID 可解析但跨账号、workspace 不匹配或非 Adventure 资源才返回 `403001`。本接口**不接受** `userAgent` 请求体字段。见 [HappyOyster-Adventure-删除World API参考](../../raw/_short/happyoyster-adventure-delete-world-api-reference-55040f62da8f233e.md)。
- **Travel 列表** `GET /travels`：分页规则同 World 列表，可按 `status`（`init` / `pending` / `running` / `failed` / `completed`）与 `encryptedWorldId` 筛选；**不支持 `mode` Query 参数**，入口已限定 Adventure。仅 `status=failed` 的条目携带 `errorCode` / `errorMessage`。见 [HappyOyster-Adventure-查询Travel列表 API参考](../../raw/_short/happyoyster-adventure-query-travel-list-api-refe-5cc62593b2e05dc6.md)。

## 常见错误码速查

| 错误码 | 触发场景 |
| --- | --- |
| `400000` | 必填缺失/空白、`prompt` 超 2000 字符、`mode` 非 1、非法 `maxExperienceTimeSec` 档位、不支持的 `failCode` |
| `401011` | ticket 已被使用 |
| `403001` | 跨主账号、workspace 不匹配或资源不属于 Adventure |
| `403003` | 在仅支持主 Key 的接口上使用临时 API Key |
| `403004` / `403005` | 首帧图内容安全 / 版权 IP 校验未通过 |
| `403007` / `403008` | 未购买对应规格 / 容量配置暂不可用 |
| `TRAVEL_SESSION_INIT_FAILED` | Travel 初始化失败（如推理资源分配失败），见状态响应的 `errorCode` |
| `TRAVEL_NO_STREAM_AUTO_END` | 无推流超时结束，不产出回放 |

## 集成注意事项

- 所有响应统一为 `{ code, message, data }`：`code=0` 成功，失败时 `data=null`；业务失败原因（Travel 级）另由 `data.errorCode` / `errorMessage` 表达，二者不要混淆。
- 加密 ID（`enc_` / `trvl_` / `tk_` 前缀）由服务端生成，直接透传即可，无需自行解密或拼接。
- 轮询节奏：构建状态 3–5 秒，Travel 状态 2–5 秒；避免高频空转。
- 主 Key 只留在服务端，客户端仅持有短期 ticket 或临时 Key。
- 首帧图比例决定最终画幅

## 来源文档

- [HappyOyster Adventure Open API参考](../../raw/model-api-reference/world-model-api-reference/happyoyster/happyoyster-adventure-openapi-reference.md) · [官网](https://help.aliyun.com/zh/model-studio/happyoyster-adventure-openapi-reference)
- [HappyOyster-Adventure-创建World API参考](../../raw/_short/happyoyster-adventure-create-world-api-reference-b764ec539142394b.md) · [官网](https://help.aliyun.com/zh/model-studio/happyoyster-adventure-create-world-api-reference)
- [HappyOyster-Adventure-查询World构建状态 API参考](../../raw/_short/happyoyster-adventure-query-world-build-status-a-4830e59b84023226.md) · [官网](https://help.aliyun.com/zh/model-studio/happyoyster-adventure-query-world-build-status-api-reference)
- [HappyOyster-Adventure-获取体验凭证 API参考](../../raw/_short/happyoyster-adventure-get-travel-credential-api--d269f4908c7288f2.md) · [官网](https://help.aliyun.com/zh/model-studio/happyoyster-adventure-get-travel-credential-api-reference)
- [HappyOyster-Adventure-客户端进入房间 API参考](../../raw/_short/happyoyster-adventure-enter-travel-api-reference-3eb107188008bbaf.md) · [官网](https://help.aliyun.com/zh/model-studio/happyoyster-adventure-enter-travel-api-reference)
- [HappyOyster-Adventure-查询Travel状态 API参考](../../raw/_short/happyoyster-adventure-query-travel-status-api-re-c8c769da81dc5895.md) · [官网](https://help.aliyun.com/zh/model-studio/happyoyster-adventure-query-travel-status-api-reference)
- [HappyOyster-Adventure-结束Travel API参考](../../raw/_short/happyoyster-adventure-end-travel-api-reference-f46d5ab187c27653.md) · [官网](https://help.aliyun.com/zh/model-studio/happyoyster-adventure-end-travel-api-reference)
- [HappyOyster-Adventure-查询World列表 API参考](../../raw/_short/happyoyster-adventure-query-world-list-api-refer-67fcfc6f24ad12e2.md) · [官网](https://help.aliyun.com/zh/model-studio/happyoyster-adventure-query-world-list-api-reference)
- [HappyOyster-Adventure-查询World详情 API参考](../../raw/_short/happyoyster-adventure-query-world-detail-api-ref-f8cbdb13a8e701d5.md) · [官网](https://help.aliyun.com/zh/model-studio/happyoyster-adventure-query-world-detail-api-reference)
- [HappyOyster-Adventure-删除World API参考](../../raw/_short/happyoyster-adventure-delete-world-api-reference-55040f62da8f233e.md) · [官网](https://help.aliyun.com/zh/model-studio/happyoyster-adventure-delete-world-api-reference)
- [HappyOyster-Adventure-查询Travel列表 API参考](../../raw/_short/happyoyster-adventure-query-travel-list-api-refe-5cc62593b2e05dc6.md) · [官网](https://help.aliyun.com/zh/model-studio/happyoyster-adventure-query-travel-list-api-reference)
- [HappyOyster-Adventure-查询Travel产物 API参考](../../raw/_short/happyoyster-adventure-query-travel-artifacts-api-ae37da872a0bc999.md) · [官网](https://help.aliyun.com/zh/model-studio/happyoyster-adventure-query-travel-artifacts-api-reference)


