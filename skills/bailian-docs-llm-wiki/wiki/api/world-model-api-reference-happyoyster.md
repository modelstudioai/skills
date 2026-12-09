# world model api reference happyoyster

HappyOyster 是百炼平台提供的实时交互式世界模型，支持通过自然语言 Prompt 和首帧图生成可实时探索、互动的数字世界，输出为 RTC 实时视频流。本文档汇总其 API 架构、三种体验模式的核心能力与参数约束，以及错误码处理要点，帮助开发者快速完成服务端与客户端的集成。

## 支持的模型与功能

HappyOyster 提供三种独立部署的体验模式（详见 [HappyOyster 概述](../../raw/model-api-reference/world-model-api-reference/happyoyster/happyoyster-overview.md)）：

| 模式 | 输入要求 | 交互方式 | 典型场景 |
|------|----------|----------|----------|
| **Adventure（世界探索）** | Prompt + 首帧图（横屏） | 方向/视角/动作指令（`sendCommand`） | 互动游戏、AI 陪伴、教育模拟 |
| **Directing（实时导演）** | Prompt 或结构化剧本 + 首帧图（横屏），可选参考图 | 文本指令（`sendInstruct`）；支持暂停、回溯、恢复 | 互动短剧、影视预演、内容二创 |
| **Acting（角色演绎）** | Prompt + 首帧图（默认竖屏 9:16，支持 16:9） | 文本指令；支持暂停/恢复；**不支持回溯** | 视频通话、竖屏陪伴 |

> **注意**：Acting 模式目前处于邀测阶段，需确认已开通对应能力后方可调用。参见 [HappyOyster](../../raw/model-api-reference/world-model-api-reference/happyoyster.md) 中的接口目录。

## 整体架构与使用方式

HappyOyster 采用**服务端 Open API + 客户端 SDK** 分离架构：

### 服务端（Open API）

- **通信方式**：标准 HTTPS REST，任意后端语言均可调用
- **鉴权凭证**：主 API Key（`sk-` 开头，长期有效，仅服务端持有）
- **核心职责**：World 创建/管理/删除、构建状态轮询、ticket 换取、Travel 控制（暂停/恢复/回溯）、历史查询与视频产物导出
- **接口按模式拆分**：Adventure / Directing / Acting 各有独立的 Open API

### 客户端（SDK）

- **支持平台**：Android、iOS、Web
- **鉴权凭证**：临时 API Key（token）+ 一次性 ticket（短时效，由服务端签发）
- **核心职责**：RTC 建连与视频渲染、实时互动指令发送、过程控制、状态回调
- SDK 封装了底层 RTC 协议，开发者无需直接对接实时通信层

### 关键术语

| 术语 | 含义 |
|------|------|
| **World** | 数字世界定义（含角色、场景、剧本），可预制复用 |
| **Travel** | 基于 World 发起的一次实时体验会话，生命周期：初始化 → 准备 → 运行 → 结束 |
| **ticket** | 一次性进房凭证，服务端换取后下发客户端 |
| **token** | 客户端 HTTP 层鉴权凭证，需定期续期（通过 `updateToken` 注入） |

## 关键参数与画幅规则

各模式对首帧图和画幅的要求存在显著差异：

| 模式 | 首帧图要求 | 画幅控制 |
|------|-----------|----------|
| Adventure | **必须上传**，横屏 | 按首帧图比例自动确定 |
| Directing `simple` | 可选上传，上传时须横屏（宽高比 1.5–2.0） | 按首帧图比例；`aspectRatio` 参数被忽略 |
| Directing `scriptlist` | **必须上传**，横屏（宽高比 1.5–2.0） | 同上 |
| Acting | **必须上传** | 由 `aspectRatio` 控制，缺省 `9:16`，可传 `16:9`；首帧宽高比须匹配目标画幅，否则返回 `400000` |

> **注意**：Directing 模式创建时传入的 `aspectRatio` 会被忽略，画幅完全由首帧图决定；而 Acting 模式的画幅由 `aspectRatio` 显式控制。两者逻辑不同，切勿混淆。

## 能力矩阵速查

