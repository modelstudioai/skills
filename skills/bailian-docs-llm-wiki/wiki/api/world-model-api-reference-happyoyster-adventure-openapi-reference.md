# world model api reference happyoyster adventure openapi reference

HappyOyster Adventure 是百炼 World Model 系列中的「世界探索」模型（应用标识 `happyoyster-1.0-adventure`），通过自然语言 Prompt + 必填首帧图创建可实时操控的 World，客户端经 RTC 进房后以 SDK `sendCommand` 实时交互。本文汇总 Adventure OpenAPI 的接口清单、鉴权分层、关键参数与状态机约束，供服务端/客户端集成时查阅。完整接口目录见 [HappyOyster Adventure Open API参考](../../raw/model-api-reference/world-model-api-reference/happyoyster/happyoyster-adventure-openapi-reference.md)。

## 模型固定能力

Adventure 入口按模型隔离，以下取值恒定，不需要（也不应）自行指定：

| 字段 | 固定值 | 说明 |
| --- | --- | --- |
| `mode` | `1` | 创建接口无需传；传入非 `1` 返回 `400000` |
| `creationModel` | `simple` | 仅支持 `simple` |
| `uploadMode` | `first_frame` | 仅支持首帧图上传 |
| `version` | `wanderV2` | 进房能力版本，须按此版本发送控制数据 |
| `aspectRatio` / `playUrl` / `previewUrl` / `scriptList` | `null` | Adventure 不使用；画幅跟随首帧图比例 |

列表类接口自动过滤为 Adventure 资源，不会返回 Directing / Acting 的 World 或 Travel。

## 接口清单与鉴权分层

所有接口共用域名模板（三地域：`cn-beijing` / `ap-southeast-1` / `us-east-1`），路径前缀统一为：

```
https://{WorkspaceId}.<region>.maas.aliyuncs.com/api/v2/apps/happyoyster-1.0-adventure/openapi/v1
```

`{WorkspaceId}` 需替换为真实 Workspace ID。

| 接口 | 方法与路径 | 鉴权 | 调用方 |
| --- | --- | --- | --- |
| 创建 World | `POST /worlds` | 仅主 API Key | 服务端 |
| 查询 World 构建状态 | `GET /worlds/build-status` | 主/临时均可 | 服务端或客户端 |
| 查询 World 详情 | `GET /worlds/detail` | 仅主 API Key | 服务端 |
| 查询 World 列表 | `GET /worlds` | 仅主 API Key | 服务端 |
| 删除 World | `POST /worlds/delete` | 仅主 API Key | 服务端 |
| 获取体验凭证 | `POST /worlds/get-travel-credential` | 仅主 API Key | 服务端 |
| 客户端进入房间 | `POST /travels/enter-travel` | 主/临时均可（以 `ticket` 校验） | 客户端 |
| 查询 Travel 状态 | `GET /travels/status` | 主/临时均可 | 服务端或客户端 |
| 结束 Travel | `POST /travels/end` | 主/临时均可 | 服务端或客户端 |
| 查询 Travel 列表 | `GET /travels` | 仅主 API Key | 服务端 |
| 查询 Travel 产物 | `GET /travels/artifacts` | 仅主 API Key | 服务端 |

主 API Key 以 `sk-` 开头，临时 API Key 以 `st-` 开头；对仅支持主 Key 的接口使用临时 Key 返回 `403003`。

> **注意**：`enter-travel` 的 `Authorization` 头仍标记为「必选」，但文档同时说明「不强制主 API Key」——实际进房授权由一次性 `ticket` 完成，API Key 只用于通道鉴权，不要把主 Key 下发到客户端。

## 标准调用链

1. **创建 World**（服务端，主 Key）→ 返回 `encryptedWorldId`。
2. **轮询构建状态**（3–5 秒一次）→ `generating` → `ready` / `failed`。
3. **换取体验凭证**（服务端，主 Key，World 必须 `ready`）→ 返回 `ticket`。
4. **客户端进房**（携带 `ticket`）→ 创建 Travel，返回 `encryptedTravelId` + `rtcConfig`。
5. **轮询 Travel 状态**（2–5 秒一次）→ `init` / `pending` / `running`，同时可上报客户端拉流心跳。
6. **结束 Travel**（主动或达到时长上限自动结束）→ `completed`。
7. **查询产物**（Travel `completed` 且原片 URL 可用）。

### 1. 创建 World

详见 [HappyOyster-Adventure-创建World API参考](../../raw/_short/happyoyster-adventure-create-world-api-reference-b764ec539142394b.md)。

