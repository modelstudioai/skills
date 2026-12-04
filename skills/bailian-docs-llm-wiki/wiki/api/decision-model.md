# decision model

决策模型（decision-model）是百炼提供的结构化判定模型，通过 `POST /compatible-mode/v1/systemone` 接口一次前向即返回分类、是非判断、量表评分及其概率分布与置信度，**不生成文本**。由于延迟与成本与输出长度无关，它适合工单分流、内容审核、智能体路由与结果校验等高频、低延迟的决策场景。完整接口定义见 [决策模型 API](../../raw/model-api-reference/decision-model/decision-model-api.md)。

## 支持的模型与能力

| 模型名 | 说明 | 上下文上限 |
| --- | --- | --- |
| `decision-model` | 正式版，支持图像输入（`image` / `images` / `assets`） | 268,288 Token |
| `decision-model-preview` | 预览版，计划 2026 年 12 月 14 日下线 | 65,536 Token |

> **注意**：`decision-model-preview` 已公告下线（2026-12-14），新接入请直接使用 `decision-model`；两者上下文上限差异较大，迁移时需重新评估 `state` 长度。

支持三类 typed 问题（同一次请求可混合提交）：

- `choice`：多选一分类，返回选中项、概率分布与置信度。
- `noul`：是否判断（true / false），返回概率分布。
- `score`：有序量表评分，返回等级、概率分布与置信度。

正式版支持图像输入，三种互斥形态：

- `image`：单图，对全部问题可见。
- `images`：多图数组，全部图片对全部问题可见，无法按题分配。
- `assets`：`asset_id → 图片对象` 映射，按引用位置决定作用域——写在 `state` 中共享给所有问题，写在某题的 `instructions` / `criteria` 中则仅对该题可见，适合「多图 + 每题各看一张」的场景。

## 关键参数

请求头：`Content-Type: application/json`、`Authorization: Bearer $DASHSCOPE_API_KEY`。

请求体主要字段（详见 [决策模型 API](../../raw/model-api-reference/decision-model/decision-model-api.md)）：

| 参数 | 类型 | 必选 | 说明 |
| --- | --- | --- | --- |
| `model` | String | 是 | `decision-model` 或 `decision-model-preview` |
| `state` | String / Object / Array | 是 | 待决策的业务状态（工单文本、对话或结构化对象，对象会被序列化） |
| `questions` | Object | 是 | 问题表，key 为自定义问题 id，value 为问题对象 |
| `image` / `images` / `assets` | Object / Array / Object | 否 | 图像输入，三者最多出现一个（显式 `null` 也算出现） |

问题对象字段：

- `type`（必选）：`choice` / `noul` / `score`。
- `instructions`（可选）：问题描述或评判标准，可为字符串、对象或数组；使用 `assets` 时可在字符串中引用 asset ID 绑定图片。
- `criteria`（视类型）：
  - `choice`：选项名 → 选项描述映射，1–255 项，建议给出全量选项并补 `other` 兜底。
  - `noul`：可选 `{"true": …, "false": …}` 描述。
  - `score`：从低到高的等级描述数组，2–255 级，建议 3–7 级且每级语义可清晰区分。

图像对象字段：

- `url`：可公开访问的 HTTP/HTTPS URL，或 `data:image/png;base64,...` 形式的 Data URL（MIME 需与文件一致）。
- `data_base64`：**纯 Base64**，不带 Data URL 前缀。
- `type`：固定 `image`；在 `image` / `images` 中可省略，在 `assets` 中必填。
- `url` 与 `data_base64` 必须恰好一个非空；不接受未定义字段（历史字段 `format` 可携带但被忽略，实际格式按字节判定）。

## 使用方式

### 前提条件

创建 API Key 并配置到环境变量 `DASHSCOPE_API_KEY`。编码前可先在 Playground 选择预设场景（客服对话判断、Agent 完成度核验、工单分流、内容审核、Agent 任务路由、医疗导诊辅助）试跑，观察判定结果、概率分布与 Token 用量。

### 请求地址

将 `{WorkspaceId}` 替换为业务空间 ID：

```
https://{WorkspaceId}.cn-beijing.maas.aliyuncs.com/compatible-mode/v1/systemone
```

其他地域将域名段替换为 `ap-southeast-1`（新加坡）、`us-east-1`、`eu-central-1`、`ap-northeast-1`、`cn-hongkong`。

> **注意**：美国（弗吉尼亚）、德国（法兰克福）、日本（东京）、中国香港地域仅支持正式版 `decision-model`。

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

本地图片可读取字节后转 Base64，以 `{"url": "data:image/png;base64,<...>"}` 传入；多图改用 `images: [{"url": ...}, ...]`。混合问题示例：同一请求中用 `choice` 识别错误码、`noul` 判断是否需要升级、`score` 评估严重程度。

### SDK 调用

- **Python**：DashScope SDK ≥ 2.0.1，使用 `client.decision.create(model=..., state=..., questions=...)`，SDK 按业务空间与地域自动拼接端点；失败抛出 `DashScopeError`。安装：`pip install -U "dashscope>=2.0.1"`。
- **Python 图像输入**：需 SDK ≥ 2.1.0，`image` / `images` / `assets` 尚未成为具名参数，通过 `extra_body={"image": {...}}` 透传。
- **Java**：DashScope SDK ≥ 2.23.3（`com.alibaba:dashscope-sdk-java`），使用 `DecisionModel.call`，失败抛出 `ApiException`。

> **注意**：Java SDK 暂不支持图像输入，需要图像能力时请使用 HTTP 调用；Python 侧文本调用的最低版本（2.0.1）与图像调用（2.1.0）不同，升级时勿混淆。

响应中可读取 `answers.<question_id>.choice` 等判定结果，以及 `usage.input_tokens`、`latency_ms` 等用量与耗时信息。

## 限制与注意事项

- **问题数上限 16**，延迟随问题数近线性增长；高频链路建议按业务拆分请求或精简问题。
- `choice` 选项 ≤ 255；`score` 等级 2–255（推荐 3–7 级）。
- `state` 超过模型上下文上限会被直接拒绝（正式版 268,288 Token，预览版 65,536 Token）。
- `image` / `images` / `assets` 互斥，三者最多出现一个，显式传 `null` 也视为「出现」。
- `image` / `images` 中的图片对全部问题可见，无法限定某题只看某图；需要按题隔离图片时必须使用 `assets`。
- 图像 URL 由服务端实际下载，重定向逐跳重新校验协议，禁止跳转到 FTP 等非 HTTP(S) 协议。
- 常见图像相关错误码：`IMAGE_BASE64_INVALID`（`data_base64` 带了 Data URL 前缀）、`IMAGE_TYPE_INVALID`（`assets` 中缺少 `type`）、`IMAGE_SOURCE_INVALID`（`url` 与 `data_base64` 非恰好一个非空）、`INVALID_FIELD`（图片对象含未定义字段）。
- 模型不生成文本，不要期望解释性输出；需要理由时应在 `instructions` / `criteria` 中把判定标准写清楚，或另行调用文本模型。

更多参数细节、错误码与完整示例参见 [决策模型 API](../../raw/model-api-reference/decision-model/decision-model-api.md)。

## 来源文档

- [决策模型 API](../../raw/model-api-reference/decision-model/decision-model-api.md)


