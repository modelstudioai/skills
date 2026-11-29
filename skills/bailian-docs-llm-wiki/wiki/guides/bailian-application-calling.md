# bailian application calling

百炼应用调用是通过 DashScope SDK 或 HTTP API 向已发布的智能体应用或工作流应用发起推理请求的核心能力。它支持同步完成式调用，返回结构化响应，适用于集成到业务系统、构建 AI 前端或自动化工作流等场景。所有调用均需有效 API Key 与合法应用 ID。

## 支持的模型/功能

- **应用类型**：仅支持已发布的**智能体应用（Agent 1.0）** 和 **工作流应用**；智能体编排应用已被工作流应用替代，不再维护 [应用的自定义参数传递](../../raw/application-user-guide/bailian-application-calling/pass-through-of-application-parameters.md)。
- **模型能力**：应用内部可编排大语言模型（如 `qwen-max`、`qwen-plus`）、意图识别、参数提取、检索增强等节点，但**工作流应用不支持文生图类大模型** [调用工作流应用](../../raw/application-user-guide/bailian-application-calling/invoke-workflow-application.md)。
- **扩展能力**：支持通过 `biz_params.user_defined_params` 向关联的自定义插件透传业务参数，实现插件输入动态注入 [应用的自定义参数传递](../../raw/application-user-guide/bailian-application-calling/pass-through-of-application-parameters.md)。

> **注意**：文档 2 明确声明“本文档仅适用于华北2（北京）地域”，而文档 3 和文档 1 均未限定地域。实际调用时若在非北京地域失败，请优先确认 endpoint 是否适配所在 Region（如 `cn-shanghai`），并参考最新控制台提示。

## 关键参数

| 参数 | 类型 | 必填 | 说明 |
|------|------|------|------|
| `app_id` | string | 是 | 应用唯一标识，在应用卡片或控制台 URL 中获取。 |
| `prompt` | string | 是 | 用户输入的原始提示词，作为应用入口输入。 |
| `biz_params` | object | 否 | 业务扩展参数对象。核心子字段：<br>• `user_defined_params`: `{plugin_code: {param_key: param_value}}`，用于向插件透传参数（仅限已关联插件的智能体/工作流应用）；<br>• 其他字段暂未公开用途，建议保持为空对象。 |
| `parameters` | object | 否 | 空对象 `{}` 即可；当前不支持透传模型级超参（如 `temperature`）。 |
| `debug` | object | 否 | 空对象 `{}` 即可；调试信息需通过控制台任务中心查看。 |

## 使用方式

### 1. 前置准备
- 获取并配置 [API Key](../../raw/model-api-reference/preparations/get-api-key.md)，推荐设为环境变量 `DASHSCOPE_API_KEY`；
- 安装对应 SDK（Python/Java/Node.js 等），版本要求见各文档（如 Java SDK ≥ 2.12.0）[调用工作流应用](../../raw/application-user-guide/bailian-application-calling/invoke-workflow-application.md)；
- 确保应用已发布且处于“运行中”状态。

### 2. 调用示例（SDK 通用模式）
```python
import dashscope
client = dashscope.Client(api_key=os.getenv("DASHSCOPE_API_KEY"))

# 基础调用（无插件）
response = client.apps.completions.create(
    app_id="YOUR_APP_ID",
    prompt="你是谁？"
)

# 带插件参数调用（仅限已关联插件的应用）
biz_params = {
    "user_defined_params": {
        "your_plugin_code": {"article_index": 2}
    }
}
response = client.apps.completions.create(
    app_id="YOUR_APP_ID",
    prompt="寝室公约内容",
    biz_params=biz_params
)
```

### 3. HTTP 调用（通用）
```bash
curl -X POST https://dashscope.aliyuncs.com/api/v1/apps/YOUR_APP_ID/completion \
  --header "Authorization: Bearer $DASHSCOPE_API_KEY" \
  --header 'Content-Type: application/json' \
  --data '{
      "input": {
          "prompt": "你是谁？",
          "biz_params": {"user_defined_params": {}}
      },
      "parameters": {},
      "debug": {}
  }'
```

## 限制和注意事项

- **地域限制**：工作流应用调用目前**仅支持华北2（北京）地域**，其他地域调用可能失败 [调用工作流应用](../../raw/application-user-guide/bailian-application-calling/invoke-workflow-application.md)。
- **限流策略**：
  - **单应用并发**：默认 100 QPS（按 `app_id` 统计）；
  - **账号总流量**：默认 15,000 QPM（全账号下所有应用请求总和）；
  - 工作流异步任务提交与同步调用**共享单应用 QPS 配额**；
  - 大模型节点（如 `qwen-max`）还受其自身 RPM/TPM 限制，该限制与应用限流**独立生效** [应用限流](../../raw/application-user-guide/bailian-application-calling/flow-agent-rate-limiting.md)。
- **错误处理**：
  - 触发限流时返回 HTTP 429，错误码 `Throttling.RateQuota`；
  - 推荐实现指数退避重试（1s → 2s → 4s…），并设置最大重试次数；
  - 不建议在限流期间持续重试，应暂停请求等待自动恢复（通常 ≤ 60 秒）。
- **安全实践**：
  - 禁止在代码中硬编码 `api_key`，必须使用环境变量或密钥管理服务；
  - 插件鉴权配置（如 Basic Auth）需严格保护凭证，避免泄露至前端。

## 来源文档

- [应用的自定义参数传递](../../raw/application-user-guide/bailian-application-calling/pass-through-of-application-parameters.md)
- [调用工作流应用](../../raw/application-user-guide/bailian-application-calling/invoke-workflow-application.md)
- [调用智能体应用](../../raw/application-user-guide/bailian-application-calling/call-single-agent-application.md)
- [应用限流](../../raw/application-user-guide/bailian-application-calling/flow-agent-rate-limiting.md)


