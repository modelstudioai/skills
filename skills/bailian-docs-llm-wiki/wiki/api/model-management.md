# model management

百炼平台的模型管理 API 提供模型元数据查询、限流配额管理和业务空间授权控制三类能力。开发者可通过这些接口获取可用模型列表及其定价/上下文信息，设置和查询模型的请求频率与用量限制，以及管理业务空间对模型的推理、微调和部署权限。

## 核心功能概览

| 功能 | HTTP 方法 | 路径 | 说明 |
|------|-----------|------|------|
| 查询模型列表 | GET | `/api/v1/models` | 按作者、能力、特性等条件筛选模型 |
| 查询模型限额 | GET | `/api/v1/models/limits` | 获取账号级和业务空间级限流配额 |
| 更新模型限流 | POST | `/api/v1/models/limits` | 设置或清除 QPM/TPM 限制 |
| 查询模型授权 | GET | `/api/v1/models/permissions` | 查看可授权或已授权的模型及权限明细 |
| 更新模型授权 | POST | `/api/v1/models/permissions` | 逐模型授权或一键授权 |

所有接口均使用 `Authorization: Bearer <API_KEY>` 认证，请求地址格式为 `https://{WorkspaceId}.{region}.maas.aliyuncs.com/api/v1/...`（美国弗吉尼亚地域例外，使用 `dashscope-us.aliyuncs.com`）。

---

## 查询模型列表

通过 [查询模型列表](../../raw/model-api-reference/model-management/list-models.md) 接口获取平台可用模型的详细信息，包括模型 ID、能力标签、定价、上下文窗口长度和输入输出模态。

### 关键筛选参数

| 参数 | 类型 | 说明 |
|------|------|------|
| `name` | String | 模型名称模糊搜索 |
| `model` | String | 模型 ID 精确查询 |
| `providers` | Array[String] | 按模型作者筛选（如 `qwen`、`deepseek`、`zhipu-ai`） |
| `capabilities` | Array[String] | 按能力筛选：`TG`(文本生成)、`Reasoning`(深度思考)、`VU`(视觉理解)、`IG`(图片生成)、`VG`(视频生成)、`ASR`(语音识别)、`TTS`(语音合成) 等 |
| `features` | Array[String] | 按特性筛选：`function-calling`、`structured-outputs`、`web-search`、`cache`、`batch`、`fine-tuning` 等 |
| `context_window` | Integer | 返回上下文长度严格小于该值的模型 |
| `supports` | Array[String] | `inference`(默认) 或 `deploy` |
| `service_site` | String | 部署区域：`global`、`international`、`asia-pacific-china` 等 |

多个 `capabilities` 值以重复参数名方式传递（`capabilities=TG&capabilities=Reasoning`），表示 OR 关系。

### 返回结构要点

每个模型对象包含：
- **`model_info`**：`context_window`、`max_input_tokens`、`max_output_tokens`、`max_reasoning_tokens` 等字段，值为 `null` 表示无限制或不适用。
- **`prices`**：按计费区间分段返回，含 `type`（input_token/output_token）、`price`、`price_unit`。
- **`inference_metadata`**：输入输出模态（Text/Image/Audio/Video）。
- **`equivalent_snapshot`**：对应的快照模型 ID。

### 使用示例

```python
import os, dashscope

client = dashscope.Client(
    api_key=os.getenv('DASHSCOPE_API_KEY'),
    base_url="https://{WorkspaceId}.cn-beijing.maas.aliyuncs.com/api/v1",
)
resp = client.models.list(page_no=1, page_size=20)
print(resp.models)       # 当前页模型列表
print(resp.total_count)  # 符合条件的总数
```

> **注意**：DashScope Python SDK 2.x 的 `provider` 参数仅在客户端筛选当前页数据，返回对象的 `total_count` 仍为筛选前的总数。如需服务端精确筛选，请使用 HTTP API 的 `providers` 查询参数。

---

## 限流配额管理

### 查询限额

通过 [查询模型限额](../../raw/model-api-reference/model-management/list-quotas.md) 接口获取模型的请求频率和用量限制。返回两级配额：

- **`model_limit`**（账号级）：该模型在当前账号下的总限流上限。
- **`workspace_limit`**（业务空间级）：可为每个业务空间单独设置，但所有空间总和不能超过 `model_limit`。值为 `null` 表示未设置。

关键字段含义：

