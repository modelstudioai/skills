# model management

百炼平台的模型管理 API 提供对业务空间内模型的查询、限流配额管理和授权控制能力。开发者可通过 HTTP API 或 DashScope SDK 获取可用模型列表及其定价与上下文信息，按账号级和业务空间级设置请求频率与用量限制，并管理模型的推理、微调和部署权限。所有接口均通过 Bearer Token（API Key）认证，支持多地域部署。

## 功能概览

模型管理包含五个核心接口：

| 功能 | 方法 | 路径 | 说明 |
|------|------|------|------|
| [查询模型列表](../../raw/model-api-reference/model-management/list-models.md) | GET | `/api/v1/models` | 按作者、能力、特性等条件筛选模型，获取定价和上下文长度 |
| [查询模型限额](../../raw/model-api-reference/model-management/list-quotas.md) | GET | `/api/v1/models/limits` | 查询账号级和业务空间级的 RPM/TPM 及异步任务并发限制 |
| [更新模型限流](../../raw/model-api-reference/model-management/update-model-rate-limits.md) | POST | `/api/v1/models/limits` | 合并覆盖或删除指定模型的限流配额 |
| [查询模型授权](../../raw/model-api-reference/model-management/list-model-permissions.md) | GET | `/api/v1/models/permissions` | 查询可授权或已授权的模型及权限明细 |
| [更新模型授权](../../raw/model-api-reference/model-management/update-model-permissions.md) | POST | `/api/v1/models/permissions` | 逐模型授权或一键授权全部推理模型 |

## 请求地址与认证

所有接口的 Endpoint 格式为 `https://{WorkspaceId}.{region}.maas.aliyuncs.com/api/v1/...`，将 `{WorkspaceId}` 替换为业务空间 ID。支持的地域包括：

- 华北2（北京）：`cn-beijing`
- 新加坡：`ap-southeast-1`
- 日本（东京）：`ap-northeast-1`
- 德国（法兰克福）：`eu-central-1`
- 美国（弗吉尼亚）：使用独立域名 `dashscope-us.aliyuncs.com`

认证方式统一为请求头 `Authorization: Bearer <API_KEY>`，API Key 在百炼控制台对应地域的业务空间中获取。

> **注意**：更新模型限流和更新模型授权的文档示例中使用了 `https://dashscope.aliyuncs.com/api/v1/...` 作为请求地址，但请求说明表格中仅列出华北2（北京）的 `{WorkspaceId}.cn-beijing.maas.aliyuncs.com` 格式。实际调用时应以带 WorkspaceId 的地域化 Endpoint 为准。

## 查询模型列表

### 关键筛选参数

| 参数 | 类型 | 说明 |
|------|------|------|
| `name` | String | 模型名称模糊搜索 |
| `model` | String | 模型 ID 精确查询 |
| `providers` | Array[String] | 按模型作者筛选，如 `qwen`、`deepseek`、`zhipu-ai` |
| `capabilities` | Array[String] | 按能力筛选：`TG`(文本生成)、`Reasoning`(深度思考)、`VU`(视觉理解)、`IG`(图片生成)、`VG`(视频生成)、`ASR`、`TTS` 等 |
| `features` | Array[String] | 按特性筛选：`function-calling`、`structured-outputs`、`web-search`、`batch`、`fine-tuning` 等 |
| `context_window` | Integer | 返回上下文长度严格小于该值的模型 |
| `service_site` | String | 部署区域：`global`、`international`、`asia-pacific-china` 等 |
| `supports` | Array[String] | 应用场景：`inference`(默认)、`deploy` |
| `page_no` / `page_size` | Integer | 分页，默认第 1 页、每页 20 条 |

数组参数通过重复参数名传递，如 `capabilities=TG&capabilities=Reasoning`。

### 返回结构要点

每个模型对象包含：
- `model`：模型 ID，用于推理调用
- `capabilities` / `features`：能力与特性标签
- `prices`：分段计费信息，含输入/输出单价及计费区间
- `model_info`：`context_window`、`max_input_tokens`、`max_output_tokens`、`max_reasoning_tokens` 等上下文限制
- `inference_metadata`：输入输出模态（Text / Image / Audio / Video）
- `inference_offline_info`：预计下线时间（如有）

### 调用示例

```bash
curl --get "https://{WorkspaceId}.cn-beijing.maas.aliyuncs.com/api/v1/models" \
    -H "Authorization: Bearer $DASHSCOPE_API_KEY" \
    -d "capabilities=TG" \
    -d "features=function-calling" \
    -d "page_no=1&page_size=20"
```

Python SDK：

```python
import dashscope, os

client = dashscope.Client(
    api_key=os.getenv('DASHSCOPE_API_KEY'),
    base_url="https://{WorkspaceId}.cn-beijing.maas.aliyuncs.com/api/v1",
)
resp = client.models.list(page_no=1, page_size=20)
print(resp.models, resp.total_count)
```

