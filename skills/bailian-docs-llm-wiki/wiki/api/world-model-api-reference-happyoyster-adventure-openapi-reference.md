# world model api reference happyoyster adventure openapi reference

HappyOyster Adventure 是百炼世界模型（World Model）系列中的探索类模型，通过自然语言 Prompt + 首帧图异步构建可交互的 World，再由客户端凭一次性 `ticket` 进房、经 RTC 实时拉流并通过 SDK `sendCommand` 操控。本页汇总 [HappyOyster Adventure Open API参考](../../raw/model-api-reference/world-model-api-reference/happyoyster/happyoyster-adventure-openapi-reference.md) 下 11 个接口的调用地址、鉴权要求、关键参数与状态机约束，供服务端与客户端集成时查阅。所有接口均为模型专属入口（`happyoyster-1.0-adventure`），自动按 Adventure 模型隔离资源。

## 支持的模型与固定能力

Adventure 入口只服务 Adventure World，多个创建参数被服务端锁定：

| 项 | 取值 | 说明 |
| --- | --- | --- |
| `mode` | 恒为 `1` | 无需传入；传入非 `1` 返回 `400000` |
| `creationModel` | 恒为 `simple` | Adventure 仅支持该子模式 |
| `uploadMode` | 固定 `first_frame` | 必须提供首帧图 |
| `version`（进房版本） | 固定 `wanderV2` | 须按此版本用 SDK `sendCommand` 发送控制数据 |
| `aspectRatio` / `resolution` / `layout` / `narrative` / `scriptList` / `previewUrl` / `playUrl` | `null` | Adventure 不使用；画幅跟随首帧图比例 |

不支持的能力：HTTP `instruct`（`userInstructions` 恒为 `null` 或 `[]`）、Travel 暂停/恢复（无 `paused` 状态）。

> **注意**：`withInstruction` 在 Adventure 产物中表示**探索交互贴图版**，不是文本指令字幕版；对外交付推荐 `withInstructionAndWatermark`。详见 [HappyOyster-Adventure-查询Travel产物 API参考](../../raw/_short/happyoyster-adventure-query-travel-artifacts-api-ae37da872a0bc999.md)。

## 接口清单与鉴权

Base URL：`https://{WorkspaceId}.<region-domain>/api/v2/apps/happyoyster-1.0-adventure/openapi/v1`，`{WorkspaceId}` 替换为真实 Workspace ID。支持地域域名：`cn-beijing.maas.aliyuncs.com`（华北2·北京）、`ap-southeast-1.maas.aliyuncs.com`（新加坡）、`us-east-1.maas.aliyuncs.com`（美国·弗吉尼亚）。

| 接口 | 方法 | 路径 | 鉴权 | 调用方 |
| --- | --- | --- | --- | --- |
| 创建 World | POST | `/worlds` | 仅主 Key | 服务端 |
| 查询 World 构建状态 | GET | `/worlds/build-status` | 主/临时 Key | 服务端或客户端 |
| 获取体验凭证 | POST | `/worlds/get-travel-credential` | 仅主 Key | 服务端 |
| 客户端进入房间 | POST | `/travels/enter-travel` | 主/临时 Key + `ticket` | 客户端 |
| 查询 Travel 状态 | GET | `/travels/status` | 主/临时 Key | 服务端或客户端 |
| 结束 Travel | POST | `/travels/end` | 主/临时 Key | 服务端或客户端 |
| 查询 World 详情 | GET | `/worlds/detail` | 仅主 Key | 服务端 |
| 查询 World 列表 | GET | `/worlds` | 仅主 Key | 服务端 |
| 删除 World | POST | `/worlds/delete` | 仅主 Key | 服务端 |
| 查询 Travel 列表 | GET | `/travels` | 仅主 Key | 服务端 |
| 查询 Travel 产物 | GET | `/travels/artifacts` | 仅主 Key | 服务端 |

鉴权头统一为 `Authorization: Bearer $DASHSCOPE_API_KEY`。主 API Key 以 `sk-` 开头，临时 API Key 以 `st-` 开头；对"仅主 Key"接口使用临时 Key 返回 `403003`。POST 接口需 `Content-Type: application/json`。

> **注意**：不要把"临时 Key 可用"推广到全部接口。构建状态、Travel 状态、结束 Travel、进入房间允许临时 Key；创建 World、换取凭证、详情/列表/删除/产物查询均强制主 Key。

## 关键参数

### 创建 World

参见 [HappyOyster-Adventure-创建World API参考](../../raw/_short/happyoyster-adventure-create-world-api-reference-b764ec539142394b.md)。

- `perspective`（必选）：`first_person` / `third_person`，缺失返回 `400000`。
- `prompt`（必选）：中英文均可，非空且 ≤ 2000 字符。
- `firstFrameImage`（必选）：`url` 与 `base64` 二选一且互斥。
  - 格式 JPG / JPEG / PNG / WebP；单张严格小于 6 MB。
  - 必须横屏，宽/高在 **1.5–2.0** 之间，画面比例跟随该图。
  - `base64` 推荐完整 data URI，在创建入口同步校验；`url` 需带 Host 的合法 http/https 且服务端可访问，转存后才校验。
  - 内容安全 / 版权 IP 校验失败返回 `403004` / `403005`。
