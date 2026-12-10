# world model api reference happyoyster acting openapi reference

HappyOyster Acting 是百炼 World Model 下的角色演绎（Acting）能力，通过一组 OpenAPI 完成「创建 World → 轮询构建 → 换取体验凭证 → 客户端进房 → 过程控制 → 结束并取产物」的完整链路。本文汇总 [HappyOyster Acting Open API参考](../../raw/model-api-reference/world-model-api-reference/happyoyster/happyoyster-acting-openapi-reference.md) 下 14 个接口的调用地址、鉴权要求、关键参数与状态约束，供服务端与客户端集成时查阅。所有接口均为 HTTP + JSON，路径前缀统一为 `/api/v2/apps/happyoyster-1.0-acting/openapi/v1`。

## 一、模型与固定规格

Acting 入口按模型隔离，以下字段由服务端固定写入，**不需要也不应主动传入其他值**：

| 字段 | 固定值 | 说明 |
| --- | --- | --- |
| `mode` | `3` | Acting 模式标识；创建/列表接口传入非 `3` 返回 `400000` |
| `creationModel` | `simple` | 无 ScriptList 子模式分支 |
| `uploadMode` | `first_frame` | 仅支持首帧图创建 |
| `version` | `actingV2` | 进房响应返回的能力版本，暂停/恢复依赖该值 |
| `perspective` / `layout` / `narrative` / `scriptList` | `null` | Acting 不接受这些创建参数 |

可选规格仅两项：`resolution`（`480p` 默认 / `720p`）、`aspectRatio`（`9:16` 默认竖屏 / `16:9` 横屏）。首帧图方向建议与 `aspectRatio` 一致，需要横屏时必须显式传 `aspectRatio=16:9`。

## 二、接入地址与鉴权

### Endpoint

```
新加坡：      https://{WorkspaceId}.ap-southeast-1.maas.aliyuncs.com
美国（弗吉尼亚）：https://{WorkspaceId}.us-east-1.maas.aliyuncs.com
```

`{WorkspaceId}` 需替换为真实 Workspace ID。请求头统一为 `Authorization: Bearer $DASHSCOPE_API_KEY`，POST 接口另需 `Content-Type: application/json`。

### 鉴权分层（重要）

接口分为两类，混用会直接失败：

- **仅主 API Key（`sk-` 开头）**：创建 World、获取体验凭证、查询 World 详情/列表、删除 World、查询 Travel 列表、查询 Travel 产物。临时 Key（`st-` 开头）调用返回 `403003`。这些接口应由**您的服务端**调用。
- **主 Key 或临时 Key 均可**：查询 World 构建状态、进入房间、查询 Travel 状态、暂停、恢复、结束、发送文本指令。可由客户端直接调用。

> **注意**：不要把主 API Key 下发到客户端。正确做法是服务端用主 Key 换取一次性 `ticket`（见 [HappyOyster-Acting-获取体验凭证 API参考](../../raw/_short/happyoyster-acting-get-travel-credential-api-ref-dfc7dc5832959ca8.md)），客户端凭 `ticket` 进房，后续控制类接口使用临时 Key。

## 三、接口清单

### World 管理

| 接口 | 方法 | 路径（省略公共前缀） | 鉴权 |
| --- | --- | --- | --- |
| 创建 World | POST | `/worlds` | 主 Key |
| 查询构建状态 | GET | `/worlds/build-status` | 主/临时 |
| 查询 World 详情 | GET | `/worlds/detail` | 主 Key |
| 查询 World 列表 | GET | `/worlds` | 主 Key |
| 删除 World | POST | `/worlds/delete` | 主 Key |
| 获取体验凭证 | POST | `/worlds/get-travel-credential` | 主 Key |

### Travel 生命周期

| 接口 | 方法 | 路径 | 鉴权 |
| --- | --- | --- | --- |
| 客户端进入房间 | POST | `/travels/enter-travel` | 主/临时（ticket 校验） |
| 查询 Travel 状态 | GET | `/travels/status` | 主/临时 |
| 暂停 Travel | POST | `/travels/pause` | 主/临时 |
| 恢复 Travel | POST | `/travels/resume` | 主/临时 |
| 结束 Travel | POST | `/travels/end` | 主/临时 |
| 发送文本过程指令 | POST | `/travels/instruct` | 主/临时 |
| 查询 Travel 列表 | GET | `/travels` | 主 Key |
| 查询 Travel 产物 | GET | `/travels/artifacts` | 主 Key |

