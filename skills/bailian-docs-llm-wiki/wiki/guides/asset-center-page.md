# asset center page

资产中心是百炼平台提供的生成资产管理入口，用于集中管理模型生成的图片和视频资产。开通后可对资产进行筛选、收藏、删除及 OSS 转存等操作，并支持通过 `asset_id` 在 API 调用中直接引用已有资产作为输入。详细功能说明参见 [资产中心](../../raw/model-user-guide/asset-center-page/asset-center.md)。

## 支持的模型与资产类型

资产中心当前支持**图片**和**视频**两类资产，暂不支持音频。

| 类型 | 支持的模型 |
|------|-----------|
| 图片 | qwen-image-3.0-pro、qwen-image-3.0、qwen-image-2.0-pro（含日期版本）、qwen-image-2.0（含日期版本）、z-image-turbo、wan2.7-image-pro、wan2.7-image |
| 视频 | wan3.0-video、wan3.0-video-prime、happyhorse1.1-t2v/i2v/r2v、wan2.7-r2v/i2v/t2v |

完整模型列表见 [资产中心](../../raw/model-user-guide/asset-center-page/asset-center.md) 的"支持的模型"章节。

## 关键参数与配置

### 平台存储

- 每个账号默认 **5 GB** 免费额度（当前限时免费）。
- 正式商用后超额部分按 **0.15 元/GB/月** 计费，按自然月统计。
- 回收站中的资产在保留期内仍占用容量，保留 **30 天**后自动清理。

### OSS 转存配置

在资产中心页面右上角点击 **绑定 OSS**，完成以下步骤：

1. **授权 SLR**：一键授权服务关联角色 `AliyunServiceRoleForBailianAssetForward`，无需 AccessKey。
2. **Bucket 与路径**：选择目标地域、Bucket 和目录。默认路径模板为 `{workspace}/{yyyy}/{mm}/{model}/{id}.{ext}`。
3. **转存范围**：可选全部资产或仅 N 天前的资产；可选择转存后是否释放平台存储副本。

> **注意**：OSS 转存暂不支持已开启版本控制的 Bucket，使用此类 Bucket 会导致转存失败。OSS 转存配置为全局设置，不随业务空间切换而变化。

### RAM 权限策略

| 权限策略 | 包含操作 | 适用场景 |
|---------|---------|---------|
| `AliyunBailianAssetCenterReader` | 浏览列表、查看详情、删除资产 | 普通用户 |
| `AliyunBailianAssetCenterAdmin` | Reader 权限 + OSS 转存配置 | 资产管理员 |

## 使用方式

### 控制台操作

首次使用前需在 [资产中心控制台](https://bailian.console.aliyun.com/cn-beijing/model/asset-center) 点击**立即开通**。开通后支持以下操作：

- **筛选**：按类型（图片/视频）、模型、日期范围、提示词关键词筛选。
- **收藏**：悬停资产卡片，点击星形图标；勾选"只看收藏"可过滤展示。
- **删除与恢复**：删除后进入回收站（保留 30 天），支持单选或批量恢复/永久删除。
- **查看详情**：点击资产卡片可查看提示词、生成参数、模型名称、生成时间等完整信息。

### API 中引用资产

每个资产拥有唯一的 `asset_id`，可在资产详情弹窗中获取。调用生图或生视频 API 时，可通过该 ID 直接引用已有资产作为输入：

- **生图模型**：图片输入参数（参考图、控制图等）支持 `asset_id` 字段，与 `image_url` / `image_base64` 三选一。
- **生视频模型**：视频/图片输入参数（首帧图、参考视频等）支持 `asset_id` 字段，与 URL / Base64 二选一。

这意味着无需自行维护临时 URL 或进行 Base64 编码，即可复用资产中心中已保存的素材。更多细节参见 [资产中心](../../raw/model-user-guide/asset-center-page.md) 及其子页面文档。

## 限制和注意事项

1. **资产隔离**：资产中心仅展示当前业务空间下的资产，切换业务空间后资产列表会变化。
2. **临时 URL 失效**：模型返回的临时访问 URL 过期后，仍可在资产中心查看已保存的资产，但建议及时转存至自有 OSS 或本地备份。
3. **数据不可恢复风险**：因账户欠费、服务终止或回收站保留期届满导致的数据丢失，平台无法恢复。
4. **OSS 费用归属**：资产转存至自有 Bucket 后，相关存储费用适用阿里云 OSS 计费规则，不再由百炼计费。建议将长期保存的资产转存至 OSS 以降低成本（平台存储单价略高于 OSS 标准存储）。
5. **转存失败重试**：系统会自动重试失败的转存任务，可在转存日志中查看失败原因。

## 来源文档

- [资产中心](../../raw/model-user-guide/asset-center-page.md) · [官网](https://help.aliyun.com/zh/model-studio/asset-center-page)
- [资产中心](../../raw/model-user-guide/asset-center-page/asset-center.md) · [官网](https://help.aliyun.com/zh/model-studio/asset-center)


