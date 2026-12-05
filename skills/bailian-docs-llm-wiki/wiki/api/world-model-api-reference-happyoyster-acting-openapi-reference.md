# world model api reference happyoyster acting openapi reference

HappyOyster Acting 是百炼平台 World Model 系列中的角色演绎模型（`mode=3`），通过自然语言 Prompt 和首帧图创建虚拟角色世界，并以 RTC 实时推流方式驱动角色表演。本文档汇总 Acting Open API 的完整接口列表、调用流程、关键参数与注意事项，面向需要集成角色演绎能力的开发者。

## 支持的模型与功能

Acting 模型固定使用 `creationModel=simple`、`uploadMode=first_frame`、进房版本 `actingV2`，不支持 Directing 或 Adventure 模式。核心能力包括：

- **World 生命周期管理**：创建、查询构建状态、查询详情/列表、删除
- **Travel 会话控制**：获取体验凭证、进入房间、暂停/恢复/结束、发送文本过程指令
- **产物查询**：录制原片及水印/指令叠加等合成变体

完整接口目录见 [HappyOyster Acting Open API参考](../../raw/model-api-reference/world-model-api-reference/happyoyster/happyoyster-acting-openapi-reference.md)。

## 接口总览与调用流程

典型集成流程如下：

```
创建World → 轮询构建状态(至ready) → 获取体验凭证(ticket) → 客户端进入房间 → 运行中交互(指令/暂停/恢复) → 结束Travel → 查询产物
```

### World 管理接口

| 接口 | 方法 | 路径后缀 | 鉴权要求 |
|------|------|----------|----------|
| 创建World | POST | `/worlds` | 仅主 API Key |
| 查询World构建状态 | GET | `/worlds/build-status` | 主/临时均可 |
| 查询World详情 | GET | `/worlds/detail` | 仅主 API Key |
| 查询World列表 | GET | `/worlds` | 仅主 API Key |
| 删除World | POST | `/worlds/delete` | 仅主 API Key |

### Travel 会话接口

| 接口 | 方法 | 路径后缀 | 鉴权要求 |
|------|------|----------|----------|
| 获取体验凭证 | POST | `/worlds/get-travel-credential` | 仅主 API Key |
| 客户端进入房间 | POST | `/travels/enter-travel` | 主/临时均可 |
| 查询Travel状态 | GET | `/travels/status` | 主/临时均可 |
| 暂停Travel | POST | `/travels/pause` | 主/临时均可 |
| 恢复Travel | POST | `/travels/resume` | 主/临时均可 |
| 结束Travel | POST | `/travels/end` | 主/临时均可 |
| 发送文本过程指令 | POST | `/travels/instruct` | 主/临时均可 |
| 查询Travel列表 | GET | `/travels` | 仅主 API Key |
| 查询Travel产物 | GET | `/travels/artifacts` | 仅主 API Key |

所有接口的 Base URL 格式为：
```
https://{WorkspaceId}.{region}.maas.aliyuncs.com/api/v2/apps/happyoyster-1.0-acting/openapi/v1
```

支持区域：新加坡（`ap-southeast-1`）、美国弗吉尼亚（`us-east-1`）。

## 关键参数说明

### 创建 World

详见 [HappyOyster-Acting-创建World API参考](../../raw/_short/happyoyster-acting-create-world-api-reference-47f1f4ec26522c7d.md)。

| 参数 | 类型 | 必选 | 说明 |
|------|------|------|------|
| `prompt` | string | 是 | 角色/场景描述，最长 2000 字符 |
| `firstFrameImage` | object | 是 | 含 `url` 或 `base64`（data URI），以及 `referenceType` |
| `async` | boolean | 否 | 默认 `true`；`false` 时服务端内部轮询最长 120s |
| `resolution` | string | 否 | `480p`（默认）/ `720p` |
| `aspectRatio` | string | 否 | `9:16`（默认竖屏）/ `16:9`（横屏） |

