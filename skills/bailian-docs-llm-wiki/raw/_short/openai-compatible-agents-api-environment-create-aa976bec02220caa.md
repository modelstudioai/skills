---
source_url: https://help.aliyun.com/zh/model-studio/openai-compatible-agents-api-environment-create
---

# 创建 Environment

创建托管运行环境，配置容器、依赖、网络、初始文件和 Skill。

<a id="接口"></a>

<a id="h-oa-env-create-api"></a>

## 接口

创建一个托管运行环境。成功返回 `201`，表示环境已登记并开始异步准备；准备完成前创建引用该环境的 Session 可能失败。

POST`/agents/environments`

<a id="请求体"></a>

<a id="h-oa-env-create-params"></a>

## 请求体

`environment`object必填

环境配置，见下表

`type`string必填

环境类型，固定为 `openai_hosted`

`environment_template_id`string可选

环境模板 ID；模板必须属于当前工作空间。模板通过[环境模板](openai-compatible-agents-api-environment-templat-e9481447eb2967a1.md)管理。

`env`object可选

环境变量；变量名需匹配 `[A-Za-z_][A-Za-z0-9_]*`，不能是 `PATH`，也不能以保留前缀开头；值不能包含 NUL

`packages`object可选

预装包，按 `npm`、`python`、`system` 分组

`network`object可选

网络策略，见下表

`access`string可选

网络访问模式，`enabled`、`disabled` 或 `restricted`

`allowed_domains`array<string>可选

允许的域名，`access=restricted` 时必须非空，只接受主机名，不能包含协议、端口或通配符

`files`array可选

初始文件，当前使用 `file_id` 引用源文件

`type`string必填

文件引用类型，固定为 `file_id`

`path`string必填

环境内绝对路径，必须在 `/workspace/` 内

`file_id`string必填

通过 `POST /agents/file` 上传后得到的源文件 ID

`desktop`object可选

桌面配置，当前只接受 `enabled=false`，`enabled=true` 返回 `400`

`setup_commands`array可选

初始化命令，按顺序执行。每项包含必填的 `command` 和可选的 `cwd`，`cwd` 默认为 `/workspace`

`skills`array可选

Skill，当前使用 `skill_reference`，最多 32 项

`type`string必填

Skill 引用类型，固定为 `skill_reference`

`skill_id`string必填

技能资源 ID

`version`string可选

Skill 版本；省略时解析 `latest` 并冻结具体版本

`capability_directories`array可选

能力发现目录，必须在 `/workspace/` 内

`vault_ids`array<string> / null可选

挂载的 Vault，最多 10 个

`plugins` 非空时当前拒绝；`desktop.enabled=true` 当前拒绝。 `skill_id` 来自 Skill API。先通过[创建 Skill](../application-api-reference/managed-agents-api/skills-api/skill-create.md)或[列出 Skill](../application-api-reference/managed-agents-api/skills-api/skill-list.md)获取可用的 `skill_id` 和版本。

创建支持可选的 `Idempotency-Key` Header。同一工作空间内使用相同的键和请求正文时返回已有资源；键相同但正文不同返回 `409`。

挂载 `unrestricted` Credential 时，`network.access` 必须为 `restricted`，`allowed_domains` 必须非空且合法。

示例：`"skills": [{"type": "skill_reference", "skill_id": "skill_xxx", "version": "1.0"}]`

<a id="请求示例"></a>

<a id="h-oa-environment-create-eg"></a>

## 请求示例

<a id="fig-code-group"></a>

<a id="fig-code-group-curl-tab"></a>

curl

<a id="code-code-group-curl"></a>

```bash
curl -sS -X POST "$BASE_URL/agents/environments" \
  -H "Authorization: Bearer $DASHSCOPE_API_KEY" \
  -H "OpenAI-Beta: agents=v1" \
  -H "Content-Type: application/json" \
  -d '{
    "environment": {
      "type": "openai_hosted",
      "packages": {"python": ["pandas"]}
    }
  }'
```

<a id="fig-code-group-python-tab"></a>

Python

<a id="code-code-group-python"></a>

```python
import os
from openai import OpenAI

client = OpenAI(
    api_key=os.environ["DASHSCOPE_API_KEY"],
    base_url=os.environ["BASE_URL"],
)

environment = client.beta.agents.environments.create(
    environment={
        "type": "openai_hosted",
          "packages": {"python": ["pandas"]},
    },
)
print(environment.id, environment.status)
```

<a id="响应字段"></a>

<a id="h-oa-env-create-response"></a>

## 响应字段

`id`string

环境 ID

`object`string

Environment 对象类型，固定为 `agent.environment`

`type`string

环境类型，固定为 `openai_hosted`

`status`string

环境状态：`pending`、`ready`、`connected`、`disconnected`、`suspended`、`expired`、`failed`

`files`array

已安装文件的安全元数据，不返回文件内容。

`id`string

环境文件 ID

`type`string

文件引用类型，固定为 `file_id`

`path`string

环境内文件路径

`size_bytes`integer

文件字节数

`file_id`string

原始源文件 ID

`skills`array

已安装 Skill 的安全元数据，不返回 Skill 包内容。

`type`string

Skill 引用类型，固定为 `skill_reference`

`name`string

技能名称

`description`string

技能说明

`skill_id`string

技能资源 ID

`version`string

已冻结的具体版本

`plugins`array

插件列表，当前托管环境返回 `[]`；历史记录中的插件字段不代表可以创建

创建返回 `201` 不表示环境已经 `ready`。使用环境前先获取状态并确认 `ready`。

<a id="响应示例"></a>

<a id="h-oa-environment-create-resp"></a>

## 响应示例

<a id="code-block"></a>

```json
{
  "id": "ccarenv_xxx",
  "object": "agent.environment",
  "type": "openai_hosted",
  "status": "pending",
  "files": [],
  "skills": [],
  "plugins": []
}
```

<a id="错误码"></a>

<a id="h-oa-env-create-errors"></a>

## 错误码

| HTTP 状态码 | 错误类型 / 错误码 | 解决方案 |
| --- | --- | --- |
| `400` | `invalid_request_error` / `missing_required_parameter`，`param=environment` | 在请求体提供 `environment` |
| `400` | `invalid_request_error` / `invalid_request_error` | 按 `environment` 字段说明修正 `type` 和配置 |
| `404` | `not_found_error` / `not_found_error` | 使用当前工作空间内存在且可访问的模板或环境 |
| `409` | `conflict_error` / `conflict_error` | 同一幂等键使用相同请求正文 |
| `503` | `server_error` / `environment_unavailable` 或 `template_storage_unavailable` | 稍后重试；持续失败时提交工单并提供 `x-request-id` |

错误正文形如 `{"error":{"type","code","message","param"}}`，网关错误可能使用不同结构。排查时保留 HTTP 状态、`x-request-id` 和脱敏后的请求正文。
