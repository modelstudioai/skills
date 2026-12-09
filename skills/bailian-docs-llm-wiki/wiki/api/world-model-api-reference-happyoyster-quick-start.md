# world model api reference happyoyster quick start

HappyOyster 是百炼平台提供的世界模型（World Model）实时体验服务，采用**服务端 Open API + 客户端 SDK**分离的接入架构：服务端负责世界创建、凭证签发与产物导出，客户端 SDK 负责 RTC 建连与实时互动。本页汇总端到端接入所需的鉴权凭证、三阶段接入流程、各端 SDK 资源及关键限制，帮助开发者快速完成首次集成。完整入口见 [快速开始](../../raw/model-api-reference/world-model-api-reference/happyoyster/happyoyster-quick-start.md)。

## 支持的体验模式

服务端 Open API 按体验模式拆分为三套独立接口，需根据业务选择对应模式；三种模式的交互方式与过程控制能力存在差异：

| 模式 | 定位 | 互动指令 | pause | resume | rewind |
| --- | --- | --- | --- | --- | --- |
| Adventure（世界探索） | 第一人称探索世界 | `sendCommand`（方向 / 视角 / 动作） | ✗ | ✗ | ✗ |
| Directing（实时导演） | 文本指令驱动剧情 | `sendInstruct`（文本） | ✓ | ✓ | ✓ |
| Acting（角色演绎） | 角色扮演互动 | `sendInstruct`（文本） | ✓ | ✓ | ✗ |

> **注意**：Adventure 不支持任何暂停 / 回溯操作；Acting 支持暂停但**不支持 rewind**。请勿假设三种模式的控制接口通用。此外，World 与 Travel 严格属于其创建模型，跨模型访问会返回 `403001`（world）或 `404000`（travel）。

## 鉴权凭证与关键参数

所有接口通过阿里云百炼平台网关鉴权，涉及三类凭证，详见 [获取鉴权凭证](../../raw/model-api-reference/world-model-api-reference/happyoyster/happyoyster-quick-start/happyoyster-auth-setup.md)：

| 凭证 | 使用方 | 用途 | 有效期 |
| --- | --- | --- | --- |
| 主 API Key | 仅服务端 | 调用所有 Open API（管理世界、换取 ticket、生成临时 API Key、查询产物） | 长期 |
| 临时 API Key（SDK 中称 `token`） | 客户端 SDK | SDK HTTP 层鉴权，通过 `updateToken` 注入 | 默认 1 分钟，最长 30 分钟（`expire_in_seconds`），需续期 |
| ticket | 客户端 SDK | 单次进入房间凭证，由服务端换取后下发 | 30 分钟，一次性 |

**凭证流转规则：**

- 主 API Key 仅限服务端持有，**切勿下发到客户端或打包进 App 分发**。
- 服务端用主 API Key 生成临时 API Key 和 ticket，一并下发给客户端。
- 临时 API Key 过期后向自有服务端重新请求并再次 `updateToken` 即可，**无需重新换取 ticket**。
- ticket 与 Travel 一一绑定，使用后即失效；每次开始新的 Travel 必须重新换取。

**获取步骤：**

1. **API Host**：在百炼控制台「业务空间管理」页面复制 API Host 列内容，服务端与客户端 SDK 均需配置。
2. **主 API Key**：从百炼控制台获取并配置到服务端环境变量。
3. **临时 API Key**：服务端以主 API Key 调用「生成临时 API Key」接口签发。
4. **ticket**：服务端按模式调用对应的「获取体验凭证」接口（Adventure / Directing / Acting 各一套）。

> **注意**：API Host 与 API Key 必须属于**同一业务空间**，否则接口返回 `AccessDenied`。

## 接入流程

完整三阶段流程见 [接入流程](../../raw/model-api-reference/world-model-api-reference/happyoyster/happyoyster-quick-start/happyoyster-integration-flow.md)。

### 一、准备世界（服务端 Open API）

1. **创建世界**：按模式调用对应的「创建世界」接口。
2. **轮询构建状态**：以 3–5 秒间隔查询世界构建状态，直至 `ready`。
3. **换取 ticket**：以主 API Key 调用对应模式的「获取体验凭证」接口。
4. **下发凭证**：将 `ticket` 与临时 API Key（作为 SDK 的 `token`）一并下发给客户端。

### 二、实时体验（客户端 SDK）

SDK 封装 RTC 建连、视频播放与交互指令，**不负责世界的创建与管理**。核心调用序列：

