# world model api reference happyoyster

HappyOyster 是百炼平台提供的实时交互式世界模型，输入自然语言 Prompt 和首帧图即可生成可实时探索、互动的数字世界，输出为可进房的实时视频流。本文汇总其三种体验模式（Adventure / Directing / Acting）的 API 架构、关键参数与错误码，供开发者快速集成参考。

## 支持的模型与功能

根据 [HappyOyster 概述](../../raw/model-api-reference/world-model-api-reference/happyoyster/happyoyster-overview.md)，HappyOyster 提供三种独立部署的体验模式：

| 模式 | 输入要求 | 交互方式 | 典型场景 |
|------|----------|----------|----------|
| **世界探索（Adventure）** | Prompt + 首帧图（横屏） | 方向/视角/动作指令（`sendCommand`） | 互动游戏、AI 陪伴、教育模拟 |
| **实时导演（Directing）** | Prompt 或结构化剧本 + 首帧图（横屏），可选参考图 | 文本指令（`sendInstruct`）；支持暂停、回溯、恢复 | 互动短剧、影视预演、内容二创 |
| **角色演绎（Acting）** | Prompt + 首帧图（默认竖屏 9:16，也支持 16:9） | 文本指令（`sendInstruct`）；支持暂停、恢复；**不支持回溯** | 视频通话、竖屏陪伴 |

> **注意**：Acting 模式目前处于邀测阶段，详见 [HappyOyster](../../raw/model-api-reference/world-model-api-reference/happyoyster.md) 中的接口目录说明。

### 能力矩阵速查

| 能力 | Open API（服务端） | SDK（客户端） |
|------|-------------------|--------------|
| 创建/管理 World | ✅ | ❌ |
| 换取 ticket | ✅ | ❌（消费 ticket） |
| RTC 建连与视频播放 | ❌ | ✅ |
| 文本指令（instruct） | ✅ | ✅（`sendInstruct`） |
| 操控指令（command） | ❌ | ✅（仅 Adventure） |
| 暂停/恢复 | ✅ | ✅（Directing & Acting） |
| 回溯（rewind） | ✅（仅 Directing） | ✅（仅 Directing） |
| 更新剧本（ScriptList） | ✅（仅 Directing `scriptlist`） | ❌ |
| 查询历史 Travel / 获取产物 | ✅ | ❌ |

## 整体架构与使用方式

HappyOyster 采用**服务端 + 客户端分离**的集成架构：

- **服务端**通过 Open API（标准 HTTPS REST，主 API Key 鉴权）管理世界全生命周期：创建世界 → 轮询构建状态至 `ready` → 换取临时凭证 → 下发给客户端。Open API 按模式拆分为 Adventure / Directing / Acting 三套独立接口。
- **客户端**通过 SDK（临时 API Key + 一次性 ticket，RTC 实时音视频通道）进行实时体验，覆盖 Android、iOS、Web 三端。SDK 封装了建连、视频播放、状态回调与交互指令。

### 核心术语

| 术语 | 含义 |
|------|------|
| **World** | 完整的数字世界定义（角色、场景、剧本），可预制复用 |
| **Travel** | 基于 World 发起的一次实时体验会话，经历初始化→准备→运行→结束 |
| **ticket** | 一次性进房凭证，由服务端换取后下发客户端 |
| **token** | 临时 API Key，客户端 HTTP 层鉴权凭证，需定期续期 |

### 典型接入流程

```
服务端：创建 World → 轮询状态至 ready → 换取 ticket + token → 下发客户端
客户端：注入 token → 使用 ticket 进房 → RTC 建连 → 实时交互 → 结束体验
服务端：查询 Travel 历史 / 导出视频产物
```

## 关键参数与画幅规则

各模式对首帧图和画幅的要求存在显著差异，开发时需严格遵循：