| 参数 | 类型 | 必选 | 约束 |
| --- | --- | --- | --- |
| `async` | boolean | 否 | 默认 `true`；`false` 时服务端每 3s 轮询、最长 120s |
| `perspective` | string | 是 | `first_person` / `third_person`，缺失返回 `400000` |
| `prompt` | string | 是 | 中英文，非空，≤ 2000 字符 |
| `firstFrameImage` | object | 是 | `url` 与 `base64` 二选一且互斥 |
| `refWorldId` | string | 否 | 基于本账号已有 Adventure World 衍生；跨账号/跨模型返回 `403001` |
| `creationModel` / `uploadMode` | string | 否 | 仅 `simple` / `first_frame` |

首帧图约束：JPG / JPEG / PNG / WebP；单张严格小于 6 MB；必须横屏，宽/高在 **1.5–2.0** 之间（画面比例跟随该图）；内容安全或版权/IP 校验不通过返回 `403004` / `403005`。

```bash
curl --location 'https://{WorkspaceId}.cn-beijing.maas.aliyuncs.com/api/v2/apps/happyoyster-1.0-adventure/openapi/v1/worlds' \
  -H "Authorization: Bearer $DASHSCOPE_API_KEY" \
  -H 'Content-Type: application/json' \
  -d '{
    "async": true,
    "perspective": "third_person",
    "prompt": "第三人称跟拍：骑手驾驶雪地摩托驶向雪山针叶林……",
    "firstFrameImage": { "url": "https://example.com/first-frame.png" }
  }'
```

> **注意**：同步模式（`async=false`）并非严格同步——超过 120s 未完成时会返回 `generating` 并降级为异步，客户端必须保留轮询逻辑。另外 `url` 形式的图片在异步转存后才校验真实格式/大小/宽高比，World 可能先 `generating` 再转 `failed`；`base64`（推荐完整 data URI）在创建入口即同步校验，可更早暴露参数错误。

### 2. 构建状态与详情

[HappyOyster-Adventure-查询World构建状态 API参考](../../raw/_short/happyoyster-adventure-query-world-build-status-a-4830e59b84023226.md) 返回 `encryptedWorldId`、`status`（`generating` / `ready` / `failed`）、`firstFrame`；`name` 与 `mode` 仅在 `ready` 时返回。

需要 `prompt`、`perspective`、`uploadMode`、`refWorldId`、`firstFrameImage`、`createdAt` / `updatedAt` 等完整创建元数据时，改用 `GET /worlds/detail`（仅主 Key）。列表接口只返回轻量快照（ID、名称、状态、视角、创建时间等），不含图片与 Prompt。

> **注意**：构建状态接口**不返回** `aspectRatio`，World 详情中的 `aspectRatio` 也固定为 `null`。不要从任一接口读取画幅，播放器比例应跟随首帧图。

### 3. 体验凭证与进房

[HappyOyster-Adventure-获取体验凭证 API参考](../../raw/_short/happyoyster-adventure-get-travel-credential-api--d269f4908c7288f2.md) 只校验 World 归属、状态与规格，**不创建 Travel**：

- 请求体仅 `encryptedWorldId`；World 必须属于当前主账号且 `ready`。
- 返回 `ticket`（`tk_` 前缀）、`expiresIn` 固定 `1800`（30 分钟）、`encryptedWorldId`。
- `ticket` 一次性：过期或已使用需重新换取；重复使用在进房时返回 `401011`。
- 未购买对应规格返回 `403007`；容量配置暂不可用返回 `403008`。
- 只下发给准备立即进房的客户端，不要持久化为长期凭证。

进房 `POST /travels/enter-travel`：

| 参数 | 类型 | 必选 | 说明 |
| --- | --- | --- | --- |
| `ticket` | string | 是 | 未过期、未使用 |
| `maxExperienceTimeSec` | integer | 否 | 默认 `60`，仅 `60` / `90` / `120` |

响应关键字段：`encryptedTravelId`、`rtcConfig`（`channelId` / `appId` / `token` / `userId`，`userId` 固定 `user_1`）、`firstFrame`、`version=wanderV2`、`noStreamAutoEndTimeoutSec`（默认 30，以实际响应为准）、服务端实际采用的 `maxExperienceTimeSec`。

> **注意**：`maxExperienceTimeSec` 必须是 JSON 整数，字符串 `"60"` 或非法档位返回 `400000`。`rtcConfig` 为 `null` 表示暂无可用推流频道，客户端不得据此开始播放；若进房后超过 `noStreamAutoEndTimeoutSec` 仍未进入推流态，应调用结束接口并传 `failCode=TRAVEL_NO_STREAM_AUTO_END`。

### 4. Travel 状态与心跳上报

