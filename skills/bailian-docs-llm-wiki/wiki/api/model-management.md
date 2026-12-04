# model management

百炼平台的模型管理 API 提供对业务空间内模型的查询、限流配额管理和授权控制能力。开发者可通过这些接口获取可用模型列表及其定价信息，设置和查询模型的请求频率与用量限制，以及管理模型的推理、微调和部署权限。所有接口均基于 RESTful 风格，使用 API Key 进行认证。

## 核心功能概览

模型管理包含以下五个接口：

| 功能 | HTTP 方法 | 路径 |
|------|-----------|------|
| 查询模型列表 | GET | `/api/v1/models` |
| 查询模型限额 | GET | `/api/v1/models/limits` |
| 更新模型限流 | POST | `/api/v1/models/limits` |
| 查询模型授权 | GET | `/api/v1/models/permissions` |
| 更新模型授权 | POST | `/api/v1/models/permissions` |

## 支持的模型与筛选维度

[查询模型列表](../../raw/model-api-reference/model-management/list-models.md) 接口支持丰富的筛选条件，帮助开发者快速定位所需模型：

**按模型作者（providers）筛选：** `qwen`、`deepseek`、`zhipu-ai`、`mini-max`、`moonshot-ai`、`wan`、`kling`、`pixverse`、`vidu`、`tripo`、`xiaomi` 等。

**按模型能力（[capabilities](../guides/capabilities.md)）筛选：** `TG`（文本生成）、`Reasoning`（深度思考）、`VU`（视觉理解）、`IG`（图片生成）、`VG`（视频生成）、`ASR`（语音识别）、`TTS`（语音合成）、`ME`（多模态向量）、`3D-generation`（3D 生成）等。传入多个值时使用重复参数名，如 `capabilities=TG&capabilities=Reasoning`。

**按模型特性（features）筛选：** `function-calling`、`structured-outputs`、`web-search`、`cache`、`batch`、`fine-tuning`、`prefix-completion` 等。

**按部署模式（service_site）筛选：** `global`、`international`、`asia-pacific-china`、`european-union`、`united-states`、`japan` 等。

返回结果中包含模型的上下文窗口长度（`context_window`）、最大输入/输出 Token 数、定价信息（按计费区间分段）以及输入输出模态等元数据。

## 关键参数说明

### 通用请求参数

所有接口均需通过 Header 传递认证信息：`Authorization: Bearer <API_KEY>`。请求地址中的 `{WorkspaceId}` 需替换为实际业务空间 ID。

分页参数统一为 `page_no`（从 1 开始，默认 1）和 `page_size`（默认 20）。查询模型列表和限额时支持 `name`（模糊搜索）和 `model`（精确匹配）两种模型定位方式。

### 限流配额参数

[查询模型限额](../../raw/model-api-reference/model-management/list-quotas.md) 返回的限流结构分为账号级（`model_limit`）和业务空间级（`workspace_limit`）两层，业务空间总限流不能超过账号级上限。关键字段：

- `request_limit` / `request_limit_period`：请求频率限制及其时间周期（秒）。周期为 60 表示 RPM，为 1 表示 QPS。
- `usage_limit` / `usage_limit_period`：Token 用量限制及其时间周期。
- `async_user_queue_limit` / `async_user_concurrency_limit`：异步任务的排队上限和最大并发数。

[更新模型限流](../../raw/model-api-reference/model-management/update-model-rate-limits.md) 支持两种操作类型：
- `OVERLAY`（默认）：合并覆盖，只更新传入字段，未传字段保持原值。
- `DELETE`：删除该模型的所有限流配置，此时限流值字段必须为空。

单次请求可批量操作 1~200 个模型。

> **注意**：更新限流接口的请求示例中使用了 `https://dashscope.aliyuncs.com/api/v1/models/limits` 作为 Endpoint，但请求说明表格中列出的地址格式为 `https://{WorkspaceId}.cn-beijing.maas.aliyuncs.com/api/v1/models/limits`。建议以请求说明中的带 WorkspaceId 格式为准，确保请求路由到正确的业务空间。

### 授权管理参数

[更新模型授权](../../raw/model-api-reference/model-management/update-model-permissions.md) 支持逐模型授权和一键授权两种模式：

