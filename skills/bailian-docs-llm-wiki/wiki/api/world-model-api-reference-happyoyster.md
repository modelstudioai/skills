# world model api reference happyoyster

HappyOyster 是百炼平台上的实时交互式开放世界模型：输入自然语言 Prompt 与首帧图，即可生成可实时演绎、探索、互动的数字世界，并以可进房的实时视频流输出。集成方式为「服务端 Open API 管理世界生命周期 + 客户端 SDK 负责 RTC 实时体验」，本文汇总其模式划分、关键参数、调用方式与错误处理要点。

## 支持的模型与模式

HappyOyster 按体验模式拆分为三套**独立部署、独立接口**的模型，World / Travel 资源严格归属创建它的模型。接口入口见 [HappyOyster](../../raw/model-api-reference/world-model-api-reference/happyoyster.md)。

| 模式 | 输入 | 交互方式 | 过程控制 |
| --- | --- | --- | --- |
| 世界探索 Adventure | Prompt + 首帧图（横屏） | 方向 / 视角 / 动作指令（`sendCommand`） | 不支持暂停 / 恢复 / 回溯 |
| 实时导演 Directing | `simple`：Prompt（首帧图可选）；`scriptlist`：结构化剧本 + 首帧图（必填），可选参考图 | 文本指令 `instruct` / `sendInstruct`、剧本列表 | 暂停、恢复、回溯（`rewind`） |
| 角色演绎 Acting（邀测中） | Prompt + 首帧图（必填） | 文本指令 `instruct` / `sendInstruct` | 暂停、恢复；**不支持回溯与 `sendCommand`** |

模式与架构的完整说明见 [HappyOyster 概述](../../raw/model-api-reference/world-model-api-reference/happyoyster/happyoyster-overview.md)。

## 关键参数

- `mode`：子模式，必须与当前模型匹配（如 Directing 的 `simple` / `scriptlist`），不匹配返回 `400000`。
- `prompt`：自然语言描述，必填（Acting 必填），超长返回 `400000`。
- `firstFrameImage`：首帧图 URL 或加密 ID。Adventure、Acting、Directing `scriptlist` 必填；Directing `simple` 可选。URL 不可访问 / 过期返回 `400001`。
- `aspectRatio`：
  - Adventure / Directing：**传入会被忽略**，画幅按首帧图比例；Directing 首帧图须为横屏（宽高比 1.5–2.0）。
  - Acting：由该字段控制，缺省 `9:16`，可显式传 `16:9`；首帧宽高比须与目标画幅匹配，否则 `400000`。进房 / 世界详情会回显该字段，客户端据此设置播放器方向。
- `creationModel` / `uploadMode` / `resolution` / `perspective`：取值非法均返回 `400000`。
- 凭证：服务端使用主 API Key（`sk-` 开头，长期有效）；客户端使用临时 API Key（token）+ 一次性 `ticket`。

## 使用方式

### 服务端 / 客户端分工

| 维度 | Open API（服务端） | SDK（客户端） |
| --- | --- | --- |
| 鉴权 | 主 API Key | 临时 token + 一次性 ticket |
| 通信 | 标准 HTTPS REST | RTC 实时音视频通道（SDK 封装） |
| 职责 | 创建 / 查询 / 删除 World、轮询构建状态、换取 ticket、Travel 控制、历史与产物查询 | RTC 建连与视频渲染、实时指令、过程控制、状态回调 |
| 平台 | 任意后端语言 | Android、iOS、Web |

### 典型流程

1. 服务端用主 API Key 创建 World（传 `prompt` / `firstFrameImage` 等）。
2. 轮询 World 构建状态至 `ready`（未 ready 时换凭证 / 进房返回 `403002`）。
3. 服务端换取一次性 `ticket` 与临时 token，下发客户端。
4. 客户端注入 token（`updateToken`，需定期续期），用 ticket 进房启动 Travel，挂载视频视图。
5. 体验中发送指令：Adventure 用 `sendCommand`；Directing / Acting 用 `sendInstruct`（服务端对应 `instruct`）。
6. 结束 Travel，服务端查询历史 Travel 与视频产物（`artifacts`）。

> **注意**：剧本列表（ScriptList）模式仅服务端可接入，`update-script` 仅支持 Directing `scriptlist`；SDK 不参与剧本更新，只做推流、播放与文本指令。

## 响应结构与错误码

网关鉴权通过后（含业务错误）统一返回 HTTP 200，Body 结构为 `{"code": 0, "message": null, "data": {}}`；`code=0` 为成功，非 0 为业务错误。网关层 AK / 签名 / 时间戳鉴权失败不遵循该结构，直接返回 4xx / 5xx。

