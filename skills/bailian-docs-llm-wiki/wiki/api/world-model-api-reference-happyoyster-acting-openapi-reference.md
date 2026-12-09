# world model api reference happyoyster acting openapi reference

HappyOyster Acting 是百炼 World Model 系列中的角色演绎模型（`happyoyster-1.0-acting`），通过自然语言 Prompt 加首帧图创建可实时交互的 World，客户端经 RTC 拉流观看角色表演，并可用文本指令持续驱动画面生成。本文汇总 Acting OpenAPI 的接口清单、鉴权分层、关键参数与状态机约束，便于服务端与客户端分工集成。完整接口目录见 [HappyOyster Acting Open API参考](../../raw/model-api-reference/world-model-api-reference/happyoyster/happyoyster-acting-openapi-reference.md)。

## 模型与固定规格

Acting 入口已按模型隔离，多数模式参数无需传入：

| 字段 | 取值 | 说明 |
| --- | --- | --- |
| `mode` | `3` | 服务端写入；显式传非 `3` 返回 `400000` |
| `creationModel` | `simple` | Acting 仅支持该子模式，无 ScriptList 分支 |
| `uploadMode` | `first_frame` | 仅支持首帧图上传 |
| `version` | `actingV2` | 进房响应固定返回，暂停/恢复依赖此版本 |
| `perspective` / `layout` / `narrative` / `scriptList` | `null` | Acting 不接受这些创建参数 |

## 接入地址

所有接口路径前缀为 `/api/v2/apps/happyoyster-1.0-acting/openapi/v1`，域名需替换真实 Workspace ID：

- 新加坡：`https://{WorkspaceId}.ap-southeast-1.maas.aliyuncs.com`
- 美国（弗吉尼亚）：`https://{WorkspaceId}.us-east-1.maas.aliyuncs.com`

请求头统一使用 `Authorization: Bearer $DASHSCOPE_API_KEY`；POST 接口须带 `Content-Type: application/json`。

## 鉴权分层

Acting 接口分为两类权限，直接决定调用方是服务端还是客户端：

**仅主 API Key（`sk-` 开头）**，临时 Key（`st-`）返回 `403003`：

- 创建 World、获取体验凭证
- 查询 World 详情 / World 列表 / 删除 World
- 查询 Travel 列表 / Travel 产物

**主 Key 或临时 Key 均可**：

- 查询 World 构建状态
- 客户端进入房间（以 `ticket` 完成进房校验）
- 查询 Travel 状态、暂停、恢复、结束、发送文本过程指令

> **注意**：不要把「查询类接口一律需要主 Key」当作通用规则。[HappyOyster-Acting-查询World构建状态 API参考](../../raw/_short/happyoyster-acting-query-world-build-status-api--5436f98af63bbe85.md) 明确允许临时 Key，而 World 详情/列表则强制主 Key，两者不可混用。

## 标准调用链路

1. **创建 World**（服务端，主 Key）→ 立即拿到 `encryptedWorldId`。
2. **轮询构建状态** → `generating` → `ready`（或 `failed`）。
3. **换取体验凭证**（服务端，主 Key）→ 得到一次性 `ticket`，安全下发客户端。
4. **客户端进入房间** → 此时才真正创建 Travel，返回 `encryptedTravelId` 与 `rtcConfig`。
5. **运行期**：查询 Travel 状态 + 发送文本指令 + 暂停/恢复。
6. **结束 Travel** → `completed` 后查询产物。

### 创建 World

`POST /worlds`，详见 [HappyOyster-Acting-创建World API参考](../../raw/_short/happyoyster-acting-create-world-api-reference-47f1f4ec26522c7d.md)。

