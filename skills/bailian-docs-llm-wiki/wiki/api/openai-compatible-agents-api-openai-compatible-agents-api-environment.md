# openai compatible agents api openai compatible agents api environment

Environment 是百炼 OpenAI 兼容 Agents API 中的托管运行环境资源，用于为 Session 提供容器、依赖包、环境变量、网络策略、初始文件和 Skill。本文汇总 Environment 本体、源文件/环境文件（Files）以及可复用的环境模板（Environment templates）三组接口的路径、参数与约束，便于开发者按「上传文件 → 创建环境 → 等待 ready → 创建 Session」的顺序集成。所有接口均使用 `Authorization: Bearer $DASHSCOPE_API_KEY` 和 `OpenAI-Beta: agents=v1` 请求头，Base URL 由 `$BASE_URL` 指定。

## 资源模型与接口总览

三类资源的对象类型分别为 `agent.environment`、`file` / `agent.environment.file`、`agent.environment.template`，ID 前缀在示例中依次为 `ccarenv_`、`file_`、`envtmpl_`。入口索引见 [Environments](../../raw/application-api-reference/openai-compatible-agents-api/openai-compatible-agents-api-environment.md) 与 [Files](../../raw/_short/openai-compatible-agents-api-file-118d31ecb47de41d.md)。

| 资源 | 操作 | 方法与路径 | 成功码 |
| --- | --- | --- | --- |
| Environment | 创建 | `POST /agents/environments` | 201 |
| Environment | 获取 | `GET /agents/environments/{environment_id}` | 200 |
| Environment | 列出 | `GET /agents/environments` | 200 |
| 源文件 | 上传 | `POST /agents/file`（multipart） | 200 |
| 源文件 | 列出 / 获取 / 删除 | `GET /agents/file`、`GET /agents/file/{file_id}`、`DELETE /agents/file/{file_id}` | 200 |
| 环境文件 | 写入 | `POST /agents/environments/{environment_id}/files` | 201 |
| 环境文件 | 列出 | `GET /agents/environments/{environment_id}/files` | 200 |
| 环境模板 | 创建 / 更新 | `POST /agents/environments/templates`、`POST /agents/environments/templates/{template_id}` | 201 / 200 |
| 环境模板 | 获取 / 列出 / 删除 | `GET .../templates/{template_id}`、`GET .../templates`、`DELETE .../templates/{template_id}` | 200 |

注意：源文件相关路径是单数 `/agents/file`，而环境与环境文件路径是复数 `/agents/environments`。模板更新使用 `POST` 而非 `PATCH`/`PUT`。

## Environment 生命周期与状态

[创建 Environment](../../raw/_short/openai-compatible-agents-api-environment-create-aa976bec02220caa.md) 返回 `201` 仅表示环境已登记并开始**异步准备**，此时 `status` 通常为 `pending`。必须通过 [获取 Environment](../../raw/_short/openai-compatible-agents-api-environment-get-7d76f388391ee29d.md) 轮询到 `ready` 后再创建引用该环境的 Session，否则可能失败。

状态取值：`pending`、`ready`、`connected`、`disconnected`、`suspended`、`expired`、`failed`。

- `ready`：准备完成，可创建 Session。
- `connected`：实例已连接，但**不保证后续每条命令都成功**。

响应中的 `files`、`skills` 只返回安全元数据（路径、字节数、`skill_id`、冻结后的 `version` 等），不返回文件内容或 Skill 包内容；`plugins` 当前恒为 `[]`。

## 关键参数

### environment 配置（创建环境）

请求体顶层为必填的 `environment` 对象，其 `type` 固定为 `openai_hosted`。

| 字段 | 说明与约束 |
| --- | --- |
| `environment_template_id` | 可选，模板须属于当前工作空间 |
| `env` | 变量名匹配 `[A-Za-z_][A-Za-z0-9_]*`，不能为 `PATH`，不能以保留前缀开头；值不含 NUL |
| `packages` | 按 `npm`、`python`、`system` 分组的预装包 |
| `network.access` | `enabled` / `disabled` / `restricted` |
| `network.allowed_domains` | `access=restricted` 时必须非空；只接受主机名，不含协议、端口、通配符 |
| `files[]` | `type=file_id` + `path`（`/workspace/` 内绝对路径）+ `file_id`（来自 `POST /agents/file`） |
| `setup_commands[]` | 顺序执行，`command` 必填，`cwd` 默认 `/workspace` |
| `skills[]` | `type=skill_reference` + `skill_id`，最多 32 项；省略 `version` 时解析 `latest` 并冻结具体版本 |
| `capability_directories` | 必须位于 `/workspace/` 内 |
| `vault_ids` | 最多 10 个，可为 `null` |
| `desktop.enabled` | 当前只接受 `false`，`true` 返回 `400` |

`skill_id` 需先通过 Managed Agents 的 Skill API（创建/列出 Skill）获取。创建支持可选 `Idempotency-Key` 头：同工作空间内相同键 + 相同正文返回已有资源，键相同但正文不同返回 `409`。挂载 `unrestricted` Credential 时，`network.access` 必须为 `restricted` 且 `allowed_domains` 非空合法。

