# 资产管理

资产管理是百炼平台对模型生成的**图片、视频类持久化产物**进行统一标识、存储、复用与生命周期管控的核心机制。它通过 `asset_id` 抽象层解耦临时输出（如 API 返回的短期有效 URL）与长期可用资产，使开发者可在不同调用间安全引用、筛选、转存和回收资产，是构建可复用、可追溯、可运维多模态工作流的基础能力。

## 在百炼平台的不同场景中，这个概念如何使用

- **图像生成（Image Generation）**：调用 `qwen-image-3.0-pro`、`wan2.7-image-pro` 等支持模型时，可在 `reference_image` 字段中直接传入 `"asset_id": "xxx"`，替代 `image_url` 或 `image_base64`，实现已有资产的零拷贝复用（如图生图中的参考图、风格迁移中的模板图）。
  
- **视频生成（Video Generation）**：在 `happyhorse`、`wan3.0-video` 等模型中，`first_frame.asset_id`、`last_frame.asset_id` 或 `reference_urls` 中的资产均可使用 `asset_id` 引用，避免重复上传首帧图像或参考素材，显著降低带宽开销与请求延迟。

- **3D 生成（3D Generation）**：当前暂不支持 `asset_id` 直接输入，但生成结果（如 GLB、Splat）会自动同步至资产中心，获得 `asset_id`，供后续人工筛选、OSS 转存或跨任务调试使用。

- **[Token](token.md) Plan 集成**：在 Slash Command/Skill/Agent 中调用图像或视频能力时，若输入已存在于资产中心，可直接传递 `asset_id`（需确保模型支持该字段），无需二次编码或 URL 拼接，提升端到端链路稳定性。

- **资产中心（Asset Center）界面**：作为资产管理的统一操作入口，提供按类型、模型、时间、关键词的筛选，支持收藏、批量删除、OSS 转存配置及回收站恢复，所有操作均围绕 `asset_id` 这一唯一标识展开。

> ⚠️ 注意：音频类资产（TTS/ASR 输出）当前**不纳入资产管理范畴**；仅图片与视频两类生成结果受本机制覆盖。

## 关键参数和配置

- `asset_id`（字符串，必选）：全局唯一、不可变的资产标识符，由平台在资产创建时生成，格式为 `asset_abc123xyz...`。用于所有支持模型的输入字段（如 `input.reference_image.asset_id`），与 `image_url` / `base64` 互斥（三选一或二选一）。

- 平台存储配额：默认 **5 GB 免费额度**，超量部分按 **0.15 元/GB/月** 计费；删除至回收站的资产**仍占用配额并持续计费**，直至 30 天后自动清除。

- OSS 转存路径模板：`{workspace}/{yyyy}/{mm}/{model}/{id}.{ext}`，其中 `{workspace}` 为业务空间 ID，`{model}` 为生成所用模型名（如 `qwen-image-3.0-pro`），`{id}` 为 `asset_id` 后缀部分。

- 回收站保留期：**30 天**，期内可通过资产中心恢复；期满自动永久删除，不可逆。

- 权限策略：
  - `AliyunBailianAssetCenterReader`：子账号只读 + 删除权限；
  - `AliyunBailianAssetCenterAdmin`：额外包含 OSS 绑定与转存配置权限。

## 面向开发者，简洁实用

- ✅ **复用优先**：生成新资产前，先查资产中心是否已有匹配 `asset_id`（例如相同提示词+模型组合的历史产出），避免冗余计算。
- ✅ **异步兼容**：所有异步任务（视频、3D）完成后，其输出 URL 会自动注册为资产并返回 `asset_id`，可立即用于下一次调用。
- ✅ **OSS 转存建议**：生产环境务必配置 OSS 转存，并勾选「释放平台存储」以控制成本；但关键资产建议保留平台副本至少 7 天，作为 OSS 故障时的兜底。
- ❌ **禁止混用**：`asset_id` 仅在明确声明支持的模型字段中生效（见各模型 API 文档），在不支持字段中传入将被忽略或报错。
- 📌 **调试技巧**：资产详情弹窗中可一键复制 `asset_id` 和完整 OSS URL；也可通过 `/api/v1/assets/{asset_id}`（需鉴权）查询元信息（如创建时间、模型、尺寸）。

## 关联主题页

- [asset center page](../guides/asset-center-page.md)
- [image generation](../api/image-generation.md)
- [video generation api](../api/video-generation-api.md)
- [3d generation](../api/3d-generation.md)
- [token plan best practice](../guides/token-plan-best-practice.md)


