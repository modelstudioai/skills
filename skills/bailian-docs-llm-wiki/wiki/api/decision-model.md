# decision model

阿里云百炼决策模型（decision-model）基于 TypeSafe System One 协议，通过一次前向推理即可返回分类、评分及是非判断结果及其概率分布与置信度。该模型不生成文本，因此延迟和成本与输出长度无关，特别适用于工单分流、内容审核、智能体路由等高频结构化决策场景。开发者可通过 [决策模型 API](../../raw/model-api-reference/decision-model/decision-model-api.md) 了解详细的接口调用规范与参数定义。

## 核心功能与适用场景

决策模型旨在解决需要快速、确定性输出的业务逻辑判断问题。其核心能力包括：
*   **多选一分类 (`choice`)**：从预定义选项中选出最匹配的一项。
*   **是否判断 (`noul`)**：对特定条件进行布尔值判定。
*   **有序量表评分 (`score`)**：根据等级描述数组进行打分。

典型应用场景涵盖客服工单自动分流、电商订单风险校验、多模态内容审核以及大模型应用中的结果一致性校验。关于模型的具体能力边界、上下文限制及计费详情，可参考 [decision-model 模型信息](../../raw/model-user-guide/get-started-with-models/model-studio-model-list/model-list-decision/decision-model-stable.md)。

## 关键请求参数

调用 `POST /compatible-mode/v1/systemone` 接口时，需配置以下核心参数：

| 参数名 | 类型 | 必选 | 说明 |
| :--- | :--- | :--- | :--- |
| `model` | String | 是 | 固定值为 `decision-model`。 |
| `state` | String/Object/Array | 是 | 待决策的业务状态，如工单文本、对话记录或结构化对象。 |
| `questions` | Object | 是 | 问题表，Key 为自定义 ID，Value 包含 `type`、`instructions` 和 `criteria`。 |
| `image` / `images` | Object/Array | 否 | 单图或多图输入，图片对所有问题可见。与 `assets` 互斥。 |
| `assets` | Object | 否 | Asset ID 到图片对象的映射，支持按题目粒度绑定图片。与 `image`/`images` 互斥。 |

**问题对象 (`questions`) 结构：**
*   `type`: 取值 `choice`、`noul` 或 `score`。
*   `instructions`: 问题描述或评判标准。若使用 `assets`，可在此处引用 Asset ID 以绑定特定图片。
*   `criteria`: 
    *   `choice`: 选项名到描述的映射（1-255项）。
    *   `noul`: 可选的 `{ "true": ..., "false": ... }` 描述。
    *   `score`: 从低到高的等级描述数组（2-255级，建议3-7级）。

## 使用方式与 SDK 支持

### HTTP 调用
直接发送 JSON 请求至对应地域的 Endpoint。例如北京地域地址为：
`https://{WorkspaceId}.cn-beijing.maas.aliyuncs.com/compatible-mode/v1/systemone`

### Python SDK
*   **基础调用**：需 DashScope Python SDK **2.0.1+**，使用 `client.decision.create`。
*   **图像输入**：需 DashScope Python SDK **2.1.0+**。由于 `image`/`images`/`assets` 尚未成为具名参数，需通过 `extra_body` 透传。

```python
import dashscope
import os

client = dashscope.Client(
    api_key=os.getenv("DASHSCOPE_API_KEY"),
    workspace="{WorkspaceId}",
    region="cn-beijing",
)

result = client.decision.create(
    model="decision-model",
    state="请判断图中动物类型",
    questions={
        "animal": {
            "type": "choice",
            "instructions": "图中有什么？",
            "criteria": {"dog": "狗", "cat": "猫", "other": "其他"}
        }
    },
    extra_body={"image": {"url": "https://example.com/image.jpg"}}
)
print(result.answers["animal"].choice)
```

### Java SDK
*   需 DashScope Java SDK **2.23.3+**，使用 `DecisionModel.call`。
*   > **注意**：Java SDK 暂不支持图像输入，如需处理图片请使用 HTTP 调用方式。

## 限制与注意事项

1.  **性能限制**：单次请求的问题数上限为 **16** 个。延迟随问题数量近线性增长，建议合理拆分复杂任务。
2.  **上下文窗口**：总上下文上限为 **268,288 Token**。超长的 `state` 内容会被拒绝，请精简输入数据。
3.  **选项约束**：
    *   `choice` 类型选项数不超过 255。
    *   `score` 类型等级数在 2-255 之间，建议控制在 3-7 级以保证区分度。
4.  **图像处理细节**：
    *   `image.url` 支持 HTTP/HTTPS URL 或 Base64 Data URL。服务端会实际下载并校验跳转协议，禁止非 HTTP(S) 协议跳转。
    *   `data_base64` 字段仅接受纯 Base64 字符串，**不能**包含 `data:image/...;base64,` 前缀，否则报错 `IMAGE_BASE64_INVALID`。
    *   使用 `assets` 时，图片不会自动共享给所有问题，必须在具体问题的 `instructions` 或 `criteria` 中显式引用 Asset ID。

## 来源文档

- [决策模型](../../raw/model-api-reference/decision-model.md) · [官网](https://help.aliyun.com/zh/model-studio/decision-model)
- [决策模型 API](../../raw/model-api-reference/decision-model/decision-model-api.md) · [官网](https://help.aliyun.com/zh/model-studio/decision-model-api)


