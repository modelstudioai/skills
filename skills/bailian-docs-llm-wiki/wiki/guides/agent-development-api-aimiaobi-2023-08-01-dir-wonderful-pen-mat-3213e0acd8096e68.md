# agent development api aimiaobi 2023 08 01 dir wonderful pen mat 3213e0acd8096e68

本文档介绍百炼平台“妙笔”产品中素材库自定义文本模块的 API 接口，涵盖文本的增删改查及文档提取功能。开发者可通过这些接口管理业务空间内的自定义素材，支持对标题、内容进行维护，并从外部链接提取结构化文档信息。所有接口均基于 `AiMiaoBi/2023-08-01` 版本，需配合有效的 `AgentKey` 进行调用。

## 核心功能与接口概览

该模块主要提供以下六个核心接口，用于实现自定义文本的全生命周期管理及内容获取：

| 接口名称 | 功能描述 | 访问级别 | RAM Action |
| :--- | :--- | :--- | :--- |
| **SaveCustomText** | 保存新的自定义文本 | create | `aimiaobi:SaveCustomText` |
| **UpdateCustomText** | 更新已有的自定义文本 | update | `aimiaobi:UpdateCustomText` |
| **GetCustomText** | 根据 ID 获取单条文本详情 | get | `aimiaobi:GetCustomText` |
| **ListCustomText** | 获取自定义文本列表 | list | `aimiaobi:ListCustomText` |
| **DeleteCustomText** | 删除指定的自定义文本 | delete | `aimiaobi:DeleteCustomText` |
| **DocumentExtraction** | 从 URL 提取文档内容 | get | `aimiaobi:DocumentExtraction` |

详细接口定义可参考 [妙笔-素材库-自定义文本](../../raw/_short/api-aimiaobi-2023-08-01-dir-wonderful-pen-materi-e051ab36110d3617.md)。

## 关键参数说明

### 通用必填参数
所有接口均需传入 `AgentKey`，这是业务空间的唯一标识。若未正确配置或权限不足，将导致调用失败。

### 各接口特有参数

#### 1. 保存与更新 (Save/Update)
*   **SaveCustomText**: 无需传入 `Id`，系统自动生成。可选参数包括 `Title`（标题）、`Content`（内容）和 `CommodityCode`（商品 code）。
*   **UpdateCustomText**: 必须传入 `Id`（主键 ID）以定位待更新记录。同样支持修改 `Title` 和 `Content`。具体参数结构见 [UpdateCustomText - 更新自定义文本](../../raw/_short/api-aimiaobi-2023-08-01-updatecustomtext-8c266521c9515813.md)。

#### 2. 查询与列表 (Get/List)
*   **GetCustomText**: 通过 `Id` 精确获取单条数据，返回包含创建时间、修改人等元数据的完整对象。
*   **ListCustomText**: 当前文档中未显示分页参数（如 PageNumber, PageSize），仅支持通过 `AgentKey` 和可选的 `CommodityCode` 过滤。建议在实际开发中确认是否支持隐式分页或全量拉取限制。

#### 3. 文档提取 (DocumentExtraction)
*   **Urls**: 必填数组类型，包含待提取的 URL 列表。
*   **URL 限制**: 单个 URL 长度不能超过 2048 字符。
*   **返回结构**: 提取成功后，返回包含 `Author`、`Content`、`Summary`、`PubTime` 等字段的文档对象数组。详见 [DocumentExtraction - 文档提取](../../raw/_short/api-aimiaobi-2023-08-01-documentextraction-aa864d298372391a.md)。

## 使用方式与调试

开发者可直接在阿里云 OpenAPI Explorer 中在线调试上述接口，系统将自动处理签名计算并生成 SDK 代码示例。

*   **调试入口**: 每个接口文档页均提供了指向 `api.aliyun.com` 的调试链接。
*   **SDK 集成**: 建议使用官方提供的 Java、Python 或 Go SDK 进行集成，避免手动构造 HTTP 请求带来的签名错误。

## 注意事项与限制

> **注意**：关于 `ListCustomText` 接口的分页机制，原始文档 [ListCustomText - 获取自定义文本列表](../../raw/_short/api-aimiaobi-2023-08-01-listcustomtext-b5954f5a136d9fb9.md) 中未明确列出分页参数。如果业务空间内素材数量较大，直接调用可能面临响应超时或数据截断风险，建议在测试环境中验证实际行为或查阅最新版的 API 变更日志。

*   **权限控制**: 所有操作均需在 RAM 策略中授予对应的 `aimiaobi:*` 权限点。例如，执行删除操作需具备 `aimiaobi:DeleteCustomText` 权限。
*   **错误处理**: 接口统一返回 `PlainResult` 结构，包含 `Success`（布尔值）、`Code`（状态码）、`Message`（错误说明）和 `RequestId`。务必检查 `Success` 字段而非仅依赖 HTTP 状态码来判断业务逻辑是否成功。
*   **数据一致性**: `UpdateCustomText` 和 `DeleteCustomText` 操作不可逆，建议在调用前通过 `GetCustomText` 确认目标 ID 的存在性及内容准确性。

## 来源文档

- [妙笔-素材库-自定义文本](../../raw/_short/api-aimiaobi-2023-08-01-dir-wonderful-pen-materi-e051ab36110d3617.md) · [官网](https://help.aliyun.com/zh/model-studio/api-aimiaobi-2023-08-01-dir-wonderful-pen-material-library-custom-text)
- [UpdateCustomText - 更新自定义文本](../../raw/_short/api-aimiaobi-2023-08-01-updatecustomtext-8c266521c9515813.md) · [官网](https://help.aliyun.com/zh/model-studio/api-aimiaobi-2023-08-01-updatecustomtext)
- [GetCustomText - 获取自定义文本](../../raw/_short/api-aimiaobi-2023-08-01-getcustomtext-8157bfb9335a59f8.md) · [官网](https://help.aliyun.com/zh/model-studio/api-aimiaobi-2023-08-01-getcustomtext)
- [DeleteCustomText - 删除自定义文本](../../raw/_short/api-aimiaobi-2023-08-01-deletecustomtext-49ecdbe276c7d043.md) · [官网](https://help.aliyun.com/zh/model-studio/api-aimiaobi-2023-08-01-deletecustomtext)
- [SaveCustomText - 保存自定义文本](../../raw/_short/api-aimiaobi-2023-08-01-savecustomtext-3e5e75cf554b196d.md) · [官网](https://help.aliyun.com/zh/model-studio/api-aimiaobi-2023-08-01-savecustomtext)
- [DocumentExtraction - 文档提取](../../raw/_short/api-aimiaobi-2023-08-01-documentextraction-aa864d298372391a.md) · [官网](https://help.aliyun.com/zh/model-studio/api-aimiaobi-2023-08-01-documentextraction)
- [ListCustomText - 获取自定义文本列表](../../raw/_short/api-aimiaobi-2023-08-01-listcustomtext-b5954f5a136d9fb9.md) · [官网](https://help.aliyun.com/zh/model-studio/api-aimiaobi-2023-08-01-listcustomtext)


