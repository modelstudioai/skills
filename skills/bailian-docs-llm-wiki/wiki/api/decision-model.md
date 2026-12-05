# decision model

决策模型（decision-model）是百炼平台提供的结构化决策服务，通过 TypeSafe System One 协议一次前向返回分类、评分与是非判断及其概率分布和置信度，**不生成文本**。适用于工单分流、内容审核、智能体路由与结果校验等高频低延迟场景。本文汇总模型能力、接口参数、调用方式与使用限制，详细接口定义见 [决策模型 API](../../raw/model-api-reference/decision-model/decision-model-api.md)。

## 支持的模型与功能

根据 [决策模型](../../raw/model-api-reference/decision-model.md) 总览，当前提供两个模型版本：

| 模型名 | 说明 | 上下文上限 |
| --- | --- | --- |
| `decision-model` | 正式版，支持图像输入，多地域可用 | 268,288 Token |
| `decision-model-preview` | 预览版，即将下线 | 65,536 Token |

> **注意**：`decision-model-preview` 将于 **2026 年 12 月 14 日下线**，请尽快迁移至正式版 `decision-model`。两者上下文上限差异较大（65K vs 268K），迁移时需注意长文本兼容性。

### 问题类型

每次请求可携带最多 **16 个问题**，支持三种类型：

- **`choice`**（多选一）：从给定选项中选出最匹配项，选项数 ≤ 255，建议补充 `other` 兜底。返回选中项及置信度。
- **`noul`**（是否判断）：返回 true/false 判定及概率分布。
- **`score`**（有序量表）：按等级打分，等级数 2–255（建议 3–7 级且每级可清晰区分）。返回评分及置信度。

### 图像输入（仅正式版）

正式版支持三种互斥的图像传入方式：

| 参数 | 说明 | 作用域 |
| --- | --- | --- |
| `image` | 单图对象 | 全部问题可见 |
| `images` | 多图数组 | 全部问题可见 |
| `assets` | asset ID → 图片映射 | 按引用位置决定：写在 `state` 中共享全部题目，写在某题 `instructions`/`criteria` 中仅该题可见 |

三者最多出现一个（显式 `null` 也算出现）。图片来源支持 HTTP/HTTPS URL 或纯 Base64（`data_base64` 字段不带 Data URL 前缀；带前缀请用 `url` 字段传 Data URL）。

## 关键参数

完整参数定义参见 [决策模型 API](../../raw/model-api-reference/decision-model/decision-model-api.md)，核心字段如下：

| 参数 | 类型 | 必选 | 说明 |
| --- | --- | --- | --- |
| `model` | String | 是 | `decision-model` 或 `decision-model-preview` |
| `state` | String/Object/Array | 是 | 待决策的业务状态（工单文本、对话、结构化对象等） |
| `questions` | Object | 是 | key 为自定义问题 ID，value 含 `type`、`instructions`、`criteria` |
| `image` / `images` / `assets` | Object/Array | 否 | 图像输入，三者互斥 |

**Header 要求**：`Content-Type: application/json`，`Authorization: Bearer $DASHSCOPE_API_KEY`。

## 使用方式

### 请求地址

```
POST https://{WorkspaceId}.<region>.maas.aliyuncs.com/compatible-mode/v1/systemone
```

将 `{WorkspaceId}` 替换为业务空间 ID。可用地域：华北2（北京）、新加坡；正式版额外支持美国（弗吉尼亚）、德国（法兰克福）、日本（东京）、中国香港。

### SDK 调用

- **Python**：DashScope SDK ≥ 2.0.1，调用 `client.decision.create()`；图像输入需 ≥ 2.1.0，通过 `extra_body` 透传 `image`/`images`/`assets`。
- **Java**：DashScope SDK ≥ 2.23.3，调用 `DecisionModel.call()`。**Java SDK 暂不支持图像输入**，需使用 HTTP 调用。

### 快速示例（curl）

```bash
curl -sS -X POST https://{WorkspaceId}.cn-beijing.maas.aliyuncs.com/compatible-mode/v1/systemone \
  -H "Authorization: Bearer $DASHSCOPE_API_KEY" \
  -H 'Content-Type: application/json' \
  -d '{
    "model": "decision-model",
    "state": "用户反馈订单迟迟未发货，已等待7天。",
    "questions": {
      "category": {
        "type": "choice",
        "instructions": "工单属于哪个类别？",
        "criteria": {"logistics": "物流问题", "refund": "退款", "other": "其他"}
      },
      "urgent": {"type": "noul", "instructions": "是否需要加急处理？"},
      "severity": {
        "type": "score",
        "instructions": "问题严重程度",
        "criteria": ["轻微", "一般", "严重", "紧急"]
      }
    }
  }'
```

### 在线体验

编写代码前可通过 [Playground](https://bailian.console.aliyun.com/systemone_playground) 选择预设场景（客服对话判断、Agent 完成度核验、工单分流、内容审核等）在线试用。

## 限制和注意事项

- **问题数上限 16**，延迟随问题数近线性增长，按需精简。
- `choice` 选项 ≤ 255；`score` 等级 2–255。
- 超长 `state` 会被拒绝，注意各版本上下文上限差异。
- `image.data_base64` 必须是纯 Base64，带 `data:image/...;base64,` 前缀会返回 `IMAGE_BASE64_INVALID`。
- `assets` 中的图片对象必须包含 `type: "image"`，缺失返回 `IMAGE_TYPE_INVALID`；不接受未定义字段（历史字段 `format` 可携带但值被忽略）。
- 图片 URL 服务端会实际下载，跳转逐跳校验协议，禁止跳转到 FTP 等非 HTTP(S) 协议。
- 由于不生成文本，延迟与成本与输出长度无关，适合对延迟敏感的高频调用场景。
- 模型能力、价格与限流详情参见 [决策模型](../../raw/model-api-reference/decision-model.md) 中链接的模型信息页。

## 来源文档

- [决策模型](../../raw/model-api-reference/decision-model.md) · [官网](https://help.aliyun.com/zh/model-studio/decision-model)
- [决策模型 API](../../raw/model-api-reference/decision-model/decision-model-api.md) · [官网](https://help.aliyun.com/zh/model-studio/decision-model-api)