```text
initialize(apiHost)          // 初始化，注入 API Host
updateToken(tempApiKey)      // 注入临时 API Key
startTravel(ticket)          // 进房并自动建连
attachVideo()                // 挂载视频视图到布局
sendCommand / sendInstruct   // 按模式发送互动指令
pause / resume / rewind      // 按模式支持的过程控制
endTravel()                  // 结束体验，释放 RTC 与资源
```

- Acting 模式需依据进房回包的 `aspectRatio` 设置视频容器方向。
- token 过期时重新 `updateToken` 即可，不中断当前 Travel。

### 三、获取产物（服务端 Open API）

Travel 结束后，服务端以主 API Key 轮询对应模式的「查询 Travel 产物」接口，直至 `composeStatus = ready`。推荐对外交付 `video.withInstructionAndWatermark`（指令 + 水印合成版）。

## SDK 与 Demo 资源

各端 SDK 包、接入指南与开源 Demo 详见 [下载 SDK 与 Demo](../../raw/model-api-reference/world-model-api-reference/happyoyster/happyoyster-quick-start/happyoyster-sdk-and-demo.md)。

**客户端 SDK：**

| 平台 | SDK 包 | Demo |
| --- | --- | --- |
| Android | Maven：`cn.happyoyster:opensdk`（最新稳定版） | [GitHub 源码](https://github.com/Future-Living-Lab/happyoyster-sdk-demo-android/blob/main/README.zh-CN.md)，另提供 Playground 体验 |
| iOS | CocoaPods：`HappyOysterSDK`（1.0.3，公开 Trunk） | [GitHub 源码](https://github.com/Future-Living-Lab/happyoyster-sdk-demo-ios) |
| Web | npm：`@happy-oyster/js-sdk` | [前端 Demo（附带 Node 服务）](https://github.com/Future-Living-Lab/happyoyster-sdk-demo-web/blob/main/README.zh-CN.md) |

**服务端参考实现：**

| 语言 | Demo |
| --- | --- |
| Node | [Node 服务端参考实现](https://github.com/Future-Living-Lab/happyoyster-sdk-demo-node/blob/main/docs/zh/README.md) |
| Python | [Python 服务端参考实现](https://github.com/Future-Living-Lab/happyoyster-sdk-demo-python/blob/main/docs/zh/README.md) |

服务端 Demo 通过 `/server-api/*` 演示临时 API Key 签发、ticket 换取以及 World、历史、产物等接口逻辑，供自建后端参考。

> **注意**：生产环境请在自有后端实现服务端逻辑，不要直接依赖 Demo 中的服务。

## 限制与注意事项汇总

- **安全边界**：主 API Key 永不接触客户端；客户端仅使用临时 API Key 与 ticket。
- **业务空间一致性**：API Host 与 API Key 跨业务空间混用会触发 `AccessDenied`。
- **模型隔离**：World / Travel 不可跨创建模型访问（错误码 `403001` / `404000`）。
- **凭证时效**：临时 API Key 默认仅 1 分钟有效，建议按业务时长通过 `expire_in_seconds` 配置（上限 30 分钟）并实现续期逻辑；ticket 为 30 分钟内一次性凭证。
- **轮询节奏**：世界构建状态建议 3–5 秒间隔轮询；产物需等待 `composeStatus = ready` 后再交付。
- **模式能力差异**：过程控制（pause / resume / rewind）与互动指令（sendCommand / sendInstruct）按模式区分，接入前先确认目标模式的能力矩阵。

## 来源文档

- [快速开始](../../raw/model-api-reference/world-model-api-reference/happyoyster/happyoyster-quick-start.md) · [官网](https://help.aliyun.com/zh/model-studio/happyoyster-quick-start)
- [获取鉴权凭证](../../raw/model-api-reference/world-model-api-reference/happyoyster/happyoyster-quick-start/happyoyster-auth-setup.md) · [官网](https://help.aliyun.com/zh/model-studio/happyoyster-auth-setup)
- [接入流程](../../raw/model-api-reference/world-model-api-reference/happyoyster/happyoyster-quick-start/happyoyster-integration-flow.md) · [官网](https://help.aliyun.com/zh/model-studio/happyoyster-integration-flow)
- [下载 SDK 与 Demo](../../raw/model-api-reference/world-model-api-reference/happyoyster/happyoyster-quick-start/happyoyster-sdk-and-demo.md) · [官网](https://help.aliyun.com/zh/model-studio/happyoyster-sdk-and-demo)


