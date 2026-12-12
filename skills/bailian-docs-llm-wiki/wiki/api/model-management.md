# model management

模型管理（Model Management）是百炼平台提供的一组 REST 接口，用于查询平台可用模型及其能力、定价与上下文长度，管理业务空间下模型的限流配额（RPM/TPM）与授权（推理/微调/部署）。所有接口以业务空间（Workspace）为作用域，通过 API Key 鉴权，适合在自动化运维、成本核算和多空间配额治理场景中集成。接口清单见 [模型管理](../../raw/model-api-reference/model-management.md)。

## 接口总览

| 功能 | 方法与路径 | 说明 |
| --- | --- | --- |
| 查询模型列表 | `GET /api/v1/models` | 按作者、能力、特性、上下文长度、部署模式等筛选模型 |
| 查询模型限额 | `GET /api/v1/models/limits` | 查询账号级与业务空间级限流配额 |
| 更新模型限流 | `POST /api/v1/models/limits` | 合并覆盖或删除指定模型的限流 |
| 查询模型授权 | `GET /api/v1/models/permissions` | 查询可授权/已授权模型及权限明细 |
| 更新模型授权 | `POST /api/v1/models/permissions` | 逐模型授权或一键授权 |

## 通用调用约定

**Endpoint**：查询类接口在多数地域可用，形如 `https://{WorkspaceId}.{region}.maas.aliyuncs.com/api/v1/...`，`{WorkspaceId}` 替换为业务空间 ID。已列出的地域包括：

- `cn-beijing`（华北2·北京）
- `ap-southeast-1`（新加坡）
- `cn-hongkong`（中国香港）
- `ap-northeast-1`（日本·东京）
- `eu-central-1`（德国·法兰克福）
- 美国（弗吉尼亚）为独立域名 `https://dashscope-us.aliyuncs.com/api/v1/...`，不带 WorkspaceId 前缀

**鉴权**：请求头 `Authorization: Bearer <API Key>`，API Key 需在对应地域、对应业务空间下获取，建议配置为环境变量 `DASHSCOPE_API_KEY`。

**分页**：`page_no` 从 1 开始（默认 1），`page_size` 默认 20；响应 `output.total` 为符合条件的总数，据此判断是否翻页读完。

**响应结构**：统一返回 `code`、`message`、`success`、`output`、`request_id`；成功时 `code`/`message` 为 `null`，写接口的 `output` 为 `null`。排查问题时提供 `request_id`。

> **注意**：[更新模型限流](../../raw/model-api-reference/model-management/update-model-rate-limits.md) 与 [更新模型授权](../../raw/model-api-reference/model-management/update-model-permissions.md) 的请求地址表仅列出华北2（北京），但正文示例使用了旧域名 `https://dashscope.aliyuncs.com/api/v1/...`。集成时优先使用带 `{WorkspaceId}` 的 `maas.aliyuncs.com` 域名，并确认目标地域是否支持写操作。

## 查询模型列表

详见 [查询模型列表](../../raw/model-api-reference/model-management/list-models.md)。

### 常用筛选参数（Query String）

| 参数 | 类型 | 说明 |
| --- | --- | --- |
| `name` | String | 模型名称模糊搜索，如 `qwen` |
| `model` | String | 模型 ID 精确查询，如 `qwen3.8-max` |
| `language` | String | 返回语言：`zh-CN` / `en-US` |
| `providers` | Array[String] | 模型作者，如 `qwen`、`deepseek`、`wan`、`zhipu-ai`、`moonshot-ai` 等 |
| `inference_providers` | Array[String] | 推理服务供应商，如 `aliyun-bailian`、`siliconflow` 等 |
| `capabilities` | Array[String] | 模型能力，仅 HTTP API 支持 |
| `features` | Array[String] | 模型特性，仅 HTTP API 支持 |
| `context_window` | Integer | 返回上下文长度**严格小于**该值的模型 |
| `service_site` | String | 部署模式：`global`、`international`、`asia-pacific-china`、`european-union`、`united-states`、`japan`、`cn-hongkong` |
| `supports` | Array[String] | 应用场景：`inference`（默认）/ `deploy` |
| `deployment_methods` | Array[String] | 部署方式，目前为 `ptu`（预置吞吐量） |
| `deployment_ptu_service_tiers` | Array[String] | PTU 类型，需同时设置 `deployment_methods` 含 `ptu` |

`capabilities` 取值：`TG`（文本生成）、`Reasoning`（深度思考）、`VU`（视觉理解）、`IG`（图片生成）、`VG`（视频生成）、`ASR`/`TTS`、`TR`（文本向量）、`ME`（多模态向量）、`Multimodal-Omni`、`Realtime-Omni`、`Realtime-ASR`、`Realtime-Text-to-Speech`、`Realtime-Audio-Translate`、`Realtime-Chatting`、`3D-generation`。

`features` 取值：`function-calling`、`structured-outputs`、`web-search`、`prefix-completion`、`cache`、`batch`、`fine-tuning`、`model-experience`。

数组参数通过重复参数名传递，多值之间为「或」关系：

