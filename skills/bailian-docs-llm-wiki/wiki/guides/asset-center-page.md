# asset center page

资产中心是百炼平台用于集中管理模型生成图片、视频的入口，提供独立平台存储、筛选收藏、回收站、OSS 转存等能力。对开发者而言，它最关键的价值是为每个生成资产分配稳定的 `asset_id`，可在后续生图/生视频 API 调用中直接引用，替代临时 URL 或 Base64。本文基于 [资产中心](../../raw/model-user-guide/asset-center-page/asset-center.md) 整理其支持范围、参数与使用限制。

## 功能概览

- **统一存储**：模型返回的临时访问 URL 失效后，已保存资产仍可在资产中心查看和使用。
- **筛选检索**：按类型（图片/视频）、模型、日期范围、提示词或文件名关键词筛选。
- **资产管理**：收藏（支持"只看收藏"）、批量删除、回收站恢复/永久删除、查看资产详情（提示词、生成参数、模型名称、生成时间）。
- **OSS 转存**：自动转存至自有 OSS Bucket，可选择是否释放平台存储副本。
- **API 引用**：通过 `asset_id` 作为模型输入。

首次使用需在[控制台资产中心](https://bailian.console.aliyun.com/cn-beijing/model/asset-center)点击**立即开通**。

> **注意**：入口文档 [资产中心](../../raw/model-user-guide/asset-center-page.md) 仅为目录索引页，不含实质内容，实际说明全部位于子页面 [资产中心](../../raw/model-user-guide/asset-center-page/asset-center.md)。

## 支持的模型

| 类型 | 模型 |
| --- | --- |
| 图片 | `qwen-image-3.0-pro`、`qwen-image-3.0`、`qwen-image-2.0-pro-2026-06-22`、`qwen-image-2.0-pro-2026-04-22`、`qwen-image-2.0-pro`、`qwen-image-2.0`、`qwen-image-2.0-2026-03-03`、`z-image-turbo`、`wan2.7-image-pro`、`wan2.7-image` |
| 视频 | `wan3.0-video`、`wan3.0-video-prime`、`happyhorse1.1-t2v`、`happyhorse1.1-i2v`、`happyhorse1.1-r2v`、`wan2.7-r2v`、`wan2.7-i2v`、`wan2.7-t2v` |

暂不支持音频资产。

## 在 API 中使用 asset_id

1. 点击资产卡片打开详情弹窗，在右侧 **资产 ID** 字段复制 `asset_id`。
2. 在生图/生视频请求的输入参数中传入 `asset_id`，无需再传 URL 或 Base64。

- **生图模型**：图片输入参数（参考图、控制图等）支持 `asset_id`，与 `image_url` / `image_base64` **三选一**。
- **生视频模型**：视频/图片输入参数（首帧图、参考视频等）支持 `asset_id`，与 URL / Base64 **二选一**。

> **注意**：原文对生视频仅表述为"与 URL / Base64 二选一"，未明确 `asset_id` 是否计入互斥项，与生图的"三选一"表述不一致。实现时建议按"同一输入字段只传一种来源"处理，并以对应模型的 API 参考为准。

## OSS 转存配置

在资产中心右上角点击**绑定 OSS**：

1. **授权 SLR**：一键授权服务关联角色 `AliyunServiceRoleForBailianAssetForward`，无需 AccessKey；已授权账号自动跳过。
2. **Bucket 与路径**：选择地域、Bucket、目录，确认路径模板，默认 `{workspace}/{yyyy}/{mm}/{model}/{id}.{ext}`（`{workspace}` 为业务空间标识）。
3. **转存范围**：全部资产或仅 N 天前的资产；并选择转存完成后是否**释放平台存储**。

绑定后按钮变为 **OSS 转存配置**，可查看绑定状态、Bucket 信息、转存范围、转存日志，支持编辑或解绑。失败任务系统自动重试，失败原因见转存日志。

关键约束：

- **不支持已开启版本控制的 Bucket**，此类 Bucket 转存会失败。
- OSS 转存配置为**全局设置**，不随业务空间切换而变化；而资产列表仅展示当前业务空间的资产。
- 若选择"释放平台存储"（不保留副本），资产直接同步到 OSS，**不再在资产中心展示**，也不再占用平台存储与百炼计费。
- 转存至自有 Bucket 后的存储、访问控制、数据安全及费用适用《阿里云存储服务协议》。

## 平台存储与计费

页面顶部展示 **已用容量 / 免费额度**（如 `0.00 / 5 GB`），点击**平台存储**旁信息图标查看明细。

- 当前平台存储**限时免费**，资产中心已面向所有用户全量开放。
- 正式商用后：每账号默认 **5 GB** 免费额度；超出部分 **0.15 元/GB/月**，按自然月统计，随模型用量进入阿里云账单结算。
- 回收站资产在保留期内**仍占用容量并计费**，30 天后自动清理并停止计费。
- 该单价略高于 OSS 标准存储，长期保存建议转存 OSS。

> **注意**：免费额度按**账号**计（5 GB），但容量统计与资产列表按**业务空间**展示，多业务空间场景下需自行汇总核对，原文未说明跨空间的额度分摊方式。

## 权限（RAM）

| 权限策略 | 包含操作 | 适用场景 |
| --- | --- | --- |
| `AliyunBailianAssetCenterReader` | 浏览资产列表、查看资产详情、删除资产 | 普通用户 |
| `AliyunBailianAssetCenterAdmin` | Reader 全部权限 + OSS 转存配置 | 资产管理员 |

> **注意**：原文将"删除资产"划入 `AliyunBailianAssetCenterReader`（只读语义）策略中，与策略命名不符。为子账号做最小权限授权时请实测验证，不要假设 Reader 为纯只读。

## 限制与注意事项

- 仅支持图片、视频，不支持音频。
- 回收站默认保留 **30 天**，期内可恢复；期满永久清除且不可恢复。
- 因账户欠费、服务终止或回收站保留期届满导致的数据丢失，平台不可恢复；重要资产请及时转存 OSS 或本地备份。
- 资产按业务空间隔离，切换业务空间后列表内容随之变化。
- 平台存储免费为限时策略，计费规则可能调整，上线前请复核最新官方说明。

## 来源文档

- [资产中心](../../raw/model-user-guide/asset-center-page.md) · [官网](https://help.aliyun.com/zh/model-studio/asset-center-page)
- [资产中心](../../raw/model-user-guide/asset-center-page/asset-center.md) · [官网](https://help.aliyun.com/zh/model-studio/asset-center)


