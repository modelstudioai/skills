# world model api reference happyoyster

HappyOyster 是百炼平台提供的实时交互式世界模型，输入自然语言 Prompt 与首帧图即可生成可实时演绎、探索的数字世界，输出为可进房的实时视频流。其 API 体系采用服务端 Open API（HTTPS REST）+ 客户端 SDK（RTC 通道）分离架构，按 Adventure / Directing / Acting 三种模式拆分为独立接口。本文汇总接入所需的模式差异、关键参数、调用方式与错误处理要点。

## 支持的模型与功能

三种体验模式各自独立部署，能力边界不同：

| 模式 | 输入 | 交互方式 | 暂停/恢复 | 回溯 |
| --- | --- | --- | --- | --- |
| 世界探索（Adventure） | Prompt + 首帧图（横屏） | 方向 / 视角 / 动作指令（`sendCommand`） | 不支持 | 不支持 |
| 实时导演（Directing） | `simple`：Prompt；`scriptlist`：结构化剧本 + 首帧图；可选参考图 | 文本指令（`sendInstruct`）/ 剧本列表 | 支持 | 支持（`rewind`） |
| 角色演绎（Acting） | Prompt + 首帧图（默认 9:16，可 16:9） | 文本指令（`sendInstruct`） | 支持 | **不支持** |

各模式的完整接口定义分别见 [Adventure Open API参考](../../raw/model-api-reference/world-model-api-reference/happyoyster/happyoyster-adventure-openapi-reference.md)、[Directing Open API参考](../../raw/model-api-reference/world-model-api-reference/happyoyster/happyoyster-directing-openapi-reference.md) 与 [Acting Open API参考（邀测中）](../../raw/model-api-reference/world-model-api-reference/happyoyster/happyoyster-acting-openapi-reference.md)。

> **注意**：Acting 目前处于邀测阶段，未开通对应能力时创建 / 换凭证 / 进房会返回 `403007`。

核心概念（详见 [HappyOyster 概述](../../raw/model-api-reference/world-model-api-reference/happyoyster/happyoyster-overview.md)）：

- **World**：世界定义（角色、场景、剧本），可预制复用，由服务端创建与管理。
- **Travel**：基于 World 的一次实时体验会话，生命周期为「初始化 → 准备 → 运行 →（暂停 / 回溯）→ 结束」。
- **ticket**：一次性进房凭证，服务端换取后下发客户端。
- **token**（临时 API Key）：客户端 SDK 的 HTTP 鉴权凭证，需定期续期（`updateToken`）。

## 关键参数

| 参数 | 说明 |
| --- | --- |
| `prompt` | 自然语言描述。Acting 必填；缺失或超长返回 `400000` |
| `firstFrameImage` | 首帧图。Adventure / Acting 必填；Directing `simple` 可选、`scriptlist` 必填 |
| `aspectRatio` | 画幅比例。**仅 Acting 生效**（缺省 `9:16`，可传 `16:9`）；Directing 传入会被忽略 |
| `creationModel` / `uploadMode` / `resolution` / `perspective` | 取值非法均返回 `400000`，以各模式接口文档为准 |
| `mode` | 须与当前调用的模型一致，否则 `400000` |
| `failCode` | 结束 Travel 时可传入，用于标记失败原因（如客户端超时未收流） |

画幅规则：

- Adventure：视频画幅按首帧图比例。
- Directing：上传首帧图时须为横屏（宽高比 1.5–2.0），画幅按首帧图。
- Acting：首帧宽高比须与目标 `aspectRatio` 匹配，否则 `400000`；进房 / 世界详情回显该字段，客户端据此设置播放器方向。

## 使用方式

### 服务端：Open API

使用主 API Key（`sk-` 开头，长期有效，仅服务端持有），标准 HTTPS REST 调用，职责包括：

1. 创建 World（Prompt + 首帧图），轮询构建状态至 `ready`。
2. 换取 ticket 与临时 token，下发给客户端。
3. Travel 控制：`instruct`（文本指令）、暂停 / 恢复、`rewind`（仅 Directing）、结束体验。
4. `update-script` 更新剧本（仅 Directing `scriptlist` 子模式）。
5. 查询历史 Travel 与视频产物（`artifacts`）。

World 管理、Travel 列表、产物等接口仅允许主 API Key，使用临时 Key 调用返回 `403003`。

### 客户端：SDK

覆盖 Android、iOS、Web 三端，使用临时 API Key + ticket 走 RTC 通道。SDK 封装建连、视频渲染、状态回调与交互指令：

