# openai compatible agents api openai compatible agents api environment

Environments 是百炼 OpenAI 兼容 Agents API 中用于管理**托管运行环境**的资源族，负责为 Session 提供容器、依赖包、网络策略、初始文件和 Skill。本文汇总环境（Environment）、环境模板（Environment template）以及文件（源文件 / 环境文件）三类资源的接口、关键参数、调用方式与当前限制，供集成开发时快速查阅。所有接口均在工作空间维度隔离，需携带 `Authorization: Bearer $DASHSCOPE_API_KEY` 与 `OpenAI-Beta: agents=v1`。

## 资源与接口总览

资源关系：**源文件（`/agents/file`）→ 环境文件（写入环境）→ 环境（Environment）→ Session**；环境模板是可复用的环境配置，创建环境时通过 `environment_template_id` 引用。入口见 [Environments](../../raw/application-api-reference/openai-compatible-agents-api/openai-compatible-agents-api-environment.md)、[Files](../../raw/_short/openai-compatible-agents-api-file-118d31ecb47de41d.md) 与 [Environment templates](../../raw/_short/openai-compatible-agents-api-environment-templat-e9481447eb2967a1.md)。

| 资源 | 方法与路径 | 成功码 | 说明 |
| --- | --- | --- | --- |
| 环境 | `POST /agents/environments` | 201 | 登记环境并异步准备 |
| 环境 | `GET /agents/environments/{environment_id}` | 200 | 查询状态与安全元数据 |
| 环境 | `GET /agents/environments` | 200 | 分页列出 |
| 模板 | `POST /agents/environments/templates` | 201 | 请求体可为空（默认配置） |
| 模板 | `GET /agents/environments/templates/{template_id}` | 200 | 完整配置 |
| 模板 | `GET /agents/environments/templates` | 200 | 分页列出 |
| 模板 | `POST /agents/environments/templates/{template_id}` | 200 | 更新（注意是 POST，不是 PATCH） |
| 模板 | `DELETE /agents/environments/templates/{template_id}` | 200 | 删除信封 |
| 源文件 | `POST /agents/file` | 200 | `multipart/form-data` 上传 |
| 源文件 | `GET /agents/file`、`GET /agents/file/{file_id}` | 200 | 列表 / 元数据 |
| 源文件 | `DELETE /agents/file/{file_id}` | 200 | 删除信封 |
| 环境文件 | `POST /agents/environments/{environment_id}/files` | 201 | 将源文件写入 `/workspace/` |
| 环境文件 | `GET /agents/environments/{environment_id}/files` | 200 | 目录分页，不返回正文 |

对象类型标识：`agent.environment`、`agent.environment.template`、`agent.environment.file`、`file`；删除结果分别为 `agent.environment.template.deleted`、`file.deleted`。

> **注意**：环境类型当前固定为 `openai_hosted`。[列出 Environment](../../raw/_short/openai-compatible-agents-api-environment-list-2ccb9f3fc3b5aa73.md) 的 `type` 查询参数虽接受 `openai_hosted` / `bailian_hosted`，但**只校验取值、不做过滤**，不要依赖它区分托管环境类型。

## 关键参数

### 创建 Environment

详见 [创建 Environment](../../raw/_short/openai-compatible-agents-api-environment-create-aa976bec02220caa.md)。请求体顶层只有 `environment`（必填）与 `environment_template_id`（可选，模板须属于当前工作空间）。

| `environment` 字段 | 类型 | 约束 |
| --- | --- | --- |
| `type` | string | 必填，固定 `openai_hosted` |
| `env` | object | 变量名匹配 `[A-Za-z_][A-Za-z0-9_]*`，不得为 `PATH` 或以保留前缀开头；值不含 NUL |
| `packages` | object | 按 `npm` / `python` / `system` 分组 |
| `network.access` | string | `enabled` / `disabled` / `restricted` |
| `network.allowed_domains` | array\<string\> | `restricted` 时必须非空；仅主机名，不含协议、端口、通配符 |
| `files[]` | array | `type=file_id`、`path`（`/workspace/` 内绝对路径）、`file_id` |
| `setup_commands[]` | array | 顺序执行；`command` 必填，`cwd` 默认 `/workspace` |
| `skills[]` | array | `type=skill_reference`、`skill_id`、可选 `version`；最多 32 项 |
| `capability_directories` | array | 必须位于 `/workspace/` 内 |
| `vault_ids` | array\<string\> / null | 最多 10 个 |
| `desktop.enabled` | boolean | 当前只接受 `false` |
| `plugins` | array | 非空即拒绝 |

