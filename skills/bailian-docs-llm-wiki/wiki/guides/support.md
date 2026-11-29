# support

百炼平台的 `support` 接口用于向用户提供模型服务相关的支持能力，包括错误诊断、调用链路反馈及基础服务状态查询。该能力不直接参与模型推理，而是作为辅助性服务嵌入在 SDK 和 API 调用流程中。开发者可通过统一入口获取结构化支持响应，适用于调试、监控和故障归因场景。

## 支持的模型/功能

`support` 当前**不绑定具体大模型实例**，而是作为平台级服务模块，对所有接入百炼的模型（如 Qwen 系列、Qwen-VL、Qwen-Audio）提供通用支持能力，包括：
- 请求级错误码解析与建议（如 `429`, `503`, `401` 的根因提示）
- 调用链 ID（`x-bailian-trace-id`）关联的日志检索指引  
- 服务健康状态摘要（仅限 `/v1/support/health` 端点）

> **注意**：文档 [服务支持](../../raw/model-user-guide/support.md) 中列出的 `[售后说明](support/after-sales-service-scope.md)` 等子页面属于前端用户侧帮助体系，**不适用于 API 开发者调用逻辑**；实际集成应以 [服务支持](../../raw/model-user-guide/support.md) 主文档中定义的 HTTP 接口规范为准。

## 关键参数

| 参数名 | 类型 | 必填 | 说明 |
|--------|------|------|------|
| `trace_id` | string | 否 | 关联请求的 trace ID，用于精准定位问题日志；若未提供，返回泛化支持信息 |
| `level` | string | 否 | 取值 `debug` / `info` / `error`，控制响应详细程度；默认为 `info` |
| `model` | string | 否 | 指定目标模型 ID（如 `qwen-max`），用于上下文感知的建议生成；未指定时返回平台级通用建议 |

## 使用方式

通过 POST 请求调用 `https://dashscope.aliyuncs.com/api/v1/support/diagnose`，需携带有效的 `Authorization: Bearer <api_key>` 头。示例：

```bash
curl -X POST "https://dashscope.aliyuncs.com/api/v1/support/diagnose" \
  -H "Authorization: Bearer $DASHSCOPE_API_KEY" \
  -H "Content-Type: application/json" \
  -d '{"trace_id": "xxx", "level": "debug"}'
```

响应体为 JSON，含 `code`、`message`、`suggestions` 和 `log_url`（临时可访问日志链接）。更多细节见 [服务支持](../../raw/model-user-guide/support.md)。

## 限制和注意事项

- 单 IP 每分钟限流 60 次，超出返回 `429 Too Many Requests`
- `trace_id` 仅在原始请求开启 `x-bailian-trace-enabled: true` 时有效，否则忽略
- `log_url` 有效期为 5 分钟，且仅对当前阿里云账号可见  
- 不支持跨账号 trace ID 查询；若在多租户环境中使用，请确保 `trace_id` 来源于同一账号下的请求

> **注意**：[服务支持](../../raw/model-user-guide/support.md) 中提及的“相关协议”链接指向用户协议页，但该协议**不约束 API 调用行为**；开发者应以《百炼平台服务条款》（见 [服务支持](../../raw/model-user-guide/support.md) 中 `[相关协议](support/related-agreements.md)`）最新版本为准，尤其关注数据留存与审计条款。

## 来源文档

- [服务支持](../../raw/model-user-guide/support.md)


