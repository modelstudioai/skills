# world model api reference happyoyster adventure openapi reference

HappyOyster Adventure 是百炼世界模型（World Model）下的探索类模型，通过「自然语言 Prompt + 必填首帧图」异步构建 World，再由客户端持一次性 `ticket` 进房创建 Travel，经 RTC 实时推流并用 SDK `sendCommand` 操控。本文汇总 Adventure OpenAPI 的接口清单、关键参数、调用流程与限制，完整接口目录见 [HappyOyster Adventure Open API参考](../../raw/model-api-reference/world-model-api-reference/happyoyster/happyoyster-adventure-openapi-reference.md)。

## 模型与固定能力

Adventure 入口为模型专属入口，多数创建参数被服务端固定，不需要（也不允许）自行指定：

| 字段 | 取值 | 说明 |
| --- | --- | --- |
| `mode` | 恒为 `1` | 服务端写入，创建接口无需传；传入非 `1` 返回 `400000` |
| `creationModel` | 恒为 `simple` | Adventure 仅支持 `simple` |
| `uploadMode` | 固定 `first_frame` | 仅支持首帧图 |
| `version` | 固定 `wanderV2` | 进房返回，须按此版本通过 SDK `sendCommand` 发送控制数据 |
| `aspectRatio` / `playUrl` / `previewUrl` / `scriptList` | `null` | Adventure 不使用；画幅跟随首帧图比例 |

不支持的能力：Travel 无 `paused` 状态（不要围绕暂停/恢复构建状态机）、不支持 HTTP `instruct`（`userInstructions` 恒为 `null` 或 `[]`）、不支持 ScriptList。

## 接口清单

Base URL：`https://{WorkspaceId}.{region}.maas.aliyuncs.com/api/v2/apps/happyoyster-1.0-adventure/openapi/v1`
`{region}` 支持 `cn-beijing`（华北2·北京）、`ap-southeast-1`（新加坡）、`us-east-1`（美国·弗吉尼亚）；`{WorkspaceId}` 替换为真实 Workspace ID。所有请求携带 `Authorization: Bearer $DASHSCOPE_API_KEY`，POST 请求需 `Content-Type: application/json`。

| 接口 | 方法与路径 | 鉴权 | 调用方 |
| --- | --- | --- | --- |
| 创建 World | `POST /worlds` | 仅主 API Key | 服务端 |
| 查询 World 构建状态 | `GET /worlds/build-status` | 主/临时 Key | 服务端或客户端 |
| 获取体验凭证 | `POST /worlds/get-travel-credential` | 仅主 API Key | 服务端 |
| 客户端进入房间 | `POST /travels/enter-travel` | 主/临时 Key + `ticket` | 客户端 |
| 查询 Travel 状态 | `GET /travels/status` | 主/临时 Key | 服务端或客户端 |
| 结束 Travel | `POST /travels/end` | 主/临时 Key | 服务端或客户端 |
| 查询 World 详情 | `GET /worlds/detail` | 仅主 API Key | 服务端 |
| 查询 World 列表 | `GET /worlds` | 仅主 API Key | 服务端 |
| 删除 World | `POST /worlds/delete` | 仅主 API Key | 服务端 |
| 查询 Travel 列表 | `GET /travels` | 仅主 API Key | 服务端 |
| 查询 Travel 产物 | `GET /travels/artifacts` | 仅主 API Key | 服务端 |

主 API Key 以 `sk-` 开头，临时 API Key 以 `st-` 开头；用临时 Key 调用「仅主 Key」接口返回 `403003`。

## 关键参数

### 创建 World

详见 [HappyOyster-Adventure-创建World API参考](../../raw/_short/happyoyster-adventure-create-world-api-reference-b764ec539142394b.md)。

