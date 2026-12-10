# model management

模型管理是百炼平台提供的一组管控类 HTTP API，用于查询平台可用模型及其定价、上下文长度等元信息，并对指定业务空间下的模型限流（QPM/TPM）与模型授权（推理/微调/部署）进行查询和变更。所有接口均以[业务空间（Workspace）](../concepts/workspace.md)为作用域，使用 API Key 通过 `Authorization: Bearer` 头认证，适合在自建控制台、多空间配额治理和自动化运维脚本中集成。

## 功能概览

[模型管理](../../raw/model-api-reference/model-management.md) 目录下包含 5 个接口：

| 能力 | 方法与路径 | 说明 |
| --- | --- | --- |
| 查询模型列表 | `GET /api/v1/models` | 按作者、能力、特性、部署模式等筛选模型，返回定价与上下文长度 |
| 查询模型限额 | `GET /api/v1/models/limits` | 查询账号级与业务空间级限流配额 |
| 更新模型限流 | `POST /api/v1/models/limits` | 合并覆盖或删除指定模型的限流 |
| 查询模型授权 | `GET /api/v1/models/permissions` | 查询可授权/已授权模型及权限明细 |
| 更新模型授权 | `POST /api/v1/models/permissions` | 逐模型授权或一键授权 |

> **注意**：目录页中该接口名为「查询模型限流」，而接口详情页标题为[查询模型限额](../../raw/model-api-reference/model-management/list-quotas.md)，两者指同一接口 `GET /api/v1/models/limits`。

## 通用调用约定

### Endpoint

多数接口按地域提供独立 Endpoint，调用时将 `{WorkspaceId}` 替换为业务空间 ID：

```
https://{WorkspaceId}.cn-beijing.maas.aliyuncs.com/api/v1/...        # 华北2（北京）
https://{WorkspaceId}.ap-southeast-1.maas.aliyuncs.com/api/v1/...    # 新加坡
https://{WorkspaceId}.cn-hongkong.maas.aliyuncs.com/api/v1/...       # 中国香港
https://{WorkspaceId}.ap-northeast-1.maas.aliyuncs.com/api/v1/...    # 日本（东京）
https://{WorkspaceId}.eu-central-1.maas.aliyuncs.com/api/v1/...      # 德国（法兰克福）
https://dashscope-us.aliyuncs.com/api/v1/...                         # 美国（弗吉尼亚）
```

- 美国（弗吉尼亚）不带 `{WorkspaceId}` 前缀，与其他地域不同。
- 限流/授权的写入接口（POST）在原文中仅列出华北2（北京）Endpoint。

> **注意**：[更新模型限流](../../raw/model-api-reference/model-management/update-model-rate-limits.md)与[更新模型授权](../../raw/model-api-reference/model-management/update-model-permissions.md)的「请求说明」要求使用 `https://{WorkspaceId}.cn-beijing.maas.aliyuncs.com`，但同页 curl 示例却写成 `https://dashscope.aliyuncs.com`。以「请求说明」中的业务空间级 Endpoint 为准，示例中的旧域名可能已过时。

### 认证与响应结构

- 请求头：`Authorization: Bearer $DASHSCOPE_API_KEY`；API Key 需在**目标地域**的 API Key 管理页选择业务空间后获取。POST 接口另需 `Content-Type: application/json`。
- 统一响应字段：`code`（成功为 `null`）、`message`（成功为 `null`）、`success`（Boolean）、`output`（业务数据，两个 POST 接口均为 `null`）、`request_id`（排查问题用）。
- 查询类接口统一分页：`page_no` 从 1 开始（默认 1），`page_size` 默认 20；通过 `output.total` 判断是否读完。

## 查询模型列表

详见[查询模型列表](../../raw/model-api-reference/model-management/list-models.md)。

### 主要筛选参数（Query String）

