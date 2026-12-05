# world model api reference happyoyster quick start

HappyOyster 是百炼平台提供的世界模型（World Model）服务，采用**服务端 Open API + 客户端 SDK** 分离的接入架构：服务端负责世界的创建、凭证签发与产物导出，客户端 SDK 负责 RTC 建连与实时互动。本文汇总端到端接入所需的鉴权凭证、三阶段接入流程、各端 SDK 资源及关键限制，帮助开发者快速完成首次集成。整体入口见 [快速开始](../../raw/model-api-reference/world-model-api-reference/happyoyster/happyoyster-quick-start.md)。

## 支持的模式与功能

服务端 Open API 按体验模式拆分为三套独立接口，需根据业务选择对应模式；World 与 Travel 严格归属其创建模型，不可跨模型访问。

| 模式 | 说明 | 交互方式 | 过程控制 |
| --- | --- | --- | --- |
| Adventure（世界探索） | 第一人称探索世界 | `sendCommand`：方向 / 视角 / 动作指令 | 不支持暂停、回溯 |
| Directing（实时导演） | 文本驱动剧情走向 | `sendInstruct`：文本指令 | 支持 `pause`、`rewind`、`resume` |
| Acting（角色演绎） | 角色化文本互动 | `sendInstruct`：文本指令 | 支持 `pause`、`resume`，不支持 `rewind` |

> **注意**：三种模式的过程控制能力不一致，Adventure 完全不支持暂停/回溯，Acting 不支持 `rewind`。请勿假设各模式 SDK 接口行为一致，具体以对应模式的 API 参考为准。

SDK **不负责**世界的创建与管理，仅承担客户端实时体验部分。

## 鉴权凭证与关键参数

所有接口经百炼平台网关鉴权，涉及三类凭证，详见 [获取鉴权凭证](../../raw/model-api-reference/world-model-api-reference/happyoyster/happyoyster-quick-start/happyoyster-auth-setup.md)。

| 凭证 | 使用方 | 用途 | 有效期 |
| --- | --- | --- | --- |
| 主 API Key | 仅服务端 | 调用全部 Open API（管理世界、换取 ticket、生成临时 API Key、查询产物） | 长期 |
| 临时 API Key（SDK 中称 `token`） | 客户端 SDK | SDK HTTP 层鉴权，通过 `updateToken` 注入 | 默认 1 分钟，最长 30 分钟（`expire_in_seconds`），需续期 |
| ticket | 客户端 SDK | 单次进房凭证，服务端换取后下发 | 30 分钟，一次性 |

关键参数与配置项：

- **API Host**：在百炼控制台「业务空间管理」页面复制，服务端与客户端 SDK 均需配置。
- **`expire_in_seconds`**：生成临时 API Key 时指定有效期，上限 1800 秒。
- **`updateToken`**：临时 API Key 过期后重新签发并再次注入即可，**无需重新换取 ticket**。
- **`aspectRatio`**：Acting 模式依据进房回包中的该字段设置视频容器方向。
- **轮询间隔**：世界构建状态建议 3–5 秒轮询一次，直至 `ready`。
- **`composeStatus`**：Travel 产物合成状态，轮询至 `ready` 后方可下载。

凭证流转原则：主 API Key 仅限服务端持有 → 服务端签发临时 API Key 与 ticket → 下发客户端 → 客户端注入 token 并使用 ticket 进房。每次开始新的 Travel 都必须重新换取 ticket。

## 接入流程

完整三阶段流程见 [接入流程](../../raw/model-api-reference/world-model-api-reference/happyoyster/happyoyster-quick-start/happyoyster-integration-flow.md)。

### 一、准备世界（服务端）

1. 调用对应模式的「创建世界」接口。
2. 以 3–5 秒间隔轮询「查询世界构建状态」，直到状态为 `ready`。
3. 用主 API Key 调用对应模式的「获取体验凭证」接口，取得一次性 `ticket`。
4. 将 `ticket` 与临时 API Key（作为 SDK 的 `token`）一并下发给客户端。