## 四、典型调用流程

### 1. 创建 World（异步）

参见 [HappyOyster-Acting-创建World API参考](../../raw/_short/happyoyster-acting-create-world-api-reference-47f1f4ec26522c7d.md)。

```bash
curl --location 'https://{WorkspaceId}.ap-southeast-1.maas.aliyuncs.com/api/v2/apps/happyoyster-1.0-acting/openapi/v1/worlds' \
  -H "Authorization: Bearer $DASHSCOPE_API_KEY" \
  -H 'Content-Type: application/json' \
  -d '{
    "async": true,
    "prompt": "客厅沙发上的轻松对谈，角色自然看向镜头",
    "resolution": "480p",
    "aspectRatio": "9:16",
    "firstFrameImage": {
      "url": "https://example.com/first-frame.png",
      "referenceType": "default"
    }
  }'
```

关键参数：

- `prompt`（必选）：角色、场景与演绎目标的自然语言描述，非空且 ≤ 2000 字符，违规返回 `400000`。
- `firstFrameImage`（必填）：支持 `url` 或 `base64` 二选一；`base64` 必须是完整 data URI（`data:image/jpeg;base64,...`）。
- `async`（可选，默认 `true`）：立即返回 `encryptedWorldId`；`false` 时服务端每 3 秒内部轮询、最长等待 120 秒，超时降级为异步并返回 `generating`，客户端仍需自行轮询。

### 2. 轮询构建状态

`GET /worlds/build-status?encryptedWorldId=...`，建议 **3–5 秒**一次，直到 `status` 为 `ready` 或 `failed`。响应含 `encryptedWorldId`、`status`、`firstFrame`；`name` 与 `mode` 仅在 `ready` 时返回。URL 图片异步转存后校验失败会导致 World 从 `generating` 转为 `failed`。

> **注意**：构建状态接口**不返回 `aspectRatio`**。播放器方向必须以进房响应中的 `aspectRatio` 为准，不要用创建时的入参在客户端硬编码。

### 3. 换取 ticket 并进房

服务端 `POST /worlds/get-travel-credential`（Body 仅 `encryptedWorldId`）→ 返回 `ticket`（`tk_` 前缀）、`expiresIn=1800`。该接口只校验归属、状态与规格，**不创建 Travel**。

客户端 `POST /travels/enter-travel`（Body 仅 `ticket`）成功后才真正创建 Travel，返回：

- `encryptedTravelId`：后续所有 Travel 操作的唯一句柄；
- `rtcConfig`：`channelId` / `appId` / `token` / `userId`（固定 `user_1`）；为 `null` 时表示无可用推流频道，客户端不得据此开播；
- `version=actingV2`、`aspectRatio`、`noStreamAutoEndTimeoutSec`（示例 `30`）；
- `playUrl` 固定 `null`，`maxExperienceTimeSec` 为 `null`。

详见 [HappyOyster-Acting-客户端进入房间 API参考](../../raw/_short/happyoyster-acting-enter-travel-api-reference-56ea4df0a872fdb7.md)。

> **注意**：Acting 进房**不消费 `maxExperienceTimeSec`**，请勿传入；传入非法档位会在模型分流前返回 `400000`。同一 `ticket` 二次使用返回 `401011`。

### 4. 运行期控制

