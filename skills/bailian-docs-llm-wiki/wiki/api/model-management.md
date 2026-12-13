# model management

模型管理是百炼平台提供的一组管控类 HTTP API，用于查询平台可用模型清单及其能力、定价与上下文规格，并对业务空间维度的模型限流（RPM/TPM）和模型授权（推理/微调/部署）进行读写。所有接口均基于业务空间 Endpoint + API Key 鉴权，返回统一的 `code / message / success / output / request_id` 结构，适合在自动化运维、配额巡检和多空间权限治理场景中集成。接口清单见 [模型管理](../../raw/model-api-reference/model-management.md)。

## 接口总览

| 功能 | 方法与路径 | 说明 |
| --- | --- | --- |
| 查询模型列表 | `GET /api/v1/models` | 按作者、能力、特性、上下文长度、部署模式等筛选模型 |
| 查询模型限流 | `GET /api/v1/models/limits` | 返回账号级与业务空间级限流配额 |
| 更新模型限流 | `POST /api/v1/models/limits` | 合并覆盖或删除指定模型的限流 |
| 查询模型授权 | `GET /api/v1/models/permissions` | 查询可授权/已授权模型及权限明细 |
| 更新模型授权 | `POST /api/v1/models/permissions` | 逐模型授权或一键授权 |

## 通用调用约定

### Endpoint

除美国（弗吉尼亚）外，各地域均使用业务空间前缀域名，调用时替换 `{WorkspaceId}`：

```
https://{WorkspaceId}.cn-beijing.maas.aliyuncs.com/api/v1/...        # 华北2（北京）
https://{WorkspaceId}.ap-southeast-1.maas.aliyuncs.com/api/v1/...    # 新加坡
https://{WorkspaceId}.cn-hongkong.maas.aliyuncs.com/api/v1/...       # 中国香港
https://{WorkspaceId}.ap-northeast-1.maas.aliyuncs.com/api/v1/...    # 日本（东京）
https://{WorkspaceId}.eu-central-1.maas.aliyuncs.com/api/v1/...      # 德国（法兰克福）
https://dashscope-us.aliyuncs.com/api/v1/...                         # 美国（弗吉尼亚）
```

> **注意**：[更新模型限流](../../raw/model-api-reference/model-management/update-model-rate-limits.md) 与 [更新模型授权](../../raw/model-api-reference/model-management/update-model-permissions.md) 的「请求地址」表格只列出了 `{WorkspaceId}.cn-beijing.maas.aliyuncs.com`，但同文档的 curl 示例使用的是旧域名 `https://dashscope.aliyuncs.com`。两者不一致，建议以请求地址表格中的业务空间域名为准；写操作目前也仅在华北2（北京）有明确文档支持。

### 鉴权

所有接口在 Header 中传入 `Authorization: Bearer <API Key>`，API Key 需在**对应地域**的控制台按业务空间获取，推荐配置到环境变量 `DASHSCOPE_API_KEY`。

### 分页与响应结构

- 查询类接口统一使用 `page_no`（从 1 开始，默认 1）、`page_size`（默认 20）。
- 通过 `output.total` 判断是否读完，递增 `page_no` 翻页。
- 成功时 `code`、`message` 为 `null`，`success` 为 `true`；两个更新接口的 `output` 恒为 `null`。
- `request_id` 用于问题排查，建议在日志中留存。

## 查询模型列表

`GET /api/v1/models`，详见 [查询模型列表](../../raw/model-api-reference/model-management/list-models.md)。

### 主要筛选参数

