# world model api reference happyoyster adventure openapi reference

HappyOyster Adventure 提供基于自然语言 Prompt 和首帧图生成可交互 3D 世界的 API。开发者需通过服务端创建 World、轮询构建状态，获取一次性凭证后由客户端进入房间进行实时体验，最后查询并下载生成的视频产物。本文档汇总了从世界创建到旅行结束的全生命周期接口规范及关键约束。

## 核心功能与模型支持

Adventure 模式专注于“探索”类体验，其底层模型配置具有固定性：
- **创建模式**：`creationModel` 恒为 `simple`。
- **上传方式**：`uploadMode` 固定为 `first_frame`（必须提供首帧图）。
- **进房版本**：固定为 `wanderV2`。
- **视角支持**：仅支持 `first_person`（第一人称）和 `third_person`（第三人称）。

> **注意**：本接口集仅用于创建 Adventure World。若传入非 Adventure 模式的参数（如 `mode` 不为 1），将返回错误码 `400000`。详见 [HappyOyster-Adventure-创建World API参考](../../raw/_short/happyoyster-adventure-create-world-api-reference-b764ec539142394b.md)。

## 关键参数说明

### 1. 鉴权要求 (Authorization)
不同接口的鉴权策略存在差异，请严格区分：
- **主 API Key (`sk-`)**：**必须**使用主 API Key 的接口包括：创建 World、获取体验凭证、查询 World 详情、删除 World、查询 World/Travel 列表、查询 Travel 产物。临时 API Key 调用这些接口会返回 `403003`。
- **主或临时 API Key**：查询 World 构建状态、客户端进入房间、查询 Travel 状态、结束 Travel。这些接口允许使用临时 API Key (`st-`) 或主 API Key。

### 2. 创建 World 必填项
在调用创建接口时，以下参数为必选且受严格限制：
- **`prompt`**：世界主题描述，最长 2000 字符。
- **`perspective`**：视角选择。
- **`firstFrameImage`**：包含 `url` 或 `base64` 的对象。
    - 图片格式：JPG/JPEG/PNG/WebP。
    - 大小：< 6 MB。
    - 宽高比：横屏，宽/高比例需在 1.5–2.0 之间。

### 3. 体验时长控制
在客户端进入房间时，可通过 `maxExperienceTimeSec` 设定最大体验时长。
- **可选值**：仅支持整数 `60`、`90`、`120`（单位：秒）。
- **默认值**：`60`。
- **行为**：达到该时长后，服务端自动结束 Travel。

## 标准使用流程

建议按照以下异步工作流集成 HappyOyster Adventure API：

1.  **创建 World**：
    调用 [HappyOyster-Adventure-创建World API参考](../../raw/_short/happyoyster-adventure-create-world-api-reference-b764ec539142394b.md) 接口。推荐使用 `async=true`，接口立即返回 `encryptedWorldId`。

2.  **轮询构建状态**：
    使用 `encryptedWorldId` 调用查询构建状态接口。建议每 3–5 秒轮询一次，直到 `status` 变为 `ready`。若变为 `failed`，需检查图片校验或内容安全错误。

3.  **获取体验凭证**：
    World 就绪后，服务端调用 [HappyOyster-Adventure-获取体验凭证 API参考](../../raw/_short/happyoyster-adventure-get-travel-credential-api--d269f4908c7288f2.md) 换取一次性 `ticket`。
    - `ticket` 有效期为 1800 秒（30 分钟）。
    - `ticket` 只能成功使用一次。

4.  **客户端进入房间**：
    客户端携带 `ticket` 调用进入房间接口，获取 RTC 配置（`channelId`, `token` 等）并开始实时推流播放。此时 Travel 正式创建。

5.  **运行中监控与控制**：
    客户端定期调用查询 Travel 状态接口上报心跳，并可获取当前可用的动作池（如 `dash`, `jump` 等）。通过 SDK `sendCommand` 发送控制指令。

6.  **结束 Travel**：
    用户主动退出或超时后，调用结束 Travel 接口。正常结束状态为 `completed`；若无推流超时结束则标记为 `failed` 且不生成回放产物。

7.  **查询产物**：
    Travel 状态为 `completed` 后，调用查询产物接口获取视频 URL。推荐对外交付使用 `withInstructionAndWatermark` 变体。

## 限制与注意事项

