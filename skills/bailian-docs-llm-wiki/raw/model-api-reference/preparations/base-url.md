---
source_url: https://help.aliyun.com/zh/model-studio/base-url
---

# Base URL总览

Base URL 是模型 API 的调用地址。Base URL必须与同一计费方案的 API Key 配套使用，否则会报错 401。各地域的 API Key 相互独立、不能跨地域使用。

<a id="按量付费"></a>

<a id="187a3e1ee50yt"></a>

## 按量付费

根据使用场景选择合适的域名：

-   Dashscope 域名（`dashscope.aliyuncs.com` 等）：原有中心化共享域名，建议迁移至业务空间专属域名。其中，`dashscope.aliyuncs.com` 自 2026 年 9 月 30 日起进入维护状态，不再支持新特性（仍可正常使用）。
-   业务空间专属域名（`[workspace-id].[region].maas.aliyuncs.com`）：推荐用于生产环境，提供更高吞吐、更低时延与业务空间级流量隔离。
-   试用域名（`trial.[region].maas.aliyuncs.com`）：适用于临时测试与快速验证，限流值较小。

<a id="dashscope-域名"></a>

<a id="0af2c6a67bsob"></a>

### Dashscope 域名

支持跨业务空间的 [API Key](https://bailian.console.aliyun.com/cn-beijing/settings/api-key) 调用。

| 地域 | OpenAI 兼容 | Anthropic 兼容 |
| --- | --- | --- |
| 华北2（北京） | `https://dashscope.aliyuncs.com/compatible-mode/v1` | `https://dashscope.aliyuncs.com/apps/anthropic` |
| 新加坡 | `https://dashscope-intl.aliyuncs.com/compatible-mode/v1` | `https://dashscope-intl.aliyuncs.com/apps/anthropic` |
| 美国（弗吉尼亚） | `https://dashscope-us.aliyuncs.com/compatible-mode/v1` | `https://dashscope-us.aliyuncs.com/apps/anthropic` |
| 中国香港 | `https://cn-hongkong.dashscope.aliyuncs.com/compatible-mode/v1` | `https://cn-hongkong.dashscope.aliyuncs.com/apps/anthropic` |

如需使用 DashScope 原生 API，请将上表 URL 中域名后的路径替换为`/api/v1`，例如北京地域为`https://dashscope.aliyuncs.com/api/v1`。

<a id="业务空间专属域名"></a>

<a id="8d565e2318auv"></a>

### 业务空间专属域名

仅限业务空间所属 [API Key](https://bailian.console.aliyun.com/cn-beijing/settings/api-key) 调用。

| 地域 | OpenAI 兼容 | Anthropic 兼容 |
| --- | --- | --- |
| 华北2（北京） | `https://{WorkspaceId}.cn-beijing.maas.aliyuncs.com/compatible-mode/v1` | `https://{WorkspaceId}.cn-beijing.maas.aliyuncs.com/apps/anthropic` |
| 新加坡 | `https://{WorkspaceId}.ap-southeast-1.maas.aliyuncs.com/compatible-mode/v1` | `https://{WorkspaceId}.ap-southeast-1.maas.aliyuncs.com/apps/anthropic` |
| 日本（东京） | `https://{WorkspaceId}.ap-northeast-1.maas.aliyuncs.com/compatible-mode/v1` | `https://{WorkspaceId}.ap-northeast-1.maas.aliyuncs.com/apps/anthropic` |
| 德国（法兰克福） | `https://{WorkspaceId}.eu-central-1.maas.aliyuncs.com/compatible-mode/v1` | `https://{WorkspaceId}.eu-central-1.maas.aliyuncs.com/apps/anthropic` |
| 美国（弗吉尼亚） | `https://{WorkspaceId}.us-east-1.maas.aliyuncs.com/compatible-mode/v1` | `https://{WorkspaceId}.us-east-1.maas.aliyuncs.com/apps/anthropic` |
| 中国香港 | `https://{WorkspaceId}.cn-hongkong.maas.aliyuncs.com/compatible-mode/v1` | `https://{WorkspaceId}.cn-hongkong.maas.aliyuncs.com/apps/anthropic` |

如需使用 DashScope 原生 API，请将上表 URL 中域名后的路径替换为`/api/v1`，例如北京地域为`https://{WorkspaceId}.cn-beijing.maas.aliyuncs.com/api/v1`。

<a id="试用域名"></a>

<a id="d06552cd78c0j"></a>

### 试用域名

支持跨业务空间的 [API Key](https://bailian.console.aliyun.com/cn-beijing/settings/api-key) 调用。

| 地域 | OpenAI 兼容 | Anthropic 兼容 |
| --- | --- | --- |
| 华北2（北京） | `https://trial.cn-beijing.maas.aliyuncs.com/compatible-mode/v1` | `https://trial.cn-beijing.maas.aliyuncs.com/apps/anthropic` |
| 新加坡 | `https://trial.ap-southeast-1.maas.aliyuncs.com/compatible-mode/v1` | `https://trial.ap-southeast-1.maas.aliyuncs.com/apps/anthropic` |
| 中国香港 | `https://trial.cn-hongkong.maas.aliyuncs.com/compatible-mode/v1` | `https://trial.cn-hongkong.maas.aliyuncs.com/apps/anthropic` |

<a id="token-plan"></a>

<a id="8a39cc5432j36"></a>

## Token Plan

仅限 Claude Code、Codex 等 AI 工具交互式使用，不能用于后端服务。使用 Token Plan 的[专属 API Key](https://bailian.console.aliyun.com/cn-beijing/subscription/uac-admin/organization/members/list)。

| 地域 | OpenAI 兼容 | Anthropic 兼容 |
| --- | --- | --- |
| 华北2（北京） | `https://token-plan.cn-beijing.maas.aliyuncs.com/compatible-mode/v1` | `https://token-plan.cn-beijing.maas.aliyuncs.com/apps/anthropic` |

<a id="coding-plan"></a>

<a id="8a5b9c6c8dnjo"></a>

## Coding Plan

仅限 Claude Code、Codex 等 AI 工具交互式使用，不能用于后端服务。使用 Coding Plan 的[专属 API Key](https://bailian.console.aliyun.com/cn-beijing/subscription/coding-plan) 。

| 地域 | OpenAI 兼容 | Anthropic 兼容 |
| --- | --- | --- |
| 华北2（北京） | `https://coding.dashscope.aliyuncs.com/v1` | `https://coding.dashscope.aliyuncs.com/apps/anthropic` |

<a id="相关文档"></a>

<a id="4b46c08bb4vu9"></a>

## 相关文档

-   [获取API Key](get-api-key.md)
-   [选择地域、服务部署范围和接入域名](../../model-user-guide/get-started-with-models/regions.md)
