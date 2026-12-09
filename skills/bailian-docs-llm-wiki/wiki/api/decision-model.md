# decision model

决策模型（decision-model）是百炼平台提供的结构化决策服务，通过 TypeSafe System One 协议一次前向推理返回分类、评分与是非判断及其概率分布和置信度，不生成文本。适用于工单分流、内容审核、智能体路由与结果校验等高频低延迟场景。

## 支持的模型

| 模型名 | 说明 |
|--------|------|
| `decision-model` | 正式版，上下文上限 268,288 Token，支持图像输入 |
| `decision-model-preview` | 预览版，上下文上限 65,536 Token，**2026-12-14 下线** |

> **注意**：`decision-model-preview` 已公告将于 2026 年 12 月 14 日下线，建议新项目直接使用 `decision-model`。详见 [决策模型](../../raw/model-api-reference/decision-model.md) 中的模型列表。

## 核心功能与问题类型

每次请求携带业务 `state`（文本/对象/数组）和若干 typed 问题，模型对每个问题独立返回判定结果：

| type | 用途 | criteria 格式 | 返回内容 |
|------|------|---------------|----------|
| `choice` | 多选一分类 | `{选项名: 描述}` 映射，1–255 项 | 选中选项 + 概率分布 + 置信度 |
| `noul` | 是否判断 | 可选 `{"true":…, "false":…}` | true/false + 概率分布 |
| `score` | 有序量表评分 | 从低到高的等级描述数组，2–255 级（建议 3–7） | 选中等级 + 概率分布 + 置信度 |

## 关键参数

### 请求端点

```
POST https://{WorkspaceId}.<region>.maas.aliyuncs.com/compatible-mode/v1/systemone
```

支持地域：华北2（北京）、新加坡、美国（弗吉尼亚）、德国（法兰克福）、日本（东京）、中国香港。其中海外地域仅 `decision-model` 可用。

### 必选参数

- **model** (`String`)：模型名
- **state** (`String / Object / Array`)：待决策的业务状态
- **questions** (`Object`)：问题表，key 为自定义问题 ID，value 包含 `type`、`instructions`（可选）、`criteria`（视类型）

### 图像输入（仅正式版）

三种互斥方式：

| 参数 | 说明 |
|------|------|
| `image` | 单图，对全部问题可见 |
| `images` | 多图数组，对全部问题可见 |
| `assets` | asset ID → 图片映射，按引用位置决定作用域（写在 `state` 共享全部题目，写在某题的 `instructions`/`criteria` 则仅该题可见） |

图片来源二选一：`url`（HTTP/HTTPS URL 或 Base64 Data URL）或 `data_base64`（纯 Base64，不带前缀）。

详细参数规格参见 [决策模型 API](../../raw/model-api-reference/decision-model/decision-model-api.md)。

## 使用方式

### SDK 版本要求

| 语言 | 最低版本 | 调用方式 | 图像支持 |
|------|----------|----------|----------|
| Python | DashScope ≥ 2.0.1 | `client.decision.create(...)` | ≥ 2.1.0，经 `extra_body` 透传 |
| Java | DashScope ≥ 2.23.3 | `DecisionModel.call(...)` | 暂不支持，需 HTTP 调用 |

### 最小示例（Python）

```python
import os, dashscope

client = dashscope.Client(
    api_key=os.getenv("DASHSCOPE_API_KEY"),
    workspace="{WorkspaceId}",
    region="cn-beijing",
)

result = client.decision.create(
    model="decision-model",
    state="用户反馈订单迟迟未发货，已等待7天，语气激动。",
    questions={
        "category": {
            "type": "choice",
            "instructions": "工单属于哪个类别？",
            "criteria": {"logistics": "物流问题", "refund": "退款", "other": "其他"},
        },
        "urgent": {"type": "noul", "instructions": "是否需要加急处理？"},
    },
)
print(result.answers["category"].choice)  # e.g. "logistics"
print(result.answers["urgent"].noul)      # e.g. True
```

### 图像输入示例（curl）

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

更多示例（Base64 图片、assets 多图分题绑定）参见 [决策模型 API](../../raw/model-api-reference/decision-model/decision-model-api.md) 的请求示例章节。

## 限制与注意事项

- **问题数上限**：单次请求最多 16 个问题，延迟随问题数近线性增长。
- **选项/等级上限**：`choice` ≤ 255 项；`score` 2–255 级。
- **上下文长度**：`decision-model` 268,288 Token；`decision-model-preview` 65,536 Token，超长 `state` 会被拒绝。
- **图像互斥**：`image`、`images`、`assets` 三者最多出现一个（显式 `null` 也算出现）。
- **Base64 格式**：`data_base64` 字段只接受纯 Base64，带 `data:image/...;base64,` 前缀会返回 `IMAGE_BASE64_INVALID`；Data URL 请改用 `url` 字段。
- **assets 中 type 必填**：缺失返回 `IMAGE_TYPE_INVALID`。
- **不生成文本**：输出延迟与成本与输出长度无关，仅取决于输入长度和问题数量。
- **在线体验**：编写代码前可通过 [Playground](https://bailian.console.aliyun.com/systemone_playground) 选择预设场景快速验证效果，详见 [决策模型](../../raw/model-api-reference/decision-model.md) 总览页。

## 来源文档

- [决策模型](../../raw/model-api-reference/decision-model.md) · [官网](https://help.aliyun.com/zh/model-studio/decision-model)
- [决策模型 API](../../raw/model-api-reference/decision-model/decision-model-api.md) · [官网](https://help.aliyun.com/zh/model-studio/decision-model-api)


