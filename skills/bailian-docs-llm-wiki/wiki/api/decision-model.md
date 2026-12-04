# decision model

决策模型（decision-model）是百炼平台提供的结构化决策服务，通过 TypeSafe System One 协议一次前向推理返回分类、评分与是非判断及其概率分布和置信度，**不生成文本**。适用于工单分流、内容审核、智能体路由与结果校验等高频低延迟场景。详见 [决策模型](../../raw/model-api-reference/decision-model.md) 总览页。

---

## 支持的模型

| 模型名 | 状态 | 上下文上限 |
|---|---|---|
| `decision-model` | 正式版 | 268,288 Token |
| `decision-model-preview` | 预览版（即将下线） | 65,536 Token |

> **注意**：根据 [决策模型 API](../../raw/model-api-reference/decision-model/decision-model-api.md)，`decision-model-preview` 将于 **2026 年 12 月 14 日下线**，请尽快迁移至正式版 `decision-model`。

正式版支持图像输入（单图 / 多图 / assets），预览版不支持。

---

## 核心功能：三种问题类型

每次请求携带业务 `state` 和若干 typed 问题，模型对每个问题独立返回判定结果：

| 类型 | 说明 | 返回值 |
|---|---|---|
| `choice` | 多选一分类 | 选中选项 + 各选项概率分布 + 置信度 |
| `noul` | 是否判断 | true/false + 概率分布 |
| `score` | 有序量表评分 | 选中等级 + 各等级概率分布 + 置信度 |

由于不生成文本，延迟与成本仅取决于输入长度和问题数量，与输出无关。

---

## 关键参数

### 请求结构

```
POST /compatible-mode/v1/systemone
Content-Type: application/json
Authorization: Bearer $DASHSCOPE_API_KEY
```

| 参数 | 类型 | 必选 | 说明 |
|---|---|---|---|
| `model` | String | ✅ | `decision-model` 或 `decision-model-preview` |
| `state` | String/Object/Array | ✅ | 待决策的业务状态（工单文本、对话、结构化对象等） |
| `questions` | Object | ✅ | 问题表，key 为自定义问题 ID，value 为问题对象 |
| `image` | Object | ❌ | 单图输入，对全部问题可见；与 `images`/`assets` 互斥 |
| `images` | Array\<Object\> | ❌ | 多图输入，对全部问题可见；与 `image`/`assets` 互斥 |
| `assets` | Object | ❌ | asset ID → 图片映射，按引用位置决定作用域；与上两者互斥 |

### 问题对象字段

- **`type`**（必选）：`choice` / `noul` / `score`
- **`instructions`**（可选）：问题描述或评判标准
- **`criteria`**（视类型）：
  - `choice`：选项名 → 描述的映射（1–255 项，建议补 `other` 兜底）
  - `noul`：可选 `{"true": …, "false": …}` 描述
  - `score`：从低到高的等级描述数组（2–255 级，建议 3–7 级）

### 图像输入方式对比

| 方式 | 可见性 | 典型场景 |
|---|---|---|
| `image` | 全部问题共享 | 单张截图判断 |
| `images` | 全部问题共享 | 多张图综合判断 |
| `assets` | 按引用位置绑定到特定问题 | 每题看不同图片（如订单图 vs 物流图） |

图片来源支持 HTTP(S) URL 或 Base64 Data URL。`data_base64` 字段传纯 Base64（不带 `data:image/...;base64,` 前缀）。

---

## 使用方式

### 前提条件

