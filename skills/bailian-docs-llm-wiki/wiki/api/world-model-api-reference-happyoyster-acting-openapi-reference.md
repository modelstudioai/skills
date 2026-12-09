# world model api reference happyoyster acting openapi reference

HappyOyster Acting 是百炼 World Model 中的角色演绎模式（`mode=3`），通过自然语言 Prompt 加首帧图创建可交互的虚拟角色世界，并以 RTC 实时推流方式向客户端输出画面。本页汇总 Acting OpenAPI 的全部接口、鉴权分层、关键参数与调用时序，供服务端与客户端开发者集成参考。完整接口清单见 [HappyOyster Acting Open API参考](../../raw/model-api-reference/world-model-api-reference/happyoyster/happyoyster-acting-openapi-reference.md)。

## 模型与固定约束

Acting 入口为 `happyoyster-1.0-acting`，以下字段由服务端固定，无需（也不应）自行指定：

| 字段 | 固定值 | 说明 |
| --- | --- | --- |
| `mode` | `3` | 传入非 `3` 返回 `400000`；列表接口已按模型隔离 |
| `creationModel` | `simple` | 无 ScriptList 子模式判断 |
| `uploadMode` | `first_frame` | 仅支持首帧图上传 |
| `version` | `actingV2` | 进房响应返回，暂停/恢复等接口要求该版本 |
| `perspective` / `layout` / `narrative` / `scriptList` | `null` | Acting 不接受这些创建参数 |
| `playUrl` | `null` | 暂不可用，播放依赖 `rtcConfig` |

## 接入地址

所有接口路径统一前缀 `/api/v2/apps/happyoyster-1.0-acting/openapi/v1`，域名按地域区分：

- 新加坡：`https://{WorkspaceId}.ap-southeast-1.maas.aliyuncs.com`
- 美国（弗吉尼亚）：`https://{WorkspaceId}.us-east-1.maas.aliyuncs.com`

`{WorkspaceId}` 需替换为真实 Workspace ID。请求头统一使用 `Authorization: Bearer $DASHSCOPE_API_KEY`，POST 接口须带 `Content-Type: application/json`。

## 鉴权分层

Acting 接口分为两类权限，混用会直接失败：

**仅主 API Key（`sk-` 开头）**——临时 Key（`st-` 开头）调用返回 `403003`：

- 创建 World、获取体验凭证
- 查询 World 详情 / World 列表 / 删除 World
- 查询 Travel 列表 / Travel 产物

**主 Key 或临时 Key 均可**：

- 查询 World 构建状态
- 客户端进入房间（以 `ticket` 完成校验）
- 查询 Travel 状态、暂停、恢复、结束、发送文本过程指令

因此推荐架构是：资源管理与产物拉取放在服务端，进房与运行期控制交给客户端。详见 [HappyOyster-Acting-获取体验凭证 API参考](../../raw/_short/happyoyster-acting-get-travel-credential-api-ref-dfc7dc5832959ca8.md)。

## 标准调用时序

```
创建World (async=true) → encryptedWorldId
   ↓ 轮询 build-status（3–5s）直到 ready
获取体验凭证 → ticket（tk_ 前缀，1800s，一次性）
   ↓ 服务端下发给客户端
enter-travel → encryptedTravelId + rtcConfig + aspectRatio
   ↓ RTC 入会拉流；每 2–5s 查询 status（可携带心跳）
instruct / pause / resume（按需）
   ↓
end → completed（正常）或 failed（无推流超时）
   ↓
artifacts → original / withWatermark / withInstruction / withInstructionAndWatermark
```

### 1. 创建 World

`POST .../worlds`，参数要点见 [HappyOyster-Acting-创建World API参考](../../raw/_short/happyoyster-acting-create-world-api-reference-47f1f4ec26522c7d.md)：

