# asset center page

资产中心是阿里云百炼平台提供的生成资产管理入口，支持对模型生成的图片和视频进行统一存储、筛选、收藏及删除管理。通过配置 OSS 转存功能，用户可将资产持久化保存至自有 Bucket，并支持在 API 调用中直接引用资产 ID 作为输入参数。

## 核心功能与支持范围

资产中心目前主要支持**图片**和**视频**两类资产的托管与管理，暂不支持音频资产 [资产中心](../../raw/model-user-guide/asset-center-page/asset-center.md)。

### 支持的模型
*   **图片生成模型**：包括 `qwen-image-3.0-pro`、`qwen-image-2.0-pro`、`wan2.7-image-pro`、`z-image-turbo` 等主流图像生成模型。
*   **视频生成模型**：涵盖 `wan3.0-video`、`happyhorse1.1` 系列（t2v/i2v/r2v）以及 `wan2.7` 系列视频模型。

### 关键操作
开发者可在控制台执行以下操作：
1.  **筛选与搜索**：按类型、模型、日期范围或提示词关键词检索资产。
2.  **生命周期管理**：支持收藏、批量删除。删除后的资产进入回收站，默认保留 **30 天**，期满自动永久清除 [资产中心](../../raw/model-user-guide/asset-center-page/asset-center.md)。
3.  **详情查看**：点击资产卡片可查看完整的生成参数、提示词及唯一的 `asset_id`。

## 使用方式：API 集成

在调用生图或生视频 API 时，无需传入 URL 或 Base64 编码，可直接使用资产中心生成的 `asset_id` 引用已有素材：

*   **生图场景**：参考图、控制图等输入参数支持 `asset_id` 字段，与 `image_url` / `image_base64` 互斥（三选一）。
*   **生视频场景**：首帧图、参考视频等输入参数支持 `asset_id` 字段，与 URL / Base64 互斥（二选一）。

> **注意**：获取 `asset_id` 需先在控制台开通资产中心服务，并确保目标资产已保存在平台存储或已同步至 OSS。

## 存储策略与计费

资产中心提供独立的“平台存储”空间，当前处于限时免费阶段。正式商用后遵循以下规则 [资产中心](../../raw/model-user-guide/asset-center-page/asset-center.md)：

| 项目 | 说明 |
| :--- | :--- |
| **免费额度** | 每个账号默认享有 **5 GB** 免费存储空间。 |
| **超额计费** | 超出部分按 **0.15 元/GB/月** 计费，随百炼用量一同结算。 |
| **OSS 转存** | 建议将长期保存的资产转存至自有 OSS Bucket 以降低成本。若选择“释放平台存储”，资产不再占用百炼配额且不计费。 |
| **回收站占用** | 删除至回收站的资产在 30 天保留期内仍占用平台存储容量。 |

### OSS 转存配置要点
1.  **授权机制**：通过一键授权服务关联角色 `AliyunServiceRoleForBailianAssetForward` 完成，无需手动配置 AccessKey。
2.  **路径模板**：默认格式为 `{workspace}/{yyyy}/{mm}/{model}/{id}.{ext}`。
3.  **限制条件**：**不支持**已开启版本控制的 OSS Bucket。若使用此类 Bucket，转存任务将失败 [资产中心](../../raw/model-user-guide/asset-center-page/asset-center.md)。
4.  **全局设置**：OSS 绑定配置为全局生效，不随业务空间切换而变化。

## 权限管理

百炼通过 RAM 策略控制子账号访问权限，主要包含两种预设策略：

*   **AliyunBailianAssetCenterReader**：允许浏览列表、查看详情及删除资产，适用于普通开发人员。
*   **AliyunBailianAssetCenterAdmin**：包含 Reader 所有权限，并额外授予 OSS 转存配置权限，适用于资产管理员。

## 来源文档

- [资产中心](../../raw/model-user-guide/asset-center-page/asset-center.md) · [官网](https://help.aliyun.com/zh/model-studio/asset-center)
- [资产中心](../../raw/model-user-guide/asset-center-page.md) · [官网](https://help.aliyun.com/zh/model-studio/asset-center-page)


