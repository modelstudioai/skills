# model management

百炼平台的模型管理（Model Management）API 提供三类能力：查询平台可用模型的元数据（能力、模态、上下文长度、定价）、查询与更新模型的限流配额（QPM/TPM、异步任务并发），以及查询与更新业务空间对模型的授权（推理/微调/部署）。所有接口均为 RESTful HTTP 接口，通过 `Authorization: Bearer <API Key>` 认证，查询类接口使用 Query String 传参，更新类接口使用 JSON Body 传参。

## 接口总览

| 功能 | 方法 | 路径 | 文档 |
| --- | --- | --- | --- |
| 查询模型列表 | GET | `/api/v1/models` | [查询模型列表](../../raw/model-api-reference/model-management/list-models.md) |
| 查询模型限额 | GET | `/api/v1/models/limits` | [查询模型限额](../../raw/model-api-reference/model-management/list-quotas.md) |
| 更新模型限流 | POST | `/api/v1/models/limits` | [更新模型限流](../../raw/model-api-reference/model-management/update-model-rate-limits.md) |
| 查询模型授权 | GET | `/api/v1/models/permissions` | [查询模型授权](../../raw/model-api-reference/model-management/list-model-permissions.md) |
| 更新模型授权 | POST | `/api/v1/models/permissions` | [更新模型授权](../../raw/model-api-reference/model-management/update-model-permissions.md) |

### Endpoint 与地域

查询类接口（models、models/limits）支持多地域，域名中需嵌入业务空间 ID：

```
https://{WorkspaceId}.cn-beijing.maas.aliyuncs.com/api/v1/...      # 华北2（北京）
https://{WorkspaceId}.ap-southeast-1.maas.aliyuncs.com/api/v1/...  # 新加坡
https://{WorkspaceId}.cn-hongkong.maas.aliyuncs.com/api/v1/...     # 中国香港
https://{WorkspaceId}.ap-northeast-1.maas.aliyuncs.com/api/v1/...  # 日本（东京）
https://{WorkspaceId}.eu-central-1.maas.aliyuncs.com/api/v1/...    # 德国（法兰克福）
https://dashscope-us.aliyuncs.com/api/v1/...                       # 美国（弗吉尼亚）
```

> **注意**：美国（弗吉尼亚）Endpoint 不包含 `{WorkspaceId}` 前缀，与其他地域不一致。另外，[更新模型限流](../../raw/model-api-reference/model-management/update-model-rate-limits.md) 与 [更新模型授权](../../raw/model-api-reference/model-management/update-model-permissions.md) 的「请求说明」仅列出华北2（北京）地域，但两篇文档的 curl 示例却使用了旧域名 `https://dashscope.aliyuncs.com/api/v1/...`。建议以「请求说明」中的 `{WorkspaceId}.cn-beijing.maas.aliyuncs.com` 为准。

## 查询模型列表

用于发现可用模型并获取调用所需的模型 ID、能力标签与计费信息。详见 [查询模型列表](../../raw/model-api-reference/model-management/list-models.md)。

### 关键筛选参数

| 参数 | 类型 | 说明 |
| --- | --- | --- |
| `name` | String | 模型名称模糊搜索，如 `qwen` |
| `model` | String | 模型 ID 精确查询，如 `qwen3.8-max` |
| `language` | String | 返回语言：`zh-CN` / `en-US` |
| `page_no` / `page_size` | Integer | 分页，默认 `1` / `20` |
| `providers` | Array[String] | 模型作者，如 `qwen`、`deepseek`、`wan`、`moonshot-ai`、`zhipu-ai` |
| `inference_providers` | Array[String] | 推理服务供应商，如 `aliyun-bailian`、`siliconflow` |
| `capabilities` | Array[String] | 模型能力，仅 HTTP API 支持 |
| `features` | Array[String] | 模型特性，仅 HTTP API 支持 |
| `context_window` | Integer | 返回上下文长度**严格小于**该值的模型 |
| `service_site` | String | 部署模式：`global` / `international` / `asia-pacific-china` / `cn-hongkong` / `european-union` / `united-states` / `japan` |
| `supports` | Array[String] | 应用场景：`inference`（默认）/ `deploy` |
| `deployment_methods` | Array[String] | 部署方式，目前为 `ptu`（预置吞吐量） |
| `deployment_ptu_service_tiers` | Array[String] | PTU 类型，需同时设置 `deployment_methods` 含 `ptu` |

`capabilities` 常用取值：`TG`（文本生成）、`Reasoning`（深度思考）、`VU`（视觉理解）、`IG`（图片生成）、`VG`（视频生成）、`ASR` / `TTS`、`TR`（文本向量）、`ME`（多模态向量）、`Multimodal-Omni` / `Realtime-Omni`、`3D-generation` 等。

`features` 取值：`function-calling`、`structured-outputs`、`web-search`、`prefix-completion`、`cache`、`batch`、`fine-tuning`、`model-experience`。

数组参数通过重复参数名传递，多值之间为「或」关系：

