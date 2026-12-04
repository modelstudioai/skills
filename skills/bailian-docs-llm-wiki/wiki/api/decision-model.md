# decision model

决策模型（decision-model）是百炼平台提供的结构化判定服务，通过 `POST /compatible-mode/v1/systemone` 一次前向返回分类、是非判断、量表评分及其概率分布与置信度，**不生成文本**。由于输出长度固定，延迟与成本不随内容规模增长，适合工单分流、内容审核、智能体路由、结果校验等高频决策场景。完整接口定义见 [决策模型 API](../../raw/model-api-reference/decision-model/decision-model-api.md)。

## 支持的模型

| 模型名 | 说明 | 上下文上限 |
| --- | --- | --- |
| `decision-model` | 正式版，支持图像输入 | 268,288 Token |
| `decision-model-preview` | 预览版，将于 **2026 年 12 月 14 日下线** | 65,536 Token |

> **注意**：`decision-model-preview` 已公告下线时间，新接入请直接使用 `decision-model`；两者上下文上限差异较大，迁移时需检查超长 `state` 的处理逻辑。

### 可用地域

- 华北2（北京）、新加坡：两个模型均可用
- 美国（弗吉尼亚）、德国（法兰克福）、日本（东京）、中国香港：仅 `decision-model`

Endpoint 格式为 `https://{WorkspaceId}.<region>.maas.aliyuncs.com/compatible-mode/v1/systemone`，调用时替换业务空间 ID。

## 核心概念与关键参数

请求由「业务状态 + 问题表」组成，模型对每个问题独立给出判定。参数细节参见 [决策模型 API](../../raw/model-api-reference/decision-model/decision-model-api.md)。

### 顶层参数

| 参数 | 类型 | 必选 | 说明 |
| --- | --- | --- | --- |
| `model` | String | 是 | `decision-model` 或 `decision-model-preview` |
| `state` | String / Object / Array | 是 | 待决策的业务状态（工单文本、对话或结构化对象，对象会被序列化） |
| `questions` | Object | 是 | 问题表，key 为自定义问题 id，value 为问题对象 |
| `image` / `images` / `assets` | — | 否 | 图像输入，三者互斥（显式 `null` 也算出现），仅正式版支持 |

Header 需携带 `Content-Type: application/json` 和 `Authorization: Bearer $DASHSCOPE_API_KEY`。

### 问题类型（questions.*.type）

| 类型 | 语义 | criteria 格式 | 返回 |
| --- | --- | --- | --- |
| `choice` | 多选一 | 选项名 → 描述映射，1–255 项 | 选中项 + 概率分布 + 置信度 |
| `noul` | 是否判断 | 可选 `{"true":…, "false":…}` | true/false + 概率分布 |
| `score` | 有序量表 | 从低到高的等级描述数组，2–255 级 | 评分 + 概率分布 + 置信度 |

`instructions` 为问题描述或评判标准，可为字符串、对象或数组。实践建议：`choice` 给全量选项并补 `other` 兜底；`score` 用 3–7 级且每级语义可清晰区分。

### 图像输入的三种方式

- **`image`**：单图，对全部问题可见。`url`（HTTP/HTTPS URL 或 Base64 Data URL）与 `data_base64`（纯 Base64，不带前缀）二选一。
- **`images`**：多图数组，全部图片对全部问题可见，无法按题分配。
- **`assets`**：asset ID → 图片对象的映射，按引用位置决定作用域——写在 `state` 中共享给全部题目，写在某题的 `instructions` / `criteria` 中则只属于该题。适合「多张图 + 每题各看一张」的场景。`assets` 中 `type: "image"` 必填。

常见错误码：`data_base64` 带 Data URL 前缀返回 `IMAGE_BASE64_INVALID`；`assets` 缺 `type` 返回 `IMAGE_TYPE_INVALID`；`url` 与 `data_base64` 不是恰好一个非空返回 `IMAGE_SOURCE_INVALID`；传入未定义字段返回 `INVALID_FIELD`（历史字段 `format` 可携带但被忽略）。

## 使用方式

### 前提条件

创建 API Key 并配置到环境变量 `DASHSCOPE_API_KEY`。编码前可先在 Playground 用预设场景（客服对话判断、Agent 完成度核验、工单分流、内容审核等）在线验证效果。

### SDK 与 HTTP

| 方式 | 最低版本 | 入口 | 图像输入 |
| --- | --- | --- | --- |
| DashScope Python SDK | 2.0.1 | `client.decision.create` | 需 2.1.0+，经 `extra_body` 透传 |
| DashScope Java SDK | 2.23.3 | `DecisionModel.call` | 暂不支持，请用 HTTP |
| HTTP（curl 等） | — | POST Endpoint | 直接在 Body 中传 `image` / `images` / `assets` |

调用失败时 Python SDK 抛 `DashScopeError`，Java SDK 抛 `ApiException`。更多请求示例（含 Base64 图片、assets 双截图分题引用）见 [决策模型 API](../../raw/model-api-reference/decision-model/decision-model-api.md)。

### 最小示例（Python）

```python
import os
import dashscope

client = dashscope.Client(
    api_key=os.getenv("DASHSCOPE_API_KEY"),
    workspace="{WorkspaceId}",
    region="cn-beijing",
)

result = client.decision.create(
    model="decision-model",
    state="用户反馈订单三天未发货，要求退款。",
    questions={
        "route": {
            "type": "choice",
            "instructions": "该工单应分流到哪个队列？",
            "criteria": {"refund": "退款处理", "logistics": "物流催单", "other": "其他"},
        },
        "urgent": {"type": "noul", "instructions": "是否需要加急处理？"},
    },
)
print(result.answers["route"].choice)
print(result.usage.input_tokens, result.latency_ms)
```

图像输入时将 `image` 放入 `extra_body`：

```python
result = client.decision.create(
    model="decision-model",
    state="请看图片内容做判断。",
    questions={"animal": {"type": "choice", "instructions": "图中有什么？",
                          "criteria": {"dog": "狗", "cat": "猫", "other": "其他"}}},
    extra_body={"image": {"url": "https://example.com/photo.jpeg"}},
)
```

## 限制和注意事项

- **问题数上限 16**，延迟随问题数近线性增长；`choice` 选项 ≤ 255，`score` 等级 2–255。
- 超长 `state` 会被拒绝（正式版 268,288 Token / 预览版 65,536 Token）。
- `image` / `images` / `assets` 三者最多出现一个，显式传 `null` 也视为出现。
- 图片 URL 由服务端实际下载，重定向逐跳校验协议，禁止跳转到 FTP 等非 HTTP(S) 协议；URL 需可公开访问。
- `image` / `images` 中的图片自动对全部问题可见；需要按题隔离图片时必须使用 `assets` 并在题目中显式引用 asset ID。
- 图像输入尚未成为 Python SDK `create` 的具名参数，只能通过 `extra_body` 透传；Java SDK 请改用 HTTP 调用。

## 来源文档

- [决策模型 API](../../raw/model-api-reference/decision-model/decision-model-api.md) · [官网](https://help.aliyun.com/zh/model-studio/decision-model-api)