| 参数 | 类型 | 说明 |
| --- | --- | --- |
| `name` | String | 模型名称模糊搜索，如 `qwen` |
| `model` | String | 模型 ID 精确查询，如 `qwen3.8-max` |
| `language` | String | 返回语言：`zh-CN` / `en-US` |
| `providers` | Array[String] | 模型作者，如 `qwen`、`deepseek`、`wan`、`moonshot-ai`、`zhipu-ai` 等 |
| `inference_providers` | Array[String] | 推理服务供应商，如 `aliyun-bailian`、`siliconflow` 等 |
| `capabilities` | Array[String] | 模型能力：`TG`、`Reasoning`、`VU`、`IG`、`VG`、`ASR`、`TTS`、`TR`、`ME`、`Realtime-Omni`、`3D-generation` 等 |
| `features` | Array[String] | 模型特性：`function-calling`、`structured-outputs`、`web-search`、`prefix-completion`、`cache`、`batch`、`fine-tuning`、`model-experience` |
| `context_window` | Integer | 返回上下文长度**严格小于**该值的模型 |
| `service_site` | String | 部署模式：`global`、`international`、`asia-pacific-china`、`cn-hongkong`、`european-union`、`united-states`、`japan` |
| `supports` | Array[String] | 应用场景：`inference`（默认）、`deploy` |
| `deployment_methods` | Array[String] | 部署方式，目前为 `ptu`（预置吞吐量） |
| `deployment_ptu_service_tiers` | Array[String] | PTU 类型，需同时设置 `deployment_methods` 含 `ptu` |

数组参数通过重复参数名传递，多值之间为「或」关系：

```bash
curl --get "https://{WorkspaceId}.cn-beijing.maas.aliyuncs.com/api/v1/models" \
    -H "Authorization: Bearer $DASHSCOPE_API_KEY" \
    -d "capabilities=TG" -d "capabilities=Reasoning" \
    -d "features=function-calling" \
    -d "page_no=1" -d "page_size=20"
```

Python SDK（DashScope 2.x）：

```python
import os, dashscope

client = dashscope.Client(
    api_key=os.getenv("DASHSCOPE_API_KEY"),
    base_url="https://{WorkspaceId}.cn-beijing.maas.aliyuncs.com/api/v1",
)
resp = client.models.list(page_no=1, page_size=20)   # resp.models / resp.total_count
model = client.models.get("qwen3.8-max")             # 等价于 model=<id> 精确查询
```

### 关键返回字段（`output.models[]`）

- `model`：模型 ID，调用推理 API 时传入该值；`name`、`description`、`provider`、`inference_provider`。
- `capabilities` / `features`：取值与同名查询参数一致。
- `inference_metadata.request_modality` / `response_modality`：输入输出模态，取值 `Text`、`Image`、`Audio`、`Video`。
- `model_info`：`context_window`、`max_input_tokens`、`max_output_tokens`、`max_reasoning_tokens`、`reasoning_max_input_tokens`、`reasoning_max_output_tokens`；值为 `null` 表示无限制或不适用。
- `prices`：按计费区间分组，`range_name` 为 `Default` 或具体区间（如 `32k<Input<=128k`）；内层条目含 `type`（如 `input_token`/`output_token`）、`price`、`price_unit`（如「每百万tokens」）、`price_name`、`time_band`（如 `standard`）。
- `published_time`（可能为 `null`）、`equivalent_snapshot`（对应快照模型）、`inference_offline_info.offline_time`（预计下线时间）。

> **注意**：`capabilities` 与 `features` 只能通过 HTTP API 使用，SDK 未提供对应入参；`providers` 在 DashScope Python SDK 2.x 中仅在客户端筛选**当前页**，返回的 `total_count` 仍是筛选前总数，不能用于分页判断。需要精确筛选与分页时请直接调用 HTTP API。

## 限流管理

### 查询限流配额

