# asset center page

资产中心是阿里云百炼提供的生成资产管理入口，用于集中管理模型生成的图片和视频，支持筛选、收藏、删除（回收站）、OSS 转存等操作。它提供独立的平台存储空间，模型返回的临时 URL 失效后资产仍可查看和复用，并可通过 `asset_id` 在生图/生视频 API 中直接引用。目前已面向所有用户全量开放，平台存储限时免费。

## 功能与支持范围

核心能力见 [资产中心](../../raw/model-user-guide/asset-center-page/asset-center.md)：

- **资产沉淀**：模型体验中心或 API 生成的图片/视频自动汇总到当前业务空间。
- **筛选检索**：按类型（图片/视频）、模型、日期范围、提示词或文件名关键词筛选。
- **资产管理**：收藏、批量删除、回收站恢复/永久删除、查看资产详情（提示词、生成参数、模型名称、生成时间）。
- **OSS 转存**：自动转存至自有 OSS Bucket，可选择是否释放平台存储副本。

### 支持的模型

| 类型 | 模型 |
| --- | --- |
| 图片 | qwen-image-3.0-pro、qwen-image-3.0、qwen-image-2.0-pro-2026-06-22、qwen-image-2.0-pro-2026-04-22、qwen-image-2.0-pro、qwen-image-2.0、qwen-image-2.0-2026-03-03、z-image-turbo、wan2.7-image-pro、wan2.7-image |
| 视频 | wan3.0-video、wan3.0-video-prime、happyhorse1.1-t2v、happyhorse1.1-i2v、happyhorse1.1-r2v、wan2.7-r2v、wan2.7-i2v、wan2.7-t2v |

暂不支持音频资产。

## 关键参数

| 参数/配置项 | 说明 |
| --- | --- |
| `asset_id` | 资产唯一 ID，在资产详情弹窗右侧的**资产 ID** 字段获取 |
| SLR 角色 | `AliyunServiceRoleForBailianAssetForward`，一键授权，无需 AccessKey |
| OSS 路径模板 | 默认 `{workspace}/{yyyy}/{mm}/{model}/{id}.{ext}`，`{workspace}` 为业务空间标识 |
| 转存范围 | 全部资产，或仅 N 天前的资产 |
| 释放平台存储 | 转存后是否保留平台副本；不保留则资产不再在资产中心展示 |
| 免费额度 | 每账号 5 GB 平台存储 |
| 超额单价 | 0.15 元/GB/月，按自然月统计，随百炼模型用量进入阿里云账单结算 |
| 回收站保留期 | 默认 30 天 |

## 使用方式

### 1. 开通与浏览

首次使用需在控制台[资产中心](https://bailian.console.aliyun.com/cn-beijing/model/asset-center)点击**立即开通**。页面顶部展示当前业务空间的资产总数、图片数、视频数及平台存储用量（格式为 `已用容量 / 免费额度`，如 `0.00 / 5 GB`）。入口层级参见 [资产中心](../../raw/model-user-guide/asset-center-page.md)。

### 2. 配置 OSS 转存

页面右上角点击**绑定 OSS**：

1. 一键授权服务关联角色 `AliyunServiceRoleForBailianAssetForward`（已授权则自动跳过）。
2. 选择目标地域、Bucket、目录，确认路径模板。
3. 选择转存范围与是否**释放平台存储**，完成绑定。

绑定后按钮变为**OSS 转存配置**，可查看绑定状态、Bucket 信息、转存范围、转存日志，并支持编辑或解绑。转存失败的任务系统会自动重试，失败原因可在转存日志中查看。

### 3. 在 API 中引用资产

调用生图/生视频模型时，用 `asset_id` 替代 URL 或 Base64 传入已有资产：

- **生图模型**：图片输入参数（参考图、控制图等）支持 `asset_id`，与 `image_url` / `image_base64` **三选一**。
- **生视频模型**：视频/图片输入参数（首帧图、参考视频等）支持 `asset_id`，与 URL / Base64 **二选一**。

### 4. 权限配置

| 权限策略 | 包含操作 | 适用场景 |
| --- | --- | --- |
| `AliyunBailianAssetCenterReader` | 浏览资产列表、查看资产详情、删除资产 | 普通用户 |
| `AliyunBailianAssetCenterAdmin` | Reader 全部权限 + OSS 转存配置 | 资产管理员 |

> **注意**：按 [资产中心](../../raw/model-user-guide/asset-center-page/asset-center.md) 的权限表，`Reader` 策略实际包含**删除资产**操作，与"只读"的命名直觉不符。若需严格只读的子账号，请自行编写自定义 RAM 策略，不要直接授予 `AliyunBailianAssetCenterReader`。

## 限制和注意事项

- **Bucket 版本控制**：OSS 转存不支持已开启版本控制的 Bucket，使用此类 Bucket 会转存失败，请改用未开启版本控制的 Bucket。
- **业务空间隔离**：资产列表按业务空间隔离，切换业务空间后展示的资产会变化；但 **OSS 转存配置是全局的**，不随业务空间切换而改变。
- **不保留副本即不可见**：绑定 OSS 后若未选择保留平台副本，资产直接同步到 OSS，不在资产中心展示。
- **回收站仍计费/占容量**：删除进入回收站的资产在 30 天保留期内仍占用平台存储容量，期满自动清理并停止计费；永久清除后不可恢复。
- **容量超限风险**：平台存储有额度上限，建议通过 OSS 转存或本地备份避免超限。因账户欠费、服务终止或回收站保留期届满导致的数据丢失，平台不可恢复。
- **OSS 侧责任**：资产转存至自有 Bucket 后，存储、访问控制、数据安全及费用适用《阿里云存储服务协议》及相关条款。
- **成本建议**：平台存储超额单价（0.15 元/GB/月）略高于 OSS 标准存储单价，长期保存的资产建议转存至 OSS。

> **注意**：文档同时声明"平台存储目前限时免费使用"与正式商用后的计费规则（5 GB 免费额度 + 0.15 元/GB/月）。计费条款属于**商用后生效**的预告，当前阶段以控制台实际展示为准，接入前请确认最新计费状态。

## 来源文档

- [资产中心](../../raw/model-user-guide/asset-center-page.md) · [官网](https://help.aliyun.com/zh/model-studio/asset-center-page)
- [资产中心](../../raw/model-user-guide/asset-center-page/asset-center.md) · [官网](https://help.aliyun.com/zh/model-studio/asset-center)


