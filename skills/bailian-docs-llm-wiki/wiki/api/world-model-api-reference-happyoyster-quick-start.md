# world model api reference happyoyster quick start

HappyOyster 是百炼平台上的世界模型（World Model）服务，采用**服务端 Open API + 客户端 SDK** 分离的接入架构：服务端负责世界创建、凭证签发与产物导出，客户端 SDK 负责 RTC 建连与实时互动。本页汇总端到端接入所需的模式选择、鉴权凭证、调用顺序与关键限制，帮助开发者快速完成首次打通。完整入口索引见 [快速开始](../../raw/model-api-reference/world-model-api-reference/happyoyster/happyoyster-quick-start.md)。

## 支持的模式与功能

服务端 Open API 按体验模式拆分为三套独立接口，需按业务选择对应模式的接口，不可混用。

| 模式 | 定位 | 交互接口 | 过程控制 |
| --- | --- | --- | --- |
| Adventure（世界探索） | 第一人称探索世界 | `sendCommand`（方向 / 视角 / 动作） | 不支持 `pause`、`rewind` |
| Directing（实时导演） | 文本指令驱动剧情 | `sendInstruct`（文本） | 支持 `pause`、`rewind`、`resume` |
| Acting（角色演绎） | 角色对话与演绎 | `sendInstruct`（文本） | 支持 `pause`、`resume`，不支持 `rewind` |

每种模式均提供：创建世界、查询世界构建状态、获取体验凭证（ticket）、查询 Travel 产物四类服务端接口。

> **注意**：World 与 Travel 严格归属其创建时所用的模型，跨模型访问会返回 `403001`（world）或 `404000`（travel）。SDK **不负责**世界的创建与管理。

## 鉴权凭证与关键参数

所有接口经百炼平台网关鉴权，涉及三类凭证，详见 [获取鉴权凭证](../../raw/model-api-reference/world-model-api-reference/happyoyster/happyoyster-quick-start/happyoyster-auth-setup.md)。

| 凭证 | 持有方 | 用途 | 有效期 |
| --- | --- | --- | --- |
| 主 API Key | 仅服务端 | 调用全部 Open API（管理世界、换 ticket、生成临时 Key、查产物） | 长期 |
| 临时 API Key（SDK 中称 `token`） | 客户端 SDK | SDK HTTP 层鉴权，通过 `updateToken` 注入 | 默认 1 分钟，最长 30 分钟（`expire_in_seconds`），需续期 |
| `ticket` | 客户端 SDK | 单次进房凭证，与 Travel 一一绑定 | 30 分钟，一次性 |

其他关键参数：

- **API Host**：在百炼控制台「业务空间管理」页复制，服务端与客户端 SDK 均需配置。
- **`expire_in_seconds`**：生成临时 API Key 时指定有效期，上限 1800 秒。
- **`aspectRatio`**：Acting 模式进房回包中返回，客户端据此设置视频容器方向。
- **`composeStatus`**：产物合成状态，轮询至 `ready` 方可下载。

凭证流转：主 API Key → 服务端签发临时 API Key + ticket → 下发客户端 → `updateToken` 注入 token → `startTravel(ticket)`。

> **注意**：API Host 与 API Key 必须属于同一业务空间，否则返回 `AccessDenied`。主 API Key 严禁下发客户端或打包进 App 分发。

> **注意**：临时 API Key 默认有效期仅 1 分钟，短于 ticket 的 30 分钟。长会话务必实现续期逻辑：token 过期后向自有服务端重新申请并 `updateToken` 注入即可，**无需**重新换取 ticket；而每次开始新的 Travel 都必须重新换取 ticket。

## 使用方式

### 一、准备世界（服务端 Open API）

1. 调用对应模式的「创建世界」接口。
2. 以 **3–5 秒**间隔轮询「查询世界构建状态」，直至状态为 `ready`。
3. 用主 API Key 调用「获取体验凭证」，取得一次性 `ticket`。
4. 将 `ticket` 与临时 API Key（作为 SDK 的 `token`）一并下发客户端。

### 二、实时体验（客户端 SDK）