其他要点：

- 支持可选 `Idempotency-Key` Header：同工作空间内相同键 + 相同正文返回已有资源；键相同但正文不同返回 `409`。
- `skills[].version` 省略时解析 `latest` 并**冻结**为具体版本，响应中返回冻结后的版本。
- 挂载 `unrestricted` Credential 时，`network.access` 必须为 `restricted` 且 `allowed_domains` 非空合法。
- `skill_id` 需先通过 Managed Agents 的 Skill API（创建 / 列出 Skill）获取。

### 环境状态

`status` 取值：`pending`、`ready`、`connected`、`disconnected`、`suspended`、`expired`、`failed`。

- `201` 只代表登记成功，环境仍在异步准备；**准备完成前创建引用该环境的 Session 可能失败**。
- `ready` 表示可以创建 Session；`connected` 表示实例已连接，但不保证后续每条命令都成功。
- 使用前先 `GET /agents/environments/{environment_id}` 轮询确认 `ready`，参见 [获取 Environment](../../raw/_short/openai-compatible-agents-api-environment-get-7d76f388391ee29d.md)。路径参数必须是环境 ID，不是 Session ID、模板 ID 或 sandbox ID。

### 环境模板

模板字段与环境配置基本一致（`name`、`packages`、`env`、`setup_commands`、`network`、`desktop`、`capability_directories`、`skills`、`plugins`、`files`），默认值：`packages` 三组为空数组、`network.access=enabled`、`capability_directories=[]`。

- **模板响应不返回 `env` 和 `setup_commands`**，无法通过读取接口回读这两项，需自行保存。
- 更新语义：省略字段保持原值；显式 `null` 重置（`name` 清空、`network` 恢复默认、`desktop` 恢复 `enabled=false`、数组清空）。见 [更新 Environment template](../../raw/_short/openai-compatible-agents-api-environment-templat-ff846778733aebd9.md)。
- `network.blocked_domains` 不被接受；`desktop.enabled=true`、非空 `plugins` 均返回 `400`。

> **注意**：`setup_commands[].command` 在 [创建 Environment template](../../raw/_short/openai-compatible-agents-api-environment-templat-39bedd76059fb3da.md) 中标注为「可选」，而创建 Environment 中标注为「必填」。以必填为准，始终显式传入 `command`。

### 文件相关参数

- 上传：`POST /agents/file`，表单字段仅 `file`（二进制），**不需要 `purpose`**，服务端固定按 Agent API 来源保存。
- 源文件 `status`：`uploaded`（审核中）、`processed`（可用）、`error`（处理失败或未过审）。只有 `processed` 才可靠可写。
- 写入环境：`type=file_id` + `file_id` + `path`，`path` 必须是 `/workspace/` 内的规范绝对文件路径，禁止目录穿越，请求体不接受额外字段。
- 列出环境文件：`path`（`/workspace/` 内已存在的绝对目录）、`limit`、`page`。

> **注意**：分页协议不统一。环境 / 模板 / 源文件列表使用 `limit` + `order` + `after`（取上一页 `last_id`），响应 `object=list`，含 `first_id` / `last_id` / `has_more`；而 [列出 Environment file](../../raw/_short/openai-compatible-agents-api-environment-file-li-8694c6ba4bb83383.md) 使用请求参数 `page`、响应游标 `next`，响应 `object=page`。两者不可混用。此外环境列表传 `before` 直接返回 `400`。

> **注意**：环境 ID 前缀在文档中不一致——环境创建 / 获取 / 列出示例为 `ccarenv_xxx`，而列出环境文件的路径参数说明写为 `env_<ULID>`。请以创建接口实际返回的 `id` 为准，不要按前缀做校验或拼接。

## 使用方式

### 1. 上传源文件并等待可用

```bash
curl -sS -X POST "$BASE_URL/agents/file" \
  -H "Authorization: Bearer $DASHSCOPE_API_KEY" \
  -H "OpenAI-Beta: agents=v1" \
  -F "file=@input.txt;type=text/plain"
```

