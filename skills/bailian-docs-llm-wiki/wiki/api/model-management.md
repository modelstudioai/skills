# model management

模型管理是百炼平台的核心能力之一，提供对可用模型的发现、权限控制、限流配置与使用监控等全生命周期操作。开发者可通过统一 API 查询模型元信息、设置调用配额、授权业务空间访问权限，并基于模型能力与特性进行选型与集成。

## 支持的模型/功能

百炼平台支持多源模型，涵盖文本生成（TG）、深度思考（Reasoning）、视觉理解（VU）、图片/视频生成（IG/VG）、语音识别（ASR）与合成（TTS）等能力。模型作者包括 `qwen`（阿里巴巴-千问）、`zhipu-ai`（智谱AI）、`moonshot-ai`（月之暗面）、`deepseek` 等十余家供应商；推理服务由 `aliyun-bailian`、`siliconflow`、`kling` 等多家服务商提供。模型特性（`features`）支持 `function-calling`、`structured-outputs`、`web-search`、`cache`、`batch` 和 `fine-tuning` 等，便于构建高阶应用。完整模型列表及筛选方式详见 [查询模型列表](../../raw/model-api-reference/model-management/list-models.md)。

## 关键参数

模型管理相关接口共用以下核心参数：

- **`model`（String）**：模型 ID，用于精确查询或操作（如 `qwen3.8-max`），是所有管理操作的唯一标识。
- **`name`（String）**：模型名称模糊搜索字段，适用于列表类接口。
- **分页参数**：`page_no`（默认 1）和 `page_size`（默认 20，最大 200），适用于 `list-models`、`list-quotas`、`list-model-permissions`。
- **授权范围**：`authorization_scope`（`AUTHORIZABLE` 或 `AUTHORIZED`）和 `action`（当前仅 `INFERENCE`）用于权限查询。
- **限流维度**：`request_limit`（QPM/RPM）、`request_limit_period`（秒）、`usage_limit`（TPM）、`usage_limit_period`（秒）用于配额设置。

> **注意**：文档 4 中 `update-model-rate-limits` 的示例请求地址为 `https://dashscope.aliyuncs.com/api/v1/models/limits`，但其他文档（如文档 2）明确要求使用带 `{WorkspaceId}` 的地域化 Endpoint（如 `https://{WorkspaceId}.cn-beijing.maas.aliyuncs.com/api/v1/models/limits`）。实际调用必须使用 WorkspaceId 绑定的 Endpoint，否则将返回鉴权失败 —— 此为文档 4 示例错误，应以 [查询模型限额](../../raw/model-api-reference/model-management/list-quotas.md) 中的地址为准。

## 使用方式

### 1. 查询模型元信息  
调用 `GET /api/v1/models`，支持按 `providers`、`capabilities`、`features`、`context_window` 等多维条件筛选，返回模型 ID、描述、定价、模态支持、上下文长度等关键元数据。推荐在初始化阶段调用，用于动态适配模型能力。

### 2. 查询与设置限流配额  
- 查询：`GET /api/v1/models/limits` 返回账号级（`model_limit`）与业务空间级（`workspace_limit`）配额，含 `request_limit`、`usage_limit`、`async_user_queue_limit` 等字段。  
- 更新：`POST /api/v1/models/limits` 支持 `OVERLAY`（合并覆盖）与 `DELETE`（清空限流）两种操作。需注意：**TPM 设置依赖 QPM 已存在**，若未设 QPM 则无法单独设置 TPM（见 [更新模型限流](../../raw/model-api-reference/model-management/update-model-rate-limits.md) 错误码说明）。

### 3. 管理模型授权  
- 查询：`GET /api/v1/models/permissions` 可获取当前业务空间下已授权（`AUTHORIZED`）或可授权（`AUTHORIZABLE`）的模型列表及其 `inference`/`fine_tune`/`deploy` 权限状态。  
- 更新：`POST /api/v1/models/permissions` 支持逐模型授权（`models` 数组）或一键授权（`access_all_entities=OPEN`）。授权后模型方可被该业务空间调用。

## 限制和注意事项

- **地域隔离**：所有模型管理接口均按地域部署，Endpoint 必须匹配业务空间所在地域（如华北2北京、新加坡等），不可跨地域调用。
- **权限前置**：模型必须先通过 `update-model-permissions` 授权 `inference=true`，才能在业务空间中调用其推理 API；未授权模型在 `list-models` 中仍可见，但调用会返回 403。
- **配额继承关系**：业务空间级限流（`workspace_limit`）不能超过账号级限流（`model_limit`）；若 `model_limit` 为 null，则表示该模型无全局上限。
- **异步任务限制**：部分模型（如 `wan2.6-i2v-flash`）支持 `async_user_queue_limit` 和 `async_user_concurrency_limit`，仅适用于异步任务（`/api/v1/async/tasks`），同步调用不受此约束。
- **缓存行为**：`cache` 特性仅在模型支持且请求中显式启用 `enable_cache=true` 时生效，不改变限流统计逻辑。

## 来源文档

- [查询模型列表](../../raw/model-api-reference/model-management/list-models.md)
- [查询模型限额](../../raw/model-api-reference/model-management/list-quotas.md)
- [查询模型授权](../../raw/model-api-reference/model-management/list-model-permissions.md)
- [更新模型限流](../../raw/model-api-reference/model-management/update-model-rate-limits.md)
- [更新模型授权](../../raw/model-api-reference/model-management/update-model-permissions.md)


