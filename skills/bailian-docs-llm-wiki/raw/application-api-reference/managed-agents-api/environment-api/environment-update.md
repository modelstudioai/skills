---
source_url: https://help.aliyun.com/zh/model-studio/environment-update
---

# 更新 Environment

采用部分更新语义：传入的字段会被更新，未传字段保留原值。运行中会话使用绑定时的快照，不受影响；新会话使用更新后的环境。config.type 不可变，传入异于原值将报错；config.packages 与 metadata 传入即整体替换原值。

<a id="前提"></a>

<a id="h-eu-prereq"></a>

## 前提

已完成 Endpoint 与鉴权配置，详见[API 总览与认证](../managed-agents-api-overview.md)。

<a id="接口"></a>

<a id="h-eu-endpoint"></a>

## 接口

POST`/environments/{environment_id}`

<a id="语义"></a>

<a id="h-eu-semantic"></a>

## 语义

采用**部分更新**语义：请求体中传入的字段会被更新，未传字段保留原值。已绑定该环境的运行中会话使用绑定时的快照，不受更新影响；新会话使用更新后的环境。

-   `config.type` 不可变，传入异于原值将报错。
-   `config.packages` 传入即整体替换原值（含子键 `apt`、`pip` 等），未列出的包将被移除。
-   `metadata` 传入即整体替换原值，不做键级合并。

<a id="路径参数"></a>

<a id="h-eu-path"></a>

## 路径参数

`environment_id`string必填

环境 ID，格式 `env_<ULID>`

<a id="请求体"></a>

<a id="h-eu-req"></a>

## 请求体

`name`string可选

环境名称；不传保留原值

`description`string可选

环境用途说明；不传保留原值

`scope`string可选

作用域。`organization`：工作空间全部成员可见与复用；不传保留原值

`config.type`string可选

`cloud` 云端容器。创建后不可修改

`config.packages`object可选

预装依赖，按包管理器分组。传入即整体替换原值

`config.networking`object可选

网络策略对象，结构 `{"type": "unrestricted"}`。传入即整体替换原值

`metadata`object可选

业务自定义键值。传入即整体替换原值，不做键级合并

<a id="请求示例"></a>

<a id="h-eu-eg"></a>

## 请求示例

<a id="fig-code-group"></a>

<a id="fig-code-group-curl-tab"></a>

curl

<a id="code-code-group-curl"></a>

```bash
curl -X POST "$AGENTSTUDIO_URL/environments/env_xxx" \
  -H "Authorization: Bearer $DASHSCOPE_API_KEY" \
  -H "Content-Type: application/json" \
  -d '{
    "name": "data-sandbox",
    "description": "数据分析沙箱（更新）",
    "scope": "organization",
    "metadata": {"team": "infra"},
    "config": {
      "type": "cloud",
      "packages": {"apt": ["ffmpeg"], "pip": ["pandas", "numpy", "scikit-learn"]},
      "networking": {"type": "unrestricted"}
    }
  }'
```

<a id="fig-code-group-python-tab"></a>

Python

<a id="code-code-group-python"></a>

```python
env = client.environments.update(
    "env_xxx",
    name="data-sandbox",
    description="数据分析沙箱（更新）",
    config={
        "type": "cloud",
        "networking": {"type": "unrestricted"},
        "packages": {"apt": ["ffmpeg"], "pip": ["pandas", "numpy", "scikit-learn"]},
    },
    metadata={"team": "infra"},
)
```

<a id="fig-code-group-java-tab"></a>

Java

<a id="code-code-group-java"></a>

```java
Environment u = client.environments().update("env_xxx",
    EnvironmentUpdateParam.builder()
        .name("data-sandbox")
        .description("数据分析沙箱（更新）")
        .build());
```

<a id="响应字段"></a>

<a id="h-eu-dto"></a>

## 响应字段

响应为更新后的 Environment 对象。字段如下：

`id`string

环境 ID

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

<a id="响应示例"></a>

<a id="h-eu-resp"></a>

## 响应示例

<a id="code-block"></a>

```json
{
  "id": "env_xxx",
  "type": "environment",
  "name": "data-sandbox",
  "description": "数据分析沙箱（更新）",
  "config": {
    "type": "cloud",
    "packages": {"apt": ["ffmpeg"], "pip": ["pandas", "numpy", "scikit-learn"]},
    "networking": {"type": "unrestricted"}
  },
  "metadata": {"team": "infra"},
  "scope": "organization",
  "archived_at": null,
  "created_at": "2026-06-16T12:45:34+08:00",
  "updated_at": "2026-06-16T12:52:31+08:00",
  "request_id": "xxx"
}
```
