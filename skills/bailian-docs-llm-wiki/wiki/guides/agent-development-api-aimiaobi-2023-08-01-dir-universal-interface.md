# agent development api aimiaobi 2023 08 01 dir universal interface

AI妙笔（AiMiaoBi）通用接口模块提供了基础的服务管理能力，涵盖授权令牌获取、历史对话查询、版本状态检查及全局配置检索。该模块是开发者集成 AI 妙笔应用的核心入口，确保业务空间的安全访问与功能配置的动态加载。

## 核心功能与接口概览

通用接口目录包含四个主要 API，分别用于处理身份验证、数据回溯、资源计量和配置同步。所有接口均基于 `AgentKey`（业务空间唯一标识）进行隔离，并支持通过 OpenAPI Explorer 直接调试 [通用接口](../../raw/_short/api-aimiaobi-2023-08-01-dir-universal-interface-f6fd23bd275739cc.md)。

### 1. CreateToken - 获取授权 Token
用于创建在线推理 API 的临时访问凭证。这是调用后续推理接口的前置步骤。
*   **关键参数**：`AgentKey`（必填）。
*   **返回内容**：包含 `Token` 字符串和 `ExpiredTime`（有效期时间戳）。
*   **权限要求**：RAM 用户需具备 `aimiaobi:CreateToken` 操作权限。

### 2. ListDialogues - 生成历史列表
查询在线推理场景下的历史对话记录，支持按时间范围和类型筛选。
*   **关键参数**：
    *   `AgentKey`（必填）。
    *   `DialogueType`：可选，1 表示创作，2 表示智搜（默认）。
    *   `TaskId`：可选，相同 TaskId 表示同一组对话。
    *   `StartTime` / `EndTime`：可选，格式为 `yyyy-MM-dd HH:mm:ss`。
*   **分页机制**：通过 `Current`（页码）和 `Size`（每页条数，默认 10）控制返回结果数量。
*   **参考文档**：详细字段定义见 [ListDialogues - 生成历史列表](../../raw/_short/api-aimiaobi-2023-08-01-listdialogues-61cfb60e703e2024.md)。

### 3. ListVersions - 获取版本信息
查询当前账号购买的 AI 妙笔服务版本详情，包括试用额度、并发限制及服务有效期。
*   **关键参数**：`AgentKey`（必填）。
*   **返回内容**：
    *   `ProductType`：TRIAL（试用）、STANDARD（专业）、CUSTOMIZE（定制）。
    *   `Quota` / `UseQuota`：试用版限额及已使用次数。
    *   `ConcurrentCount`：允许的最大并发数。
    *   `VersionStatus`：0-有效，1-过期，2-不可用。
*   **注意**：此接口主要用于前端展示套餐状态或后端做配额校验。

### 4. GetProperties - 获取配置信息
拉取智能体的全局配置，包括模型列表、搜索源、UI 文案及万相图片风格等元数据。
*   **关键参数**：`AgentKey`（必填）。
*   **配置维度**：
    *   `IntelligentSearchConfig`：智搜相关的推荐文章、提示词模板及搜索源列表。
    *   `ModelInfos`：智能搜索支持的模型 ID 与名称（如 `quanmiao-max`）。
    *   `WanxiangImageStyleConfig`：图像生成的风格选项及尺寸比例。
    *   `UserInfo`：当前租户、用户及 Agent ID 信息。
*   **参考文档**：完整配置结构参见 [GetProperties - 获取配置信息](../../raw/_short/api-aimiaobi-2023-08-01-getproperties-227db200efb65951.md)。

## 关键参数说明

| 参数名 | 类型 | 描述 | 备注 |
| :--- | :--- | :--- | :--- |
| **AgentKey** | string | 业务空间唯一标识 | 所有通用接口必传，需在控制台获取 |
| **Token** | string | 访问授权码 | 由 `CreateToken` 生成，具有时效性 |
| **DialogueType** | integer | 对话类型 | 1: 创作, 2: 智搜 (默认) |
| **ProductType** | string | 版本类型 | TRIAL, STANDARD, CUSTOMIZE |

## 使用方式与最佳实践

1.  **初始化流程**：
    *   首先调用 `CreateToken` 获取临时 Token。
    *   调用 `GetProperties` 加载 UI 配置和可用模型列表，以便前端渲染。
    *   调用 `ListVersions` 检查账户剩余配额和服务状态，避免无效请求。

2.  **历史记录管理**：
    *   在需要展示“最近对话”时，调用 `ListDialogues`。建议根据业务场景指定 `DialogueType` 以过滤无关数据。
    *   利用 `TaskId` 关联多轮对话上下文，便于实现会话记忆功能。

3.  **SDK 集成**：
    *   推荐使用阿里云 SDK 或直接通过 HTTP 请求调用。所有接口均支持 RAM 鉴权，请确保子账号拥有对应的 `aimiaobi:*` 权限策略。

## 限制与注意事项

> **注意**：
> 1. **Token 时效性**：`CreateToken` 返回的 Token 具有固定的 `ExpiredTime`，请在过期前重新获取，不要硬编码 Token。
> 2. **数据一致性**：`ListVersions` 中的 `VersionStatus` 可能因计费系统延迟而与实时扣费状态存在微小差异，建议在关键业务逻辑中结合 `Quota` 剩余额度进行双重校验。
> 3. **配置缓存**：`GetProperties` 返回的配置项（如模型列表、搜索源）通常变化频率较低，建议在客户端或服务端进行适当缓存，以减少对 API 的频繁调用。
> 4. **错误处理**：所有接口返回结构中均包含 `Success` (boolean) 和 `Code` (string)。当 `Success` 为 false 时，请检查 `Message` 字段获取具体错误原因，常见错误码可查阅阿里云 API 错误中心。

## 来源文档

- [通用接口](../../raw/_short/api-aimiaobi-2023-08-01-dir-universal-interface-f6fd23bd275739cc.md) · [官网](https://help.aliyun.com/zh/model-studio/api-aimiaobi-2023-08-01-dir-universal-interface)
- [CreateToken - 获取授权token](../../raw/_short/api-aimiaobi-2023-08-01-createtoken-981cf209302c80d5.md) · [官网](https://help.aliyun.com/zh/model-studio/api-aimiaobi-2023-08-01-createtoken)
- [ListDialogues - 生成历史列表](../../raw/_short/api-aimiaobi-2023-08-01-listdialogues-61cfb60e703e2024.md) · [官网](https://help.aliyun.com/zh/model-studio/api-aimiaobi-2023-08-01-listdialogues)
- [ListVersions - 获取版本信息](../../raw/_short/api-aimiaobi-2023-08-01-listversions-e13aeb5fb9759776.md) · [官网](https://help.aliyun.com/zh/model-studio/api-aimiaobi-2023-08-01-listversions)
- [GetProperties - 获取配置信息](../../raw/_short/api-aimiaobi-2023-08-01-getproperties-227db200efb65951.md) · [官网](https://help.aliyun.com/zh/model-studio/api-aimiaobi-2023-08-01-getproperties)