> **注意**：`creationModel`、`uploadMode`、`mode` 在 Acting 接口中均为固定值，无需传入。传入非预期值会返回 `400000`。

### 获取体验凭证

详见 [HappyOyster-Acting-获取体验凭证 API参考](../../raw/_short/happyoyster-acting-get-travel-credential-api-ref-dfc7dc5832959ca8.md)。

- 请求体仅需 `encryptedWorldId`
- 返回一次性 `ticket`（前缀 `tk_`），有效期 **1800 秒（30 分钟）**，只能成功使用一次
- 本接口不创建 Travel，Travel 在进入房间时才创建

### 客户端进入房间

详见 [HappyOyster-Acting-客户端进入房间 API参考](../../raw/_short/happyoyster-acting-enter-travel-api-reference-56ea4df0a872fdb7.md)。

- 请求体仅需 `ticket`
- 响应包含 `encryptedTravelId`、`rtcConfig`（channelId / appId / token / userId）、`aspectRatio`、`noStreamAutoEndTimeoutSec`（默认 30s）
- `playUrl` 固定为 `null`，播放依赖 RTC 拉流

> **注意**：Acting 进房不消费 `maxExperienceTimeSec`，请勿传入该参数，否则返回 `400000`。

### 发送文本过程指令

- `content`：必填，最长 2000 字符
- `clientRequestId`：可选，用于计费幂等去重，推荐格式 `[A-Za-z0-9_-]{1,32}`
- Travel 为 `running` 或 `paused` 时可调用；`paused` 状态下接受指令但**不会自动恢复**

### 查询 Travel 产物

Travel 状态为 `completed` 后可查询，返回四路视频：

| 变体 | 说明 |
|------|------|
| `original` | 录制原片 |
| `withWatermark` | 带水印 |
| `withInstruction` | 叠加用户指令文本 |
| `withInstructionAndWatermark` | 指令 + 水印（**对外交付推荐**） |

`composeStatus` 为 `processing` 时部分变体尚未就绪，需继续轮询。

## 鉴权与安全模型

- **主 API Key**（`sk-` 开头）：用于服务端管理类操作（创建/删除 World、获取凭证、查询详情/列表/产物）
- **临时 API Key**（`st-` 开头）：可用于客户端侧操作（查询构建状态、进入房间、Travel 控制类接口）
- 临时 API Key 调用仅限主 Key 的接口时返回错误码 `403003`

## 限制与注意事项

1. **异步构建轮询**：建议每 3–5 秒查询构建状态，直到 `ready` 或 `failed`。URL 图片转存校验失败可能导致 World 从 `generating` 变为 `failed`。

2. **暂停的状态屏障**：暂停确认是异步过程，存在约 3 秒延迟。收到暂停成功响应后，应继续轮询 Travel 状态确认为 `paused` 再执行后续操作。

3. **无推流超时**：进房后超过 `noStreamAutoEndTimeoutSec`（默认 30s）未收到推流，应以 `failCode=TRAVEL_NO_STREAM_AUTO_END` 调用结束接口，此时 Travel 进入 `failed` 且不生成回放产物。

4. **删除幂等性**：同账号下 World 已不存在时返回 `deleted=false`（code=0），不报错；跨账号或 workspace 不匹配返回 `403001`。

5. **分页约束**：列表接口 `pageSize` 最大 100，超出按 100 处理；`page <= 0` 按 1 处理。

6. **内容安全**：指令未通过内容安全策略时返回 `403004`。

7. **画幅一致性**：`aspectRatio` 在创建时确定，暂停/恢复不改变播放器方向；构建状态接口不返回 `aspectRatio`，以进房响应为准。

## 来源文档