- `async`（可选，默认 `true`）：`true` 立即返回 `encryptedWorldId`；`false` 服务端每 3s 轮询、最长 120s，超时降级为异步并返回 `generating`。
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

### 进入房间与体验时长

- `ticket`（必选）：一次性凭证，重复使用返回 `401011`。
- `maxExperienceTimeSec`（可选，默认 `60`）：**只接受 JSON 整数 `60` / `90` / `120`**，字符串 `"60"` 或其它档位返回 `400000`；达到时长后服务端自动结束 Travel。
- 响应关键字段：`encryptedTravelId`、`rtcConfig`（`channelId` / `appId` / `token` / `userId`，`userId` 固定 `user_1`）、`version=wanderV2`、`noStreamAutoEndTimeoutSec`（默认 30，以实际响应为准）。`rtcConfig` 为 `null` 时客户端不得开始播放。

### 查询 Travel 状态与心跳上报

Query 参数：`encryptedTravelId`（必选）、`clientStreamStatus`（可选，大小写不敏感，无法识别的值被忽略）、`clientStreamStatusTimeMs`（可选，毫秒时间戳，与前者配套）。

`clientStreamStatus` 可选值：`DISCONNECTED`、`CONNECTING`、`CONNECTED`、`PLAYING`、`BUFFERING`、`PAUSED`、`RECONNECTING`。响应中的 `rtcStatus` 是**服务端推流状态**，与客户端上报值语义不同；`characterActions` / `environmentActions` 为当前世界动作池（如 `dash`、`jump`、`ride_motorcycle`）。

### 分页参数（World / Travel 列表）

`page` 默认 `1`（≤0 按 1）；`pageSize` 默认 `20`（≤0 按 20，>100 按 100）；`status` 未知值不报错、按不筛选处理。翻页应读取响应 `pagination.pageSize` 与 `hasMore`（`page × pageSize < total` 时为 `true`），不要假设请求值原样生效。Travel 列表额外支持 `encryptedWorldId` 过滤，且**不支持 `mode` Query 参数**。

## 典型调用流程

1. **创建 World**（主 Key，服务端）→ 拿到 `encryptedWorldId`。
2. **轮询构建状态**：建议每 3–5 秒调用 `/worlds/build-status`，直到 `ready` 或 `failed`。状态机：`generating` → `ready` / `failed`。只有 `ready` 才能换凭证与进房。该接口不返回 `aspectRatio`，需要 `perspective`、`uploadMode` 等创建元数据请调用 `/worlds/detail`（见 [HappyOyster-Adventure-查询World构建状态 API参考](../../raw/_short/happyoyster-adventure-query-world-build-status-a-4830e59b84023226.md)）。
3. **换取 ticket**（主 Key，服务端）：`/worlds/get-travel-credential` 返回 `tk_` 前缀凭证，`expiresIn` 固定 `1800`（30 分钟），只能成功使用一次。本接口**不创建 Travel**。未购买对应规格返回 `403007`，容量配置不可用返回 `403008`。
4. **客户端进房**：`/travels/enter-travel` 携带 `ticket` 创建 Travel，返回 RTC 入会配置。
5. **运行期轮询**：`/travels/status` 建议每 2–5 秒调用，可同时上报客户端拉流心跳。Travel 状态机：`init` → `pending` → `running` → `completed` / `failed`。`running` 时可通过 SDK `sendCommand` 实时操控。
6. **结束 Travel**：`/travels/end`。省略 `failCode` 按正常结束（`completed`，返回 `durationSec`）；进房后超过 `noStreamAutoEndTimeoutSec` 仍无推流时传 `failCode=TRAVEL_NO_STREAM_AUTO_END`，结果为 `failed` 且**不生成回放产物**。传入其它 `failCode` 返回 `400000`。可选 `userAgent` 优先于 HTTP `User-Agent`。
7. **查询产物**：Travel 为 `completed` 后调用 `/travels/artifacts`，返回 `original`、`withWatermark`、`withInstruction`、`withInstructionAndWatermark` 四路视频及 `composeStatus`（`processing` / `ready`）。原片 URL 可用是返回产物响应的前提，合成变体可能仍在 `processing`（`url=null`）。
8. **资源管理**：`/worlds`、`/travels` 分页查询；`/worlds/delete` 删除 World。

## 限制与注意事项

