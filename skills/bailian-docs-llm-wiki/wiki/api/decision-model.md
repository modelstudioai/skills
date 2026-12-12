# decision model

决策模型（decision-model）是百炼提供的结构化决策模型，通过 TypeSafe System One 协议在一次前向计算中同时返回分类、评分、是非判断及其概率分布与置信度，**不生成文本**。由于延迟与成本与输出长度无关，它适合工单分流、内容审核、智能体路由、结果校验等高频结构化决策场景。调用入口为 `POST /compatible-mode/v1/systemone`，详见 [决策模型 API](../../raw/model-api-reference/decision-model/decision-model-api.md)。

## 支持的模型

| 模型名 | 说明 | 上下文上限 |
| --- | --- | --- |
| `decision-model` | 正式版，支持文本与图像输入 | 268,288 Token |
| `decision-model-preview` | 预览版，2026 年 12 月 14 日下线 | 65,536 Token |

模型能力、价格与限流等信息见 [决策模型](../../raw/model-api-reference/decision-model.md) 中指向的模型信息页。

> **注意**：`decision-model-preview` 已公告下线（2026-12-14），且不支持图像输入、上下文上限仅为正式版的约 1/4。新接入请直接使用 `decision-model`。

## 请求端点

请求地址需将 `{WorkspaceId}` 替换为业务空间 ID：

```
https://{WorkspaceId}.<region-domain>/compatible-mode/v1/systemone
```

| 地域 | region-domain | 可用模型 |
| --- | --- | --- |
| 华北2（北京） | `cn-beijing.maas.aliyuncs.com` | 全部 |
| 新加坡 | `ap-southeast-1.maas.aliyuncs.com` | 全部 |
| 美国（弗吉尼亚） | `us-east-1.maas.aliyuncs.com` | 仅 `decision-model` |
| 德国（法兰克福） | `eu-central-1.maas.aliyuncs.com` | 仅 `decision-model` |
| 日本（东京） | `ap-northeast-1.maas.aliyuncs.com` | 仅 `decision-model` |
| 中国香港 | `cn-hongkong.maas.aliyuncs.com` | 仅 `decision-model` |

Header：`Content-Type: application/json`、`Authorization: Bearer $DASHSCOPE_API_KEY`。

## 关键参数

### 顶层参数

| 参数 | 类型 | 必选 | 说明 |
| --- | --- | --- | --- |
| `model` | String | 是 | `decision-model` / `decision-model-preview` |
| `state` | String / Object / Array | 是 | 待决策的业务状态（工单文本、对话、结构化对象；对象会被序列化后送入模型） |
| `questions` | Object | 是 | 问题表，key 为自定义问题 id，value 为问题对象 |
| `image` | Object | 否 | 单图输入，对全部问题可见 |
| `images` | Array\<Object\> | 否 | 多图输入，非空数组，全部图片对全部问题可见 |
| `assets` | Object | 否 | asset ID → 图片对象映射，按引用位置决定作用域 |

`image` / `images` / `assets` **三者互斥，最多出现一个**（显式 `null` 也算出现）。

### 问题对象

| 字段 | 类型 | 说明 |
| --- | --- | --- |
| `type` | String | 必选：`choice`（多选一）、`noul`（是否判断）、`score`（有序量表） |
| `instructions` | String / Object / Array | 可选，问题描述或评判标准；使用 `assets` 时可在字符串中引用 asset ID，将图片绑定到本题 |
| `criteria` | Object / Array | `choice`：选项名 → 描述映射（1–255 项，建议补 `other` 兜底）；`noul`：可选 `{"true":…, "false":…}`；`score`：从低到高的等级描述数组（2–255 级，建议 3–7 级） |

返回结果中，`choice` 与 `score` 额外返回置信度，所有类型均返回概率分布。

### 图像输入

图片对象字段：

