# world model api reference happyoyster quick start

HappyOyster 采用服务端 + 客户端分离的接入架构：服务端通过 Open API 管理世界与产物，客户端 SDK 负责 RTC 建连与实时互动。本页汇总鉴权凭证获取、端到端接入流程及各平台 SDK/Demo 资源，帮助开发者快速完成首次集成。完整入口见 [快速开始](../../raw/model-api-reference/world-model-api-reference/happyoyster/happyoyster-quick-start.md)。

---

## 支持的体验模式

HappyOyster 按业务场景拆分为三套独立的 Open API 与交互指令集：

| 模式 | 说明 | 交互方式 | 过程控制 |
|------|------|----------|----------|
| **Adventure**（世界探索） | 自由探索生成的世界 | `sendCommand`（方向/视角/动作） | 不支持暂停、回溯 |
| **Directing**（实时导演） | 文本指令驱动剧情 | `sendInstruct`（文本） | 支持 `pause` / `rewind` / `resume` |
| **Acting**（角色演绎） | 角色扮演式互动 | `sendInstruct`（文本） | 支持 `pause` / `resume`，不支持 `rewind` |

> **注意**：World 与 Travel 严格属于其创建模型，跨模式访问会返回 `403001`（world）或 `404000`（travel）。请确保创建、查询、体验使用同一模式的接口。

---

## 鉴权凭证体系

所有接口经百炼平台网关鉴权，涉及三种凭证，详见 [获取鉴权凭证](../../raw/model-api-reference/world-model-api-reference/happyoyster/happyoyster-quick-start/happyoyster-auth-setup.md)：

| 凭证 | 持有方 | 用途 | 有效期 |
|------|--------|------|--------|
| **主 API Key** | 仅服务端 | 调用所有 Open API（创建世界、换取 ticket、生成临时 Key、查询产物） | 长期 |
| **临时 API Key**（SDK 中称 `token`） | 客户端 SDK | SDK HTTP 层鉴权，通过 `updateToken` 注入 | 默认 1 分钟，最长 30 分钟（`expire_in_seconds` 配置），需续期 |
| **ticket** | 客户端 SDK | 单次进房凭证，由服务端换取后下发 | 30 分钟，一次性 |

### 凭证流转要点

1. **主 API Key 仅限服务端持有**，切勿下发到客户端或打包进 App。
2. 服务端用主 API Key 签发临时 API Key 和 ticket，下发给客户端。
3. 临时 API Key 过期后重新生成并通过 `updateToken` 注入即可，**无需重新换取 ticket**。
4. ticket 与 Travel 一一绑定，每次新 Travel 需重新换取。

### 获取步骤

1. **API Host**：在百炼控制台「业务空间管理」页面复制，服务端与客户端均需配置。
2. **主 API Key**：从百炼控制台获取并配置到服务端环境变量。
3. **临时 API Key**：服务端调用「生成临时 API Key」接口签发。
4. **ticket**：服务端根据模式调用对应的「获取体验凭证」接口签发。

> **注意**：API Host 与 API Key 必须属于同一业务空间，否则返回 `AccessDenied`。

---

## 端到端接入流程

完整流程分三个阶段，详见 [接入流程](../../raw/model-api-reference/world-model-api-reference/happyoyster/happyoyster-quick-start/happyoyster-integration-flow.md)。

### 阶段一：准备世界（服务端）

```
创建世界 → 轮询构建状态(3-5s间隔, 至 ready) → 换取 ticket → 下发 ticket + 临时 API Key 给客户端
```

- 按模式选择对应的「创建世界」「查询世界构建状态」「获取体验凭证」接口。
- SDK **不负责**世界的创建与管理。

### 阶段二：实时体验（客户端 SDK）

```
initialize + updateToken → startTravel(ticket) → attachVideo() → 实时互动 → endTravel
```

关键 SDK 方法：

| 方法 | 作用 |
|------|------|
| `initialize` | 初始化 SDK，配置 API Host |
| `updateToken` | 注入/续期临时 API Key |
| `startTravel(ticket)` | 进房并建立 RTC 连接 |
| `attachVideo()` | 获取视频视图，加入布局 |
| `sendCommand` / `sendInstruct` | 发送交互指令（按模式区分） |
| `pause` / `resume` / `rewind` | 过程控制（按模式支持情况不同） |
| `endTravel` | 结束体验，释放 RTC 与资源 |

> **注意**：Acting 模式需根据进房回包的 `aspectRatio` 设置视频容器方向。

### 阶段三：获取产物（服务端）

Travel 结束后，使用主 API Key 轮询对应模式的「查询 Travel 产物」接口，直至 `composeStatus = ready`。推荐对外交付 `video.withInstructionAndWatermark`（指令 + 水印合成版）。

---

## SDK 与 Demo 资源

各平台 SDK 包及参考实现见 [下载 SDK 与 Demo](../../raw/model-api-reference/world-model-api-reference/happyoyster/happyoyster-quick-start/happyoyster-sdk-and-demo.md)。

### 客户端 SDK

| 平台 | 包管理 | 坐标 |
|------|--------|------|
| Android | Maven | `cn.happyoyster:opensdk`（最新稳定版） |
| iOS | CocoaPods | `HappyOysterSDK`（1.0.3，公开 Trunk） |
| Web | npm | `@happy-oyster/js-sdk` |

每个平台均提供接入指南、API 参考文档及开源 Demo（GitHub: Future-Living-Lab）。

### 服务端 Demo

| 语言 | 说明 |
|------|------|
| Node | 演示 token 签发、ticket 换取、World/产物管理等服务端逻辑 |
| Python | 同上，Python 实现 |

> **注意**：服务端 Demo 仅供开发参考，**生产环境请在自有后端实现**，不要直接依赖 Demo 中的服务。

---

## 限制与注意事项

- **安全红线**：主 API Key 严禁出现在客户端代码、App 包或前端资源中。
- **业务空间一致性**：API Host 与 API Key 必须同属一个业务空间。
- **模式隔离**：不可跨模式（Adventure/Directing/Acting）访问 World 或 Travel。
- **临时 Key 续期**：默认仅 1 分钟有效，客户端需实现自动续期逻辑；续期不需要重新换取 ticket。
- **ticket 一次性**：30 分钟内使用一次即失效，每次新 Travel 必须重新签发。
- **构建轮询**：世界创建后需以 3–5 秒间隔轮询状态至 `ready`，不可跳过。

## 来源文档

- [快速开始](../../raw/model-api-reference/world-model-api-reference/happyoyster/happyoyster-quick-start.md) · [官网](https://help.aliyun.com/zh/model-studio/happyoyster-quick-start)
- [获取鉴权凭证](../../raw/model-api-reference/world-model-api-reference/happyoyster/happyoyster-quick-start/happyoyster-auth-setup.md) · [官网](https://help.aliyun.com/zh/model-studio/happyoyster-auth-setup)
- [接入流程](../../raw/model-api-reference/world-model-api-reference/happyoyster/happyoyster-quick-start/happyoyster-integration-flow.md) · [官网](https://help.aliyun.com/zh/model-studio/happyoyster-integration-flow)
- [下载 SDK 与 Demo](../../raw/model-api-reference/world-model-api-reference/happyoyster/happyoyster-quick-start/happyoyster-sdk-and-demo.md) · [官网](https://help.aliyun.com/zh/model-studio/happyoyster-sdk-and-demo)


