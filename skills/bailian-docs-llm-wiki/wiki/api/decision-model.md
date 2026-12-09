# decision model

决策模型是百炼提供的结构化判定服务，通过 TypeSafe System One 协议一次前向返回分类、评分与是非判断及其概率分布和置信度，不生成文本。由于延迟与成本与输出长度无关，它适用于工单分流、内容审核、智能体路由与结果校验等高频决策场景。整体资源入口见 [决策模型](../../raw/model-api-reference/decision-model.md)。

## 支持的模型

| 模型名 | 说明 | 上下文上限 |
| --- | --- | --- |
| `decision-model` | 正式版，支持图像输入 | 268,288 Token |
| `decision-model-preview` | 预览版，计划于 2026 年 12 月 14 日下线 | 65,536 Token |

> **注意**：[决策模型](../../raw/model-api-reference/decision-model.md) 的总览页未区分版本能力，而 [决策模型 API](../../raw/model-api-reference/decision-model/decision-model-api.md) 明确图像输入参数仅用于正式版 `decision-model`，且两个版本的上下文上限差异较大。新项目请直接使用 `decision-model`，避免依赖即将下线的预览版。

超长 `state` 会被直接拒绝，请在调用前自行估算 Token 量。

## 问题类型

一次请求可携带多个 typed 问题，模型对每个问题独立返回判定结果：

- `choice`：多选一。`criteria` 为「选项名 → 选项描述」映射，1–255 项，建议给出全量选项并补 `other` 兜底。额外返回置信度。
- `noul`：是否判断。`criteria` 可选，形如 `{"true": ..., "false": ...}`。
- `score`：有序量表。`criteria` 为从低到高的等级描述数组，2–255 级，建议 3–7 级且每级语义可清晰区分。额外返回置信度。

每个问题可通过 `instructions`（字符串 / 对象 / 数组）补充描述或评判标准。

## 关键参数

请求体核心字段（完整定义见 [决策模型 API](../../raw/model-api-reference/decision-model/decision-model-api.md)）：

| 参数 | 类型 | 必选 | 说明 |
| --- | --- | --- | --- |
| `model` | String | 是 | `decision-model` 或 `decision-model-preview` |
| `state` | String / Object / Array | 是 | 待决策的业务状态，对象会被序列化后送入模型 |
| `questions` | Object | 是 | 问题表，key 为自定义问题 id，value 含 `type` / `instructions` / `criteria` |
| `image` | Object | 否 | 单图输入，对全部问题可见 |
| `images` | Array\<Object\> | 否 | 多图输入，全部图片对全部问题可见 |
| `assets` | Object | 否 | asset ID → 图片对象映射，按引用位置决定作用域 |

Header 需带 `Content-Type: application/json` 与 `Authorization: Bearer $DASHSCOPE_API_KEY`。

### 图像输入的三种形态

`image`、`images`、`assets` **三者互斥**，最多出现一个（显式传 `null` 也算出现）。

- `image` / `images`：图片自动对所有问题可见，无法指定某题只看某张图。
- `assets`：图片不自动共享。asset ID 写在 `state` 中则共享给全部题目；写在某题的 `instructions` / `criteria` 中则只属于该题。适合「多张图 + 每题各看一张」的场景，同时避免把无关图片塞进每题上下文。

图片源二选一：

- `url`：公开可访问的 HTTP/HTTPS URL，或 `data:image/png;base64,...` 形式的 Data URL（MIME 需与实际文件一致）。服务端会实际下载，重定向逐跳校验协议，禁止跳转到 FTP 等非 HTTP(S) 协议。
- `data_base64`：纯 Base64 字节，**不带** `data:image/...;base64,` 前缀，否则返回 `IMAGE_BASE64_INVALID`。

在 `assets` 中 `type: "image"` 必填，缺失返回 `IMAGE_TYPE_INVALID`；`url` 与 `data_base64` 必须恰好一个非空，否则返回 `IMAGE_SOURCE_INVALID`；传入未定义字段返回 `INVALID_FIELD`（历史字段 `format` 仍可携带但被忽略，实际格式按字节判定）。

