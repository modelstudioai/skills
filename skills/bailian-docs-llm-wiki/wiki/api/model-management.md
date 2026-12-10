# model management

百炼平台的模型管理 API 提供模型列表查询、限流配额管理和授权权限管理三大能力，帮助开发者以编程方式获取可用模型信息、控制调用频率和 Token 用量、以及管理业务空间下的模型访问权限。所有接口均通过 RESTful HTTP 调用，支持华北2（北京）、新加坡、日本（东京）等多个地域的 Endpoint。

---

## 功能概览

| 功能 | HTTP 方法 | 路径 | 说明 |
|------|-----------|------|------|
| 查询模型列表 | GET | `/api/v1/models` | 按作者、能力、特性等条件筛选模型，获取定价与上下文长度 |
| 查询模型限额 | GET | `/api/v1/models/limits` | 查询账号级和业务空间级的 RPM/TPM 及异步任务限制 |
| 更新模型限流 | POST | `/api/v1/models/limits` | 设置或删除指定模型的 QPM/TPM 配额 |
| 查询模型授权 | GET | `/api/v1/models/permissions` | 查询可授权或已授权的模型及其推理/微调/部署权限 |
| 更新模型授权 | POST | `/api/v1/models/permissions` | 逐模型授权或一键授权全部推理模型 |

详细接口定义参见 [模型管理](../../raw/model-api-reference/model-management.md)。

---

## 认证与请求地址

所有接口使用 Bearer Token 认证：

```
Authorization: Bearer <API_KEY>
```

API Key 在百炼控制台的「API Key 管理」页面获取，需绑定到对应业务空间。

**Endpoint 格式**（以华北2为例）：

```
https://{WorkspaceId}.cn-beijing.maas.aliyuncs.com/api/v1/models
```

将 `{WorkspaceId}` 替换为实际业务空间 ID。其他地域将 `cn-beijing` 替换为 `ap-southeast-1`（新加坡）、`ap-northeast-1`（东京）、`eu-central-1`（法兰克福）等。美国（弗吉尼亚）使用独立域名 `dashscope-us.aliyuncs.com`。

---

## 查询模型列表

通过 [查询模型列表](../../raw/model-api-reference/model-management/list-models.md) 接口获取平台可用模型，支持丰富的筛选维度。

### 核心查询参数

| 参数 | 类型 | 说明 |
|------|------|------|
| `name` | String | 模型名称模糊搜索 |
| `model` | String | 模型 ID 精确查询 |
| `providers` | Array[String] | 按模型作者筛选，如 `qwen`、`deepseek`、`zhipu-ai` |
| `capabilities` | Array[String] | 按能力筛选：`TG`(文本生成)、`Reasoning`(深度思考)、`VU`(视觉理解)、`IG`(图片生成)、`VG`(视频生成)、`ASR`(语音识别)、`TTS`(语音合成) 等 |
| `features` | Array[String] | 按特性筛选：`function-calling`、`structured-outputs`、`web-search`、`cache`、`batch`、`fine-tuning` 等 |
| `context_window` | Integer | 返回上下文长度严格小于该值的模型 |
| `service_site` | String | 部署区域：`global`、`asia-pacific-china`、`international` 等 |
| `supports` | Array[String] | `inference`（默认）或 `deploy` |
| `page_no` / `page_size` | Integer | 分页，默认第 1 页、每页 20 条 |

数组参数通过重复参数名传递：`capabilities=TG&capabilities=Reasoning`。

### 返回结构要点

每个模型对象包含：
- **`model`**：模型 ID，用于推理调用时指定模型
- **`capabilities`** / **`features`**：能力与特性标签
- **`prices`**：分段计费信息（输入/输出单价，单位"每百万 tokens"）
- **`model_info`**：上下文窗口、最大输入/输出 Token 数、最大推理 Token 数
- **`inference_metadata`**：输入输出模态（Text / Image / Audio / Video）

### 示例

```bash
curl --get "https://{WorkspaceId}.cn-beijing.maas.aliyuncs.com/api/v1/models" \
    -H "Authorization: Bearer $DASHSCOPE_API_KEY" \
    -d "capabilities=TG" \
    -d "features=function-calling" \
    -d "page_size=50"
```

Python SDK：

```python
import dashscope, os

client = dashscope.Client(
    api_key=os.getenv('DASHSCOPE_API_KEY'),
    base_url="https://{WorkspaceId}.cn-beijing.maas.aliyuncs.com/api/v1",
)
resp = client.models.list(page_no=1, page_size=20)
print(resp.models)        # 当前页模型列表
print(resp.total_count)   # 符合条件的总数
```

> **注意**：DashScope Python SDK 2.x 的 `provider` 参数仅在客户端对当前页做筛选，返回的 `total_count` 仍为筛选前的总数。如需服务端精确筛选，请使用 HTTP API 的 `providers` 参数。