```bash
curl --get "https://{WorkspaceId}.cn-beijing.maas.aliyuncs.com/api/v1/models" \
  -H "Authorization: Bearer $DASHSCOPE_API_KEY" \
  -d "capabilities=TG" -d "capabilities=Reasoning" \
  -d "features=function-calling" \
  -d "page_no=1" -d "page_size=20"
```

### 关键返回字段

`output.models[]` 中每个模型对象包含：

- `model` / `name` / `description` / `provider` / `inference_provider`
- `capabilities`、`features`：取值与同名查询参数一致
- `prices[]`：按计费区间返回，`range_name` 为 `Default` 或具体区间（如 `32k<Input<=128k`）；内层 `prices[]` 含 `type`（如 `input_token`/`output_token`）、`price`、`price_unit`（如「每百万tokens」）、`price_name`、`time_band`
- `model_info`：`context_window`、`max_input_tokens`、`max_output_tokens`、`max_reasoning_tokens`、`reasoning_max_input_tokens`、`reasoning_max_output_tokens`；值为 `null` 表示无限制或不适用
- `inference_metadata`：`request_modality` / `response_modality`，取值为 `Text`、`Image`、`Audio`、`Video`
- `published_time`（可能为 `null`）、`equivalent_snapshot`（对应快照模型）、`inference_offline_info.offline_time`（预计下线时间）

Python SDK 示例：

```python
import os, dashscope

client = dashscope.Client(
    api_key=os.getenv("DASHSCOPE_API_KEY"),
    base_url="https://{WorkspaceId}.cn-beijing.maas.aliyuncs.com/api/v1",
)
resp = client.models.list(page_no=1, page_size=20)  # resp.models / resp.total_count
model = client.models.get("qwen3.8-max")
```

> **注意**：DashScope Python SDK 2.x 的 `provider` 参数只在客户端对**当前页**做筛选，返回的 `total_count` 仍是筛选前的总数；需要准确的服务端筛选请直接使用 HTTP API 的 `providers`。`capabilities` 与 `features` 也只能通过 HTTP API 使用。

## 限流管理

### 查询限流

`GET /api/v1/models/limits`，支持 `name`（模糊）、`model`（精确）、`page_no`、`page_size`。返回 `output.quotas[]`，每项含 `model`、`workspace_id`、`model_limit`、`workspace_limit`，字段说明见 [查询模型限额](../../raw/model-api-reference/model-management/list-quotas.md)：

| 字段 | 含义 |
| --- | --- |
| `request_limit` | 请求频率上限 |
| `request_limit_period` | 请求限流周期（秒）：`60` 即 RPM，`1` 即 QPS |
| `usage_limit` | 用量上限，`null` 表示无用量限制 |
| `usage_limit_field` | 用量类型，如 `total_tokens` |
| `usage_limit_period` | 用量限流周期（秒） |
| `async_user_queue_limit` | 异步任务排队数上限 |
| `async_user_concurrency_limit` | 异步任务最大并发数 |

`model_limit` 为账号级总上限（可能为 `null`）；`workspace_limit` 为业务空间级限制，字段结构相同，`null` 表示未单独设置。所有业务空间的限流之和不得超过 `model_limit`。

### 更新限流

`POST /api/v1/models/limits`，Body 传 `models` 数组，单次 1~200 项：

| 参数 | 说明 |
| --- | --- |
| `models[].model` | 必填，模型 ID |
| `models[].operation_type` | `OVERLAY`（默认，仅覆盖传入字段，未传字段回填当前值）/ `DELETE`（删除限流，限流值字段必须全部为空） |
| `models[].request_limit` | 请求次数上限，非负 |
| `models[].request_limit_period` | 请求限流周期，正整数（秒） |
| `models[].usage_limit` | Token 用量上限，非负 |
| `models[].usage_limit_period` | 用量限流周期，正整数（秒） |

```bash
curl -X POST "https://{WorkspaceId}.cn-beijing.maas.aliyuncs.com/api/v1/models/limits" \
  -H "Authorization: Bearer ${DASHSCOPE_API_KEY}" \
  -H 'Content-Type: application/json' \
  -d '{"models":[{"model":"qwen-plus","operation_type":"OVERLAY",
       "request_limit":60,"request_limit_period":60,
       "usage_limit":100000,"usage_limit_period":60}]}'
```

**只限 RPM、豁免 TPM**：无法一次调用完成，需两步——先 `{"model":"X","operation_type":"DELETE"}` 清空全部限流，再 `OVERLAY` 只设置 `request_limit` + `request_limit_period`。两步非原子，中间存在短暂无限制窗口，建议在低峰期执行。

**常见错误**：未设置 QPM 时直接设置 TPM 会返回 `InvalidParameter`，报文如 `Cannot set TPM without QPM for model qwen-plus: no existing QPM limit, please set QPM first`。

