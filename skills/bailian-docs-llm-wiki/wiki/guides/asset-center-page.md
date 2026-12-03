# asset center page

资产中心是百炼平台提供的统一资产管理界面，用于持久化保存、筛选和操作模型生成的图片与视频资产。它解耦了临时访问 URL 的生命周期限制，支持通过资产 ID（`asset_id`）在 API 中直接复用已有资产，并提供 OSS 转存、收藏、回收站等核心管理能力。所有功能均按业务空间隔离，OSS 配置除外 [原文标题](../../raw/model-user-guide/asset-center-page/asset-center.md)。

## 支持的模型/功能

- **图片生成模型**：`qwen-image-3.0-pro`、`qwen-image-3.0`、`qwen-image-2.0-pro-2026-06-22`、`qwen-image-2.0-pro-2026-04-22`、`qwen-image-2.0-pro`、`qwen-image-2.0`、`qwen-image-2.0-2026-03-03`、`z-image-turbo`、`wan2.7-image-pro`、`wan2.7-image`  
- **视频生成模型**：`wan3.0-video`、`wan3.0-video-prime`、`happyhorse1.1-t2v`、`happyhorse1.1-i2v`、`happyhorse1.1-r2v`、`wan2.7-r2v`、`wan2.7-i2v`、`wan2.7-t2v`  

> **注意**：当前仅支持图片与视频资产，**不支持音频资产**；且所有模型必须已开通并成功返回带 `asset_id` 的响应，才可被资产中心收录 [原文标题](../../raw/model-user-guide/asset-center-page/asset-center.md)。

## 关键参数

| 参数 | 类型 | 说明 |
|------|------|------|
| `asset_id` | string | 资产唯一标识，可在资产详情弹窗中获取，用于 API 输入复用（替代 `image_url` / `image_base64` 或视频 URL） |
| `{workspace}` | string | 路径模板变量，取值为当前业务空间 ID，影响 OSS 转存路径结构 |
| `{yyyy}/{mm}/{model}/{id}.{ext}` | string | 默认 OSS 路径模板，其中 `{model}` 为模型名（如 `qwen-image-3.0-pro`），`{ext}` 为文件扩展名（如 `png`, `mp4`） |

OSS 转存配置中的「是否释放平台存储」为关键开关：若启用，资产将**不再显示于资产中心列表**，且不计入平台存储用量 [原文标题](../../raw/model-user-guide/asset-center-page/asset-center.md)。

## 使用方式

1. **开通与访问**：首次使用需访问 [资产中心](https://bailian.console.aliyun.com/cn-beijing/model/asset-center) 并点击**立即开通**；
2. **筛选与查看**：支持按类型（图片/视频）、模型、日期范围、提示词关键词筛选；顶部实时显示资产总数、分类统计及平台存储用量；
3. **OSS 绑定**：
   - 授权服务关联角色 `AliyunServiceRoleForBailianAssetForward`（SLR）；
   - 选择**未开启版本控制**的 OSS Bucket（否则转存失败）；
   - 设置转存范围（全部 or N 天前）及是否释放平台存储副本；
4. **API 复用**：调用生图/生视频 API 时，在对应输入字段（如 `control_image`、`reference_video`）中传入 `"asset_id": "xxx"`，无需再传 URL 或 Base64。

## 限制和注意事项

- **存储限制**：每个账号默认享有 **5 GB 免费平台存储额度**；超出部分按 **0.15 元/GB/月** 计费；回收站中资产在 30 天保留期内**仍占用配额并计费**；
- **OSS 约束**：不支持已开启版本控制的 Bucket；转存后资产归属用户自有 OSS，相关安全、费用及协议责任由用户承担；
- **权限隔离**：资产列表按业务空间展示，但 OSS 配置为全局生效，切换业务空间不影响已绑定配置；
- **数据持久性**：平台存储为临时托管，**强烈建议重要资产及时转存至 OSS 或本地备份**；因欠费、服务终止或回收站超期导致的数据丢失不可恢复 [原文标题](../../raw/model-user-guide/asset-center-page/asset-center.md)。

## 来源文档

- [资产中心](../../raw/model-user-guide/asset-center-page/asset-center.md)


