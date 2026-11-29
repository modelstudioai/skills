# asset center page

资产中心是百炼平台提供的生成资产（图片/视频）统一管理界面，用于持久化保存、筛选、收藏、删除及转存模型输出结果。它解耦了模型 API 返回的临时 URL 与长期资产存储，支持通过 `asset_id` 在后续 API 调用中直接复用已有资产。平台存储当前限时免费，建议重要资产及时转存至自有 OSS Bucket。

## 支持的模型/功能

资产中心当前**仅支持图片和视频类资产**，不支持音频（详见 [资产中心](../../raw/model-user-guide/asset-center-page/asset-center.md)）。  
支持的模型包括：

- **图片模型**：`qwen-image-3.0-pro`、`qwen-image-3.0`、`qwen-image-2.0-pro` 及多个带时间后缀的版本（如 `2026-06-22`）、`z-image-turbo`、`wan2.7-image-pro`、`wan2.7-image`；  
- **视频模型**：`wan3.0-video`、`wan3.0-video-prime`、`happyhorse1.1-t2v/i2v/r2v`、`wan2.7-r2v/i2v/t2v`。

> **注意**：文档中列出的 `qwen-image-2.0-2026-03-03` 等带未来日期的模型名疑似为占位符或已过时命名，实际可用模型请以控制台下拉列表或 [资产中心](../../raw/model-user-guide/asset-center-page/asset-center.md) 中最新说明为准。

核心功能涵盖：按类型/模型/时间/提示词筛选、收藏与“只看收藏”视图、批量删除与回收站管理、OSS 自动转存、以及通过 `asset_id` 在 API 中复用资产。

## 关键参数

- `asset_id`：每个资产唯一标识，可在资产详情弹窗右侧获取，用于 API 输入（替代 `image_url` 或 `image_base64`）；  
- OSS 转存路径模板：默认 `{workspace}/{yyyy}/{mm}/{model}/{id}.{ext}`，其中 `{workspace}` 为当前业务空间标识；  
- 平台存储配额：默认 5 GB 免费额度，超量部分按 0.15 元/GB/月计费（[资产中心](../../raw/model-user-guide/asset-center-page/asset-center.md) 明确说明该计费规则）；  
- 回收站保留期：30 天，期内可恢复，期满自动永久清除且不可恢复。

## 使用方式

1. **开通**：首次使用需访问 [资产中心](https://bailian.console.aliyun.com/cn-beijing/model/asset-center) 并点击**立即开通**；  
2. **筛选与查看**：顶部统计栏显示资产总数、类型分布及平台存储用量；支持按类型、模型、日期范围、提示词关键词筛选；  
3. **OSS 转存配置**：右上角点击**绑定 OSS** → 授权 SLR 角色 `AliyunServiceRoleForBailianAssetForward` → 选择未开启版本控制的 Bucket 和目录 → 设置转存范围（全部/≥N天前）及是否释放平台存储副本；  
4. **API 复用**：调用生图/生视频模型时，在对应输入字段（如 `reference_image`、`first_frame`）中传入 `"asset_id": "xxx"`，三选一（`asset_id` / `image_url` / `image_base64`）或二选一（`asset_id` / `url_or_base64`），具体见各模型 API 文档。

## 限制和注意事项

- OSS 转存**不支持已开启版本控制的 Bucket**，否则转存失败（[资产中心](../../raw/model-user-guide/asset-center-page/asset-center.md) 明确警告）；  
- 回收站中的资产在 30 天保留期内**仍占用平台存储容量并持续计费**，手动永久删除或自动清理后才释放配额；  
- OSS 转存配置为**全局生效**，不随业务空间切换而变化；但资产列表仅展示当前业务空间下的资产；  
- 删除至回收站的资产不可通过 API 访问，`asset_id` 在永久删除后失效；  
- 建议对关键资产执行双重备份：既转存 OSS，也下载至本地，避免因账户欠费、服务终止或回收站过期导致不可逆丢失。

## 来源文档

- [资产中心](../../raw/model-user-guide/asset-center-page/asset-center.md)


