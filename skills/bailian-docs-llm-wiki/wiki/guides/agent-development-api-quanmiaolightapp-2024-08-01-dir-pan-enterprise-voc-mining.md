# agent development api quanmiaolightapp 2024 08 01 dir pan enterprise voc mining

泛企业 VOC（Voice of Customer）挖掘 API 旨在帮助开发者从用户评论、反馈等非结构化文本中提取关键业务洞察。该接口支持自定义分析维度、标签体系及过滤规则，能够识别购买动机、未满足需求、使用场景及正负面观点等核心信息。通过调用 [RunEnterpriseVocAnalysis](../../raw/_short/api-quanmiaolightapp-2024-08-01-runenterprisevoc-e2b24eb9093033eb.md)，开发者可快速构建基于大模型的客户声音分析应用。

## 功能概述

该 API 属于百炼平台“全妙轻应用系列”中的泛企业 VOC 挖掘模块，主要提供以下能力：
*   **多维度提取**：默认支持提取索引、购买动机、未满足需求点、使用场景、正负面观点五个维度的关键词或短语。
*   **自定义标签体系**：支持传入 `tags` 和 `filterTags` 参数，定义业务特定的标签名称及其提示词，实现精细化的内容分类与过滤。
*   **溯源支持**：可选启用溯源功能，返回推理过程或依据，但需注意其与自定义输出格式的互斥关系。

## 关键参数说明

调用 [RunEnterpriseVocAnalysis](../../raw/_short/api-quanmiaolightapp-2024-08-01-runenterprisevoc-e2b24eb9093033eb.md) 时，需重点关注以下请求参数：

| 参数名 | 类型 | 必填 | 描述 |
| :--- | :--- | :--- | :--- |
| `workspaceId` | string | 是 | 百炼业务空间唯一标识，需在路径中指定。 |
| `content` | string | 否 | 待分析的原始文本内容。 |
| `taskDescription` | string | 否 | 任务描述，用于指导模型如何提取信息。若不填则使用默认的四维度提取逻辑。 |
| `modelId` | string | 否 | 指定使用的模型 ID，例如 `qwen-max`。 |
| `tags` | array<object> | 否 | 业务标签体系列表，包含 `tagName` 和 `tagDefinePrompt`。 |
| `filterTags` | array<object> | 否 | 过滤标签列表，用于筛选符合特定条件的内容。 |
| `outputFormat` | string | 否 | 自定义输出格式要求。 |
| `sourceTrace` | boolean | 否 | 是否启用溯源。若设为 `true`，则不支持自定义 `outputFormat`。 |

## 使用方式

### 1. 授权准备
确保 RAM 用户或角色拥有 `quanmiaolightapp:RunEnterpriseVocAnalysis` 权限。根据 [泛企业VOC挖掘](../../raw/_short/api-quanmiaolightapp-2024-08-01-dir-pan-enterpri-23500f35fec38e0c.md) 文档指引，该操作对资源类型为全部资源（`*`），无特定条件关键字限制。

### 2. 发起请求
使用 POST 方法调用接口，URL 结构如下：
```text
POST /{workspaceId}/quanmiao/lightapp/runEnterpriseVocAnalysis HTTP/1.1
```

### 3. 解析响应
成功调用后，响应体将包含 `payload.output.text`（分析结果摘要）、`payload.output.filterResult`（过滤命中详情）以及 `usage`（Token 消耗统计）。若启用溯源，`reasonContent` 字段将返回模型的推理内容。

## 限制与注意事项

> **注意**：在配置请求参数时，若将 `sourceTrace` 设置为 `true` 以启用溯源功能，系统将忽略或不支持自定义的 `outputFormat` 参数。开发者需根据业务需求权衡是否需要查看推理过程，还是优先保证输出格式的定制化。

此外，所有请求必须携带有效的 `apiKey` 进行身份验证。若遇到 `403 NoPermission` 错误，请检查 `workspaceId` 是否正确赋值以及当前账号是否具有相应的 RAM 权限。更多错误码详情可参考阿里云 API 错误中心。

## 来源文档

- [泛企业VOC挖掘](../../raw/_short/api-quanmiaolightapp-2024-08-01-dir-pan-enterpri-23500f35fec38e0c.md) · [官网](https://help.aliyun.com/zh/model-studio/api-quanmiaolightapp-2024-08-01-dir-pan-enterprise-voc-mining)
- [RunEnterpriseVocAnalysis](../../raw/_short/api-quanmiaolightapp-2024-08-01-runenterprisevoc-e2b24eb9093033eb.md) · [官网](https://help.aliyun.com/zh/model-studio/api-quanmiaolightapp-2024-08-01-runenterprisevocanalysis)


