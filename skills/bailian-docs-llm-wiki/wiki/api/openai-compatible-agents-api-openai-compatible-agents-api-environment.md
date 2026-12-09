# openai compatible agents api openai compatible agents api environment

百炼 OpenAI 兼容 Agents API 的 Environment（托管运行环境）模块，用于创建和管理 Agent 执行所需的容器环境、预装依赖、网络策略、初始文件和 Skill。该模块包含三组资源：Environment（运行环境实例）、Environment Template（可复用的环境配置模板）和 File（源文件与环境内文件）。所有接口通过 `OpenAI-Beta: agents=v1` Header 标识 Beta 版本，使用 DashScope API Key 鉴权。

---

## 资源概览与生命周期

### Environment（运行环境）

环境是 Agent Session 的运行载体，支持**创建、获取、列出**三种操作，**不提供更新或删除接口**。详见 [Environments](../../raw/application-api-reference/openai-compatible-agents-api/openai-compatible-agents-api-environment.md)。

| 操作 | 方法 | 路径 |
|------|------|------|
| 创建 | POST | `/agents/environments` |
| 获取 | GET | `/agents/environments/{environment_id}` |
| 列出 | GET | `/agents/environments` |

环境状态流转：`pending` → `ready` → `connected` / `disconnected` / `suspended` / `expired` / `failed`。

> **注意**：创建返回 `201` 仅表示环境已登记并开始异步准备，**不代表环境已就绪**。必须轮询获取接口确认 `status=ready` 后，才能创建引用该环境的 Session。参见 [创建 Environment](../../raw/_short/openai-compatible-agents-api-environment-create-aa976bec02220caa.md) 和 [获取 Environment](../../raw/_short/openai-compatible-agents-api-environment-get-7d76f388391ee29d.md)。

### Environment Template（环境模板）

模板保存可复用的环境配置，支持完整的 CRUD 操作。创建环境时通过 `environment_template_id` 引用模板，引用时会冻结所选版本。详见 [Environment templates](../../raw/_short/openai-compatible-agents-api-environment-templat-e9481447eb2967a1.md)。

| 操作 | 方法 | 路径 |
|------|------|------|
| 创建 | POST | `/agents/environments/templates` |
| 获取 | GET | `/agents/environments/templates/{template_id}` |
| 列出 | GET | `/agents/environments/templates` |
| 更新 | POST | `/agents/environments/templates/{template_id}` |
| 删除 | DELETE | `/agents/environments/templates/{template_id}` |

> **注意**：模板更新使用 **POST**（非 PATCH/PUT），省略字段保持原值，显式传 `null` 会重置对应字段为默认值。模板响应**不返回** `env` 和 `setup_commands` 字段。参见 [更新 Environment template](../../raw/_short/openai-compatible-agents-api-environment-templat-ff846778733aebd9.md)。

### File（文件管理）

文件分为两层：**源文件**（工作空间级）和**环境文件**（环境内落盘副本）。上传源文件后需额外调用写入接口将文件放入环境。详见 [Files](../../raw/_short/openai-compatible-agents-api-file-118d31ecb47de41d.md)。

| 操作 | 方法 | 路径 |
|------|------|------|
| 上传源文件 | POST | `/agents/file`（multipart/form-data） |
| 列出源文件 | GET | `/agents/file` |
| 获取源文件元数据 | GET | `/agents/file/{file_id}` |
| 删除源文件 | DELETE | `/agents/file/{file_id}` |
| 写入环境文件 | POST | `/agents/environments/{environment_id}/files` |
| 列出环境文件 | GET | `/agents/environments/{environment_id}/files` |

---

## 关键参数

### 创建环境请求体

```json
{
  "environment": {
    "type": "openai_hosted",
    "environment_template_id": "envtmpl_xxx",
    "packages": {
      "python": ["pandas"],
      "npm": [],
      "system": []
    },
    "env": {"MY_VAR": "value"},
    "network": {
      "access": "restricted",
      "allowed_domains": ["example.com"]
    },
    "files": [
      {"type": "file_id", "file_id": "file_xxx", "path": "/workspace/data/input.csv"}
    ],
    "skills": [
      {"type": "skill_reference", "skill_id": "skill_xxx", "version": "1.0"}
    ],
    "setup_commands": [
      {"command": "pip install -r requirements.txt", "cwd": "/workspace"}
    ],
    "capability_directories": ["/workspace/skills"],
    "vault_ids": ["vault_xxx"],
    "desktop": {"enabled": false}
  }
}
```

核心约束：