| 参数 | 类型 | 必选 | 说明 |
| --- | --- | --- | --- |
| `prompt` | string | 是 | 角色/场景/演绎目标描述，非空，≤2000 字符 |
| `firstFrameImage` | object | 是 | `url` 或 `base64`（完整 data URI），配 `referenceType`（如 `default`） |
| `async` | boolean | 否 | 默认 `true`；`false` 时服务端每 3s 轮询、最长 120s，超时降级为异步 |
| `resolution` | string | 否 | `480p`（默认）/ `720p` |
| `aspectRatio` | string | 否 | `9:16`（默认竖屏）/ `16:9`，建议与首帧图方向一致 |

横屏必须显式传 `aspectRatio=16:9`。缺失或超限的 `prompt` 返回 `400000`。

### 2. 轮询构建状态

`GET .../worlds/build-status?encryptedWorldId=...`，返回 `status`（`generating` / `ready` / `failed`）、`firstFrame`，`ready` 时附带 `name` 与 `mode`。只有 `ready` 才能换凭证与进房。URL 图片异步转存校验失败可能导致 `generating → failed`。该接口不返回 `aspectRatio`，播放器方向以进房响应为准，参见 [HappyOyster-Acting-查询World构建状态 API参考](../../raw/_short/happyoyster-acting-query-world-build-status-api--5436f98af63bbe85.md)。

### 3. 换取凭证与进房

- `POST .../worlds/get-travel-credential`，body 仅 `encryptedWorldId`；返回 `ticket`、`expiresIn=1800`。此接口**不创建 Travel**，只校验归属、状态与规格（规格未开通返回 `403007`）。
- `POST .../travels/enter-travel`，body 仅 `ticket`；成功即创建 Travel，返回 `encryptedTravelId`、`rtcConfig`（`channelId` / `appId` / `token` / `userId=user_1`）、`version=actingV2`、`aspectRatio`、`noStreamAutoEndTimeoutSec`（示例 30）。同一 ticket 复用返回 `401011`。

> **注意**：Acting 进房不消费 `maxExperienceTimeSec`，请勿传入；传入非法档位会在模型分流前返回 `400000`，响应中该字段固定为 `null`。`rtcConfig` 为 `null` 时表示无可用推流频道，客户端不得据此开始播放。

### 4. 运行期控制

| 操作 | 方法与路径 | 前置状态 | 关键参数 |
| --- | --- | --- | --- |
| 查询状态 | `GET .../travels/status` | 任意 | `encryptedTravelId`；可选 `clientStreamStatus`、`clientStreamStatusTimeMs` |
| 发送指令 | `POST .../travels/instruct` | `running` / `paused` | `content`（≤2000 字符）、`clientRequestId` |
| 暂停 | `POST .../travels/pause` | `running` | `encryptedTravelId`、`userAgent` |
| 恢复 | `POST .../travels/resume` | `paused` | 同上 |
| 结束 | `POST .../travels/end` | 非终态 | 可选 `failCode=TRAVEL_NO_STREAM_AUTO_END` |

状态查询同时承担心跳上报职责，`clientStreamStatus` 大小写不敏感，取值 `DISCONNECTED` / `CONNECTING` / `CONNECTED` / `PLAYING` / `BUFFERING` / `PAUSED` / `RECONNECTING`，无法识别的值被忽略；响应含 `rtcStatus`、`userInstructions`、`chapters` 等。客户端 `PAUSED` 与服务端 `pause` 语义不同，不要混淆。

指令接口的 `clientRequestId` 是**计费幂等键**，推荐 `[A-Za-z0-9_-]{1,32}`；缺省或格式不符不会报参数错误，服务端回退网关 `request_id` 或随机键。它只保证计费去重，不保证指令仅执行一次。内容安全拦截返回 `403004`。细节见 [HappyOyster-Acting-发送文本过程指令 API参考](../../raw/_short/happyoyster-acting-instruct-travel-api-reference-5c29e8efed3870dd.md)。

> **注意**：暂停是异步确认过程，存在约 3 秒状态屏障。收到 `status=paused` 的成功响应后，若需立即恢复或执行依赖暂停态的操作，仍应轮询状态查询直至确认为 `paused`，参见 [HappyOyster-Acting-暂停Travel API参考](../../raw/_short/happyoyster-acting-pause-travel-api-reference-65ff563386f561f7.md)。在 `paused` 下发送指令只会被接受，**不会自动恢复** Travel。

