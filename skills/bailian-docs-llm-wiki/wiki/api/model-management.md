# model management

百炼平台的模型管理 API 提供模型元数据查询、限流配额管理和业务空间授权管理能力。开发者可通过这些接口获取可用模型列表及其定价、上下文长度等信息，查询和设置模型的请求频率与用量限制，以及控制业务空间对模型的推理、微调和部署权限。所有接口均通过 RESTful HTTP 调用，使用 API Key 进行 Bearer Token 认证。

## 接口总览

| 功能 | 方法 | 路径 | 说明 |
|------|------|------|------|
| 查询模型列表 | GET | `/api/v1/models` | 获取平台可用模型及元数据 |
| 查询模型限额 | GET | `/api/v1/models/limits` | 查询账号级和业务空间级限流配额 |
| 更新模型限流 | POST | `/api/v1/models/limits` | 设置或删除业务空间下的模型限流 |
| 查询模型授权 | GET | `/api/v1/models/permissions` | 查询可授权或已授权的模型列表 |
| 更新模型授权 | POST | `/api/v1/models/permissions` | 逐模型授权或一键授权 |

## 请求地址与认证

各地域的 Endpoint 格式为 `https://{WorkspaceId}.<region>.maas.aliyuncs.com/api/v1/...`，其中 `{WorkspaceId}` 替换为业务空间 ID。支持的地域包括：

- 华北2（北京）：`cn-beijing`
- 新加坡：`ap-southeast-1`
- 中国香港：`cn-hongkong`
- 日本（东京）：`ap-northeast-1`
- 德国（法兰克福）：`eu-central-1`
- 美国（弗吉尼亚）：`dashscope-us.aliyuncs.com`（无 WorkspaceId 前缀）

认证方式统一为请求头 `Authorization: Bearer <API_KEY>`，API Key 在百炼控制台对应地域的业务空间中获取。

> **注意**：[更新模型限流](../../raw/model-api-reference/model-management/update-model-rate-limits.md) 和 [更新模型授权](../../raw/model-api-reference/model-management/update-model-permissions.md) 的请求示例中使用了旧版地址 `https://dashscope.aliyuncs.com/api/v1/...`，但请求说明中明确标注的正式地址为带 WorkspaceId 的新版格式。建议以请求说明中的地址为准。

## 查询模型列表

通过 [查询模型列表](../../raw/model-api-reference/model-management/list-models.md) 接口获取平台上可用的模型信息，支持多维度筛选。

### 关键查询参数

| 参数 | 类型 | 说明 |
|------|------|------|
| `name` | String | 按模型名称模糊搜索 |
| `model` | String | 按模型 ID 精确查询 |
| `providers` | Array[String] | 按模型作者筛选，如 `qwen`、`deepseek`、`zhipu-ai` |
| `capabilities` | Array[String] | 按能力筛选：`TG`(文本生成)、`Reasoning`(深度思考)、`VU`(视觉理解)、`IG`(图片生成)、`VG`(视频生成)、`ASR`(语音识别)、`TTS`(语音合成) 等 |
| `features` | Array[String] | 按特性筛选：`function-calling`、`structured-outputs`、`web-search`、`cache`、`batch`、`fine-tuning` 等 |
| `context_window` | Integer | 返回上下文长度严格小于该值的模型 |
| `supports` | Array[String] | `inference`(推理，默认) 或 `deploy`(部署) |
| `service_site` | String | 按部署区域筛选：`global`、`international`、`asia-pacific-china` 等 |
| `page_no` / `page_size` | Integer | 分页，默认第 1 页、每页 20 条 |

数组参数通过重复参数名传递，如 `capabilities=TG&capabilities=Reasoning`。`capabilities` 和 `features` 参数仅支持 HTTP API 调用。

### 返回的模型元数据

每个模型对象包含以下核心字段：

- **`model`**：模型 ID，用于推理调用时指定模型
- **`provider`** / **`inference_provider`**：模型作者和推理服务供应商
- **`capabilities`** / **`features`**：支持的能力和特性列表
- **`prices`**：分段计费信息，含输入/输出单价及计费区间
- **`model_info`**：上下文窗口长度、最大输入/输出 Token 数、最大推理 Token 数
- **`inference_metadata`**：输入输出模态（Text / Image / Audio / Video）
- **`published_time`**：模型发布时间
- **`inference_offline_info`**：预计下线时间（如有）