- **`type`**：固定 `openai_hosted`
- **`env`**：变量名匹配 `[A-Za-z_][A-Za-z0-9_]*`，禁止 `PATH` 和保留前缀，值不含 NUL
- **`network.access`**：`enabled`（默认）/ `disabled` / `restricted`；`restricted` 时 `allowed_domains` 必须非空，只接受主机名（无协议、端口、通配符）
- **`files[].path`**：必须在 `/workspace/` 内的绝对路径
- **`skills`**：最多 32 项；省略 `version` 时解析 `latest` 并冻结具体版本
- **`vault_ids`**：最多 10 个；挂载 `unrestricted` Credential 时要求 `network.access=restricted`
- **`desktop.enabled=true`**：当前返回 `400`，不可用
- **`plugins`**：非空时当前拒绝

### 幂等性

创建环境支持可选 `Idempotency-Key` Header。同一工作空间内相同键+相同请求正文返回已有资源；键相同但正文不同返回 `409`。

### 分页参数

环境和模板列表使用统一分页模式：

| 参数 | 说明 |
|------|------|
| `limit` | 每页数量，默认 20，范围 1–100 |
| `order` | `asc` / `desc`，默认 `desc` |
| `after` | 上一页 `last_id`，结果不含游标项 |

> **注意**：环境列表的 `before` 参数当前返回 `400`，不可使用。`type` 查询参数当前只校验取值不按类型过滤，不要依赖它区分托管环境。环境文件列表的分页参数名为 `page`（非 `after`），响应游标字段为 `next`（非 `last_id`），与其他列表接口不同。参见 [列出 Environment file](../../raw/_short/openai-compatible-agents-api-environment-file-li-8694c6ba4bb83383.md)。

---

## 使用方式

### 典型流程：创建带文件的环境

```bash
# 1. 上传源文件
curl -sS -X POST "$BASE_URL/agents/file" \
  -H "Authorization: Bearer $DASHSCOPE_API_KEY" \
  -H "OpenAI-Beta: agents=v1" \
  -F "file=@input.txt;type=text/plain"
# 返回 file_id，等待 status=processed

# 2. 创建环境（引用源文件）
curl -sS -X POST "$BASE_URL/agents/environments" \
  -H "Authorization: Bearer $DASHSCOPE_API_KEY" \
  -H "OpenAI-Beta: agents=v1" \
  -H "Content-Type: application/json" \
  -d '{
    "environment": {
      "type": "openai_hosted",
      "packages": {"python": ["pandas"]},
      "files": [{"type": "file_id", "file_id": "file_xxx", "path": "/workspace/input.txt"}]
    }
  }'
# 返回 environment_id，status=pending

# 3. 轮询环境状态直到 ready
curl -sS "$BASE_URL/agents/environments/ccarenv_xxx" \
  -H "Authorization: Bearer $DASHSCOPE_API_KEY" \
  -H "OpenAI-Beta: agents=v1"

# 4.（可选）环境就绪后追加写入文件
curl -sS -X POST "$BASE_URL/agents/environments/ccarenv_xxx/files" \
  -H "Authorization: Bearer $DASHSCOPE_API_KEY" \
  -H "OpenAI-Beta: agents=v1" \
  -H "Content-Type: application/json" \
  -d '{"type": "file_id", "file_id": "file_yyy", "path": "/workspace/extra.csv"}'
```

### Python SDK 示例

```python
import os
from openai import OpenAI

client = OpenAI(
    api_key=os.environ["DASHSCOPE_API_KEY"],
    base_url=os.environ["BASE_URL"],
)

# 创建环境
env = client.beta.agents.environments.create(
    environment={"type": "openai_hosted", "packages": {"python": ["pandas"]}},
)

# 获取状态
env = client.beta.agents.environments.retrieve(env.id)
assert env.status == "ready"

# 写入文件
ef = client.beta.agents.environments.files.create(
    env.id, type="file_id", file_id="file_xxx", path="/workspace/data.csv",
)

# 列出环境文件
page = client.beta.agents.environments.files.list(env.id, path="/workspace/", limit=20)
```

> **注意**：OpenAI SDK 的 `client.files.create()` 默认请求 `/files`，替换 Base URL 后**不能直接使用**。上传源文件必须按文档请求 `/agents/file`（multipart/form-data），不需要 `purpose` 字段。参见 [上传 File](../../raw/_short/openai-compatible-agents-api-file-upload-16885d907f7f6977.md)。

### 使用模板复用配置

```python
# 创建模板
tpl = client.beta.agents.environments.templates.create(
    name="data-analysis",
    packages={"python": ["pandas", "numpy"]},
    network={"access": "disabled"},
)

# 基于模板创建环境
env = client.beta.agents.environments.create(
    environment={"type": "openai_hosted", "environment_template_id": tpl.id},
)
```

---

## 限制和注意事项

### 当前不可用功能

| 功能 | 状态 |
|------|------|
| `desktop.enabled=true` | 返回 `400` |
| `plugins` 非空 | 返回 `400` |
| `network.blocked_domains` | 不接受 |
| 环境更新/删除 | 无接口 |
| 源文件内容下载 | 无接口 |
| 列表 `before` 参数 | 返回 `400` |

### 文件生命周期