-   **同步模式降级**：若在创建 World 时设置 `async=false`，服务端内部轮询最长等待 120 秒。若超时仍未完成，接口会降级返回 `generating` 状态，客户端仍需自行轮询构建状态接口。
-   **无暂停能力**：Adventure 产品能力不支持 `paused` 状态。不要围绕暂停/恢复构建状态机，`PAUSED` 仅表示客户端本地播放暂停，不影响服务端会话。
-   **幂等删除**：删除 World 时，若同账号下 World 已不存在，接口返回 `code=0` 且 `deleted=false`，而非报错。
-   **跨账号隔离**：所有 ID（World/Travel）均为加密 ID，且严格绑定主账号。尝试操作其他账号或不同模型（如 Directing/Acting）的资源将返回权限错误 `403001`。
-   **字段忽略**：在查询 World 详情或 Travel 状态时，部分字段（如 `aspectRatio`, `playUrl`, `userInstructions`）在 Adventure 模式下通常返回 `null` 或不适用，请勿依赖这些字段进行逻辑判断。

## 来源文档

- [HappyOyster Adventure Open API参考](../../raw/model-api-reference/world-model-api-reference/happyoyster/happyoyster-adventure-openapi-reference.md) · [官网](https://help.aliyun.com/zh/model-studio/happyoyster-adventure-openapi-reference)
- [HappyOyster-Adventure-创建World API参考](../../raw/_short/happyoyster-adventure-create-world-api-reference-b764ec539142394b.md) · [官网](https://help.aliyun.com/zh/model-studio/happyoyster-adventure-create-world-api-reference)
- [HappyOyster-Adventure-获取体验凭证 API参考](../../raw/_short/happyoyster-adventure-get-travel-credential-api--d269f4908c7288f2.md) · [官网](https://help.aliyun.com/zh/model-studio/happyoyster-adventure-get-travel-credential-api-reference)
- [HappyOyster-Adventure-查询World构建状态 API参考](../../raw/_short/happyoyster-adventure-query-world-build-status-a-4830e59b84023226.md) · [官网](https://help.aliyun.com/zh/model-studio/happyoyster-adventure-query-world-build-status-api-reference)
- [HappyOyster-Adventure-客户端进入房间 API参考](../../raw/_short/happyoyster-adventure-enter-travel-api-reference-3eb107188008bbaf.md) · [官网](https://help.aliyun.com/zh/model-studio/happyoyster-adventure-enter-travel-api-reference)
- [HappyOyster-Adventure-结束Travel API参考](../../raw/_short/happyoyster-adventure-end-travel-api-reference-f46d5ab187c27653.md) · [官网](https://help.aliyun.com/zh/model-studio/happyoyster-adventure-end-travel-api-reference)
- [HappyOyster-Adventure-查询Travel状态 API参考](../../raw/_short/happyoyster-adventure-query-travel-status-api-re-c8c769da81dc5895.md) · [官网](https://help.aliyun.com/zh/model-studio/happyoyster-adventure-query-travel-status-api-reference)
- [HappyOyster-Adventure-查询World详情 API参考](../../raw/_short/happyoyster-adventure-query-world-detail-api-ref-f8cbdb13a8e701d5.md) · [官网](https://help.aliyun.com/zh/model-studio/happyoyster-adventure-query-world-detail-api-reference)
- [HappyOyster-Adventure-删除World API参考](../../raw/_short/happyoyster-adventure-delete-world-api-reference-55040f62da8f233e.md) · [官网](https://help.aliyun.com/zh/model-studio/happyoyster-adventure-delete-world-api-reference)
- [HappyOyster-Adventure-查询World列表 API参考](../../raw/_short/happyoyster-adventure-query-world-list-api-refer-67fcfc6f24ad12e2.md) · [官网](https://help.aliyun.com/zh/model-studio/happyoyster-adventure-query-world-list-api-reference)
- [HappyOyster-Adventure-查询Travel列表 API参考](../../raw/_short/happyoyster-adventure-query-travel-list-api-refe-5cc62593b2e05dc6.md) · [官网](https://help.aliyun.com/zh/model-studio/happyoyster-adventure-query-travel-list-api-reference)
- [HappyOyster-Adventure-查询Travel产物 API参考](../../raw/_short/happyoyster-adventure-query-travel-artifacts-api-ae37da872a0bc999.md) · [官网](https://help.aliyun.com/zh/model-studio/happyoyster-adventure-query-travel-artifacts-api-reference)


