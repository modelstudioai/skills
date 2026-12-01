# model management

模型管理是百炼平台的核心能力之一，提供模型发现、权限控制、限流配置与元信息查询等全生命周期管理接口。开发者可通过统一 API 体系动态获取模型能力、设置调用配额、授权业务空间使用范围，并基于结构化元数据（如上下文长度、模态支持、定价）进行技术选型与资源规划。

## 支持的模型/功能

百炼平台支持多源模型接入，涵盖阿里巴巴-千问（`qwen`）、智谱AI（`zhipu-ai`）、月之暗面（`moonshot-ai`）、DeepSeek、MiniMax 等主流厂商模型，以及万相（`wan`）、Kling、Vidu、PixVerse 等垂类生成模型。模型能力覆盖文本生成（`TG`）、深度思考（`Reasoning`）、视觉理解（`VU`）、图片/视频生成（`IG`/`VG`）、语音识别（`ASR`）与合成（`TTS`）、3D 生成、实时全模态（`Realtime-Omni`）等。所有模型均通过 [查询模型列表](../../raw/model-api-reference/model-management/list-models.md) 接口统一暴露，支持按 `capabilities`、`features`（如 `function-calling`、`structured-outputs`）、`providers`、`inference_providers` 等多维条件筛选。

> **注意**：文档 1 中 `inference_providers` 列表包含 `alibaba-cloud-modelstudio`，但该值在实际返回字段 `inference_provider` 中未见示例；同时 `providers` 与 `inference_providers` 语义边界模糊（前者指模型作者，后者指推理服务方），建议以响应体中 `provider` 和 `inference_provider` 字段的实际取值为准，而非仅依赖参数枚举。

## 关键参数

| 参数 | 说明 | 示例值 | 来源 |
|------|------|--------|------|
| `model` | 模型唯一 ID，用于所有模型操作（调用、限流、授权） | `"qwen3.8-max"` | [查询模型列表](../../raw/model-api-reference/model-management/list-models.md) |
| `context_window` | 模型总上下文长度（[Token](../concepts/token.md)），含输入与输出上限 | `1000000` | [查询模型列表](../../raw/model-api-reference/model-management/list-models.md) |
| `request_limit` / `request_limit_period` | 请求频次限制（QPS/RPM），单位为秒 | `60` / `60` 表示 60 RPM | [更新模型限流](../../raw/model-api-reference/model-management/update-model-rate-limits.md) |
| `usage_limit` / `usage_limit_period` | [Token](../concepts/token.md) 用量限制（TPM），单位为秒 | `100000` / `60` 表示 100K TPM | [更新模型限流](../../raw/model-api-reference/model-management/update-model-rate-limits.md) |
| `inference` / `finetune` / `deploy` | 授权开关，控制业务空间对模型的操作权限 | `true`, `false` | [更新模型授权](../../raw/model-api-reference/model-management/update-model-permissions.md) |

## 使用方式

### 1. 发现可用模型  
调用 `GET /api/v1/models` 获取模型列表，支持分页（`page_no`/`page_size`）与多条件过滤。推荐先用 `name=qwen` 或 `providers=["qwen"]` 快速定位，再结合 `capabilities=["Reasoning","VU"]` 精确筛选。Python SDK 示例见 [查询模型列表](../../raw/model-api-reference/model-management/list-models.md)。

### 2. 查询与设置限流  
- **查限额**：`GET /api/v1/models/limits?model=qwen3.8-max` 返回账号级（`model_limit`）与业务空间级（`workspace_limit`）配额。  
- **设限额**：`POST /api/v1/models/limits` 提交 JSON Body，支持 `OVERLAY`（增量更新）与 `DELETE`（清空限流）两种 `operation_type`。注意：TPM 设置需先存在 QPM 配置，否则报错 `Cannot set TPM without QPM` —— 此约束在 [更新模型限流](../../raw/model-api-reference/model-management/update-model-rate-limits.md) 中明确说明。

### 3. 管理模型授权  
- **查授权状态**：`GET /api/v1/models/permissions?authorization_scope=AUTHORIZED` 获取当前已启用推理权限的模型列表。  
- **授予权限**：`POST /api/v1/models/permissions` 提交 `models` 数组或启用 `access_all_entities=OPEN` 一键授权。授权后模型方可被业务空间调用，否则触发 `Model xxx is not authorized for Inference` 错误。

## 限制和注意事项

- **地域 Endpoint 差异**：所有模型管理接口均需指定地域 Endpoint（如北京为 `https://{WorkspaceId}.cn-beijing.maas.aliyuncs.com/api/v1/...`），美国弗吉尼亚地区使用独立域名 `dashscope-us.aliyuncs.com`，且不支持 WorkspaceId 路径变量（见 [查询模型列表](../../raw/model-api-reference/model-management/list-models.md) 和 [查询模型限额](../../raw/model-api-reference/model-management/list-quotas.md)）。
- **限流继承关系**：业务空间级限流（`workspace_limit`）不能超过账号级限流（`model_limit`），且 `workspace_limit` 为 `null` 表示未单独设置，完全继承账号级配额。
- **授权与限流解耦**：模型授权（`permissions`）控制“能否调用”，限流（`limits`）控制“调用多少”，二者独立配置。即使模型已授权，若超出限流仍会返回 429 错误。
- **SDK 兼容性提示**：DashScope Python SDK 2.x 的 `client.models.list()` 方法将响应中的 `total` 映射为 `resp.total_count`，但 `providers` 查询参数仅在客户端过滤当前页结果，`total_count` 值仍为未筛选前总数（见 [查询模型列表](../../raw/model-api-reference/model-management/list-models.md)）。

## 来源文档

- [查询模型列表](../../raw/model-api-reference/model-management/list-models.md)
- [查询模型限额](../../raw/model-api-reference/model-management/list-quotas.md)
- [更新模型限流](../../raw/model-api-reference/model-management/update-model-rate-limits.md)
- [查询模型授权](../../raw/model-api-reference/model-management/list-model-permissions.md)
- [更新模型授权](../../raw/model-api-reference/model-management/update-model-permissions.md)