- `url`：可公开访问的 HTTP/HTTPS URL，或 `data:image/png;base64,...` 形式的 Data URL（MIME 需与实际图像一致）。服务端会实际下载，重定向逐跳校验协议，禁止跳转到 FTP 等非 HTTP(S) 协议。
- `data_base64`：**纯 Base64**，不带 `data:image/...;base64,` 前缀；带前缀返回 `IMAGE_BASE64_INVALID`，Data URL 请改用 `url`。
- `type`：固定 `image`。在 `image` / `images` 中可省略，在 `assets` 中必填（缺失返回 `IMAGE_TYPE_INVALID`）。

`url` 与 `data_base64` 必须恰好一个非空，否则返回 `IMAGE_SOURCE_INVALID`；传入未定义字段返回 `INVALID_FIELD`（历史字段 `format` 可携带但被忽略，实际格式按字节判定）。

**`assets` 的作用域规则**（与 `image` / `images` 的核心差别）：图片不会自动对所有问题可见，而是按 asset ID 被引用的位置决定——写在 `state` 中共享给全部题目，写在某题的 `instructions` / `criteria` 中则只属于该题。由此可实现「多张图 + 每题各看一张」，避免无关图片进入每题上下文。

## 使用方式

### 前提条件

创建 API Key 并配置到环境变量 `DASHSCOPE_API_KEY`。编写代码前可先在 [System One Playground](https://bailian.console.aliyun.com/systemone_playground) 用预设场景（客服对话判断、Agent 完成度核验、工单分流、内容审核、Agent 任务路由、医疗导诊辅助）验证效果，查看判断结果、概率分布与 Token 用量。

### HTTP 调用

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

一次请求可混合三种题型，例如工单场景中同时提问 `error_code`（choice）、`escalate`（noul）、`severity`（score）。完整示例（含 Base64 图片、双截图 `assets` 场景）见 [决策模型 API](../../raw/model-api-reference/decision-model/decision-model-api.md)。

### Python SDK

- 文本决策：DashScope Python SDK **2.0.1 及以上**，`client.decision.create`，SDK 按业务空间与地域自动拼接端点。安装：`pip install -U "dashscope>=2.0.1"`。
- 图像输入：需 **2.1.0 及以上**，且 `image` / `images` / `assets` 尚未成为具名参数，需经 `extra_body` 透传。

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

### Java SDK

DashScope Java SDK **2.23.3 及以上**，`DecisionModel.call`，Maven 坐标 `com.alibaba:dashscope-sdk-java`。

> **注意**：Java SDK 暂不支持图像输入，需要图像决策时请使用 HTTP 调用。

### 错误处理

调用失败时 Python SDK 抛出 `DashScopeError`，Java SDK 抛出 `ApiException`。

## 限制与注意事项

- **问题数上限 16**，延迟随问题数近线性增长；高频场景应控制单次请求的问题数量。
- `choice` 选项 ≤ 255；`score` 等级 2–255（建议 3–7 级且每级语义可清晰区分）。
- 上下文上限：`decision-model` 268,288 Token，`decision-model-preview` 65,536 Token，超长 `state` 会被直接拒绝。
- `choice` 建议给出全量选项并补 `other` 兜底，避免模型被迫在不完备选项中强选。
- 图像输入仅正式版 `decision-model` 支持；`image` / `images` / `assets` 互斥。
- `images` 无法指定「某题只看某张图」，需要按题绑定图片时必须使用 `assets`。
- 图像 URL 必须可公开访问，重定向链中任一跳为非 HTTP(S) 协议都会被拒绝。

> **注意**：总览页 [决策模型](../../raw/model-api-reference/decision-model.md) 仅描述分类、评分、是非判断三类文本决策能力，未提及图像输入；图像相关能力与约束以 API 参考文档为准。

## 来源文档

- [决策模型](../../raw/model-api-reference/decision-model.md) · [官网](https://help.aliyun.com/zh/model-studio/decision-model)
- [决策模型 API](../../raw/model-api-reference/decision-model/decision-model-api.md) · [官网](https://help.aliyun.com/zh/model-studio/decision-model-api)