`GET /api/v1/models/limits`，支持 `name`（模糊）、`model`（精确）、`page_no`、`page_size`。

```bash
curl "https://{WorkspaceId}.cn-beijing.maas.aliyuncs.com/api/v1/models/limits?model=qwen3.8-max" \
    --header "Authorization: Bearer $DASHSCOPE_API_KEY"
```

`output.quotas[]` 中每项包含 `model`、`workspace_id`，以及两级限流对象：

- `model_limit`：账号级总上限，可能为 `null`。
- `workspace_limit`：业务空间级限流，`null` 表示未单独设置；字段与 `model_limit` 相同。**所有业务空间限流之和不得超过 `model_limit`。**

限流字段：

| 字段 | 含义 |
| --- | --- |
| `request_limit` | 请求频率上限 |
| `request_limit_period` | 请求限流周期（秒）：`60`=RPM，`1`=QPS |
| `usage_limit` | 用量上限，`null` 表示无用量限制 |
| `usage_limit_field` | 用量类型，如 `total_tokens` |
| `usage_limit_period` | 用量限流周期（秒） |
| `async_user_queue_limit` | 异步任务排队数上限 |
| `async_user_concurrency_limit` | 异步任务最大并发数 |

### 更新限流

`POST /api/v1/models/limits`，Body 中 `models` 为数组，**数量 1~200**。

| 字段 | 说明 |
| --- | --- |
| `model` | 必填，模型 ID |
| `operation_type` | `OVERLAY`（默认，仅覆盖传入字段，未传字段回填当前值）/ `DELETE`（删除限流，此时限流值字段必须全部为空） |
| `request_limit` | 请求次数上限，非负；不传表示不变更 |
| `request_limit_period` | 请求限流周期，正整数，单位秒 |
| `usage_limit` | Token 用量上限，非负；不传表示不变更 |
| `usage_limit_period` | 用量限流周期，正整数，单位秒 |

```bash
curl -X POST "https://{WorkspaceId}.cn-beijing.maas.aliyuncs.com/api/v1/models/limits" \
    --header "Authorization: Bearer ${DASHSCOPE_API_KEY}" \
    --header 'Content-Type: application/json' \
    --data '{"models":[{"model":"qwen-plus","operation_type":"OVERLAY",
             "request_limit":60,"request_limit_period":60,
             "usage_limit":100000,"usage_limit_period":60}]}'
```

只限制 RPM、豁免 TPM 的推荐做法是两步：先 `{"model":"X","operation_type":"DELETE"}` 清空全部限流，再 `OVERLAY` 只设置 `request_limit` + `request_limit_period`。**两步非原子，中间存在短暂无限制窗口**，对流量敏感的业务需自行控制调用时机。

> **注意**：更新接口把 `request_limit`/`usage_limit` 描述为 QPM/TPM（每分钟），但周期字段可自定义，查询接口返回示例中确实存在 `request_limit_period=1`（QPS）与 `usage_limit_period=6` 的配置。读写时应显式带上周期字段，不要假定固定为 60 秒。

> **注意**：不存在 QPM 限制时直接设置 TPM 会失败，返回 `InvalidParameter: Cannot set TPM without QPM ... please set QPM first`。请先设置请求限流，再设置用量限流。

## 授权管理

### 查询授权

`GET /api/v1/models/permissions`，参数：

- `name`：对 `name` 与 `model_id` 模糊匹配；`model`：对 `model_id` 精确匹配。
- `page_no` 默认 1；`page_size` 取值 1~200，默认 20。
- `authorization_scope`：`AUTHORIZABLE`（可授权，默认）/ `AUTHORIZED`（已授权）。
- `action`：权限动作维度，当前仅 `INFERENCE`，且仅在 `authorization_scope=AUTHORIZED` 时参与过滤。

返回 `output.permissions[]`，每项含 `model`、`name` 及 `permissions` 对象：`inference`（调用）、`fine_tune`（训练）、`deploy`（部署），均为 Boolean。

