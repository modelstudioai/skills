# world model api reference happyoyster

HappyOyster 是百炼平台提供的实时交互式开放世界模型：输入自然语言 Prompt 与首帧图，即可生成可实时演绎、探索、互动的数字世界，输出为可进房观看的实时视频流。它按体验模式拆分为 Adventure（世界探索）、Directing（实时导演）、Acting（角色演绎）三套独立的 Open API，采用「服务端 Open API 管理世界 + 客户端 SDK 实时体验」的分离式集成架构。本文汇总模式能力、关键参数、调用方式与错误码处理要点，详细接口定义参见 [HappyOyster](../../raw/model-api-reference/world-model-api-reference/happyoyster.md) 下的各模式 Open API 参考。

## 支持的模型与功能

三种模式各自独立部署，World / Travel 资源严格归属创建它的模型。

| 模式 | 输入 | 交互方式 | 过程控制 |
| --- | --- | --- | --- |
| 世界探索 Adventure | Prompt + 首帧图（横屏） | 方向 / 视角 / 动作指令（`sendCommand`） | 不支持暂停 / 恢复 / 回溯 |
| 实时导演 Directing | `simple`：Prompt（首帧图可选）；`scriptlist`：结构化剧本 + 首帧图（必填），可选参考图 | 文本指令 `instruct` / `sendInstruct`、剧本列表 | 暂停、恢复、回溯（`rewind`） |
| 角色演绎 Acting（邀测中） | Prompt + 首帧图（必填） | 文本指令 `instruct` / `sendInstruct` | 暂停、恢复；**不支持回溯与 `sendCommand`** |

服务端与客户端职责划分（详见 [HappyOyster 概述](../../raw/model-api-reference/world-model-api-reference/happyoyster/happyoyster-overview.md)）：

| 维度 | Open API（服务端） | SDK（客户端） |
| --- | --- | --- |
| 鉴权 | 主 API Key（`sk-` 开头，长期有效，仅服务端持有） | 临时 API Key（token）+ 一次性 ticket |
| 通信 | 标准 HTTPS REST | RTC 实时音视频通道（SDK 内部封装） |
| 职责 | 创建 / 查询 / 删除 World、轮询构建状态、换取 ticket、Travel 控制、历史与产物查询 | RTC 建连与视频渲染、实时指令、暂停 / 恢复 / 回溯、状态回调 |
| 平台 | 任意后端语言 | Android、iOS、Web |

要点：SDK **不负责**世界创建与管理；Directing 的剧本列表（`scriptlist`）更新仅服务端支持（`update-script`）。

## 关键参数

- `mode`：必须与当前调用的模型一致，否则 `400000`。
- `prompt`：Adventure / Acting 必填；Directing `simple` 使用文本 Prompt。超长返回 `400000`。
- `firstFrameImage`：Adventure、Acting、Directing `scriptlist` 必填；Directing `simple` 可选。URL 不可访问或过期返回 `400001`。
- `aspectRatio`：
  - Adventure / Directing：画幅按首帧图比例，创建时传入的 `aspectRatio` 会被忽略；Directing 首帧图须为横屏（宽高比 1.5–2.0）。
  - Acting：由 `aspectRatio` 控制，缺省 `9:16`，可显式传 `16:9`；首帧图宽高比须与目标画幅匹配，否则 `400000`。进房 / 世界详情会回显该字段，客户端据此设置播放器方向。
- `creationModel` / `uploadMode` / `resolution` / `perspective`：取值非法均返回 `400000`。
- `ticket`：一次性进房凭证，服务端换取后下发客户端；无效 / 过期 `401010`，已使用 `401011`。
- token（临时 API Key）：客户端 SDK 的 HTTP 层鉴权凭证，通过 `updateToken` 注入并定期续期。
- `failCode`：客户端超时未收到推流时，通过结束 Travel 传入，用于标记失败原因。

> **注意**：概述的「简介」表格将 Directing 的首帧图统一描述为必需输入，而「使用限制」明确 `simple` 子模式首帧图可选、`scriptlist` 必填。以使用限制与各模式 Open API 参考为准。

## 使用方式

典型端到端流程：

1. 服务端持主 API Key 调用对应模式的 Open API 创建 World（传 `prompt`、`firstFrameImage` 等）。
2. 轮询 World 构建状态，直到 `ready`；未就绪时换凭证 / 进房返回 `403002`。
3. 服务端换取临时 API Key 与一次性 `ticket`，下发给客户端。
4. 客户端 SDK 注入 token，使用 ticket 进房（enter-travel），SDK 内部完成 RTC 建连与视频渲染。
5. 体验过程中：Adventure 用 `sendCommand` 操控；Directing / Acting 用 `sendInstruct`（服务端对应 `instruct`）下发文本指令；Directing 可暂停 / 恢复 / `rewind`，并可由服务端 `update-script` 更新剧本。
6. 结束 Travel；服务端可查询历史 Travel 与 `artifacts` 视频产物。

术语：**World** 为可预制、可复用的世界定义；**Travel** 为基于 World 的一次实时体验会话（初始化 → 准备 → 运行 →（暂停 / 回溯）→ 结束），具体状态取值以对应 SDK / API 参考为准。

### 响应结构

