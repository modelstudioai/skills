# world model api reference happyoyster

HappyOyster 是阿里云百炼平台提供的实时交互开放式世界模型，支持通过自然语言 Prompt 和首帧图生成可实时演绎、探索的数字世界。该模型采用服务端 Open API 与客户端 SDK 分离的架构，提供世界探索（Adventure）、实时导演（Directing）和角色演绎（Acting）三种体验模式，适用于互动剧、AI 陪伴及可玩世界等场景。

## 核心功能与模式

HappyOyster 根据业务需求划分为三种独立部署的体验模式，各模式在输入要求、交互能力及画幅规则上存在显著差异。详细的功能对比参见 [HappyOyster 概述](../../raw/model-api-reference/world-model-api-reference/happyoyster/happyoyster-overview.md)。

| 模式 | 适用场景 | 关键特性 | 画幅限制 |
| :--- | :--- | :--- | :--- |
| **世界探索 (Adventure)** | 互动游戏、虚拟导游 | 支持方向/视角/动作指令；不支持暂停/回溯 | 必须上传横屏首帧图，画幅随首帧比例 |
| **实时导演 (Directing)** | 互动短剧、影视预演 | 支持文本指令、剧本列表；支持暂停、**回溯** | `simple` 可选首帧，`scriptlist` 必填横屏首帧；创建时传入的 `aspectRatio` 被忽略 |
| **角色演绎 (Acting)** | 视频通话、竖屏陪伴 | 支持文本指令；支持暂停/恢复；**不支持回溯** | 默认竖屏 9:16，可显式传 16:9；首帧宽高比须与目标画幅匹配 |

> **注意**：不同模式对“回溯”和“暂停”的支持情况不同。Adventure 调用暂停/恢复会返回错误码 `103003`；Acting 完全不支持回溯接口。开发者需严格遵循对应模式的接口能力矩阵进行开发。

## 集成架构与鉴权

HappyOyster 采用标准的 C/S 分离架构，所有接口均通过阿里云百炼平台网关鉴权。

### 1. 服务端 (Open API)
*   **职责**：管理 World 全生命周期（创建、状态轮询、删除）、换取进房凭证（ticket）、查询历史 Travel 及获取视频产物。
*   **鉴权方式**：使用主 API Key（长期有效，仅服务端持有），通过标准 HTTPS REST 请求调用。
*   **接口分类**：按体验模式拆分为 Adventure、Directing、Acting 三套独立接口。

### 2. 客户端 (SDK)
*   **职责**：RTC 建连、实时视频渲染、发送交互指令（如 `sendCommand`, `sendInstruct`）、接收状态回调。
*   **鉴权方式**：使用临时 API Key（token）+ 一次性 ticket（短时效）。Token 由服务端签发后注入 SDK，需定期续期。
*   **支持平台**：Android、iOS、Web。

> **注意**：SDK **不负责**世界的创建与管理。实时导演的结构化剧本（Script List）仅在服务端接入，SDK 仅参与推流、播放与文本指令输入。跨模型访问资源（如用 Directing 的 ID 去查 Adventure 的 Travel）会返回权限错误。

## 关键参数与使用流程

典型的端到端接入流程如下：

1.  **创建 World**：服务端调用 Open API，传入 `prompt`、`firstFrameImage` 及模式特定参数（如 `mode`, `aspectRatio`）。
2.  **轮询状态**：服务端轮询 World 构建状态，直至状态变为 `ready`。
3.  **换取凭证**：服务端调用接口获取一次性 `ticket` 和临时 `token`。
4.  **下发凭证**：将 `ticket` 和 `token` 下发给客户端。
5.  **进房体验**：客户端 SDK 使用凭证建立 RTC 连接，开始实时视频流播放与交互。
6.  **结束与导出**：体验结束后，服务端可查询历史 Travel 并获取视频产物 URL。

### 重要参数说明
*   **firstFrameImage**：首帧图 URL。Adventure 和 Acting 模式必填；Directing 模式下 `scriptlist` 子模式必填。
*   **aspectRatio**：画幅比例。Acting 模式缺省为 `9:16`，可设为 `16:9`；其他模式通常由首帧图决定或忽略此参数。
*   **mode**：指定体验模式，取值需与调用的具体 API 路径匹配，否则返回 `400000`。

## 错误处理与限制

HappyOyster Open API 统一返回 HTTP 200，业务结果通过 Body 中的 `code` 字段区分。详细的错误码定义及处理建议请查阅 [HappyOyster 错误码](../../raw/model-api-reference/world-model-api-reference/happyoyster/happyoyster-error-code.md)。

### 常见业务错误码
| Code | 含义 | 处理建议 |
| :--- | :--- | :--- |
| `400000` | 请求参数无效 | 检查 `mode`、`prompt` 长度、图片格式及 `aspectRatio` 合法性。 |
| `401010` / `401011` | Ticket 无效/已过期/已使用 | Ticket 为一次性凭证，需重新调用服务端接口换取新 Ticket。 |
| `403001` | World 不存在或不归属当前模型 | 确认 World ID 正确且属于当前调用的模型类型。 |
| `403002` | World 未就绪 | 先轮询构建状态至 `ready` 后再尝试进房或换凭证。 |
| `403003` | 权限不足 | 部分管理接口仅允许主 API Key 调用，请勿使用临时 Token。 |
| `409000` | 资源状态冲突 | 如对不支持暂停的模式调用暂停接口，或对非 `ready` 状态的 World 进行操作。 |
| `429001` | 并发已满 | 稍后重试或提升服务规格。 |

### Travel 失败特殊处理
当 Travel 状态为 `failed` 时，响应中会包含结构化的 `errorCode`（如 `TRAVEL_SESSION_INIT_FAILED`）。请注意，同一 `errorCode` 在不同接口响应中的 `errorMessage` 文案可能不一致，**务必依据 `errorCode` 进行逻辑分支处理，而非匹配 `errorMessage` 字符串**。

### 其他限制
*   **内容安全**：输入的 Prompt 和图片需通过内容安全策略校验，违规内容将返回 `403004` 或 `403005`。
*   **用量统计**：控制台“模型用量”模块暂不支持世界模型统计，需通过阿里云账单页面查看消耗详情。

## 来源文档

- [HappyOyster](../../raw/model-api-reference/world-model-api-reference/happyoyster.md) · [官网](https://help.aliyun.com/zh/model-studio/happyoyster)
- [HappyOyster 概述](../../raw/model-api-reference/world-model-api-reference/happyoyster/happyoyster-overview.md) · [官网](https://help.aliyun.com/zh/model-studio/happyoyster-overview)
- [HappyOyster 错误码](../../raw/model-api-reference/world-model-api-reference/happyoyster/happyoyster-error-code.md) · [官网](https://help.aliyun.com/zh/model-studio/happyoyster-error-code)