> **注意**：DashScope Python SDK 2.x 的 `provider` 参数仅在客户端对当前页做筛选，返回的 `total_count` 仍为筛选前总数。如需服务端精确筛选，请使用 HTTP API 的 `providers` 参数。

## 限流配额管理

### 查询限额

GET `/api/v1/models/limits` 返回每个模型的两级限流：

- **`model_limit`**（账号级）：该模型在整个账号下的总上限
- **`workspace_limit`**（业务空间级）：单独为某业务空间设置的限制，所有空间总和不得超过 `model_limit`

限流字段含义：

| 字段 | 说明 |
|------|------|
| `request_limit` | 请求次数上限 |
| `request_limit_period` | 周期（秒），`60`=RPM，`1`=QPS |
| `usage_limit` | Token 用量上限，`null` 表示无限制 |
| `usage_limit_field` | 用量类型，如 `total_tokens` |
| `usage_limit_period` | 用量周期（秒） |
| `async_user_queue_limit` | 异步任务排队上限 |
| `async_user_concurrency_limit` | 异步任务最大并发数 |

### 更新限流

POST `/api/v1/models/limits`，Body 中传入 `models` 数组（1~200 项），每项支持两种操作：

- **`OVERLAY`**（默认）：合并覆盖，只更新传入字段，未传字段保持原值
- **`DELETE`**：删除该模型的全部限流设置，此时限流值字段必须为空

```json
{
  "models": [
    {
      "model": "qwen-plus",
      "operation_type": "OVERLAY",
      "request_limit": 60,
      "request_limit_period": 60,
      "usage_limit": 100000,
      "usage_limit_period": 60
    }
  ]
}
```

**TPM 豁免场景**：若需只设 RPM 而不限 TPM，需先 DELETE 清除全部限流，再 OVERLAY 仅设置 `request_limit`。两步非原子操作，中间存在短暂无限制窗口。

> **注意**：不能在没有 QPM 限制的情况下单独设置 TPM，否则会返回 `InvalidParameter` 错误。必须先设置 QPM 或同时设置两者。

## 模型授权管理

### 查询授权

GET `/api/v1/models/permissions` 支持以下筛选：

- `authorization_scope`：`AUTHORIZABLE`（可授权，默认）或 `AUTHORIZED`（已授权）
- `action`：权限动作维度，当前仅支持 `INFERENCE`

返回每个模型的权限明细：`inference`（推理）、`fine_tune`（微调）、`deploy`（部署），均为 Boolean。

### 更新授权

POST `/api/v1/models/permissions` 支持两种模式：

**逐模型授权**（`access_all_entities` 为 `KEEP` 或不传）：

```json
{
  "models": [
    {"model": "qwen-plus", "inference": true, "finetune": true, "deploy": false},
    {"model": "qwen-max", "inference": true}
  ]
}
```

`models` 数组最多 20 项。每个权限字段传 `true` 授权、`false` 取消、不传保持不变。

**一键授权**：

```json
{"access_all_entities": "OPEN"}
```

- `OPEN`：授权当前空间全部推理模型（含后续新增模型自动授权）
- `CLOSE`：取消一键授权并清空历史推理授权记录

> **注意**：更新模型授权的请求参数表中微调字段名为 `finetune`，但请求示例中使用的是 `fine_tune`；查询模型授权返回的字段名为 `fine_tune`。开发时请以实际接口行为为准，建议两种写法都做兼容测试。

## 通用约定

- **分页**：所有查询接口默认 `page_no=1`、`page_size=20`，通过响应中的 `total` 判断是否还有后续页。
- **错误处理**：成功时 `code` 和 `message` 为 `null`，`success` 为 `true`；失败时返回具体错误码和信息。
- **SDK 差异**：DashScope Python SDK 2.x 返回对象的总数字段为 `total_count`，HTTP API 返回 `output.total`，语义相同。

## 来源文档

- [模型管理](../../raw/model-api-reference/model-management.md) · [官网](https://help.aliyun.com/zh/model-studio/model-management)
- [查询模型列表](../../raw/model-api-reference/model-management/list-models.md) · [官网](https://help.aliyun.com/zh/model-studio/list-models)
- [查询模型限额](../../raw/model-api-reference/model-management/list-quotas.md) · [官网](https://help.aliyun.com/zh/model-studio/list-quotas)
- [更新模型限流](../../raw/model-api-reference/model-management/update-model-rate-limits.md) · [官网](https://help.aliyun.com/zh/model-studio/update-model-rate-limits)
- [查询模型授权](../../raw/model-api-reference/model-management/list-model-permissions.md) · [官网](https://help.aliyun.com/zh/model-studio/list-model-permissions)
- [更新模型授权](../../raw/model-api-reference/model-management/update-model-permissions.md) · [官网](https://help.aliyun.com/zh/model-studio/update-model-permissions)