- **图片校验时序**：URL 首帧在异步转存后才校验，World 可能先返回 `generating` 再变为 `failed`；base64 在入口同步校验。
- **删除幂等性**：同账号下 World 已不存在时返回 `code=0`、`deleted=false`，不返回 `403001`；ID 可解析但跨账号、workspace 不匹配或非 Adventure 资源才返回 `403001`。删除后再查详情/构建状态/换凭证按资源不存在处理。删除接口不接受请求体 `userAgent`。
- **列表是轻量快照**：World 列表不返回图片、Prompt、`refWorldId` 等完整创建参数；空结果返回 `items=[]`，不是错误。
- **失败原因字段**：Travel `status=failed` 时才有 `errorCode` / `errorMessage`（如 `TRAVEL_SESSION_INIT_FAILED`），其它状态不含这两个字段；`durationSec` 在进行中、失败或时长不可解析时为 `null`。
- **凭证安全**：`ticket` 只下发给准备立即进房的客户端，不要持久化为长期访问凭证；过期或已使用需重新换取。
- **加密 ID 直接使用**：`encryptedWorldId` / `encryptedTravelId` 由服务端加密生成，无需自行解密，且必须属于当前主账号与 Adventure 模型。
- **错误码**：`code=0` 表示成功，非 0 为错误码，`message` 成功时为 `null`、`data` 失败时为 `null`。常见码：`400000` 参数非法、`401011` ticket 复用、`403001` 归属/类型不匹配、`403003` 临时 Key 调用受限接口、`403004`/`403005` 内容安全与版权校验、`403007`/`403008` 规格与容量问题。完整取值见 HappyOyster 错误码文档。

> **注意**：不要围绕"暂停/恢复"设计客户端状态机。`clientStreamStatus=PAUSED` 仅表示客户端本地暂停渲染，Adventure 服务端不存在 `paused` 状态，也不支持 HTTP `instruct`。

## 来源文档

- [HappyOyster Adventure Open API参考](../../raw/model-api-reference/world-model-api-reference/happyoyster/happyoyster-adventure-openapi-reference.md) · [官网](https://help.aliyun.com/zh/model-studio/happyoyster-adventure-openapi-reference)
- [HappyOyster-Adventure-创建World API参考](../../raw/_short/happyoyster-adventure-create-world-api-reference-b764ec539142394b.md) · [官网](https://help.aliyun.com/zh/model-studio/happyoyster-adventure-create-world-api-reference)
- [HappyOyster-Adventure-查询World构建状态 API参考](../../raw/_short/happyoyster-adventure-query-world-build-status-a-4830e59b84023226.md) · [官网](https://help.aliyun.com/zh/model-studio/happyoyster-adventure-query-world-build-status-api-reference)
- [HappyOyster-Adventure-查询Travel状态 API参考](../../raw/_short/happyoyster-adventure-query-travel-status-api-re-c8c769da81dc5895.md) · [官网](https://help.aliyun.com/zh/model-studio/happyoyster-adventure-query-travel-status-api-reference)
- [HappyOyster-Adventure-结束Travel API参考](../../raw/_short/happyoyster-adventure-end-travel-api-reference-f46d5ab187c27653.md) · [官网](https://help.aliyun.com/zh/model-studio/happyoyster-adventure-end-travel-api-reference)
- [HappyOyster-Adventure-查询World详情 API参考](../../raw/_short/happyoyster-adventure-query-world-detail-api-ref-f8cbdb13a8e701d5.md) · [官网](https://help.aliyun.com/zh/model-studio/happyoyster-adventure-query-world-detail-api-reference)
- [HappyOyster-Adventure-查询World列表 API参考](../../raw/_short/happyoyster-adventure-query-world-list-api-refer-67fcfc6f24ad12e2.md) · [官网](https://help.aliyun.com/zh/model-studio/happyoyster-adventure-query-world-list-api-reference)
- [HappyOyster-Adventure-删除World API参考](../../raw/_short/happyoyster-adventure-delete-world-api-reference-55040f62da8f233e.md) · [官网](https://help.aliyun.com/zh/model-studio/happyoyster-adventure-delete-world-api-reference)
- [HappyOyster-Adventure-客户端进入房间 API参考](../../raw/_short/happyoyster-adventure-enter-travel-api-reference-3eb107188008bbaf.md) · [官网](https://help.aliyun.com/zh/model-studio/happyoyster-adventure-enter-travel-api-reference)
- [HappyOyster-Adventure-查询Travel产物 API参考](../../raw/_short/happyoyster-adventure-query-travel-artifacts-api-ae37da872a0bc999.md) · [官网](https://help.aliyun.com/zh/model-studio/happyoyster-adventure-query-travel-artifacts-api-reference)
- [HappyOyster-Adventure-获取体验凭证 API参考](../../raw/_short/happyoyster-adventure-get-travel-credential-api--d269f4908c7288f2.md) · [官网](https://help.aliyun.com/zh/model-studio/happyoyster-adventure-get-travel-credential-api-reference)
- [HappyOyster-Adventure-查询Travel列表 API参考](../../raw/_short/happyoyster-adventure-query-travel-list-api-refe-5cc62593b2e05dc6.md) · [官网](https://help.aliyun.com/zh/model-studio/happyoyster-adventure-query-travel-list-api-reference)


