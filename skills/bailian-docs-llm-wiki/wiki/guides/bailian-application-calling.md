# bailian application calling

百炼应用调用指通过 DashScope SDK 或 HTTP API，将控制台创建的智能体应用、工作流应用集成到业务系统中。两类应用共用同一个 `apps/{app_id}/completion` 端点，差异主要体现在参数传递方式、地域限制与限流口径上。本页汇总调用入口、关键参数、自定义参数透传与限流规则。

## 支持的应用类型与调用入口

| 应用类型 | 说明 | 参考文档 |
| --- | --- | --- |
| 智能体应用（Agent 1.0） | 单智能体，可关联插件、知识库 | [调用智能体应用](../../raw/application-user-guide/bailian-application-calling/call-single-agent-application.md) |
| 工作流应用 | 编排式应用，支持插件节点、大模型节点等 | [调用工作流应用](../../raw/application-user-guide/bailian-application-calling/invoke-workflow-application.md) |

> **注意**：智能体编排应用已被工作流应用替代，新业务请直接使用工作流应用（见 [应用的自定义参数传递](../../raw/application-user-guide/bailian-application-calling/pass-through-of-application-parameters.md)）。

统一端点：

```
POST https://dashscope.aliyuncs.com/api/v1/apps/{APP_ID}/completion
Authorization: Bearer $DASHSCOPE_API_KEY
Content-Type: application/json
```

工作流应用另可使用 Responses API 调用方式。

## 前提条件

1. 在密钥管理页创建 API Key，并配置到环境变量 `DASHSCOPE_API_KEY`（不建议硬编码）。
2. 在「我的应用」/「工作流列表」中创建应用，从应用卡片复制 `APP_ID`。
3. SDK 调用需安装 DashScope SDK；HTTP 调用可跳过。
   - Python：`python3 -m pip install -U dashscope`
   - Java：Maven/Gradle 引入 `com.alibaba:dashscope-sdk-java`

> **注意**：SDK 版本要求在不同文档中不一致——[调用智能体应用](../../raw/application-user-guide/bailian-application-calling/call-single-agent-application.md) 建议 Java SDK ≥ 2.12.0，而自定义参数传递示例注释为「dashscope 2.0.1 及以上」。实际开发建议统一升级到最新版本。

## 关键参数

请求体结构：

```json
{
  "input": {
    "prompt": "用户输入",
    "biz_params": {}
  },
  "parameters": {},
  "debug": {}
}
```

| 参数 | 位置 | 说明 |
| --- | --- | --- |
| `app_id` | URL 路径 / SDK `appId` | 应用 ID，必填 |
| `prompt` | `input` | 用户输入文本 |
| `biz_params` | `input` | 业务透传参数容器，用于自定义插件/节点取参 |
| `biz_params.user_defined_params` | `input` | 以插件 ID 为 key，值为该插件的入参键值对 |
| `parameters` / `debug` | 顶层 | 可留空对象 |

响应主要字段：`output.text`（生成文本）、`output.finish_reason`、`output.session_id`（会话标识）、`usage.models[]`（各模型的 `model_id`、`input_tokens`、`output_tokens`）、`request_id`。

## 使用方式

### 基础调用（Python）

```python
import os
import dashscope
from dashscope import DashScopeError

client = dashscope.Client(api_key=os.getenv("DASHSCOPE_API_KEY"))
try:
    response = client.apps.completions.create(
        app_id='APP_ID',
        prompt='你是谁？')
    print(response.text)
except DashScopeError as e:
    print(f'request_id={e.request_id}, code={e.code}, message={e.message}')
```

Java 使用 `ApplicationParam.builder().apiKey(...).appId(...).prompt(...).build()` 后由 `new Application().call(param)` 发起；PHP、Node.js、C#、Go 可直接走 HTTP。完整多语言示例见 [调用工作流应用](../../raw/application-user-guide/bailian-application-calling/invoke-workflow-application.md)。

### 自定义参数透传

适用于自定义插件与自定义节点。配置要点：

1. 创建插件与工具，输入参数的**传参方式必须选择「业务透传」**；参数名称、参数描述、工具描述使用自然语言写清楚，便于大模型判断是否调用及如何取参。
2. 插件只能关联**同一业务空间**内的智能体应用；工作流应用则通过**插件节点**传递。
3. 发布插件与应用后，用 `biz_params.user_defined_params` 按插件 ID 传参（插件 ID 在插件卡片获取）。

```bash
curl -X POST https://dashscope.aliyuncs.com/api/v1/apps/YOUR_APP_ID/completion \
--header "Authorization: Bearer $DASHSCOPE_API_KEY" \
--header 'Content-Type: application/json' \
--data '{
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
}'
```

详细步骤与鉴权配置见 [应用的自定义参数传递](../../raw/application-user-guide/bailian-application-calling/pass-through-of-application-parameters.md)。

## 限流规则

限流按**应用**与**账号**两个维度独立生效，任一触发即失败。

| 维度 | 统计口径 | 默认上限 |
| --- | --- | --- |
| 单应用并发 | 按 `app_id` 统计的每秒请求数 | 100 QPS |
| 账号总流量 | 同一阿里云主账号下全部应用的全部 API 请求，每分钟 | 15000 QPM |

- 工作流**异步任务的提交请求与同步调用共享单应用 QPS 配额**。
- 工作流中的大模型类节点（大模型、意图分类、参数提取、多模态生成、带检索的大模型等）额外受所调用模型自身 RPM/TPM 约束，与应用维度限流相互独立。
- 触发表现：HTTP `429`，错误码 `Throttling.RateQuota`，SDK 抛出对应异常，通常一分钟内自动恢复，期间应停止重试。

规避手段（摘自 [应用限流](../../raw/application-user-guide/bailian-application-calling/flow-agent-rate-limiting.md)）：指数退避重试（1s/2s/4s/8s，设最大次数与最长等待）、客户端令牌桶削峰、多应用分流、备选应用 fallback、异步化与批处理、提前联系商务经理申请扩容。

## 限制与注意事项

- **地域**：工作流应用调用文档明确仅适用于华北2（北京）地域。
- **模型能力**：百炼工作流不支持使用文生图大模型。
- **插件作用域**：插件与智能体应用必须位于同一业务空间。
- **透传前提**：未在插件配置中将入参设为「业务透传」时，`user_defined_params` 不会生效。
- **密钥安全**：生产环境统一从环境变量读取 API Key。
- **错误排查**：工作流报 `Throttling.RateQuota` 时需区分是应用维度限流还是节点模型限流，后者按对应模型 RPM/TPM 配额排查。

## 来源文档

- [应用调用](../../raw/application-user-guide/bailian-application-calling.md) · [官网](https://help.aliyun.com/zh/model-studio/bailian-application-calling)
- [应用的自定义参数传递](../../raw/application-user-guide/bailian-application-calling/pass-through-of-application-parameters.md) · [官网](https://help.aliyun.com/zh/model-studio/pass-through-of-application-parameters)
- [调用智能体应用](../../raw/application-user-guide/bailian-application-calling/call-single-agent-application.md) · [官网](https://help.aliyun.com/zh/model-studio/call-single-agent-application)
- [调用工作流应用](../../raw/application-user-guide/bailian-application-calling/invoke-workflow-application.md) · [官网](https://help.aliyun.com/zh/model-studio/invoke-workflow-application)
- [应用限流](../../raw/application-user-guide/bailian-application-calling/flow-agent-rate-limiting.md) · [官网](https://help.aliyun.com/zh/model-studio/flow-agent-rate-limiting)


