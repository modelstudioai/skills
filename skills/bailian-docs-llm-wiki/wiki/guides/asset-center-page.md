# asset center page

资产中心是百炼平台提供的生成资产（图片/视频）统一管理界面，用于持久化保存、筛选、收藏、删除及转存模型输出结果。它解耦了模型 API 返回的临时 URL 与长期资产存储，支持通过 `asset_id` 在后续 API 调用中直接复用已有资产。平台存储当前限时免费，但需注意容量限制与回收站生命周期。

## 支持的模型/功能

资产中心支持管理以下模型生成的**图片**和**视频**资产（暂不支持音频）：  
- **图片模型**：`qwen-image-3.0-pro`、`qwen-image-3.0`、`qwen-image-2.0-pro` 及多个带时间后缀的版本（如 `2026-06-22`）、`z-image-turbo`、`wan2.7-image-pro`、`wan2.7-image`；  
- **视频模型**：`wan3.0-video`、`wan3.0-video-prime`、`happyhorse1.1-t2v/i2v/r2v`、`wan2.7-r2v/i2v/t2v`。  

所有支持模型均已在 [原文标题](../../raw/model-user-guide/asset-center-page/asset-center.md) 中明确列出。该文档同时强调：OSS 转存暂不支持已开启版本控制的 Bucket，此限制在 [原文标题](../../raw/model-user-guide/asset-center-page/asset-center.md) 的“配置 OSS 转存”章节中有详细说明。

## 关键参数

- `asset_id`：每个资产的唯一标识符，可在资产详情弹窗中获取，用于 API 复用（如生图模型的 `reference_image.asset_id`、生视频模型的 `first_frame.asset_id`）；  
- `{workspace}/{yyyy}/{mm}/{model}/{id}.{ext}`：OSS 默认路径模板，其中 `{workspace}` 为当前业务空间标识；  
- 平台存储配额：默认 **5 GB 免费额度**，超量部分按 **0.15 元/GB/月** 计费；  
- 回收站保留期：**30 天**，期内可恢复，期满自动永久清除且不可恢复。

## 使用方式

1. **开通与访问**：首次使用需访问 [资产中心](https://bailian.console.aliyun.com/cn-beijing/model/asset-center) 并点击**立即开通**；  
2. **筛选与查看**：支持按类型（图片/视频）、模型、日期范围、提示词关键词筛选；顶部实时显示资产总数、分类数量及平台存储用量；  
3. **OSS 转存配置**：点击右上角**绑定 OSS**，依次完成 SLR 授权（`AliyunServiceRoleForBailianAssetForward`）、Bucket 与路径选择、转存范围（全部/指定天数前）及是否释放平台存储；  
4. **API 复用**：调用模型 API 时，在对应输入字段（如 `image_url` 所在对象）中传入 `"asset_id": "xxx"`，与 `image_url` / `image_base64` 三选一（图片）或二选一（视频）；  
5. **权限控制**：子账号需授予 `AliyunBailianAssetCenterReader`（只读+删除）或 `AliyunBailianAssetCenterAdmin`（含 OSS 配置）策略，详见 [原文标题](../../raw/model-user-guide/asset-center-page/asset-center.md) 的“权限说明”章节。

## 限制和注意事项

> **注意**：OSS 转存配置为**全局设置**，不随业务空间切换而变化；但资产列表仅展示当前业务空间下的资产——这一行为差异易引发误判，务必确认当前业务空间再操作。  
> **注意**：删除至回收站的资产在 30 天保留期内**仍占用平台存储容量并持续计费**，并非“释放即清零”。  
> **注意**：若在 OSS 转存配置中勾选“释放平台存储”，资产将**不再显示于资产中心列表**，且无法通过 `asset_id` 在 API 中引用（因平台副本已销毁），该逻辑与文档中“转存后仍可查看”的表述存在隐含矛盾，实际以运行时行为为准。建议关键资产始终保留平台副本或确保 OSS 访问链路稳定。

## 来源文档

- [资产中心](../../raw/model-user-guide/asset-center-page/asset-center.md)