### 分页参数（两套信封，不要混用）

| 接口族 | 请求游标 | 响应信封 | 游标字段 |
| --- | --- | --- | --- |
| Environment / 源文件 / 模板列表 | `after`（传上页 `last_id`） | `object=list` | `first_id`、`last_id`、`has_more` |
| 环境文件列表 | `page`（传上页 `next`） | `object=page` | `next`、`has_more` |

`limit` 默认 20（Environment 列表明确范围 1–100，其余建议 1–100），`order` 为 `asc`/`desc`，默认 `desc`。Environment 列表的 `before` 当前返回 `400`。

> **注意**：[列出 Environment](../../raw/_short/openai-compatible-agents-api-environment-list-2ccb9f3fc3b5aa73.md) 的 `type` 参数虽接受 `openai_hosted` 与 `bailian_hosted`，但当前只校验取值、**不按类型过滤**，不要依赖它区分托管环境。另外 [列出 Environment file](../../raw/_short/openai-compatible-agents-api-environment-file-li-8694c6ba4bb83383.md) 将 `environment_id` 描述为 `env_<ULID>` 格式，而创建/获取/写入接口的示例均为 `ccarenv_xxx`；请以创建回执返回的实际 ID 为准，不要自行拼接前缀。

## 使用方式

### 1. 上传源文件并写入环境

上传与写入是两步操作。[上传 File](../../raw/_short/openai-compatible-agents-api-file-upload-16885d907f7f6977.md) 使用 `multipart/form-data`，只需 `file` 部分，不需要 `purpose`。

```bash
curl -sS -X POST "$BASE_URL/agents/file" \
  -H "Authorization: Bearer $DASHSCOPE_API_KEY" \
  -H "OpenAI-Beta: agents=v1" \
  -F "file=@input.txt;type=text/plain"
```

源文件 `status` 为 `uploaded`（审核中）、`processed`（可用）、`error`（处理失败或未过审）。只有 `processed` 才可靠可写；否则写入环境可能失败（`409 file_not_available`）或等待。随后调用 [写入 Environment file](../../raw/_short/openai-compatible-agents-api-environment-file-cr-f8552f442d3bb910.md)：

```bash
curl -sS -X POST "$BASE_URL/agents/environments/ccarenv_xxx/files" \
  -H "Authorization: Bearer $DASHSCOPE_API_KEY" \
  -H "OpenAI-Beta: agents=v1" \
  -H "Content-Type: application/json" \
  -d '{"type":"file_id","file_id":"file_xxx","path":"/workspace/input/input.txt"}'
```

请求体不接受额外字段，`path` 必须是 `/workspace/` 内的规范绝对文件路径且不含目录穿越。写入成功仅代表落盘，不代表模型已读取；响应也不产生新的源文件 ID，不是 Artifact 发布回执。

> **注意**：OpenAI SDK 的 `client.files.create()` 默认请求 `/files`，仅替换 Base URL 无法用于本接口，必须显式请求 `/agents/file`（否则会收到 `No such File` 或 batch 用途限制类错误）。

### 2. 创建环境并确认就绪

```python
import os
from openai import OpenAI

client = OpenAI(api_key=os.environ["DASHSCOPE_API_KEY"], base_url=os.environ["BASE_URL"])

env = client.beta.agents.environments.create(
    environment={"type": "openai_hosted", "packages": {"python": ["pandas"]}},
)
print(env.id, env.status)          # pending
env = client.beta.agents.environments.retrieve(env.id)   # 轮询至 ready
```

### 3. 复用环境模板

[创建 Environment template](../../raw/_short/openai-compatible-agents-api-environment-templat-39bedd76059fb3da.md) 的请求体可以为空（使用默认配置），字段集合与创建环境基本一致（`name`、`packages`、`env`、`setup_commands`、`network`、`desktop`、`capability_directories`、`skills`、`plugins`、`files`），但不含 `type`、`vault_ids`。创建环境时通过 `environment_template_id` 引用。

[更新 Environment template](../../raw/_short/openai-compatible-agents-api-environment-templat-ff846778733aebd9.md) 采用「省略即保留」语义：只传 `name` 时其他配置不变；显式传 `null` 会重置字段（`name` 清空、`network` 恢复默认、`desktop` 恢复 `enabled=false`、数组字段清空）。

> **注意**：模板的 `network` 默认值为 `enabled`（见创建模板文档），而各模板响应示例展示的是 `access=disabled`——示例反映的是显式传入的配置，不是默认值。此外，模板的获取/列出/更新响应**均不返回 `env` 和 `setup_commands`**，无法通过读接口回读这两项配置，请在客户端自行留存。

## 限制与注意事项