```text
initialize(apiHost) → updateToken(token) → startTravel(ticket)
  → attachVideo() 挂载视图
  → sendCommand / sendInstruct 实时互动
  → pause / rewind / resume（按模式支持情况）
  → endTravel() 释放 RTC 与资源
```

### 三、获取产物（服务端 Open API）

Travel 结束后，用主 API Key 轮询对应模式的「查询 Travel 产物」接口，直至 `composeStatus = ready`。推荐对外交付 `video.withInstructionAndWatermark`（指令 + 水印合成版）。

完整时序与接口分支见 [接入流程](../../raw/model-api-reference/world-model-api-reference/happyoyster/happyoyster-quick-start/happyoyster-integration-flow.md)。

## SDK 与 Demo

| 平台 | 包 / 坐标 | Demo |
| --- | --- | --- |
| Android | Maven `cn.happyoyster:opensdk`（最新稳定版） | [happyoyster-sdk-demo-android](https://github.com/Future-Living-Lab/happyoyster-sdk-demo-android)，另提供 Playground |
| iOS | CocoaPods `HappyOysterSDK`（1.0.3，公开 Trunk） | [happyoyster-sdk-demo-ios](https://github.com/Future-Living-Lab/happyoyster-sdk-demo-ios) |
| Web | npm `@happy-oyster/js-sdk` | [happyoyster-sdk-demo-web](https://github.com/Future-Living-Lab/happyoyster-sdk-demo-web)（含 Node 服务） |

服务端参考实现：[Node](https://github.com/Future-Living-Lab/happyoyster-sdk-demo-node)、[Python](https://github.com/Future-Living-Lab/happyoyster-sdk-demo-python)，通过 `/server-api/*` 演示临时 API Key 签发、ticket 换取及 World / 历史 / 产物接口逻辑。各端接入指南与 API 参考索引见 [下载 SDK 与 Demo](../../raw/model-api-reference/world-model-api-reference/happyoyster/happyoyster-quick-start/happyoyster-sdk-and-demo.md)。

> **注意**：文档中 iOS SDK 标注为固定版本 1.0.3，而 Android 标注为「最新稳定版」，版本描述口径不一致，实际集成时请以 Maven / CocoaPods / npm 仓库中的当前版本为准。

## 限制与注意事项

- **凭证隔离**：主 API Key 只在服务端持有；客户端仅使用临时 API Key 与 ticket。
- **ticket 一次性**：使用后即失效，30 分钟内未使用亦过期；不可复用于多次 Travel。
- **业务空间一致性**：API Host 与 API Key 跨业务空间会鉴权失败（`AccessDenied`）。
- **模型隔离**：World / Travel 不可跨创建模型访问（`403001` / `404000`）。
- **能力差异**：Adventure 无暂停与回溯；Acting 无回溯；只有 Directing 支持完整过程控制。
- **轮询节奏**：世界构建状态建议 3–5 秒间隔，避免高频请求。
- **Demo 定位**：服务端 Demo 仅供自建后端参考，**生产环境必须在自有后端实现**，不要直接依赖 Demo 服务。

## 来源文档

- [快速开始](../../raw/model-api-reference/world-model-api-reference/happyoyster/happyoyster-quick-start.md) · [官网](https://help.aliyun.com/zh/model-studio/happyoyster-quick-start)
- [获取鉴权凭证](../../raw/model-api-reference/world-model-api-reference/happyoyster/happyoyster-quick-start/happyoyster-auth-setup.md) · [官网](https://help.aliyun.com/zh/model-studio/happyoyster-auth-setup)
- [接入流程](../../raw/model-api-reference/world-model-api-reference/happyoyster/happyoyster-quick-start/happyoyster-integration-flow.md) · [官网](https://help.aliyun.com/zh/model-studio/happyoyster-integration-flow)
- [下载 SDK 与 Demo](../../raw/model-api-reference/world-model-api-reference/happyoyster/happyoyster-quick-start/happyoyster-sdk-and-demo.md) · [官网](https://help.aliyun.com/zh/model-studio/happyoyster-sdk-and-demo)


