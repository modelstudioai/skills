# world model api reference happyoyster quick start

HappyOyster 是百炼平台提供的世界模型（World Model）实时体验服务，采用**服务端 Open API + 客户端 SDK**分离架构：服务端负责世界创建、凭证签发与产物导出，客户端 SDK 负责 RTC 建连与实时互动。本页汇总端到端接入所需的鉴权方式、三种体验模式的接口差异、SDK 选型与关键限制，帮助开发者快速完成首次集成。完整入口见 [快速开始](../../raw/model-api-reference/world-model-api-reference/happyoyster/happyoyster-quick-start.md)。

## 支持的体验模式

服务端 Open API 按体验模式拆分为三套独立接口，需根据业务选择对应模式，不可混用。

| 模式 | 说明 | 交互指令 | 过程控制 |
| --- | --- | --- | --- |
| Adventure（世界探索） | 自由探索生成的世界 | `sendCommand`（方向 / 视角 / 动作） | 不支持暂停、回溯 |
| Directing（实时导演） | 文本指令驱动剧情走向 | `sendInstruct`（文本） | 支持 `pause` / `rewind` / `resume` |
| Acting（角色演绎） | 文本指令驱动角色表演 | `sendInstruct`（文本） | 支持 `pause` / `resume`，不支持 `rewind` |

每种模式均提供「创建世界 → 查询构建状态 → 获取体验凭证 → 查询 Travel 产物」四类接口。

> **注意**：World 与 Travel 严格归属其创建模型，跨模式访问会返回 `403001`（world）或 `404000`（travel）。请勿用 Adventure 接口操作 Directing 创建的世界。

## 鉴权凭证与关键参数

所有接口经百炼平台网关鉴权，涉及三类凭证，详见 [获取鉴权凭证](../../raw/model-api-reference/world-model-api-reference/happyoyster/happyoyster-quick-start/happyoyster-auth-setup.md)。

| 凭证 | 使用方 | 用途 | 有效期 |
| --- | --- | --- | --- |
| 主 API Key | 仅服务端 | 调用全部 Open API（管理世界、换取 ticket、签发临时 Key、查询产物） | 长期 |
| 临时 API Key（SDK 中称 `token`） | 客户端 SDK | SDK HTTP 层鉴权，通过 `updateToken` 注入 | 默认 1 分钟，最长 30 分钟（`expire_in_seconds`），需续期 |
| ticket | 客户端 SDK | 单次进房凭证，由服务端换取后下发 | 30 分钟，一次性 |

关键配置项：

- **API Host**：在百炼控制台「业务空间管理」页复制，服务端与客户端 SDK 均需配置。
- **`expire_in_seconds`**：签发临时 API Key 时指定有效期，上限 1800 秒。
- **`aspectRatio`**：Acting 模式进房回包中携带，用于设置视频容器方向。
- **轮询间隔**：世界构建状态建议 3–5 秒；产物查询轮询至 `composeStatus = ready`。

> **注意**：API Host 与 API Key 必须属于同一业务空间，否则返回 `AccessDenied`。主 API Key 严禁下发到客户端或打包进 App 分发。

## 接入流程

### 一、准备世界（服务端）

1. 调用对应模式的「创建世界」接口。
2. 以 3–5 秒间隔轮询「查询世界构建状态」，直至状态为 `ready`。
3. 用主 API Key 调用「获取体验凭证」，取得一次性 `ticket`。
4. 将 `ticket` 与临时 API Key（作为 SDK 的 `token`）一并下发给客户端。

### 二、实时体验（客户端 SDK）

```text
initialize(apiHost)          // 初始化
updateToken(tempApiKey)      // 注入临时 API Key
startTravel(ticket)          // 自动进房并建立 RTC 连接
attachVideo()                // 返回视图，加入布局
sendCommand / sendInstruct   // 按模式发送交互指令
endTravel()                  // 结束并释放 RTC 与资源
```

临时 API Key 过期时，向自有服务端重新请求并再次 `updateToken` 即可，**无需重新换取 ticket**。每次开始新的 Travel 才需要新 ticket。

### 三、获取产物（服务端）

Travel 结束后，用主 API Key 轮询「查询 Travel 产物」，直至 `composeStatus = ready`。推荐对外交付 `video.withInstructionAndWatermark`（指令 + 水印合成版）。

完整分步说明见 [接入流程](../../raw/model-api-reference/world-model-api-reference/happyoyster/happyoyster-quick-start/happyoyster-integration-flow.md)。

## SDK 与 Demo

SDK 封装 RTC 连接与 Travel 控制，不负责世界的创建与管理。各端资源见 [下载 SDK 与 Demo](../../raw/model-api-reference/world-model-api-reference/happyoyster/happyoyster-quick-start/happyoyster-sdk-and-demo.md)。

| 平台 | 包名 / 坐标 | 分发渠道 |
| --- | --- | --- |
| Android | `cn.happyoyster:opensdk` | Maven Central（最新稳定版） |
| iOS | `HappyOysterSDK` | CocoaPods 公开 Trunk（1.0.3） |
| Web | `@happy-oyster/js-sdk` | npm |

服务端参考实现提供 Node 与 Python 两个版本，通过 `/server-api/*` 演示临时 API Key 签发、ticket 换取以及 World、历史、产物等接口逻辑。

> **注意**：Demo 仅供自建后端参考，生产环境请在自有后端实现凭证签发与世界管理逻辑，不要直接依赖 Demo 中的服务。

## 限制与注意事项

- **凭证隔离**：主 API Key 只在服务端持有；客户端仅使用临时 API Key 与 ticket。
- **ticket 一次性**：与单个 Travel 绑定，30 分钟内使用一次即失效，不可复用。
- **临时 Key 需续期**：默认仅 1 分钟有效，客户端应实现过期检测与自动重新注入。
- **模式隔离**：World / Travel 不可跨模式访问，错误码 `403001` / `404000`。
- **能力差异**：Adventure 无暂停与回溯；Acting 无回溯；仅 Directing 支持完整过程控制。
- **职责边界**：SDK 不承担世界创建与管理，相关逻辑必须在服务端完成。

## 来源文档

- [获取鉴权凭证](../../raw/model-api-reference/world-model-api-reference/happyoyster/happyoyster-quick-start/happyoyster-auth-setup.md) · [官网](https://help.aliyun.com/zh/model-studio/happyoyster-auth-setup)
- [快速开始](../../raw/model-api-reference/world-model-api-reference/happyoyster/happyoyster-quick-start.md) · [官网](https://help.aliyun.com/zh/model-studio/happyoyster-quick-start)
- [接入流程](../../raw/model-api-reference/world-model-api-reference/happyoyster/happyoyster-quick-start/happyoyster-integration-flow.md) · [官网](https://help.aliyun.com/zh/model-studio/happyoyster-integration-flow)
- [下载 SDK 与 Demo](../../raw/model-api-reference/world-model-api-reference/happyoyster/happyoyster-quick-start/happyoyster-sdk-and-demo.md) · [官网](https://help.aliyun.com/zh/model-studio/happyoyster-sdk-and-demo)


