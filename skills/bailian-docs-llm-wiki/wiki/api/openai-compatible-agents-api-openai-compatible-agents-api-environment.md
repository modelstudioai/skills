# openai compatible agents api openai compatible agents api environment

Environments 是百炼 OpenAI 兼容 Agents API 中的托管运行环境资源，用于为 Session 提供容器、依赖包、网络策略、初始文件和 Skill。本文汇总环境的创建/查询/分页接口、源文件与环境文件的两步写入流程，以及可复用的环境模板管理，面向需要直接调用 HTTP 或 OpenAI SDK 的开发者。所有接口均需携带 `Authorization: Bearer $DASHSCOPE_API_KEY` 和 `OpenAI-Beta: agents=v1` 请求头。

## 功能总览

[Environments](../../raw/application-api-reference/openai-compatible-agents-api/openai-compatible-agents-api-environment.md) 下包含三组能力：

| 分组 | 说明 |
| --- | --- |
| Environment | 创建、获取、列出托管运行环境 |
| Files | 上传/管理源文件（`/agents/file`），并将源文件写入环境（`/agents/environments/{id}/files`） |
| Environment templates | 创建、获取、列出、更新、删除可复用配置模板 |

### 接口一览

| 方法与路径 | 用途 | 成功状态码 |
| --- | --- | --- |
| `POST /agents/environments` | 创建环境（异步准备） | 201 |
| `GET /agents/environments/{environment_id}` | 查询状态与已安装资产元数据 | 200 |
| `GET /agents/environments` | 分页列出环境 | 200 |
| `POST /agents/file` | multipart 上传源文件 | 200 |
| `GET /agents/file` / `GET /agents/file/{file_id}` | 列出 / 获取源文件元数据 | 200 |
| `DELETE /agents/file/{file_id}` | 删除源文件 | 200 |
| `POST /agents/environments/{environment_id}/files` | 将源文件写入环境路径 | 201 |
| `GET /agents/environments/{environment_id}/files` | 列出环境内实时文件 | 200 |
| `POST /agents/environments/templates` | 创建模板（请求体可为空） | 201 |
| `GET /agents/environments/templates[/{template_id}]` | 列出 / 获取模板 | 200 |
| `POST /agents/environments/templates/{template_id}` | 更新模板（省略字段保持原值） | 200 |
| `DELETE /agents/environments/templates/{template_id}` | 删除模板 | 200 |

## 关键参数

### 创建 Environment

详见 [创建 Environment](../../raw/_short/openai-compatible-agents-api-environment-create-aa976bec02220caa.md)。请求体只有一个必填对象 `environment`：

| 字段 | 类型 | 说明 |
| --- | --- | --- |
| `type` | string，必填 | 固定 `openai_hosted` |
| `environment_template_id` | string | 引用当前工作空间的模板 |
| `env` | object | 变量名匹配 `[A-Za-z_][A-Za-z0-9_]*`，不能为 `PATH` 或以保留前缀开头；值不含 NUL |
| `packages` | object | 按 `npm` / `python` / `system` 分组的预装包 |
| `network.access` | string | `enabled` / `disabled` / `restricted` |
| `network.allowed_domains` | array\<string\> | `restricted` 时必须非空；只接受主机名，不含协议、端口、通配符 |
| `files[]` | array | `type=file_id` + `path`（`/workspace/` 内绝对路径）+ `file_id` |
| `setup_commands[]` | array | `command` 必填，`cwd` 默认 `/workspace`，按顺序执行 |
| `skills[]` | array | `type=skill_reference` + `skill_id`，`version` 省略时解析 `latest` 并冻结；最多 32 项 |
| `capability_directories` | array\<string\> | 必须位于 `/workspace/` 内 |
| `vault_ids` | array\<string\> / null | 挂载 Vault，最多 10 个 |
| `desktop.enabled` | boolean | 当前仅接受 `false` |

支持可选 `Idempotency-Key` Header：同键同正文返回已有资源，同键不同正文返回 `409`。

### 环境状态机

`status` 取值：`pending`、`ready`、`connected`、`disconnected`、`suspended`、`expired`、`failed`。

- `ready`：准备完成，可以创建引用该环境的 Session。
- `connected`：实例已连接，但不保证后续每条命令都成功。

> **注意**：创建返回 `201` 只代表环境已登记并开始异步准备，此时 `status` 通常为 `pending`，直接创建 Session 可能失败。使用前务必通过 [获取 Environment](../../raw/_short/openai-compatible-agents-api-environment-get-7d76f388391ee29d.md) 轮询确认 `ready`。

### 列表与分页差异

