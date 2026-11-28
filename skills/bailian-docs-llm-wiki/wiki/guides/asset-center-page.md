# asset center page

资产中心是百炼平台提供的统一资产管理界面，用于持久化保存、检索和操作模型生成的图片与视频资产。它解耦了临时访问 URL 的生命周期限制，支持基于业务空间的隔离管理，并提供 OSS 转存、收藏、回收站等核心运维能力。所有资产均通过唯一 `asset_id` 标识，可直接在 API 中复用，无需重复上传。

## 支持的模型/功能

资产中心当前**仅支持图片与视频类资产**，不支持音频（详见 [原文标题](../../raw/model-user-guide/asset-center-page/asset-center.md)）。  
支持的模型包括：

- **图片模型**：`qwen-image-3.0-pro`、`qwen-image-3.0`、`qwen-image-2.0-pro` 及多个带时间后缀的版本、`z-image-turbo`、`wan2.7-image-pro`、`wan2.7-image`；  
- **视频模型**：`wan3.0-video`、`wan3.0-video-prime`、`happyhorse1.1-t2v/i2v/r2v`、`wan2.7-r2v/i2v/t2v`。

> **注意**：文档中列出的 `qwen-image-2.0-pro-2026-06-22` 等带未来日期的模型名疑似版本命名错误或已过时，实际可用模型请以控制台实时列表或 [原文标题](../../raw/model-user-guide/asset-center-page/asset-center.md) 中最新维护为准。

核心功能涵盖：按类型/模型/时间/提示词筛选、收藏与“只看收藏”视图、单/批量删除、回收站（保留 30 天）、OSS 自动转存、资产详情查看（含完整生成参数），以及通过 `asset_id` 在 API 中直接引用资产。

## 关键参数

- `asset_id`：每个资产的全局唯一标识符，可在资产详情弹窗中获取，是 API 中替代 `image_url` 或 `image_base64` 的关键字段；  
- OSS 路径模板：默认为 `{workspace}/{yyyy}/{mm}/{model}/{id}.{ext}`，其中 `{workspace}` 为当前业务空间 ID；  
- 平台存储配额：默认 5 GB 免费额度，超限部分按 0.15 元/GB/月计费（[原文标题](../../raw/model-user-guide/asset-center-page/asset-center.md) 明确说明该计费规则）；  
- 回收站保留期：固定 30 天，期间仍占用平台存储容量，期满自动永久清除。

## 使用方式

1. **开通**：首次访问 [资产中心](https://bailian.console.aliyun.com/cn-beijing/model/asset-center)，点击**立即开通**；  
2. **筛选与浏览**：顶部统计栏显示当前业务空间资产总量与存储用量，支持按类型、模型、日期范围、提示词关键词筛选；  
3. **OSS 转存配置**：右上角点击**绑定 OSS**，依次完成 SLR 授权（`AliyunServiceRoleForBailianAssetForward`）、Bucket 选择（**必须未开启版本控制**）、路径设置及转存策略（全量 or N 天前 + 是否释放平台副本）；  
4. **API 集成**：调用生图/生视频 API 时，在对应输入字段（如 `control_image`、`first_frame`）中传入 `"asset_id": "xxx"`，与 `image_url` / `image_base64` 互斥；  
5. **权限控制**：通过 RAM 策略 `AliyunBailianAssetCenterReader`（只读+删除）或 `AliyunBailianAssetCenterAdmin`（含 OSS 配置）授权子账号。

## 限制和注意事项

- OSS 转存**不支持已开启版本控制的 Bucket**，否则转存失败（[原文标题](../../raw/model-user-guide/asset-center-page/asset-center.md) 明确警告）；  
- 回收站中的资产在 30 天保留期内**持续占用平台存储并计费**，手动永久删除或到期自动清理后才释放容量；  
- OSS 转存配置为**全局生效**，不随业务空间切换而变更；若绑定后选择“释放平台存储”，该资产将**不再出现在资产中心列表中**，仅存在于 OSS；  
- 建议对重要资产及时转存至自有 OSS 或本地备份，因欠费、服务终止或回收站过期导致的数据丢失，平台无法恢复。

## 来源文档

- [资产中心](../../raw/model-user-guide/asset-center-page/asset-center.md)


