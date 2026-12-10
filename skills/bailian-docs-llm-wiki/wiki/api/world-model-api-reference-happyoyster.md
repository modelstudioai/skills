# world model api reference happyoyster

HappyOyster 是百炼平台提供的实时交互式世界模型，输入自然语言 Prompt 和首帧图即可生成可实时演绎、探索的数字世界，输出为可进房的实时视频流。本文汇总其三种体验模式（Adventure / Directing / Acting）的 API 架构、关键参数、集成方式与错误处理，供开发者快速查阅。

## 支持的模型与功能

HappyOyster 提供三种独立部署的体验模式，详见 [HappyOyster 概述](../../raw/model-api-reference/world-model-api-reference/happyoyster/happyoyster-overview.md)：

| 模式 | 输入要求 | 交互方式 | 特殊能力 |
|------|----------|----------|----------|
| **世界探索（Adventure）** | Prompt + 首帧图（横屏） | 方向/视角/动作指令（`sendCommand`） | 不支持暂停/恢复/回溯 |
| **实时导演（Directing）** | Prompt 或结构化剧本 + 首帧图（横屏），可选参考图 | 文本指令（`sendInstruct`）；支持暂停、回溯、恢复 | `simple` 子模式可选首帧图；`scriptlist` 子模式必填首帧图 |
| **角色演绎（Acting）** | Prompt + 首帧图（默认竖屏 9:16，支持 16:9） | 文本指令（`sendInstruct`）；支持暂停、恢复 | **不支持回溯**；邀测中 |

各模式的 Open API 接口独立拆分，参见 [HappyOyster](../../raw/model-api-reference/world-model-api-reference/happyoyster.md) 中的 Adventure / Directing / Acting Open API 参考文档。

## 整体架构与集成方式

HappyOyster 采用**服务端 + 客户端**分离架构：

### 服务端（Open API）

- **通信方式**：标准 HTTPS REST
- **鉴权凭证**：主 API Key（`sk-` 开头，长期有效，仅服务端持有）
- **核心职责**：World 创建/管理/删除、构建状态轮询、ticket 换取、Travel 控制（暂停/恢复/回溯/结束）、历史查询、视频产物获取
- **适用语言**：Python、Java、Node.js 等任意后端语言

### 客户端（SDK）

- **通信方式**：RTC 实时音视频通道（SDK 内部封装）
- **鉴权凭证**：临时 API Key（token）+ 一次性 ticket（短时效，由服务端签发）
- **核心职责**：RTC 建连与视频渲染、实时互动指令、过程控制、状态回调
- **适用平台**：Android、iOS、Web

### 典型接入流程

```
服务端创建 World → 轮询至 ready → 换取 ticket + token → 下发给客户端
→ 客户端 SDK 注入 token → 使用 ticket 进房 → RTC 建连 → 实时体验
→ 结束后服务端查询产物
```

## 关键参数与画幅规则

根据 [HappyOyster 概述](../../raw/model-api-reference/world-model-api-reference/happyoyster/happyoyster-overview.md) 中的使用限制：

| 模式 | 首帧图要求 | 画幅控制 | `aspectRatio` 参数行为 |
|------|-----------|----------|----------------------|
| Adventure | **必须上传**，横屏 | 按首帧图比例 | — |
| Directing (`simple`) | 可选上传，上传时须横屏（宽高比 1.5–2.0） | 按首帧图比例 | 创建时传入会被**忽略** |
| Directing (`scriptlist`) | **必须上传**，横屏（宽高比 1.5–2.0） | 按首帧图比例 | 创建时传入会被**忽略** |
| Acting | **必须上传**，宽高比须匹配目标画幅 | 由 `aspectRatio` 控制，缺省 `9:16` | 可显式传 `16:9`；不匹配返回 `400000` |

> **注意**：Directing 模式下 `aspectRatio` 参数会被静默忽略，画幅完全由首帧图决定；而 Acting 模式下首帧图宽高比必须与 `aspectRatio` 一致，否则报错。两种模式的画幅逻辑相反，集成时需区分处理。