| 参数 | 类型 | 说明 |
| --- | --- | --- |
| `name` | String | 模型名称模糊搜索，如 `qwen` |
| `model` | String | 模型 ID 精确查询 |
| `language` | String | `zh-CN` / `en-US` |
| `providers` | Array[String] | 模型作者：`qwen`、`wan`、`deepseek`、`zhipu-ai`、`moonshot-ai`、`mini-max`、`kling`、`vidu`、`tripo`、`xiaomi` 等 |
| `inference_providers` | Array[String] | 推理服务供应商：`aliyun-bailian`、`alibaba-cloud-modelstudio`、`siliconflow` 等 |
| `capabilities` | Array[String] | 能力：`TG` 文本生成、`Reasoning` 深度思考、`VU` 视觉理解、`IG` 图片生成、`VG` 视频生成、`ASR`/`TTS`、`TR`/`ME` 向量、`Realtime-*`、`3D-generation` 等 |
| `features` | Array[String] | 特性：`function-calling`、`structured-outputs`、`web-search`、`prefix-completion`、`cache`、`batch`、`fine-tuning`、`model-experience` |
| `context_window` | Integer | 返回上下文长度**严格小于**该值的模型 |
| `service_site` | String | 部署地域：`global`、`international`、`asia-pacific-china`、`cn-hongkong`、`european-union`、`united-states`、`japan` |
| `supports` | Array[String] | `inference`（默认）/ `deploy` |
| `deployment_methods` | Array[String] | `ptu`（预置吞吐量） |
| `deployment_ptu_service_tiers` | Array[String] | PTU 类型，需同时设置 `deployment_methods` 含 `ptu` |

数组参数通过重复参数名传递，多值之间为「或」关系：

```bash
curl --get "https://{WorkspaceId}.cn-beijing.maas.aliyuncs.com/api/v1/models" \
  -H "Authorization: Bearer $DASHSCOPE_API_KEY" \
  -d "capabilities=TG" -d "capabilities=Reasoning" \
  -d "features=function-calling" \
  -d "page_no=1" -d "page_size=20"
```

> **注意**：`capabilities` 与 `features` 只能通过 HTTP API 使用，DashScope SDK 未暴露这两个参数。

### 关键返回字段

`output.models[]` 中每个模型对象包含：

- `model` / `name` / `description` / `provider` / `inference_provider`
- `capabilities[]`、`features[]`：取值与同名查询参数一致
- `inference_metadata.request_modality` / `response_modality`：`Text`、`Image`、`Audio`、`Video`
- `model_info`：`context_window`、`max_input_tokens`、`max_output_tokens`、`max_reasoning_tokens`、`reasoning_max_input_tokens`、`reasoning_max_output_tokens`；值为 `null` 表示无限制或不适用
- `prices[]`：按计费区间返回，`range_name` 为 `Default` 或具体区间（如 `32k<Input<=128k`）；内层 `prices[]` 含 `type`、`price`、`price_unit`、`price_name`、`time_band`
- `published_time`（可能为 `null`）、`equivalent_snapshot`（对应快照模型）、`inference_offline_info.offline_time`（预计下线时间）

做容量规划时应读取 `model_info` 而非硬编码上下文长度；做成本估算时需按 `range_name` 分段匹配价格，并关注 `inference_offline_info` 以便提前迁移。

### Python SDK

```python
import os, dashscope

client = dashscope.Client(
    api_key=os.getenv("DASHSCOPE_API_KEY"),
    base_url="https://{WorkspaceId}.cn-beijing.maas.aliyuncs.com/api/v1",
)
resp = client.models.list(page_no=1, page_size=20)   # resp.models / resp.total_count
model = client.models.get("qwen-plus")               # 按 ID 精确查询
```

> **注意**：DashScope Python SDK 2.x 的 `provider` 参数只在**客户端筛选当前页**，返回对象的 `total_count` 仍是筛选前的总数。需要准确总数时请改用 HTTP API 的 `providers` 参数。另注意 SDK 字段名为 `total_count`，HTTP 响应中为 `output.total`。

## 限流管理

### 查询限流

`GET /api/v1/models/limits`，支持 `name`、`model`、`page_no`、`page_size`，详见 [查询模型限额](../../raw/model-api-reference/model-management/list-quotas.md)。

```bash
curl "https://{WorkspaceId}.cn-beijing.maas.aliyuncs.com/api/v1/models/limits?model=qwen-plus" \
  -H "Authorization: Bearer $DASHSCOPE_API_KEY"
```

`output.quotas[]` 每项含 `model`、`workspace_id`，以及两级限流对象：

