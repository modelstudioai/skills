# world model api reference happyoyster quick start

HappyOyster 是百炼平台上的世界模型（World Model）服务，采用**服务端 Open API + 客户端 SDK** 分离的接入架构：服务端负责世界的创建与管理、凭证签发、产物导出，客户端 SDK 负责 RTC 建连与实时互动。本页汇总端到端接入所需的支持模式、鉴权凭证、调用流程与关键限制，帮助开发者快速完成首次打通。完整入口见 [快速开始](../../raw/model-api-reference/world-model-api-reference/happyoyster/happyoyster-quick-start.md)。

## 支持的模式与功能

服务端 Open API 按体验模式拆分为三套独立接口，需按业务选择对应模式的接口，不可混用。

| 模式 | 英文名 | 交互指令 | 过程控制 |
| --- | --- | --- | --- |
| 世界探索 | Adventure | `sendCommand`（方向 / 视角 / 动作） | 不支持暂停、回溯 |
| 实时导演 | Directing | `sendInstruct`（文本指令驱动剧情） | `pause` / `rewind` / `resume` |
| 角色演绎 | Acting | `sendInstruct`（文本指令） | `pause` / `resume`，不支持 `rewind` |

每种模式均提供四类服务端接口：创建世界、查询世界构建状态、获取体验凭证（ticket）、查询 Travel 产物。

> **注意**：SDK **不负责**世界的创建与管理，仅负责客户端实时体验；World 与 Travel 严格属于其创建模型，跨模型访问会返回 `403001`（world）或 `404000`（travel）。

## 关键参数与鉴权凭证

所有接口通过百炼平台网关鉴权，涉及三类凭证，详见 [获取鉴权凭证](../../raw/model-api-reference/world-model-api-reference/happyoyster/happyoyster-quick-start/happyoyster-auth-setup.md)。

| 凭证 / 参数 | 使用方 | 用途 | 有效期 |
| --- | --- | --- | --- |
| API Host | 服务端 + 客户端 | 网关地址，从控制台「业务空间管理」页复制 | 长期 |
| 主 API Key | **仅服务端** | 调用所有 Open API（管理世界、换取 ticket、签发临时 Key、查询产物） | 长期 |
| 临时 API Key（SDK 中称 `token`） | 客户端 SDK | SDK HTTP 层鉴权，通过 `updateToken` 注入 | 默认 1 分钟，最长 30 分钟（`expire_in_seconds`） |
| ticket | 客户端 SDK | 单次进房凭证，由服务端换取后下发 | 30 分钟，一次性 |

凭证流转：主 API Key 只留在服务端 → 服务端签发临时 API Key 与 ticket → 下发客户端 → 客户端 `updateToken` 注入 token、`startTravel(ticket)` 进房。

> **注意**：API Host 与 API Key 必须属于**同一业务空间**，否则返回 `AccessDenied`。主 API Key 切勿下发到客户端或打包进 App 分发。

## 使用方式

### 一、准备世界（服务端 Open API）

1. 调用对应模式的**创建世界**接口。
2. 以 **3–5 秒**间隔轮询**查询世界构建状态**，直至状态为 `ready`。
3. 用主 API Key 调用**获取体验凭证**接口，取得一次性 `ticket`（与 Travel 一一绑定）。
4. 将 `ticket` 与临时 API Key（作为 SDK 的 `token`）一并下发给客户端。

### 二、实时体验（客户端 SDK）

```text
initialize(apiHost) → updateToken(tempApiKey) → startTravel(ticket)
  → attachVideo() 挂载视图 → sendCommand / sendInstruct 互动
  → pause / rewind / resume（按模式支持）→ endTravel()
```

- Acting 模式需依据进房回包的 `aspectRatio` 设置视频容器方向。
- token 过期时向自有服务端重新请求并再次 `updateToken`，**无需重新换取 ticket**。
- 每次开始新的 Travel 必须重新换取 ticket。

完整阶段说明见 [接入流程](../../raw/model-api-reference/world-model-api-reference/happyoyster/happyoyster-quick-start/happyoyster-integration-flow.md)。

### 三、获取产物（服务端 Open API）

Travel 结束后用主 API Key 轮询**查询 Travel 产物**接口，直至 `composeStatus = ready`。推荐对外交付 `video.withInstructionAndWatermark`（指令 + 水印合成版）。

### SDK 与 Demo

| 平台 | SDK 包 | 说明 |
| --- | --- | --- |
| Android | Maven `cn.happyoyster:opensdk` | 最新稳定版，提供 Playground 体验 |
| iOS | CocoaPods `HappyOysterSDK` | 1.0.3，公开 Trunk |
| Web | npm `@happy-oyster/js-sdk` | 官方 Demo 附带 Node 服务 |

服务端参考实现提供 Node 与 Python 两版，通过 `/server-api/*` 演示临时 API Key 签发、ticket 换取、World / 历史 / 产物接口逻辑。各端接入指南、API 参考与 Demo 仓库地址见 [下载 SDK 与 Demo](../../raw/model-api-reference/world-model-api-reference/happyoyster/happyoyster-quick-start/happyoyster-sdk-and-demo.md)。

> **注意**：iOS SDK 文档标注为固定版本 `1.0.3`，而 Android 指向「最新稳定版」，各端能力与版本节奏可能不一致；集成前请以对应平台的 API 参考为准核对方法可用性。

## 限制与注意事项

- **凭证隔离**：主 API Key 仅服务端持有，客户端永不接触；生产环境必须在自有后端实现签发逻辑，不要直接依赖 Demo 中的服务。
- **token 续期**：临时 API Key 默认仅 1 分钟有效，长时体验必须实现自动续期与重新 `updateToken`，否则 HTTP 层鉴权失败；可通过 `expire_in_seconds` 延长至最长 30 分钟。
- **ticket 一次性**：30 分钟内使用一次即失效，不可复用于多次 Travel。
- **模式能力差异**：Adventure 无暂停 / 回溯；Acting 无 `rewind`；仅 Directing 支持完整过程控制。
- **模型隔离**：World / Travel 不可跨创建模型访问（`403001` / `404000`）。
- **轮询节奏**：世界构建状态建议 3–5 秒间隔；产物需等到 `composeStatus = ready` 再取用。
- **资源释放**：体验结束务必调用 `endTravel` 释放 RTC 与相关资源。

## 来源文档

- [快速开始](../../raw/model-api-reference/world-model-api-reference/happyoyster/happyoyster-quick-start.md) · [官网](https://help.aliyun.com/zh/model-studio/happyoyster-quick-start)
- [获取鉴权凭证](../../raw/model-api-reference/world-model-api-reference/happyoyster/happyoyster-quick-start/happyoyster-auth-setup.md) · [官网](https://help.aliyun.com/zh/model-studio/happyoyster-auth-setup)
- [接入流程](../../raw/model-api-reference/world-model-api-reference/happyoyster/happyoyster-quick-start/happyoyster-integration-flow.md) · [官网](https://help.aliyun.com/zh/model-studio/happyoyster-integration-flow)
- [下载 SDK 与 Demo](../../raw/model-api-reference/world-model-api-reference/happyoyster/happyoyster-quick-start/happyoyster-sdk-and-demo.md) · [官网](https://help.aliyun.com/zh/model-studio/happyoyster-sdk-and-demo)


