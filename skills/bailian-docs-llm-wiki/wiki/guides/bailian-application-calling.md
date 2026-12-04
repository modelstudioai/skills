# bailian application calling

百炼应用调用指通过 DashScope SDK 或 HTTP API，将控制台创建的智能体应用、工作流应用集成到业务系统。两类应用共用同一套 `/api/v1/apps/{app_id}/completion` 接口与鉴权方式，差异主要体现在参数传递和限流约束上。本页汇总接入前提、请求结构、自定义参数透传与限流规则。

## 支持的应用类型与调用方式

| 应用类型 | 说明 | 参考文档 |
| --- | --- | --- |
| 智能体应用（Agent 1.0） | 单智能体对话，可关联插件、知识库 | [调用智能体应用](../../raw/application-user-guide/bailian-application-calling/call-single-agent-application.md) |
| 工作流应用 | 编排式流程，支持同步调用与异步任务 | [调用工作流应用](../../raw/application-user-guide/bailian-application-calling/invoke-workflow-application.md) |

> **注意**：[应用的自定义参数传递](../../raw/application-user-guide/bailian-application-calling/pass-through-of-application-parameters.md) 明确说明「智能体编排应用已被工作流应用替代」，新项目请直接使用工作流应用。

调用通道：

- **DashScope SDK**：Python、Java（建议 Java SDK ≥ 2.12.0；自定义参数透传需 Python dashscope ≥ 2.0.1）。
- **HTTP**：任意语言直接 POST，官方给出 curl / PHP / Node.js / C# / Go 示例。
- **Responses API**：工作流应用另可通过 OpenAI 兼容的 Responses API 调用，详见 `application-api-reference/application-call/openai-responses-api`。

底层模型由应用配置决定，响应 `usage.models[].model_id` 会返回实际调用的模型（示例中出现 `qwen-max`、`qwen-plus`）。

## 前提条件

1. 在密钥管理页创建 API Key，并配置到环境变量 `DASHSCOPE_API_KEY`（避免硬编码）。
2. 在「我的应用 / 工作流列表」中创建应用，从应用卡片复制 `APP_ID`。
3. SDK 调用需安装对应语言的 DashScope SDK：
   - Python：`python3 -m pip install -U dashscope`
   - Java：Maven/Gradle 引入 `com.alibaba:dashscope-sdk-java`

## 关键参数

请求端点：`POST https://dashscope.aliyuncs.com/api/v1/apps/{APP_ID}/completion`
请求头：`Authorization: Bearer $DASHSCOPE_API_KEY`、`Content-Type: application/json`

| 字段 | 位置 | 说明 |
| --- | --- | --- |
| `app_id` | URL 路径 / SDK 参数 | 应用 ID，必填 |
| `input.prompt` | body | 用户输入文本 |
| `input.biz_params` | body | 业务透传参数，用于自定义插件/节点 |
| `parameters` | body | 应用级参数对象，默认 `{}` |
| `debug` | body | 调试信息对象，默认 `{}` |

响应主要字段：

- `output.text`：生成文本
- `output.finish_reason`：结束原因，如 `stop`
- `output.session_id`：会话 ID
- `usage.models[]`：各模型的 `model_id`、`input_tokens`、`output_tokens`
- `request_id`：排障用请求 ID

## 最小可用示例

Python：

```python
import os, dashscope
from dashscope import DashScopeError

client = dashscope.Client(api_key=os.getenv("DASHSCOPE_API_KEY"))
try:
    response = client.apps.completions.create(app_id='APP_ID', prompt='你是谁？')
    print(response.text)
except DashScopeError as e:
    print(e.request_id, e.code, e.message)
```

curl：

```bash
curl -X POST https://dashscope.aliyuncs.com/api/v1/apps/APP_ID/completion \
--header "Authorization: Bearer $DASHSCOPE_API_KEY" \
--header 'Content-Type: application/json' \
--data '{"input":{"prompt":"你是谁？"},"parameters":{},"debug":{}}'
```

Java 使用 `ApplicationParam.builder().apiKey(...).appId(...).prompt(...).build()` + `new Application().call(param)`，结果取 `result.getOutput().getText()`。完整多语言示例见 [调用智能体应用](../../raw/application-user-guide/bailian-application-calling/call-single-agent-application.md)。

## 自定义参数透传

