# decision model

决策模型（decision model）是百炼提供的结构化决策模型，通过 TypeSafe System One 协议（`POST /compatible-mode/v1/systemone`）一次前向即返回分类、评分、是非判断及其概率分布与置信度，**不生成文本**。由于输出长度固定，延迟与成本不随生成长度增长，适合工单分流、内容审核、智能体路由与结果校验等高频决策场景。当前提供 `decision-model`（正式版）与 `decision-model-preview`（预览版，即将下线）两个模型名。

## 支持的模型与能力

| 模型名 | 说明 | 上下文上限 |
| --- | --- | --- |
| `decision-model` | 正式版，支持文本与图像输入 | 268,288 Token |
| `decision-model-preview` | 预览版，2026 年 12 月 14 日下线 | 65,536 Token |

一次请求携带业务 `state` 和若干 typed 问题，模型对每个问题返回判定结果与概率分布，其中 `choice` 与 `score` 额外返回置信度。问题类型共三种：

- `choice`：多选一（分类、路由）
- `noul`：是否判断（布尔判定）
- `score`：有序量表（分级打分）

模型能力、价格与限流等详细信息见 [决策模型](../../raw/model-api-reference/decision-model.md) 中指向的模型信息页；完整接口定义见 [决策模型 API](../../raw/model-api-reference/decision-model/decision-model-api.md)。

> **注意**：`decision-model-preview` 已公告于 2026 年 12 月 14 日下线，且上下文上限仅为正式版的约 1/4，新接入请直接使用 `decision-model`。

## 关键参数

### 请求头与基础参数

| 参数 | 位置 | 必选 | 说明 |
| --- | --- | --- | --- |
| `Content-Type` | Header | 是 | `application/json` |
| `Authorization` | Header | 是 | `Bearer $DASHSCOPE_API_KEY` |
| `model` | Body | 是 | `decision-model` 或 `decision-model-preview` |
| `state` | Body | 是 | 待决策的业务状态，可为 String / Object / Array；对象会被序列化后送入模型 |
| `questions` | Body | 是 | 问题表，key 为自定义问题 id，value 为问题对象 |

### 问题对象

| 字段 | 类型 | 说明 |
| --- | --- | --- |
| `type` | String | 必选，`choice` / `noul` / `score` |
| `instructions` | String / Object / Array | 可选，问题描述或评判标准；使用 `assets` 时可在字符串中引用 asset ID 绑定图片 |
| `criteria` | Object / Array | `choice`：选项名 → 描述映射（1–255 项，建议补 `other` 兜底）；`noul`：可选 `{"true":…, "false":…}`；`score`：从低到高的等级描述数组（2–255 级，建议 3–7 级） |

### 图像输入（仅 `decision-model`）

三种入参互斥，**最多出现一个**（显式 `null` 也算出现）：

- `image`：单图对象，图片对全部问题可见。
- `images`：非空数组，元素格式同 `image`，全部图片对全部问题可见，无法指定某题只看某张图。
- `assets`：`asset_id → 图片对象` 映射，图片**不自动共享**，作用域由引用位置决定——写在 `state` 中共享给全部题目，写在某题的 `instructions` / `criteria` 中则仅对该题可见。适合「多图 + 每题各看一张」的场景。

图片对象字段：

- `url`：可公开访问的 HTTP/HTTPS URL，或 `data:image/png;base64,...` 形式的 Data URL。服务端会实际下载，重定向逐跳校验协议，禁止跳转到 FTP 等非 HTTP(S) 协议。
- `data_base64`：纯 Base64 字节，**不带** Data URL 前缀。
- `type`：固定 `image`；在 `image` / `images` 中可省略，在 `assets` 中必填。

`url` 与 `data_base64` 必须恰好一个非空。常见错误码：`IMAGE_BASE64_INVALID`（`data_base64` 带了前缀）、`IMAGE_TYPE_INVALID`（`assets` 缺 `type`）、`IMAGE_SOURCE_INVALID`（源字段不满足二选一）、`INVALID_FIELD`（传入未定义字段）。历史字段 `format` 仍可携带但值被忽略，实际格式按字节判定。

## 使用方式

### 前提条件

