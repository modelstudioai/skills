# agent development api aimiaobi 2023 08 01 dir system configurat ab6685b71a687461

本文档介绍百炼平台妙笔（AiMiaoBi）API 中关于系统配置的信源管理功能，主要包含保存和获取信源权重配置的两个核心接口。开发者可通过这些 API 对写作或搜索场景下的数据源进行精细化控制，包括启用状态、数量限制及生成技术选择等。

## 核心功能与接口

信源管理模块提供以下两个主要操作：

1.  **保存信源权重配置**：用于更新用户自定义的写作或通用搜索信源配置。
2.  **获取信源配置权重数据**：用于查询当前已生效的信源配置详情。

详细接口定义请参考 [系统配置-信源管理](../../raw/_short/api-aimiaobi-2023-08-01-dir-system-configuration-b1aa2f6d508067d9.md)。

## 关键参数说明

### 公共请求参数

所有信源管理接口均需携带以下基础参数：

*   **AgentKey** (string, 必填)：业务空间唯一标识。
*   **ProductCode** (string, 必填)：产品类型，可选值为 `miaobi`（妙笔）或 `miaosou`（妙搜）。

### SaveDataSourceOrderConfig 特有参数

调用 [SaveDataSourceOrderConfig - 保存信源权重配置](../../raw/_short/api-aimiaobi-2023-08-01-savedatasourceorderconfi-da7481b7bb79267c.md) 时，需通过 `UserConfigDataSourceList` 数组传递具体配置对象，每个对象包含：

*   **Code** (string, 必填)：信源代码，例如 `QuarkCommonNews`。
*   **Name** (string, 选填)：信源显示名称。
*   **Number** (integer, 必填)：该信源返回的结果数量。
*   **Type** (string, 必填)：信源类型，例如 `SystemSearch`。
*   **Enable** (boolean, 选填)：是否启用该信源。
*   **GenerateTechnology** (string, 选填)：仅当 `ProductCode=miaosou` 时有效，指定生成技术，可选值：
    *   `copilotPrecise`
    *   `copilotReference`

### GetDataSourceOrderConfig 特有参数

调用 [GetDataSourceOrderConfig - 获取信源配置权重数据](../../raw/_short/api-aimiaobi-2023-08-01-getdatasourceorderconfig-02dd0b2876015623.md) 时，除了公共参数外，若查询妙搜配置，可传入 `GenerateTechnology` 以区分不同技术栈下的配置。

## 使用方式与响应结构

### 保存配置示例

成功保存后，接口返回标准 `PlainResult` 结构，其中 `Data` 字段为布尔值 `true` 表示操作成功。

```json
{
  "Code": "successful",
  "Data": true,
  "HttpStatusCode": 200,
  "Message": "successful",
  "RequestId": "1813ceee-7fe5-41b4-87e5-982a4d18cca5",
  "Success": true
}
```

### 获取配置示例

获取配置接口返回 `Data` 对象，其中包含 `UserConfigDataSourceList` 数组和 `TotalDocSize`（最大文档总数）。

```json
{
  "Code": "successful",
  "Data": {
    "UserConfigDataSourceList": [
      {
        "Code": "QuarkCommonNews",
        "Name": "夸克通用搜索",
        "Number": 20,
        "Type": "SystemSearch",
        "Enable": true
      }
    ],
    "TotalDocSize": 1
  },
  "HttpStatusCode": 200,
  "Message": "successful",
  "RequestId": "428DCC0D-3C63-5306-BD1B-124396AB97BE",
  "Success": true
}
```

## 权限与安全

*   **RAM 授权**：
    *   保存操作需要权限点：`aimiaobi:SaveDataSourceOrderConfig`（访问级别：create）。
    *   获取操作需要权限点：`aimiaobi:GetDataSourceOrderConfig`（访问级别：get）。
    *   两者均支持资源级授权，但默认作用于全部资源 (`*`)。
*   **调试建议**：推荐使用阿里云 OpenAPI Explorer 直接运行接口，以避免手动计算签名带来的复杂性，并自动生成 SDK 代码示例。

> **注意**：在 `SaveDataSourceOrderConfig` 接口文档中，`UserConfigDataSourceList` 被描述为“用户数据源配置”，而在 `GetDataSourceOrderConfig` 返回结构中对应字段名为 `UserConfigDataSourceList`。请确保在构建请求体时，嵌套对象的字段名（如 `Code`, `Number`, `Type`）与保存接口的入参定义严格一致，避免因字段映射错误导致配置失效。

## 来源文档

- [系统配置-信源管理](../../raw/_short/api-aimiaobi-2023-08-01-dir-system-configuration-b1aa2f6d508067d9.md) · [官网](https://help.aliyun.com/zh/model-studio/api-aimiaobi-2023-08-01-dir-system-configuration-source-management)
- [SaveDataSourceOrderConfig - 保存信源权重配置](../../raw/_short/api-aimiaobi-2023-08-01-savedatasourceorderconfi-da7481b7bb79267c.md) · [官网](https://help.aliyun.com/zh/model-studio/api-aimiaobi-2023-08-01-savedatasourceorderconfig)
- [GetDataSourceOrderConfig - 获取信源配置权重数据](../../raw/_short/api-aimiaobi-2023-08-01-getdatasourceorderconfig-02dd0b2876015623.md) · [官网](https://help.aliyun.com/zh/model-studio/api-aimiaobi-2023-08-01-getdatasourceorderconfig)