| 参数 | 类型 | 必填 | 说明 |
| --- | --- | --- | --- |
| `prompt` | string | 是 | 角色、场景与演绎目标描述，非空且 ≤ 2000 字符 |
| `firstFrameImage` | object | 是 | `url` 或 `base64`（完整 data URI），配 `referenceType` |
| `async` | boolean | 否 | 默认 `true`；`false` 时服务端每 3s 轮询、最长 120s，超时降级为异步 |
| `resolution` | string | 否 | `480p`（默认）/ `720p` |
| `aspectRatio` | string | 否 | `9:16`（默认，竖屏）/ `16:9`（横屏），建议与首帧方向一致 |

```bash
curl --location 'https://{WorkspaceId}.ap-southeast-1.maas.aliyuncs.com/api/v2/apps/happyoyster-1.0-acting/openapi/v1/worlds' \
  -H "Authorization: Bearer $DASHSCOPE_API_KEY" \
  -H 'Content-Type: application/json' \
  -d '{
    "async": true,
    "prompt": "客厅沙发上的轻松对谈，角色自然看向镜头",
    "resolution": "480p",
    "aspectRatio": "9:16",
    "firstFrameImage": {"url": "https://example.com/frame.png", "referenceType": "default"}
  }'
```

### 构建状态与凭证

- `GET /worlds/build-status?encryptedWorldId=...`：返回 `status`（`generating`/`ready`/`failed`）、`firstFrame`；`name`、`mode` 仅在 `ready` 时返回。建议 3–5 秒轮询一次。URL 图片异步转存校验失败会导致 World 由 `generating` 转 `failed`。
- `POST /worlds/get-travel-credential`：入参仅 `encryptedWorldId`，返回 `ticket`（`tk_` 前缀）与 `expiresIn=1800`。该接口只校验归属、状态与规格，**不创建 Travel**；规格未开通返回 `403007`。参见 [HappyOyster-Acting-获取体验凭证 API参考](../../raw/_short/happyoyster-acting-get-travel-credential-api-ref-dfc7dc5832959ca8.md)。

### 进入房间

`POST /travels/enter-travel`，请求体仅 `ticket`。响应关键字段：

- `encryptedTravelId`：后续所有 Travel 操作的句柄
- `rtcConfig`：`channelId` / `appId` / `token` / `userId`（固定 `user_1`）；为 `null` 时不得开始播放
- `aspectRatio`：播放器方向的唯一权威来源
- `noStreamAutoEndTimeoutSec`：示例值 `30`，无推流自动结束的等待窗口
- `playUrl` 固定 `null`，`maxExperienceTimeSec` 为 `null`

> **注意**：Acting 进房不消费 `maxExperienceTimeSec`，请勿传入；传入非法档位会在模型分流前返回 `400000`。同一 `ticket` 二次使用返回 `401011`。另外，构建状态接口不返回 `aspectRatio`，不要用它推断画幅，应以 [HappyOyster-Acting-客户端进入房间 API参考](../../raw/_short/happyoyster-acting-enter-travel-api-reference-56ea4df0a872fdb7.md) 的响应为准。

## 运行期控制

| 操作 | 方法与路径 | 前置状态 | 结果状态 |
| --- | --- | --- | --- |
| 查询状态 | `GET /travels/status` | 任意 | — |
| 暂停 | `POST /travels/pause` | `running` | `paused` |
| 恢复 | `POST /travels/resume` | 已确认 `paused` | `running` |
| 文本指令 | `POST /travels/instruct` | `running` 或 `paused` | 不变 |
| 结束 | `POST /travels/end` | 未进入终态 | `completed` / `failed` |

**状态查询**支持顺带上报客户端心跳：`clientStreamStatus`（`DISCONNECTED`/`CONNECTING`/`CONNECTED`/`PLAYING`/`BUFFERING`/`PAUSED`/`RECONNECTING`，大小写不敏感，无法识别的值被忽略）与配套的 `clientStreamStatusTimeMs`。响应含 `rtcStatus`、`userInstructions`、`chapters` 等，建议 2–5 秒轮询。

