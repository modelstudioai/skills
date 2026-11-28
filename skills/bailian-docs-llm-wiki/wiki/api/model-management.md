# model management

模型管理是百炼平台的核心能力之一，提供对可用模型的发现、权限控制、限流配置与使用监控等全生命周期操作。开发者可通过统一 API 接口查询模型元信息、设置调用配额、授权业务空间访问权限，并基于返回的 `model` 字段在推理请求中准确指定目标模型。所有操作均需通过 API Key 认证，并按地域 Endpoint 调用。

## 支持的模型与功能

百炼平台支持多厂商、多模态、多能力的模型，涵盖文本生成（TG）、深度思考（Reasoning）、视觉理解（VU）、图片/视频生成（IG/VG）、语音识别（ASR）、TTS、3D 生成、实时全模态（Realtime-Omni）等能力。模型来源包括 `qwen`（阿里巴巴-千问）、`zhipu-ai`（智谱AI）、`moonshot-ai`（月之暗面）、`deepseek`、`kling`、`vidu` 等十余家供应商。部署模式支持 `global`、`asia-pacific-china`（中国）、`european-union`（欧盟）、`united-states`（美国）等区域隔离选项。详细模型列表及能力标签可通过 [查询模型列表](../../raw/model-api-reference/model-management/list-models.md) 接口获取。

## 关键参数

| 参数 | 说明 | 示例值 |
|------|------|--------|
| `model` | 模型唯一 ID（必填于推理请求），用于精确匹配模型（如 `qwen3.8-max`） | `"qwen3.8-max"` |
| `capabilities` | 模型能力数组，用于筛选或校验（如 `["TG", "Reasoning"]`） | `["TG", "VU"]` |
| `features` | 模型特性支持，如 `function-calling`、`structured-outputs`、`cache` | `["function-calling", "cache"]` |
| `context_window` | 模型上下文总长度（单位：token），部分模型达 1,000,000 | `1000000` |
| `request_limit` / `usage_limit` | 限流参数：QPM（次/分钟）和 TPM（[Token](../concepts/token.md)/分钟） | `60`, `100000` |
| `authorization_scope` | 权限查询范围：`AUTHORIZABLE`（可授权）或 `AUTHORIZED`（已授权） | `"AUTHORIZED"` |

> **注意**：文档 3 中 `update-model-rate-limits.md` 的示例请求地址为 `https://dashscope.aliyuncs.com/api/v1/models/limits`，但文档 2 和文档 4 明确要求将 `{WorkspaceId}` 替换为实际业务空间 ID（如 `https://{WorkspaceId}.cn-beijing.maas.aliyuncs.com/api/v1/models/limits`）。生产环境必须使用带 WorkspaceId 的地址，否则将返回鉴权失败；[查询模型限额](../../raw/model-api-reference/model-management/list-quotas.md) 已明确该要求。

## 使用方式

### 1. 查询模型
使用 `GET /api/v1/models` 获取模型列表，支持按 `name`（模糊）、`model`（精确）、`providers`、`capabilities`、`features`、`context_window` 等参数过滤：
```bash
curl "https://{WorkspaceId}.cn-beijing.maas.aliyuncs.com/api/v1/models?model=qwen3.8-max" \
  -H "Authorization: Bearer $DASHSCOPE_API_KEY"
```

### 2. 查询与设置权限
- 查询已授权模型：`GET /api/v1/models/permissions?authorization_scope=AUTHORIZED`
- 授权单个模型：`POST /api/v1/models/permissions`，Body 包含 `{"models": [{"model": "qwen-plus", "inference": true}]}`
- 一键授权全部推理模型：`{"access_all_entities": "OPEN"}`  
详见 [更新模型授权](../../raw/model-api-reference/model-management/update-model-permissions.md)。

### 3. 查询与更新限流
- 查询当前限流：`GET /api/v1/models/limits?model=qwen3.8-max`
- 更新限流（覆盖模式）：
```json
POST /api/v1/models/limits
{
  "models": [{
    "model": "qwen3.8-max",
    "operation_type": "OVERLAY",
    "request_limit": 100,
    "request_limit_period": 60,
    "usage_limit": 500000,
    "usage_limit_period": 60
  }]
}
```
> **注意**：TPM（用量限制）不可独立设置——若未设置 QPM，直接设置 TPM 将报错 `Cannot set TPM without QPM`；如需仅限 RPM，须先 `DELETE` 再 `OVERLAY` QPM，详见 [更新模型限流](../../raw/model-api-reference/model-management/update-model-rate-limits.md)。

## 限制和注意事项

- **地域隔离**：所有模型管理接口均按地域部署，必须使用对应地域的 Endpoint（如北京、新加坡、法兰克福等），跨地域调用将失败。
- **权限前置**：调用 `models/permissions` 或 `models/limits` 前，业务空间必须已获得对应模型的 `inference` 权限；否则即使限流配置成功，推理请求仍会因权限拒绝而失败。
- **分页约束**：`page_size` 最大为 200（文档 4），但 `list-models.md` 默认为 20，且未声明上限；建议显式指定 `page_size` 避免意外截断。
- **PTU 部署限制**：仅标注 `deployment_methods: ["ptu"]` 的模型支持预置吞吐量部署，该字段不可通过通用模型列表接口筛选，需结合 [查询模型列表](../../raw/model-api-reference/model-management/list-models.md) 的 `deployment_methods` 参数判断。
- **异步任务限制**：部分模型（如 `wan2.6-i2v-flash`）额外限制 `async_user_queue_limit` 和 `async_user_concurrency_limit`，该字段仅在 `/models/limits` 返回中出现，不参与权限或元数据查询。

## 来源文档

- [查询模型列表](../../raw/model-api-reference/model-management/list-models.md)
- [查询模型限额](../../raw/model-api-reference/model-management/list-quotas.md)
- [更新模型限流](../../raw/model-api-reference/model-management/update-model-rate-limits.md)
- [查询模型授权](../../raw/model-api-reference/model-management/list-model-permissions.md)
- [更新模型授权](../../raw/model-api-reference/model-management/update-model-permissions.md)