```bash
curl --get "https://{WorkspaceId}.cn-beijing.maas.aliyuncs.com/api/v1/models" \
  -H "Authorization: Bearer $DASHSCOPE_API_KEY" \
  -d "capabilities=TG" -d "capabilities=Reasoning" \
  -d "features=function-calling" \
  -d "page_no=1" -d "page_size=20"
```

### 返回结构要点

响应外层为 `code` / `message` / `success` / `output` / `request_id`，成功时 `code` 与 `message` 为 `null`。`output` 含 `total`、`page_no`、`page_size` 与 `models[]`，单个模型对象的关键字段：

- `model`：模型 ID，调用推理接口时传入此值。
- `provider` / `inference_provider`：模型作者与推理服务供应商。
- `capabilities[]` / `features[]`：取值与同名查询参数一致。
- `inference_metadata.request_modality` / `response_modality`：输入输出模态，取值 `Text` / `Image` / `Audio` / `Video`。
- `model_info`：`context_window`、`max_input_tokens`、`max_output_tokens`、`max_reasoning_tokens`、`reasoning_max_input_tokens`、`reasoning_max_output_tokens`；值为 `null` 表示无限制或不适用。
- `prices[]`：按计费区间返回，`range_name` 为 `Default`（无分段）或具体区间（如 `32k<Input<=128k`）；内层 `prices[]` 含 `type`、`price`、`price_unit`、`price_name`、`time_band`。
- `published_time`：`yyyy-MM-dd HH:mm:ss`，可能为 `null`。
- `equivalent_snapshot`：对应快照模型。
- `inference_offline_info.offline_time`：推理场景预计下线时间，可用于评估模型生命周期风险。

### Python SDK

```python
import os, dashscope

client = dashscope.Client(
    api_key=os.getenv("DASHSCOPE_API_KEY"),
    base_url="https://{WorkspaceId}.cn-beijing.maas.aliyuncs.com/api/v1",
)
resp = client.models.list(page_no=1, page_size=20)   # resp.models / resp.total_count
model = client.models.get("qwen3.8-max")             # 按 ID 精确获取
```

> **注意**：DashScope Python SDK 2.x 的 `provider` 参数只在客户端筛选**当前页**，返回对象的 `total_count` 仍是筛选前的总数，不能据此判断分页是否读完。需要服务端筛选时请直接使用 HTTP API 的 `providers` 参数；`capabilities` 与 `features` 也只支持 HTTP API。

## 模型限流管理

### 查询限额

`GET /api/v1/models/limits`，支持 `name`（模糊）、`model`（精确）、`page_no`、`page_size`。返回 `output.quotas[]`，每项包含 `model`、`workspace_id` 以及两级限流对象：

- `model_limit`：账号级总上限，可能为 `null`。
- `workspace_limit`：业务空间级限流，字段与 `model_limit` 相同；`null` 表示未单独设置。所有业务空间的限流总和不得超过 `model_limit`。

限流字段语义：

| 字段 | 说明 |
| --- | --- |
| `request_limit` | 请求频率上限 |
| `request_limit_period` | 请求限流周期（秒）。`60` 即 RPM，`1` 即 QPS |
| `usage_limit` | 用量上限，`null` 表示无用量限制 |
| `usage_limit_field` | 用量类型，如 `total_tokens` |
| `usage_limit_period` | 用量限流周期（秒） |
| `async_user_queue_limit` | 异步任务排队数上限 |
| `async_user_concurrency_limit` | 异步任务最大并发数 |

```bash
curl "https://{WorkspaceId}.cn-beijing.maas.aliyuncs.com/api/v1/models/limits?model=qwen3.8-max" \
  -H "Authorization: Bearer $DASHSCOPE_API_KEY"
```

图像/视频类异步模型通常只返回 `request_limit` 与异步排队/并发字段，`usage_limit` 为 `null`；文本模型则以 Token 用量限制为主。解读配额时务必结合 `*_period` 换算，不要默认按分钟理解。

### 更新限流

`POST /api/v1/models/limits`，Body 传 `models[]`，单次 1~200 项。字段：

| 字段 | 必填 | 说明 |
| --- | --- | --- |
| `model` | 是 | 模型 ID |
| `operation_type` | 否 | `OVERLAY`（默认，合并覆盖，未传字段回填当前值）/ `DELETE`（删除限流） |
| `request_limit` | 否 | 请求次数上限（QPM），非负；`DELETE` 时必须为空 |
| `request_limit_period` | 否 | 正整数，秒，如 `60` |
| `usage_limit` | 否 | Token 用量上限（TPM），非负；`DELETE` 时必须为空 |
| `usage_limit_period` | 否 | 正整数，秒 |

未传字段默认 `null`，表示不变更。成功响应 `output` 为 `null`。

```bash
curl -X POST "https://{WorkspaceId}.cn-beijing.maas.aliyuncs.com/api/v1/models/limits" \
  -H "Authorization: Bearer ${DASHSCOPE_API_KEY}" \
  -H 'Content-Type: application/json' \
  -d '{"models":[{"model":"qwen-plus","operation_type":"OVERLAY",
       "request_limit":60,"request_limit_period":60,
       "usage_limit":100000,"usage_limit_period":60}]}'
```