| 字段 | 说明 |
|------|------|
| `request_limit` + `request_limit_period` | 请求频率限制。period=60 即 RPM，period=1 即 QPS |
| `usage_limit` + `usage_limit_period` | Token 用量限制（如 TPM） |
| `async_user_queue_limit` | 异步任务排队数上限 |
| `async_user_concurrency_limit` | 异步任务最大并发数 |

### 更新限流

通过 [更新模型限流](../../raw/model-api-reference/model-management/update-model-rate-limits.md) 接口设置业务空间级别的 QPM/TPM。支持两种操作：

- **`OVERLAY`**（默认）：合并覆盖，只更新传入字段，未传字段保持原值。
- **`DELETE`**：删除该模型的全部限流配置，此时限流值字段必须为空。

每次请求可批量操作 1~200 个模型。

```bash
curl -X POST "https://{WorkspaceId}.cn-beijing.maas.aliyuncs.com/api/v1/models/limits" \
  -H "Authorization: Bearer $DASHSCOPE_API_KEY" \
  -H 'Content-Type: application/json' \
  -d '{
    "models": [{
      "model": "qwen-plus",
      "operation_type": "OVERLAY",
      "request_limit": 60,
      "request_limit_period": 60,
      "usage_limit": 100000,
      "usage_limit_period": 60
    }]
  }'
```

> **注意**：若需"只限 RPM、豁免 TPM"，需先 DELETE 再 OVERLAY 仅设置 request_limit，两步非原子操作，中间存在短暂无限制窗口。此外，不能在没有 QPM 的情况下单独设置 TPM，否则会返回 `InvalidParameter` 错误。

---

## 模型授权管理

### 查询授权

通过 [查询模型授权](../../raw/model-api-reference/model-management/list-model-permissions.md) 接口查看业务空间的模型权限状态。关键参数：

- `authorization_scope`：`AUTHORIZABLE`（可授权，默认）或 `AUTHORIZED`（已授权）。
- `action`：权限动作维度，当前仅支持 `INFERENCE`。

返回的权限明细包含三个布尔字段：`inference`（推理）、`fine_tune`（微调）、`deploy`（部署）。

### 更新授权

通过 [更新模型授权](../../raw/model-api-reference/model-management/update-model-permissions.md) 接口管理权限，支持两种模式：

**逐模型授权**（`access_all_entities` 为 `KEEP` 或不传）：
- `models` 数组必填，数量 1~20。
- 每个模型可独立设置 `inference`、`finetune`、`deploy` 为 `true`/`false`，不传则保持现状。

**一键授权**：
- `access_all_entities=OPEN`：授权当前空间全部推理模型（含后续新增模型）。
- `access_all_entities=CLOSE`：取消一键授权并清空历史推理授权。

```bash
# 一键授权所有推理模型
curl -X POST "https://{WorkspaceId}.cn-beijing.maas.aliyuncs.com/api/v1/models/permissions" \
  -H "Authorization: Bearer $DASHSCOPE_API_KEY" \
  -H 'Content-Type: application/json' \
  -d '{"access_all_entities": "OPEN"}'
```

> **注意**：更新授权接口的请求体中微调权限字段名为 `finetune`（无下划线），而查询授权接口返回的字段名为 `fine_tune`（有下划线），开发时需注意区分。

---

## 通用约定与限制

- **分页**：所有查询接口支持 `page_no`（从 1 开始）和 `page_size`（默认 20），通过响应中的 `total` 判断是否读完。
- **地域支持**：华北2（北京）、新加坡、中国香港、日本（东京）、德国（法兰克福）、美国（弗吉尼亚）。更新限流和更新授权接口目前文档仅列出北京地域 Endpoint。
- **错误处理**：所有接口统一返回 `code`/`message`/`success` 结构，成功时 `code` 和 `message` 为 `null`。失败时参考平台错误码文档排查。
- **批量上限**：更新限流单次最多 200 个模型，更新授权单次最多 20 个模型。

## 来源文档

- [查询模型列表](../../raw/model-api-reference/model-management/list-models.md)
- [查询模型限额](../../raw/model-api-reference/model-management/list-quotas.md)
- [更新模型限流](../../raw/model-api-reference/model-management/update-model-rate-limits.md)
- [查询模型授权](../../raw/model-api-reference/model-management/list-model-permissions.md)
- [更新模型授权](../../raw/model-api-reference/model-management/update-model-permissions.md)