常用业务码（完整列表见 [HappyOyster 错误码](../../raw/model-api-reference/world-model-api-reference/happyoyster/happyoyster-error-code.md)）：

| code | 含义 | 处理建议 |
| --- | --- | --- |
| `400000` | 参数无效 | 校正 `mode` / `prompt` / 图片 / 画幅等入参 |
| `400001` | 图片拉取或转存失败 | 检查 URL 可访问性与有效期 |
| `401010` / `401011` | ticket 无效或已过期 / 已使用 | 重新换取 ticket（一次性） |
| `403001` | World 不存在 / 不归属 / 跨模型 | 校验归属与创建模型 |
| `403002` | World 未 `ready` | 先轮询至 `ready` |
| `403003` | 该接口仅允许主 API Key | 改用 `sk-` 主 Key |
| `403004` / `403005` | 文本内容安全 / 图片版权 IP 校验不通过 | 更换合规内容 |
| `403007` / `403008` | 规格未开通 / 容量配置不可用 | 确认开通、稍后重试或扩容 |
| `404000` | Travel 不存在 / 不归属 / 跨模型 / 无产物 | 校验 Travel ID 与模型 |
| `409000` | 与当前资源状态冲突，或模型不支持该接口 | 检查状态机与模式能力 |
| `429001` / `429002` | 并发已满 / 容量不足 | 稍后重试或提升规格 |
| `500000` / `500001` | 内部错误 / 推流资源分配失败 | 重试 |

Travel `status=failed` 时额外返回 `errorCode` + `errorMessage`，常见值：`TRAVEL_SESSION_INIT_FAILED`、`TRAVEL_NO_STREAM_AUTO_END`、`TRAVEL_STREAM_CREATE_FAILED`、`CONTENT_VIDEO_MODERATION_REJECTED`、`TRAVEL_RUNTIME_FAILED`。**按 `errorCode` 分支处理，不要匹配 `errorMessage`**（同一 code 在不同接口文案可能不同）；未列出的按未知失败处理。

## 限制与注意事项

- **跨模型隔离**：World 与 Travel 严格属于创建模型，跨模型访问统一返回 `403001`（world）/ `404000`（travel），不泄露资源是否存在。
- **删除语义特例**：删除 World 时，仅跨账号 / workspace / 跨模型 ID 返回 `403001`；同账号下已不存在的 ID 返回 `code=0, deleted=false`。
- **模式能力差异**：Acting 不支持 `rewind` 与 `sendCommand`；Adventure 调用暂停 / 恢复会被 SDK 以 `103003` 拒绝。
- **画幅**：只有 Acting 的 `aspectRatio` 生效；Adventure / Directing 以首帧图比例为准。
- **凭证边界**：主 API Key 只能留在服务端；ticket 一次性、token 短时效需续期。
- **用量统计**：控制台「模型用量」暂不支持世界模型，请通过账单查看。

> **注意**：对「模型不支持的接口」的错误码，文档口径不一致——[HappyOyster 概述](../../raw/model-api-reference/world-model-api-reference/happyoyster/happyoyster-overview.md) 称 `update-script` 在 Acting / Directing `simple` 下返回 `409000`、SDK 侧不支持的操作返回 `103003`，而错误码文档指出此类调用也可能返回 `500000`。建议客户端同时兼容 `409000` / `500000`，并以实际接口返回为准。

> **注意**：概述的模式表将 Directing 输入统一写为「Prompt 或结构化剧本 + 首帧图」，但「使用限制」中明确 `simple` 子模式首帧图可选、`scriptlist` 必填，实现时以后者为准。

> **注意**：Acting Open API 目前处于**邀测**阶段（见 [HappyOyster](../../raw/model-api-reference/world-model-api-reference/happyoyster.md) 目录），未开通时调用会返回 `403007`，接入前需确认权限。

## 来源文档

- [HappyOyster](../../raw/model-api-reference/world-model-api-reference/happyoyster.md) · [官网](https://help.aliyun.com/zh/model-studio/happyoyster)
- [HappyOyster 概述](../../raw/model-api-reference/world-model-api-reference/happyoyster/happyoyster-overview.md) · [官网](https://help.aliyun.com/zh/model-studio/happyoyster-overview)
- [HappyOyster 错误码](../../raw/model-api-reference/world-model-api-reference/happyoyster/happyoyster-error-code.md) · [官网](https://help.aliyun.com/zh/model-studio/happyoyster-error-code)