- **状态查询**：`GET /travels/status?encryptedTravelId=...`，建议 **2–5 秒**轮询。可附带 `clientStreamStatus`（`DISCONNECTED`/`CONNECTING`/`CONNECTED`/`PLAYING`/`BUFFERING`/`PAUSED`/`RECONNECTING`，大小写不敏感，未知值忽略）与 `clientStreamStatusTimeMs` 上报心跳。响应含 `status`、`rtcStatus`（如 `PUSHING`）、`userInstructions`、`chapters` 等。
- **发送指令**：`POST /travels/instruct`，`content` 必填 ≤ 2000 字符；`clientRequestId` 为**计费幂等键**，推荐 `[A-Za-z0-9_-]{1,32}`，重试须复用同值。缺省或格式不符不会报参数错误，服务端回退网关 `request_id` 或随机键。内容安全拦截返回 `403004`。
- **暂停/恢复**：`POST /travels/pause` 要求当前 `running`；`POST /travels/resume` 要求已确认为 `paused`。两者均支持可选 `userAgent`（优先于 HTTP `User-Agent`）。

> **注意**：暂停是**异步确认**，存在约 3 秒状态屏障。收到 `status=paused` 的成功响应后，仍须轮询状态查询接口确认真正进入 `paused`，再执行恢复等依赖操作。另外，在 `paused` 下发送指令只会被接受，**不会自动恢复** Travel，必须另行调用 resume（见 [HappyOyster-Acting-发送文本过程指令 API参考](../../raw/_short/happyoyster-acting-instruct-travel-api-reference-5c29e8efed3870dd.md)）。

### 5. 结束与产物

`POST /travels/end`：

- 省略 `failCode` → 正常结束，`status=completed`，返回 `endedAt`、`durationSec`，随后开始合成产物；
- `failCode=TRAVEL_NO_STREAM_AUTO_END` → 用于进房后超过 `noStreamAutoEndTimeoutSec` 仍无推流的场景，`status=failed`，**不生成回放产物**；其他取值返回 `400000`。

`GET /travels/artifacts?encryptedTravelId=...`（主 Key，Travel 须 `completed`）返回 `composeStatus`（`processing`/`ready`）与四路视频：

| 变体 | 含义 |
| --- | --- |
| `original` | 录制原片，带 `resolution` |
| `withWatermark` | 加水印 |
| `withInstruction` | 叠加用户过程指令 |
| `withInstructionAndWatermark` | 指令 + 水印，**对外交付推荐** |

每路含 `url`、`status`、`resolution`、`durationSec`；未就绪时 `url=null`、`status=processing`。原片 URL 可用是返回产物响应的前提，合成未完成时应继续轮询。参见 [HappyOyster-Acting-查询Travel产物 API参考](../../raw/_short/happyoyster-acting-query-travel-artifacts-api-re-af546d869e863975.md)。

## 五、状态机速查

- **World**：`generating` → `ready` / `failed`。仅 `ready` 可换凭证与进房。
- **Travel**：`init` → `pending` → `running` ⇄ `paused` → `completed` / `failed`。终态不可写、不可恢复。

## 六、限制与注意事项

1. **分页**：World/Travel 列表 `page` 默认 1（≤0 按 1），`pageSize` 默认 20（≤0 按 20，>100 截断为 100）。列表已按 Acting 隔离，不会返回 Directing / Adventure 资源；Travel 列表不支持 `mode` Query 参数。
2. **删除幂等**：同账号下 World 已不存在时返回 `code=0` 且 `deleted=false`；跨账号、workspace 不匹配或非 Acting 资源返回 `403001`。删除后详情、构建状态、换凭证均按资源不存在处理，已签发未使用的 `ticket` 在进房时会重新校验。
3. **ticket 生命周期**：有效期固定 1800 秒且只能成功使用一次，不应持久化为长期访问凭证，只下发给准备立即进房的客户端。
4. **功能闸与规格**：Acting 功能开关主要在创建与进房时生效；换凭证仍校验规格，未开通返回 `403007`。
5. **兼容字段**：World 详情中的 `eventStyle` 为兼容回显字段（通常映射为 `first_frame`），不是创建参数，客户端不应回传。
6. **常见错误码**：`400000` 参数非法、`401011` ticket 重复使用、`403001` 资源不可访问、`403003` 临时 Key 调用主 Key 专属接口、`403004` 内容安全拦截、`403007` 规格未开通。Travel 级失败原因见响应中的 `errorCode` / `errorMessage`（如 `TRAVEL_SESSION_INIT_FAILED`、`TRAVEL_NO_STREAM_AUTO_END`）。

## 来源文档

