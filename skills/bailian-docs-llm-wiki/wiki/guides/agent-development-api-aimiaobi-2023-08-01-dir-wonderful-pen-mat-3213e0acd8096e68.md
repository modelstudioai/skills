# agent development api aimiaobi 2023 08 01 dir wonderful pen mat 3213e0acd8096e68

本文档介绍百炼平台“妙笔”产品中素材库自定义文本模块的 API 接口，涵盖文本的增删改查及文档提取功能。开发者可通过这些接口管理业务空间内的自定义素材，支持对文本标题、内容进行维护，并从外部链接中提取结构化文档信息。所有接口均基于 `AiMiaoBi/2023-08-01` 版本，需配合有效的 `AgentKey` 进行调用。

## 核心功能与接口概览

该模块主要提供以下六类操作能力，具体接口定义可参考 [妙笔-素材库-自定义文本](../../raw/_short/api-aimiaobi-2023-08-01-dir-wonderful-pen-materi-e051ab36110d3617.md)：

| 接口名称 | 功能描述 | 访问级别 | RAM Action |
| :--- | :--- | :--- | :--- |
| **SaveCustomText** | 保存新的自定义文本 | create | `aimiaobi:SaveCustomText` |
| **UpdateCustomText** | 更新已有自定义文本 | update | `aimiaobi:UpdateCustomText` |
| **GetCustomText** | 获取指定 ID 的自定义文本详情 | get | `aimiaobi:GetCustomText` |
| **ListCustomText** | 获取自定义文本列表 | list | `aimiaobi:ListCustomText` |
| **DeleteCustomText** | 删除指定 ID 的自定义文本 | delete | `aimiaobi:DeleteCustomText` |
| **DocumentExtraction** | 从 URL 链接提取文档内容 | get | `aimiaobi:DocumentExtraction` |

## 关键参数说明

### 通用必填参数
所有接口均需传入 `AgentKey`，这是业务空间的唯一标识。若未正确配置或权限不足，请求将失败。

### 各接口特有参数

#### 1. 保存与更新 (Save/Update)
*   **SaveCustomText**: 用于新建文本。
    *   `Title` (string, 可选): 文本标题。
    *   `Content` (string, 可选): 文本内容。
    *   返回数据 `Data` 为新生成的主键 ID (`long`)。
*   **UpdateCustomText**: 用于修改现有文本。
    *   `Id` (long, **必填**): 待更新文本的主键 ID。
    *   `Title` / `Content`: 可选，仅传入需要修改的字段。
    *   返回数据 `Data` 为更新后的主键 ID (`long`)。

> **注意**：在 [UpdateCustomText - 更新自定义文本](../../raw/_short/api-aimiaobi-2023-08-01-updatecustomtext-8c266521c9515813.md) 中，`Id` 是必填项，而 `SaveCustomText` 不需要 `Id`。请确保在调用更新接口前已通过查询接口获取正确的 `Id`。

#### 2. 查询与删除 (Get/List/Delete)
*   **GetCustomText**: 根据 ID 获取单条记录。
    *   `Id` (long, **必填**): 主键 ID。
    *   返回包含 `Content`, `Title`, `CreateTime`, `UpdateTime` 等完整信息的对象。
*   **ListCustomText**: 获取当前 AgentKey 下的所有文本列表。
    *   无额外必填参数（除 `AgentKey`）。
    *   返回 `Data` 为数组，每个元素结构与 Get 接口类似。
*   **DeleteCustomText**: 删除指定文本。
    *   `Id` (long, **必填**): 主键 ID。
    *   返回 `Data` 为布尔值，表示是否删除成功。

#### 3. 文档提取 (DocumentExtraction)
此接口用于从外部网页或文档链接中提取结构化内容，适用于构建知识库素材。
*   **Urls** (array, **必填**): 待提取的链接列表。
    *   每个 URL 长度不能超过 2048 字符。