| 集合 | 游标参数 | 响应信封 | 备注 |
| --- | --- | --- | --- |
| 环境 / 源文件 / 模板 | `after`（传上页 `last_id`）、`limit`（默认 20，1–100）、`order`（默认 `desc`） | `object=list`，含 `first_id`、`last_id`、`has_more` | 环境的 `before` 当前返回 `400` |
| 环境文件 | `page`（传上页 `next`）、`path`、`limit` | `object=page`，含 `next`、`has_more` | 见 [列出 Environment file](../../raw/_short/openai-compatible-agents-api-environment-file-li-8694c6ba4bb83383.md) |

> **注意**：列出环境接口的 `type` 参数虽然接受 `openai_hosted` 和 `bailian_hosted`，但当前只校验取值、**不按类型过滤**，不要依赖它区分托管环境。另外环境文件列表文档中把 `environment_id` 描述为 `env_<ULID>` 格式，而其余接口示例统一使用 `ccarenv_xxx`，请以创建回执返回的实际 ID 为准。

## 使用方式

### 1. 创建环境并等待就绪

```bash
curl -sS -X POST "$BASE_URL/agents/environments" \
  -H "Authorization: Bearer $DASHSCOPE_API_KEY" \
  -H "OpenAI-Beta: agents=v1" \
  -H "Content-Type: application/json" \
  -d '{"environment": {"type": "openai_hosted", "packages": {"python": ["pandas"]}}}'
```

```python
from openai import OpenAI
client = OpenAI(api_key=os.environ["DASHSCOPE_API_KEY"], base_url=os.environ["BASE_URL"])

env = client.beta.agents.environments.create(
    environment={"type": "openai_hosted", "packages": {"python": ["pandas"]}},
)
while client.beta.agents.environments.retrieve(env.id).status != "ready":
    time.sleep(2)
```

### 2. 上传源文件 → 写入环境（两步）

[上传 File](../../raw/_short/openai-compatible-agents-api-file-upload-16885d907f7f6977.md) 使用 `multipart/form-data`，只需 `file` 部分，不需要 `purpose`：

```bash
curl -sS -X POST "$BASE_URL/agents/file" \
  -H "Authorization: Bearer $DASHSCOPE_API_KEY" -H "OpenAI-Beta: agents=v1" \
  -F "file=@input.txt;type=text/plain"
```

拿到 `file_id` 后再写入环境（[写入 Environment file](../../raw/_short/openai-compatible-agents-api-environment-file-cr-f8552f442d3bb910.md)）：

```bash
curl -sS -X POST "$BASE_URL/agents/environments/ccarenv_xxx/files" \
  -H "Authorization: Bearer $DASHSCOPE_API_KEY" -H "OpenAI-Beta: agents=v1" \
  -H "Content-Type: application/json" \
  -d '{"type":"file_id","file_id":"file_xxx","path":"/workspace/input/input.txt"}'
```

源文件 `status`：`uploaded`（审核中）、`processed`（可用）、`error`（处理失败或未过审）。只有 `processed` 才能可靠写入；否则可能返回 `409 file_not_available`。

> **注意**：OpenAI SDK 的 `client.files.create()` 默认请求 `/files`，替换 Base URL 后**不能直接使用**，必须按上例请求 `/agents/file`，否则可能收到 `No such File` 或 batch 用途限制错误。

### 3. 使用环境模板复用配置

[创建 Environment template](../../raw/_short/openai-compatible-agents-api-environment-templat-39bedd76059fb3da.md) 的请求体字段与创建环境基本一致（`name`、`packages`、`env`、`setup_commands`、`network`、`desktop`、`capability_directories`、`skills`、`plugins`、`files`），请求体可为空以创建默认模板；随后在创建环境时传 `environment_template_id`。

更新模板使用 `POST /agents/environments/templates/{template_id}`：省略字段保持原值；显式 `null` 会重置字段（`name` 清空、`network` 恢复默认、`desktop` 恢复 `enabled=false`、数组清空）。

> **注意**：模板的创建/获取/更新响应**不返回 `env` 和 `setup_commands`**，无法通过读取模板核对这两项配置，请在客户端自行记录。此外模板默认 `network.access=enabled`，而获取/列表示例中展示的是 `disabled`，实际取值取决于创建时的配置。

## 限制和注意事项

