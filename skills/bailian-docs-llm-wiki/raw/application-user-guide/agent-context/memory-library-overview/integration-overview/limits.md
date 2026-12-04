---
source_url: https://help.aliyun.com/zh/model-studio/memory/limits
---

# 限流说明

记忆库 API 的请求频率限制

记忆库 API 的限流为阿里云账号级别。

| API 接口 | 限流 |
| --- | --- |
| 全部接口 | 总计不超过 3000 QPM |
| add 接口 | 120 QPM |
| search 接口 | 300 QPM |

超出限流时返回 HTTP `429`，建议使用退避重试策略。

如需扩容限流额度，请[提交工单](https://smartservice.console.aliyun.com/service/create-ticket)申请。

> **重要**
>
> 计费规则参见[计费说明](../../../agent-billing/billing-f23f20af1adb6c6b.md)。