**文本指令**：`content` 必填、≤ 2000 字符；`clientRequestId` 为计费幂等键，推荐 `[A-Za-z0-9_-]{1,32}`，重试复用同值可避免重复计费。缺省或格式不符不会报参数错误，服务端回退网关 `request_id` 或随机键。内容安全拦截返回 `403004`。

> **注意**：`clientRequestId` 只做计费去重，**不保证指令仅执行一次**；且在 `paused` 状态发送指令只会被接受，不会自动恢复 Travel，必须另行调用恢复接口。详见 [HappyOyster-Acting-发送文本过程指令 API参考](../../raw/_short/happyoyster-acting-instruct-travel-api-reference-5c29e8efed3870dd.md)。

**暂停/恢复**：暂停确认是异步过程，通常存在约 3 秒状态屏障。收到 `code=0` 后若要立即恢复或执行依赖暂停态的操作，应继续轮询状态直到实际为 `paused`。已结束或失败的 Travel 不可恢复；暂停与恢复均不改变 `aspectRatio`。

**结束**：省略 `failCode` 按正常结束处理，返回 `completed`、`endedAt`、`durationSec`；传 `failCode=TRAVEL_NO_STREAM_AUTO_END` 表示进房后超过 `noStreamAutoEndTimeoutSec` 仍无推流，返回 `failed` 且**不生成回放产物**。其他 `failCode` 值返回 `400000`。

## 管理与产物接口

- `GET /worlds/detail`：返回完整元数据与可回显创建参数。其中 `eventStyle` 是兼容字段（通常回显 `first_frame`），不是创建参数，客户端不应主动回传。构建进度轮询请用 build-status，不要用 detail。
- `GET /worlds`：分页列表，`page` 默认 1（≤0 归一为 1），`pageSize` 默认 20（≤0 归一为 20，>100 截断为 100），可按 `status` 筛选，未知值不筛选。
- `POST /worlds/delete`：仅接受 `encryptedWorldId`，**不接受 `userAgent`**。同账号下资源已不存在时幂等返回 `code=0, deleted=false`；跨账号、workspace 不匹配或非 Acting World 返回 `403001`。
- `GET /travels`：分页查询 Travel，可按 `status`（`init`/`pending`/`running`/`failed`/`completed`）与 `encryptedWorldId` 筛选，不支持 `mode` Query 参数。
- `GET /travels/artifacts`：要求 Travel 为 `completed` 且原片 URL 可用。返回 `composeStatus` 与四路视频：`original`、`withWatermark`、`withInstruction`、`withInstructionAndWatermark`。对外交付推荐 `withInstructionAndWatermark`；合成未完成时对应变体 `status=processing`、`url=null`。参见 [HappyOyster-Acting-查询Travel产物 API参考](../../raw/_short/happyoyster-acting-query-travel-artifacts-api-re-af546d869e863975.md)。

## 限制与注意事项

- **凭证时效**：`ticket` 有效期 1800 秒且仅能成功使用一次，只下发给准备立即进房的客户端，不得持久化为长期访问凭证。World 删除后，已签发未使用的 ticket 在进房时仍会重新校验资源可用性。
- **状态收敛**：所有写操作的目标状态都以查询接口结果为准，客户端不要凭写接口响应直接切换本地状态。
- **终态不可写**：`completed` / `failed` 的 Travel 拒绝暂停、恢复与指令写入。
- **产物差异**：只有正常结束（`completed`）才有回放产物；无推流超时结束不产出任何视频。
- **常见错误码**：`400000` 参数非法、`403001` 资源归属/类型不匹配、`403003` 临时 Key 调用了主 Key 专属接口、`403004` 内容安全拦截、`403007` 规格未开通、`401011` ticket 重复使用。完整列表见 HappyOyster 错误码文档。

## 来源文档

