# model management

百炼平台的模型管理 API 提供对业务空间内模型的查询、限流配置和授权管理能力。通过这组接口，开发者可以获取可用模型列表及其定价与上下文信息、查询和调整模型的请求频率与用量配额、以及控制业务空间对模型的推理/微调/部署权限。所有接口均基于 RESTful HTTP 调用，使用 API Key 进行 Bearer Token 认证。

## 功能概览

模型管理包含以下五个核心接口：

| 功能 | 方法 | 路径 | 说明 |
|------|------|------|------|
| 查询模型列表 | GET | `/api/v1/models` | 按作者、能力、特性等条件筛选模型，获取定价和上下文长度 |
| 查询模型限额 | GET | `/api/v1/models/limits` | 查询账号级和业务空间级的 RPM/TPM 及异步任务限制 |
| 更新模型限流 | POST | `/api/v1/models/limits` | 设置或删除业务空间下模型的限流配额 |
| 查询模型授权 | GET | `/api/v1/models/permissions` | 查询可授权或已授权的模型及权限明细 |
| 更新模型授权 | POST | `/api/v1/models/permissions` | 逐模型授权或一键授权全部推理模型 |

详细接口目录参见 [模型管理](../../raw/model-api-reference/model-management.md)。

## 请求地址与认证

所有接口的 Endpoint 格式为 `https://{WorkspaceId}.{region}.maas.aliyuncs.com/api/v1/models/...`，其中 `{WorkspaceId}` 替换为业务空间 ID。支持的地域包括华北2（北京）、新加坡、中国香港、日本（东京）、德国（法兰克福）。美国（弗吉尼亚）地域使用独立域名 `dashscope-us.aliyuncs.com`。

认证方式统一为请求头 `Authorization: Bearer <API_KEY>`，API Key 在百炼控制台对应地域的业务空间中获取。

> **注意**：[更新模型限流](../../raw/model-api-reference/model-management/update-model-rate-limits.md) 和 [更新模型授权](../../raw/model-api-reference/model-management/update-model-permissions.md) 的请求示例中使用了 `dashscope.aliyuncs.com` 作为 Endpoint，但请求说明中标注的地址为 `{WorkspaceId}.cn-beijing.maas.aliyuncs.com`。建议以请求说明中的带 WorkspaceId 的格式为准，旧域名可能为兼容保留。

## 查询模型列表

通过 [查询模型列表](../../raw/model-api-reference/model-management/list-models.md) 接口获取平台可用模型，支持丰富的筛选维度：

### 关键查询参数

| 参数 | 类型 | 说明 |
|------|------|------|
| `name` | String | 模型名称模糊搜索 |
| `model` | String | 模型 ID 精确查询 |
| `providers` | Array[String] | 按模型作者筛选，如 `qwen`、`deepseek`、`zhipu-ai` |
| `capabilities` | Array[String] | 按能力筛选：`TG`(文本生成)、`Reasoning`(深度思考)、`VU`(视觉理解)、`IG`(图片生成)、`VG`(视频生成)、`ASR`、`TTS` 等 |
| `features` | Array[String] | 按特性筛选：`function-calling`、`structured-outputs`、`web-search`、`batch`、`fine-tuning` 等 |
| `context_window` | Integer | 返回上下文长度严格小于该值的模型 |
| `supports` | Array[String] | `inference`(推理) 或 `deploy`(部署)，默认 `inference` |
| `service_site` | String | 部署区域：`global`、`asia-pacific-china`、`international` 等 |
| `page_no` / `page_size` | Integer | 分页，默认第 1 页每页 20 条 |

数组参数通过重复参数名传递，如 `capabilities=TG&capabilities=Reasoning`。`capabilities` 和 `features` 参数仅支持 HTTP API 调用。

### 返回的模型信息

每个模型对象包含：
- **基本信息**：`model`(ID)、`name`、`description`、`provider`、`published_time`
- **能力与特性**：`capabilities`、`features`、`inference_metadata`(输入输出模态)
- **上下文长度**：`model_info.context_window`、`max_input_tokens`、`max_output_tokens`、`max_reasoning_tokens`
- **定价**：`prices` 数组，按计费区间返回单价（如每百万 tokens）
- **下线信息**：`inference_offline_info.offline_time`

### 调用示例

```bash
curl --get "https://{WorkspaceId}.cn-beijing.maas.aliyuncs.com/api/v1/models" \
    -H "Authorization: Bearer $DASHSCOPE_API_KEY" \
    -d "providers=qwen" \
    -d "capabilities=TG" \
    -d "features=function-calling" \
    -d "page_no=1&page_size=20"
```

Python SDK 调用：

```python
import dashscope

client = dashscope.Client(
    api_key=os.getenv('DASHSCOPE_API_KEY'),
    base_url="https://{WorkspaceId}.cn-beijing.maas.aliyuncs.com/api/v1",
)
resp = client.models.list(page_no=1, page_size=20)
```

> **注意**：DashScope Python SDK 2.x 的 `provider` 参数仅在客户端对当前页做筛选，返回的 `total_count` 仍为筛选前的总数，需注意分页逻辑。

