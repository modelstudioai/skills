---
source_url: https://help.aliyun.com/zh/model-studio/model-log
---

# 模型日志

百炼平台默认记录审计日志，可开启推理日志记录完整 Prompt/Response，并支持将日志投递至日志服务（SLS）日志库；调用时可通过自定义请求头在审计日志中关联业务标识。

百炼平台默认记录审计日志（存储在平台侧，无需配置），记录每次模型调用的请求信息但不包含 Prompt/Response。推理日志记录完整的 Prompt/Response 与中间步骤，需手动开启，并依赖日志投递将日志写入自有的日志服务（SLS）日志库。

<a id="审计日志"></a>

<a id="h2-sec-log"></a>

## 审计日志

审计日志默认针对所有用户开启，无需配置，存储在百炼平台侧。审计日志记录每次模型调用的请求信息，包含 Request ID、时间、模型、Token 用量、延迟、状态等核心指标，不包含 Prompt 和 Response 内容。如需查看完整的 Prompt 和 Response 内容，请开启推理日志（开启方法见[推理日志](#h2-sec-il)节）。

审计日志在百炼平台侧默认保留 30 天。

登录百炼控制台，在左侧导航栏选择**运维管理** > **模型日志**，进入**审计日志**页签即可查看。如需更长保存时间，请开启日志投递，将审计日志投递至您自有的日志服务（SLS）账号下的日志库，并在 SLS 中调整日志存储时长（存储时长调整方法参见[管理 Logstore](https://help.aliyun.com/zh/sls/manage-a-logstore)；开启投递的方法见[日志投递](#h2-sec-delivery)节）。

<a id="筛选条件"></a>

<a id="h3-al-filter"></a>

### 筛选条件

审计日志支持以下筛选条件：

-   **时间范围**：默认 24 小时，支持 3/6/12/24 小时、今天与自定义时间范围，自定义范围最长可查询 30 天内的日志。
-   **模型**：下拉选择，默认全部模型。
-   **API-Key ID**：下拉选择。API Key 展示 ID 及其描述；如果 API Key 被删除，描述为空。
-   **状态**：支持多选，包括 0（请求成功但用户主动中断）、200（成功）、4XX（用户行为导致的异常）、5XX（服务不可用）。
-   **推理类型**：默认在线推理。
-   **搜索 Request ID**：支持精确匹配。

<a id="日志列表"></a>

<a id="h3-al-list"></a>

### 日志列表

审计日志列表展示以下字段：Request ID、调用时间、模型、用量、首包延迟、调用时长、状态、API Key、错误码。操作列提供**详情**，点击弹出审计日志详情侧边面板。

![审计日志列表](https://g-adoc.alcasset.com/media/maas_docs/sfm/zh/images/6a4b3c2d1e0f916e.png)

<a id="详情侧边面板"></a>

<a id="h3-al-detail"></a>

### 详情侧边面板

审计日志详情侧边面板支持在**列表**与 **JSON** 两个页签间切换，列表页签展示以下分组：

-   基本信息：Request ID、创建时间、模型、API Key
-   用量：全部 Token、输出 Token、输入 Token
-   性能：首包延迟、总耗时、状态码

JSON 形式展示完整的日志字段，包含 `extras` 扩展字段（业务标识记录于此，见[自定义业务标识最佳实践](#h2-al-custom-data)节），各字段的含义见[字段说明](#h3-al-fields)。

API-Key 的创建和管理，请参见[获取与配置 API Key](../../model-api-reference/preparations/get-api-key.md)。

<a id="字段说明"></a>

<a id="h3-al-fields"></a>

### 字段说明

审计日志详情侧边面板的 JSON 形式与日志投递到 SLS 后的日志字段一致，字段说明如下（共 25 个字段，按分类列出，默认仅展示前 2 行，点击**展开全部字段**查看完整列表）。

<a id="log-fields-fold"></a>

| 分类 | 字段 | 类型 | 说明 |
| --- | --- | --- | --- |
| 请求基本信息 | request\_id | string | 系统生成的模型调用请求唯一标识（UUID），用于定位与追踪调用记录，对应列表的**Request ID**列 |
| 请求基本信息 | start\_time | string | 调用发起时间（北京时间，精确到毫秒），对应列表的**调用时间**列 |
| 请求基本信息 | start\_unix\_timestamp | string | 调用发起时间的 Unix 毫秒时间戳 |
| 请求基本信息 | duration | string | 请求到响应的总耗时，单位毫秒（ms），对应列表的**调用时长**列 |
| 请求基本信息 | first\_output\_duration | string | 首包延迟（首个Token输出延时），单位毫秒（ms），仅在流式调用的记录中出现，对应列表的**首包延迟**列 |
| 请求基本信息 | status\_code | string | 本次调用的状态码：0（请求成功但用户主动中断）、200（成功）、4XX（用户行为导致的异常）、5XX（服务不可用），对应列表的**状态**列 |
| 请求基本信息 | error\_code | string | 调用失败的错误码，仅在失败记录中出现，对应列表的**错误码**列 |
| 请求基本信息 | error\_message | string | 调用失败的错误信息，仅在失败记录中出现 |
| 模型与来源 | model | string | 模型 Code，对应列表的**模型**列 |
| 模型与来源 | source | string | 日志来源（model 表示模型调用） |
| 模型与来源 | channel | string | 调用通道（default 表示默认通道） |
| 模型与来源 | region | string | 发起调用的地域，如 cn-beijing |
| Token 用量 | usage.total\_tokens | int | 本次调用消耗的总 Token 数，对应列表的**用量**列 |
| Token 用量 | usage.input\_tokens | int | 输入 Token 数 |
| Token 用量 | usage.output\_tokens | int | 输出 Token 数 |
| Token 用量 | usage.prompt\_tokens\_details.cached\_tokens | int | 输入 Token 中上下文缓存命中的 Token 数 |
| 认证与客户端 | apikey\_id | string | 发起调用的 API Key ID，对应列表的**API Key**列；API Key 被删除后，列表不展示描述，详情仅展示 ID |
| 认证与客户端 | uid | string | 发起调用的阿里云账号 ID |
| 认证与客户端 | client\_ip | string | 发起调用的客户端 IP |
| 认证与客户端 | workspace\_id | string | 发起调用的业务空间 ID |
| 扩展信息 | extras.custom\_data | string | 自定义业务标识（写入方法见[自定义业务标识最佳实践](#h2-al-custom-data)节） |
| 扩展信息 | extras.encrypt | string | 加密状态 |
| 扩展信息 | extras.model\_type | string | 模型类型 |
| 扩展信息 | extras.protocol | string | 调用协议：HTTP（非流式）、SSE（流式） |
| 扩展信息 | extras.sub\_protocol | string | 调用子协议 |

展开全部字段收起

<a id="推理日志"></a>

<a id="h2-sec-il"></a>

## 推理日志

推理日志需手动开启。在审计日志基础上，推理日志额外记录完整的 Prompt/Response 与中间步骤，用于调试、优化与问题排查。推理日志存储至您自有的日志服务（SLS）日志库。

<a id="开启推理日志"></a>

<a id="h3-il-enable"></a>

### 开启推理日志

推理日志默认未开启，需先开启审计日志投递。在日志页面切换到**推理日志**页签（未配置时该页签展示引导开启页），点击**开始配置**弹出日志投递配置弹窗；也可点击日志页面右上方的**日志投递配置**按钮进入。完成授权与日志库配置后即可查看推理日志列表。

> **说明**
>
> 推理日志目前仅在北京和新加坡地域支持，其他地域暂不支持。

<a id="日志列表与详情"></a>

<a id="h3-il-list"></a>

### 日志列表与详情

推理日志筛选条件与审计日志相同。对于不支持推理日志的模型，展示“当前模型不支持”。

推理日志列表在审计日志基础上增加“请求和响应”列，展示 Prompt 和 Response 数据。单条日志长度上限为 128K，超过的部分被截断，如需完整内容请前往投递的 SLS 日志库查看。

![推理日志列表](https://g-adoc.alcasset.com/media/maas_docs/sfm/zh/images/6a4b3c2d1e0f916c.png)

推理日志可回流为训练数据集：点击推理日志页签的**日志回流**按钮，详细信息请参见[日志回流](../model-training/model-data-overview/model-log-backflow.md)。

> **重要**
>
> 推理日志记录完整 Prompt/Response，适合复现异常请求、调试模型输出与排查偶发问题。

<a id="日志投递"></a>

<a id="h2-sec-delivery"></a>

## 日志投递

百炼平台默认在平台侧存储审计日志，无需投递即可在控制台查看。如需将日志长期留存或对接自有运维系统，可开启日志投递，将审计日志和推理日志自动投递至账号下日志服务（SLS）的日志库。日志投递也是开启推理日志的前提。

> **说明**
>
> 开启推理日志并将日志投递到自有 SLS 日志库会产生日志服务费用。

<a id="投递配置步骤"></a>

<a id="h3-ld-config"></a>

### 投递配置步骤

日志投递配置入口位于日志页面右上方（进入方式：在左侧导航栏选择**运维管理** > **模型日志**）。

首次配置日志投递需完成以下三步：

1.  授权日志服务角色
2.  开通日志服务
3.  创建日志库

存量已开启日志投递的用户无需重新配置，原配置自动沿用，不支持更换日志库。

> **警告**
>
> 在 SLS 侧不支持修改索引，修改索引会导致查询失败；也不要删除百炼创建的 SLS 日志库，删除之后会导致日志投递失败。

<a id="审计日志投递"></a>

<a id="h3-ld-audit"></a>

### 审计日志投递

开启或关闭审计日志投递后，页面顶部会短暂弹出操作结果提示。授权和配置流程与[投递配置步骤](#h3-ld-config)一致。

<a id="推理日志投递"></a>

<a id="h3-ld-inference"></a>

### 推理日志投递

开启推理日志投递前，需先开启审计日志投递（审计日志投递未配置时不支持开启推理日志投递）。推理日志投递的授权和配置流程与[投递配置步骤](#h3-ld-config)一致。

> **警告**
>
> 关闭审计日志投递后，推理日志投递也将关闭。

配置完成后，在日志投递配置旁展示状态标识，三态含义与[监控数据投递](model-telemetry.md#h3-mdel-status)状态一致。

> **警告**
>
> 关闭日志投递后，关闭期间产生的日志不会同步到 SLS 日志库，且之后无法补录复原，请谨慎关闭。

<a id="自定义业务标识最佳实践"></a>

<a id="h2-al-custom-data"></a>

## 自定义业务标识最佳实践

排查业务问题时，您可能需要确认某笔订单或某次业务请求触发了哪些模型调用。调用模型时，可在请求头 `X-DashScope-Custom-Data` 中传入自定义业务标识（如订单关联标识、业务请求 ID 或链路 ID）。该标识会原样写入本次调用的审计日志 `extras.custom_data` 字段，用于将业务请求与模型调用关联起来。

同一业务请求触发多次模型调用时，可复用同一个业务标识，并在业务日志中分别记录各次调用的 Request ID。业务标识仅在审计日志详情的 JSON 形式中展示，不支持按业务标识筛选。排查时，先从业务日志取得 Request ID，再到审计日志中定位调用并核对业务标识（方法见[核对审计日志](#h3-cd-verify)）。

> **说明**
>
> 当前支持在 OpenAI 兼容 Chat 接口（含流式调用）与百炼原生 API（
>
> `/api/v1/services/` 路径）的调用中传入该请求头；OpenAI 兼容 Responses 接口与 Anthropic 兼容 Messages 接口暂不支持。

<a id="传入业务标识"></a>

<a id="h3-cd-pass"></a>

### 传入业务标识

1.  选取用于关联业务日志的标识。本文以订单关联标识 `order-20261028-001` 为例。
2.  将该标识写入请求头 `X-DashScope-Custom-Data`，发起模型调用。将 `{WorkspaceId}` 替换为您的业务空间 ID；如在其他地域调用，请使用对应地域的服务地址（参见[OpenAI 兼容-Chat](../../model-api-reference/toolkits-and-frameworks/compatibility-of-openai-with-dashscope.md)）。

<a id="sec-tabs"></a>

<a id="curl"></a>

<a id="curl-h4"></a>

#### cURL

<a id="code-block"></a>

```bash
curl --request POST 'https://{WorkspaceId}.cn-beijing.maas.aliyuncs.com/compatible-mode/v1/chat/completions' \
  --header "Authorization: Bearer $DASHSCOPE_API_KEY" \
  --header 'Content-Type: application/json' \
  --header 'X-DashScope-Custom-Data: order-20261028-001' \
  --data '{
    "model": "qwen-plus",
    "messages": [{"role": "user", "content": "你好"}]
  }'
```

<a id="openai-python-sdk"></a>

<a id="openai-python-sdk-h4"></a>

#### OpenAI Python SDK

通过 `extra_headers` 为本次调用设置自定义请求头，无需修改请求体。

<a id="code-block-2"></a>

```python
import os
from openai import OpenAI

client = OpenAI(
    api_key=os.environ["DASHSCOPE_API_KEY"],
    base_url="https://{WorkspaceId}.cn-beijing.maas.aliyuncs.com/compatible-mode/v1",
)

response = client.chat.completions.create(
    model="qwen-plus",
    messages=[{"role": "user", "content": "你好"}],
    extra_headers={"X-DashScope-Custom-Data": "order-20261028-001"},
)
```

> **警告**
>
> 请求头的值会写入审计日志。请勿传入 AccessKey、API Key、Token、密码、手机号等敏感信息；如原始标识包含敏感信息，请使用不含敏感信息的替代标识，并在业务侧维护映射关系。

<a id="核对审计日志"></a>

<a id="h3-cd-verify"></a>

### 核对审计日志

1.  模型调用完成后，记录接口响应中的 Request ID（OpenAI 兼容接口在响应体 `id` 字段与响应头 `x-request-id` 中返回同一值；原生 API 在响应体 `request_id` 字段返回）。
2.  登录[百炼控制台](https://bailian.console.aliyun.com/cn-beijing/model/logs/auditLog)，选择发起调用时使用的地域和业务空间，在左侧导航栏选择**运维管理** > **模型日志**，进入**审计日志**页签，选择包含本次调用时间的时间范围，使用 Request ID 精确匹配定位对应记录。
3.  点击该记录的**详情**，在审计日志详情侧边面板切换到 **JSON** 页签，查看 `extras.custom_data` 字段。本例中该值为 `order-20261028-001`。以下仅展示 `extras` 中与本功能相关的字段：

<a id="code-block-3"></a>

```json
{
  "custom_data": "order-20261028-001"
}
```

![审计日志详情侧边面板——JSON 形式（extras.custom\_data）](https://g-adoc.alcasset.com/media/maas_docs/sfm/zh/images/6a4b3c2d1e0f917b.png)

如果未找到调用记录，请逐项核对：

1.  发起调用时使用的地域、业务空间、查询时间范围和 Request ID 是否一致。
2.  调用是否在鉴权层被拒绝（如 API Key 无效）——鉴权层被拒绝的调用不会产生审计日志。

如果找到了记录但没有 `custom_data` 字段，请检查实际发往百炼的请求是否携带该请求头，以及请求经过的网关或代理是否完整透传（见[使用限制与注意事项](#h3-cd-limits)）。

<a id="传递多个业务字段-可选"></a>

<a id="h3-cd-multi"></a>

### 传递多个业务字段（可选）

如需同时传入业务请求 ID 和业务场景等多个字段，可将字段序列化为紧凑的 JSON 字符串，再作为请求头的值传入。以下示例复用前文创建的 `client`：

<a id="code-block-4"></a>

```python
import json

custom_data = json.dumps(
    {"biz_request_id": "order-20261028-001", "scene": "customer_service"},
    ensure_ascii=True,
    separators=(",", ":"),
)

response = client.chat.completions.create(
    model="qwen-plus",
    messages=[{"role": "user", "content": "你好"}],
    extra_headers={"X-DashScope-Custom-Data": custom_data},
)
```

按前文方法核对审计日志，`extras` 片段如下：

<a id="code-block-5"></a>

```json
{
  "custom_data": "{\"biz_request_id\":\"order-20261028-001\",\"scene\":\"customer_service\"}"
}
```

`custom_data` 在审计日志中始终是字符串，不是嵌套的 JSON 对象。读取方解析 `extras` 后，可用 `json.loads(extras["custom_data"])` 解析其中的业务字段。发送前请确认序列化后的字符串在[使用限制与注意事项](#h3-cd-limits)规定的长度上限内，否则截断可能导致 JSON 无法解析。

<a id="使用限制与注意事项"></a>

<a id="h3-cd-limits"></a>

### 使用限制与注意事项

-   审计日志最多保留该请求头值的**前 512 个字符**，超出部分会被截断。
-   建议使用 ASCII 字符作为请求头的值：HTTP 客户端与代理通常不支持非 ASCII 请求头值，请求会在发送阶段失败；传递多个字段时建议使用 `ensure_ascii=True` 的 JSON 序列化。
-   请求头名称不区分大小写，建议统一使用 `X-DashScope-Custom-Data`。
-   如果模型请求经过业务服务、API 网关或其他代理，需确保中间层将该请求头完整透传至百炼。
-   业务标识仅用于业务关联，不改变系统 Request ID 的生成和查询方式。