- [HappyOyster Acting Open API参考](../../raw/model-api-reference/world-model-api-reference/happyoyster/happyoyster-acting-openapi-reference.md) · [官网](https://help.aliyun.com/zh/model-studio/happyoyster-acting-openapi-reference)
- [HappyOyster-Acting-创建World API参考](../../raw/_short/happyoyster-acting-create-world-api-reference-47f1f4ec26522c7d.md) · [官网](https://help.aliyun.com/zh/model-studio/happyoyster-acting-create-world-api-reference)
- [HappyOyster-Acting-查询World构建状态 API参考](../../raw/_short/happyoyster-acting-query-world-build-status-api--5436f98af63bbe85.md) · [官网](https://help.aliyun.com/zh/model-studio/happyoyster-acting-query-world-build-status-api-reference)
- [HappyOyster-Acting-获取体验凭证 API参考](../../raw/_short/happyoyster-acting-get-travel-credential-api-ref-dfc7dc5832959ca8.md) · [官网](https://help.aliyun.com/zh/model-studio/happyoyster-acting-get-travel-credential-api-reference)
- [HappyOyster-Acting-客户端进入房间 API参考](../../raw/_short/happyoyster-acting-enter-travel-api-reference-56ea4df0a872fdb7.md) · [官网](https://help.aliyun.com/zh/model-studio/happyoyster-acting-enter-travel-api-reference)
- [HappyOyster-Acting-查询Travel状态 API参考](../../raw/_short/happyoyster-acting-query-travel-status-api-refer-bb36f15c26e6c92c.md) · [官网](https://help.aliyun.com/zh/model-studio/happyoyster-acting-query-travel-status-api-reference)
- [HappyOyster-Acting-暂停Travel API参考](../../raw/_short/happyoyster-acting-pause-travel-api-reference-65ff563386f561f7.md) · [官网](https://help.aliyun.com/zh/model-studio/happyoyster-acting-pause-travel-api-reference)
- [HappyOyster-Acting-恢复Travel API参考](../../raw/_short/happyoyster-acting-resume-travel-api-reference-e2cfa0a73db72db0.md) · [官网](https://help.aliyun.com/zh/model-studio/happyoyster-acting-resume-travel-api-reference)
- [HappyOyster-Acting-发送文本过程指令 API参考](../../raw/_short/happyoyster-acting-instruct-travel-api-reference-5c29e8efed3870dd.md) · [官网](https://help.aliyun.com/zh/model-studio/happyoyster-acting-instruct-travel-api-reference)
- [HappyOyster-Acting-结束Travel API参考](../../raw/_short/happyoyster-acting-end-travel-api-reference-07665d664cc3dbc3.md) · [官网](https://help.aliyun.com/zh/model-studio/happyoyster-acting-end-travel-api-reference)
- [HappyOyster-Acting-查询World详情 API参考](../../raw/_short/happyoyster-acting-query-world-detail-api-refere-e3d3323e9887a0c6.md) · [官网](https://help.aliyun.com/zh/model-studio/happyoyster-acting-query-world-detail-api-reference)
- [HappyOyster-Acting-查询World列表 API参考](../../raw/_short/happyoyster-acting-query-world-list-api-referenc-3550b0de031bc3dc.md) · [官网](https://help.aliyun.com/zh/model-studio/happyoyster-acting-query-world-list-api-reference)
- [HappyOyster-Acting-删除World API参考](../../raw/_short/happyoyster-acting-delete-world-api-reference-e7a48c5a6f87668c.md) · [官网](https://help.aliyun.com/zh/model-studio/happyoyster-acting-delete-world-api-reference)
- [HappyOyster-Acting-查询Travel列表 API参考](../../raw/_short/happyoyster-acting-query-travel-list-api-referen-643c3b55678ff459.md) · [官网](https://help.aliyun.com/zh/model-studio/happyoyster-acting-query-travel-list-api-reference)
- [HappyOyster-Acting-查询Travel产物 API参考](../../raw/_short/happyoyster-acting-query-travel-artifacts-api-re-af546d869e863975.md) · [官网](https://help.aliyun.com/zh/model-studio/happyoyster-acting-query-travel-artifacts-api-reference)