- `perspective`（必选）：`first_person` / `third_person`，缺失返回 `400000`。
- `prompt`（必选）：中英文世界主题描述，非空，最长 2000 字符。
- `firstFrameImage`（必选）：`url` 与 `base64` 二选一且互斥。
  - 格式 JPG / JPEG / PNG / WebP；单张严格小于 6 MB；必须横屏，宽/高在 1.5–2.0 之间。
  - `url` 需为带 Host 的合法 http/https 且服务端可访问，真实格式与宽高比在**转存后**校验；`base64` 推荐完整 data URI，在创建入口同步校验。
  - `referenceType` 默认 `default`。
- `async`（可选，默认 `true`）：`true` 立即返回 `encryptedWorldId`；`false` 时服务端每 3s 轮询、最长 120s，超时降级为异步并返回 `generating`。
- `refWorldId`（可选）：基于已有 Adventure World 衍生创建，必须属于同一主账号，否则 `403001`。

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

> **注意**：使用 `url` 时接口可能先返回 `generating`，随后因图片格式/大小/宽高比校验失败而变为 `failed`。必须在构建状态轮询中处理 `failed` 分支，不能把「创建成功」等同于「World 可用」。

### 构建状态与体验凭证

- [HappyOyster-Adventure-查询World构建状态 API参考](../../raw/_short/happyoyster-adventure-query-world-build-status-a-4830e59b84023226.md)：Query 传 `encryptedWorldId`，返回 `status`（`generating` / `ready` / `failed`）与 `firstFrame`；`name`、`mode` 仅在 `ready` 时返回。建议每 3–5 秒轮询。该接口**不返回** `aspectRatio`、`perspective`、`uploadMode` 等创建元数据，需要时改调查询 World 详情。
- [HappyOyster-Adventure-获取体验凭证 API参考](../../raw/_short/happyoyster-adventure-get-travel-credential-api--d269f4908c7288f2.md)：Body 传 `encryptedWorldId`（须 `ready`），返回 `ticket`（前缀 `tk_`）与 `expiresIn=1800`。ticket 有效期 30 分钟且**只能成功使用一次**，本接口不创建 Travel。

### 进房与体验时长

[HappyOyster-Adventure-客户端进入房间 API参考](../../raw/_short/happyoyster-adventure-enter-travel-api-reference-3eb107188008bbaf.md)：

- `ticket`（必选）：未过期未使用；重复使用返回 `401011`。
- `maxExperienceTimeSec`（可选，默认 `60`）：只接受 JSON 整数 `60` / `90` / `120`，字符串 `"60"` 或其他档位返回 `400000`；到期服务端自动结束 Travel。
- 响应关键字段：`encryptedTravelId`（后续状态/结束/产物查询均用它）、`rtcConfig`（`channelId` / `appId` / `token` / `userId`，`userId` 固定 `user_1`）、`version=wanderV2`、`noStreamAutoEndTimeoutSec`（默认 30，以响应为准）。

> **注意**：`rtcConfig` 可能为 `null`（无可用推流频道），此时客户端不得开始播放；`aspectRatio` 在 Adventure 恒为 `null`，播放器画幅须按首帧图比例设置，不要从该字段读取。

### 状态查询、结束与列表

- 查询 Travel 状态：Query `encryptedTravelId`，可选上报 `clientStreamStatus`（`DISCONNECTED` / `CONNECTING` / `CONNECTED` / `PLAYING` / `BUFFERING` / `PAUSED` / `RECONNECTING`，大小写不敏感，未知值忽略）与配套 `clientStreamStatusTimeMs`。响应 `status` 为 Travel 生命周期，`rtcStatus` 为服务端推流状态（如 `PUSHING`），二者含义不同；另返回 `characterActions`、`environmentActions` 动作池。建议每 2–5 秒轮询。
- 结束 Travel：Body `encryptedTravelId`，可选 `failCode`（当前仅 `TRAVEL_NO_STREAM_AUTO_END`，其他值 `400000`）、`userAgent`（非空字符串，优先于 HTTP `User-Agent`）。省略 `failCode` 按正常结束 → `completed`；带 `failCode` → `failed` 且**不生成回放产物**。
- World 列表 / Travel 列表：`page` 默认 1（≤0 按 1），`pageSize` 默认 20（≤0 按 20，>100 按 100），`status` 未知值不筛选；Travel 列表额外支持 `encryptedWorldId` 过滤。翻页以响应 `pagination.pageSize` / `hasMore` 为准。
- 删除 World：Body 仅 `encryptedWorldId`，**不接受** `userAgent`。同账号下资源已不存在时幂等返回 `code=0, deleted=false`；跨账号、workspace 不匹配或非 Adventure World 返回 `403001`。