```bash
curl "https://{WorkspaceId}.cn-beijing.maas.aliyuncs.com/api/v1/models/permissions?authorization_scope=AUTHORIZED&action=INFERENCE&page_no=1&page_size=20" \
    --header "Authorization: Bearer ${DASHSCOPE_API_KEY}"
```

### 更新授权

`POST /api/v1/models/permissions`，支持两种模式：

1. **逐模型授权**：`models` 数组，数量 1~20；每项 `model` 必填，`inference` / `finetune` / `deploy` 为 Boolean，`true` 授权、`false` 取消、不传保持现状。
2. **一键授权**：`access_all_entities` 取 `OPEN`（授权当前空间全部推理模型，含后续新增）、`CLOSE`（取消一键授权并清空历史推理授权）、`KEEP`（默认，保持逐模型行为）。取 `OPEN`/`CLOSE` 时 `models` 可省略；`KEEP` 或不传时 `models` 必填。

```bash
# 一键授权
curl -X POST "https://{WorkspaceId}.cn-beijing.maas.aliyuncs.com/api/v1/models/permissions" \
    --header "Authorization: Bearer ${DASHSCOPE_API_KEY}" \
    --header 'Content-Type: application/json' \
    --data '{"access_all_entities": "OPEN"}'
```

> **注意**：更新授权接口的参数表将训练权限写作 `finetune`，而同页请求示例与查询接口的返回字段均为 `fine_tune`。字段命名在原文中不一致，接入时建议先小范围验证实际生效的字段名，或同时确认服务端返回。

> **注意**：`CLOSE` 会**清空历史推理授权**，而非仅关闭开关；执行前请先用 `authorization_scope=AUTHORIZED` 备份当前授权列表。

## 限制与注意事项

- **批量上限**：更新限流单次 1~200 个模型；更新授权单次 1~20 个模型；查询授权 `page_size` 最大 200。超限需自行分批。
- **作用域**：限流与授权变更均作用于 URL 中的 `{WorkspaceId}` 所指业务空间；API Key 必须属于对应地域与业务空间，跨地域 Key 不可复用。
- **层级约束**：业务空间限流总和受账号级 `model_limit` 约束；`workspace_limit` 为 `null` 表示未单独设置，此时按账号级限流生效。
- **语义差异**：限流的 `OVERLAY` 与授权的「不传即保持现状」都是部分更新语义，未传字段不会被清零；要清除限流必须显式使用 `operation_type=DELETE`。
- **下线信息**：模型列表中的 `inference_offline_info.offline_time` 与 `equivalent_snapshot` 可用于提前规划模型迁移，建议在选型脚本中一并读取。
- **错误处理**：失败时 `success=false`，`code`/`message` 给出原因（如 `InvalidParameter`），排查时请携带 `request_id`；完整错误码参见百炼「错误信息」文档。

## 来源文档

- [模型管理](../../raw/model-api-reference/model-management.md) · [官网](https://help.aliyun.com/zh/model-studio/model-management)
- [查询模型列表](../../raw/model-api-reference/model-management/list-models.md) · [官网](https://help.aliyun.com/zh/model-studio/list-models)
- [查询模型限额](../../raw/model-api-reference/model-management/list-quotas.md) · [官网](https://help.aliyun.com/zh/model-studio/list-quotas)
- [更新模型限流](../../raw/model-api-reference/model-management/update-model-rate-limits.md) · [官网](https://help.aliyun.com/zh/model-studio/update-model-rate-limits)
- [查询模型授权](../../raw/model-api-reference/model-management/list-model-permissions.md) · [官网](https://help.aliyun.com/zh/model-studio/list-model-permissions)
- [更新模型授权](../../raw/model-api-reference/model-management/update-model-permissions.md) · [官网](https://help.aliyun.com/zh/model-studio/update-model-permissions)