- **桌面与插件**：`desktop.enabled=true` 和非空 `plugins` 一律返回 `400`；托管环境的 `plugins` 始终返回 `[]`，历史记录中出现插件字段不代表可以创建。
- **网络与凭据**：挂载 `unrestricted` Credential 时，`network.access` 必须为 `restricted` 且 `allowed_domains` 非空合法；`network` 不接受 `blocked_domains`。
- **路径约束**：初始文件、环境文件、`capability_directories` 必须位于 `/workspace/` 内，且为规范绝对路径，不允许目录穿越。
- **Skill 来源**：`skill_id` 需先通过 Skill API（创建 Skill / 列出 Skill）获取，最多 32 项。
- **删除的连带影响**：删除源文件不会删除已写入环境的副本或已发布 Artifact，但若模板引用了该文件，从该模板创建环境会失败并返回 `404 File not found`（见 [删除 Source file](../../raw/_short/openai-compatible-agents-api-file-delete-3188884ce9554c75.md)）。模板删除后再次获取或删除返回 `404`。
- **无内容下载**：源文件与环境文件接口只返回元数据（`bytes` / `size_bytes`、路径等），不提供文件正文下载；写入成功仅代表落盘，不代表模型已读取。
- **工作空间隔离**：模板、源文件、环境均限定当前工作空间；列表接口缺少工作空间上下文时返回 `401 workspace_required` / `user_required`。
- **错误排查**：错误正文形如 `{"error":{"type","code","message","param"}}`，网关错误结构可能不同。常见服务端错误包括 `503 environment_unavailable` / `template_storage_unavailable`、`504 environment_file_timeout`，可重试；持续失败时提交工单并附 HTTP 状态、`x-request-id` 与脱敏请求正文。

## 来源文档

- [Environments](../../raw/application-api-reference/openai-compatible-agents-api/openai-compatible-agents-api-environment.md) · [官网](https://help.aliyun.com/zh/model-studio/openai-compatible-agents-api-environment)
- [创建 Environment](../../raw/_short/openai-compatible-agents-api-environment-create-aa976bec02220caa.md) · [官网](https://help.aliyun.com/zh/model-studio/openai-compatible-agents-api-environment-create)
- [获取 Environment](../../raw/_short/openai-compatible-agents-api-environment-get-7d76f388391ee29d.md) · [官网](https://help.aliyun.com/zh/model-studio/openai-compatible-agents-api-environment-get)
- [列出 Environment](../../raw/_short/openai-compatible-agents-api-environment-list-2ccb9f3fc3b5aa73.md) · [官网](https://help.aliyun.com/zh/model-studio/openai-compatible-agents-api-environment-list)
- [Files](../../raw/_short/openai-compatible-agents-api-file-118d31ecb47de41d.md) · [官网](https://help.aliyun.com/zh/model-studio/openai-compatible-agents-api-file)
- [写入 Environment file](../../raw/_short/openai-compatible-agents-api-environment-file-cr-f8552f442d3bb910.md) · [官网](https://help.aliyun.com/zh/model-studio/openai-compatible-agents-api-environment-file-create)
- [列出 Environment file](../../raw/_short/openai-compatible-agents-api-environment-file-li-8694c6ba4bb83383.md) · [官网](https://help.aliyun.com/zh/model-studio/openai-compatible-agents-api-environment-file-list)
- [上传 File](../../raw/_short/openai-compatible-agents-api-file-upload-16885d907f7f6977.md) · [官网](https://help.aliyun.com/zh/model-studio/openai-compatible-agents-api-file-upload)
- [列出 Source file](../../raw/_short/openai-compatible-agents-api-file-list-45adbe83c4f7a3a3.md) · [官网](https://help.aliyun.com/zh/model-studio/openai-compatible-agents-api-file-list)
- [Environment templates](../../raw/_short/openai-compatible-agents-api-environment-templat-e9481447eb2967a1.md) · [官网](https://help.aliyun.com/zh/model-studio/openai-compatible-agents-api-environment-template)
- [获取 Environment template](../../raw/_short/openai-compatible-agents-api-environment-templat-0956f7383f1407d1.md) · [官网](https://help.aliyun.com/zh/model-studio/openai-compatible-agents-api-environment-template-get)
- [列出 Environment template](../../raw/_short/openai-compatible-agents-api-environment-templat-57ac33ca0eb5db9a.md) · [官网](https://help.aliyun.com/zh/model-studio/openai-compatible-agents-api-environment-template-list)
- [更新 Environment template](../../raw/_short/openai-compatible-agents-api-environment-templat-ff846778733aebd9.md) · [官网](https://help.aliyun.com/zh/model-studio/openai-compatible-agents-api-environment-template-update)
- [删除 Environment template](../../raw/_short/openai-compatible-agents-api-environment-templat-da103561e1267a78.md) · [官网](https://help.aliyun.com/zh/model-studio/openai-compatible-agents-api-environment-template-delete)
- [获取 Source file](../../raw/_short/openai-compatible-agents-api-file-get-572640a7021f1ca8.md) · [官网](https://help.aliyun.com/zh/model-studio/openai-compatible-agents-api-file-get)
- [删除 Source file](../../raw/_short/openai-compatible-agents-api-file-delete-3188884ce9554c75.md) · [官网](https://help.aliyun.com/zh/model-studio/openai-compatible-agents-api-file-delete)
- [创建 Environment template](../../raw/_short/openai-compatible-agents-api-environment-templat-39bedd76059fb3da.md) · [官网](https://help.aliyun.com/zh/model-studio/openai-compatible-agents-api-environment-template-create)