| 字段 | 含义 |
| --- | --- |
| `request_limit` | 请求次数上限 |
| `request_limit_period` | 请求限流周期（秒）：`60` 即 RPM，`1` 即 QPS |
| `usage_limit` | 用量上限，`null` 表示无用量限制 |
| `usage_limit_field` | 用量类型，如 `total_tokens` |
| `usage_limit_period` | 用量限流周期（秒） |
| `async_user_queue_limit` | 异步任务排队数上限 |
| `async_user_concurrency_limit` | 异步任务最大并发数 |

- `model_limit`：账号级总上限，可能为 `null`。
- `workspace_limit`：业务空间级限流，字段同上；`null` 表示未单独设置。所有业务空间限流之和不得超过 `model_limit`。
- 视频/图像等异步模型通常只有 `request_limit` 与异步排队/并发限制，`usage_limit` 为 `null`。

### 更新限流

`POST /api/v1/models/limits`，Body 传 `models` 数组（1~200 项）：

| 字段 | 说明 |
| --- | --- |
| `model` | 必填，模型 ID |
| `operation_type` | `OVERLAY`（默认，只覆盖传入字段，未传字段回填当前值）/ `DELETE`（删除限流，此时限流值字段必须全部为空） |
| `request_limit` | 请求次数上限，非负 |
| `request_limit_period` | 请求限流周期，正整数，单位秒 |
| `usage_limit` | Token 用量上限，非负 |
| `usage_limit_period` | 用量限流周期，正整数，单位秒 |

```bash
curl -X POST "https://{WorkspaceId}.cn-beijing.maas.aliyuncs.com/api/v1/models/limits" \
  -H "Authorization: Bearer ${DASHSCOPE_API_KEY}" \
  -H 'Content-Type: application/json' \
  -d '{"models":[{"model":"qwen-plus","operation_type":"OVERLAY",
        "request_limit":60,"request_limit_period":60,
        "usage_limit":100000,"usage_limit_period":60}]}'
```

约束与坑点：

- **不能只设 TPM**：若模型当前无 QPM 限制，单独设置 `usage_limit` 会返回 `InvalidParameter`（`Cannot set TPM without QPM ... please set QPM first`）。
- **只限 RPM、豁免 TPM** 需两步：先 `{"model":"X","operation_type":"DELETE"}` 清空全部限流，再 `OVERLAY` 只写 `request_limit` + `request_limit_period`。两步非原子，中间存在短暂无限制窗口，建议在低峰期执行。
- `DELETE` 时若仍携带限流值字段会校验失败。

> **注意**：[查询模型限额](../../raw/model-api-reference/model-management/list-quotas.md) 中 `request_limit_period` 可为 `1`（QPS），而 [更新模型限流](../../raw/model-api-reference/model-management/update-model-rate-limits.md) 将 `request_limit`/`usage_limit` 描述为 QPM/TPM（每分钟）。写入时请显式指定 `*_period`，不要依赖「每分钟」的默认假设；读取时也必须结合 `*_period` 换算，避免把 QPS 误读为 RPM。

## 授权管理

### 查询授权

`GET /api/v1/models/permissions`，详见 [查询模型授权](../../raw/model-api-reference/model-management/list-model-permissions.md)。

| 参数 | 说明 |
| --- | --- |
| `name` | 对 `name` 与 `model_id` 做模糊匹配 |
| `model` | 对 `model_id` 精确匹配 |
| `page_no` / `page_size` | 默认 1 / 20，`page_size` 取值 1~200 |
| `authorization_scope` | `AUTHORIZABLE`（默认，可授权模型）/ `AUTHORIZED`（已授权模型） |
| `action` | 权限动作维度，当前仅 `INFERENCE`；仅在 `authorization_scope=AUTHORIZED` 时生效 |

返回 `output.permissions[]`，每项含 `model`、`name` 和 `permissions` 对象：`inference`（调用）、`fine_tune`（训练）、`deploy`（部署），均为 Boolean。

```bash
curl "https://{WorkspaceId}.cn-beijing.maas.aliyuncs.com/api/v1/models/permissions?authorization_scope=AUTHORIZED&action=INFERENCE&page_no=1&page_size=20" \
  -H "Authorization: Bearer ${DASHSCOPE_API_KEY}"
```

### 更新授权