返回 `{"id":"file_xxx","object":"file","status":"uploaded",...}`，轮询 `GET /agents/file/{file_id}` 直到 `status=processed`。

> **注意**：OpenAI SDK 的 `client.files.create()` 默认请求 `/files`，仅替换 Base URL **无法**用于本接口，必须按 [上传 File](../../raw/_short/openai-compatible-agents-api-file-upload-16885d907f7f6977.md) 的示例直接请求 `/agents/file`；否则可能出现 `No such File` 或 batch 用途限制错误。源文件的列表 / 获取 / 删除同样建议用 `requests` 直连。

### 2. 创建环境并等待 ready

```python
import os
from openai import OpenAI

client = OpenAI(
    api_key=os.environ["DASHSCOPE_API_KEY"],
    base_url=os.environ["BASE_URL"],
)

env = client.beta.agents.environments.create(
    environment={
        "type": "openai_hosted",
        "packages": {"python": ["pandas"]},
        "network": {"access": "restricted", "allowed_domains": ["example.com"]},
        "files": [{"type": "file_id", "file_id": "file_xxx", "path": "/workspace/input/input.txt"}],
        "setup_commands": [{"command": "pip list", "cwd": "/workspace"}],
    },
)
print(env.id, env.status)  # pending
```

随后调用 `client.beta.agents.environments.retrieve(env.id)` 确认 `status == "ready"` 再创建 Session。

### 3. 运行期追加文件并核对落盘

```python
f = client.beta.agents.environments.files.create(
    "ccarenv_xxx", type="file_id", file_id="file_xxx",
    path="/workspace/input/input.txt",
)
page = client.beta.agents.environments.files.list("ccarenv_xxx", path="/workspace/input/", limit=20)
for item in page.data:
    print(item.path, item.size_bytes)
```

写入返回 `201` 仅表示**文件已落盘**，不表示模型已读取；列出环境文件只返回元数据，不返回文件正文。

### 4. 复用模板

```bash
curl -sS -X POST "$BASE_URL/agents/environments/templates" \
  -H "Authorization: Bearer $DASHSCOPE_API_KEY" \
  -H "OpenAI-Beta: agents=v1" -H "Content-Type: application/json" \
  -d '{"name":"example-template","network":{"access":"disabled"},
       "capability_directories":["/workspace/skills"]}'
```

得到 `envtmpl_xxx` 后，在创建环境时传 `environment_template_id` 复用配置。

### 5. 分页遍历环境

```python
page = client.beta.agents.environments.list(limit=20, order="desc")
while True:
    for e in page.data:
        print(e.id, e.status)
    if not page.has_more:
        break
    page = page.get_next_page()
```

## 限制与注意事项

**当前不支持 / 会被拒绝**

- `desktop.enabled=true` → `400`；非空 `plugins` → `400`（环境创建直接拒绝，模板创建 / 更新返回 `400`）。
- `network.blocked_domains` 不被接受。
- 环境列表的 `before` 参数 → `400`。
- 环境响应中的 `plugins` 恒为 `[]`；历史记录里出现的插件字段**不代表可以创建**。

**配额与取值范围**

- `skills` 最多 32 项；`vault_ids` 最多 10 个。
- 列表 `limit` 默认 20，环境列表明确范围 1–100，源文件 / 模板列表建议 `1..100`。
- 所有路径（`files[].path`、`capability_directories`、环境文件 `path`）必须在 `/workspace/` 内。
- 上传大小受网关与内容审核限制，超限返回 `413`。

**生命周期与副作用**

- 删除源文件**不会**删除已写入环境的副本，也不会删除已发布的 Artifact；但引用该源文件的环境模板在创建环境时会失败并返回 `404 File not found`。重复删除源文件返回 `404`。
- 删除模板后再次获取或删除返回 `404`。
- 源文件游标不存在、已删除或跨工作空间时，列表返回 `404`。
- 不提供源文件内容下载接口；环境文件接口也不返回正文。
- 环境写入响应中没有新的源文件 ID，也不是 Artifact 发布回执。

**排障**