### 二、实时体验（客户端 SDK）

```text
initialize(apiHost)          // 初始化
updateToken(tempApiKey)      // 注入临时 API Key
startTravel(ticket)          // 自动进房并建立 RTC 连接
attachVideo()                // 返回视图，加入布局
sendCommand / sendInstruct   // 按模式发送实时指令
pause / rewind / resume      // 按模式支持情况调用
endTravel()                  // 结束并释放 RTC 与资源
```

### 三、获取产物（服务端）

Travel 结束后，用主 API Key 轮询对应模式的「查询 Travel 产物」接口，直至 `composeStatus = ready`。推荐对外交付 `video.withInstructionAndWatermark`（指令 + 水印合成版）。

## SDK 与 Demo 资源

各端 SDK 包、接入指南与开源 Demo 见 [下载 SDK 与 Demo](../../raw/model-api-reference/world-model-api-reference/happyoyster/happyoyster-quick-start/happyoyster-sdk-and-demo.md)。

| 平台 | 包名 / 坐标 | 分发渠道 |
| --- | --- | --- |
| Android | `cn.happyoyster:opensdk` | Maven Central（最新稳定版） |
| iOS | `HappyOysterSDK` | CocoaPods 公开 Trunk（文档标注 1.0.3） |
| Web | `@happy-oyster/js-sdk` | npm |

服务端参考实现提供 Node 与 Python 两个版本，通过 `/server-api/*` 演示临时 API Key 签发、ticket 换取以及 World、历史、产物等接口逻辑。

> **注意**：iOS SDK 文档中标注的版本号（1.0.3）可能滞后于 CocoaPods 上的实际发布版本；Android 与 Web 未固定版本号。集成时请以包管理仓库中的最新版本及其配套 API 参考为准，避免按文档版本号锁死依赖。

## 限制与注意事项

- **主 API Key 严禁下发客户端**：不得下发到客户端或打包进 App 分发，客户端只使用临时 API Key。
- **业务空间必须一致**：API Host 与 API Key 需属同一业务空间，否则返回 `AccessDenied`。
- **跨模型访问被拒绝**：World 返回 `403001`，Travel 返回 `404000`。
- **ticket 一次性且绑定 Travel**：30 分钟内使用一次即失效，新 Travel 必须重新换取；token 续期则不需要重新换 ticket。
- **临时 API Key 默认仅 1 分钟**：客户端需实现过期检测与向自有服务端重新请求、`updateToken` 重注入的逻辑；如需更长有效期，服务端签发时显式设置 `expire_in_seconds`（≤ 1800）。
- **Demo 不可用于生产**：服务端 Demo 仅供自建后端参考，生产环境请在自有后端实现凭证签发与世界管理逻辑。

## 来源文档

- [获取鉴权凭证](../../raw/model-api-reference/world-model-api-reference/happyoyster/happyoyster-quick-start/happyoyster-auth-setup.md) · [官网](https://help.aliyun.com/zh/model-studio/happyoyster-auth-setup)
- [快速开始](../../raw/model-api-reference/world-model-api-reference/happyoyster/happyoyster-quick-start.md) · [官网](https://help.aliyun.com/zh/model-studio/happyoyster-quick-start)
- [接入流程](../../raw/model-api-reference/world-model-api-reference/happyoyster/happyoyster-quick-start/happyoyster-integration-flow.md) · [官网](https://help.aliyun.com/zh/model-studio/happyoyster-integration-flow)
- [下载 SDK 与 Demo](../../raw/model-api-reference/world-model-api-reference/happyoyster/happyoyster-quick-start/happyoyster-sdk-and-demo.md) · [官网](https://help.aliyun.com/zh/model-studio/happyoyster-sdk-and-demo)


