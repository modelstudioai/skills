# asset center page

资产中心是阿里云百炼平台提供的生成资产管理入口，支持对模型生成的图片和视频进行统一存储、筛选、收藏及删除管理。该功能已面向所有用户全量开放，并提供独立的平台存储空间以及配置 OSS 自动转存的能力，以解决临时 URL 失效和长期存储成本问题。

## 支持的模型与资产类型

目前资产中心仅支持**图片**和**视频**两类资产的统一管理，暂不支持音频资产 [资产中心](../../raw/model-user-guide/asset-center-page/asset-center.md)。

*   **图片模型**：包括 `qwen-image-3.0-pro`、`qwen-image-2.0` 系列、`z-image-turbo`、`wan2.7-image` 等。
*   **视频模型**：包括 `wan3.0-video` 系列、`happyhorse1.1` 系列、`wan2.7` 系列（t2v/i2v/r2v）等。

> **注意**：文档中列出的部分模型版本号（如 `qwen-image-2.0-pro-2026-06-22`）包含未来日期，请开发者在实际调用时确认当前线上可用的最新稳定版本。

## 核心功能与管理方式

### 查看与筛选
进入资产中心后，页面顶部展示当前业务空间下的资产统计信息（总数、图片/视频数量、已用容量）。支持通过以下维度筛选资产：
*   **类型**：全部、图片或视频。
*   **模型**：按生成时使用的具体模型筛选。
*   **时间**：按生成日期范围筛选。
*   **关键词**：搜索提示词或文件名。

### 资产操作
*   **收藏**：点击卡片右上角星形图标可收藏，支持“只看收藏”视图。
*   **删除与回收站**：删除后的资产进入回收站，默认保留 **30 天**。在保留期内可恢复，逾期将永久清除且不可恢复 [资产中心](../../raw/model-user-guide/asset-center-page/asset-center.md)。
*   **查看详情**：点击卡片可查看提示词、生成参数、模型名称及唯一的 `asset_id`。

### API 集成使用
每个资产拥有唯一的 `asset_id`，可在后续 API 调用中直接引用，无需再次上传 Base64 或 URL：
*   **生图模型**：参考图、控制图等输入参数支持传入 `asset_id`。
*   **生视频模型**：首帧图、参考视频等输入参数支持传入 `asset_id`。

## OSS 转存配置

为避免平台存储超限并降低长期存储成本，建议配置 OSS 转存。

1.  **授权**：一键授权服务关联角色 `AliyunServiceRoleForBailianAssetForward`。
2.  **路径设置**：选择目标 Bucket 和目录，默认路径模板为 `{workspace}/{yyyy}/{mm}/{model}/{id}.{ext}`。
3.  **策略选择**：可选择转存全部资产或 N 天前的资产，并决定是否**释放平台存储副本**。
    *   若选择释放副本，资产将不再显示在资产中心，直接同步至 OSS。
    *   若未选择释放，资产同时存在于平台存储和 OSS。

> **注意**：OSS 转存暂不支持已开启**版本控制**的 Bucket。此外，OSS 转存配置为全局设置，不随业务空间切换而变化 [资产中心](../../raw/model-user-guide/asset-center-page/asset-center.md)。

## 存储配额与计费

*   **免费额度**：每个账号默认享有 **5 GB** 免费平台存储额度。目前平台存储限时免费。
*   **超额计费**：正式商用后，超出部分按 **0.15 元/GB/月** 计费。
*   **回收站占用**：删除至回收站的资产在 30 天保留期内仍占用平台存储容量。
*   **OSS 优势**：由于百炼平台存储单价略高于阿里云 OSS 标准存储单价，建议将长期保存的重要资产转存至自有 OSS Bucket 以降低成本。

## 权限说明

百炼资产中心通过 RAM 权限策略控制访问：

| 权限策略 | 适用场景 | 主要权限 |
| :--- | :--- | :--- |
| `AliyunBailianAssetCenterReader` | 普通用户 | 浏览列表、查看详情、删除资产 |
| `AliyunBailianAssetCenterAdmin` | 资产管理员 | 包含 Reader 权限，额外支持 OSS 转存配置 |

## 来源文档

- [资产中心](../../raw/model-user-guide/asset-center-page.md) · [官网](https://help.aliyun.com/zh/model-studio/asset-center-page)
- [资产中心](../../raw/model-user-guide/asset-center-page/asset-center.md) · [官网](https://help.aliyun.com/zh/model-studio/asset-center)


