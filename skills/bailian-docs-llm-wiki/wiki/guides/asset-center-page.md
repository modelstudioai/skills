# asset center page

资产中心是百炼平台提供的生成资产管理入口，用于集中管理模型生成的图片和视频资产。开发者可通过控制台进行筛选、收藏、删除等操作，也可配置 OSS 转存将资产持久化到自有存储。每个资产拥有唯一的 `asset_id`，可在后续 API 调用中直接引用，无需传入 URL 或 Base64 编码。

## 支持的模型与功能

根据 [资产中心](../../raw/model-user-guide/asset-center-page/asset-center.md) 文档，当前支持以下模型的生成资产管理：

**图片模型：**
- qwen-image-3.0-pro、qwen-image-3.0
- qwen-image-2.0-pro（含日期版本）、qwen-image-2.0（含日期版本）
- z-image-turbo
- wan2.7-image-pro、wan2.7-image

**视频模型：**
- wan3.0-video、wan3.0-video-prime
- happyhorse1.1-t2v、happyhorse1.1-i2v、happyhorse1.1-r2v
- wan2.7-r2v、wan2.7-i2v、wan2.7-t2v

> **注意**：暂不支持音频资产管理。

核心功能包括：按类型/模型/时间/提示词筛选、收藏、批量删除（含回收站机制）、查看资产详情（提示词、生成参数等）、OSS 自动转存。

## 关键参数

### asset_id 引用

在调用生图或生视频 API 时，可通过 `asset_id` 字段直接引用已有资产作为输入：

| 场景 | 输入方式 | 说明 |
|------|----------|------|
| 生图模型（参考图、控制图等） | `asset_id` / `image_url` / `image_base64` | 三选一 |
| 生视频模型（首帧图、参考视频等） | `asset_id` / URL / Base64 | 三选一 |

`asset_id` 可在资产详情弹窗右侧获取。

### OSS 转存路径模板

默认路径模板为：

```
{workspace}/{yyyy}/{mm}/{model}/{id}.{ext}
```

其中 `{workspace}` 为业务空间标识。

### 平台存储额度

- 每账号默认 **5 GB** 免费额度（当前限时免费）。
- 超出部分正式商用后按 **0.15 元/GB/月** 计费。
- 回收站内资产保留期内仍占用容量，30 天后自动清理。

## 使用方式

### 开通与访问

首次使用需前往 [资产中心控制台](https://bailian.console.aliyun.com/cn-beijing/model/asset-center) 点击「立即开通」。详细流程参见 [资产中心](../../raw/model-user-guide/asset-center-page/asset-center.md)。

### 配置 OSS 转存

1. **授权 SLR**：一键授权服务关联角色 `AliyunServiceRoleForBailianAssetForward`，无需 AccessKey。
2. **选择 Bucket 与路径**：指定目标地域、Bucket、目录及路径模板。
3. **设置转存范围**：全部资产或仅 N 天前的资产；选择是否释放平台存储副本。

绑定后可在「OSS 转存配置」中查看状态、日志，编辑或解绑。失败任务系统自动重试。

### RAM 权限策略

| 策略名称 | 权限范围 | 适用角色 |
|----------|----------|----------|
| `AliyunBailianAssetCenterReader` | 浏览列表、查看详情、删除资产 | 普通用户 |
| `AliyunBailianAssetCenterAdmin` | Reader 全部权限 + OSS 转存配置 | 资产管理员 |

## 限制和注意事项

- **OSS Bucket 版本控制不兼容**：已开启版本控制的 Bucket 无法用于转存，会导致失败。务必使用未开启版本控制的 Bucket。
- **业务空间隔离**：资产按业务空间隔离展示，切换空间后资产列表会变化；但 OSS 转存配置是全局的，不随空间切换而改变。
- **释放副本不可逆**：若转存时选择「释放平台存储」，资产将不再显示在资产中心，仅存在于 OSS。
- **回收站保留期**：删除的资产进入回收站保留 30 天，届满后永久清除且无法恢复。
- **数据备份建议**：因欠费、服务终止或保留期届满导致的数据丢失，平台不可恢复。建议及时将重要资产转存至自有 OSS 或本地备份。

> **注意**：根据 [资产中心](../../raw/model-user-guide/asset-center-page/asset-center.md) 说明，平台存储当前限时免费，正式商用后的计费规则可能调整，请关注官方公告。

## 来源文档

- [资产中心](../../raw/model-user-guide/asset-center-page/asset-center.md) · [官网](https://help.aliyun.com/zh/model-studio/asset-center)