### 使用示例

```bash
# 查询支持 function calling 的文本生成模型
curl --get "https://{WorkspaceId}.cn-beijing.maas.aliyuncs.com/api/v1/models" \
    -H "Authorization: Bearer $DASHSCOPE_API_KEY" \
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
print(resp.models)       # 当前页模型列表
print(resp.total_count)  # 符合条件的总数
```

> **注意**：DashScope Python SDK 2.x 的 `provider` 参数仅在客户端对当前页做筛选，返回的 `total_count` 仍为筛选前的总数，需注意分页逻辑。

## 限流配额管理

### 查询限额

通过 [查询模型限额](../../raw/model-api-reference/model-management/list-quotas.md) 接口获取模型的账号级（`model_limit`）和业务空间级（`workspace_limit`）限流配置。

返回的限流字段含义：

| 字段 | 说明 |
|------|------|
| `request_limit` | 请求频率上限 |
| `request_limit_period` | 限流周期（秒），`60`=RPM，`1`=QPS |
| `usage_limit` | 用量上限（Token 数），`null` 表示无限制 |
| `usage_limit_field` | 用量类型，如 `total_tokens` |
| `usage_limit_period` | 用量限流周期（秒） |
| `async_user_queue_limit` | 异步任务排队数上限 |
| `async_user_concurrency_limit` | 异步任务最大并发数 |

业务空间级限流的所有空间总和不能超过账号级 `model_limit`。`workspace_limit` 为 `null` 表示未单独设置。

### 更新限流

通过 POST `/api/v1/models/limits` 设置业务空间下的模型限流，每次可操作 1~200 个模型。

**操作类型（`operation_type`）**：

- **`OVERLAY`**（默认）：合并覆盖，只更新传入的字段，未传字段保持原值
- **`DELETE`**：删除限流，此时所有限流值字段必须为空

**核心参数**：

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

**TPM 豁免场景**：若需只限制 RPM 而豁免 TPM，需先 DELETE 清除全部限流，再 OVERLAY 只设置 QPM。两步操作非原子，中间存在短暂无限制窗口。

**约束**：不能在没有 QPM 限制的情况下单独设置 TPM，否则返回 `InvalidParameter` 错误。

## 模型授权管理

### 查询授权

通过 GET `/api/v1/models/permissions` 查询当前业务空间的模型授权状态。

关键参数：
- `authorization_scope`：`AUTHORIZABLE`（可授权，默认）或 `AUTHORIZED`（已授权）
- `action`：权限动作维度，当前仅支持 `INFERENCE`

返回每个模型的权限明细：`inference`（推理）、`fine_tune`（微调）、`deploy`（部署），均为 Boolean。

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

每次最多 20 个模型。各权限字段不传则保持现状。

**一键授权**：

- `"access_all_entities": "OPEN"`：授权当前空间全部推理模型（含后续新增模型）
- `"access_all_entities": "CLOSE"`：取消一键授权并清空历史推理授权

使用一键授权时 `models` 字段可不填。

> **注意**：[更新模型授权](../../raw/model-api-reference/model-management/update-model-permissions.md) 的参数表中微调权限字段名为 `finetune`，但请求示例中使用的是 `fine_tune`；查询授权返回的字段也是 `fine_tune`。实际调用时请以接口实际行为为准，建议优先尝试 `finetune`（与参数表一致）。

## 通用约定

- **分页**：所有查询接口支持 `page_no`（从 1 开始）和 `page_size`（默认 20），通过响应中的 `total` 判断是否还有后续页。
- **错误处理**：成功时 `code` 和 `message` 为 `null`，`success` 为 `true`；失败时返回具体错误码和信息。
- **请求追踪**：所有响应包含 `request_id`，用于问题排查。

## 来源文档

- [查询模型列表](../../raw/model-api-reference/model-management/list-models.md)
- [查询模型限额](../../raw/model-api-reference/model-management/list-quotas.md)
- [更新模型限流](../../raw/model-api-reference/model-management/update-model-rate-limits.md)
- [查询模型授权](../../raw/model-api-reference/model-management/list-model-permissions.md)
- [更新模型授权](../../raw/model-api-reference/model-management/update-model-permissions.md)


