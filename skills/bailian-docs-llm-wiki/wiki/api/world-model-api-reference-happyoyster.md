# world model api reference happyoyster

HappyOyster 是百炼平台上的实时交互式开放世界模型：输入自然语言 Prompt 与首帧图，即可生成一个可实时演绎、探索、互动的数字世界，输出为可进房观看的实时视频流。它采用「服务端 Open API 管理世界 + 客户端 SDK 实时体验」的分离架构，并按体验模式拆分为 Adventure / Directing / Acting 三套独立接口。本页汇总模式差异、关键参数、鉴权与调用方式、错误码及接入限制，供集成开发参考。

## 支持的模型与体验模式

三种模式各自独立部署，World / Travel 资源严格归属其创建模型。详见 [HappyOyster 概述](../../raw/model-api-reference/world-model-api-reference/happyoyster/happyoyster-overview.md)。

| 模式 | 输入 | 交互方式 | 过程控制 |
| --- | --- | --- | --- |
| 世界探索 Adventure | Prompt + 首帧图（横屏） | 方向 / 视角 / 动作指令（`sendCommand`） | 不支持暂停 / 恢复 / 回溯 |
| 实时导演 Directing | Prompt（`simple`）或结构化剧本（`scriptlist`）+ 首帧图，可选参考图 | 文本指令 `sendInstruct` / 剧本列表 | 暂停、恢复、回溯（`rewind`） |
| 角色演绎 Acting（邀测中） | Prompt + 首帧图（默认 9:16，可 16:9） | 文本指令 `sendInstruct` | 暂停、恢复；**不支持回溯与 `sendCommand`** |

接口文档入口见 [HappyOyster](../../raw/model-api-reference/world-model-api-reference/happyoyster.md)，其中包含 Adventure / Directing / Acting 三套 Open API 参考、快速开始与客户端 SDK 目录。

典型选型：互动游戏 / 可玩世界、AI 陪伴、教育模拟 → Adventure；互动短剧、影视预演、内容二创 → Directing；视频通话、竖屏陪伴 → Acting。

## 架构与职责划分

- **服务端（Open API）**：标准 HTTPS REST，使用**主 API Key**（`sk-` 开头，长期有效，仅服务端持有）。负责 World 创建 / 状态轮询 / 查询 / 删除、凭证换取、Travel 控制、历史与产物查询。
- **客户端（SDK）**：使用**临时 API Key（token）+ 一次性 ticket**，走 RTC 实时音视频通道，覆盖 Android / iOS / Web。负责建连、视频渲染、实时指令、状态回调。SDK 不负责世界的创建与管理。

| 能力 | Open API | SDK |
| --- | --- | --- |
| 创建 / 管理 World、轮询构建状态 | ✅ | ❌ |
| 换取 ticket | ✅ | ❌（仅消费） |
| 注入 / 续期 HTTP token | ❌ | ✅ `updateToken` |
| 实时视频播放 | ❌ | ✅（Acting 按回包 `aspectRatio` 定横竖屏） |
| 文本指令 | ✅ `instruct` | ✅ `sendInstruct` |
| 操控指令 | ❌ | ✅ `sendCommand`（Acting 不可用） |
| 暂停 / 恢复 | ✅ | ✅（仅 Directing / Acting） |
| 回溯 | ✅ `rewind`（仅 Directing） | ✅（仅 Directing） |
| 更新剧本 | ✅ `update-script`（仅 Directing `scriptlist`） | ❌ |
| 查询历史 Travel / 获取视频产物 | ✅ | ❌ |

## 关键参数

- `prompt`：自然语言描述。Acting 必填；Directing `simple` 与 `scriptlist` 二选一。超长返回 `400000`。
- `firstFrameImage`：首帧图。Adventure、Acting 必填；Directing `simple` 可选、`scriptlist` 必填。URL 不可访问或过期返回 `400001`。
- `aspectRatio`：
  - Adventure / Directing：**创建时传入会被忽略**，画幅按首帧图比例；Directing 首帧图须为横屏（宽高比 1.5–2.0）。
  - Acting：由该字段控制，缺省 `9:16`，可显式传 `16:9`；首帧宽高比须与目标画幅匹配，否则 `400000`。进房 / 世界详情会回显该字段，客户端据此设置播放器方向。
- `mode` / `creationModel`：须与当前调用的模型一致，否则 `400000`。
- `uploadMode` / `resolution` / `perspective`：取值非法返回 `400000`。
- `ticket`：一次性进房凭证，服务端换取后下发客户端；过期 `401010`，已使用 `401011`。
- `token`：客户端 SDK 的 HTTP 层鉴权凭证，需定期续期。
- `failCode`：客户端超时未收到推流时，通过结束 Travel 传入。

**核心术语**：World（可预制、可复用的世界定义）→ Travel（基于 World 的一次实时体验会话：初始化 → 准备 → 运行 →（暂停 / 回溯）→ 结束）。各端状态取值以对应 SDK API 参考为准。

## 使用方式

1. 服务端持主 API Key 调用对应模式的 Open API 创建 World（Prompt + 首帧图 / 剧本）。
2. 轮询 World 构建状态，直到 `ready`（未就绪时换凭证 / 进房返回 `403002`）。
3. 服务端换取临时 token 与一次性 ticket，下发给客户端。
4. 客户端注入 token（`updateToken`），使用 ticket 进房，SDK 内部完成 RTC 建连与视频渲染。
5. 体验中通过 `sendInstruct`（Directing / Acting）或 `sendCommand`（Adventure）交互；Directing 可暂停 / 回溯 / 恢复，并可通过服务端 `update-script` 更新剧本。
6. 结束 Travel；服务端可查询历史 Travel 与 `artifacts` 视频产物。

