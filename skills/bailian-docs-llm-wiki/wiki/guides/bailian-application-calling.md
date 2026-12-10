# bailian application calling

百炼应用调用指通过 DashScope SDK 或 HTTP API，把控制台里已创建并发布的**智能体应用**、**工作流应用**接入业务系统。两类应用共用同一个 `apps/{app_id}/completion` 接口，差异主要体现在参数传递方式、地域限制与限流口径上。本页汇总调用入口、关键参数、自定义参数透传与限流规则，便于开发者快速集成与排障。

## 支持的应用类型与调用入口

| 应用类型 | 说明 | 参考文档 |
| --- | --- | --- |
| 智能体应用（Agent 1.0） | 单智能体，可关联插件、知识库；自定义插件参数通过应用透传 | [调用智能体应用](../../raw/application-user-guide/bailian-application-calling/call-single-agent-application.md) |
| 工作流应用 | 编排式应用，支持插件节点、自定义节点、异步任务 | [调用工作流应用](../../raw/application-user-guide/bailian-application-calling/invoke-workflow-application.md) |

调用能力总览见 [应用调用](../../raw/application-user-guide/bailian-application-calling.md)，包含智能体调用、工作流调用、参数传递、应用限流四个子主题。

> **注意**：智能体编排应用已被工作流应用替代，新项目请直接使用工作流应用；旧文档中出现的"智能体编排应用"字样按工作流应用理解。

统一请求地址（HTTP）：

```
POST https://dashscope.aliyuncs.com/api/v1/apps/{APP_ID}/completion
Authorization: Bearer $DASHSCOPE_API_KEY
Content-Type: application/json
```

工作流应用如需使用 Responses API 形式调用，参见 Responses API 文档（`application-api-reference/application-call/openai-responses-api`）。

## 前提条件

1. 在密钥管理页创建 API Key，并配置到环境变量 `DASHSCOPE_API_KEY`，避免硬编码。
2. 在"我的应用"/"工作流列表"中创建应用并**发布**，从应用卡片复制 `APP_ID`。
3. SDK 调用需安装 DashScope SDK：
   - Python：`python3 -m pip install -U dashscope`
   - Java：Maven/Gradle 引入 `com.alibaba:dashscope-sdk-java`，建议版本 ≥ 2.12.0。
4. HTTP 调用可跳过 SDK 安装；示例覆盖 curl、PHP、Node.js（axios）、C#、Go。

## 关键参数

| 参数 | 位置 | 说明 |
| --- | --- | --- |
| `app_id` | URL 路径 / SDK `app_id`、`appId` | 应用 ID，必填 |
| `prompt` | `input.prompt` | 用户输入文本 |
| `biz_params` | `input.biz_params` | 业务透传参数，自定义插件/自定义节点入参 |
| `parameters` | 顶层 | 预留参数对象，示例中传 `{}` |
| `debug` | 顶层 | 预留调试对象，示例中传 `{}` |

响应主要字段：

- `output.text`：模型/应用生成的文本；
- `output.finish_reason`：结束原因，如 `stop`；
- `output.session_id`：会话 ID，可用于多轮上下文关联；
- `usage.models[]`：本次调用涉及的模型及其 `input_tokens` / `output_tokens`；
- `request_id`：排障时提供给工单的唯一请求标识。

> **注意**：不同示例响应中的 `model_id` 出现 `qwen-max` 与 `qwen-plus` 两种取值，这取决于应用自身配置的模型，并非接口固定返回；不要据此推断接口默认模型。

## 使用方式

### Python（智能体 / 工作流通用）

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

### Java

```java
ApplicationParam param = ApplicationParam.builder()
        .apiKey(System.getenv("DASHSCOPE_API_KEY"))
        .appId("APP_ID")
        .prompt("你是谁？")
        .build();
ApplicationResult result = new Application().call(param);
System.out.printf("text: %s\n", result.getOutput().getText());
```

### curl

```bash
curl -X POST https://dashscope.aliyuncs.com/api/v1/apps/APP_ID/completion \
--header "Authorization: Bearer $DASHSCOPE_API_KEY" \
--header 'Content-Type: application/json' \
--data '{"input":{"prompt":"你是谁？"},"parameters":{},"debug":{}}'
```

## 自定义参数传递（biz_params）

用于把业务侧的确定值直接传给自定义插件或工作流自定义节点，而不是让大模型自行抽取。完整流程见 [应用的自定义参数传递](../../raw/application-user-guide/bailian-application-calling/pass-through-of-application-parameters.md)。

配置步骤：

