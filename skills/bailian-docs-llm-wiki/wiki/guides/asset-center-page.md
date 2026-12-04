# asset center page

资产中心是阿里云百炼提供的生成资产管理入口，用于集中管理模型生成的图片和视频。开通后可按类型、模型、时间或提示词筛选资产，并支持收藏、删除、OSS 转存等操作。平台提供独立存储空间（平台存储），即使模型返回的临时访问 URL 失效，已保存的资产仍可查看和使用。

## 开通与入口

首次使用前，打开[资产中心控制台](https://bailian.console.aliyun.com/cn-beijing/model/asset-center)并点击**立即开通**。功能说明详见 [资产中心](../../raw/model-user-guide/asset-center-page/asset-center.md)。

> **注意**：原始文档目录页 [资产中心](../../raw/model-user-guide/asset-center-page.md) 仅包含指向子页面的链接，无实质内容；具体能力以子页面为准。

## 支持的模型

| 类型 | 模型 |
| --- | --- |
| 图片 | qwen-image-3.0-pro、qwen-image-3.0、qwen-image-2.0-pro-2026-06-22、qwen-image-2.0-pro-2026-04-22、qwen-image-2.0-pro、qwen-image-2.0、qwen-image-2.0-2026-03-03、z-image-turbo、wan2.7-image-pro、wan2.7-image |
| 视频 | wan3.0-video、wan3.0-video-prime、happyhorse1.1-t2v、happyhorse1.1-i2v、happyhorse1.1-r2v、wan2.7-r2v、wan2.7-i2v、wan2.7-t2v |

当前仅支持图片和视频资产，暂不支持音频资产。

## 使用方式

### 查看与筛选

页面顶部展示当前业务空间的资产统计（总数、图片数、视频数、已用平台存储容量）。支持以下筛选维度：

- **类型**：全部 / 图片 / 视频
- **模型**：按生成时使用的模型筛选
- **日期范围**：按生成时间区间筛选
- **搜索提示词**：输入提示词或文件名关键词

### 管理资产

- **收藏**：悬停卡片点击星形图标；勾选**只看收藏**可过滤展示。
- **删除**：单选或批量删除后进入**回收站**，默认保留 30 天，期内可恢复，届满永久清除且不可恢复。
- **查看详情**：点击卡片弹出详情，含提示词、生成参数、模型名称、生成时间等。

### 在 API 中引用资产

每个资产有唯一的 `asset_id`，可在资产详情弹窗右侧获取。调用生图/生视频 API 时可直接引用已有资产作为输入，无需传 URL 或 Base64：

- **生图模型**：图片输入参数（参考图、控制图等）支持 `asset_id`，与 `image_url` / `image_base64` 三选一。
- **生视频模型**：视频/图片输入参数（首帧图、参考视频等）支持 `asset_id`，与 URL / Base64 二选一。

## OSS 转存配置

为避免平台存储超限，可将资产自动转存至自有阿里云 OSS Bucket。在页面右上角点击**绑定 OSS**，步骤如下：

1. **授权 SLR**：一键授权服务关联角色 `AliyunServiceRoleForBailianAssetForward`，无需 AccessKey；已授权则自动完成。
2. **Bucket 与路径**：选择地域、Bucket、目录，确认路径模板。默认模板为 `{workspace}/{yyyy}/{mm}/{model}/{id}.{ext}`，其中 `{workspace}` 为业务空间标识。
3. **转存范围**：选择全部资产或仅 N 天前资产，并决定是否**释放平台存储**。若释放（不保留副本），资产将不再显示在资产中心。

绑定后按钮变为**OSS 转存配置**，可查看绑定状态、Bucket 信息、转存范围、转存日志，并支持编辑或解绑。失败任务系统会自动重试。

关键约束：

- OSS 转存配置为**全局设置**，不随业务空间切换而变化。
- 未选择保留平台存储副本时，资产直接同步到 OSS，不在资产中心展示。
- 转存至自有 OSS 后的存储、访问控制、数据安全及费用适用《阿里云存储服务协议》。

> **注意**：OSS 转存暂不支持已开启版本控制的 Bucket，使用此类 Bucket 会转存失败，请使用未开启版本控制的 Bucket。

## 平台存储与计费

页面顶部以**已用容量 / 免费额度**格式展示用量（如 `0.00 / 5 GB`）。正式商用后计费规则：

- 每账号默认 **5 GB** 免费额度，额度内不收费。
- 超出部分按 **0.15 元/GB/月** 计费，按自然月统计，与百炼模型用量一同结算。
- 已转存 OSS 并选择"释放平台存储"的资产不再占用平台容量、不再由百炼计费。该单价略高于 OSS 标准存储单价，长期保存建议转存 OSS。
- 回收站资产在保留期内仍占用容量，30 天后自动清理并停止计费。

> **注意**：原文标注平台存储目前**限时免费**，上述计费规则为正式商用后适用，实际以控制台展示为准。因账户欠费、服务终止或回收站保留期届满导致的数据丢失，平台不可恢复，请及时备份重要资产。

## 权限说明

通过 RAM 权限策略控制访问：

| 权限策略 | 包含操作 | 适用场景 |
| --- | --- | --- |
| `AliyunBailianAssetCenterReader` | 浏览列表、查看详情、删除资产 | 普通用户 |
| `AliyunBailianAssetCenterAdmin` | Reader 权限 + OSS 转存配置权限 | 资产管理员 |

## 限制与注意事项

- 仅支持图片和视频，暂不支持音频资产。
- 资产中心仅展示**当前业务空间**下的资产；切换业务空间后展示内容变化，但 OSS 转存配置为全局不变。
- 回收站资产默认保留 30 天，到期自动清理，也可手动永久删除。
- OSS 转存不支持已开启版本控制的 Bucket。

更多细节参见 [资产中心](../../raw/model-user-guide/asset-center-page/asset-center.md)。

## 来源文档

- [资产中心](../../raw/model-user-guide/asset-center-page.md) · [官网](https://help.aliyun.com/zh/model-studio/asset-center-page)
- [资产中心](../../raw/model-user-guide/asset-center-page/asset-center.md) · [官网](https://help.aliyun.com/zh/model-studio/asset-center)