### 5. 结束与产物

正常结束返回 `status=completed`、`endedAt`、`durationSec`；带 `failCode=TRAVEL_NO_STREAM_AUTO_END` 结束返回 `status=failed` 且**不生成回放产物**，`durationSec` 为 `null`。传入其他 `failCode` 返回 `400000`。

产物查询 `GET .../travels/artifacts?encryptedTravelId=...` 要求 Travel 为 `completed` 且原片 URL 可用，返回 `composeStatus`（`processing` / `ready`）与四路视频：

- `original`：录制原片，带 `resolution`
- `withWatermark`：加水印
- `withInstruction`：叠加用户过程指令
- `withInstructionAndWatermark`：指令 + 水印，**对外交付推荐此版本**

合成未完成时相应变体 `url=null`、`status=processing`，需继续轮询。见 [HappyOyster-Acting-查询Travel产物 API参考](../../raw/_short/happyoyster-acting-query-travel-artifacts-api-re-af546d869e863975.md)。

## 资源管理接口

- **World 详情** `GET .../worlds/detail`：回显完整创建参数。其中 `eventStyle` 为兼容字段（通常映射为 `first_frame`），不是创建参数，客户端不应主动回传。构建进度轮询请用 build-status，不要用 detail。
- **World 列表** `GET .../worlds`：`page`（默认 1）、`pageSize`（默认 20，上限 100）、`status` 筛选；越界值自动纠正，未知 `status` 不筛选。
- **删除 World** `POST .../worlds/delete`：body 仅 `encryptedWorldId`，**不接受 `userAgent`**。同账号下资源已不存在时幂等返回 `code=0, deleted=false`；跨账号、workspace 不匹配或非 Acting 资源返回 `403001`。
- **Travel 列表** `GET .../travels`：分页参数同上，可按 `status`（`init` / `pending` / `running` / `failed` / `completed`）与 `encryptedWorldId` 筛选，不支持 `mode` Query 参数。

> **注意**：Travel 列表的状态枚举不含 `paused`，而暂停/恢复接口明确存在 `paused` 态。按暂停态过滤 Travel 时不要依赖列表 `status` 参数，应以 [HappyOyster-Acting-查询Travel状态 API参考](../../raw/_short/happyoyster-acting-query-travel-status-api-refer-bb36f15c26e6c92c.md) 的单条查询结果为准。

## 限制与注意事项

- **轮询节奏**：World 构建 3–5 秒一次；Travel 状态 2–5 秒一次。同步创建最长阻塞 120 秒后降级异步，客户端必须实现轮询兜底。
- **ticket 生命周期**：1800 秒、仅可成功使用一次，过期或已用需重新换取；只下发给准备立即进房的客户端，禁止持久化为长期凭证。删除 World 后已签发未使用的 ticket 在进房时仍会重新校验并失败。
- **画幅一致性**：`aspectRatio` 在创建时确定，暂停与恢复均不改变；播放器方向以进房响应为唯一依据。
- **终态不可写**：`completed` / `failed` 的 Travel 不能恢复、不能发指令。
- **常见错误码**：`400000` 参数非法、`401011` ticket 重复使用、`403001` 资源归属/类型不匹配、`403003` 临时 Key 调用受限接口、`403004` 内容安全拦截、`403007` 规格未开通。Travel 级失败原因见响应中的 `errorCode` / `errorMessage`（如 `TRAVEL_SESSION_INIT_FAILED`、`TRAVEL_NO_STREAM_AUTO_END`）。
- **版本标识**：运行期接口可传 `userAgent`（如 `HappyOyster-Web/1.2.0`），优先于 HTTP `User-Agent`，用于 SDK 与平台统计。

## 来源文档