| 能力 | Open API | SDK | 备注 |
|------|----------|-----|------|
| 创建/管理 World | ✅ | ❌ | — |
| 换取 ticket | ✅ | ❌（消费 ticket） | — |
| 实时视频播放 | ❌ | ✅ | Acting 按回包 `aspectRatio` 定方向 |
| 文本指令 | ✅ `instruct` | ✅ `sendInstruct` | Directing / Acting |
| 操控指令 | ❌ | ✅ `sendCommand` | 仅 Adventure |
| 暂停/恢复 | ✅ | ✅ | Adventure 调用返回 `103003` |
| 回溯 `rewind` | ✅ | ✅ | **仅 Directing**；其他模式返回 `103003` |
| 更新剧本 `update-script` | ✅ | ❌ | 仅 Directing `scriptlist`；Acting 及 Directing `simple` 返回 `409000` |
| 查询历史/获取产物 | ✅ | ❌ | — |

## 错误码与异常处理

所有 Open API 请求通过网关鉴权后统一返回 HTTP 200，业务状态通过 JSON Body 中的 `code` 字段区分（详见 [HappyOyster 错误码](../../raw/model-api-reference/world-model-api-reference/happyoyster/happyoyster-error-code.md)）。

### 响应结构

```json
{
  "code": 0,
  "message": null,
  "data": {}
}
```

`code=0` 表示成功；非零值为业务错误。网关层鉴权失败（AK/签名/时间戳）直接返回 4xx/5xx，不遵循此结构。

### 高频错误码

| code | 含义 | 处理建议 |
|------|------|----------|
| `400000` | 参数无效 | 检查 mode、[prompt](../guides/prompt.md)、firstFrameImage、aspectRatio 等取值 |
| `400001` | 图片 URL 不可访问 | 确认 URL 有效期与可访问性 |
| `401010` / `401011` | ticket 过期/已使用 | 重新换取 ticket（一次性凭证） |
| `403001` | World 不存在或跨模型访问 | 确认 World ID 归属当前模型 |
| `403002` | World 未就绪 | 轮询构建状态至 `ready` 后再操作 |
| `403003` | 需要主 API Key | 改用 `sk-` 开头的主 Key 调用 |
| `403004` | 内容安全拦截 | 调整输入文本 |
| `409000` | 资源状态冲突 | 检查当前 Travel 状态是否允许该操作 |
| `429001` / `429002` | 并发满/容量不足 | 稍后重试或提升规格 |

### Travel 失败 errorCode

当 Travel `status=failed` 时，会返回结构化 `errorCode`：

| errorCode | 说明 |
|-----------|------|
| `TRAVEL_SESSION_INIT_FAILED` | 推理资源分配失败 |
| `TRAVEL_NO_STREAM_AUTO_END` | 客户端超时未收到推流 |
| `TRAVEL_STREAM_CREATE_FAILED` | 推流通道创建失败 |
| `CONTENT_VIDEO_MODERATION_REJECTED` | 画面触发内容安全策略 |
| `TRAVEL_RUNTIME_FAILED` | 运行期异常 |

> **注意**：同一 `errorCode` 在不同接口中的 `errorMessage` 文案可能不同，请按 `errorCode` 分支处理，不要匹配 `errorMessage` 字符串。

## 限制与注意事项

1. **跨模型隔离**：World 与 Travel 严格绑定创建时的模型，跨模型访问 World 返回 `403001`，Travel 返回 `404000`，不会泄露资源是否存在。
2. **模式能力边界**：Adventure 不支持暂停/恢复/回溯；Acting 不支持回溯和 `sendCommand`；违规调用返回 `103003` 或 `409000`。
3. **用量查询**：控制台"模型用量"模块暂不支持世界模型统计，需通过阿里云账单页面查看。
4. **SDK 职责边界**：SDK 不负责 World 创建与管理；Directing 的 ScriptList 模式仅在服务端接入，SDK 仅参与推流、播放与文本指令。

## 来源文档

- [HappyOyster](../../raw/model-api-reference/world-model-api-reference/happyoyster.md) · [官网](https://help.aliyun.com/zh/model-studio/happyoyster)
- [HappyOyster 概述](../../raw/model-api-reference/world-model-api-reference/happyoyster/happyoyster-overview.md) · [官网](https://help.aliyun.com/zh/model-studio/happyoyster-overview)
- [HappyOyster 错误码](../../raw/model-api-reference/world-model-api-reference/happyoyster/happyoyster-error-code.md) · [官网](https://help.aliyun.com/zh/model-studio/happyoyster-error-code)


