---
source_url: https://help.aliyun.com/zh/model-studio/openai-compatible-agents-api-automation-invocation
---

# Invocations

查询 Automation 的交付记录。

-   [手动创建 Invocation](openai-compatible-agents-api-automation-invocati-423bb3cf7874c23f.md)
-   [列出 Invocations](openai-compatible-agents-api-automation-invocati-e60d97b75ef16118.md)
-   [获取 Invocation](openai-compatible-agents-api-automation-invocati-4b7c475d78010b02.md)

Invocation 记录一次交付，不记录模型执行结果。`status=completed` 表示 Session 已接受输入或通知，Agent 可能仍在执行或等待 Function Calling 结果。

读取 `session_id` 后，通过 Session 的事件流、Turn 和 Item 判断执行结果。不能用 invocation `completed`、Session idle 或连接关闭代替 Turn 的终态。

状态说明和 Invocation 对象字段见 [Automations](../application-api-reference/openai-compatible-agents-api/openai-compatible-agents-api-automation.md#h-oa-automation-invocation-object)。
