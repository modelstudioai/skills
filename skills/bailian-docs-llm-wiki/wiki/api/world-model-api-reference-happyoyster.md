# world model api reference happyoyster

HappyOyster 是百炼平台提供的实时交互式世界模型，输入自然语言 Prompt 与首帧图即可生成可实时演绎、探索、互动的数字世界，输出为可进房的实时视频流。集成采用「服务端 Open API + 客户端 SDK」分离架构：服务端负责世界生命周期管理与凭证换取，客户端通过 RTC 通道完成推流播放与实时交互。本文汇总三种体验模式的能力边界、关键参数、调用方式与错误码处理要点，供接入开发参考。

## 支持的模型与功能

HappyOyster 按体验模式拆分为三套独立部署的接口，详见 [HappyOyster](../../raw/model-api-reference/world-model-api-reference/happyoyster.md) 中的 Open API 目录（Adventure / Directing / Acting）。

| 模式 | 输入 | 交互方式 | 典型场景 |
| --- | --- | --- | --- |
| 世界探索 Adventure | Prompt + 首帧图（横屏） | 方向 / 视角 / 动作指令（`sendCommand`） | 互动游戏、可玩世界、AI 陪伴、教育模拟 |
| 实时导演 Directing | Prompt（`simple`）或结构化剧本（`scriptlist`）+ 首帧图，可选参考图 | 文本指令 / 剧本列表；支持暂停、回溯、恢复 | 互动短剧、影视预演、内容二创 |
| 角色演绎 Acting（邀测中） | Prompt + 首帧图（默认竖屏 9:16，可 16:9） | 文本指令；支持暂停、恢复，**不支持回溯** | 视频通话、竖屏陪伴 |

核心概念（见 [HappyOyster 概述](../../raw/model-api-reference/world-model-api-reference/happyoyster/happyoyster-overview.md)）：

- **World**：完整的数字世界定义（角色、场景、剧本），可预制、可复用。
- **Travel**：基于某个 World 发起的一次实时体验会话，经历「初始化 → 准备 → 运行 →（暂停 / 回溯）→ 结束」。
- **ticket**：一次性进房凭证，由服务端换取后下发客户端。
- **token**（临时 API Key）：客户端 SDK 的 HTTP 层鉴权凭证，需定期续期。

### 能力矩阵（服务端 vs 客户端）

| 能力 | Open API（服务端） | SDK（客户端） |
| --- | --- | --- |
| 创建 / 管理 World、轮询构建状态 | ✅ | ❌ |
| 换取 ticket | ✅ | ❌（仅消费） |
| 注入鉴权 token | ❌ | ✅ `updateToken` |
| 进房 + RTC 建连、视频播放 | ❌ | ✅（Acting 按回包 `aspectRatio` 定横竖屏） |
| 文本指令 | ✅ `instruct` | ✅ `sendInstruct` |
| 操控指令 | ❌ | ✅ `sendCommand`（Acting 不可用） |
| 暂停 / 恢复 | ✅ | ✅ 仅 Directing / Acting |
| 回溯 | ✅ `rewind`（仅 Directing） | ✅ 仅 Directing |
| 更新剧本 | ✅ `update-script`（仅 Directing `scriptlist`） | ❌ |
| 查询历史 Travel、获取视频产物 | ✅ | ❌ |

SDK 不负责世界的创建与管理；Directing 的 Script List 模式仅在服务端接入，SDK 只参与推流、播放与文本指令输入。

## 关键参数

| 参数 | 说明 |
| --- | --- |
| `prompt` | 自然语言描述。Acting 必填；超长返回 `400000` |
| `firstFrameImage` | 首帧图。Adventure、Acting 必填；Directing `simple` 可选、`scriptlist` 必填 |
| `aspectRatio` | 画幅比例。**仅 Acting 生效**（缺省 `9:16`，可传 `16:9`）；Directing 传入会被忽略 |
| `mode` | 子模式标识，须与当前模型匹配（如 Directing 的 `simple` / `scriptlist`） |
| `creationModel` / `uploadMode` / `resolution` / `perspective` | 取值非法均返回 `400000` |
| `ticket` | 一次性进房凭证，过期 `401010`、已使用 `401011` |
| `failCode` | 结束 Travel 时上报的失败原因（如客户端超时未收到推流） |

