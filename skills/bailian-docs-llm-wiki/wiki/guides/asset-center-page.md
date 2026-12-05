# asset center page

资产中心是百炼平台提供的生成资产管理入口，用于统一存储和管理模型生成的图片与视频。开通后支持按类型、模型、时间、提示词筛选，以及收藏、删除、OSS 转存等操作；每个资产拥有唯一的 `asset_id`，可在后续生图/生视频 API 调用中直接作为输入引用。详细说明参见 [资产中心](../../raw/model-user-guide/asset-center-page/asset-center.md)。

## 支持的模型与资产类型

当前仅支持图片和视频资产，**暂不支持音频**。

| 类型 | 支持模型 |
| --- | --- |
| 图片 | qwen-image-3.0-pro、qwen-image-3.0、qwen-image-2.0-pro-2026-06-22、qwen-image-2.0-pro-2026-04-22、qwen-image-2.0-pro、qwen-image-2.0、qwen-image-2.0-2026-03-03、z-image-turbo、wan2.7-image-pro、wan2.7-image |
| 视频 | wan3.0-video、wan3.0-video-prime、happyhorse1.1-t2v、happyhorse1.1-i2v、happyhorse1.1-r2v、wan2.7-r2v、wan2.7-i2v、wan2.7-t2v |

模型返回的临时访问 URL 失效后，已保存到资产中心的资产仍可查看和使用。

## 关键参数

### asset_id（API 引用）

在资产详情弹窗右侧的 **资产 ID** 字段获取，用于替代 URL / Base64 传入：

- **生图模型**：图片输入参数（参考图、控制图等）支持 `asset_id`，与 `image_url` / `image_base64` **三选一**。
- **生视频模型**：视频/图片输入参数（首帧图、参考视频等）支持 `asset_id`，与 URL / Base64 **二选一**。

### OSS 转存路径模板

默认模板：`{workspace}/{yyyy}/{mm}/{model}/{id}.{ext}`，其中 `{workspace}` 为业务空间标识。

### RAM 权限策略

| 权限策略 | 包含操作 | 适用场景 |
| --- | --- | --- |
| `AliyunBailianAssetCenterReader` | 浏览资产列表、查看资产详情、删除资产 | 普通用户 |
| `AliyunBailianAssetCenterAdmin` | Reader 全部权限 + OSS 转存配置 | 资产管理员 |

> **注意**：`AliyunBailianAssetCenterReader` 虽名为 Reader，但按 [资产中心](../../raw/model-user-guide/asset-center-page/asset-center.md) 的定义包含删除资产操作。若需严格只读的子账号权限，请自行创建自定义策略，不要直接授予该托管策略。

## 使用方式

### 1. 开通

首次使用前打开[资产中心控制台](https://bailian.console.aliyun.com/cn-beijing/model/asset-center)，点击 **立即开通**。已面向所有用户全量开放。

### 2. 查看与筛选

页面顶部展示当前业务空间的资产总数、图片数、视频数及已用平台存储容量。筛选维度：

- **类型**：全部 / 图片 / 视频
- **模型**：生成资产所用模型
- **日期范围**：按生成时间区间
- **搜索提示词**：提示词或文件名关键词

### 3. 管理资产

- **收藏**：悬停卡片点击星形图标；勾选 **只看收藏** 过滤。
- **删除**：勾选卡片复选框后删除，支持批量。删除进入回收站，默认保留 **30 天**，期内可恢复，到期永久清除且不可恢复。
- **详情**：点击卡片查看提示词、生成参数、模型名称、生成时间、资产 ID。

### 4. 配置 OSS 转存

页面右上角点击 **绑定 OSS**：

1. **授权 SLR**：一键授权服务关联角色 `AliyunServiceRoleForBailianAssetForward`，无需 AccessKey。
2. **Bucket 与路径**：选择地域、Bucket、目录并确认路径模板。
3. **转存范围**：全部资产或仅 N 天前的资产；选择转存后是否 **释放平台存储**。

绑定后按钮变为 **OSS 转存配置**，可查看绑定状态、Bucket 信息、转存范围与转存日志，支持编辑或解绑。失败任务系统自动重试，失败原因见转存日志。

## 平台存储与计费

- 平台存储目前**限时免费**，页面顶部以 `已用容量 / 免费额度` 展示（如 `0.00 / 5 GB`）。
- 正式商用后：每账号 **5 GB** 免费额度，超出部分 **0.15 元/GB/月**，按自然月统计，随百炼模型用量一同结算。
- 已转存 OSS 并选择"释放平台存储"的资产不再占用平台容量、不再由百炼计费。
- 回收站中的资产在 30 天保留期内**仍占用容量并计费**，到期清理后停止计费。

## 限制和注意事项

- **不支持音频资产**。
- **OSS Bucket 不能开启版本控制**，否则转存图片/视频会失败，请使用未开启版本控制的 Bucket。
- **OSS 转存配置是全局设置**，不随业务空间切换而变化；而资产列表仅展示当前业务空间下的资产。
- 若绑定时未选择保留平台存储副本，资产将直接同步到 OSS，**不会在资产中心展示**。
- 转存至自有 OSS 后的存储、访问控制、数据安全及费用适用《阿里云存储服务协议》。
- 因账户欠费、服务终止或回收站保留期届满导致的数据丢失，平台不可恢复，重要资产请及时转存 OSS 或本地备份。

> **注意**：文档中同时存在"平台存储限时免费"与"0.15 元/GB/月 超额计费"两种表述。当前处于免费期，计费规则为商用后的预期方案，实际生效时间与单价请以控制台公告为准。

> **注意**：原始文档存在两个入口路径，[资产中心](../../raw/model-user-guide/asset-center-page.md) 仅为指向 [资产中心](../../raw/model-user-guide/asset-center-page/asset-center.md) 的目录索引页，无独立内容。本页内容以后者为准。

## 来源文档

- [资产中心](../../raw/model-user-guide/asset-center-page/asset-center.md) · [官网](https://help.aliyun.com/zh/model-studio/asset-center)
- [资产中心](../../raw/model-user-guide/asset-center-page.md) · [官网](https://help.aliyun.com/zh/model-studio/asset-center-page)