- [HappyOyster Acting Open API参考](../../raw/model-api-reference/world-model-api-reference/happyoyster/happyoyster-acting-openapi-reference.md) · [官网](https://help.aliyun.com/zh/model-studio/happyoyster-acting-openapi-reference)
- [HappyOyster-Acting-创建World API参考](../../raw/_short/happyoyster-acting-create-world-api-reference-47f1f4ec26522c7d.md) · [官网](https://help.aliyun.com/zh/model-studio/happyoyster-acting-create-world-api-reference)
- [HappyOyster-Acting-查询World构建状态 API参考](../../raw/_short/happyoyster-acting-query-world-build-status-api--5436f98af63bbe85.md) · [官网](https://help.aliyun.com/zh/model-studio/happyoyster-acting-query-world-build-status-api-reference)
- [HappyOyster-Acting-获取体验凭证 API参考](../../raw/_short/happyoyster-acting-get-travel-credential-api-ref-dfc7dc5832959ca8.md) · [官网](https://help.aliyun.com/zh/model-studio/happyoyster-acting-get-travel-credential-api-reference)
- [HappyOyster-Acting-客户端进入房间 API参考](../../raw/_short/happyoyster-acting-enter-travel-api-reference-56ea4df0a872fdb7.md) · [官网](https://help.aliyun.com/zh/model-studio/happyoyster-acting-enter-travel-api-reference)
- [HappyOyster-Acting-查询Travel状态 API参考](../../raw/_short/happyoyster-acting-query-travel-status-api-refer-bb36f15c26e6c92c.md) · [官网](https://help.aliyun.com/zh/model-studio/happyoyster-acting-query-travel-status-api-reference)
- [HappyOyster-Acting-暂停Travel API参考](../../raw/_short/happyoyster-acting-pause-travel-api-reference-65ff563386f561f7.md) · [官网](https://help.aliyun.com/zh/model-studio/happyoyster-acting-pause-travel-api-reference)
- [HappyOyster-Acting-恢复Travel API参考](../../raw/_short/happyoyster-acting-resume-travel-api-reference-e2cfa0a73db72db0.md) · [官网](https://help.aliyun.com/zh/model-studio/happyoyster-acting-resume-travel-api-reference)
- [HappyOyster-Acting-结束Travel API参考](../../raw/_short/happyoyster-acting-end-travel-api-reference-07665d664cc3dbc3.md) · [官网](https://help.aliyun.com/zh/model-studio/happyoyster-acting-end-travel-api-reference)
- [HappyOyster-Acting-发送文本过程指令 API参考](../../raw/_short/happyoyster-acting-instruct-travel-api-reference-5c29e8efed3870dd.md) · [官网](https://help.aliyun.com/zh/model-studio/happyoyster-acting-instruct-travel-api-reference)
- [HappyOyster-Acting-查询World详情 API参考](../../raw/_short/happyoyster-acting-query-world-detail-api-refere-e3d3323e9887a0c6.md) · [官网](https://help.aliyun.com/zh/model-studio/happyoyster-acting-query-world-detail-api-reference)
- [HappyOyster-Acting-查询World列表 API参考](../../raw/_short/happyoyster-acting-query-world-list-api-referenc-3550b0de031bc3dc.md) · [官网](https://help.aliyun.com/zh/model-studio/happyoyster-acting-query-world-list-api-reference)
- [HappyOyster-Acting-删除World API参考](../../raw/_short/happyoyster-acting-delete-world-api-reference-e7a48c5a6f87668c.md) · [官网](https://help.aliyun.com/zh/model-studio/happyoyster-acting-delete-world-api-reference)
- [HappyOyster-Acting-查询Travel列表 API参考](../../raw/_short/happyoyster-acting-query-travel-list-api-referen-643c3b55678ff459.md) · [官网](https://help.aliyun.com/zh/model-studio/happyoyster-acting-query-travel-list-api-reference)
- [HappyOyster-Acting-查询Travel产物 API参考](../../raw/_short/happyoyster-acting-query-travel-artifacts-api-re-af546d869e863975.md) · [官网](https://help.aliyun.com/zh/model-studio/happyoyster-acting-query-travel-artifacts-api-reference)