- **逐模型授权**：通过 `models` 数组指定每个模型的 `inference`、`finetune`、`deploy` 权限（Boolean），单次最多 20 个模型。
- **一键授权**：设置 `access_all_entities` 为 `OPEN`（授权全部推理模型，含后续新增）或 `CLOSE`（取消一键授权并清空历史推理授权）。

查询授权时可通过 `authorization_scope` 区分 `AUTHORIZABLE`（可授权）和 `AUTHORIZED`（已授权）模型。

> **注意**：更新模型授权的请求参数表中微调权限字段名为 `finetune`，但请求示例 JSON 中使用的是 `fine_tune`；查询模型授权的返回结果中同样使用 `fine_tune`。实际调用时请以接口实际行为为准，建议优先尝试 `fine_tune` 写法。

## 使用方式

### 查询可用模型

```bash
curl --get "https://{WorkspaceId}.cn-beijing.maas.aliyuncs.com/api/v1/models" \
    -H "Authorization: Bearer $DASHSCOPE_API_KEY" \
    -d "capabilities=TG" \
    -d "features=function-calling" \
    -d "page_no=1" \
    -d "page_size=20"
```

Python SDK 方式：

```python
import os, dashscope

client = dashscope.Client(
    api_key=os.getenv('DASHSCOPE_API_KEY'),
    base_url="https://{WorkspaceId}.cn-beijing.maas.aliyuncs.com/api/v1",
)
resp = client.models.list(page_no=1, page_size=20)
print(resp.models)
```

### 设置模型限流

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

### 一键授权所有模型

```bash
curl -X POST "https://{WorkspaceId}.cn-beijing.maas.aliyuncs.com/api/v1/models/permissions" \
    -H "Authorization: Bearer $DASHSCOPE_API_KEY" \
    -H "Content-Type: application/json" \
    -d '{"access_all_entities": "OPEN"}'
```

## 多地域支持

查询模型列表和查询模型限额接口支持以下地域：华北2（北京）、新加坡、中国香港、日本（东京）、德国（法兰克福）、美国（弗吉尼亚）。各地域 Endpoint 格式为 `https://{WorkspaceId}.{region-id}.maas.aliyuncs.com/api/v1/...`，美国地域使用独立域名 `dashscope-us.aliyuncs.com`。

更新限流和授权接口目前仅在文档中列出华北2（北京）地域。

## 限制与注意事项

1. **TPM 豁免场景**：若需只限制 RPM 而豁免 TPM，需先 DELETE 全部限流再 OVERLAY 仅设置 QPM。两步操作非原子，中间存在短暂无限制窗口。
2. **TPM 依赖 QPM**：不能在没有 QPM 限制的情况下单独设置 TPM，否则会返回 `InvalidParameter` 错误。
3. **SDK 客户端筛选局限**：DashScope Python SDK 2.x 的 `provider` 参数仅在客户端对当前页做筛选，返回的 `total_count` 仍为筛选前总数，需注意分页逻辑。
4. **[capabilities](../guides/capabilities.md) 和 features 筛选**仅支持通过 HTTP API 使用，SDK 可能不直接暴露这些参数。
5. **授权查询的 action 参数**当前仅支持 `INFERENCE`，且只在 `authorization_scope=AUTHORIZED` 时生效。

## 来源文档

- [查询模型列表](../../raw/model-api-reference/model-management/list-models.md) · [官网](https://help.aliyun.com/zh/model-studio/list-models)
- [查询模型限额](../../raw/model-api-reference/model-management/list-quotas.md) · [官网](https://help.aliyun.com/zh/model-studio/list-quotas)
- [更新模型限流](../../raw/model-api-reference/model-management/update-model-rate-limits.md) · [官网](https://help.aliyun.com/zh/model-studio/update-model-rate-limits)
- [更新模型授权](../../raw/model-api-reference/model-management/update-model-permissions.md) · [官网](https://help.aliyun.com/zh/model-studio/update-model-permissions)
- [查询模型授权](../../raw/model-api-reference/model-management/list-model-permissions.md) · [官网](https://help.aliyun.com/zh/model-studio/list-model-permissions)