创建 API Key 并配置到环境变量 `DASHSCOPE_API_KEY`。编写代码前可先在 Playground 用预设场景（客服对话判断、Agent 完成度核验、工单分流、内容审核、Agent 任务路由、医疗导诊辅助）在线验证判断结果、概率分布与 Token 用量。

### 请求地址

将 `{WorkspaceId}` 替换为业务空间 ID：

| 地域 | Endpoint |
| --- | --- |
| 华北2（北京） | `https://{WorkspaceId}.cn-beijing.maas.aliyuncs.com/compatible-mode/v1/systemone` |
| 新加坡 | `https://{WorkspaceId}.ap-southeast-1.maas.aliyuncs.com/compatible-mode/v1/systemone` |
| 美国（弗吉尼亚） | `https://{WorkspaceId}.us-east-1.maas.aliyuncs.com/compatible-mode/v1/systemone` |
| 德国（法兰克福） | `https://{WorkspaceId}.eu-central-1.maas.aliyuncs.com/compatible-mode/v1/systemone` |
| 日本（东京） | `https://{WorkspaceId}.ap-northeast-1.maas.aliyuncs.com/compatible-mode/v1/systemone` |
| 中国香港 | `https://{WorkspaceId}.cn-hongkong.maas.aliyuncs.com/compatible-mode/v1/systemone` |

> **注意**：美国、德国、日本、中国香港四个地域在 [决策模型 API](../../raw/model-api-reference/decision-model/decision-model-api.md) 中仅标注支持 `decision-model`，预览版在这些地域不可用。

### HTTP 调用示例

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

### SDK 调用

- **Python**：DashScope SDK ≥ 2.0.1，接口 `client.decision.create`，SDK 按业务空间与地域自动拼接端点；安装 `pip install -U "dashscope>=2.0.1"`。失败抛出 `DashScopeError`。
- **Java**：DashScope SDK ≥ 2.23.3，接口 `DecisionModel.call`，Maven 坐标 `com.alibaba:dashscope-sdk-java`。失败抛出 `ApiException`。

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
    extra_body={"image": {"url": "https://dashscope.oss-cn-beijing.aliyuncs.com/images/dog_and_girl.jpeg"}},
)

print(result.answers["animal"].choice)
print(result.usage.input_tokens, result.latency_ms)
```

> **注意**：图像输入的 `image` / `images` / `assets` 尚未成为 `client.decision.create` 的具名参数，需 Python SDK ≥ 2.1.0 并通过 `extra_body` 透传；Java SDK 暂不支持图像输入，请改用 HTTP 调用。

### 多图分题绑定（assets）

`assets` 的典型用法：售后工单同时提供订单截图与物流截图，`order_status` 只引用订单图、`signed` 只引用物流图、`payout_risk` 同时引用两张图；`state` 中不写 asset ID，图片便不会自动共享给所有题目。这样既避免无关图片进入每题上下文，也便于按题控制证据范围。

## 限制与注意事项

- 单次请求问题数上限 **16**，延迟随问题数近线性增长，建议按业务拆分请求。
- `choice` 选项数 ≤ 255；`score` 等级 2–255，建议 3–7 级且每级语义可清晰区分。
- `state` 超过模型上下文上限会被直接拒绝（正式版 268,288 Token，预览版 65,536 Token）。
- `image` / `images` / `assets` 三者互斥，显式传 `null` 也视为「出现」，不要为占位而传空值。
- 图片对象不接受未定义字段，多余字段会返回 `INVALID_FIELD`。
- `choice` 建议给出全量选项并补 `other` 兜底，避免模型被迫在不完备选项中硬选。
- 模型不生成文本，需要解释性输出时应在业务侧基于返回的概率分布与置信度自行组织。

更多接口字段与示例代码以 [决策模型 API](../../raw/model-api-reference/decision-model/decision-model-api.md) 为准，模型资源索引见 [决策模型](../../raw/model-api-reference/decision-model.md)。

## 来源文档

- [决策模型 API](../../raw/model-api-reference/decision-model/decision-model-api.md) · [官网](https://help.aliyun.com/zh/model-studio/decision-model-api)
- [决策模型](../../raw/model-api-reference/decision-model.md) · [官网](https://help.aliyun.com/zh/model-studio/decision-model)