## 使用方式

### 前提条件

创建 API Key 并配置到环境变量 `DASHSCOPE_API_KEY`。编码前可先在 System One Playground 用预设场景（客服对话判断、Agent 完成度核验、工单分流、内容审核、Agent 任务路由、医疗导诊辅助）试跑，观察判定结果、概率分布与 Token 用量。

### 端点

协议为 `POST /compatible-mode/v1/systemone`，域名中的 `{WorkspaceId}` 替换为业务空间 ID：

```
https://{WorkspaceId}.cn-beijing.maas.aliyuncs.com/compatible-mode/v1/systemone
```

北京与新加坡地域对两个模型均可用；弗吉尼亚、法兰克福、东京、中国香港地域标注为 `decision-model`。

### SDK 与 HTTP

- **Python**：DashScope SDK ≥ 2.0.1，调用 `client.decision.create`，SDK 按业务空间与地域自动拼接端点。图像输入需 ≥ 2.1.0，且 `image` / `images` / `assets` 尚未成为具名参数，须经 `extra_body` 透传。
- **Java**：DashScope SDK ≥ 2.23.3（`com.alibaba:dashscope-sdk-java`），调用 `DecisionModel.call`。**暂不支持图像输入**，需改用 HTTP。
- 失败时 Python 抛 `DashScopeError`，Java 抛 `ApiException`。

### 最小示例（curl）

```bash
curl -sS -X POST https://{WorkspaceId}.cn-beijing.maas.aliyuncs.com/compatible-mode/v1/systemone \
  -H "Authorization: Bearer $DASHSCOPE_API_KEY" \
  -H 'Content-Type: application/json' \
  -d '{
    "model": "decision-model",
    "state": "请看图片内容做判断。",
    "image": {"url": "https://dashscope.oss-cn-beijing.aliyuncs.com/images/dog_and_girl.jpeg"},
    "questions": {
      "animal": {
        "type": "choice",
        "instructions": "图中有什么？",
        "criteria": {"dog": "狗", "cat": "猫", "other": "其他"}
      }
    }
  }'
```

### Python（图像经 extra_body 透传）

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
    state="请看图片内容做判断。",
    questions={
        "animal": {"type": "choice", "instructions": "图中有什么？",
                   "criteria": {"dog": "狗", "cat": "猫", "other": "其他"}},
    },
    extra_body={"image": {"url": "https://example.com/dog_and_girl.jpeg"}},
)

print(result.answers["animal"].choice)
print(result.usage.input_tokens, result.latency_ms)
```

本地图片先读为字节再转 Base64 Data URL 传入 `url`；多图改为 `images: [{"url": ...}, ...]`。混合题型时可在同一 `questions` 中并列 `choice` / `noul` / `score`，例如工单截图场景同时判定错误码、是否升级值班、严重程度分级。

## 限制与注意事项

- **问题数上限 16**，延迟随问题数近线性增长；能合并的判定尽量合并，但不要为省调用而堆砌无关问题。
- `choice` 选项 ≤ 255；`score` 等级 2–255（实践建议 3–7）。
- 上下文超限的 `state` 会被拒绝，注意正式版与预览版上限不同。
- 图像三参数互斥，且 `assets` 中的作用域由引用位置决定——若忘记在 `state` 或题目中引用 asset ID，该图片不会进入任何问题的上下文。
- `data_base64` 与 Data URL 不可混用，前缀错误是最常见的图像报错来源。
- Java SDK 图像能力缺口需通过 HTTP 绕过；Python 图像参数走 `extra_body`，升级 SDK 后应关注是否已转为具名参数。
- 模型不生成文本，不要期望解释性输出；需要理由时应在 `criteria` 中把判定依据写清楚，或另行调用生成模型。

## 来源文档

- [决策模型](../../raw/model-api-reference/decision-model.md) · [官网](https://help.aliyun.com/zh/model-studio/decision-model)
- [决策模型 API](../../raw/model-api-reference/decision-model/decision-model-api.md) · [官网](https://help.aliyun.com/zh/model-studio/decision-model-api)


