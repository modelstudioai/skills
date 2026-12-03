# model management

模型管理是百炼平台的核心能力之一，提供对可用模型的发现、权限控制、限流配置与使用监控等全生命周期操作。开发者可通过统一 API 接口查询模型元信息、设置业务空间级配额、授权/取消模型访问权限，并实时获取当前限额状态。所有操作均基于 WorkspaceId 和 API Key 进行身份认证与作用域隔离。

## 支持的模型与功能

百炼平台支持多厂商、多模态、多能力的模型接入，涵盖文本生成（TG）、深度思考（Reasoning）、视觉理解（VU）、图片/视频生成（IG/VG）、语音识别（ASR）等 17 种能力标签，以及 function calling、结构化输出、web search 等 8 类特性。模型作者包括 `qwen`、`zhipu-ai`、`moonshot-ai`、`deepseek`、`kling` 等 14 家供应商；推理服务由 `aliyun-bailian`、`siliconflow`、`moonshot` 等 11 家服务商提供。模型部署模式支持 `global`、`asia-pacific-china`、`european-union` 等地域策略，详见 [查询模型列表](../../raw/model-api-reference/model-management/list-models.md)。

模型权限维度分为三类：`inference`（调用）、`fine_tune`（微调）、`deploy`（部署），默认仅开放推理权限。可授权模型范围取决于当前业务空间的订阅状态与平台策略，需通过 [查询模型授权](../../raw/model-api-reference/model-management/list-model-permissions.md) 接口确认可操作集合。

> **注意**：文档 4 中 `authorization_scope=AUTHORIZED` 时 `action` 参数仅支持 `INFERENCE`，但文档 5 的请求参数说明中 `models[].finetune` 字段明确存在且可设为 `true`，表明微调权限实际受控于授权接口——该矛盾说明文档 4 的描述已过时，应以文档 5 的字段定义为准。

## 关键参数

| 参数 | 位置 | 类型 | 说明 |
|------|------|------|------|
| `model` / `name` | Query | String | 模型 ID（精确匹配）或名称（模糊搜索），用于筛选目标模型，如 `qwen3.8-max` |
| `page_no` / `page_size` | Query | Integer | 分页参数，`page_no` 从 1 开始，`page_size` 最大 200（文档 4 明确限定） |
| `providers` / `capabilities` / `features` | Query | Array[String] | 多值筛选参数，需重复传参（如 `capabilities=TG&capabilities=Reasoning`），见 [查询模型列表](../../raw/model-api-reference/model-management/list-models.md) |
| `request_limit` / `usage_limit` | Body (POST `/limits`) | Number | QPM（每分钟请求数）与 TPM（每分钟 Token 数）配额值，`operation_type=DELETE` 时必须为空 |
| `access_all_entities` | Body (POST `/permissions`) | String | 一键授权开关：`OPEN`（全量授权推理模型）、`CLOSE`（清空）、`KEEP`（默认，保持逐模型设置） |

## 使用方式

### 查询模型元信息
使用 `GET /api/v1/models` 获取模型列表，支持按能力、特性、上下文长度（`context_window`）等条件过滤。推荐优先使用 `model` 参数精确查询单个模型，避免分页遍历。Python SDK 调用示例：
```python
client.models.get("qwen3.8-max")  # 单模型详情
client.models.list(page_size=50)   # 分页列表
```

### 管理模型权限
- 查询已授权模型：`GET /api/v1/models/permissions?authorization_scope=AUTHORIZED`
- 授权单个模型：`POST /api/v1/models/permissions`，Body 包含 `{"models": [{"model": "qwen-plus", "inference": true}]}`
- 一键授权全部推理模型：`POST /api/v1/models/permissions`，Body 为 `{"access_all_entities": "OPEN"}`  
详细字段与行为见 [更新模型授权](../../raw/model-api-reference/model-management/update-model-permissions.md)。

### 配置限流配额
- 查询当前限额：`GET /api/v1/models/limits?model=qwen3.8-max`
- 更新配额：`POST /api/v1/models/limits`，支持 `OVERLAY`（合并覆盖）与 `DELETE`（删除）两种操作类型。若需“仅限 RPM、不限 TPM”，须先 `DELETE` 再 `OVERLAY` 设置 `request_limit`（见 [更新模型限流](../../raw/model-api-reference/model-management/update-model-rate-limits.md) 中 TPM 豁免说明）。

## 限制和注意事项

- **地域 Endpoint 差异**：美国（弗吉尼亚）地域的模型列表与限额接口 Base URL 为 `https://dashscope-us.aliyuncs.com/api/v1`，其余地域均需拼接 `{WorkspaceId}` 前缀（如 `https://{WorkspaceId}.cn-beijing.maas.aliyuncs.com/api/v1`）。文档 1 与文档 2 对此有明确区分，但文档 3 和文档 5 的示例中错误地使用了 `https://dashscope.aliyuncs.com/api/v1`（无地域后缀），该地址**不可用**，属过时示例。
- **配额继承关系**：业务空间级限流（`workspace_limit`）不能超过账号级上限（`model_limit`），且 `workspace_limit` 为 `null` 表示未单独设置（继承账号级值）。
- **权限变更生效延迟**：模型授权变更通常在 30 秒内生效，但异步任务队列中的待处理请求仍按旧权限执行。
- **模型下线通知**：响应中 `inference_offline_info.offline_time` 字段标识预计下线时间，建议定期轮询关键模型状态。

## 来源文档

- [查询模型列表](../../raw/model-api-reference/model-management/list-models.md)
- [查询模型限额](../../raw/model-api-reference/model-management/list-quotas.md)
- [更新模型限流](../../raw/model-api-reference/model-management/update-model-rate-limits.md)
- [查询模型授权](../../raw/model-api-reference/model-management/list-model-permissions.md)
- [更新模型授权](../../raw/model-api-reference/model-management/update-model-permissions.md)