- `sendCommand`：世界探索操控（仅 Adventure）。
- `sendInstruct`：文本指令（Directing / Acting）。
- `updateToken`：注入 / 续期 HTTP 鉴权 token。
- 暂停 / 恢复 / 回溯：仅对应支持的模式可用。

典型流程：**服务端创建 World → 轮询至 ready → 换取 ticket/token → 客户端进房建连 → 实时交互 → 结束 → 服务端取产物**。端到端步骤参见 [快速开始](../../raw/model-api-reference/world-model-api-reference/happyoyster/happyoyster-quick-start.md)，SDK 集成细节参见 [客户端SDK](../../raw/model-api-reference/world-model-api-reference/happyoyster/client-sdk.md)。

## 响应结构与错误处理

网关鉴权通过后，所有业务响应（含业务错误）统一返回 HTTP 200：

```json
{ "code": 0, "message": null, "data": {} }
```

`code=0` 为成功；非 0 为业务错误。网关层鉴权失败（AK、签名、时间戳）不遵循此结构，直接返回 4xx/5xx。常用错误码（完整列表见 [HappyOyster 错误码](../../raw/model-api-reference/world-model-api-reference/happyoyster/happyoyster-error-code.md)）：

| code | 含义 | 处理建议 |
| --- | --- | --- |
| `400000` / `400001` | 参数无效 / 图片 URL 拉取失败 | 校正入参；检查图片 URL 可访问性与有效期 |
| `401010` / `401011` | ticket 过期 / 已使用 | ticket 为一次性凭证，重新换取 |
| `403001` / `404000` | World / Travel 不存在、不归属或跨模型 | 检查资源 ID 与所属模型 |
| `403002` | World 未 ready | 先轮询构建状态 |
| `403004` / `403005` | 内容安全 / 图片版权校验不通过 | 调整文本或更换合规图片 |
| `409000` | 与当前资源状态冲突，或模型不支持该接口 | 检查状态机与模式能力 |
| `429001` / `429002` | 并发已满 / 容量不足 | 稍后重试或提升规格 |
| `500000` / `500001` | 内部错误 / 推流资源分配失败 | 重试 |

Travel `status=failed` 时额外返回 `errorCode`（如 `TRAVEL_SESSION_INIT_FAILED`、`TRAVEL_NO_STREAM_AUTO_END`、`CONTENT_VIDEO_MODERATION_REJECTED` 等）。**按 `errorCode` 分支处理，不要匹配 `errorMessage` 文案**——同一 errorCode 在不同接口中的文案可能不同。

> **注意**：对不支持的接口调用（如非 Directing 模式调用 `rewind`），[HappyOyster 概述](../../raw/model-api-reference/world-model-api-reference/happyoyster/happyoyster-overview.md) 描述 SDK 侧以 `103003` 拒绝，而错误码文档指出 Open API 侧可能返回 `409000` 或 `500000`。两侧错误码体系不同，请分别处理，勿混用。

## 限制和注意事项

- **跨模型隔离**：World 与 Travel 严格属于创建它的模型，跨模型访问统一返回 `403001`（World）/ `404000`（Travel），不泄露资源是否存在。
- **模式能力边界**：Acting 不支持 `rewind` 与 `sendCommand`；Adventure 调用暂停 / 恢复被 SDK 以 `103003` 拒绝；`update-script` 对 Acting 及 Directing `simple` 返回 `409000`。
- **删除语义**：同账号下删除已不存在的 World ID 返回 `code=0, deleted=false`，而非报错；跨账号 / workspace / 模型才返回 `403001`。
- **剧本模式分工**：Directing 的 Script List 仅服务端接入，SDK 只负责推流、播放与文本指令。
- **用量统计**：控制台「模型用量」暂不支持世界模型，需通过阿里云账单查看。

## 来源文档

- [HappyOyster](../../raw/model-api-reference/world-model-api-reference/happyoyster.md) · [官网](https://help.aliyun.com/zh/model-studio/happyoyster)
- [HappyOyster 概述](../../raw/model-api-reference/world-model-api-reference/happyoyster/happyoyster-overview.md) · [官网](https://help.aliyun.com/zh/model-studio/happyoyster-overview)
- [HappyOyster 错误码](../../raw/model-api-reference/world-model-api-reference/happyoyster/happyoyster-error-code.md) · [官网](https://help.aliyun.com/zh/model-studio/happyoyster-error-code)


