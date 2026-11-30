# asset center page

资产中心是百炼平台提供的生成资产（图片/视频）统一管理界面，用于持久化保存、筛选、收藏、删除及转存模型输出结果。它解耦了模型 API 返回的临时 URL 与长期资产存储，支持通过 `asset_id` 在后续 API 调用中直接复用已有资产。平台存储当前限时免费，但容量有限，建议关键资产及时转存至自有 OSS。

## 支持的模型/功能

资产中心支持管理以下模型生成的**图片**和**视频**资产（不支持音频）：  
- **图片模型**：`qwen-image-3.0-pro`、`qwen-image-3.0`、`qwen-image-2.0-pro` 及其多个时间戳变体、`z-image-turbo`、`wan2.7-image-pro`、`wan2.7-image`；  
- **视频模型**：`wan3.0-video`、`wan3.0-video-prime`、`happyhorse1.1-t2v/i2v/r2v`、`wan2.7-r2v/i2v/t2v`。  

所有支持模型均已在 [原文标题](../../raw/model-user-guide/asset-center-page/asset-center.md) 中明确列出。该文档同时说明：资产中心功能已全量开放，且当前仅支持图片与视频两类资产——此限制在 [原文标题](../../raw/model-user-guide/asset-center-page/asset-center.md) 的“说明”区块中被反复强调。

## 关键参数

- `asset_id`：每个资产唯一标识符，可在资产详情弹窗中获取，用于 API 复用（如生图模型的 `reference_image.asset_id`、生视频模型的 `input_video.asset_id`）；  
- OSS 转存路径模板：默认为 `{workspace}/{yyyy}/{mm}/{model}/{id}.{ext}`，其中 `{workspace}` 为当前业务空间 ID；  
- 平台存储配额：默认 5 GB 免费额度，超限部分按 0.15 元/GB/月计费（计费逻辑详见 [原文标题](../../raw/model-user-guide/asset-center-page/asset-center.md) 的“平台存储与计费”章节）；  
- 回收站保留期：30 天，期间资产仍占用平台存储容量。

> **注意**：OSS 转存**不支持已开启版本控制的 Bucket**，否则转存失败。该限制在原始文档“配置 OSS 转存”章节有明确警示，开发者接入前务必校验 Bucket 配置。

## 使用方式

1. **开通与访问**：首次使用需访问 [资产中心](https://bailian.console.aliyun.com/cn-beijing/model/asset-center) 并点击“立即开通”；  
2. **筛选资产**：支持按类型（图片/视频）、模型、生成日期范围、提示词关键词筛选；  
3. **OSS 绑定**：点击右上角“绑定 OSS”，依次完成 SLR 授权（`AliyunServiceRoleForBailianAssetForward`）、Bucket 选择与路径配置、转存范围设置（全部/指定天数前）及是否释放平台副本；  
4. **API 复用**：调用模型 API 时，在对应输入字段（如 `image` 或 `video`）中传入 `{"asset_id": "xxx"}`，无需提供 `image_url` 或 `image_base64`；  
5. **权限控制**：通过 RAM 策略授权，`AliyunBailianAssetCenterReader` 适用于普通用户浏览与删除，`AliyunBailianAssetCenterAdmin` 额外允许配置 OSS 转存。

## 限制和注意事项

- OSS 转存为**全局配置**，不随业务空间切换而变更，但资产列表始终只显示当前业务空间下的数据；  
- 若 OSS 转存时选择“释放平台存储”，该资产将**不再出现在资产中心列表中**，仅存在于目标 OSS Bucket；  
- 删除操作进入回收站而非立即清除，回收站内资产 30 天后自动永久删除且不可恢复；  
- 已转存至 OSS 并释放平台副本的资产，**不计入平台存储用量**，也不产生百炼侧存储费用；  
- 所有资产元信息（如提示词、模型名、生成时间）仅在资产详情弹窗中展示，不支持导出或批量查询 API。

## 来源文档

- [资产中心](../../raw/model-user-guide/asset-center-page/asset-center.md)