`GET /travels/status?encryptedTravelId=...`，建议 2–5 秒轮询。可选携带 `clientStreamStatus`（大小写不敏感，无法识别的值被忽略）与配套的 `clientStreamStatusTimeMs`（毫秒时间戳）上报客户端状态：`DISCONNECTED` / `CONNECTING` / `CONNECTED` / `PLAYING` / `BUFFERING` / `PAUSED` / `RECONNECTING`。

响应区分两类状态：

- `status`（Travel 生命周期）：`init` → `pending` → `running` → `completed` / `failed`。
- `rtcStatus`（服务端推流状态，如 `PUSHING`），与客户端上报值语义不同。
- `characterActions` / `environmentActions`：当前世界可用动作池（如 `dash`、`jump`、`crouch`、`attack`、`ride_motorcycle`、`enter_exit_car`），用于驱动 UI 与 `sendCommand`。
- `failed` 时携带 `errorCode` / `errorMessage`（如 `TRAVEL_SESSION_INIT_FAILED`）。

> **注意**：Adventure **没有 `paused` 状态**，不要围绕暂停/恢复构建状态机；`clientStreamStatus=PAUSED` 仅表示客户端暂停渲染。Adventure 也不支持 HTTP `instruct`，`userInstructions` 通常为 `null` 或 `[]`，探索动作不会回显到该字段，应忽略。

### 5. 结束 Travel

`POST /travels/end`，请求体：`encryptedTravelId`（必选）、`failCode`（可选，当前仅支持 `TRAVEL_NO_STREAM_AUTO_END`，其它值返回 `400000`）、`userAgent`（可选，非空字符串，优先于 HTTP `User-Agent`）。

- 省略 `failCode` → `status=completed`，返回 `endedAt`、`durationSec`。
- 传 `TRAVEL_NO_STREAM_AUTO_END` → `status=failed`，`durationSec=null`，**不生成回放产物**。
- 达到 `maxExperienceTimeSec` 时服务端自动结束。
- 前置条件：Travel 尚未进入终态且处于可结束状态。

### 6. 查询产物

`GET /travels/artifacts?encryptedTravelId=...`（仅主 Key，Travel 须 `completed` 且原片 URL 可用）。返回 `composeStatus`（`processing` / `ready`）与四路视频，每路含 `url` / `status` / `resolution` / `durationSec`：

| 变体 | 含义 |
| --- | --- |
| `original` | 录制原片（示例 `resolution=720p`） |
| `withWatermark` | 仅水印 |
| `withInstruction` | **探索交互贴图版** |
| `withInstructionAndWatermark` | 交互贴图 + 水印，**对外交付推荐** |

> **注意**：Adventure 的 `withInstruction` 语义与字面直觉不同——它是探索交互贴图版，**不是文本指令字幕版**（参见 [HappyOyster-Adventure-查询Travel产物 API参考](../../raw/_short/happyoyster-adventure-query-travel-artifacts-api-ae37da872a0bc999.md)）。合成是异步的：`composeStatus=processing` 时原片可能已 `ready` 而三个变体 `url=null`，需继续轮询而非直接判失败。

## 分页与资源管理

World 列表 / Travel 列表共用分页规则：

- `page` 默认 `1`，`<=0` 按 `1`；`pageSize` 默认 `20`，`<=0` 按 `20`，`>100` 按 `100`。
- `status` 筛选：未知值**不报错**，按不筛选处理。
- Travel 列表额外支持 `encryptedWorldId` 过滤；**不支持 `mode` Query 参数**。World 列表的 `mode` 无需传入，传入非 `1` 返回 `400000`。
- 翻页依据响应中的 `pagination.pageSize` 与 `hasMore`（`page × pageSize < total` 为 `true`），不要假设请求值原样生效；空结果返回 `items=[]`，不是错误。
- Travel 列表中仅 `status=failed` 的条目携带 `errorCode` / `errorMessage`；`durationSec` 在进行中、失败或不可解析时为 `null`。

删除 World：`POST /worlds/delete`，请求体仅 `encryptedWorldId`，**不接受 `userAgent`**。

> **注意**：删除是幂等的——同账号下 World 已不存在时返回 `code=0` 且 `deleted=false`，而非 `403001`；只有 ID 可解析但跨账号、workspace 不匹配或资源非 Adventure World 时才返回 `403001`。删除后继续调用详情、构建状态或换凭证会按资源不存在处理。

## 常见错误码速查

