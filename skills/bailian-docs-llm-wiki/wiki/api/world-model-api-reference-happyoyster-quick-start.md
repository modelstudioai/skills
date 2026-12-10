# world model api reference happyoyster quick start

HappyOyster 是百炼平台上的世界模型（World Model）服务，采用**服务端 Open API + 客户端 SDK** 分离的接入架构：服务端负责世界的创建、凭证签发与产物导出，客户端 SDK 负责 RTC 建连与实时互动。本页汇总端到端接入所需的体验模式、鉴权凭证、调用流程与关键限制，便于开发者快速完成首次接入。完整入口见 [快速开始](../../raw/model-api-reference/world-model-api-reference/happyoyster/happyoyster-quick-start.md)。

## 支持的体验模式与功能

服务端 Open API 按体验模式拆分为三套独立接口，需按业务选择对应模式的接口，不可混用。

| 模式 | 交互接口 | 暂停 `pause` / 恢复 `resume` | 回溯 `rewind` |
| --- | --- | --- | --- |
| Adventure（世界探索） | `sendCommand`（方向 / 视角 / 动作指令） | 不支持 | 不支持 |
| Directing（实时导演） | `sendInstruct`（文本指令驱动剧情） | 支持 | 支持 |
| Acting（角色演绎） | `sendInstruct`（文本指令） | 支持 | 不支持 |

三种模式均提供：创建世界、查询世界构建状态、获取体验凭证（ticket）、查询 Travel 产物四类服务端接口。客户端 SDK 统一封装 RTC 建连、视频播放与交互指令，**不负责世界的创建与管理**。

## 鉴权凭证与关键参数

所有接口经百炼平台网关鉴权，涉及 API Host 与三类凭证（详见 [获取鉴权凭证](../../raw/model-api-reference/world-model-api-reference/happyoyster/happyoyster-quick-start/happyoyster-auth-setup.md)）：

| 凭证 | 使用方 | 用途 | 有效期 |
| --- | --- | --- | --- |
| API Host | 服务端 + 客户端 SDK | 网关地址，控制台「业务空间管理」页复制 | — |
| 主 API Key | 仅服务端 | 调用全部 Open API（管理世界、换 ticket、生成临时 Key、查产物） | 长期 |
| 临时 API Key（SDK 中称 `token`） | 客户端 SDK | SDK HTTP 层鉴权，通过 `updateToken` 注入 | 默认 1 分钟，最长 30 分钟（`expire_in_seconds` 配置），需续期 |
| `ticket` | 客户端 SDK | 单次进房凭证，与 Travel 一一绑定 | 30 分钟，一次性 |

关键约束：

- API Host 与 API Key 必须属于**同一业务空间**，否则返回 `AccessDenied`。
- 主 API Key 只存于服务端，禁止下发客户端或打包进 App。
- 临时 API Key 过期后重新生成并 `updateToken` 注入即可，**无需重新换取 ticket**。
- 每次开始新的 Travel 必须重新换取 ticket。

## 接入流程

流程分三阶段，详见 [接入流程](../../raw/model-api-reference/world-model-api-reference/happyoyster/happyoyster-quick-start/happyoyster-integration-flow.md)。

### 一、准备世界（服务端 Open API）

1. 按模式调用对应的「创建世界」接口。
2. 以 **3–5 秒**间隔轮询「查询世界构建状态」，直至状态为 `ready`。
3. 用主 API Key 调用对应模式的「获取体验凭证」，取得一次性 `ticket`。
4. 将 `ticket` 与临时 API Key（作为 SDK 的 `token`）一并下发给客户端。

### 二、实时体验（客户端 SDK）

1. `initialize` + `updateToken`：注入 API Host 与临时 API Key。
2. `startTravel(ticket)`：SDK 自动进房并建立 RTC 连接。
3. `attachVideo()`：将返回的视图挂载到布局；Acting 模式需依据进房回包的 `aspectRatio` 设置容器方向。
4. 实时互动：Adventure 用 `sendCommand`，Directing / Acting 用 `sendInstruct`。
5. 过程控制：按上表能力调用 `pause` / `resume` / `rewind`。
6. `endTravel`：结束体验并释放 RTC 与资源。

### 三、获取产物（服务端 Open API）

Travel 结束后，用主 API Key 轮询对应模式的「查询 Travel 产物」接口，直至 `composeStatus = ready`。推荐对外交付 `video.withInstructionAndWatermark`（指令 + 水印合成版）。

## SDK 与 Demo

各端 SDK 包与参考实现见 [下载 SDK 与 Demo](../../raw/model-api-reference/world-model-api-reference/happyoyster/happyoyster-quick-start/happyoyster-sdk-and-demo.md)。

| 平台 | 包坐标 | Demo |
| --- | --- | --- |
| Android | Maven `cn.happyoyster:opensdk`（最新稳定版） | happyoyster-sdk-demo-android，另有 Playground |
| iOS | CocoaPods `HappyOysterSDK`（1.0.3，公开 Trunk） | happyoyster-sdk-demo-ios |
| Web | npm `@happy-oyster/js-sdk` | happyoyster-sdk-demo-web（附带 Node 服务） |

服务端参考实现提供 Node 与 Python 两版，通过 `/server-api/*` 演示临时 API Key 签发、ticket 换取，以及 World、历史、产物等接口逻辑。

> **注意**：Demo 中的服务端仅供自建后端参考，**生产环境必须在自有后端实现**，不要直接依赖 Demo 服务。

## 限制与注意事项

- **模型归属隔离**：World 与 Travel 严格属于其创建模型，跨模型访问返回 `403001`（world）或 `404000`（travel）。
- **模式能力差异**：Adventure 不支持暂停与回溯；Acting 不支持 `rewind`。客户端 UI 应按模式裁剪控制项。
- **凭证时效**：临时 API Key 默认仅 1 分钟，长会话必须实现续期逻辑（可通过 `expire_in_seconds` 延长至最多 30 分钟）；ticket 使用后即失效。

> **注意**：iOS SDK 文档标注为固定版本 1.0.3，而 Android 标注为「最新稳定版」，各端版本节奏不一致；集成前请以对应包仓库的实际最新版本为准，避免按文档版本号硬编码依赖。

> **注意**：`ticket` 的 30 分钟有效期指「换取后必须在此时限内进房」，与 Travel 的持续时长无关；Travel 期间的鉴权由临时 API Key 续期维持。

## 来源文档

- [快速开始](../../raw/model-api-reference/world-model-api-reference/happyoyster/happyoyster-quick-start.md) · [官网](https://help.aliyun.com/zh/model-studio/happyoyster-quick-start)
- [接入流程](../../raw/model-api-reference/world-model-api-reference/happyoyster/happyoyster-quick-start/happyoyster-integration-flow.md) · [官网](https://help.aliyun.com/zh/model-studio/happyoyster-integration-flow)
- [获取鉴权凭证](../../raw/model-api-reference/world-model-api-reference/happyoyster/happyoyster-quick-start/happyoyster-auth-setup.md) · [官网](https://help.aliyun.com/zh/model-studio/happyoyster-auth-setup)
- [下载 SDK 与 Demo](../../raw/model-api-reference/world-model-api-reference/happyoyster/happyoyster-quick-start/happyoyster-sdk-and-demo.md) · [官网](https://help.aliyun.com/zh/model-studio/happyoyster-sdk-and-demo)