- [HappyOyster Acting Open API参考](../../raw/model-api-reference/world-model-api-reference/happyoyster/happyoyster-acting-openapi-reference.md) · [官网](https://help.aliyun.com/zh/model-studio/happyoyster-acting-openapi-reference)
- [HappyOyster-Acting-创建World API参考](../../raw/_short/happyoyster-acting-create-world-api-reference-47f1f4ec26522c7d.md) · [官网](https://help.aliyun.com/zh/model-studio/happyoyster-acting-create-world-api-reference)
- [HappyOyster-Acting-查询World构建状态 API参考](../../raw/_short/happyoyster-acting-query-world-build-status-api--5436f98af63bbe85.md) · [官网](https://help.aliyun.com/zh/model-studio/happyoyster-acting-query-world-build-status-api-reference)
- [HappyOyster-Acting-获取体验凭证 API参考](../../raw/_short/happyoyster-acting-get-travel-credential-api-ref-dfc7dc5832959ca8.md) · [官网](https://help.aliyun.com/zh/model-studio/happyoyster-acting-get-travel-credential-api-reference)
- [HappyOyster-Acting-客户端进入房间 API参考](../../raw/_short/happyoyster-acting-enter-travel-api-reference-56ea4df0a872fdb7.md) · [官网](https://help.aliyun.com/zh/model-studio/happyoyster-acting-enter-travel-api-reference)
- [HappyOyster-Acting-暂停Travel API参考](../../raw/_short/happyoyster-acting-pause-travel-api-reference-65ff563386f561f7.md) · [官网](https://help.aliyun.com/zh/model-studio/happyoyster-acting-pause-travel-api-reference)
- [HappyOyster-Acting-查询Travel状态 API参考](../../raw/_short/happyoyster-acting-query-travel-status-api-refer-bb36f15c26e6c92c.md) · [官网](https://help.aliyun.com/zh/model-studio/happyoyster-acting-query-travel-status-api-reference)
- [HappyOyster-Acting-恢复Travel API参考](../../raw/_short/happyoyster-acting-resume-travel-api-reference-e2cfa0a73db72db0.md) · [官网](https://help.aliyun.com/zh/model-studio/happyoyster-acting-resume-travel-api-reference)
- [HappyOyster-Acting-结束Travel API参考](../../raw/_short/happyoyster-acting-end-travel-api-reference-07665d664cc3dbc3.md) · [官网](https://help.aliyun.com/zh/model-studio/happyoyster-acting-end-travel-api-reference)
- [HappyOyster-Acting-发送文本过程指令 API参考](../../raw/_short/happyoyster-acting-instruct-travel-api-reference-5c29e8efed3870dd.md) · [官网](https://help.aliyun.com/zh/model-studio/happyoyster-acting-instruct-travel-api-reference)
- [HappyOyster-Acting-查询World详情 API参考](../../raw/_short/happyoyster-acting-query-world-detail-api-refere-e3d3323e9887a0c6.md) · [官网](https://help.aliyun.com/zh/model-studio/happyoyster-acting-query-world-detail-api-reference)
- [HappyOyster-Acting-查询World列表 API参考](../../raw/_short/happyoyster-acting-query-world-list-api-referenc-3550b0de031bc3dc.md) · [官网](https://help.aliyun.com/zh/model-studio/happyoyster-acting-query-world-list-api-reference)
- [HappyOyster-Acting-删除World API参考](../../raw/_short/happyoyster-acting-delete-world-api-reference-e7a48c5a6f87668c.md) · [官网](https://help.aliyun.com/zh/model-studio/happyoyster-acting-delete-world-api-reference)
- [HappyOyster-Acting-查询Travel列表 API参考](../../raw/_short/happyoyster-acting-query-travel-list-api-referen-643c3b55678ff459.md) · [官网](https://help.aliyun.com/zh/model-studio/happyoyster-acting-query-travel-list-api-reference)
- [HappyOyster-Acting-查询Travel产物 API参考](../../raw/_short/happyoyster-acting-query-travel-artifacts-api-re-af546d869e863975.md) · [官网](https://help.aliyun.com/zh/model-studio/happyoyster-acting-query-travel-artifacts-api-reference)