- 源文件上传后经历内容审核：`uploaded`（审核中）→ `processed`（可用）/ `error`（失败）
- 文件处于 `uploaded` 或 `error` 状态时写入环境可能失败（`409 file_not_available`）
- 删除源文件**不会**删除已写入环境的副本或已发布的 Artifact
- 删除源文件后，引用该文件的模板创建环境会失败（`404 File not found`）

### 错误处理

所有接口错误正文格式为 `{"error": {"type", "code", "message", "param"}}`，网关错误可能使用不同结构。排查时务必保留：
- HTTP 状态码
- 响应头 `x-request-id`
- 脱敏后的请求正文

常见错误码速查：

| 状态码 | 场景 |
|--------|------|
| `400` | 参数缺失/非法、desktop/plugins 不可用 |
| `401` | API Key 无效或缺少工作空间 |
| `404` | 资源不存在或不属于当前工作空间 |
| `409` | 幂等键冲突 / 文件未通过审核 |
| `413` | 上传文件过大 |
| `503` | 环境服务暂不可用，稍后重试 |
| `504` | 环境文件写入超时 |

## 来源文档

- [Environments](../../raw/application-api-reference/openai-compatible-agents-api/openai-compatible-agents-api-environment.md) · [官网](https://help.aliyun.com/zh/model-studio/openai-compatible-agents-api-environment)
- [创建 Environment](../../raw/_short/openai-compatible-agents-api-environment-create-aa976bec02220caa.md) · [官网](https://help.aliyun.com/zh/model-studio/openai-compatible-agents-api-environment-create)
- [获取 Environment](../../raw/_short/openai-compatible-agents-api-environment-get-7d76f388391ee29d.md) · [官网](https://help.aliyun.com/zh/model-studio/openai-compatible-agents-api-environment-get)
- [列出 Environment](../../raw/_short/openai-compatible-agents-api-environment-list-2ccb9f3fc3b5aa73.md) · [官网](https://help.aliyun.com/zh/model-studio/openai-compatible-agents-api-environment-list)
- [Files](../../raw/_short/openai-compatible-agents-api-file-118d31ecb47de41d.md) · [官网](https://help.aliyun.com/zh/model-studio/openai-compatible-agents-api-file)
- [上传 File](../../raw/_short/openai-compatible-agents-api-file-upload-16885d907f7f6977.md) · [官网](https://help.aliyun.com/zh/model-studio/openai-compatible-agents-api-file-upload)
- [列出 Source file](../../raw/_short/openai-compatible-agents-api-file-list-45adbe83c4f7a3a3.md) · [官网](https://help.aliyun.com/zh/model-studio/openai-compatible-agents-api-file-list)
- [获取 Source file](../../raw/_short/openai-compatible-agents-api-file-get-572640a7021f1ca8.md) · [官网](https://help.aliyun.com/zh/model-studio/openai-compatible-agents-api-file-get)
- [删除 Source file](../../raw/_short/openai-compatible-agents-api-file-delete-3188884ce9554c75.md) · [官网](https://help.aliyun.com/zh/model-studio/openai-compatible-agents-api-file-delete)
- [Environment templates](../../raw/_short/openai-compatible-agents-api-environment-templat-e9481447eb2967a1.md) · [官网](https://help.aliyun.com/zh/model-studio/openai-compatible-agents-api-environment-template)
- [创建 Environment template](../../raw/_short/openai-compatible-agents-api-environment-templat-39bedd76059fb3da.md) · [官网](https://help.aliyun.com/zh/model-studio/openai-compatible-agents-api-environment-template-create)
- [写入 Environment file](../../raw/_short/openai-compatible-agents-api-environment-file-cr-f8552f442d3bb910.md) · [官网](https://help.aliyun.com/zh/model-studio/openai-compatible-agents-api-environment-file-create)
- [获取 Environment template](../../raw/_short/openai-compatible-agents-api-environment-templat-0956f7383f1407d1.md) · [官网](https://help.aliyun.com/zh/model-studio/openai-compatible-agents-api-environment-template-get)
- [更新 Environment template](../../raw/_short/openai-compatible-agents-api-environment-templat-ff846778733aebd9.md) · [官网](https://help.aliyun.com/zh/model-studio/openai-compatible-agents-api-environment-template-update)
- [列出 Environment file](../../raw/_short/openai-compatible-agents-api-environment-file-li-8694c6ba4bb83383.md) · [官网](https://help.aliyun.com/zh/model-studio/openai-compatible-agents-api-environment-file-list)
- [列出 Environment template](../../raw/_short/openai-compatible-agents-api-environment-templat-57ac33ca0eb5db9a.md) · [官网](https://help.aliyun.com/zh/model-studio/openai-compatible-agents-api-environment-template-list)
- [删除 Environment template](../../raw/_short/openai-compatible-agents-api-environment-templat-da103561e1267a78.md) · [官网](https://help.aliyun.com/zh/model-studio/openai-compatible-agents-api-environment-template-delete)