用于把业务侧确定的值直接传给自定义插件或工作流自定义节点，绕过大模型的参数抽取。配置要点（详见 [应用的自定义参数传递](../../raw/application-user-guide/bailian-application-calling/pass-through-of-application-parameters.md)）：

1. 创建插件工具时，目标输入参数的**传参方式必须选择「业务透传」**；插件描述、工具描述、参数描述用自然语言写清楚，便于模型判断是否调用。
2. 插件只能关联**同一业务空间**内的智能体应用；工作流则通过「插件节点」传递。
3. 调用时用 `biz_params.user_defined_params.<plugin_code>` 承载键值对，`plugin_code` 从插件卡片获取。

```json
{
  "input": {
    "prompt": "寝室公约内容",
    "biz_params": {
      "user_defined_params": {
        "{your_plugin_code}": { "article_index": 2 }
      }
    }
  },
  "parameters": {},
  "debug": {}
}
```

SDK 侧对应 `biz_params=` (Python) / `.bizParams(JsonUtils.parse(...))` (Java)。若插件开启了鉴权，需在插件配置中填写鉴权类型、位置与 Type（示例为用户级鉴权 / Header / basic）。

## 限流规则

依据 [应用限流](../../raw/application-user-guide/bailian-application-calling/flow-agent-rate-limiting.md)，限流按两个独立维度生效，任一触发即失败：

| 维度 | 统计口径 | 默认上限 |
| --- | --- | --- |
| 单应用并发 | 按 `app_id` 统计的每秒请求数 | 100 QPS |
| 账号总流量 | 主账号下全部应用的全部 API 请求，每分钟 | 15000 QPM |

- 工作流**异步任务的提交请求与同步调用共享单应用 QPS 配额**。
- 工作流中的大模型类节点（大模型、意图分类、参数提取、多模态生成、带检索的大模型等）额外受所调用模型自身 RPM/TPM 约束，与应用维度限流相互独立。
- 触发表现：HTTP `429`，错误码 `Throttling.RateQuota`，通常一分钟内自动恢复；期间应停止重试。

规避手段：指数退避重试（1s→2s→4s→8s，设最大次数与最长等待）、客户端令牌桶削峰、按场景拆分多应用分流（注意账号总量仍合并计算）、备选应用 fallback、非实时请求改异步/批处理、提前联系商务经理申请扩容。

## 限制与注意事项

- **地域限制**：工作流应用调用文档声明仅适用于华北2（北京）地域。

> **注意**：[调用工作流应用](../../raw/application-user-guide/bailian-application-calling/invoke-workflow-application.md) 标注「仅适用于华北2（北京）」，而智能体应用文档未做同等声明，跨地域部署前请以控制台实际可选地域为准。

- **模型能力限制**：百炼工作流不支持使用文生图大模型。
- **密钥安全**：所有示例均推荐从 `DASHSCOPE_API_KEY` 环境变量读取，生产环境不要硬编码 API Key。
- **错误处理**：SDK 抛出 `DashScopeError` / `ApiException` 时打印 `request_id`、`code`、`message`，对照官方错误码文档排查；工作流报 `Throttling.RateQuota` 时需区分是应用维度还是节点模型维度触发。
- **版本要求**：Java SDK 建议 ≥ 2.12.0，Python 自定义参数透传需 ≥ 2.0.1，低版本可能缺少 `biz_params` 相关能力。

## 来源文档

- [应用调用](../../raw/application-user-guide/bailian-application-calling.md) · [官网](https://help.aliyun.com/zh/model-studio/bailian-application-calling)
- [调用智能体应用](../../raw/application-user-guide/bailian-application-calling/call-single-agent-application.md) · [官网](https://help.aliyun.com/zh/model-studio/call-single-agent-application)
- [调用工作流应用](../../raw/application-user-guide/bailian-application-calling/invoke-workflow-application.md) · [官网](https://help.aliyun.com/zh/model-studio/invoke-workflow-application)
- [应用的自定义参数传递](../../raw/application-user-guide/bailian-application-calling/pass-through-of-application-parameters.md) · [官网](https://help.aliyun.com/zh/model-studio/pass-through-of-application-parameters)
- [应用限流](../../raw/application-user-guide/bailian-application-calling/flow-agent-rate-limiting.md) · [官网](https://help.aliyun.com/zh/model-studio/flow-agent-rate-limiting)