> **注意**：`mode` Query 参数在两个列表接口上行为不一致——World 列表允许传入但非 `1` 报 `400000`，Travel 列表**不支持** `mode` 参数（入口自动限定 Adventure）。两者都无需传 `mode`。

## 典型调用流程

1. 服务端 `POST /worlds`（主 Key，`async=true`）→ 得到 `encryptedWorldId`。
2. 轮询 `GET /worlds/build-status`（3–5s）直到 `ready`；`failed` 则终止并排查图片/Prompt。
3. 服务端 `POST /worlds/get-travel-credential`（主 Key）→ `ticket`，仅下发给准备立即进房的客户端，不做长期凭证持久化。
4. 客户端 `POST /travels/enter-travel`（`ticket` + `maxExperienceTimeSec`）→ `encryptedTravelId` + `rtcConfig`，按 `wanderV2` 接入 RTC 与 `sendCommand`。
5. 轮询 `GET /travels/status`（2–5s）并上报 `clientStreamStatus`；`running` 后可实时操控。
6. 结束：主动 `POST /travels/end`，或达到 `maxExperienceTimeSec` 由服务端自动结束；若超过 `noStreamAutoEndTimeoutSec` 仍无推流，调用结束接口并传 `failCode=TRAVEL_NO_STREAM_AUTO_END`。
7. `completed` 后服务端 `GET /travels/artifacts` 获取回放。

状态机：

- World：`generating` → `ready` / `failed`；仅 `ready` 可换凭证与进房。
- Travel：`init` → `pending` → `running` → `completed` / `failed`（无 `paused`）。

## 回放产物

[HappyOyster-Adventure-查询Travel产物 API参考](../../raw/_short/happyoyster-adventure-query-travel-artifacts-api-ae37da872a0bc999.md)：Query `encryptedTravelId`（须 `completed`，且原片 URL 可用）。返回 `composeStatus`（`processing` / `ready`）与四路 `video`：

| 变体 | 含义 |
| --- | --- |
| `original` | 录制原片，含 `resolution`（如 `720p`）、`durationSec` |
| `withWatermark` | 仅水印版 |
| `withInstruction` | **探索交互贴图版** |
| `withInstructionAndWatermark` | 贴图 + 水印，推荐对外交付 |

每路含 `url` / `status` / `resolution` / `durationSec`；合成未完成时 `url` 为 `null`、`status=processing`，需继续轮询。

> **注意**：Adventure 的 `withInstruction` 表示探索交互贴图，**不是**文本指令字幕版（与其他模型的语义不同）；不要按字幕版逻辑做 UI 文案。另外，无推流超时结束（`failed`）的 Travel 不产生任何回放产物。

## 限制与常见错误码

- 首帧图：JPG/JPEG/PNG/WebP，<6 MB，横屏且宽高比 1.5–2.0；`url` 与 `base64` 互斥。
- Prompt ≤ 2000 字符；`maxExperienceTimeSec` 仅 60/90/120 三档整数。
- ticket 30 分钟一次性；World 必须 `ready` 才能换凭证。
- 资源按主账号 + workspace + 模型隔离，列表不会返回 Directing / Acting World。
- 删除 World 后，其详情、构建状态、换凭证均按资源不存在处理。

| 错误码 | 触发场景 |
| --- | --- |
| `400000` | 参数缺失/非法：缺 `perspective`、Prompt 空或超限、`mode` 非 1、非法时长档位、不支持的 `failCode` |
| `401011` | `ticket` 已被使用 |
| `403001` | World/Travel 跨主账号、workspace 不匹配或非 Adventure 资源 |
| `403003` | 用临时 API Key 调用仅支持主 Key 的接口 |
| `403004` / `403005` | 首帧图未通过内容安全 / 版权·IP 校验 |
| `403007` / `403008` | 未购买该 World 对应规格 / 容量配置暂不可用 |