- [HappyOyster Acting Open API参考](../../raw/model-api-reference/world-model-api-reference/happyoyster/happyoyster-acting-openapi-reference.md) · [官网](https://help.aliyun.com/zh/model-studio/happyoyster-acting-openapi-reference)
- [HappyOyster-Acting-创建World API参考](../../raw/_short/happyoyster-acting-create-world-api-reference-47f1f4ec26522c7d.md) · [官网](https://help.aliyun.com/zh/model-studio/happyoyster-acting-create-world-api-reference)
- [HappyOyster-Acting-查询World构建状态 API参考](../../raw/_short/happyoyster-acting-query-world-build-status-api--5436f98af63bbe85.md) · [官网](https://help.aliyun.com/zh/model-studio/happyoyster-acting-query-world-build-status-api-reference)
- [HappyOyster-Acting-获取体验凭证 API参考](../../raw/_short/happyoyster-acting-get-travel-credential-api-ref-dfc7dc5832959ca8.md) · [官网](https://help.aliyun.com/zh/model-studio/happyoyster-acting-get-travel-credential-api-reference)
- [HappyOyster-Acting-客户端进入房间 API参考](../../raw/_short/happyoyster-acting-enter-travel-api-reference-56ea4df0a872fdb7.md) · [官网](https://help.aliyun.com/zh/model-studio/happyoyster-acting-enter-travel-api-reference)
- [HappyOyster-Acting-查询Travel状态 API参考](../../raw/_short/happyoyster-acting-query-travel-status-api-refer-bb36f15c26e6c92c.md) · [官网](https://help.aliyun.com/zh/model-studio/happyoyster-acting-query-travel-status-api-reference)
- [HappyOyster-Acting-恢复Travel API参考](../../raw/_short/happyoyster-acting-resume-travel-api-reference-e2cfa0a73db72db0.md) · [官网](https://help.aliyun.com/zh/model-studio/happyoyster-acting-resume-travel-api-reference)
- [HappyOyster-Acting-暂停Travel API参考](../../raw/_short/happyoyster-acting-pause-travel-api-reference-65ff563386f561f7.md) · [官网](https://help.aliyun.com/zh/model-studio/happyoyster-acting-pause-travel-api-reference)
- [HappyOyster-Acting-结束Travel API参考](../../raw/_short/happyoyster-acting-end-travel-api-reference-07665d664cc3dbc3.md) · [官网](https://help.aliyun.com/zh/model-studio/happyoyster-acting-end-travel-api-reference)
- [HappyOyster-Acting-发送文本过程指令 API参考](../../raw/_short/happyoyster-acting-instruct-travel-api-reference-5c29e8efed3870dd.md) · [官网](https://help.aliyun.com/zh/model-studio/happyoyster-acting-instruct-travel-api-reference)
- [HappyOyster-Acting-查询World详情 API参考](../../raw/_short/happyoyster-acting-query-world-detail-api-refere-e3d3323e9887a0c6.md) · [官网](https://help.aliyun.com/zh/model-studio/happyoyster-acting-query-world-detail-api-reference)
- [HappyOyster-Acting-查询World列表 API参考](../../raw/_short/happyoyster-acting-query-world-list-api-referenc-3550b0de031bc3dc.md) · [官网](https://help.aliyun.com/zh/model-studio/happyoyster-acting-query-world-list-api-reference)
- [HappyOyster-Acting-删除World API参考](../../raw/_short/happyoyster-acting-delete-world-api-reference-e7a48c5a6f87668c.md) · [官网](https://help.aliyun.com/zh/model-studio/happyoyster-acting-delete-world-api-reference)
- [HappyOyster-Acting-查询Travel产物 API参考](../../raw/_short/happyoyster-acting-query-travel-artifacts-api-re-af546d869e863975.md) · [官网](https://help.aliyun.com/zh/model-studio/happyoyster-acting-query-travel-artifacts-api-reference)
- [HappyOyster-Acting-查询Travel列表 API参考](../../raw/_short/happyoyster-acting-query-travel-list-api-referen-643c3b55678ff459.md) · [官网](https://help.aliyun.com/zh/model-studio/happyoyster-acting-query-travel-list-api-reference)