*   **返回结构**：
    *   `Author`: 作者
    *   `Content`: 正文内容
    *   `DocId`: 自定义唯一 ID
    *   `PubTime`: 发布时间
    *   `Summary`: 文章摘要
    *   `Title`: 标题
    *   `Url`: 原始链接

详细参数定义请参考 [DocumentExtraction - 文档提取](../../raw/_short/api-aimiaobi-2023-08-01-documentextraction-aa864d298372391a.md)。

## 使用方式与调试

1.  **OpenAPI Explorer 调试**：
    所有接口均支持在阿里云 OpenAPI Explorer 中直接运行。这有助于免去手动计算签名的复杂性，并可自动生成 SDK 代码示例。例如，[GetCustomText - 获取自定义文本](../../raw/_short/api-aimiaobi-2023-08-01-getcustomtext-8157bfb9335a59f8.md) 提供了在线调试入口。

2.  **RAM 权限配置**：
    调用前需确保 RAM 用户或角色拥有对应的 `Action` 权限。所有接口的资源类型均为 `*全部资源`，无需针对特定资源 ID 授权。

3.  **响应处理**：
    标准响应结构包含 `Success` (boolean), `Code` (string), `Message` (string), `RequestId` (string) 和 `Data` (object/array/long/boolean)。建议始终检查 `Success` 字段以判断业务逻辑是否执行成功。

## 限制与注意事项

*   **URL 长度限制**：在使用 `DocumentExtraction` 时，单个 URL 字符串长度不得超过 2048 字符。
*   **ID 一致性**：`Get`, `Update`, `Delete` 操作依赖 `Id` 字段。由于 `Save` 返回的是新创建的 `Id`，请在后续操作中妥善存储该 ID。
*   **错误码查询**：如遇非预期错误，请访问阿里云 API 错误中心查看 `AiMiaoBi/2023-08-01` 版本的详细错误码定义。
*   **CommodityCode**：部分接口支持可选参数 `CommodityCode`，通常用于区分不同的商品实例或计费模式，一般场景下可不传。

## 来源文档

- [妙笔-素材库-自定义文本](../../raw/_short/api-aimiaobi-2023-08-01-dir-wonderful-pen-materi-e051ab36110d3617.md) · [官网](https://help.aliyun.com/zh/model-studio/api-aimiaobi-2023-08-01-dir-wonderful-pen-material-library-custom-text)
- [GetCustomText - 获取自定义文本](../../raw/_short/api-aimiaobi-2023-08-01-getcustomtext-8157bfb9335a59f8.md) · [官网](https://help.aliyun.com/zh/model-studio/api-aimiaobi-2023-08-01-getcustomtext)
- [UpdateCustomText - 更新自定义文本](../../raw/_short/api-aimiaobi-2023-08-01-updatecustomtext-8c266521c9515813.md) · [官网](https://help.aliyun.com/zh/model-studio/api-aimiaobi-2023-08-01-updatecustomtext)
- [ListCustomText - 获取自定义文本列表](../../raw/_short/api-aimiaobi-2023-08-01-listcustomtext-b5954f5a136d9fb9.md) · [官网](https://help.aliyun.com/zh/model-studio/api-aimiaobi-2023-08-01-listcustomtext)
- [DeleteCustomText - 删除自定义文本](../../raw/_short/api-aimiaobi-2023-08-01-deletecustomtext-49ecdbe276c7d043.md) · [官网](https://help.aliyun.com/zh/model-studio/api-aimiaobi-2023-08-01-deletecustomtext)
- [SaveCustomText - 保存自定义文本](../../raw/_short/api-aimiaobi-2023-08-01-savecustomtext-3e5e75cf554b196d.md) · [官网](https://help.aliyun.com/zh/model-studio/api-aimiaobi-2023-08-01-savecustomtext)
- [DocumentExtraction - 文档提取](../../raw/_short/api-aimiaobi-2023-08-01-documentextraction-aa864d298372391a.md) · [官网](https://help.aliyun.com/zh/model-studio/api-aimiaobi-2023-08-01-documentextraction)


