# decision model

决策模型（decision-model）是阿里云百炼提供的结构化决策服务，通过 TypeSafe System One 协议一次前向返回分类、评分与是非判断及其概率分布和置信度，不生成文本。适用于工单分流、内容审核、智能体路由与结果校验等高频低延迟场景。详见 [决策模型](../../raw/model-api-reference/decision-model.md) 总览页。

## 支持的模型

| 模型名 | 说明 |
|---|---|
| `decision-model` | 正式版，上下文上限 268,288 Token，支持图像输入 |
| `decision-model-preview` | 预览版，上下文上限 65,536 Token，**2026-12-14 下线** |

> **注意**：`decision-model-preview` 已公告下线日期，新项目应直接使用 `decision-model`。两版本上下文长度差异显著（268K vs 65K），迁移时需关注长文本截断问题。

## 核心功能与问题类型

单次请求携带业务 `state` 和若干 typed 问题，模型对每个问题独立返回判定结果。支持三种问题类型：

| type | 用途 | criteria 格式 | 返回内容 |
|---|---|---|---|
| `choice` | 多选一分类 | `{选项名: 描述}` 映射，1–255 项 | 选中选项 + 概率分布 + 置信度 |
| `noul` | 是否判断 | 可选 `{"true":…, "false":…}` | true/false + 概率分布 |
| `score` | 有序量表评分 | 从低到高的等级描述数组，2–255 级（建议 3–7） | 选中等级 + 概率分布 + 置信度 |

详细参数定义参见 [决策模型 API](../../raw/model-api-reference/decision-model/decision-model-api.md)。

## 关键参数

### 请求结构

```json
{
  "model": "decision-model",
  "state": "待决策的业务状态（字符串/对象/数组）",
  "questions": {
    "<question_id>": {
      "type": "choice | noul | score",
      "instructions": "问题描述或评判标准",
      "criteria": "..."
    }
  }
}
```

### 图像输入（仅正式版）

三种互斥方式，每次请求最多使用一种：

| 参数 | 作用域 | 说明 |
|---|---|---|
| `image` | 全部问题可见 | 单图，`url` 或 `data_base64` 二选一 |
| `images` | 全部问题可见 | 多图数组，元素格式同 `image` |
| `assets` | 按引用位置决定 | asset ID → 图片对象映射；写在 `state` 中共享全部题目，写在某题 `instructions`/`criteria` 中仅该题可见 |

`assets` 模式适合「多张图 + 每道题各看一张」的场景，避免无关图片污染上下文。

### 接口限制

- 问题数上限：**16**（延迟随问题数近线性增长）
- `choice` 选项 ≤ 255
- `score` 等级 2–255（建议 3–7 级且每级可清晰区分）
- 超长 `state` 会被拒绝

## 使用方式

### Endpoint

```
POST https://{WorkspaceId}.<region>.maas.aliyuncs.com/compatible-mode/v1/systemone
```

支持地域：华北2（北京）、新加坡、美国（弗吉尼亚）、德国（法兰克福）、日本（东京）、中国香港。其中海外及港澳地域仅支持 `decision-model` 正式版。

### SDK 调用

**Python**（DashScope SDK ≥ 2.0.1）：

```python
import dashscope, os

client = dashscope.Client(
    api_key=os.getenv("DASHSCOPE_API_KEY"),
    workspace="{WorkspaceId}",
    region="cn-beijing",
)
result = client.decision.create(
    model="decision-model",
    state="用户投诉物流超时三天未送达",
    questions={
        "category": {
            "type": "choice",
            "instructions": "工单属于哪个类别？",
            "criteria": {"logistics": "物流问题", "refund": "退款", "other": "其他"}
        },
        "urgent": {"type": "noul", "instructions": "是否需要加急处理？"}
    },
)
print(result.answers["category"].choice)  # 选中选项
```

图像输入需 SDK ≥ 2.1.0，通过 `extra_body` 透传：

```python
result = client.decision.create(
    ...,
    extra_body={"image": {"url": "https://example.com/screenshot.png"}},
)
```

**Java**（DashScope SDK ≥ 2.23.3）：使用 `DecisionModel.call`，Maven 坐标 `com.alibaba:dashscope-sdk-java`。Java SDK 暂不支持图像输入，需改用 HTTP 调用。

### curl 示例

```bash
curl -X POST https://{WorkspaceId}.cn-beijing.maas.aliyuncs.com/compatible-mode/v1/systemone \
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

更多请求示例与 assets 用法参见 [决策模型 API](../../raw/model-api-reference/decision-model/decision-model-api.md) 原文。

## 限制与注意事项

1. **不生成文本**：输出仅为结构化判定结果，延迟和成本与输出长度无关，但不适用于需要自然语言解释的场景。
2. **图像字段校验严格**：`data_base64` 必须是纯 Base64（不带 Data URL 前缀），否则返回 `IMAGE_BASE64_INVALID`；`assets` 中 `type` 字段必填，缺失返回 `IMAGE_TYPE_INVALID`。
3. **互斥约束**：`image`、`images`、`assets` 三者最多出现一个，显式传 `null` 也算占用。
4. **SDK 版本要求**：Python 基础调用 ≥ 2.0.1，图像输入 ≥ 2.1.0；Java ≥ 2.23.3 且不支持图像。
5. **在线体验**：编写代码前可通过 [Playground](https://bailian.console.aliyun.com/systemone_playground) 选择预设场景快速验证效果。

> **注意**：[决策模型](../../raw/model-api-reference/decision-model.md) 总览页提及的模型信息链接指向上下文限制与价格详情，实际开发时应以该页面公布的最新限流与计费为准，preview 版与正式版配额可能不同。

## 来源文档

- [决策模型](../../raw/model-api-reference/decision-model.md) · [官网](https://help.aliyun.com/zh/model-studio/decision-model)
- [决策模型 API](../../raw/model-api-reference/decision-model/decision-model-api.md) · [官网](https://help.aliyun.com/zh/model-studio/decision-model-api)