`POST /api/v1/models/permissions`，详见 [更新模型授权](../../raw/model-api-reference/model-management/update-model-permissions.md)。

| 字段 | 说明 |
| --- | --- |
| `models` | 逐模型授权列表，1~20 项；`access_all_entities` 为 `OPEN`/`CLOSE` 时可空，为 `KEEP` 或不传时必填 |
| `models[].model` | 必填，模型 ID |
| `models[].inference` | `true` 授权推理 / `false` 取消 / 不传保持现状 |
| `models[].finetune` | 微调权限，语义同上 |
| `models[].deploy` | 部署权限，语义同上 |
| `access_all_entities` | `OPEN`：一键授权当前空间全部推理模型（含后续新增）；`CLOSE`：取消一键授权并**清空历史推理授权**；`KEEP`（默认）：保持逐模型授权行为 |

```bash
# 逐模型授权
curl -X POST "https://{WorkspaceId}.cn-beijing.maas.aliyuncs.com/api/v1/models/permissions" \
  -H "Authorization: Bearer ${DASHSCOPE_API_KEY}" -H 'Content-Type: application/json' \
  -d '{"models":[{"model":"qwen-plus","inference":true},{"model":"qwen-max","inference":true}]}'

# 一键授权
curl -X POST "https://{WorkspaceId}.cn-beijing.maas.aliyuncs.com/api/v1/models/permissions" \
  -H "Authorization: Bearer ${DASHSCOPE_API_KEY}" -H 'Content-Type: application/json' \
  -d '{"access_all_entities":"OPEN"}'
```

> **注意**：微调权限字段名在文档中不一致——[更新模型授权](../../raw/model-api-reference/model-management/update-model-permissions.md) 的参数表写作 `finetune`，但同文档请求示例与查询接口返回使用 `fine_tune`。集成时建议先小流量验证哪种拼写生效，并对未生效字段做回读校验（调用查询授权接口确认）。

## 限制和注意事项

- **批量上限不同**：更新限流 `models` 为 1~200 项，更新授权 `models` 为 1~20 项；查询授权的 `page_size` 上限 200。超限需自行分批。
- **写操作不幂等语义**：`OVERLAY` 为字段级合并覆盖，未传字段回填当前值；授权接口未传字段表示「保持现状」，因此无法用「省略字段」表达「取消授权」，取消必须显式传 `false`。
- **`CLOSE` 有破坏性**：会清空历史推理授权，执行前先用 `authorization_scope=AUTHORIZED` 导出当前授权快照。
- **`OPEN` 影响未来模型**：一键授权覆盖后续新增的推理模型，合规敏感场景应改用逐模型授权。
- **层级约束**：业务空间限流总和不得超过账号级 `model_limit`；`model_limit` 为 `null` 时说明该模型未配置账号级上限。
- **筛选语义**：`context_window` 是「严格小于」而非「小于等于」；数组型筛选参数多值之间为「或」，不同参数之间为「与」。
- **地域一致性**：API Key、Endpoint 地域与业务空间必须匹配，跨地域调用会鉴权失败。
- 失败时统一返回 `code` / `message`（如 `InvalidParameter`），排查请携带 `request_id`，错误码详情参见平台「错误信息」文档。

## 来源文档

- [模型管理](../../raw/model-api-reference/model-management.md) · [官网](https://help.aliyun.com/zh/model-studio/model-management)
- [查询模型列表](../../raw/model-api-reference/model-management/list-models.md) · [官网](https://help.aliyun.com/zh/model-studio/list-models)
- [查询模型限额](../../raw/model-api-reference/model-management/list-quotas.md) · [官网](https://help.aliyun.com/zh/model-studio/list-quotas)
- [更新模型限流](../../raw/model-api-reference/model-management/update-model-rate-limits.md) · [官网](https://help.aliyun.com/zh/model-studio/update-model-rate-limits)
- [查询模型授权](../../raw/model-api-reference/model-management/list-model-permissions.md) · [官网](https://help.aliyun.com/zh/model-studio/list-model-permissions)
- [更新模型授权](../../raw/model-api-reference/model-management/update-model-permissions.md) · [官网](https://help.aliyun.com/zh/model-studio/update-model-permissions)