**画幅规则**

- Adventure：必须上传首帧图，视频画幅按首帧图比例。
- Directing：上传首帧图时须为横屏（宽高比 1.5–2.0），画幅按首帧图。
- Acting：画幅由 `aspectRatio` 控制，首帧宽高比须与目标画幅匹配，否则返回 `400000`；进房 / 世界详情会回显该字段，客户端据此设置播放器方向。

## 使用方式

### 鉴权分工

| 维度 | 服务端 Open API | 客户端 SDK |
| --- | --- | --- |
| 调用方 | 您的后端服务 | App / Web 前端 |
| 凭证 | 主 API Key（`sk-` 开头，长期有效，仅服务端持有） | 临时 API Key（token）+ 一次性 ticket |
| 通信 | 标准 HTTPS REST | RTC 实时音视频通道（SDK 内部封装） |
| 平台 | 任意后端语言（Python / Java / Node.js 等） | Android、iOS、Web |

所有接口经百炼平台网关鉴权。World 管理、Travel 列表、产物等接口仅允许主 API Key，误用临时 Key 返回 `403003`。

### 典型接入流程

1. 服务端用主 API Key 创建 World（Prompt + 首帧图）。
2. 轮询构建状态至 `ready`（未就绪时换凭证 / 进房返回 `403002`）。
3. 服务端换取 ticket 与临时 token，下发客户端。
4. 客户端注入 token（`updateToken`），携 ticket 进房，SDK 完成 RTC 建连与视频渲染。
5. 体验中通过 `sendInstruct` / `sendCommand` 交互，按需暂停、恢复、回溯。
6. 结束 Travel，服务端查询历史与视频产物（`artifacts`）。

各模式的完整请求 / 响应字段以对应 Open API 参考为准：Adventure、Directing、Acting（邀测中）三份文档均列于 [HappyOyster](../../raw/model-api-reference/world-model-api-reference/happyoyster.md) 目录下。

### 响应结构

网关鉴权通过后（含业务错误），统一返回 HTTP 200：

```json
{
  "code": 0,
  "message": null,
  "data": {}
}
```

- `code`：`0` 成功，非 `0` 为业务错误。
- `message`：可读错误信息，成功时为 `null`。
- `data`：业务数据，错误时通常为 `null`。

网关层的 AK、签名、时间戳等鉴权失败不遵循该结构，直接以 4xx / 5xx 返回。

### 常见错误码

完整列表见 [HappyOyster 错误码](../../raw/model-api-reference/world-model-api-reference/happyoyster/happyoyster-error-code.md)。

| code | 含义 | 处理建议 |
| --- | --- | --- |
| `400000` | 请求参数无效 | 校正 `mode` / `prompt` / `firstFrameImage` / `aspectRatio` 等入参 |
| `400001` | 图片 URL 拉取或转存失败 | 检查 URL 可访问性与有效期后重建 World |
| `401010` / `401011` | ticket 过期 / 已使用 | 重新换取 ticket |
| `403001` | World 不存在、不归属或跨模型 | 核对 ID 与所属模型 |
| `403002` | World 未 `ready` | 先轮询构建状态 |
| `403003` | 接口仅允许主 API Key | 改用 `sk-` 主 Key |
| `403004` / `403005` | 内容安全 / 图片版权校验不通过 | 调整文本或更换合规图片 |
| `403007` / `403008` | 能力未开通 / 容量配置不可用 | 确认开通状态，稍后重试或联系扩容 |
| `404000` | Travel 不存在、不归属、跨模型或无产物 | 核对 Travel ID |
| `409000` | 与当前资源状态冲突 | 检查状态机；对不支持该接口的模型调用同样返回 |
| `429001` / `429002` | 并发已满 / 容量不足 | 稍后重试或提升规格 |
| `500000` / `500001` | 系统内部错误 / 推流资源分配失败 | 重试 |

