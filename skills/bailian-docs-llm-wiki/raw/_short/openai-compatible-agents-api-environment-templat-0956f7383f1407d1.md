---
source_url: https://help.aliyun.com/zh/model-studio/openai-compatible-agents-api-environment-template-get
---

# 获取 Environment template

根据模板 ID 返回完整的环境模板配置。

<a id="接口"></a>

<a id="h-oa-env-template-get-endpoint"></a>

## 接口

成功返回 `200` 和完整环境模板。

GET`/agents/environments/templates/{template_id}`

<a id="路径参数"></a>

<a id="h-oa-env-template-get-path"></a>

## 路径参数

`template_id`string必填

环境模板 ID

<a id="请求示例"></a>

<a id="h-oa-environment-template-get-eg"></a>

## 请求示例

<a id="fig-code-group"></a>

<a id="fig-code-group-curl-tab"></a>

curl

<a id="code-code-group-curl"></a>

```bash
curl -sS "$BASE_URL/agents/environments/templates/envtmpl_xxx" \
  -H "Authorization: Bearer $DASHSCOPE_API_KEY" \
  -H "OpenAI-Beta: agents=v1"
```

<a id="fig-code-group-python-tab"></a>

Python

<a id="code-code-group-python"></a>

```python
template = client.beta.agents.environments.templates.retrieve("envtmpl_xxx")
print(template.id, template.name)
```

<a id="响应字段"></a>

<a id="h-oa-env-template-get-response"></a>

## 响应字段

`id`string

环境模板 ID

`object`string

环境模板对象类型，固定为 `agent.environment.template`

`name`string / null

模板名称

`created_at`integer

创建时间，Unix 秒

`updated_at`integer

最近更新时间，Unix 秒

`packages`object

预装包，包含 `python`、`system`、`npm`

`network`object

网络策略，包含 `access`、`allowed_domains`

`desktop`object

桌面配置，包含 `enabled`

`capability_directories`array<string>

能力发现目录

`skills`array

Skill 配置，包含 `type`、`skill_id`、`version`

`plugins`array

插件安全元数据。包含 `type`、`name`、`description`，当前为空数组

`files`array

初始文件配置，每项包含 `type`、`path`、`file_id`

响应不返回 `env` 和 `setup_commands`。

<a id="响应示例"></a>

<a id="h-oa-environment-template-get-resp"></a>

## 响应示例

<a id="code-block"></a>

```json
{
  "id": "envtmpl_xxx",
  "name": "example-template",
  "object": "agent.environment.template",
  "created_at": 1794319007,
  "updated_at": 1794319007,
  "packages": {"python": [], "system": [], "npm": []},
  "network": {"access": "disabled", "allowed_domains": []},
  "desktop": {"enabled": false},
  "capability_directories": ["/workspace/skills"],
  "skills": [],
  "plugins": [],
  "files": []
}
```

<a id="错误码"></a>

<a id="h-oa-env-template-get-errors"></a>

## 错误码

| HTTP 状态码 | 错误类型 / 错误码 | 解决方案 |
| --- | --- | --- |
| `401` | `authentication_error` / `invalid_api_key` | 在请求头携带有效的 `Authorization: Bearer $DASHSCOPE_API_KEY` |
| `404` | `not_found_error` / `not_found_error` | 使用当前工作空间中存在的环境模板 ID |
| `500` | `server_error` / `server_error` | 稍后重试；持续失败时提交工单并提供 `x-request-id` |
