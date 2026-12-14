# world model api reference happyoyster

HappyOyster 是阿里云百炼平台提供的实时交互开放式世界模型，支持通过自然语言 Prompt 和首帧图生成可实时演绎、探索的数字世界。该模型采用服务端 Open API 与客户端 SDK 分离的架构，提供世界探索（Adventure）、实时导演（Directing）和角色演绎（Acting）三种体验模式，适用于互动剧、AI 陪伴及可玩世界等场景。开发者需结合 [HappyOyster 概述](../../raw/model-api-reference/world-model-api-reference/happyoyster/happyoyster-overview.md) 理解整体集成流程，并参考 [HappyOyster 错误码](../../raw/model-api-reference/world-model-api-reference/happyoyster/happyoyster-error-code.md) 进行异常处理。

## 支持的模型与功能

HappyOyster 包含三个独立部署的体验模式，各自拥有独立的 Open API 接口集：

| 模式 | 核心输入 | 主要交互能力 | 适用场景 |
| :--- | :--- | :--- | :--- |
| **世界探索 (Adventure)** | Prompt + 横屏首帧图 | 方向/视角/动作指令 (`sendCommand`) | 互动游戏、虚拟导游、教育模拟 |
| **实时导演 (Directing)** | Prompt/结构化剧本 + 横屏首帧图 | 文本指令 (`sendInstruct`)、暂停、回溯、恢复 | 互动短剧、影视预演、内容二创 |
| **角色演绎 (Acting)** | Prompt + 竖屏(默认)/横屏首帧图 | 文本指令 (`sendInstruct`)、暂停、恢复 (**不支持回溯**) | 视频通话、竖屏陪伴 |

> **注意**：根据 [HappyOyster 概述](../../raw/model-api-reference/world-model-api-reference/happyoyster/happyoyster-overview.md)，不同模式在画幅控制和功能支持上存在显著差异。例如，Adventure 模式必须上传首帧图且画幅由图片决定；而 Acting 模式的画幅由创建时的 `aspectRatio` 参数控制，若首帧图宽高比与目标画幅不匹配将返回 `400000` 错误。

## 关键参数与鉴权体系

HappyOyster 采用“主 API Key”与“临时凭证”双轨鉴权机制，确保服务端管理安全与客户端实时连接效率。

### 1. 鉴权凭证分工
*   **服务端 (Open API)**：使用长期有效的**主 API Key**（以 `sk-` 开头）。负责 World 的全生命周期管理（创建、查询、删除）、Ticket 换取及产物获取。
*   **客户端 (SDK)**：使用短时效的**临时 API Key (token)** 和一次性 **ticket**。负责 RTC 建连、视频渲染及实时交互指令发送。

### 2. 核心概念术语
*   **World**：数字世界的定义实体，包含角色、场景和剧本，可复用。
*   **Travel**：基于 World 发起的一次具体体验会话，经历初始化至结束的状态流转。
*   **Ticket**：一次性进房凭证，由服务端换取后下发给客户端用于建立 RTC 连接。

### 3. 关键请求参数示例
在调用 Open API 创建 World 时，需注意以下参数的约束：
*   `mode`: 指定体验模式（Adventure/Directing/Acting），取值非法将导致 `400000` 错误。
*   `firstFrameImage`: 首帧图 URL 或 Base64。Adventure 和 Acting 必填；Directing 在 `scriptlist` 子模式下必填。
*   `aspectRatio`: 仅在 Acting 模式中生效，缺省为 `9:16`，可显式设置为 `16:9`。Directing 模式中传入此参数会被忽略。

## 使用方式与集成流程

HappyOyster 的标准接入流程遵循“服务端准备 -> 凭证下发 -> 客户端体验”的逻辑：

1.  **服务端创建 World**：
    后端服务使用主 API Key 调用对应模式的 Open API（如 Adventure Open API）创建 World。此时需传入 Prompt、首帧图等参数。
2.  **轮询构建状态**：
    服务端定期查询 World 状态，直到其变为 `ready`。若状态非 `ready` 时尝试换凭证或进房，将返回 `403002` 错误。
3.  **换取 Ticket**：
    World 就绪后，服务端调用接口换取一次性 `ticket` 和临时 `token`。
4.  **客户端进房体验**：
    客户端 SDK 接收 `ticket` 和 `token`，建立 RTC 连接并开始播放视频流。用户可通过 SDK 接口发送交互指令（如 `sendCommand` 或 `sendInstruct`）。
5.  **结束与产物获取**：
    体验结束后，服务端可查询历史 Travel 记录并导出视频产物。

> **注意**：SDK **不负责**世界的创建与管理。对于 Directing 模式的结构化剧本（Script List），仅支持在服务端通过 `update-script` 接口更新，SDK 无法直接修改剧本列表。此外，跨模型访问资源（如用 Adventure 的 ID 去查 Directing 的 Travel）会统一返回权限错误，详见 [HappyOyster 错误码](../../raw/model-api-reference/world-model-api-reference/happyoyster/happyoyster-error-code.md)。

## 限制与注意事项

### 1. 画幅与输入限制
*   **Adventure**：必须上传首帧图，视频画幅严格跟随首帧图比例。
*   **Directing**：首帧图须为横屏（宽高比 1.5–2.0）。`simple` 子模式可选上传首帧图，`scriptlist` 子模式必填。
*   **Acting**：必须上传首帧图。首帧图的宽高比必须与指定的 `aspectRatio` 匹配，否则报错。

### 2. 功能互斥性
*   **回溯 (Rewind)**：仅 **Directing** 模式支持。Adventure 和 Acting 模式调用回溯接口将失败。
*   **操控指令 (sendCommand)**：仅 **Adventure** 模式支持。Directing 和 Acting 模式应使用 `sendInstruct`。
*   **暂停/恢复**：Directing 和 Acting 支持。Adventure 模式调用暂停/恢复会被 SDK 拒绝（返回 `103003`）。

### 3. 常见错误码处理
根据 [HappyOyster 错误码](../../raw/model-api-reference/world-model-api-reference/happyoyster/happyoyster-error-code.md)，开发者应重点关注以下业务错误：
*   `400000` (参数无效)：检查 `mode`、`prompt` 长度、图片格式及 `aspectRatio` 合法性。
*   `401010` / `401011` (Ticket 问题)：Ticket 过期或已使用，需重新向服务端申请。
*   `403001` / `404000` (资源归属错误)：通常因跨模型访问或资源不存在引起。注意系统不会泄露资源是否存在，统一返回此类错误。
*   `429001` / `429002` (容量不足)：并发已满或可用容量不足，建议实现指数退避重试机制。

### 4. 用量统计
当前控制台“模型用量”模块暂不支持世界模型的实时统计，开发者需通过阿里云账单中心查看具体的计费明细。

## 来源文档

- [HappyOyster](../../raw/model-api-reference/world-model-api-reference/happyoyster.md) · [官网](https://help.aliyun.com/zh/model-studio/happyoyster)
- [HappyOyster 概述](../../raw/model-api-reference/world-model-api-reference/happyoyster/happyoyster-overview.md) · [官网](https://help.aliyun.com/zh/model-studio/happyoyster-overview)
- [HappyOyster 错误码](../../raw/model-api-reference/world-model-api-reference/happyoyster/happyoyster-error-code.md) · [官网](https://help.aliyun.com/zh/model-studio/happyoyster-error-code)


