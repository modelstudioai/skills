# bailian application calling

百炼应用调用（bailian application calling）是指通过 DashScope SDK 或 HTTP API，将百炼平台创建的智能体应用（Agent 1.0）或工作流应用集成至外部业务系统的能力。该能力统一使用 `/api/v1/apps/{app_id}/completion` 接口，支持同步响应模式，适用于对话、工具调用、流程编排等场景。所有调用均需有效 API Key 和合法 APP_ID，并遵循统一的认证与限流机制。

## 支持的模型/功能

- **应用类型**：支持两类应用调用：
  - 智能体应用（Agent 1.0），详见 [调用智能体应用](../../raw/application-user-guide/bailian-application-calling/call-single-agent-application.md)；
  - 工作流应用（Workflow Application），详见 [调用工作流应用](../../raw/application-user-guide/bailian-application-calling/invoke-workflow-application.md)。
- **核心能力**：
  - 基础 [prompt](prompt.md) 响应（LLM 生成）；
  - 自定义插件参数透传（仅限智能体应用及工作流应用中的插件节点），通过 `biz_params.user_defined_params` 传递插件 ID 与输入参数；
  - 插件鉴权支持（Basic / API Key / 自定义 Header 等），需在插件配置时启用并正确设置；
  - 工作流异步任务提交（与同步调用共享单应用 QPS 配额）。
- **不支持能力**：
  > **注意**：工作流应用明确不支持文生图类大模型节点；且[调用工作流应用](../../raw/application-user-guide/bailian-application-calling/invoke-workflow-application.md)文档中强调“本文档仅适用于华北2（北京）地域”，而[调用智能体应用](../../raw/application-user-guide/bailian-application-calling/call-single-agent-application.md)未限定地域——实际调用时需确认目标应用所在地域是否匹配接口可用区。

## 关键参数

| 参数名 | 类型 | 必填 | 说明 |
|--------|------|------|------|
| `app_id` | string | 是 | 应用唯一标识，从控制台应用卡片复制，区分智能体应用与工作流应用。 |
| `prompt` | string | 是 | 用户输入文本，作为应用入口提示词。 |
| `biz_params` | object | 否 | 用于透传自定义参数：<br>• `user_defined_params`: `{ "plugin_code": { "param1": value1, ... } }`，仅对已关联插件生效；<br>• 其他字段暂未开放公共用途。 |
| `parameters` | object | 否 | 预留字段，当前无生效参数，建议保持空对象 `{}`。 |
| `debug` | object | 否 | 预留字段，当前无生效参数，建议保持空对象 `{}`。 |

> **注意**：`biz_params` 的结构和语义在 [应用的自定义参数传递](../../raw/application-user-guide/bailian-application-calling/pass-through-of-application-parameters.md) 中有完整定义，但其仅在插件已正确关联且发布后才生效；若插件未关联或未发布，该参数将被忽略且不报错。

## 使用方式

### 1. 前置准备
- 获取并配置 API Key（推荐设为环境变量 `DASHSCOPE_API_KEY`）；
- 获取目标应用的 `APP_ID`（智能体应用见 [应用管理](https://bailian.console.aliyun.com/flow-agent/app-center)，工作流应用见 [工作流列表](https://bailian.console.aliyun.com/cn-beijing/flow-agent/app-center/workflow)）；
- 如使用 SDK，按语言安装对应版本（Python ≥ 2.0.1，Java ≥ 2.12.0）。

### 2. 调用方式（三选一）
- **DashScope Python SDK**（推荐）：
  ```python
  import dashscope
  response = dashscope.Client().apps.completions.create(
      app_id='YOUR_APP_ID',
      prompt='你是谁？',
      biz_params={'user_defined_params': {'your_plugin_code': {'article_index': 2}}}
  )
  print(response.text)
  ```
- **DashScope Java SDK**：
  ```java
  ApplicationParam param = ApplicationParam.builder()
      .apiKey(System.getenv("DASHSCOPE_API_KEY"))
      .appId("YOUR_APP_ID")
      .prompt("你是谁？")
      .bizParams(Map.of("user_defined_params", Map.of("your_plugin_code", Map.of("article_index", 2))))
      .build();
  ApplicationResult result = new Application().call(param);
  ```
- **HTTP POST（curl 示例）**：
  ```bash
  curl -X POST https://dashscope.aliyuncs.com/api/v1/apps/YOUR_APP_ID/completion \
    -H "Authorization: Bearer $DASHSCOPE_API_KEY" \
    -H "Content-Type: application/json" \
    -d '{
          "input": {
            "prompt": "你是谁？",
            "biz_params": {
              "user_defined_params": {
                "your_plugin_code": {"article_index": 2}
              }
            }
          },
          "parameters": {},
          "debug": {}
        }'
  ```

## 限制和注意事项

- **限流策略**（双维度独立触发）：
  - 单应用并发：100 QPS（按 `app_id` 统计）；
  - 账号总流量：15000 QPM（全账号下所有应用请求累加）；
  - 工作流异步任务提交请求与同步调用**共享单应用 QPS 配额**；
  - 触发时返回 HTTP 429 + 错误码 `Throttling.RateQuota`，详见 [应用限流](../../raw/application-user-guide/bailian-application-calling/flow-agent-rate-limiting.md)。
- **地域约束**：工作流应用调用**仅支持华北2（北京）地域**，智能体应用无显式地域限制，但建议与应用部署地域一致以降低延迟。
- **模型兼容性**：工作流应用内嵌的大模型类节点（如大模型节点、意图分类节点等）受所调用模型自身 RPM/TPM 限制，该限制与应用层限流正交，需单独排查。
- **安全实践**：
  - 禁止硬编码 API Key，必须通过环境变量或密钥管理服务注入；
  - 插件鉴权配置（如 Basic Auth）需与插件服务端严格一致，否则导致插件调用失败；
  - `biz_params` 中插件 ID 必须与控制台插件卡片显示的 ID 完全一致（含大小写）。

## 来源文档

- [调用智能体应用](../../raw/application-user-guide/bailian-application-calling/call-single-agent-application.md)
- [应用的自定义参数传递](../../raw/application-user-guide/bailian-application-calling/pass-through-of-application-parameters.md)
- [调用工作流应用](../../raw/application-user-guide/bailian-application-calling/invoke-workflow-application.md)
- [应用限流](../../raw/application-user-guide/bailian-application-calling/flow-agent-rate-limiting.md)