### 核心术语

- **World**：数字世界定义（角色、场景、剧本），可预制复用
- **Travel**：基于 World 的一次实时体验会话，生命周期为"初始化 → 准备 → 运行 →（暂停/回溯）→ 结束"
- **ticket**：一次性进房凭证，用后即失效
- **token**：客户端 HTTP 层鉴权凭证，需定期续期（通过 SDK `updateToken` 注入）

## 响应结构与错误码

所有 Open API 请求通过网关鉴权后统一返回 HTTP 200，Body 结构如下（详见 [HappyOyster 错误码](../../raw/model-api-reference/world-model-api-reference/happyoyster/happyoyster-error-code.md)）：

```json
{
  "code": 0,
  "message": null,
  "data": {}
}
```

### 常见业务错误码速查

| code | 含义 | 处理建议 |
|------|------|----------|
| `400000` | 参数无效（缺失/超长/格式错误） | 校正入参后重试 |
| `400001` | 图片 URL 不可访问或已过期 | 检查 URL 有效期 |
| `401010` / `401011` | ticket 无效/已过期/已使用 | 重新换取 ticket |
| `403001` | World 不存在或跨模型访问 | 确认 World ID 归属 |
| `403002` | World 未就绪 | 轮询状态至 `ready` |
| `403003` | 接口要求主 API Key | 改用 `sk-` 开头的 Key |
| `403004` | 内容安全策略拦截 | 调整文本内容 |
| `409000` | 资源状态冲突或对不支持的模式调用 | 检查当前状态与模式兼容性 |
| `429001` / `429002` | 并发已满/容量不足 | 稍后重试或扩容 |

### Travel 失败 errorCode

当 Travel `status=failed` 时，额外返回 `errorCode` 字段：

| errorCode | 说明 |
|-----------|------|
| `TRAVEL_SESSION_INIT_FAILED` | 推理资源分配失败 |
| `TRAVEL_NO_STREAM_AUTO_END` | 超时未收到推流 |
| `TRAVEL_STREAM_CREATE_FAILED` | 推流通道创建失败 |
| `CONTENT_VIDEO_MODERATION_REJECTED` | 画面被内容安全中止 |
| `TRAVEL_RUNTIME_FAILED` | 运行期异常 |

> **注意**：同一 `errorCode` 在不同接口中的 `errorMessage` 文案可能不同，请按 `errorCode` 分支处理，不要匹配 `errorMessage` 字符串。

## 限制与注意事项

1. **跨模型隔离**：World 与 Travel 严格属于创建时的模型，跨模型访问返回 `403001`（World）或 `404000`（Travel），不会泄露资源是否存在。
2. **模式能力边界**：
   - Adventure 调用暂停/恢复 → SDK 返回 `103003`
   - Acting 调用回溯（`rewind`）或 `sendCommand` → 返回 `103003` 或 `409000`
   - Acting / Directing `simple` 调用 `update-script` → 返回 `409000`
3. **SDK 不负责世界管理**：创建、删除、状态轮询、产物获取等操作只能通过服务端 Open API 完成。
4. **用量统计**：控制台"模型用量"模块暂不支持世界模型统计，需通过阿里云账单查看。
5. **Acting 模式邀测中**：需确认已开通对应能力（否则返回 `403007`）。

## 来源文档

- [HappyOyster](../../raw/model-api-reference/world-model-api-reference/happyoyster.md) · [官网](https://help.aliyun.com/zh/model-studio/happyoyster)
- [HappyOyster 概述](../../raw/model-api-reference/world-model-api-reference/happyoyster/happyoyster-overview.md) · [官网](https://help.aliyun.com/zh/model-studio/happyoyster-overview)
- [HappyOyster 错误码](../../raw/model-api-reference/world-model-api-reference/happyoyster/happyoyster-error-code.md) · [官网](https://help.aliyun.com/zh/model-studio/happyoyster-error-code)