删除 World 的特例：同账号下已不存在的 ID 返回 `code=0, deleted=false`；仅跨账号、workspace 或跨模型 ID 才返回 `403001`。

### Travel 失败 errorCode

`status=failed` 的 Travel 会额外返回 `errorCode` 与英文 `errorMessage`：

| errorCode | 说明 |
| --- | --- |
| `TRAVEL_SESSION_INIT_FAILED` | 推理会话初始化失败，多为推理资源不足 |
| `TRAVEL_NO_STREAM_AUTO_END` | 客户端超时未收到推流，通过结束 Travel 传 `failCode` 结束 |
| `TRAVEL_STREAM_CREATE_FAILED` | 推流通道创建失败 |
| `CONTENT_VIDEO_MODERATION_REJECTED` | 画面被内容安全策略中止 |
| `TRAVEL_RUNTIME_FAILED` | 其它运行期失败或未记录具体原因 |

同一 `errorCode` 在查询接口与结束 Travel 响应中的 `errorMessage` 文案可能不同，**请按 `errorCode` 分支处理，不要匹配 `errorMessage`**。未列出的 `errorCode` 按未知失败处理。

## 限制和注意事项

- **跨模型隔离**：World 与 Travel 严格属于其创建模型，跨模型访问统一返回 `403001`（World）/ `404000`（Travel），不泄露资源是否存在。
- **模式能力差异**：Acting 不支持 `rewind` 与 `sendCommand`；Adventure 调用暂停 / 恢复被 SDK 以 `103003` 拒绝；`update-script` 仅适用于 Directing `scriptlist`，Acting 与 Directing `simple` 调用返回 `409000`。
- **首帧图约束**：Directing 上传的首帧图必须横屏（宽高比 1.5–2.0）；Acting 首帧宽高比须与 `aspectRatio` 一致。
- **凭证时效**：ticket 一次性且短时效，token 需定期续期，切勿把主 API Key 下发到客户端。
- **用量统计**：控制台「模型用量」模块暂不支持世界模型统计，需通过阿里云账单查看。
- **Acting 处于邀测阶段**，接入前需确认已开通对应模型能力（否则 `403007`）。

> **注意**：关于「不支持的接口」的错误返回，[HappyOyster 概述](../../raw/model-api-reference/world-model-api-reference/happyoyster/happyoyster-overview.md) 指出 Adventure 的暂停 / 恢复、非 Directing 的回溯在 SDK 侧以 `103003` 拒绝，而 [HappyOyster 错误码](../../raw/model-api-reference/world-model-api-reference/happyoyster/happyoyster-error-code.md) 说明服务端对此类调用可能返回 `409000`，部分模型的 `rewind` 也可能返回 `500000`。两侧错误码体系不同，客户端与服务端需分别做兼容分支，不要假设唯一返回值。

> **注意**：`aspectRatio` 在不同模式下语义不一致——Directing 创建时传入会被静默忽略（画幅取决于首帧图），Acting 则由该字段决定画幅并校验首帧比例。复用同一套创建逻辑时务必按模式区分处理。

## 来源文档

- [HappyOyster](../../raw/model-api-reference/world-model-api-reference/happyoyster.md) · [官网](https://help.aliyun.com/zh/model-studio/happyoyster)
- [HappyOyster 概述](../../raw/model-api-reference/world-model-api-reference/happyoyster/happyoyster-overview.md) · [官网](https://help.aliyun.com/zh/model-studio/happyoyster-overview)
- [HappyOyster 错误码](../../raw/model-api-reference/world-model-api-reference/happyoyster/happyoyster-error-code.md) · [官网](https://help.aliyun.com/zh/model-studio/happyoyster-error-code)


