# decision model

阿里云百炼决策模型（decision-model）基于 TypeSafe System One 协议，通过一次前向推理即可返回分类、评分及是非判断结果及其概率分布与置信度。该模型不生成文本，因此延迟与成本仅取决于输入长度，特别适用于工单分流、内容审核、智能体路由等高频结构化决策场景。

## 核心功能与适用场景

决策模型旨在解决传统大语言模型在结构化输出上的不确定性问题。它支持三种主要的问题类型：
*   **choice**：多选一分类任务。
*   **noul**：是非判断任务。
*   **score**：有序量表评分任务。

模型能够同时处理多个独立问题，并针对每个问题返回独立的判定结果。由于不涉及文本生成，其响应速度极快且成本可控，适合对实时性要求较高的业务逻辑校验环节 [决策模型 API](../../raw/model-api-reference/decision-model/decision-model-api.md)。

## 关键参数说明

调用接口 `POST /compatible-mode/v1/systemone` 时，需配置以下核心参数：

### 基础请求头与标识
*   **Authorization**：必填，格式为 `Bearer $DASHSCOPE_API_KEY`。
*   **model**：必填，固定设置为 `decision-model`。
*   **Content-Type**：必填，设置为 `application/json`。

### 业务状态 (state)
*   **state**：必填，类型为 String/Object/Array。用于传入待决策的业务上下文，如工单文本、对话记录或结构化对象。若传入对象，服务端会自动序列化后送入模型。

### 图像输入 (可选)
模型支持单图或多图输入，图片对所有问题可见。提供三种互斥的输入方式：
1.  **image**：单图对象，包含 `url` 或 `data_base64`。
2.  **images**：多图数组，元素格式同 `image`。
3.  **assets**：Asset ID 到图片对象的映射。此模式允许更细粒度的控制，图片不会自动共享给所有问题，而是根据在 `instructions` 或 `criteria` 中的引用决定作用域。这适用于“多张图 + 每道题各看一张”的场景 [决策模型 API](../../raw/model-api-reference/decision-model/decision-model-api.md)。

> **注意**：DashScope Java SDK 暂不支持图像输入，使用图像功能时请采用 HTTP 调用或 DashScope Python SDK（需 2.1.0 及以上版本，通过 `extra_body` 透传）。

### 问题定义 (questions)
*   **questions**：必填，Object 类型。Key 为自定义问题 ID，Value 为问题对象。
    *   **type**：必选，取值 `choice`、`noul` 或 `score`。
    *   **instructions**：可选，问题描述或评判标准。
    *   **criteria**：视类型而定。
        *   `choice`：选项名到描述的映射（1–255 项）。
        *   `noul`：可选的 `{ "true": ..., "false": ... }` 描述。
        *   `score`：从低到高的等级描述数组（2–255 级，建议 3–7 级）。

## 使用方式

### 地域与 Endpoint
不同地域对应不同的 Endpoint，调用时需将 `{WorkspaceId}` 替换为实际业务空间 ID [决策模型](../../raw/model-api-reference/decision-model.md)：

| 地域 | Endpoint |
| --- | --- |
| 华北2（北京） | `https://{WorkspaceId}.cn-beijing.maas.aliyuncs.com/compatible-mode/v1/systemone` |
| 新加坡 | `https://{WorkspaceId}.ap-southeast-1.maas.aliyuncs.com/compatible-mode/v1/systemone` |
| 美国（弗吉尼亚） | `https://{WorkspaceId}.us-east-1.maas.aliyuncs.com/compatible-mode/v1/systemone` |
| 德国（法兰克福） | `https://{WorkspaceId}.eu-central-1.maas.aliyuncs.com/compatible-mode/v1/systemone` |
| 日本（东京） | `https://{WorkspaceId}.ap-northeast-1.maas.aliyuncs.com/compatible-mode/v1/systemone` |
| 中国香港 | `https://{WorkspaceId}.cn-hongkong.maas.aliyuncs.com/compatible-mode/v1/systemone` |

### SDK 调用示例
*   **Python**：需安装 `dashscope>=2.0.1`。基础调用使用 `client.decision.create`；若涉及图像输入，需升级至 `2.1.0+` 并通过 `extra_body` 传递图像参数。
*   **Java**：需依赖 `com.alibaba:dashscope-sdk-java` 版本 `2.23.3+`，使用 `DecisionModel.call` 方法。

## 限制与注意事项

在使用决策模型时，请务必遵守以下技术限制以确保服务稳定性：

1.  **问题数量上限**：单次请求最多包含 **16** 个问题。延迟随问题数量呈近线性增长，建议合理拆分复杂任务。
2.  **选项与等级限制**：
    *   `choice` 类型的选项数不得超过 255 个。
    *   `score` 类型的等级数需在 2–255 之间，官方建议控制在 3–7 级以保证区分度。
3.  **上下文长度**：总上下文上限为 **268,288 Token**。过长的 `state` 内容会导致请求被拒绝。
4.  **图像格式规范**：
    *   使用 `data_base64` 字段时，必须传入纯 Base64 字符串，**不能**包含 `data:image/...;base64,` 前缀，否则报错 `IMAGE_BASE64_INVALID`。
    *   若使用 Data URL 格式，请改用 `url` 字段。
    *   服务端会实际下载 URL 指向的图片，跳转过程中禁止重定向至 FTP 等非 HTTP(S) 协议。
5.  **SDK 兼容性差异**：
    > **注意**：关于图像输入的支持情况，文档指出 DashScope Python SDK 2.1.0+ 可通过 `extra_body` 透传图像参数，而 Java SDK 目前明确不支持图像输入。开发者在选择技术栈时需特别注意此差异 [决策模型 API](../../raw/model-api-reference/decision-model/decision-model-api.md)。

## 来源文档

- [决策模型](../../raw/model-api-reference/decision-model.md) · [官网](https://help.aliyun.com/zh/model-studio/decision-model)
- [决策模型 API](../../raw/model-api-reference/decision-model/decision-model-api.md) · [官网](https://help.aliyun.com/zh/model-studio/decision-model-api)