- **路径边界**：初始文件、写入文件、`capability_directories`、文件列表的 `path` 均限定在 `/workspace/` 内；文件列表的 `path` 还必须是已存在的绝对目录。
- **当前被拒绝的能力**：`desktop.enabled=true`、非空 `plugins`、`network.blocked_domains` 一律返回 `400`。历史响应中出现的 `plugins` 字段不代表可以创建。
- **无内容下载**：源文件仅提供元数据接口（`bytes`、Unix 秒 `created_at`、`filename`、`status`），不提供正文下载；环境文件列表同样不返回正文。
- **删除的连带影响**：删除源文件不会删除已写入环境的副本或已发布 Artifact，但再次删除返回 `404`，且引用该源文件的模板在创建环境时会失败并返回 `404 File not found`（见 [删除 Source file](../../raw/_short/openai-compatible-agents-api-file-delete-3188884ce9554c75.md)）。删除模板后再次获取或删除返回 `404`。
- **工作空间隔离**：环境、源文件、模板都必须属于当前工作空间；跨空间或使用非工作空间 Key 会得到 `404` 或 `401 workspace_required` / `user_required`。
- **上传限制**：文件大小受网关与内容审核限制，超限返回 `413`，空文件返回 `400 param=file`。
- **可重试错误**：`503 environment_unavailable` / `template_storage_unavailable`、`504 environment_file_timeout`、`500 server_error` 建议稍后重试；持续失败时提交工单。
- **排障信息**：错误正文形如 `{"error":{"type","code","message","param"}}`，网关错误结构可能不同。请始终保留 HTTP 状态码、响应头 `x-request-id`、相关资源 ID 以及脱敏后的请求正文。

## 来源文档

- [Environments](../../raw/application-api-reference/openai-compatible-agents-api/openai-compatible-agents-api-environment.md) · [官网](https://help.aliyun.com/zh/model-studio/openai-compatible-agents-api-environment)
- [创建 Environment](../../raw/_short/openai-compatible-agents-api-environment-create-aa976bec02220caa.md) · [官网](https://help.aliyun.com/zh/model-studio/openai-compatible-agents-api-environment-create)
- [获取 Environment](../../raw/_short/openai-compatible-agents-api-environment-get-7d76f388391ee29d.md) · [官网](https://help.aliyun.com/zh/model-studio/openai-compatible-agents-api-environment-get)
- [列出 Environment](../../raw/_short/openai-compatible-agents-api-environment-list-2ccb9f3fc3b5aa73.md) · [官网](https://help.aliyun.com/zh/model-studio/openai-compatible-agents-api-environment-list)
- [写入 Environment file](../../raw/_short/openai-compatible-agents-api-environment-file-cr-f8552f442d3bb910.md) · [官网](https://help.aliyun.com/zh/model-studio/openai-compatible-agents-api-environment-file-create)
- [Files](../../raw/_short/openai-compatible-agents-api-file-118d31ecb47de41d.md) · [官网](https://help.aliyun.com/zh/model-studio/openai-compatible-agents-api-file)
- [列出 Environment file](../../raw/_short/openai-compatible-agents-api-environment-file-li-8694c6ba4bb83383.md) · [官网](https://help.aliyun.com/zh/model-studio/openai-compatible-agents-api-environment-file-list)
- [上传 File](../../raw/_short/openai-compatible-agents-api-file-upload-16885d907f7f6977.md) · [官网](https://help.aliyun.com/zh/model-studio/openai-compatible-agents-api-file-upload)
- [列出 Source file](../../raw/_short/openai-compatible-agents-api-file-list-45adbe83c4f7a3a3.md) · [官网](https://help.aliyun.com/zh/model-studio/openai-compatible-agents-api-file-list)
- [获取 Source file](../../raw/_short/openai-compatible-agents-api-file-get-572640a7021f1ca8.md) · [官网](https://help.aliyun.com/zh/model-studio/openai-compatible-agents-api-file-get)
- [删除 Source file](../../raw/_short/openai-compatible-agents-api-file-delete-3188884ce9554c75.md) · [官网](https://help.aliyun.com/zh/model-studio/openai-compatible-agents-api-file-delete)
- [Environment templates](../../raw/_short/openai-compatible-agents-api-environment-templat-e9481447eb2967a1.md) · [官网](https://help.aliyun.com/zh/model-studio/openai-compatible-agents-api-environment-template)
- [获取 Environment template](../../raw/_short/openai-compatible-agents-api-environment-templat-0956f7383f1407d1.md) · [官网](https://help.aliyun.com/zh/model-studio/openai-compatible-agents-api-environment-template-get)
- [列出 Environment template](../../raw/_short/openai-compatible-agents-api-environment-templat-57ac33ca0eb5db9a.md) · [官网](https://help.aliyun.com/zh/model-studio/openai-compatible-agents-api-environment-template-list)
- [更新 Environment template](../../raw/_short/openai-compatible-agents-api-environment-templat-ff846778733aebd9.md) · [官网](https://help.aliyun.com/zh/model-studio/openai-compatible-agents-api-environment-template-update)
- [删除 Environment template](../../raw/_short/openai-compatible-agents-api-environment-templat-da103561e1267a78.md) · [官网](https://help.aliyun.com/zh/model-studio/openai-compatible-agents-api-environment-template-delete)
- [创建 Environment template](../../raw/_short/openai-compatible-agents-api-environment-templat-39bedd76059fb3da.md) · [官网](https://help.aliyun.com/zh/model-studio/openai-compatible-agents-api-environment-template-create)