1. **创建插件与工具**：在"工具 > 插件管理"创建插件，填写插件描述、URL 与鉴权配置；创建工具时配置输入/输出参数。输入参数的**传参方式必须选择"业务透传"**，否则无法通过 `biz_params` 注入。
2. **关联并发布**：插件只能与**同一业务空间**内的智能体应用关联；工作流应用则通过**插件节点**传递。关联后需重新发布应用。
3. **API 调用**：在 `biz_params.user_defined_params` 下以**插件 ID**（插件卡片可获取）为 key，传入参数键值对。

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

Python 对应写法：

```python
biz_params = {"user_defined_params": {"your_plugin_code": {"article_index": 2}}}
response = client.apps.completions.create(
    app_id='YOUR_APP_ID', prompt='寝室公约内容', biz_params=biz_params)
```

实践建议：插件描述、工具描述、参数名与参数描述都会影响大模型是否调用及如何取参，应使用自然语言、语义化命名并尽量给出示例。

> **注意**：`biz_params` 相关 Python 示例标注需 dashscope ≥ 2.0.1，而智能体/工作流基础调用示例标注 Java SDK ≥ 2.12.0，两处版本要求口径不一致。集成时统一升级到最新版 SDK，避免旧版本缺少 `biz_params` 支持。

## 限流规则

按**应用**与**账号**两个维度独立生效，任一触发即失败，详见 [应用限流](../../raw/application-user-guide/bailian-application-calling/flow-agent-rate-limiting.md)。

| 维度 | 统计口径 | 默认上限 |
| --- | --- | --- |
| 单应用并发 | 按 `app_id` 统计的每秒请求数 | 100 QPS |
| 账号总流量 | 同一阿里云主账号下全部应用的全部 API 请求，按每分钟统计 | 15000 QPM |

- 工作流**异步任务的提交请求**与同步调用共享单应用 QPS 配额。
- 工作流中的大模型类节点（大模型节点、意图分类节点、参数提取节点、多模态生成节点、带检索的大模型节点等）还额外受所调用模型自身 RPM/TPM 约束，与应用维度限流相互独立。
- 触发表现：HTTP `429`，错误码 `Throttling.RateQuota`，SDK 抛出对应限流异常，通常一分钟内自动恢复。

应对策略：

1. 指数退避重试（1s、2s、4s、8s…），设置最大重试次数与最长等待；触发限流期间不要密集重试。
2. 客户端队列或令牌桶削峰。
3. 按场景拆分多个应用分摊单应用 QPS（账号总量仍合并计算）。
4. 维护备选应用做 fallback。
5. 非实时请求改用工作流异步任务或批处理，结果在任务中心查看。
6. 预计放量前联系商务经理申请扩容。

## 限制与注意事项

- **地域**：工作流应用调用文档明确仅适用于**华北2（北京）**地域；智能体应用调用文档未标注地域限制。跨地域部署前先确认目标地域是否支持。
- **模型能力**：工作流不支持文生图大模型。
- **发布生效**：插件关联、参数配置变更后必须重新发布应用，否则 API 侧不生效。
- **业务空间隔离**：插件与智能体应用需位于同一业务空间。
- **错误排查**：SDK 异常与 HTTP 错误响应均携带 `request_id`、`code`、`message`，按错误码文档定位；工作流报 `Throttling.RateQuota` 时需区分是应用维度限流还是节点模型 RPM/TPM 限流。

> **注意**：限流文档列出"多模态生成节点"为大模型类节点，而工作流调用文档声明不支持文生图大模型。二者并不完全等价——多模态生成能力范围以工作流节点实际支持的模型清单为准，不要假设文生图模型可在工作流中使用。

- **密钥安全**：所有示例均从 `DASHSCOPE_API_KEY` 环境变量读取，生产环境禁止硬编码 API Key。

## 来源文档

- [应用调用](../../raw/application-user-guide/bailian-application-calling.md) · [官网](https://help.aliyun.com/zh/model-studio/bailian-application-calling)
- [应用的自定义参数传递](../../raw/application-user-guide/bailian-application-calling/pass-through-of-application-parameters.md) · [官网](https://help.aliyun.com/zh/model-studio/pass-through-of-application-parameters)
- [调用智能体应用](../../raw/application-user-guide/bailian-application-calling/call-single-agent-application.md) · [官网](https://help.aliyun.com/zh/model-studio/call-single-agent-application)
- [调用工作流应用](../../raw/application-user-guide/bailian-application-calling/invoke-workflow-application.md) · [官网](https://help.aliyun.com/zh/model-studio/invoke-workflow-application)
- [应用限流](../../raw/application-user-guide/bailian-application-calling/flow-agent-rate-limiting.md) · [官网](https://help.aliyun.com/zh/model-studio/flow-agent-rate-limiting)


