# agent development api aimiaobi 2023 08 01 dir universal interface

AI妙笔（AiMiaoBi）通用接口目录提供了基础的应用管理能力，涵盖授权令牌获取、历史对话查询、版本状态检查及全局配置检索。这些接口是构建智能体应用的前置依赖，开发者需通过 `AgentKey` 进行身份标识，以实现对业务空间内资源的安全访问与元数据管理。

## 核心功能与接口概览

该目录下的四个主要接口分别服务于不同的管理场景：

*   **CreateToken**：用于创建在线推理 API 的临时 Token，是调用后续推理接口的必要凭证。
*   **ListDialogues**：查询在线推理场景的历史记录，支持按时间范围和生成类型筛选。
*   **ListVersions**：获取用户当前购买的版本信息，包括并发数、实例数及服务有效期等配额详情。
*   **GetProperties**：拉取应用的完整配置信息，包括智能搜索源、模型列表、UI 配置及万相图片参数等。

详细接口定义可参考 [通用接口](../../raw/_short/api-aimiaobi-2023-08-01-dir-universal-interface-f6fd23bd275739cc.md)。

## 关键参数说明

所有接口均要求传入 `AgentKey` 作为必填参数，这是业务空间的唯一标识。不同接口还有特定的可选或必填参数：

| 接口名称 | 关键请求参数 | 描述 |
| :--- | :--- | :--- |
| **CreateToken** | `AgentKey` (String, 必填) | 业务空间唯一标识 |
| **ListDialogues** | `TaskId` (String, 选填) | 任务 ID，相同 TaskId 表示同一组对话<br>`DialogueType` (Integer, 选填) | 1: 创作; 2: 智搜 (默认)<br>`StartTime` / `EndTime` | 时间范围过滤 |
| **ListVersions** | `AgentKey` (String, 必填) | 业务空间唯一标识 |
| **GetProperties** | `AgentKey` (String, 必填) | 业务空间唯一标识 |

> **注意**：在 [ListDialogues - 生成历史列表](../../raw/_short/api-aimiaobi-2023-08-01-listdialogues-61cfb60e703e2024.md) 中，`DialogueType` 默认为 2（智搜），若需查询“创作”类历史，必须显式设置为 1。

## 使用方式与返回结构

### 1. 获取授权令牌 (CreateToken)
调用此接口后，系统将返回一个具有有效期的 `Token`。开发者需在后续调用推理接口时携带此 Token。
*   **返回关键字段**：`Data.Token` (访问授权码), `Data.ExpiredTime` (过期时间戳)。
*   **示例响应**：
    ```json
    {
      "Code": "successful",
      "Data": {
        "ExpiredTime": 1705388704855,
        "Token": "1813ceee-7fe5-41b4-87e5-982a4d18cca5"
      },
      "Success": true
    }
    ```

### 2. 查询配置信息 (GetProperties)
此接口返回的数据结构较为复杂，包含多个嵌套对象，主要用于前端初始化或后端逻辑判断。
*   **主要配置模块**：
    *   `IntelligentSearchConfig`：包含智搜推荐样本、搜索源列表 (`SearchSources`) 及妙搜配置 (`MiaosouConfig`)。
    *   `ModelInfos`：位于 `MiaosouConfig` 下，列出支持的模型（如 `quanmiao-max`）。
    *   `WanxiangImageSizeConfig` / `StyleConfig`：万相图片生成的尺寸和风格选项。
*   **参考文档**：[GetProperties - 获取配置信息](../../raw/_short/api-aimiaobi-2023-08-01-getproperties-227db200efb65951.md)

### 3. 查询版本与历史
*   **ListVersions**：返回 `ProductType` (TRIAL/STANDARD/CUSTOMIZE) 和 `VersionStatus` (0:有效, 1:过期, 2:不可用)，用于控制功能可用性。
*   **ListDialogues**：返回分页后的对话列表，每条记录包含 `User` (输入), `Bot` (输出), `CreateTime` 等信息。

## 限制与注意事项

1.  **权限控制**：所有接口均需 RAM 权限授权。例如，调用 `CreateToken` 需要 `aimiaobi:CreateToken` 权限，且资源类型为全部资源 (`*`)。
2.  **Token 时效性**：`CreateToken` 返回的 Token 有过期时间 (`ExpiredTime`)，开发者需实现自动刷新机制，避免推理请求失败。
3.  **数据一致性**：`GetProperties` 返回的配置可能随控制台操作实时变化，建议在应用启动时缓存，并设置合理的刷新策略。
4.  **错误处理**：所有接口均遵循统一的响应结构，通过 `Success` 字段判断业务是否成功，`Code` 和 `Message` 提供具体错误信息。常见错误码请查阅阿里云 OpenAPI 错误中心。

> **注意**：部分文档示例中的 `Code` 字段显示为 `"DataNotExists"` 但 `Success` 为 `true`，这通常出现在特定测试环境或空数据场景。在生产环境中，应严格依据 `Success` 布尔值判断请求结果，而非仅依赖 `Code` 字符串。

## 来源文档

- [通用接口](../../raw/_short/api-aimiaobi-2023-08-01-dir-universal-interface-f6fd23bd275739cc.md) · [官网](https://help.aliyun.com/zh/model-studio/api-aimiaobi-2023-08-01-dir-universal-interface)
- [CreateToken - 获取授权token](../../raw/_short/api-aimiaobi-2023-08-01-createtoken-981cf209302c80d5.md) · [官网](https://help.aliyun.com/zh/model-studio/api-aimiaobi-2023-08-01-createtoken)
- [ListDialogues - 生成历史列表](../../raw/_short/api-aimiaobi-2023-08-01-listdialogues-61cfb60e703e2024.md) · [官网](https://help.aliyun.com/zh/model-studio/api-aimiaobi-2023-08-01-listdialogues)
- [ListVersions - 获取版本信息](../../raw/_short/api-aimiaobi-2023-08-01-listversions-e13aeb5fb9759776.md) · [官网](https://help.aliyun.com/zh/model-studio/api-aimiaobi-2023-08-01-listversions)
- [GetProperties - 获取配置信息](../../raw/_short/api-aimiaobi-2023-08-01-getproperties-227db200efb65951.md) · [官网](https://help.aliyun.com/zh/model-studio/api-aimiaobi-2023-08-01-getproperties)


