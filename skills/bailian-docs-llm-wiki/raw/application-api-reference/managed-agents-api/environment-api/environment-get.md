---
source_url: https://help.aliyun.com/zh/model-studio/environment-get
---

# 获取 Environment

根据环境 ID 返回完整配置，包括沙箱类型、预装依赖与网络策略。

<a id="前提"></a>

<a id="h-eg-prereq"></a>

## 前提

已完成 Endpoint 与鉴权配置，详见[API 总览与认证](../managed-agents-api-overview.md)。

<a id="接口"></a>

<a id="h-eg-endpoint"></a>

## 接口

GET`/environments/{environment_id}`

<a id="路径参数"></a>

<a id="h-eg-path"></a>

## 路径参数

`environment_id`string必填

环境 ID，格式 `env_<ULID>`

<a id="响应字段"></a>

<a id="h-eg-dto"></a>

## 响应字段

响应为 Environment 对象。字段如下：

`id`string

环境 ID，格式 `env_<ULID>`

`type`string

固定为 `environment`

`name`string

环境名称

`description`string

环境用途说明

`scope`string

作用域。`organization`：工作空间全部成员可见与复用

`config`object

完整运行时配置。包含以下子字段：

`type`string

`cloud` 云端容器

`packages`object

预装依赖，按包管理器分组。键为 `apt` / `pip` / `npm`，值为包名数组

`apt`array<string>

Debian/Ubuntu 包名列表

`pip`array<string>

Python 包名列表

`npm`array<string>

Node.js 包名列表

`networking`object

网络策略对象，结构 `{"type": "unrestricted"}`

`type`string

目前仅支持 `unrestricted`

`metadata`object

业务自定义键值，不影响运行行为

`archived_at`string / null

归档时间，未归档时为 `null`

`created_at`string

创建时间，ISO 8601

`updated_at`string

最近更新时间，ISO 8601

`request_id`string

本次请求的唯一标识

<a id="请求示例"></a>

<a id="h-eg-eg"></a>

## 请求示例

<a id="fig-code-group"></a>

<a id="fig-code-group-curl-tab"></a>

curl

<a id="code-code-group-curl"></a>

```bash
curl "$AGENTSTUDIO_URL/environments/env_xxx" \
  -H "Authorization: Bearer $DASHSCOPE_API_KEY"
```

<a id="fig-code-group-python-tab"></a>

Python

<a id="code-code-group-python"></a>

```python
env = client.environments.retrieve("env_xxx")
```

<a id="fig-code-group-java-tab"></a>

Java

<a id="code-code-group-java"></a>

```java
Environment env = client.environments().retrieve("env_xxx");
```

<a id="响应示例"></a>

<a id="h-eg-resp"></a>

## 响应示例

<a id="code-block"></a>

```json
{
  "id": "env_xxx",
  "type": "environment",
  "name": "data-sandbox",
  "description": "数据分析沙箱",
  "config": {
    "type": "cloud",
    "packages": {"apt": ["ffmpeg"], "pip": ["pandas", "numpy", "matplotlib"]},
    "networking": {"type": "unrestricted"}
  },
  "metadata": {"team": "infra"},
  "scope": "organization",
  "archived_at": null,
  "created_at": "2026-06-16T12:45:34+08:00",
  "updated_at": "2026-06-16T12:45:34+08:00",
  "request_id": "xxx"
}
```