---

## 限流管理

### 查询限额

通过 [查询模型限额](../../raw/model-api-reference/model-management/list-quotas.md) 接口获取两级限流配额：

- **`model_limit`**（账号级）：该模型在当前账号下的总限流上限
- **`workspace_limit`**（业务空间级）：单独为某业务空间设置的限流，所有空间总和不能超过 `model_limit`

关键返回字段：

| 字段 | 含义 |
|------|------|
| `request_limit` | 请求频率上限 |
| `request_limit_period` | 时间周期（秒），`60`=RPM，`1`=QPS |
| `usage_limit` | Token 用量上限，`null` 表示无限制 |
| `usage_limit_field` | 用量类型，如 `total_tokens` |
| `async_user_queue_limit` | 异步任务排队上限 |
| `async_user_concurrency_limit` | 异步任务最大并发数 |

### 更新限流

通过 [更新模型限流](../../raw/model-api-reference/model-management/update-model-rate-limits.md) 接口修改配额，支持两种操作：

- **`OVERLAY`**（默认）：合并覆盖，只更新传入字段，未传字段保持不变
- **`DELETE`**：删除该模型的全部限流设置

每次请求可批量操作 1~200 个模型。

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

**TPM 豁免场景**：若只需限制 RPM 而豁免 TPM，需先 DELETE 清除全部限流，再 OVERLAY 仅设置 `request_limit`。两步非原子操作，中间存在短暂无限制窗口。

> **注意**：不能在没有 QPM 限制的情况下单独设置 TPM，否则会返回 `InvalidParameter` 错误。必须先设置 QPM 再设置 TPM。

---

## 授权管理

### 查询授权

通过 [查询模型授权](../../raw/model-api-reference/model-management/list-model-permissions.md) 接口查看模型的权限状态。

关键参数：
- `authorization_scope`：`AUTHORIZABLE`（可授权，默认）或 `AUTHORIZED`（已授权）
- `action`：权限维度，当前仅支持 `INFERENCE`

返回每个模型的三项权限布尔值：`inference`（推理）、`fine_tune`（微调）、`deploy`（部署）。

### 更新授权

通过 [更新模型授权](../../raw/model-api-reference/model-management/update-model-permissions.md) 接口管理权限，支持两种模式：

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

```json
{"access_all_entities": "OPEN"}
```

- `OPEN`：授权当前空间全部推理模型（含后续新增模型自动授权）
- `CLOSE`：取消一键授权并清空历史推理授权

> **注意**：更新授权接口的请求参数表中微调字段名为 `finetune`，但请求示例中使用的是 `fine_tune`；查询授权返回中也使用 `fine_tune`。建议以实际接口行为为准，优先尝试 `fine_tune`（下划线形式），如遇问题再切换为 `finetune`。

---

## 限制与注意事项

1. **地域差异**：更新限流和更新授权接口目前文档仅列出华北2（北京）Endpoint；查询类接口支持多地域。跨地域使用前请确认目标地域是否已开放写入接口。
2. **分页遍历**：查询接口默认每页 20 条，需根据 `output.total` 判断是否还有后续页，递增 `page_no` 直到读完。
3. **限流层级约束**：业务空间级限流总和不得超过账号级 `model_limit`；`workspace_limit` 为 `null` 表示未单独设置，此时受账号级限制约束。
4. **SDK 与 HTTP 差异**：`capabilities` 和 `features` 筛选参数需通过 HTTP API 使用，Python SDK 不直接支持这些服务端筛选。
5. **错误处理**：所有接口失败时返回 `code`（错误码）和 `message`（错误描述），`success` 为 `false`。常见错误如 `InvalidParameter` 表示参数校验失败，需根据 message 修正请求。

## 来源文档

- [模型管理](../../raw/model-api-reference/model-management.md) · [官网](https://help.aliyun.com/zh/model-studio/model-management)
- [查询模型列表](../../raw/model-api-reference/model-management/list-models.md) · [官网](https://help.aliyun.com/zh/model-studio/list-models)
- [查询模型限额](../../raw/model-api-reference/model-management/list-quotas.md) · [官网](https://help.aliyun.com/zh/model-studio/list-quotas)
- [更新模型限流](../../raw/model-api-reference/model-management/update-model-rate-limits.md) · [官网](https://help.aliyun.com/zh/model-studio/update-model-rate-limits)
- [更新模型授权](../../raw/model-api-reference/model-management/update-model-permissions.md) · [官网](https://help.aliyun.com/zh/model-studio/update-model-permissions)
- [查询模型授权](../../raw/model-api-reference/model-management/list-model-permissions.md) · [官网](https://help.aliyun.com/zh/model-studio/list-model-permissions)


