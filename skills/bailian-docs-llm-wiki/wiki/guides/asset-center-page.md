# asset center page

资产中心是阿里云百炼提供的生成资产管理入口，用于统一管理模型生成的图片和视频。它提供独立的平台存储空间，支持筛选、收藏、删除、OSS 转存等操作，并允许通过 `asset_id` 在 API 调用中直接引用已有资产作为输入。详细功能说明参见 [资产中心](../../raw/model-user-guide/asset-center-page/asset-center.md)。

## 开通与入口

首次使用前需打开[资产中心控制台](https://bailian.console.aliyun.com/cn-beijing/model/asset-center)并点击**立即开通**。资产中心已面向所有用户全量开放，平台存储目前限时免费使用。

页面入口结构可参考 [资产中心](../../raw/model-user-guide/asset-center-page.md)。

## 支持的模型

| 资产类型 | 支持模型 |
| --- | --- |
| 图片 | qwen-image-3.0-pro、qwen-image-3.0、qwen-image-2.0-pro-2026-06-22、qwen-image-2.0-pro-2026-04-22、qwen-image-2.0-pro、qwen-image-2.0、qwen-image-2.0-2026-03-03、z-image-turbo、wan2.7-image-pro、wan2.7-image |
| 视频 | wan3.0-video、wan3.0-video-prime、happyhorse1.1-t2v、happyhorse1.1-i2v、happyhorse1.1-r2v、wan2.7-r2v、wan2.7-i2v、wan2.7-t2v |

> **注意**：当前仅支持图片和视频资产，暂不支持音频资产。

## 关键参数与配置

### OSS 转存

为避免平台存储容量超限，可将资产自动转存至自有阿里云 OSS Bucket。配置步骤：

1. **授权 SLR**：一键授权服务关联角色 `AliyunServiceRoleForBailianAssetForward`，无需 AccessKey。
2. **Bucket 与路径**：选择目标地域、Bucket 和目录。默认路径模板为 `{workspace}/{yyyy}/{mm}/{model}/{id}.{ext}`。
3. **转存范围**：选择全部资产或仅 N 天前的资产；可选择转存后是否释放平台存储副本。

关键约束：
- OSS 转存配置为**全局设置**，不随业务空间切换而变化。
- 暂不支持已开启版本控制的 Bucket。
- 若选择释放平台存储，资产将不再显示在资产中心。

### 平台存储额度

- 每个账号默认 **5 GB** 免费额度（当前限时免费）。
- 正式商用后超出部分按 **0.15 元/GB/月** 计费。
- 回收站中的资产在保留期内仍占用容量。

## 使用方式

### 查看与筛选资产

进入资产中心后可按以下条件筛选：
- **类型**：全部 / 图片 / 视频
- **模型**：选择生成时使用的模型
- **日期范围**：按生成时间区间
- **搜索提示词**：输入提示词或文件名关键词

### 管理操作

- **收藏**：悬停卡片点击星形图标，勾选"只看收藏"可过滤展示。
- **删除**：支持单个或批量删除，删除后进入回收站（保留 30 天），到期自动永久清除。
- **查看详情**：点击卡片可查看提示词、生成参数、模型名称、生成时间等完整信息。

### 在 API 中引用资产

每个资产拥有唯一的 `asset_id`，可在资产详情弹窗中获取。调用生图或生视频 API 时，可通过该字段直接引用已有资产作为输入：

- **生图模型**：图片输入参数支持 `asset_id`，与 `image_url` / `image_base64` 三选一。
- **生视频模型**：视频/图片输入参数支持 `asset_id`，与 URL / Base64 二选一。

这避免了传入临时 URL 失效的问题，具体用法参见 [资产中心](../../raw/model-user-guide/asset-center-page/asset-center.md) 中的 API 使用说明。

## 权限控制

通过 RAM 权限策略管理子账号访问：

| 权限策略 | 包含操作 | 适用场景 |
| --- | --- | --- |
| `AliyunBailianAssetCenterReader` | 浏览列表、查看详情、删除资产 | 普通用户 |
| `AliyunBailianAssetCenterAdmin` | Reader 全部权限 + OSS 转存配置 | 资产管理员 |

## 限制和注意事项

- 资产按**业务空间**隔离，切换空间后展示的资产会变化。
- 模型返回的临时访问 URL 会失效，但已保存至资产中心的资产仍可访问。
- 回收站保留期为 **30 天**，届满后不可恢复。
- 因账户欠费、服务终止或保留期届满导致的数据丢失，平台不可恢复，建议及时备份重要资产至自有 OSS 或本地。
- 转存至自有 OSS 后的存储费用、访问控制及数据安全适用《阿里云存储服务协议》。

## 来源文档

- [资产中心](../../raw/model-user-guide/asset-center-page.md) · [官网](https://help.aliyun.com/zh/model-studio/asset-center-page)
- [资产中心](../../raw/model-user-guide/asset-center-page/asset-center.md) · [官网](https://help.aliyun.com/zh/model-studio/asset-center)