请求通过网关鉴权后，无论业务成功或失败均返回 HTTP 200：

```json
{
  "code": 0,
  "message": null,
  "data": {}
}
```

`code=0` 为成功；非 `0` 为业务错误，`message` 为可读信息，`data` 通常为 `null`。网关层的 AK、签名、时间戳等鉴权失败会被直接拦截，以 4xx / 5xx 返回，不遵循该结构。

### 常用错误码

完整列表见 [HappyOyster 错误码](../../raw/model-api-reference/world-model-api-reference/happyoyster/happyoyster-error-code.md)。

| code | 含义 | 处理建议 |
| --- | --- | --- |
| `400000` | 参数无效（mode 不符、必填缺失、枚举非法、画幅不匹配等） | 校正入参后重试 |
| `400001` | 图片 URL 拉取 / 转存失败 | 检查 URL 可访问性与有效期 |
| `401010` / `401011` | ticket 无效或过期 / 已使用 | 重新换取 ticket |
| `403001` | World 不存在、已删除、不归属或跨模型 | 校验归属与模型；删除同账号下不存在 ID 返回 `code=0, deleted=false` |
| `403002` | World 未 `ready` | 先轮询至 `ready` |
| `403003` | 该接口仅允许主 API Key | 改用 `sk-` 主 Key |
| `403004` / `403005` | 文本内容安全 / 图片版权 IP 校验不通过 | 更换合规内容 |
| `403007` / `403008` | 能力未开通 / 容量配置不可用 | 开通能力或稍后重试、联系扩容 |
| `404000` | Travel 不存在、不归属、跨模型或无可用产物 | 校验 Travel ID 与模型 |
| `409000` | 与当前资源状态冲突，或该模型不支持此接口 | 检查状态机与模式能力 |
| `429001` / `429002` | 并发已满 / 容量不足 | 稍后重试或提升规格 |
| `500000` / `500001` | 系统内部错误 / 推流资源分配失败 | 重试；持续失败联系服务方 |

### Travel 失败 errorCode

`status=failed` 的 Travel 会返回结构化 `errorCode` 与英文 `errorMessage`：

| errorCode | 说明 |
| --- | --- |
| `TRAVEL_SESSION_INIT_FAILED` | 推理会话初始化失败，多为推理资源不足 |
| `TRAVEL_NO_STREAM_AUTO_END` | 客户端超时未收到推流，经结束 Travel 传 `failCode` 结束 |
| `TRAVEL_STREAM_CREATE_FAILED` | 推流通道创建失败 |
| `CONTENT_VIDEO_MODERATION_REJECTED` | 画面被内容安全策略中止 |
| `TRAVEL_RUNTIME_FAILED` | 其它运行期失败或未记录具体原因 |

**务必按 `errorCode` 分支处理，不要匹配 `errorMessage`**：同一 errorCode 在查询接口与结束 Travel 响应中的文案可能不同；未列出的 errorCode 按未知失败处理。

## 限制和注意事项

- **跨模型隔离**：World / Travel 严格属于创建它的模型。跨模型访问不泄露资源存在性，World 统一 `403001`，Travel 统一 `404000`。
- **模式能力差异**：Acting 不支持 `rewind` 与 `sendCommand`；Adventure 不支持暂停 / 恢复；`update-script` 仅 Directing `scriptlist` 可用，Acting 与 Directing `simple` 调用返回 `409000`。
- **首帧图约束**：Adventure 必须上传且画幅随图；Directing 上传时须横屏（宽高比 1.5–2.0）；Acting 首帧宽高比须与 `aspectRatio` 一致。
- **凭证安全**：主 API Key 只能留在服务端；客户端仅使用短时效 token + 一次性 ticket，token 需定期续期。
- **用量统计**：控制台「模型用量」模块暂不支持世界模型统计，需通过账单查看。
- **Acting 处于邀测阶段**，接入前确认已开通对应能力（否则 `403007`）。

> **注意**：不支持的接口调用返回码在不同文档中表述不一致——概述与错误码表主要给出 `409000`（Adventure 暂停 / 恢复在 SDK 侧被拒为 `103003`），而错误码文档同时说明部分模型的 `rewind` 可能返回 `500000`。客户端应同时兼容 `409000` / `500000`（SDK 侧 `103003`），不要仅按单一码判定。

> **注意**：概述「能力矩阵」将「进房 + RTC 建连」「状态轮询」在 Open API 列标注为「支持（SDK 内部调用）」，实际这些动作由 SDK 发起并封装，服务端 Open API 只负责换取凭证与状态查询接口，集成时以各模式 Open API 参考与客户端 SDK 文档为准。

## 来源文档

- [HappyOyster](../../raw/model-api-reference/world-model-api-reference/happyoyster.md) · [官网](https://help.aliyun.com/zh/model-studio/happyoyster)
- [HappyOyster 概述](../../raw/model-api-reference/world-model-api-reference/happyoyster/happyoyster-overview.md) · [官网](https://help.aliyun.com/zh/model-studio/happyoyster-overview)
- [HappyOyster 错误码](../../raw/model-api-reference/world-model-api-reference/happyoyster/happyoyster-error-code.md) · [官网](https://help.aliyun.com/zh/model-studio/happyoyster-error-code)