已创建 API Key 并配置为环境变量 `DASHSCOPE_API_KEY`。可先通过 [Playground](https://bailian.console.aliyun.com/systemone_playground) 在线体验预设场景。

### Endpoint

调用时将 `{WorkspaceId}` 替换为业务空间 ID：

| 地域 | Endpoint |
|---|---|
| 华北2（北京） | `https://{WorkspaceId}.cn-beijing.maas.aliyuncs.com/compatible-mode/v1/systemone` |
| 新加坡 | `https://{WorkspaceId}.ap-southeast-1.maas.aliyuncs.com/compatible-mode/v1/systemone` |
| 美国（弗吉尼亚） | `https://{WorkspaceId}.us-east-1.maas.aliyuncs.com/compatible-mode/v1/systemone` |
| 德国（法兰克福） | `https://{WorkspaceId}.eu-central-1.maas.aliyuncs.com/compatible-mode/v1/systemone` |
| 日本（东京） | `https://{WorkspaceId}.ap-northeast-1.maas.aliyuncs.com/compatible-mode/v1/systemone` |

> **注意**：美国、德国、日本等地域仅支持正式版 `decision-model`，不支持 `decision-model-preview`。参见 [决策模型 API](../../raw/model-api-reference/decision-model/decision-model-api.md) 中的地域表。

### SDK 支持

| 语言 | 最低版本 | 调用方式 | 图像支持 |
|---|---|---|---|
| Python | DashScope ≥ 2.0.1 | `client.decision.create(...)` | ≥ 2.1.0，经 `extra_body` 透传 |
| Java | DashScope ≥ 2.23.3 | `DecisionModel.call(...)` | ❌ 暂不支持，需 HTTP 调用 |

### 快速示例（Python）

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
    state="用户反馈：订单三天未发货，要求退款。",
    questions={
        "intent": {
            "type": "choice",
            "instructions": "用户的主要诉求是什么？",
            "criteria": {"refund": "退款", "urge": "催发货", "other": "其他"},
        },
        "escalate": {
            "type": "noul",
            "instructions": "是否需要转人工处理？",
        },
        "urgency": {
            "type": "score",
            "instructions": "紧急程度",
            "criteria": ["低", "中", "高", "紧急"],
        },
    },
)

print(result.answers["intent"].choice)       # 选中选项
print(result.answers["escalate"].noul)       # True/False
print(result.usage.input_tokens, result.latency_ms)
```

### curl 示例（含图像）

```bash
curl -sS -X POST https://{WorkspaceId}.cn-beijing.maas.aliyuncs.com/compatible-mode/v1/systemone \
  -H "Authorization: Bearer $DASHSCOPE_API_KEY" \
  -H 'Content-Type: application/json' \
  -d '{
    "model": "decision-model",
    "state": "请看图片内容做判断。",
    "image": {"url": "https://example.com/photo.jpeg"},
    "questions": {
      "animal": {
        "type": "choice",
        "instructions": "图中有什么动物？",
        "criteria": {"dog": "狗", "cat": "猫", "other": "其他"}
      }
    }
  }'
```

---

## 限制和注意事项

1. **问题数上限 16**，延迟随问题数近线性增长。
2. **`choice` 选项 ≤ 255**；**`score` 等级 2–255**（建议 3–7 级且每级可清晰区分）。
3. **上下文超限会被拒绝**：正式版 268,288 Token，预览版 65,536 Token。超长 `state` 需自行截断。
4. **图像互斥**：`image`、`images`、`assets` 三者最多出现一个（显式 `null` 也算出现）。
5. **Base64 格式**：`data_base64` 字段只接受纯 Base64，带 Data URL 前缀会返回 `IMAGE_BASE64_INVALID`；需用 Data URL 时请走 `url` 字段。
6. **Java SDK 不支持图像输入**，需直接发 HTTP 请求。
7. **异常处理**：Python SDK 抛出 `DashScopeError`，Java SDK 抛出 `ApiException`。
8. `assets` 中图片对象的 `type` 字段必填（固定 `"image"`），缺失返回 `IMAGE_TYPE_INVALID`；不接受未定义字段，传入返回 `INVALID_FIELD`。

更多模型能力、价格与限流信息，参见 [决策模型](../../raw/model-api-reference/decision-model.md) 中链接的模型详情页。

## 来源文档

- [决策模型](../../raw/model-api-reference/decision-model.md) · [官网](https://help.aliyun.com/zh/model-studio/decision-model)
- [决策模型 API](../../raw/model-api-reference/decision-model/decision-model-api.md) · [官网](https://help.aliyun.com/zh/model-studio/decision-model-api)