## 限流管理

### 查询限额

通过 [查询模型限额](../../raw/model-api-reference/model-management/list-quotas.md) 接口获取模型的限流配额，返回两级限流结构：

- **`model_limit`**（账号级）：该模型在当前账号下的总限流上限
- **`workspace_limit`**（业务空间级）：单独为业务空间设置的限流，所有空间总和不能超过 `model_limit`

每级限流包含以下字段：

| 字段 | 说明 |
|------|------|
| `request_limit` | 请求频率上限 |
| `request_limit_period` | 周期（秒），`60`=RPM，`1`=QPS |
| `usage_limit` | Token 用量上限，`null` 表示无限制 |
| `usage_limit_field` | 用量类型，如 `total_tokens` |
| `usage_limit_period` | 用量周期（秒） |
| `async_user_queue_limit` | 异步任务排队上限 |
| `async_user_concurrency_limit` | 异步任务最大并发数 |

### 更新限流

通过 POST `/api/v1/models/limits` 设置业务空间级限流，支持两种操作：

- **`OVERLAY`**（默认）：合并覆盖，只更新传入字段，未传字段保持原值
- **`DELETE`**：删除该模型的全部限流配置，此时限流值字段必须为空

单次请求可操作 1~200 个模型。

```bash
curl -X POST "https://{WorkspaceId}.cn-beijing.maas.aliyuncs.com/api/v1/models/limits" \
    -H "Authorization: Bearer $DASHSCOPE_API_KEY" \
    -H "Content-Type: application/json" \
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

**TPM 豁免场景**：若需只限 RPM 不限 TPM，需先 DELETE 清除全部限流，再 OVERLAY 只设置 `request_limit`。两步非原子操作，中间存在短暂无限制窗口。

> **注意**：不能在没有 QPM 限制的情况下单独设置 TPM，接口会返回 `InvalidParameter` 错误。必须先设置 QPM 再设置 TPM。

## 授权管理

### 查询授权

通过 GET `/api/v1/models/permissions` 查询模型的授权状态，关键参数：

- `authorization_scope`：`AUTHORIZABLE`（可授权，默认）或 `AUTHORIZED`（已授权）
- `action`：权限动作维度，当前仅支持 `INFERENCE`

返回每个模型的权限明细：`inference`（推理）、`fine_tune`（微调）、`deploy`（部署），值为 Boolean。

### 更新授权

通过 POST `/api/v1/models/permissions` 管理授权，支持两种模式：

**逐模型授权**（`access_all_entities` 为 `KEEP` 或不传）：

```json
{
    "models": [
        {"model": "qwen-plus", "inference": true, "finetune": true, "deploy": false},
        {"model": "qwen-max", "inference": true}
    ]
}
```

每次最多 20 个模型。未传的权限字段保持现状。

**一键授权**：

| `access_all_entities` 值 | 效果 |
|--------------------------|------|
| `OPEN` | 授权当前空间全部推理模型（含后续新增模型） |
| `CLOSE` | 取消一键授权并清空历史推理授权 |
| `KEEP` | 保持逐模型授权行为（默认） |

传 `OPEN`/`CLOSE` 时 `models` 字段可不填。

> **注意**：[更新模型授权](../../raw/model-api-reference/model-management/update-model-permissions.md) 的请求参数表中微调字段名为 `finetune`，但请求示例中使用的是 `fine_tune`；而 [查询模型授权](../../raw/model-api-reference/model-management/list-model-permissions.md) 返回的字段名为 `fine_tune`。实际调用时建议以参数表定义的 `finetune` 为准，如遇问题可尝试 `fine_tune`。

## 通用约定

- **分页**：所有查询接口支持 `page_no`（从 1 开始）和 `page_size`（默认 20），通过响应中的 `total` 判断是否还有后续页。
- **错误处理**：成功时 `code` 和 `message` 为 `null`，`success` 为 `true`；失败时返回具体错误码和信息。
- **地域隔离**：API Key 与地域绑定，需确保请求 Endpoint 与 API Key 所属地域一致。

## 来源文档

- [查询模型列表](../../raw/model-api-reference/model-management/list-models.md) · [官网](https://help.aliyun.com/zh/model-studio/list-models)
- [查询模型限额](../../raw/model-api-reference/model-management/list-quotas.md) · [官网](https://help.aliyun.com/zh/model-studio/list-quotas)
- [更新模型限流](../../raw/model-api-reference/model-management/update-model-rate-limits.md) · [官网](https://help.aliyun.com/zh/model-studio/update-model-rate-limits)
- [模型管理](../../raw/model-api-reference/model-management.md) · [官网](https://help.aliyun.com/zh/model-studio/model-management)
- [查询模型授权](../../raw/model-api-reference/model-management/list-model-permissions.md) · [官网](https://help.aliyun.com/zh/model-studio/list-model-permissions)
- [更新模型授权](../../raw/model-api-reference/model-management/update-model-permissions.md) · [官网](https://help.aliyun.com/zh/model-studio/update-model-permissions)