| 错误码 | 典型触发场景 |
| --- | --- |
| `400000` | 缺少 `perspective`、`prompt` 空/超 2000 字符、`mode` 非 `1`、非法 `maxExperienceTimeSec` 档位或字符串、不支持的 `failCode` |
| `403001` | 跨主账号、workspace 不匹配、资源不属于 Adventure 模型（含 `refWorldId`） |
| `403003` | 对仅支持主 Key 的接口使用临时 API Key（`st-`） |
| `403004` / `403005` | 首帧图内容安全 / 版权与 IP 校验不通过 |
| `403007` / `403008` | 未购买 World 对应规格 / 容量配置暂不可用 |
| `401011` | `ticket` 已被成功使用 |
| `TRAVEL_NO_STREAM_AUTO_END` | 进房后超时未推流的失败结束（无产物） |
| `TRAVEL_SESSION_INIT_FAILED` | 会话/推理资源分配失败 |

Travel 级 `errorCode` 与 HTTP 返回码 `code` 是两套体系：`code=0` 仍可能对应 `data.status=failed`，务必分别判断。

## 集成检查清单

- 主 Key 只留在服务端；客户端仅持有 `ticket` 与临时 Key。
- 创建后必须实现轮询（含同步模式超时降级分支），并处理 `generating → failed`。
- 首帧图优先用 `base64` 做入口同步校验，或确保 URL 可被服务端访问且满足横屏 1.5–2.0 比例。
- 进房后按 `version=wanderV2` 通过 SDK `sendCommand` 发送控制数据，动作取自状态接口的动作池。
- 实现无推流超时兜底结束，并在 UI 上区分「正常结束有产物」与「失败结束无产物」。
- 产物交付前确认 `composeStatus=ready` 与目标变体 `status=ready`。

## 来源文档

- [HappyOyster Adventure Open API参考](../../raw/model-api-reference/world-model-api-reference/happyoyster/happyoyster-adventure-openapi-reference.md) · [官网](https://help.aliyun.com/zh/model-studio/happyoyster-adventure-openapi-reference)
- [HappyOyster-Adventure-创建World API参考](../../raw/_short/happyoyster-adventure-create-world-api-reference-b764ec539142394b.md) · [官网](https://help.aliyun.com/zh/model-studio/happyoyster-adventure-create-world-api-reference)
- [HappyOyster-Adventure-获取体验凭证 API参考](../../raw/_short/happyoyster-adventure-get-travel-credential-api--d269f4908c7288f2.md) · [官网](https://help.aliyun.com/zh/model-studio/happyoyster-adventure-get-travel-credential-api-reference)
- [HappyOyster-Adventure-客户端进入房间 API参考](../../raw/_short/happyoyster-adventure-enter-travel-api-reference-3eb107188008bbaf.md) · [官网](https://help.aliyun.com/zh/model-studio/happyoyster-adventure-enter-travel-api-reference)
- [HappyOyster-Adventure-查询World构建状态 API参考](../../raw/_short/happyoyster-adventure-query-world-build-status-a-4830e59b84023226.md) · [官网](https://help.aliyun.com/zh/model-studio/happyoyster-adventure-query-world-build-status-api-reference)
- [HappyOyster-Adventure-查询World详情 API参考](../../raw/_short/happyoyster-adventure-query-world-detail-api-ref-f8cbdb13a8e701d5.md) · [官网](https://help.aliyun.com/zh/model-studio/happyoyster-adventure-query-world-detail-api-reference)
- [HappyOyster-Adventure-查询Travel状态 API参考](../../raw/_short/happyoyster-adventure-query-travel-status-api-re-c8c769da81dc5895.md) · [官网](https://help.aliyun.com/zh/model-studio/happyoyster-adventure-query-travel-status-api-reference)
- [HappyOyster-Adventure-结束Travel API参考](../../raw/_short/happyoyster-adventure-end-travel-api-reference-f46d5ab187c27653.md) · [官网](https://help.aliyun.com/zh/model-studio/happyoyster-adventure-end-travel-api-reference)
- [HappyOyster-Adventure-查询World列表 API参考](../../raw/_short/happyoyster-adventure-query-world-list-api-refer-67fcfc6f24ad12e2.md) · [官网](https://help.aliyun.com/zh/model-studio/happyoyster-adventure-query-world-list-api-reference)
- [HappyOyster-Adventure-查询Travel列表 API参考](../../raw/_short/happyoyster-adventure-query-travel-list-api-refe-5cc62593b2e05dc6.md) · [官网](https://help.aliyun.com/zh/model-studio/happyoyster-adventure-query-travel-list-api-reference)
- [HappyOyster-Adventure-删除World API参考](../../raw/_short/happyoyster-adventure-delete-world-api-reference-55040f62da8f233e.md) · [官网](https://help.aliyun.com/zh/model-studio/happyoyster-adventure-delete-world-api-reference)
- [HappyOyster-Adventure-查询Travel产物 API参考](../../raw/_short/happyoyster-adventure-query-travel-artifacts-api-ae37da872a0bc999.md) · [官网](https://help.aliyun.com/zh/model-studio/happyoyster-adventure-query-travel-artifacts-api-reference)