所有接口经百炼网关鉴权，凭证获取与端到端流程参见 [HappyOyster 概述](../../raw/model-api-reference/world-model-api-reference/happyoyster/happyoyster-overview.md) 中「下一步」指向的快速开始与鉴权凭证文档。

## 响应结构与错误码

网关鉴权通过后（含业务错误），统一返回 HTTP 200，Body 为 `{"code": 0, "message": null, "data": {}}`：`code=0` 成功，非 `0` 为业务错误，`message` 为可读信息，`data` 错误时通常为 `null`。网关层的 AK / 签名 / 时间戳鉴权失败直接被拦截，以 4xx / 5xx 返回，不遵循该结构。完整列表见 [HappyOyster 错误码](../../raw/model-api-reference/world-model-api-reference/happyoyster/happyoyster-error-code.md)。

| code | 含义 | 处理建议 |
| --- | --- | --- |
| `400000` | 参数无效（mode 不符、缺 [prompt](../guides/prompt.md)/首帧图、取值非法等） | 校正入参重试 |
| `400001` | 图片 URL 拉取 / 转存失败 | 检查 URL 可访问性与有效期 |
| `401010` / `401011` | ticket 无效或过期 / 已使用 | 重新换取 ticket |
| `403001` | World 不存在、已删除、不归属或跨模型 | 核对 ID 与模型；删除同账号下不存在 ID 返回 `code=0, deleted=false` |
| `403002` | World 非 `ready` | 先轮询至 `ready` |
| `403003` | 接口仅允许主 API Key | 改用 `sk-` 主 Key |
| `403004` / `403005` | 文本内容安全 / 图片版权 IP 校验不通过 | 更换合规内容 |
| `403007` / `403008` | 规格未开通 / 容量配置不可用 | 确认开通；稍后重试或扩容 |
| `404000` | Travel 不存在、不归属、跨模型或无产物 | 核对 Travel ID 与模型 |
| `409000` | 与当前资源状态冲突，或模型不支持该接口 | 检查状态与模式能力 |
| `429001` / `429002` | 并发已满 / 容量不足 | 稍后重试或提升规格 |
| `500000` / `500001` | 系统内部错误 / 推流资源分配失败 | 稍后重试 |

**Travel 失败 errorCode**（`status=failed` 时返回 `errorCode` + `errorMessage`）：`TRAVEL_SESSION_INIT_FAILED`（推理资源初始化失败）、`TRAVEL_NO_STREAM_AUTO_END`（超时未收到推流）、`TRAVEL_STREAM_CREATE_FAILED`（推流通道创建失败）、`CONTENT_VIDEO_MODERATION_REJECTED`（画面被内容安全中止）、`TRAVEL_RUNTIME_FAILED`（其它运行期失败）。

> **注意**：同一 `errorCode` 在查询接口与结束 Travel 响应中的 `errorMessage` 文案可能不同，**请按 `errorCode` 分支处理，不要匹配 `errorMessage`**；未列出的 `errorCode` 按未知失败处理。

## 限制与注意事项

- **跨模型隔离**：World / Travel 严格属于其创建模型，跨模型访问统一返回 `403001`（World）或 `404000`（Travel），不泄露资源是否存在。
- **模式能力差异**：Acting 不支持 `rewind` 与 `sendCommand`；Adventure 调用暂停 / 恢复被 SDK 以 `103003` 拒绝；`update-script` 仅 Directing `scriptlist` 可用。
- **画幅规则易错点**：Directing 传入的 `aspectRatio` 会被忽略（按首帧图），而 Acting 的画幅由 `aspectRatio` 决定且首帧比例必须匹配，两者语义不同，不要复用同一套创建逻辑。
- **凭证分层**：World 管理、Travel 列表、产物等接口仅接受主 API Key（否则 `403003`）；主 Key 不得下发到客户端。
- **用量统计**：控制台「模型用量」模块暂不支持世界模型统计，需通过账单查看。

> **注意**：关于「对不支持的接口调用」的返回码，[HappyOyster 概述](../../raw/model-api-reference/world-model-api-reference/happyoyster/happyoyster-overview.md) 指出 Acting / Directing `simple` 调用 `update-script` 返回 `409000`，而 [HappyOyster 错误码](../../raw/model-api-reference/world-model-api-reference/happyoyster/happyoyster-error-code.md) 说明部分模型的 `rewind` 等不支持接口也可能返回 `500000`。客户端应对 `409000` 与 `500000` 同时做「能力不支持」的兜底分支，不要仅依赖单一码值判断。

> **注意**：SDK 侧的能力拒绝码（如 Adventure 暂停 / 恢复、非 Directing 回溯返回 `103003`）与 Open API 业务码（`409000` / `500000`）属于不同体系，需分别处理；概述能力矩阵中「进房 + RTC 建连」「状态轮询」在 Open API 列标注为「支持（SDK 内部调用）」，实际由 SDK 封装发起，服务端无需自行实现 RTC 逻辑。

## 来源文档

- [HappyOyster](../../raw/model-api-reference/world-model-api-reference/happyoyster.md) · [官网](https://help.aliyun.com/zh/model-studio/happyoyster)
- [HappyOyster 概述](../../raw/model-api-reference/world-model-api-reference/happyoyster/happyoyster-overview.md) · [官网](https://help.aliyun.com/zh/model-studio/happyoyster-overview)
- [HappyOyster 错误码](../../raw/model-api-reference/world-model-api-reference/happyoyster/happyoyster-error-code.md) · [官网](https://help.aliyun.com/zh/model-studio/happyoyster-error-code)