**只限 RPM、豁免 TPM**：接口不支持在保留既有用量的情况下单独清空 TPM，需两步——先 `{"model":"X","operation_type":"DELETE"}` 删除全部限流，再 `OVERLAY` 只设置 `request_limit` 与 `request_limit_period`。

> **注意**：两步操作非原子，中间存在短暂的「无限制」窗口，生产环境请评估流量风险。此外，若模型当前没有 QPM 限制而直接设置 TPM，会返回 `InvalidParameter`（`Cannot set TPM without QPM ...`），必须先设置 QPM。

> **注意**：[更新模型限流](../../raw/model-api-reference/model-management/update-model-rate-limits.md) 将 `request_limit` / `usage_limit` 描述为「每分钟」的 QPM / TPM，而 [查询模型限额](../../raw/model-api-reference/model-management/list-quotas.md) 的返回示例中存在 `request_limit_period=1`（QPS）、`usage_limit_period=6` 等非 60 秒周期。实际语义由 `*_period` 决定，写入时请显式指定周期，读取时按周期换算。

## 模型授权管理

授权决定某业务空间下的 API Key 能否调用、微调或部署某个模型。

### 查询授权

`GET /api/v1/models/permissions`，参数：

- `name`：对 `name` 与 `model_id` 模糊匹配。
- `model`：对 `model_id` 精确匹配。
- `page_no`：默认 `1`；`page_size`：1~200，默认 `20`。
- `authorization_scope`：`AUTHORIZABLE`（可授权，默认）/ `AUTHORIZED`（已授权）。
- `action`：权限动作维度，当前仅 `INFERENCE`；仅在 `authorization_scope=AUTHORIZED` 时参与过滤。

返回 `output.permissions[]`，每项含 `model`、`name` 与 `permissions` 对象（`inference` / `fine_tune` / `deploy`，Boolean）。

```bash
curl "https://{WorkspaceId}.cn-beijing.maas.aliyuncs.com/api/v1/models/permissions?authorization_scope=AUTHORIZED&action=INFERENCE&page_no=1&page_size=20" \
  -H "Authorization: Bearer ${DASHSCOPE_API_KEY}"
```

> **注意**：[查询模型授权](../../raw/model-api-reference/model-management/list-model-permissions.md) 的返回参数表将 `model`、`name` 写作 `output.model` / `output.name`，但返回示例中它们位于 `output.permissions[]` 元素内。请以示例的嵌套结构为准解析。

### 更新授权

`POST /api/v1/models/permissions`，支持逐模型授权与一键授权：

| 字段 | 说明 |
| --- | --- |
| `models[]` | 逐模型授权项，1~20 项；`access_all_entities` 为 `OPEN`/`CLOSE` 时可省略，为 `KEEP` 或不传时必填 |
| `models[].model` | 模型 ID，必填 |
| `models[].inference` | `true` 授权推理，`false` 取消，不传保持现状 |
| `models[].finetune` | 微调权限，语义同上 |
| `models[].deploy` | 部署权限，语义同上 |
| `access_all_entities` | `OPEN`：一键授权当前空间全部推理模型（含后续新增）；`CLOSE`：取消一键授权并清空历史推理授权；`KEEP`（默认）：保持逐模型授权行为 |

成功响应 `output` 为 `null`。

```bash
# 一键授权
curl -X POST "https://{WorkspaceId}.cn-beijing.maas.aliyuncs.com/api/v1/models/permissions" \
  -H "Authorization: Bearer ${DASHSCOPE_API_KEY}" \
  -H 'Content-Type: application/json' \
  -d '{"access_all_entities":"OPEN"}'
```

> **注意**：微调权限字段名在原文中不一致——[更新模型授权](../../raw/model-api-reference/model-management/update-model-permissions.md) 的参数表为 `finetune`，而请求示例使用 `fine_tune`（查询接口返回的也是 `fine_tune`）。集成时建议先小流量验证实际生效的字段名，避免因字段名不匹配导致「不传=保持现状」而静默不生效。

## 限制与注意事项

- **批量上限**：更新限流单次 1~200 个模型；更新授权逐模型模式单次 1~20 个模型。超出需分批调用。
- **分页**：查询接口默认 `page_size=20`，授权查询上限 200。翻页时递增 `page_no`，以 `output.total` 判断是否读完（SDK 客户端筛选场景除外，见上文）。
- **`CLOSE` 具有破坏性**：`access_all_entities=CLOSE` 会清空历史推理授权，不仅是关闭开关，执行前请先用查询授权接口备份当前授权状态。
- **限流层级约束**：业务空间级限流之和不得超过账号级 `model_limit`；`workspace_limit=null` 表示未单独设置，此时受账号级上限约束。
-

## 来源文档

- [查询模型列表](../../raw/model-api-reference/model-management/list-models.md)
- [查询模型限额](../../raw/model-api-reference/model-management/list-quotas.md)
- [更新模型限流](../../raw/model-api-reference/model-management/update-model-rate-limits.md)
- [查询模型授权](../../raw/model-api-reference/model-management/list-model-permissions.md)
- [更新模型授权](../../raw/model-api-reference/model-management/update-model-permissions.md)


