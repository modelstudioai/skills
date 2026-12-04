# decision model

决策模型（decision-model）是百炼平台提供的结构化决策专用模型，通过一次前向推理返回分类、评分、是非判断及其概率分布与置信度，**不生成文本**。适用于工单分流、内容审核、智能体路由与结果校验等高频低延迟场景。详细接口规范参见 [决策模型 API](../../raw/model-api-reference/decision-model/decision-model-api.md)。

## 支持的模型

| 模型名 | 说明 | 上下文上限 |
|--------|------|-----------|
| `decision-model` | 正式版，支持图像输入 | 268,288 Token |
| `decision-model-preview` | 预览版（将于 2026-12-14 下线） | 65,536 Token |

> **注意**：`decision-model-preview` 已公告下线日期，建议新项目直接使用 `decision-model`。

## 核心功能与问题类型

单次请求携带业务 `state` 和若干 typed 问题，模型对每个问题独立返回判定结果：

| 类型 | 用途 | criteria 格式 | 返回内容 |
|------|------|--------------|----------|
| `choice` | 多选一分类 | `{选项名: 描述}` 映射，1–255 项 | 选中项 + 概率分布 + 置信度 |
| `noul` | 是否判断 | 可选 `{"true":…, "false":…}` | true/false + 概率分布 |
| `score` | 有序量表评分 | 从低到高的等级描述数组，2–255 级 | 等级 + 概率分布 + 置信度 |

由于不生成文本，延迟与成本与输出长度无关，仅随问题数近线性增长。

## 关键参数

### 请求结构

```json
{
  "model": "decision-model",
  "state": "待决策的业务状态（String/Object/Array）",
  "image": {"url": "..."},       // 可选，与 images/assets 互斥
  "questions": {
    "<question_id>": {
      "type": "choice | noul | score",
      "instructions": "问题描述或评判标准",
      "criteria": ...
    }
  }
}
```

### 图像输入（仅正式版）

三种互斥方式，最多出现一个：

- **`image`**：单图对象，图片对全部问题可见。
- **`images`**：多图数组，所有图片对所有问题可见。
- **`assets`**：asset ID → 图片对象映射，按引用位置决定作用域——写在 `state` 中共享给全部题目，写在某题的 `instructions`/`criteria` 中则只属于该题。适合「多张图 + 每道题各看一张」的场景。

图片来源二选一：`url`（HTTP/HTTPS URL 或 Base64 Data URL）或 `data_base64`（纯 Base64，不带前缀）。关于 assets 的作用域机制和完整字段说明，参见 [决策模型 API](../../raw/model-api-reference/decision-model/decision-model-api.md) 中的请求参数部分。

## 使用方式

### 接口地址

```
POST https://{WorkspaceId}.<region>.maas.aliyuncs.com/compatible-mode/v1/systemone
```

支持地域：华北2（北京）、新加坡、美国（弗吉尼亚）、德国（法兰克福）、日本（东京）、中国香港。其中后四个地域仅支持 `decision-model` 正式版。

### SDK 调用

- **Python**：DashScope SDK ≥ 2.0.1，调用 `client.decision.create()`；图像输入需 ≥ 2.1.0，通过 `extra_body` 透传。
- **Java**：DashScope SDK ≥ 2.23.3，调用 `DecisionModel.call()`；暂不支持图像输入，需使用 HTTP 调用。

### 快速示例（curl）

```bash
curl -X POST https://{WorkspaceId}.cn-beijing.maas.aliyuncs.com/compatible-mode/v1/systemone \
  -H "Authorization: Bearer $DASHSCOPE_API_KEY" \
  -H 'Content-Type: application/json' \
  -d '{
    "model": "decision-model",
    "state": "用户反馈订单迟迟未发货，语气激动。",
    "questions": {
      "category": {
        "type": "choice",
        "instructions": "工单属于哪个类别？",
        "criteria": {"logistics": "物流问题", "refund": "退款", "other": "其他"}
      },
      "urgent": {"type": "noul", "instructions": "是否需要加急处理？"}
    }
  }'
```

更多请求示例（含图像输入、assets 多图分题引用）参见 [决策模型 API](../../raw/model-api-reference/decision-model/decision-model-api.md)。

## 限制与注意事项

| 约束项 | 限制值 |
|--------|--------|
| 单次请求问题数上限 | 16 |
| choice 选项数上限 | 255 |
| score 等级数范围 | 2–255（建议 3–7 级） |
| 超长 state | 超出上下文上限会被拒绝 |

**开发建议：**

- `choice` 类型建议提供全量选项并补 `other` 兜底，避免模型被迫在无匹配项中选择。
- `score` 等级建议 3–7 级且每级可清晰区分，过多等级会降低区分度。
- 图像 `data_base64` 字段不要带 `data:image/...;base64,` 前缀，否则返回 `IMAGE_BASE64_INVALID`；需要 Data URL 格式请改用 `url` 字段。
- `assets` 中图片对象的 `type` 字段必填（固定 `"image"`），缺失返回 `IMAGE_TYPE_INVALID`。
- 调用失败时 Python SDK 抛出 `DashScopeError`，Java SDK 抛出 `ApiException`。

## 来源文档

- [决策模型 API](../../raw/model-api-reference/decision-model/decision-model-api.md)