Travel 级失败原因通过 `errorCode` / `errorMessage` 返回（如 `TRAVEL_SESSION_INIT_FAILED`、`TRAVEL_NO_STREAM_AUTO_END`），仅 `status=failed` 的条目携带这两个字段；HTTP 层 `code=0` 并不代表 Travel 成功，务必同时检查 `data.status`。

## 来源文档

- [HappyOyster Adventure Open API参考](../../raw/model-api-reference/world-model-api-reference/happyoyster/happyoyster-adventure-openapi-reference.md) · [官网](https://help.aliyun.com/zh/model-studio/happyoyster-adventure-openapi-reference)
- [HappyOyster-Adventure-创建World API参考](../../raw/_short/happyoyster-adventure-create-world-api-reference-b764ec539142394b.md) · [官网](https://help.aliyun.com/zh/model-studio/happyoyster-adventure-create-world-api-reference)
- [HappyOyster-Adventure-查询World构建状态 API参考](../../raw/_short/happyoyster-adventure-query-world-build-status-a-4830e59b84023226.md) · [官网](https://help.aliyun.com/zh/model-studio/happyoyster-adventure-query-world-build-status-api-reference)
- [HappyOyster-Adventure-获取体验凭证 API参考](../../raw/_short/happyoyster-adventure-get-travel-credential-api--d269f4908c7288f2.md) · [官网](https://help.aliyun.com/zh/model-studio/happyoyster-adventure-get-travel-credential-api-reference)
- [HappyOyster-Adventure-客户端进入房间 API参考](../../raw/_short/happyoyster-adventure-enter-travel-api-reference-3eb107188008bbaf.md) · [官网](https://help.aliyun.com/zh/model-studio/happyoyster-adventure-enter-travel-api-reference)
- [HappyOyster-Adventure-查询Travel状态 API参考](../../raw/_short/happyoyster-adventure-query-travel-status-api-re-c8c769da81dc5895.md) · [官网](https://help.aliyun.com/zh/model-studio/happyoyster-adventure-query-travel-status-api-reference)
- [HappyOyster-Adventure-结束Travel API参考](../../raw/_short/happyoyster-adventure-end-travel-api-reference-f46d5ab187c27653.md) · [官网](https://help.aliyun.com/zh/model-studio/happyoyster-adventure-end-travel-api-reference)
- [HappyOyster-Adventure-查询World详情 API参考](../../raw/_short/happyoyster-adventure-query-world-detail-api-ref-f8cbdb13a8e701d5.md) · [官网](https://help.aliyun.com/zh/model-studio/happyoyster-adventure-query-world-detail-api-reference)
- [HappyOyster-Adventure-删除World API参考](../../raw/_short/happyoyster-adventure-delete-world-api-reference-55040f62da8f233e.md) · [官网](https://help.aliyun.com/zh/model-studio/happyoyster-adventure-delete-world-api-reference)
- [HappyOyster-Adventure-查询World列表 API参考](../../raw/_short/happyoyster-adventure-query-world-list-api-refer-67fcfc6f24ad12e2.md) · [官网](https://help.aliyun.com/zh/model-studio/happyoyster-adventure-query-world-list-api-reference)
- [HappyOyster-Adventure-查询Travel列表 API参考](../../raw/_short/happyoyster-adventure-query-travel-list-api-refe-5cc62593b2e05dc6.md) · [官网](https://help.aliyun.com/zh/model-studio/happyoyster-adventure-query-travel-list-api-reference)
- [HappyOyster-Adventure-查询Travel产物 API参考](../../raw/_short/happyoyster-adventure-query-travel-artifacts-api-ae37da872a0bc999.md) · [官网](https://help.aliyun.com/zh/model-studio/happyoyster-adventure-query-travel-artifacts-api-reference)