> **注意**：[更新模型限流](../../raw/model-api-reference/model-management/update-model-rate-limits.md) 将 `request_limit`/`usage_limit` 描述为 QPM/TPM（每分钟），但 [查询模型限额](../../raw/model-api-reference/model-management/list-quotas.md) 的示例中存在 `request_limit_period=1`（QPS）、`usage_limit_period=6` 的配置。实际语义由 `*_period` 决定，不要假设一定是 60 秒；写入时显式传 `request_limit_period=60`、`usage_limit_period=60` 以获得 RPM/TPM 语义。

## 授权管理

### 查询授权

`GET /api/v1/models/permissions`，参数见 [查询模型授权](../../raw/model-api-reference/model-management/list-model-permissions.md)：

- `name`：对 `name` 与 `model_id` 模糊匹配；`model`：对 `model_id` 精确匹配
- `page_no` 默认 1；`page_size` 取值 1~200，默认 20
- `authorization_scope`：`AUTHORIZABLE`（可授权，默认）/ `AUTHORIZED`（已授权）
- `action`：权限动作维度，当前仅支持 `INFERENCE`，且仅在 `authorization_scope=AUTHORIZED` 时生效

返回 `output.permissions[]`，每项含 `model`、`name` 和 `permissions` 对象：`inference`（调用）、`fine_tune`（训练）、`deploy`（部署），均为 Boolean。

```bash
curl "https://{WorkspaceId}.cn-beijing.maas.aliyuncs.com/api/v1/models/permissions?authorization_scope=AUTHORIZED&action=INFERENCE&page_no=1&page_size=20" \
  -H "Authorization: Bearer ${DASHSCOPE_API_KEY}"
```

### 更新授权

`POST /api/v1/models/permissions`，支持两种模式（[更新模型授权](../../raw/model-api-reference/model-management/update-model-permissions.md)）：

1. **逐模型授权**：`models` 数组 1~20 项，每项 `model` 必填，`inference` / `finetune` / `deploy` 为 Boolean；`true` 授权、`false` 取消、不传保持现状。
2. **一键授权**：`access_all_entities` 取 `OPEN`（授权当前空间全部推理模型，含后续新增）、`CLOSE`（取消一键授权并清空历史推理授权）、`KEEP`（默认，保持逐模型行为）。传 `OPEN`/`CLOSE` 时 `models` 可省略；`KEEP` 或不传时 `models` 必填。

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

> **注意**：训练权限字段在文档中不一致——[更新模型授权](../../raw/model-api-reference/model-management/update-model-permissions.md) 的参数表写作 `finetune`，而同一篇的请求示例与 [查询模型授权](../../raw/model-api-reference/model-management/list-model-permissions.md) 的返回使用 `fine_tune`。写入前建议先用单个模型验证字段名生效情况，或以查询接口返回的 `fine_tune` 为准做兼容处理。

## 限制与注意事项

- **批量上限**：更新限流单次 1~200 个模型；更新授权逐模型模式单次 1~20 个模型；查询授权 `page_size` 最大 200。
- **层级约束**：业务空间限流之和不得超过账号级 `model_limit`；`workspace_limit` 为 `null` 表示未单独配置，此时受账号级限制约束。
- **删除语义**：`operation_type=DELETE` 时所有 `*_limit` / `*_period` 字段必须为空，否则参数校验失败。
- **依赖顺序**：设置 TPM 前必须已存在 QPM 限制；「只限 RPM」的两步法存在短暂无限制窗口。
- **一键授权副作用**：`CLOSE` 会清空历史推理授权，不可逆，切换前先用查询接口导出现有授权状态。
- **权限维度**：查询授权的 `action` 目前仅支持 `INFERENCE`，无法按微调/部署维度过滤已授权列表，但返回体仍包含 `fine_tune`、`deploy` 字段。
- **模型生命周期**：关注 `inference_offline_info.offline_time` 与 `equivalent_snapshot`，提前规划模型下线迁移；`published_time` 可能为 `null`。
- **计费解析**：`prices` 为两层数组结构，需按 `range_name` 区分分段计费，并结合 `time_band` 处理时段价格，不要直接取第一条作为唯一单价。
- **错误处理**：失败时读取 `code` 与 `message`，并记录 `request_id` 便于排查；常见参数错误码为 `InvalidParameter`。

## 来源文档

- [查询模型列表](../../raw/model-api-reference/model-management/list-models.md) · [官网](https://help.aliyun.com/zh/model-studio/list-models)
- [查询模型限额](../../raw/model-api-reference/model-management/list-quotas.md) · [官网](https://help.aliyun.com/zh/model-studio/list-quotas)
- [更新模型限流](../../raw/model-api-reference/model-management/update-model-rate-limits.md) · [官网](https://help.aliyun.com/zh/model-studio/update-model-rate-limits)
- [查询模型授权](../../raw/model-api-reference/model-management/list-model-permissions.md) · [官网](https://help.aliyun.com/zh/model-studio/list-model-permissions)
- [更新模型授权](../../raw/model-api-reference/model-management/update-model-permissions.md) · [官网](https://help.aliyun.com/zh/model-studio/update-model-permissions)
- [模型管理](../../raw/model-api-reference/model-management.md) · [官网](https://help.aliyun.com/zh/model-studio/model-management)


