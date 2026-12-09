# world model api reference happyoyster quick start

HappyOyster 是百炼平台提供的世界模型（World Model）服务，采用**服务端 Open API + 客户端 SDK** 分离的接入架构：服务端负责世界创建、凭证签发与产物导出，客户端 SDK 负责 RTC 建连与实时互动体验。本文汇总端到端接入所需的鉴权凭证、三阶段接入流程、各端 SDK 资源及关键限制，帮助开发者快速完成首次集成。完整入口见 [快速开始](../../raw/model-api-reference/world-model-api-reference/happyoyster/happyoyster-quick-start.md)。

## 支持的模式与功能

服务端 Open API 按体验模式拆分为三套独立接口，需根据业务选择对应模式；World 与 Travel 严格属于其创建模型，不可跨模式访问。

| 模式 | 说明 | 交互方式 | 过程控制 |
| --- | --- | --- | --- |
| Adventure（世界探索） | 自由探索生成的世界 | `sendCommand`：方向 / 视角 / 动作指令 | 不支持暂停、回溯 |
| Directing（实时导演） | 文本指令驱动剧情 | `sendInstruct`：文本指令 | 支持 `pause`、`rewind`、`resume` |
| Acting（角色演绎） | 角色化实时演绎 | `sendInstruct`：文本指令 | 支持 `pause`、`resume`，不支持 `rewind` |

> **注意**：SDK **不负责**世界的创建与管理，仅承担客户端实时体验；世界生命周期管理必须通过服务端 Open API 完成。跨模型访问 World 返回 `403001`，跨模型访问 Travel 返回 `404000`。

## 鉴权凭证与关键参数

所有接口经百炼平台网关鉴权，涉及三种凭证，详见 [获取鉴权凭证](../../raw/model-api-reference/world-model-api-reference/happyoyster/happyoyster-quick-start/happyoyster-auth-setup.md)。

| 凭证 | 使用方 | 用途 | 有效期 |
| --- | --- | --- | --- |
| 主 API Key | 仅服务端 | 调用全部 Open API（管理世界、换取 ticket、生成临时 API Key、查询产物） | 长期 |
| 临时 API Key（SDK 中称 `token`） | 客户端 SDK | SDK HTTP 层鉴权，通过 `updateToken` 注入 | 默认 1 分钟，最长 30 分钟（`expire_in_seconds` 配置），需续期 |
| ticket | 客户端 SDK | 单次进入房间的一次性凭证 | 30 分钟，一次性 |

关键参数与约束：

- **API Host**：从百炼控制台「业务空间管理」页面复制，服务端与客户端 SDK 均需配置。API Host 与 API Key 必须属同一业务空间，否则返回 `AccessDenied`。
- **`expire_in_seconds`**：生成临时 API Key 时指定有效期，上限 30 分钟。过期后重新生成并再次 `updateToken` 即可，**无需重新换取 ticket**。
- **ticket 与 Travel 一一绑定**：每次开始新的 Travel 都必须重新换取，使用后失效。

> **注意**：主 API Key 仅限服务端持有，切勿下发到客户端或打包进 App 分发；客户端只使用临时 API Key。

## 接入流程

完整三阶段流程见 [接入流程](../../raw/model-api-reference/world-model-api-reference/happyoyster/happyoyster-quick-start/happyoyster-integration-flow.md)。

### 一、准备世界（服务端 Open API）

1. **创建世界**：按模式调用对应的「创建世界」接口。
2. **轮询构建状态**：以 3–5 秒间隔查询，直至状态为 `ready`。
3. **换取 ticket**：用主 API Key 调用对应模式的「获取体验凭证」接口。
4. **下发凭证**：将 `ticket` 与临时 API Key（作为 SDK 的 `token`）一并下发给客户端。

### 二、实时体验（客户端 SDK）

1. `initialize` + `updateToken`：注入 API Host 与临时 API Key。
2. `startTravel(ticket)`：SDK 自动进房并建立 RTC 连接。
3. `attachVideo()`：将返回视图挂载到布局；Acting 模式需依据进房回包的 `aspectRatio` 设置容器方向。
4. 实时互动：Adventure 用 `sendCommand`，Directing / Acting 用 `sendInstruct`。
5. `endTravel`：结束体验，释放 RTC 与资源。

### 三、获取产物（服务端 Open API）

Travel 结束后，用主 API Key 轮询对应模式的「查询 Travel 产物」接口，直至 `composeStatus = ready`。推荐对外交付 `video.withInstructionAndWatermark`（指令 + 水印合成版）。

## SDK 与 Demo 资源

各端 SDK 包、接入指南与开源 Demo 见 [下载 SDK 与 Demo](../../raw/model-api-reference/world-model-api-reference/happyoyster/happyoyster-quick-start/happyoyster-sdk-and-demo.md)。

| 平台 | SDK 包 | Demo |
| --- | --- | --- |
| Android | Maven：`cn.happyoyster:opensdk`（最新稳定版） | GitHub 源码 + Playground 体验 |
| iOS | CocoaPods：`HappyOysterSDK`（1.0.3，公开 Trunk） | GitHub 源码 |
| Web | npm：`@happy-oyster/js-sdk` | 开箱即用前端 Demo（附带 Node 服务） |

服务端参考实现提供 Node 与 Python 两个版本，演示临时 API Key 签发、ticket 换取以及 World / 历史 / 产物等接口逻辑。

> **注意**：生产环境请在自有后端实现服务端逻辑，不要直接依赖 Demo 中的服务。

## 限制与注意事项汇总

- **凭证安全**：主 API Key 永不出服务端；临时 API Key 默认仅 1 分钟有效，客户端需实现续期逻辑（重新请求服务端并 `updateToken`）。
- **ticket 一次性**：30 分钟内单次使用，新 Travel 必须重新换取；token 续期不影响已持有的 ticket。
- **业务空间一致性**：API Host 与 API Key 跨业务空间会触发 `AccessDenied`。
- **模型隔离**：World / Travel 不可跨模式访问（`403001` / `404000`）。
- **能力差异**：Adventure 无暂停 / 回溯；Acting 无 `rewind`；仅 Directing 支持完整过程控制，选型时需据此评估。
- **轮询节奏**：世界构建状态建议 3–5 秒间隔；产物需等待 `composeStatus = ready` 后再取用。

## 来源文档

- [快速开始](../../raw/model-api-reference/world-model-api-reference/happyoyster/happyoyster-quick-start.md) · [官网](https://help.aliyun.com/zh/model-studio/happyoyster-quick-start)
- [获取鉴权凭证](../../raw/model-api-reference/world-model-api-reference/happyoyster/happyoyster-quick-start/happyoyster-auth-setup.md) · [官网](https://help.aliyun.com/zh/model-studio/happyoyster-auth-setup)
- [接入流程](../../raw/model-api-reference/world-model-api-reference/happyoyster/happyoyster-quick-start/happyoyster-integration-flow.md) · [官网](https://help.aliyun.com/zh/model-studio/happyoyster-integration-flow)
- [下载 SDK 与 Demo](../../raw/model-api-reference/world-model-api-reference/happyoyster/happyoyster-quick-start/happyoyster-sdk-and-demo.md) · [官网](https://help.aliyun.com/zh/model-studio/happyoyster-sdk-and-demo)