| 模式 | 首帧图要求 | 画幅控制 |
|------|-----------|---------|
| Adventure | **必须上传**，横屏 | 按首帧图比例自动确定 |
| Directing `simple` | 可选上传，上传时须横屏（宽高比 1.5–2.0） | 按首帧图比例；`aspectRatio` 参数被忽略 |
| Directing `scriptlist` | **必须上传**，横屏（宽高比 1.5–2.0） | 同上 |
| Acting | **必须上传**，宽高比须匹配目标画幅 | 由 `aspectRatio` 控制，缺省 `9:16`，可传 `16:9` |

> **注意**：Directing 模式创建时传入的 `aspectRatio` 会被忽略，画幅始终由首帧图决定；而 Acting 模式的画幅由 `aspectRatio` 显式控制，首帧图宽高比不匹配时返回 `400000`。两种模式的画幅逻辑相反，请勿混淆。

## 错误码与异常处理

根据 [HappyOyster 错误码](../../raw/model-api-reference/world-model-api-reference/happyoyster/happyoyster-error-code.md)，所有 Open API 请求通过网关鉴权后统一返回 HTTP 200，业务状态通过 JSON Body 中的 `code` 字段区分：

```json
{ "code": 0, "message": null, "data": {} }
```

### 高频错误码

| code | 含义 | 处理建议 |
|------|------|---------|
| `400000` | 参数无效（缺失 prompt/图片、取值非法等） | 校正入参后重试 |
| `400001` | 图片 URL 不可访问或已过期 | 检查 URL 有效期 |
| `401010` / `401011` | ticket 无效/已过期/已使用 | 重新换取 ticket |
| `403001` | World 不存在或跨模型访问 | 确认 World ID 归属 |
| `403002` | World 未就绪 | 轮询状态至 `ready` 再操作 |
| `403003` | 接口要求主 API Key | 改用 `sk-` 开头的主 Key |
| `403004` | 内容安全策略拦截 | 调整文本内容 |
| `409000` | 资源状态冲突或对不支持的模式调用 | 检查当前模式是否支持该操作 |
| `429001` / `429002` | 并发已满 / 容量不足 | 稍后重试或提升规格 |

### Travel 失败 errorCode

当 Travel `status=failed` 时，响应中会携带结构化 `errorCode`：

| errorCode | 说明 |
|-----------|------|
| `TRAVEL_SESSION_INIT_FAILED` | 推理资源分配失败 |
| `TRAVEL_NO_STREAM_AUTO_END` | 客户端超时未收到推流 |
| `TRAVEL_STREAM_CREATE_FAILED` | 推流通道创建失败 |
| `CONTENT_VIDEO_MODERATION_REJECTED` | 画面被内容安全策略中止 |
| `TRAVEL_RUNTIME_FAILED` | 运行期异常 |

> **注意**：同一 `errorCode` 在不同接口中的 `errorMessage` 文案可能不同，请按 `errorCode` 分支处理，不要匹配 `errorMessage` 字符串。

## 限制与注意事项

1. **跨模型隔离**：World 与 Travel 严格属于创建时的模型，跨模型访问 World 返回 `403001`，Travel 返回 `404000`，不会泄露资源是否存在。
2. **模式能力边界**：Adventure 不支持暂停/恢复（SDK 返回 `103003`）；Acting 不支持回溯和 `sendCommand`；Directing `simple` 子模式不支持 `update-script`（返回 `409000`）。
3. **用量查询**：控制台"模型用量"模块暂不支持世界模型统计，需通过阿里云账单页面查看。
4. **凭证安全**：主 API Key 仅限服务端持有，客户端使用短时效的临时 token + 一次性 ticket，token 需定期续期。

## 来源文档

- [HappyOyster](../../raw/model-api-reference/world-model-api-reference/happyoyster.md) · [官网](https://help.aliyun.com/zh/model-studio/happyoyster)
- [HappyOyster 概述](../../raw/model-api-reference/world-model-api-reference/happyoyster/happyoyster-overview.md) · [官网](https://help.aliyun.com/zh/model-studio/happyoyster-overview)
- [HappyOyster 错误码](../../raw/model-api-reference/world-model-api-reference/happyoyster/happyoyster-error-code.md) · [官网](https://help.aliyun.com/zh/model-studio/happyoyster-error-code)