- 错误正文形如 `{"error":{"type","code","message","param"}}`，网关错误可能使用不同结构。
- 保留 HTTP 状态码、响应头 `x-request-id` 和脱敏后的请求正文 / 资源 ID 后再提交工单。
- 常见错误：`400 invalid_request_error`（参数不合法）、`401 invalid_api_key` / `workspace_required` / `user_required`（须用当前工作空间的 API Key）、`404 not_found_error`（资源不存在或不可见）、`409 conflict_error`（幂等键冲突）、`409 file_not_available`（源文件未过审）、`503 environment_unavailable` / `template_storage_unavailable`、`504 environment_file_timeout`（均可稍后重试）。

## 来源文档

- [Environments](../../raw/application-api-reference/openai-compatible-agents-api/openai-compatible-agents-api-environment.md) · [官网](https://help.aliyun.com/zh/model-studio/openai-compatible-agents-api-environment)
- [创建 Environment](../../raw/_short/openai-compatible-agents-api-environment-create-aa976bec02220caa.md) · [官网](https://help.aliyun.com/zh/model-studio/openai-compatible-agents-api-environment-create)
- [列出 Environment](../../raw/_short/openai-compatible-agents-api-environment-list-2ccb9f3fc3b5aa73.md) · [官网](https://help.aliyun.com/zh/model-studio/openai-compatible-agents-api-environment-list)
- [获取 Environment](../../raw/_short/openai-compatible-agents-api-environment-get-7d76f388391ee29d.md) · [官网](https://help.aliyun.com/zh/model-studio/openai-compatible-agents-api-environment-get)
- [写入 Environment file](../../raw/_short/openai-compatible-agents-api-environment-file-cr-f8552f442d3bb910.md) · [官网](https://help.aliyun.com/zh/model-studio/openai-compatible-agents-api-environment-file-create)
- [列出 Environment file](../../raw/_short/openai-compatible-agents-api-environment-file-li-8694c6ba4bb83383.md) · [官网](https://help.aliyun.com/zh/model-studio/openai-compatible-agents-api-environment-file-list)
- [上传 File](../../raw/_short/openai-compatible-agents-api-file-upload-16885d907f7f6977.md) · [官网](https://help.aliyun.com/zh/model-studio/openai-compatible-agents-api-file-upload)
- [列出 Source file](../../raw/_short/openai-compatible-agents-api-file-list-45adbe83c4f7a3a3.md) · [官网](https://help.aliyun.com/zh/model-studio/openai-compatible-agents-api-file-list)
- [获取 Source file](../../raw/_short/openai-compatible-agents-api-file-get-572640a7021f1ca8.md) · [官网](https://help.aliyun.com/zh/model-studio/openai-compatible-agents-api-file-get)
- [删除 Source file](../../raw/_short/openai-compatible-agents-api-file-delete-3188884ce9554c75.md) · [官网](https://help.aliyun.com/zh/model-studio/openai-compatible-agents-api-file-delete)
- [Environment templates](../../raw/_short/openai-compatible-agents-api-environment-templat-e9481447eb2967a1.md) · [官网](https://help.aliyun.com/zh/model-studio/openai-compatible-agents-api-environment-template)
- [Files](../../raw/_short/openai-compatible-agents-api-file-118d31ecb47de41d.md) · [官网](https://help.aliyun.com/zh/model-studio/openai-compatible-agents-api-file)
- [创建 Environment template](../../raw/_short/openai-compatible-agents-api-environment-templat-39bedd76059fb3da.md) · [官网](https://help.aliyun.com/zh/model-studio/openai-compatible-agents-api-environment-template-create)
- [获取 Environment template](../../raw/_short/openai-compatible-agents-api-environment-templat-0956f7383f1407d1.md) · [官网](https://help.aliyun.com/zh/model-studio/openai-compatible-agents-api-environment-template-get)
- [列出 Environment template](../../raw/_short/openai-compatible-agents-api-environment-templat-57ac33ca0eb5db9a.md) · [官网](https://help.aliyun.com/zh/model-studio/openai-compatible-agents-api-environment-template-list)
- [更新 Environment template](../../raw/_short/openai-compatible-agents-api-environment-templat-ff846778733aebd9.md) · [官网](https://help.aliyun.com/zh/model-studio/openai-compatible-agents-api-environment-template-update)
- [删除 Environment template](../../raw/_short/openai-compatible-agents-api-environment-templat-da103561e1267a78.md) · [官网](https://help.aliyun.com/zh/model-studio/openai-compatible-agents-api-environment-template-delete)


